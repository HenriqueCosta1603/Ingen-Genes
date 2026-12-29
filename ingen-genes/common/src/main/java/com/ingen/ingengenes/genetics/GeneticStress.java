package com.ingen.ingengenes.genetics;

import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.lab.SampleData;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.util.RandomSource;

/**
 * 2.0.21: genetic stress (0-100) of an egg. The harder the DNA was pushed, the likelier the embryo dies or comes
 * out worse than planned.
 * <p>Sources (lab egg, see {@link #ofSample}):
 * <ul>
 *   <li>forced edits: 1 per edit point, max 30 (Workbench: 1 per edited letter; Mutation Chamber: 6 per run;
 *       Race Generator: 3 per race change)</li>
 *   <li>hybrid: half of the species distance (100 - clade compatibility): 10 same clade ... 35 theropod x ornithischian</li>
 *   <li>low purity: (100 - integrity) / 4, max 25; foreign letters x2, max 20; letters guessed for gaps x2, max 20</li>
 *   <li>mutation already written in the DNA: mild 3, moderate 8, aberration 15</li>
 *   <li>2.0.22: impure DNA: (100 - purity) / 5, max 15</li>
 *   <li>2.0.75: genes of living animals: 3 to 10 each by the distance of the donor, and 14 for each one over three ({@link ExtraGenes})</li>
 * </ul>
 * Bred egg ({@link #ofBreeding}): siblings 25, parent x child 35, plus each parent's mutation (as above).
 * <p>At hatching: dead egg chance 0% up to 30 stress, then rising to 60% at 100. Chance that the mutation gets
 * one level worse (none -> mild -> moderate -> aberration): 0% up to 20 stress, then rising to 50% at 100.
 */
public final class GeneticStress {
    public static final int DEATH_FROM = 30;
    public static final int DEATH_MAX = 60;
    public static final int ESCALATE_FROM = 20;
    public static final int ESCALATE_MAX = 50;
    public static final int SIBLINGS = 25;
    public static final int PARENT_CHILD = 35;

    private GeneticStress() {}

    public static int clamp(int value) {
        return Math.max(0, Math.min(100, value));
    }

    /** Stress of an egg made in the lab from {@code data}; {@code guessed} letters were filled at random. */
    public static int ofSample(SampleData data, int guessed) {
        int stress = Math.min(30, data.edits());
        stress += hybridStress(data);
        stress += Math.min(25, (100 - Math.max(0, Math.min(100, data.integrity()))) / 4);
        stress += Math.min(20, data.foreign() * 2);
        stress += Math.min(20, guessed * 2);
        stress += com.ingen.ingengenes.lab.DnaPurity.stress(data.purityValue()); // 2.0.22
        stress += DinoMutation.byId(data.mutation()).severity.stress;
        stress += ExtraGenes.stress(ExtraGenes.parse(data.extras())); // 2.0.75
        return clamp(stress);
    }

    /** Gaps ('-') still open in a sample: the Embryo Calcifier would guess them. */
    public static int gaps(SampleData data) {
        if (!data.isSequenced()) return 0;
        String s = data.sequence();
        int n = Math.max(0, 72 - s.length());
        for (int i = 0; i < s.length(); i++) if (s.charAt(i) == '-') n++;
        return n;
    }

    /** Half the distance between the sample's species and the most distant species any of its genes came from. */
    public static int hybridStress(SampleData data) {
        if (!data.hasSpecies() || !DinoSpecies.exists(data.species())) return 0;
        int worst = 0;
        for (String origin : data.originArray()) {
            String sp = SampleData.originSpecies(origin);
            if (sp.isEmpty() || sp.equals(data.species()) || !DinoSpecies.exists(sp)) continue;
            int compat = GeneLab.hybridCompat(data.species(), sp);
            worst = Math.max(worst, 100 - compat);
        }
        return worst / 2;
    }

    /**
     * Stress of a bred egg. {@code motherParents} / {@code fatherParents} are each parent's own parents (names,
     * "" if wild); {@code motherName} / {@code fatherName} the parents' names.
     */
    public static int ofBreeding(String motherName, String fatherName, String[] motherParents, String[] fatherParents,
                                 DinoMutation motherMut, DinoMutation fatherMut) {
        int stress = 0;
        boolean siblings = !motherParents[0].isEmpty() && motherParents[0].equals(fatherParents[0])
                && motherParents[1].equals(fatherParents[1]);
        boolean parentChild = (!motherName.isEmpty() && (motherName.equals(fatherParents[0]) || motherName.equals(fatherParents[1])))
                || (!fatherName.isEmpty() && (fatherName.equals(motherParents[0]) || fatherName.equals(motherParents[1])));
        if (parentChild) stress += PARENT_CHILD;
        else if (siblings) stress += SIBLINGS;
        stress += motherMut.severity.stress + fatherMut.severity.stress;
        return clamp(stress);
    }

