package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.Shock;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.animal.Salmon;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;
import java.util.EnumSet;

/**
 * 2.0.78: the whole life of a fish (GeneAnimal.aquatic without LivingHabits.Dive.seabed). It always goes where its nose points and turns only so many degrees a tick (Dive.yaw), keeps off walls,
 * bottom and surface, hunts, flees, comes to food, finds a partner, keeps to its school. Large hunters (Dive.blood) smell a wounded animal from afar, come from below and break through the surface.
 * An electric eel (Dive.volts) comes up for air, rests by day, makes hidden prey twitch with two pulses, stuns it, bends round strong prey and leaps out of the water at whoever hurts it.
 * Danios (Dive.alarm) keep together, scatter and freeze when one is hurt, and court at first light.
 * A blind cavefish (GeneAnimalEntity.blind) never stops, follows the walls and comes to whatever stirs the water.
 * On land it beats about until it falls back into the water.
 */
public class LivingFinGoal extends Goal {
    private enum Mode { CRUISE, PAUSE, HUNT, STRIKE, MEAL, THREAT, LEAVE, FLEE, FOOD, PAIR, LIMP, BREATHE, REST, PROBE, ZAP, COIL, LEAP, FREEZE, COURT, GRAZE, LURE }

    private final GeneAnimalEntity animal;
    private final LivingHabits.Dive how;
    private Mode mode = Mode.CRUISE;
    private int ticks, last = 100, together, threatAgain, blocked, veer;
    private double pace;
    private boolean airborne;
    /** Electric eel: next breath, organs charged again, prey that is stunned already. */
    private int breath = -1, charged, restAgain, held;
    private boolean gulping, stunned;
    private Vec3 aim;
    private LivingEntity other;
    private ItemStack food = new ItemStack(Items.COD);

