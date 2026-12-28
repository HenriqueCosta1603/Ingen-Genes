package com.ingen.ingengenes.tablet;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.ai.DinoSenses;
import com.ingen.ingengenes.entity.ai.DinoTemperament;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.genetics.DnaGenome;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Set;

/**
 * 2.0.72: one reading of the tablet. Everything comes from what the behaviour of the animal really uses; only company and
 * happiness are worked out here, for the reader, and change nothing in the animal.
 * Percentages: 100 = good, except {@code aggression}, which is gene 110.
 */
public record DinoStatus(int entity, String species, String name, boolean male, int growth, int health, int maxHealth,
                         int food, int water, int fun, int company, int happiness, int aggression,
                         Doing doing, Stance stance, int mates, int wantsMates,
                         boolean foodNear, boolean waterNear, boolean toysNear, int extras, String threat, boolean rival,
                         int hungryIn, int thirstyIn, int territory, List<Advice> advice) {

    public enum Doing { CALM, SLEEPING, ATTACKING, FLEEING, EATING, DRINKING, RESTING, PLAYING, CONTEST, FLYING, COURTING, WALKING, BUSY }

    /** What a player has to expect of it. */
    public enum Stance { ATTACKS_PLAYER, HUNTS_PLAYERS, WARNS, BITES_BACK, STANDS, RUNS }

    /** What it needs now. Severity 2 = urgent, 1 = soon, 0 = good to know. */
    public enum Need {
        ATTACKING(2), HURT(2), STARVING(2), HUNGRY(1), NO_FOOD(1), PARCHED(2), THIRSTY(1), NO_WATER(1), THREAT(2), RIVAL(1),
        NO_ADULT(1), ALONE(1), FEW(0), BORED(1), NO_TOYS(0), GROWING(0), FINE(0);

        public final int severity;

        Need(int severity) {
            this.severity = severity;
        }
    }

    public record Advice(Need need, String species) {}

    /** One line of the list of dinosaurs nearby. */
    public record Line(int entity, String species, String name, boolean male, int growth, int happiness, int distance, Need need, String other) {
        static Line of(BaseDinoEntity dino, int distance) {
            Reading r = new Reading(dino, null);
            Advice a = r.advice.get(0);
            return new Line(dino.getId(), dino.speciesId(), dino.lineageName(), dino.isMale(), Math.round(dino.growth() * 100), r.happiness, distance, a.need, a.species);
        }

        public int severity() { return need.severity; }

        void write(FriendlyByteBuf buf) {
            buf.writeVarInt(entity).writeUtf(species).writeUtf(name);
            buf.writeBoolean(male);
            buf.writeVarInt(growth).writeVarInt(happiness).writeVarInt(distance);
            buf.writeEnum(need).writeUtf(other);
        }

        static Line read(FriendlyByteBuf buf) {
            return new Line(buf.readVarInt(), buf.readUtf(), buf.readUtf(), buf.readBoolean(), buf.readVarInt(), buf.readVarInt(), buf.readVarInt(), buf.readEnum(Need.class), buf.readUtf());
        }
    }

    /** The needs, worked out once; {@code around} is left out for the list, which would walk through too many blocks. */
    private static final class Reading {
        final int health, food, water, fun, company, happiness, mates;
        final boolean rival;
        final String threat;
        final List<Advice> advice = new ArrayList<>();

        Reading(BaseDinoEntity dino, DinoSurroundings around) {
            DinoTemperament temp = dino.temperament();
            health = Math.round(100.0F * dino.getHealth() / Math.max(1.0F, dino.getMaxHealth()));
            food = 100 - Math.round(dino.hunger());
            water = 100 - Math.round(dino.thirst());
            fun = 100 - Math.round(dino.boredom());
            List<BaseDinoEntity> kin = DinoSenses.mates(dino, 32.0D);
            mates = kin.size();
            boolean young = dino.growth() < 0.5F;
            boolean adult = kin.stream().anyMatch(m -> m.growth() >= 1.0F);
            rival = territorial(dino) && kin.stream().anyMatch(m -> territorial(m) && m.isMale() == dino.isMale() && m.distanceToSqr(dino) < 14.0D * 14.0D);
            int wants = wantsMates(temp);
            company = young && !adult ? 25 : rival ? 40 : wants == 0 ? 100 : mates == 0 ? 20 : Math.min(100, 40 + 60 * Math.min(mates, wants) / wants);
            List<BaseDinoEntity> hunters = DinoSenses.predators(dino, 24.0D);
            hunters.sort(Comparator.comparingDouble(dino::distanceToSqr));
            threat = hunters.isEmpty() ? "" : hunters.get(0).speciesId();
            int safety = !threat.isEmpty() || dino.alarmTicks() > 0 ? 30 : 100;
            int[] all = {health, food, water, fun, company, safety};
            int sum = 0, worst = 100;
            for (int v : all) {
                sum += v;
                worst = Math.min(worst, v);
            }
            // a full stomach does not make up for being alone: the worst one counts as much as all together
            happiness = Mth.clamp(Math.round(sum / 6.0F * 0.5F + worst * 0.5F), 0, 100);

            if (dino.getTarget() instanceof Player) add(Need.ATTACKING);
            if (health < 40) add(Need.HURT);
            if (!threat.isEmpty()) advice.add(new Advice(Need.THREAT, threat));
            if (dino.starving()) add(Need.STARVING);
            else if (dino.hungry()) add(Need.HUNGRY);
            if (dino.thirst() >= 90.0F) add(Need.PARCHED);
            else if (dino.thirst() >= 50.0F) add(Need.THIRSTY); // from here on it looks for water (DinoDrinkGoal)
            if (around != null && !around.water) add(Need.NO_WATER);
            if (around != null && !around.food) add(Need.NO_FOOD);
            if (rival) add(Need.RIVAL);
            if (young && !adult) add(Need.NO_ADULT);
            else if (wants > 0 && mates == 0) add(Need.ALONE);
            else if (mates < wants) add(Need.FEW);
            boolean plays = temp.playfulness() >= 10;
            if (plays && dino.boredom() >= 45.0F) add(Need.BORED);
            else if (plays && around != null && !around.toys) add(Need.NO_TOYS);
            if (dino.growth() < 1.0F) add(Need.GROWING);
            if (advice.stream().noneMatch(a -> a.need.severity > 0)) advice.add(0, new Advice(Need.FINE, ""));
            advice.sort(Comparator.comparingInt(a -> a.need == Need.FINE ? 0 : -a.need.severity)); // stable: the order above within a severity
        }

        private void add(Need need) {
            advice.add(new Advice(need, ""));
        }

        /** Lone hunters keep others of their own sex out (DinoDisputeGoal). */
        private static boolean territorial(BaseDinoEntity d) {
            return d.growth() >= 1.0F && d.temperament().hunts() && !d.temperament().groupLiving();
        }
    }

    /** How many of its own kind around it make it feel at home. */
    public static int wantsMates(DinoTemperament temp) {
        return switch (temp.social()) {
            case SOLITARY -> 0;
            case PAIR -> 1;
            case PACK -> 2;
            case HERD -> 3;
        };
    }

    public static DinoStatus of(BaseDinoEntity dino) {
        DinoSurroundings around = DinoSurroundings.of(dino);
        Reading r = new Reading(dino, around);
        DinoTemperament temp = dino.temperament();
        int bits = 0;
        for (DinoSurroundings.Extra e : around.extras) bits |= 1 << e.ordinal();
        // the same sums as BaseDinoEntity#tickNeeds, awake: 60 = hungry, thirst grows 1/12 a second and sends it to the water at 50
        double perSecond = 60.0D / (dino.species().hungryHours(temp.diet()) * Math.max(0.25D, Math.pow(dino.getAgeScale(), 0.75D)) * 50.0D) * (1.0D - 0.12D * dino.grit());
        return new DinoStatus(dino.getId(), dino.speciesId(), dino.lineageName(), dino.isMale(), Math.round(dino.growth() * 100),
                Mth.ceil(dino.getHealth()), Mth.ceil(dino.getMaxHealth()), r.food, r.water, r.fun, r.company, r.happiness,
                dino.gene(DnaGenome.GENE_AGGRESSION), doing(dino), stance(dino), r.mates, wantsMates(temp),
                around.food, around.water, around.toys, bits, r.threat, r.rival,
                (int) Math.max(0.0D, (60.0D - dino.hunger()) / perSecond), (int) Math.max(0.0D, (50.0D - dino.thirst()) * 12.0D),
                temp.hunts() ? (int) Math.round(dino.territoryRadius()) : 0, r.advice);
    }

    public Set<DinoSurroundings.Extra> looksFor() {
        return DinoSurroundings.Extra.of(species);
    }

    public boolean has(DinoSurroundings.Extra e) {
        return (extras & 1 << e.ordinal()) != 0;
    }

    private static Stance stance(BaseDinoEntity dino) {
        if (dino.getTarget() instanceof Player) return Stance.ATTACKS_PLAYER;
        if (dino.huntsPlayers()) return Stance.HUNTS_PLAYERS;
        if (dino.growth() < 0.5F) return Stance.RUNS;
        if (NewDinos.warns(dino.speciesId())) return Stance.WARNS;
        return switch (dino.temperament().defense()) {
            case FLEE -> Stance.RUNS;
            case STAND -> Stance.STANDS;
            case FIGHT -> Stance.BITES_BACK;
        };
    }

    private static Doing doing(BaseDinoEntity dino) {
        if (dino.isDinoSleeping()) return Doing.SLEEPING;
        if (dino.getTarget() != null) return Doing.ATTACKING;
        if (dino.alarmTicks() > 0 || dino.expelledTicks() > 0) return Doing.FLEEING;
        if (dino.isInLove()) return Doing.COURTING;
        if (dino.socialKind() == BaseDinoEntity.SOCIAL_PLAY) return Doing.PLAYING;
        if (dino.socialKind() == BaseDinoEntity.SOCIAL_DISPUTE) return Doing.CONTEST;
        return switch (dino.dinoAction()) {
            case DinoAnimations.ACT_EAT, DinoAnimations.ACT_CRANE, DinoAnimations.ACT_PULL, DinoAnimations.ACT_CRUNCH, DinoAnimations.ACT_CROP -> Doing.EATING;
            case DinoAnimations.ACT_DRINK -> Doing.DRINKING;
            case DinoAnimations.ACT_REST -> Doing.RESTING;
            case DinoAnimations.ACT_RUB -> Doing.PLAYING;
            case DinoAnimations.ACT_NONE, DinoAnimations.ACT_SNIFF -> dino.isDinoFlying() ? Doing.FLYING : dino.getNavigation().isInProgress() ? Doing.WALKING : Doing.CALM;
            default -> Doing.BUSY;
        };
    }

    void write(FriendlyByteBuf buf) {
        buf.writeVarInt(entity).writeUtf(species).writeUtf(name);
        buf.writeBoolean(male);
        buf.writeVarInt(growth).writeVarInt(health).writeVarInt(maxHealth).writeVarInt(food).writeVarInt(water).writeVarInt(fun)
                .writeVarInt(company).writeVarInt(happiness).writeVarInt(aggression);
        buf.writeEnum(doing).writeEnum(stance).writeVarInt(mates).writeVarInt(wantsMates);
        buf.writeBoolean(foodNear);
        buf.writeBoolean(waterNear);
        buf.writeBoolean(toysNear);
        buf.writeVarInt(extras).writeUtf(threat);
        buf.writeBoolean(rival);
        buf.writeVarInt(hungryIn).writeVarInt(thirstyIn).writeVarInt(territory);
        buf.writeCollection(advice, (b, a) -> b.writeEnum(a.need).writeUtf(a.species));
    }

    static DinoStatus read(FriendlyByteBuf buf) {
        return new DinoStatus(buf.readVarInt(), buf.readUtf(), buf.readUtf(), buf.readBoolean(), buf.readVarInt(), buf.readVarInt(), buf.readVarInt(),
                buf.readVarInt(), buf.readVarInt(), buf.readVarInt(), buf.readVarInt(), buf.readVarInt(), buf.readVarInt(),
                buf.readEnum(Doing.class), buf.readEnum(Stance.class), buf.readVarInt(), buf.readVarInt(),
                buf.readBoolean(), buf.readBoolean(), buf.readBoolean(), buf.readVarInt(), buf.readUtf(), buf.readBoolean(),
                buf.readVarInt(), buf.readVarInt(), buf.readVarInt(), buf.readList(b -> new Advice(b.readEnum(Need.class), b.readUtf())));
    }
}