    /** Chance (0-100) that an egg with this stress is dead when it should hatch. */
    public static int deathChance(int stress) {
        if (stress <= DEATH_FROM) return 0;
        return Math.round((stress - DEATH_FROM) / (float) (100 - DEATH_FROM) * DEATH_MAX);
    }

    /** Chance (0-100) that the hatchling's mutation gets one severity level worse. */
    public static int escalateChance(int stress) {
        if (stress <= ESCALATE_FROM) return 0;
        return Math.round((stress - ESCALATE_FROM) / (float) (100 - ESCALATE_FROM) * ESCALATE_MAX);
    }

    public enum Level {
        LOW("low", ChatFormatting.GREEN), MEDIUM("medium", ChatFormatting.YELLOW),
        HIGH("high", ChatFormatting.GOLD), CRITICAL("critical", ChatFormatting.DARK_RED);

        public final String id;
        public final ChatFormatting color;

        Level(String id, ChatFormatting color) {
            this.id = id;
            this.color = color;
        }
    }

    /** 0-24 low, 25-49 medium, 50-74 high, 75+ critical. */
    public static Level level(int stress) {
        return stress >= 75 ? Level.CRITICAL : stress >= 50 ? Level.HIGH : stress >= 25 ? Level.MEDIUM : Level.LOW;
    }

    /** "Genetic stress: 42% (medium)" in the level's colour. */
    public static MutableComponent describe(int stress, boolean predicted) {
        Level level = level(stress);
        return Component.translatable(predicted ? "tooltip.ingen_genes.stress.predicted" : "tooltip.ingen_genes.stress",
                stress, Component.translatable("stress.ingen_genes." + level.id)).withStyle(level.color);
    }

    /** Odds line under the stress: "Dead egg 17% · worse mutation 30%". */
    public static MutableComponent odds(int stress) {
        return Component.translatable("tooltip.ingen_genes.stress.odds", deathChance(stress), escalateChance(stress))
                .withStyle(ChatFormatting.DARK_GRAY);
    }

    /** Result of hatching a stressed egg. */
    public record Hatch(boolean dead, DinoEggData egg, boolean worse) {}

    /**
     * Rolls the hatch and tells every player within 16 blocks what happened (dead egg, or a worse mutation).
     * Spawns smoke and plays a sound for a dead egg. Returns the outcome; the caller spawns the hatchling if alive.
     */
    public static Hatch hatchAndReport(net.minecraft.server.level.ServerLevel level, net.minecraft.core.BlockPos pos,
                                       DinoEggData egg) {
        Hatch hatch = roll(egg, level.getRandom());
        Component species = Component.translatable("entity.ingen_genes." + egg.species());
        Component msg = null;
        if (hatch.dead()) {
            level.sendParticles(net.minecraft.core.particles.ParticleTypes.LARGE_SMOKE, pos.getX() + 0.5D, pos.getY() + 1.0D,
                    pos.getZ() + 0.5D, 14, 0.3D, 0.2D, 0.3D, 0.01D);
            level.playSound(null, pos, net.minecraft.sounds.SoundEvents.TURTLE_EGG_BREAK,
                    net.minecraft.sounds.SoundSource.BLOCKS, 1.0F, 0.6F);
            msg = Component.translatable("message.ingen_genes.egg_dead", species, egg.stress()).withStyle(ChatFormatting.RED);
        } else if (hatch.worse()) {
            msg = Component.translatable("message.ingen_genes.egg_worse", species,
                    DinoMutation.byId(hatch.egg().mutation()).describe()).withStyle(ChatFormatting.LIGHT_PURPLE);
        }
        if (msg != null) {
            for (net.minecraft.server.level.ServerPlayer player : level.players()) {
                if (player.blockPosition().closerThan(pos, 16.0D)) player.sendSystemMessage(msg);
            }
        }
        return hatch;
    }

    /** Rolls death and mutation escalation for an egg about to hatch. */
    public static Hatch roll(DinoEggData egg, RandomSource random) {
        int stress = egg.stress();
        if (random.nextInt(100) < deathChance(stress)) return new Hatch(true, egg, false);
        java.util.Set<ExtraGene> genes = ExtraGenes.parse(egg.extras());
        boolean guarded = genes.contains(ExtraGene.ANTI_TUMOUR), whole = genes.contains(ExtraGene.LONG_HEALTH); // 2.0.75: broken cells are weeded out; 2.0.77: or hardly ever break
        if (random.nextInt(100) < escalateChance(stress) && !(guarded && random.nextInt(4) != 0) && !(whole && random.nextBoolean())) {
            DinoMutation now = DinoMutation.byId(egg.mutation());
            DinoMutation worse = now.escalate(random);
            if (worse != now) return new Hatch(false, egg.withMutation(worse), true);
        }
        return new Hatch(false, egg, false);
    }
}