    public LivingFinGoal(GeneAnimalEntity animal, LivingHabits.Dive how) {
        this.animal = animal;
        this.how = how;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    @Override
    public boolean canUse() { return animal.isAlive() && !animal.isPassenger(); }

    @Override
    public boolean canContinueToUse() { return canUse(); }

    @Override
    public void start() { turn(Mode.CRUISE, 0); }

    @Override
    public void stop() {
        animal.diving = false;
        animal.setDinoAction(DinoAnimations.ACT_NONE);
    }

    private void turn(Mode to, int time) {
        mode = to;
        ticks = 0;
        last = time;
        animal.setDinoAction(switch (to) {
            case STRIKE, FLEE -> DinoAnimations.ACT_RUSH;
            case MEAL -> DinoAnimations.ACT_EAT;
            case THREAT -> DinoAnimations.ACT_DISPLAY;
            case LIMP -> DinoAnimations.ACT_TONIC;
            case PAUSE -> how.school > 0.0D && animal.getRandom().nextInt(3) == 0 ? DinoAnimations.ACT_SNIFF : DinoAnimations.ACT_NONE;
            case REST -> DinoAnimations.ACT_DIVE;
            case PROBE -> DinoAnimations.ACT_SNIFF;
            case ZAP -> DinoAnimations.ACT_ZAP;
            case COIL -> DinoAnimations.ACT_COIL;
            case LEAP -> DinoAnimations.ACT_LUNGE;
            default -> DinoAnimations.ACT_DIVE;
        });
    }

    private boolean water(BlockPos p) { return animal.level().getFluidState(p).is(FluidTags.WATER); }

    private Vec3 middle() { return animal.position().add(0.0D, animal.getBbHeight() * 0.5D, 0.0D); }

    private Vec3 ahead() { return Vec3.directionFromRotation(0.0F, animal.getYRot()); }

    /** Where its mouth is. */
    private Vec3 mouth() { return middle().add(ahead().scale(animal.getBbWidth() * how.nose)); }

    @Override
    public void tick() {
        ticks++;
        if (!(animal.level() instanceof ServerLevel level)) return;
        if (airborne) {
            fall(level);
            return;
        }
        if (!animal.isInWater()) {
            strand();
            return;
        }
        animal.diving = true;
        if (animal.dinoAction() == DinoAnimations.ACT_FLOP) turn(Mode.CRUISE, 0);
        if (animal.limp()) {
            if (mode != Mode.LIMP) turn(Mode.LIMP, 0);
        } else if (mode == Mode.LIMP) turn(Mode.CRUISE, 0);
        else mind(level);
        switch (mode) {
            case CRUISE, LEAVE -> {
                if (mode == Mode.CRUISE && animal.blind()) feel();
                else if (aim == null || ticks > last || reached(aim)) {
                    if (mode == Mode.LEAVE && ticks > last) turn(Mode.CRUISE, 0);
                    if (mode == Mode.CRUISE && !how.ram && !animal.blind() && aim != null && animal.getRandom().nextInt(2) == 0) {
                        turn(Mode.PAUSE, how.school > 0.0D ? 15 + animal.getRandom().nextInt(35) : 30 + animal.getRandom().nextInt(90));
                        aim = null;
                        break;
                    }
                    wander(mode == Mode.LEAVE ? other : null);
                }
                steer(aim, how.cruise * hurry, animal.blind() && mode == Mode.CRUISE ? agile : 1.0F);
            }
            case PAUSE -> {
                drift();
                if (ticks > last) turn(Mode.CRUISE, 0);
            }
            case HUNT -> hunt(level);
            case STRIKE -> strike(level);
            case MEAL -> {
                steer(middle().add(ahead().scale(3.0D)), how.cruise * 0.4D, 1.0F);
                if (ticks % 8 == 0) crumbs(level);
                if (ticks > last) {
                    animal.heal(6.0F);
                    turn(Mode.CRUISE, 0);
                }
            }
            case THREAT -> threaten();
            case FLEE -> {
                if (aim == null || reached(aim)) wander(other);
                steer(aim, how.burst * 0.8D, 2.0F);
                if (ticks > last && !animal.frightened()) {
                    aim = null;
                    if (how.alarm && !animal.blind()) turn(Mode.FREEZE, 80 + animal.getRandom().nextInt(80));
                    else turn(Mode.CRUISE, 0);
                }
            }
            case FREEZE -> {
                if (!sink(0.35D)) {
                    drift();
                    animal.setDinoAction(DinoAnimations.ACT_ALERT);
                }
                if (ticks > last) turn(Mode.CRUISE, 0);
            }
            case COURT -> court();
            case GRAZE -> {
                if (!sink(0.2D)) {
                    animal.setDinoAction(DinoAnimations.ACT_SNIFF);
                    steer(middle().add(ahead().yRot((float) Math.sin(ticks * 0.05D) * 0.5F).scale(1.5D)), how.cruise * 0.45D, 0.6F);
                    if (ticks % 16 == 0) dust(level);
                } else animal.setDinoAction(DinoAnimations.ACT_DIVE);
                if (ticks > last) turn(Mode.CRUISE, 0);
            }
            case LURE -> lure(level);
            case FOOD -> {
                if (aim == null || ticks > last) turn(Mode.CRUISE, 0);
                else if (reached(aim)) circle(aim, 2.0D + animal.getBbWidth());
                else steer(aim, how.cruise, 1.5F);
            }
            case PAIR -> pair(level);
            case BREATHE -> breathe(level);
            case REST -> rest(level);
            case PROBE -> probe(level);
            case ZAP -> {
                drift();
                if (ticks > last) turn(other != null && other.isAlive() && other.isInWater() && stunned ? Mode.STRIKE : Mode.LEAVE, stunned ? 60 : 100);
            }
            case COIL -> coil(level);
            case LEAP -> {
                if (ticks > last) turn(Mode.LEAVE, 100);
            }
            case LIMP -> animal.setDeltaMovement(animal.getDeltaMovement().multiply(0.85D, 0.0D, 0.85D).add(0.0D, animal.onGround() ? 0.0D : -0.004D, 0.0D));
        }
    }

    // ---- what to do
    private void mind(ServerLevel level) {
        if (how.volts > 0.0F && volts(level)) return;
        if (mode != Mode.FLEE && (animal.frightened() || animal.getHealth() < animal.getMaxHealth() * 0.3F && animal.getLastHurtByMob() != null && animal.tickCount - animal.getLastHurtByMobTimestamp() < 100)) {
            other = animal.getLastHurtByMob();
            if (how.alarm && animal.scaredBy instanceof LivingEntity e) other = e;
            aim = null;
            turn(Mode.FLEE, how.alarm ? 25 : 80);
            return;
        }
        if (mode == Mode.FLEE || mode == Mode.STRIKE || mode == Mode.MEAL || mode == Mode.FREEZE || (ticks + animal.getId()) % 10 != 0) return;
        long now = level.getGameTime();
        LivingEntity by = animal.getLastHurtByMob();
        if (by != null && by.isAlive() && how.blood && !animal.isBaby() && animal.tickCount - animal.getLastHurtByMobTimestamp() < 100 && by.isInWater() && worth(by)) {
            if (mode != Mode.HUNT || other != by) {
                other = by;
                turn(Mode.HUNT, 300);
            }
            return;
        }
        if (mode == Mode.HUNT || mode == Mode.LEAVE || mode == Mode.BREATHE) return;
        if (animal.isInLove() && mode != Mode.PAIR) {
            other = level.getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(24.0D, 12.0D, 24.0D), g -> g != animal && animal.canMate(g)).stream().min(Comparator.comparingDouble(animal::distanceToSqr)).orElse(null);
            if (other != null) {
                together = 0;
                turn(Mode.PAIR, 600);
            }
        }
        if (mode == Mode.PAIR || food(level, now)) return;
        if (!animal.isBaby() && how.blood) { // the smell of blood counts more than hunger
            LivingEntity hurt = level.getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(28.0D, 16.0D, 28.0D), e -> e.isInWater() && worth(e) && bleeds(e)).stream().min(Comparator.comparingDouble(animal::distanceToSqr)).orElse(null);
            if (hurt != null) {
                other = hurt;
                turn(Mode.HUNT, 400);
                return;
            }
        }
        if (how.volts > 0.0F && animal.packPrey != null) { // another one has found something
            other = animal.packPrey;
            animal.packPrey = null;
            if (other.isAlive() && other.isInWater() && !animal.isBaby()) {
                stunned = false;
                turn(Mode.HUNT, 300);
                return;
            }
        }
        if (!animal.isBaby() && how.prey != null && now >= animal.fedUntil && (mode != Mode.REST || animal.getRandom().nextInt(6) == 0)) {
            LivingEntity prey = level.getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(how.sight, 10.0D, how.sight), e -> e.isInWater() && !e.hasCustomName() && how.prey.test(e) && animal.hasLineOfSight(e)).stream()
                    .min(Comparator.comparingDouble(animal::distanceToSqr)).orElse(null);
            if (prey != null) {
                other = prey;
                stunned = false;
                if (how.volts > 0.0F && animal.getVariant() == com.ingen.ingengenes.genetics.DinoVariant.DESERT_130002) for (GeneAnimalEntity g : level.getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(16.0D, 8.0D, 16.0D), g -> g != animal && g.kind() == animal.kind() && !g.isBaby())) g.packPrey = prey;
                turn(Mode.HUNT, 400);
                return;
            }
        }
        if ((how.blood || how.volts > 0.0F && charged == 0) && mode == Mode.CRUISE && animal.tickCount > threatAgain && now >= animal.trustUntil && !animal.isBaby()) { // somebody swims about right in front of it
            Player p = level.getNearestPlayer(animal, animal.getBbWidth() + 2.5D);
            if (p != null && p.isInWater() && worth(p) && !p.isShiftKeyDown()) {
                other = p;
                turn(Mode.THREAT, 70);
                return;
            }
        }
        if (animal.blind() && (mode == Mode.CRUISE || mode == Mode.GRAZE) && stirred(level)) return;
        if (how.grazes && mode == Mode.CRUISE && !animal.frightened() && animal.getRandom().nextInt(animal.blind() ? 40 : 70) == 0) {
            turn(Mode.GRAZE, 100 + animal.getRandom().nextInt(160));
            return;
        }
        if (how.alarm && !animal.blind() && mode != Mode.COURT && now >= animal.trustUntil) { // too close, and not on tiptoe
            Player p = level.getNearestPlayer(animal, 2.2D);
            if (p != null && !p.isSpectator() && !p.isShiftKeyDown() && p.getKnownMovement().horizontalDistanceSqr() > 1.0E-3D) {
                other = p;
                aim = null;
                turn(Mode.FLEE, 12);
                return;
            }
        }
        if (how.volts == 0.0F && how.rests && !animal.blind() && (mode == Mode.CRUISE || mode == Mode.PAUSE) && restful(level) && animal.tickCount > restAgain) {
            aim = null;
            turn(Mode.REST, 900 + animal.getRandom().nextInt(900));
            return;
        }
        if (how.courts && mode == Mode.CRUISE && animal.isMale() && !animal.isBaby() && dawn(level) && animal.getRandom().nextInt(12) == 0) {
            LivingEntity she = level.getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(8.0D), g -> g.kind() == animal.kind() && !g.isMale() && !g.isBaby() && g.isInWater()).stream().min(Comparator.comparingDouble(animal::distanceToSqr)).orElse(null);
            if (she != null) {
                other = she;
                turn(Mode.COURT, 160 + animal.getRandom().nextInt(120));
                return;
            }
        }
        if (mode == Mode.CRUISE && how.school > 0.0D && !animal.blind()) school(level);
    }

    // ---- without eyes
    private net.minecraft.world.entity.Entity stir;
    private int ignored = -1, ignoredUntil;
    private boolean nibbles;

    /** Feels every movement in the water: a large body sends it away, anything small draws it on. True = there is something. */
    private boolean stirred(ServerLevel level) {
        double best = 100.0D;
        net.minecraft.world.entity.Entity found = null;
        for (net.minecraft.world.entity.Entity e : level.getEntities(animal, animal.getBoundingBox().inflate(9.0D), e -> e.isInWater() && !e.isSpectator() && !(e instanceof GeneAnimalEntity g && g.kind() == animal.kind()))) {
            if (e.getId() == ignored && animal.tickCount < ignoredUntil || e.isSteppingCarefully() || e.getKnownMovement().lengthSqr() < 1.6E-3D && !(e instanceof net.minecraft.world.entity.projectile.FishingHook)) continue;
            double d = animal.distanceToSqr(e);
            if (e.getBbWidth() > 1.3F) {
                if (d > 30.0D || !(e instanceof LivingEntity big)) continue;
                other = big;
                aim = null;
                turn(Mode.FLEE, 40);
                return true;
            }
            if (d < best) {
                best = d;
                found = e;
            }
        }
        if (found == null) return false;
        stir = found;
        nibbles = false;
        turn(Mode.LURE, 160);
        return true;
    }

    /** Straight to where the water moves, a little nibble, and on it goes. */
    private void lure(ServerLevel level) {
        if (stir == null || stir.isRemoved() || !stir.isInWater() || ticks > last) {
            if (stir != null) {
                ignored = stir.getId();
                ignoredUntil = animal.tickCount + 300;
            }
            stir = null;
            turn(Mode.CRUISE, 0);
            return;
        }
        Vec3 at = stir.position().add(0.0D, stir.getBbHeight() * 0.4D, 0.0D);
        if (!nibbles && mouth().distanceTo(at) < 0.35D + stir.getBbWidth() * 0.6D) {
            nibbles = true;
            ticks = 0;
            last = 24;
            animal.setDinoAction(DinoAnimations.ACT_EAT);
            animal.playSound(SoundEvents.GENERIC_EAT, 0.25F, 1.8F);
        }
        if (nibbles) {
            drift();
            animal.setYRot(Mth.approachDegrees(animal.getYRot(), (float) (Mth.atan2(at.z - animal.getZ(), at.x - animal.getX()) * Mth.RAD_TO_DEG) - 90.0F, 8.0F));
            animal.yBodyRot = animal.yHeadRot = animal.getYRot();
        } else steer(at, how.cruise * 1.8D, 1.8F);
    }

    private double height = 0.5D;
    private int lost;
    private float agile = 0.8F;

    /** Along the wall, always the same side to it, now higher, now lower; where there is none it looks for one. */
    private void feel() {
        Vec3 from = middle(), nose = ahead();
        float s = animal.getId() % 2 == 0 ? 1.0F : -1.0F;
        double side = open(from, 80.0F * s, 2.6D), front = open(from, 0.0F, 1.6D);
        float bend = 0.0F;
        agile = 0.25F;
        if (front < 1.1D) {
            bend = -80.0F * s;
            agile = 0.9F;
        } else if (side < 0.5D) bend = -22.0F * s;
        else if (side < 2.5D) bend = side > 0.9D ? 26.0F * s : 0.0F;
        else if (lost < 60) bend = 34.0F * s; // round a corner
        lost = side < 2.5D ? 0 : lost + 1;
        if (lost > 60 && lost % 60 < 20) bend = (lost / 60 % 2 == 0 ? 1 : -1) * 40.0F;
        if (animal.getRandom().nextInt(120) == 0) height = animal.getRandom().nextDouble();
        double top = surface(from), low = from.y - depth(from), y = Mth.lerp(height, low + 0.3D, Math.min(top - 0.3D, low + how.deep));
        aim = from.add(nose.yRot(-bend * Mth.DEG_TO_RAD).scale(1.5D)).add(0.0D, Mth.clamp(y - from.y, -0.4D, 0.4D), 0.0D);
    }

    private void dust(ServerLevel level) {
        Vec3 m = mouth();
        BlockPos p = BlockPos.containing(m.x, animal.getY() - 0.4D, m.z);
        net.minecraft.world.level.block.state.BlockState s = level.getBlockState(p);
        if (!s.isAir() && s.getFluidState().isEmpty()) level.sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK, s), m.x, p.getY() + 1.05D, m.z, 3, 0.08D, 0.02D, 0.08D, 0.02D);
    }

    private boolean restful(ServerLevel level) { return level.isDay() == LivingHabits.of(animal.kind()).nocturnal; }

    /** First light: the hour at which danios spawn. */
    private static boolean dawn(ServerLevel level) {
        long t = level.getDayTime() % 24000L;
        return t > 23000L || t < 1500L;
    }

    /** Close beside her, every fin spread, quivering. */
    private void court() {
        if (other == null || !other.isAlive() || !other.isInWater() || ticks > last) {
            turn(Mode.CRUISE, 0);
            return;
        }
        Vec3 nose = Vec3.directionFromRotation(0.0F, other.getYRot()), at = other.position().add(0.0D, other.getBbHeight() * 0.5D, 0.0D).add(new Vec3(-nose.z, 0.0D, nose.x).scale((animal.getId() % 2 == 0 ? 1.0D : -1.0D) * animal.getBbWidth())).add(nose.scale(0.15D));
        double d = middle().distanceTo(at);
        if (d > 0.35D) steer(at.add(nose.scale(0.3D)), how.cruise * Mth.clamp(d * 1.6D, 1.2D, 2.6D), 2.5F);
        else {
            animal.setDeltaMovement(other.getDeltaMovement().add(at.subtract(middle()).scale(0.1D)));
            animal.setYRot(Mth.approachDegrees(animal.getYRot(), other.getYRot(), 12.0F));
            animal.yBodyRot = animal.yHeadRot = animal.getYRot();
        }
        animal.setDinoAction(d < 0.8D ? DinoAnimations.ACT_DISPLAY : DinoAnimations.ACT_DIVE);
    }

    /** Down until it hangs so far over the ground; true = still on its way. */
    private boolean sink(double over) {
        Vec3 m = middle();
        double gap = depth(m) - animal.getBbHeight() * 0.5D;
        if (gap < over + 0.3D) return false;
        steer(m.add(ahead().scale(1.2D)).add(0.0D, over - gap, 0.0D), how.cruise * 1.2D, 1.0F);
        return true;
    }

    /** Not its own kind, nobody who cannot be hurt, nobody in armour of peace. */
    private boolean worth(LivingEntity e) {
        if (e == animal || !e.isAlive() || e instanceof GeneAnimalEntity g && g.kind() == animal.kind()) return false;
        return !(e instanceof Player p) || !p.isCreative() && !p.isSpectator() && animal.level().getDifficulty() != net.minecraft.world.Difficulty.PEACEFUL;
    }

    /** Has just been wounded, or is so badly hurt that it leaves a trail. */
    private static boolean bleeds(LivingEntity e) {
        if (e instanceof net.minecraft.world.entity.monster.Monster && e.isInvertedHealAndHarm()) return false; // nothing flows out of the dead
        return e.getHealth() < e.getMaxHealth() && (e.getLastDamageSource() != null && !e.getLastDamageSource().is(net.minecraft.tags.DamageTypeTags.IS_DROWNING) || e.getHealth() < e.getMaxHealth() * 0.5F);
    }

    private boolean food(ServerLevel level, long now) {
        ItemEntity i = level.getEntitiesOfClass(ItemEntity.class, animal.getBoundingBox().inflate(10.0D, 6.0D, 10.0D), e -> e.isInWater() && animal.isFood(e.getItem())).stream().min(Comparator.comparingDouble(animal::distanceToSqr)).orElse(null);
        if (i != null) {
            if (mouth().distanceTo(i.position()) < 0.6D + animal.getBbWidth() * 0.5D) {
                food = i.getItem().copyWithCount(1);
                i.getItem().shrink(1);
                if (i.getItem().isEmpty()) i.discard();
                animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
                animal.fedUntil = now + 4000L;
                turn(Mode.MEAL, 30);
            } else {
                aim = i.position();
                if (mode != Mode.FOOD) turn(Mode.FOOD, 200);
            }
            return true;
        }
        Player p = level.getNearestPlayer(animal, 12.0D);
        if (p != null && !p.isSpectator() && p.isInWater() && (animal.isFood(p.getMainHandItem()) || animal.isFood(p.getOffhandItem()))) {
            Vec3 at = p.position().add(0.0D, 0.6D, 0.0D);
            aim = animal.distanceTo(p) < animal.getBbWidth() + 2.0D && how.ram ? round(at, animal.getBbWidth() + 1.6D) : at.subtract(at.subtract(middle()).normalize().scale(animal.getBbWidth() * how.nose + 0.6D));
            if (mode != Mode.FOOD) turn(Mode.FOOD, 200);
            else ticks = 0;
            return true;
        }
        return false;
    }

    /** Electric eel: what comes before everything else. True = nothing more to decide now. */
    private boolean volts(ServerLevel level) {
        if (charged > 0) charged--;
        if (breath < 0) breath = animal.tickCount + 200 + animal.getRandom().nextInt(how.gulps);
        if (animal.tickCount % 100 == 0 && mode != Mode.REST) { // the weak pulses with which it feels its way
            Shock.rods(level, animal.blockPosition(), 2);
            level.sendParticles(ParticleTypes.ELECTRIC_SPARK, animal.getX(), animal.getY() + 0.15D, animal.getZ(), 2, 0.3D, 0.1D, 0.3D, 0.05D);
        }
        if (mode == Mode.ZAP || mode == Mode.LEAP || mode == Mode.COIL || mode == Mode.PROBE) return true;
        LivingEntity by = animal.getLastHurtByMob();
        if (by != null && by.isAlive() && charged == 0 && !animal.isBaby() && animal.tickCount - animal.getLastHurtByMobTimestamp() < 20 && worth(by)) {
            double d = animal.distanceTo(by);
            if (by.isInWater() && d < 6.0D) {
                other = by;
                stunned = false;
                zap(by, how.volts, 60);
                return true;
            }
            if (!by.isInWater() && middle().subtract(by.position()).horizontalDistance() < 4.5D && Math.abs(by.getY() - surface(middle())) < 2.5D) {
                other = by;
                leap(level, by);
                return true;
            }
        }
        if (animal.tickCount > breath && (mode == Mode.CRUISE || mode == Mode.PAUSE || mode == Mode.REST || mode == Mode.LEAVE)) {
            Vec3 m = middle();
            aim = new Vec3(m.x, surface(m), m.z).add(ahead().scale(3.0D));
            gulping = false;
            turn(Mode.BREATHE, 300);
            return true;
        }
        if (how.rests && mode == Mode.CRUISE && level.isDay() && animal.tickCount > restAgain && animal.tickCount % 40 == 0 && animal.level().getNearestPlayer(animal, 3.0D) == null) {
            aim = null;
            turn(Mode.REST, 900 + animal.getRandom().nextInt(900));
            return true;
        }
        return false;
    }

    /** Full strength: whoever is in the water near it cannot move for a while. */
    private void zap(LivingEntity target, float damage, int stun) {
        turn(Mode.ZAP, 14);
        charged = 100;
        Shock.discharge(animal, target, 5.0D, damage * strength(), stun, e -> e instanceof GeneAnimalEntity g && g.kind() == animal.kind());
    }

    private float strength() { return animal.getVariant() == com.ingen.ingengenes.genetics.DinoVariant.DESERT_130002 ? 1.4F : 1.0F; } // 860 volts against 570

    /** Straight out of the water, chin forward. The shock goes off when it touches (fall). */
    private void leap(ServerLevel level, LivingEntity target) {
        turn(Mode.LEAP, 60);
        charged = 100;
        stunned = false;
        airborne = true;
        animal.diving = true;
        Vec3 way = target.position().subtract(animal.position()).multiply(1.0D, 0.0D, 1.0D);
        animal.setYRot((float) (Mth.atan2(way.z, way.x) * Mth.RAD_TO_DEG) - 90.0F);
        animal.yBodyRot = animal.yHeadRot = animal.getYRot();
        double d = way.horizontalDistance(), up = Mth.clamp(surface(middle()) - animal.getY() + target.getY() + 0.4D - surface(middle()), 0.3D, 3.0D);
        way = way.normalize().scale(Mth.clamp(d / 9.0D, 0.08D, 0.5D));
        animal.setDeltaMovement(way.x, Math.sqrt(2.0D * 0.045D * up) + 0.12D, way.z);
        animal.hasImpulse = true;
        splash(level, 25);
    }

    /** Up to the surface, nose out, a mouthful of air. */
    private void breathe(ServerLevel level) {
        Vec3 m = middle();
        if (!gulping && surface(m) - animal.getY() - animal.getBbHeight() < 0.12D) {
            gulping = true;
            ticks = 0;
            last = 40;
            animal.setDinoAction(DinoAnimations.ACT_GULP);
        }
        if (gulping) {
            Vec3 v = animal.getDeltaMovement(), nose = ahead();
            animal.setDeltaMovement(v.x * 0.8D + nose.x * 0.002D, (surface(m) - 0.06D - animal.getY() - animal.getBbHeight()) * 0.2D, v.z * 0.8D + nose.z * 0.002D);
            pace *= 0.8D;
            if (ticks == 14) {
                animal.playSound(SoundEvents.BUBBLE_COLUMN_BUBBLE_POP, 0.7F, 0.8F);
                Vec3 at = mouth();
                level.sendParticles(ParticleTypes.SPLASH, at.x, surface(m) + 0.05D, at.z, 6, 0.1D, 0.0D, 0.1D, 0.0D);
            }
        } else {
            if (ticks % 20 == 0) aim = new Vec3(m.x, surface(m), m.z).add(ahead().scale(2.0D));
            steer(aim, how.cruise, 1.0F);
        }
        if (ticks > last) {
            breath = animal.tickCount + how.gulps - 400 + animal.getRandom().nextInt(800);
            turn(Mode.CRUISE, 0);
        }
    }

    /** Down to the ground, there it lies: by day, or by night (LivingHabits.nocturnal). */
    private void rest(ServerLevel level) {
        Vec3 m = middle();
        double gap = depth(m) - animal.getBbHeight() * 0.5D;
        if (how.volts == 0.0F) { // hangs a little over the ground, tail down
            if (!sink(0.25D)) {
                drift();
                animal.setDinoAction(DinoAnimations.ACT_REST);
            } else animal.setDinoAction(DinoAnimations.ACT_DIVE);
            if (ticks > last || !restful(level)) {
                restAgain = animal.tickCount + 100 + animal.getRandom().nextInt(200);
                turn(Mode.CRUISE, 0);
            }
            return;
        }
        boolean lies = gap < 0.12D;
        if (!lies && animal.dinoAction() == DinoAnimations.ACT_DIVE) steer(m.add(ahead().scale(2.0D)).add(0.0D, -Math.min(gap, 3.0D), 0.0D), how.cruise * 0.7D, 1.0F);
        else {
            Vec3 v = animal.getDeltaMovement();
            animal.setDeltaMovement(v.x * 0.7D, -0.01D, v.z * 0.7D);
            pace = 0.0D;
            animal.setDinoAction(DinoAnimations.ACT_REST);
        }
        if (ticks > last || !level.isDay()) {
            restAgain = animal.tickCount + 600 + animal.getRandom().nextInt(1200);
            turn(Mode.CRUISE, 0);
        }
    }

    /** Two pulses: hidden prey twitches and gives itself away; then a volley, and it is stiff. */
    private void probe(ServerLevel level) {
        if (other == null || !other.isAlive() || !other.isInWater()) {
            turn(Mode.CRUISE, 0);
            return;
        }
        Vec3 at = other.position().add(0.0D, other.getBbHeight() * 0.5D, 0.0D);
        steer(at, how.cruise * 0.5D, 2.0F);
        if (ticks == 6 || ticks == 8) {
            other.setDeltaMovement(other.getDeltaMovement().add((animal.getRandom().nextDouble() - 0.5D) * 0.2D, 0.12D, (animal.getRandom().nextDouble() - 0.5D) * 0.2D));
            other.hurtMarked = true;
            level.sendParticles(ParticleTypes.ELECTRIC_SPARK, at.x, at.y, at.z, 4, 0.1D, 0.1D, 0.1D, 0.1D);
            animal.playSound(SoundEvents.LIGHTNING_BOLT_IMPACT, 0.12F, 2.0F);
        }
        if (ticks > 14) {
            stunned = true;
            boolean small = other.getBbWidth() < 0.6F;
            zap(other, small ? 0.0F : how.volts * 0.6F, 80);
            charged = 60;
        }
    }

    /** Head and tail, the two poles, on either side of it: the current through it is twice as strong. */
    private void coil(ServerLevel level) {
        if (other == null || !other.isAlive() || !other.isInWater() || ticks > last || animal.distanceTo(other) > 3.0D) {
            if (other != null && !other.isAlive()) {
                animal.fedUntil = level.getGameTime() + 9000L;
                turn(Mode.MEAL, 80);
            } else turn(Mode.LEAVE, 100);
            return;
        }
        animal.setDeltaMovement(animal.getDeltaMovement().scale(0.6D));
        pace = 0.0D;
        Vec3 nose = ahead(), side = new Vec3(-nose.z, 0.0D, nose.x), in = animal.position().add(nose.scale(0.25D)).add(side.scale(-0.3D)); // the middle of the ring
        other.setDeltaMovement(in.subtract(other.position()).scale(0.3D));
        other.hurtMarked = true;
        if (ticks % 12 == 4) {
            Shock.strike(level, animal, other, how.volts * 0.6F * strength(), 40);
            animal.playSound(SoundEvents.LIGHTNING_BOLT_IMPACT, 0.2F, 1.9F);
            Shock.rods(level, animal.blockPosition(), 3);
        }
    }

    private void hunt(ServerLevel level) {
        if (other == null || !other.isAlive() || !other.isInWater() || ticks > last || animal.distanceToSqr(other) > 1600.0D || other instanceof Player && !worth(other)) {
            if (other != null && other.isAlive()) animal.fedUntil = Math.max(animal.fedUntil, level.getGameTime() + 400L); // it got away
            turn(Mode.CRUISE, 0);
            return;
        }
        Vec3 at = other.position().add(0.0D, other.getBbHeight() * 0.5D, 0.0D);
        double under = depth(at);
        if (how.blood && other.getBbWidth() > 0.55F && under > 4.0D && ticks < 160) { // gets below it first
            Vec3 below = new Vec3(at.x, at.y - Math.min(9.0D, under - 1.0D), at.z);
            if (middle().subtract(below).horizontalDistance() > 3.0D || animal.getY() > at.y - 3.0D) {
                steer(below, how.cruise * 1.5D, 1.5F);
                return;
            }
            turn(Mode.STRIKE, 80);
        } else if (how.volts > 0.0F && !stunned && charged == 0) {
            if (animal.distanceTo(other) < 3.5D) turn(Mode.PROBE, 0);
            else steer(at, how.cruise * 1.6D, 1.5F);
        } else if (animal.distanceTo(other) < 4.0D + 30.0D * how.burst) turn(Mode.STRIKE, 70);
        else steer(at, how.cruise * 1.5D, 1.5F);
    }

    private boolean snapped;

    private void strike(ServerLevel level) {
        if (ticks == 1) snapped = false;
        if (other == null || !other.isAlive() || !other.isInWater() && middle().distanceTo(other.position()) > 5.0D || ticks > last) {
            turn(Mode.HUNT, 200);
            if (other == null || !other.isAlive()) turn(Mode.CRUISE, 0);
            return;
        }
        Vec3 at = other.position().add(0.0D, other.getBbHeight() * 0.5D, 0.0D);
        double d = mouth().distanceTo(at), reach = 0.75D + other.getBbWidth() * 0.5D + animal.getBbWidth() * 0.25D;
        if (!snapped && d < reach + how.burst * animalHit()) {
            snapped = true;
            animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        }
        if (d < reach) {
            bite(level);
            return;
        }
        steer(at.add(other.getDeltaMovement().scale(2.0D)), how.burst * (animal.isBaby() ? 0.6D : 1.0D), 2.5F);
        double up = animal.getDeltaMovement().y;
        if (how.leaps && !animal.isBaby() && up > how.burst * 0.55D && surface(middle()) - middle().y < animal.getBbHeight() * 0.7D && sky()) breach(level);
    }

    private int animalHit() { return LivingHabits.of(animal.kind()).hitTicks; }

    private void bite(ServerLevel level) {
        if (!snapped) animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        LivingEntity e = other;
        if (how.prey != null && how.prey.test(e) && e.getBbWidth() < animal.getBbWidth() * 0.8F && !(e instanceof Player) && !e.hasCustomName()) { // in one piece
            food = new ItemStack(e instanceof Salmon ? Items.SALMON : e instanceof net.minecraft.world.entity.animal.Squid ? Items.INK_SAC : Items.COD);
            if (e instanceof GeneAnimalEntity g && g.kind().aquatic() && LivingHabits.of(g.kind()).dive.alarm) g.alarmSchool(animal);
            e.discard();
            crumbs(level);
            animal.playSound(SoundEvents.GENERIC_EAT, 0.8F, how.blood ? 0.6F : 1.5F);
            animal.fedUntil = level.getGameTime() + 5000L + animal.getRandom().nextInt(5000);
            other = null;
            turn(Mode.MEAL, 50);
            return;
        }
        animal.playSound(SoundEvents.PHANTOM_BITE, 1.0F, 0.6F);
        boolean hit = animal.doHurtTarget(e);
        if (hit) level.sendParticles(ParticleTypes.DAMAGE_INDICATOR, e.getX(), e.getY() + e.getBbHeight() * 0.5D, e.getZ(), 6, 0.3D, 0.3D, 0.3D, 0.1D);
        if (!e.isAlive()) {
            animal.fedUntil = level.getGameTime() + 12000L;
            turn(Mode.MEAL, 100);
            return;
        }
        if (how.volts > 0.0F && stunned && !(e instanceof Player)) { // too strong to swallow at once
            stunned = false;
            turn(Mode.COIL, 72);
            return;
        }
        aim = null;
        turn(Mode.LEAVE, 100 + animal.getRandom().nextInt(100)); // one bite, then it waits what becomes of it
    }

    /** Back hunched, breast fins down, in a tight circle: once more, and it bites. */
    private void threaten() {
        if (other == null || !other.isAlive() || !other.isInWater() || animal.distanceTo(other) > animal.getBbWidth() + 6.0D) {
            threatAgain = animal.tickCount + 300;
            turn(Mode.CRUISE, 0);
            return;
        }
        steer(round(other.position().add(0.0D, 0.5D, 0.0D), animal.getBbWidth() + 2.4D), how.cruise * 0.9D, 2.0F);
        if (ticks <= last) return;
        threatAgain = animal.tickCount + 600;
        if (animal.distanceTo(other) < animal.getBbWidth() + 2.6D && worth(other) && !other.isShiftKeyDown()) {
            stunned = false;
            if (how.volts > 0.0F) zap(other, how.volts, 60);
            else turn(Mode.STRIKE, 60);
        }
        else turn(Mode.CRUISE, 0);
    }

    private void pair(ServerLevel level) {
        if (!(other instanceof GeneAnimalEntity g) || !g.isAlive() || !animal.isInLove() || !g.isInLove() || ticks > last) {
            turn(Mode.CRUISE, 0);
            return;
        }
        double near = animal.getBbWidth() + 1.6D;
        Vec3 at = g.position().add(0.0D, g.getBbHeight() * 0.5D, 0.0D);
        steer(animal.distanceTo(g) < near + 1.0D ? round(at, near) : at, how.cruise * (animal.isMale() ? 1.15D : 0.7D), 2.0F);
        if (animal.isMale() && animal.distanceTo(g) < near + 1.5D && ++together > 80) animal.spawnChildFromBreeding(level, g);
    }

    private double hurry = 1.0D;

    /** Somewhere near the middle of the others, a little apart from each, and in their direction. */
    private void school(ServerLevel level) {
        GeneAnimalEntity lead = animal;
        for (GeneAnimalEntity g : level.getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(how.school), g -> g.kind() == animal.kind() && !g.blind() && g.isInWater())) if (g.getId() < lead.getId()) lead = g;
        hurry = 1.0D;
        if (lead == animal) return;
        java.util.Random own = new java.util.Random(animal.getId() * 77L + ticks / 200);
        double r = animal.getBbWidth() * 2.5D + 0.5D;
        aim = lead.position().add(Vec3.directionFromRotation(0.0F, lead.getYRot()).scale(2.0D)).add((own.nextDouble() - 0.5D) * 2.0D * r, (own.nextDouble() - 0.5D) * r, (own.nextDouble() - 0.5D) * 2.0D * r);
        if (!water(BlockPos.containing(aim))) aim = lead.position();
        hurry = Mth.clamp(animal.distanceTo(lead) / (r * 2.0D), 1.0D, 2.4D); // whoever stays behind catches up
        ticks = 0;
        last = 60;
    }

    // ---- how it moves
    private boolean reached(Vec3 p) { return (mode == Mode.CRUISE || mode == Mode.LEAVE ? middle().subtract(p).horizontalDistance() : middle().distanceTo(p)) < animal.getBbWidth() * 0.6D + 0.5D + how.cruise * 10.0D; }

    private Vec3 round(Vec3 c, double r) {
        Vec3 out = middle().subtract(c).multiply(1.0D, 0.0D, 1.0D);
        double a = out.lengthSqr() < 0.01D ? 0.0D : Math.atan2(out.z, out.x);
        a += (animal.getId() % 2 == 0 ? 1.0D : -1.0D) * 0.9D;
        return new Vec3(c.x + Math.cos(a) * r, c.y, c.z + Math.sin(a) * r);
    }

    private void circle(Vec3 c, double r) { steer(round(c, r), how.cruise, 1.5F); }

    private void drift() {
        Vec3 v = animal.getDeltaMovement();
        animal.setDeltaMovement(v.x * 0.9D, v.y * 0.8D + Math.sin(animal.tickCount * 0.12D) * 0.0012D, v.z * 0.9D);
        pace *= 0.9D;
    }

    /** Along its nose, which turns towards the place; out of the way of whatever stands there. */
    private void steer(Vec3 to, double speed, float quick) {
        if (to == null) return;
        Vec3 from = middle(), way = to.subtract(from), v = animal.getDeltaMovement();
        if (animal.isBaby()) speed *= 0.75D;
        float yaw = way.horizontalDistanceSqr() < 1.0E-3D ? animal.getYRot() : (float) (Mth.atan2(way.z, way.x) * Mth.RAD_TO_DEG) - 90.0F;
        if (ticks % 3 == 0) look(from, speed);
        if (veer != 0) yaw = animal.getYRot() + veer;
        float most = how.yaw * quick * (animal.isBaby() ? 1.6F : 1.0F), before = animal.getYRot();
        animal.setYRot(Mth.approachDegrees(before, yaw, most));
        animal.yBodyRot = animal.yHeadRot = animal.getYRot();
        double off = Math.abs(Mth.wrapDegrees(yaw - animal.getYRot()));
        if (off > 45.0D && (mode == Mode.STRIKE || mode == Mode.FOOD) && flat(way) < 9.0D) speed = how.cruise * 0.5D; // would only swim circles round it
        else if (off > 60.0D) speed *= 0.6D; // slower round a sharp bend
        pace += Mth.clamp(speed - pace, mode == Mode.STRIKE ? -0.08D : -0.02D, how.burst * 0.12D);
        double flat = way.horizontalDistance(), steep = mode == Mode.CRUISE || mode == Mode.LEAVE || mode == Mode.THREAT || mode == Mode.PAIR ? 0.4D : 1.2D, climb = Mth.clamp(Math.atan2(way.y, Math.max(0.4D, flat)), -steep, steep);
        double vy = Math.sin(climb) * pace, vx = Math.cos(climb) * pace;
        double top = surface(from) - 0.04D;
        if (animal.getY() + animal.getBbHeight() + vy > top) vy = Mth.clamp(top - animal.getY() - animal.getBbHeight(), -0.08D, mode == Mode.STRIKE && how.leaps ? how.burst : 0.05D);
        Vec3 nose = ahead();
        animal.setDeltaMovement(nose.x * vx, Mth.lerp(mode == Mode.STRIKE ? 0.4D : 0.15D, v.y, vy), nose.z * vx);
        if (animal.horizontalCollision && ++blocked > 10) { // stuck: turns round on the spot
            blocked = 0;
            aim = null;
            animal.setYRot(animal.getYRot() + 60.0F);
        }
        if (animal.level() instanceof ServerLevel level && pace > how.cruise * 1.6D && ticks % 3 == 0) level.sendParticles(ParticleTypes.BUBBLE, from.x, from.y, from.z, 3, animal.getBbWidth() * 0.4D, 0.1D, animal.getBbWidth() * 0.4D, 0.0D);
    }

    private static double flat(Vec3 v) { return v.horizontalDistance(); }

    /** Feels ahead: when there is no open water, to the side where there is more of it. */
    private void look(Vec3 from, double speed) {
        double far = animal.getBbWidth() * how.nose + 0.6D + speed * 10.0D;
        veer = 0;
        if (open(from, 0.0F, far) >= far) return;
        double left = open(from, -50.0F, far), right = open(from, 50.0F, far);
        veer = animal.blind() && mode == Mode.CRUISE ? 0 : Math.max(left, right) < far * 0.35D ? (animal.getId() % 2 == 0 ? 120 : -120) : left > right ? -50 : 50;
        if (mode == Mode.CRUISE && !animal.blind()) aim = null;
        if (aim == null && mode == Mode.CRUISE) wander(null);
    }

    private double open(Vec3 from, float side, double far) {
        Vec3 way = Vec3.directionFromRotation(0.0F, animal.getYRot() + side);
        HitResult hit = animal.level().clip(new ClipContext(from, from.add(way.scale(far)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, animal));
        double d = hit.getType() == HitResult.Type.MISS ? far : hit.getLocation().distanceTo(from);
        for (double s = 1.0D; s < d; s += 1.0D) if (!water(BlockPos.containing(from.add(way.scale(s))))) return s - 1.0D;
        return d;
    }

    private void wander(LivingEntity from) {
        ticks = Math.min(ticks, last);
        aim = null;
        Vec3 here = middle(), nose = ahead();
        double r0 = Math.max(3.0D, how.cruise * 60.0D), best = -1.0D;
        for (int i = 0; i < 14; i++) {
            double a = Math.atan2(nose.z, nose.x) + (animal.getRandom().nextDouble() - 0.5D) * (i < 8 ? 2.4D : 6.2D), r = r0 * (0.6D + animal.getRandom().nextDouble());
            double x = here.x + Math.cos(a) * r, z = here.z + Math.sin(a) * r, top = surface(here), deep = Math.min(how.deep, depth(here) + top - here.y);
            boolean high = how.patrols && animal.getRandom().nextInt(4) == 0; // back fin out of the water
            double y = high ? top - animal.getBbHeight() * 0.5D : top - animal.getBbHeight() * 0.5D - animal.getRandom().nextDouble() * Math.max(0.0D, deep - animal.getBbHeight());
            Vec3 p = new Vec3(x, y, z);
            if (!water(BlockPos.containing(p)) || animal.level().clip(new ClipContext(here, p, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, animal)).getType() != HitResult.Type.MISS) continue;
            if (from == null) {
                aim = p;
                break;
            }
            double d = p.distanceToSqr(from.position());
            if (d > best) {
                best = d;
                aim = p;
            }
        }
        if (aim == null) aim = here.add(nose.yRot((animal.getRandom().nextFloat() - 0.5F) * 4.0F).scale(r0 * 0.4D));
        if (mode == Mode.CRUISE) {
            ticks = 0;
            last = 60 + (int) (r0 * 2.0D / how.cruise);
        }
    }

    /** Height of the surface over this spot. */
    private double surface(Vec3 at) {
        BlockPos.MutableBlockPos p = BlockPos.containing(at).mutable();
        int n = 0;
        while (water(p.above()) && n++ < 32) p.move(0, 1, 0);
        return p.getY() + animal.level().getFluidState(p).getHeight(animal.level(), p);
    }

    /** Blocks of water under this spot. */
    private double depth(Vec3 at) {
        BlockPos.MutableBlockPos p = BlockPos.containing(at).mutable();
        int n = 0;
        while (water(p.below()) && n++ < 32) p.move(0, -1, 0);
        return at.y - p.getY();
    }

    private boolean sky() {
        BlockPos p = BlockPos.containing(animal.getX(), surface(middle()) + 0.5D, animal.getZ());
        for (int i = 0; i < 4; i++) if (!animal.level().getBlockState(p.above(i)).isAir()) return false;
        return true;
    }

    // ---- out of the water
    private void breach(ServerLevel level) {
        airborne = true;
        animal.diving = true;
        Vec3 nose = ahead();
        animal.setDeltaMovement(nose.x * 0.22D, 0.62D, nose.z * 0.22D);
        animal.hasImpulse = true;
        splash(level, 60);
    }

    private void fall(ServerLevel level) {
        Vec3 v = animal.getDeltaMovement();
        boolean presses = mode == Mode.LEAP && stunned && --held > 0; // hangs on the enemy for a moment, chin against it
        if (presses) v = new Vec3(v.x * 0.5D, 0.0D, v.z * 0.5D);
        animal.setDeltaMovement(v.x, presses ? 0.0D : v.y - 0.045D, v.z);
        int look = mode == Mode.LEAP ? DinoAnimations.ACT_LUNGE : DinoAnimations.ACT_RUSH;
        if (animal.dinoAction() != look) animal.setDinoAction(look);
        if (mode == Mode.LEAP && !stunned && other != null && other.isAlive() && animal.getBoundingBox().inflate(0.45D, 0.7D, 0.45D).intersects(other.getBoundingBox())) {
            stunned = true;
            held = 16;
            animal.setDeltaMovement(0.0D, 0.0D, 0.0D);
            Shock.discharge(animal, other, 1.0D, how.volts * 1.2F * strength(), 60, e -> e instanceof GeneAnimalEntity g && g.kind() == animal.kind());
        }
        if (other != null && other.isAlive() && middle().distanceTo(other.position().add(0.0D, other.getBbHeight() * 0.5D, 0.0D)) < animal.getBbWidth() * how.nose + 1.0D && mode == Mode.STRIKE) bite(level);
        if (v.y < 0.0D && animal.isInWater() || animal.onGround()) {
            airborne = false;
            pace = 0.1D;
            animal.setDinoAction(mode == Mode.MEAL ? DinoAnimations.ACT_EAT : mode == Mode.STRIKE ? DinoAnimations.ACT_RUSH : DinoAnimations.ACT_DIVE);
            if (mode == Mode.LEAP) turn(Mode.LEAVE, 100);
            animal.resetFallDistance();
            splash(level, 90);
        }
    }

    private void splash(ServerLevel level, int n) {
        double w = animal.getBbWidth();
        level.sendParticles(ParticleTypes.SPLASH, animal.getX(), surface(middle()) + 0.1D, animal.getZ(), n, w * 0.6D, 0.2D, w * 0.6D, 0.2D);
        animal.playSound(w > 1.0D ? SoundEvents.GENERIC_SPLASH : SoundEvents.FISH_SWIM, w > 1.0D ? 1.2F : 0.4F, w > 1.0D ? 0.6F : 1.4F);
    }

    private void strand() {
        animal.diving = false;
        if (animal.dinoAction() != DinoAnimations.ACT_FLOP) animal.setDinoAction(DinoAnimations.ACT_FLOP);
        if (!animal.onGround() || animal.tickCount % 12 != 0) return;
        BlockPos w = LivingSwimGoal.water(animal, 8, true);
        Vec3 way = w == null ? new Vec3(animal.getRandom().nextDouble() - 0.5D, 0.0D, animal.getRandom().nextDouble() - 0.5D) : Vec3.atCenterOf(w).subtract(animal.position()).multiply(1.0D, 0.0D, 1.0D);
        way = way.normalize().scale(animal.getBbWidth() > 1.0F ? 0.16D : 0.12D);
        animal.setDeltaMovement(way.x, animal.getBbWidth() > 1.0F ? 0.24D : 0.36D, way.z);
        animal.hasImpulse = true;
        animal.setYRot(animal.getYRot() + animal.getRandom().nextInt(61) - 30);
        animal.playSound(SoundEvents.COD_FLOP, 0.6F, animal.getBbWidth() > 1.0F ? 0.5F : 1.2F);
    }

    private void crumbs(ServerLevel level) {
        Vec3 m = mouth();
        level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, food), m.x, m.y, m.z, 6, 0.15D, 0.1D, 0.15D, 0.03D);
    }
}
