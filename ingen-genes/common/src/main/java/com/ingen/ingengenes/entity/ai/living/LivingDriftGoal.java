package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.78: the life of a jellyfish (LivingHabits.Dive.drifts). It has no brain: it beats its bell a few times, always towards the top of it, then sinks with all its tentacles held out, a net that falls, and
 * swallows what sticks to it. By night it stays near the surface, by day a little deeper. Hurt, it beats faster for a while. Out of the water it lies flat and cannot get back.
 */
public class LivingDriftGoal extends Goal {
    private enum Mode { BEAT, SINK, MEAL, FLEE, STRANDED, REGRESS, COLONY, BUD }

    /** Length of the clips (ticks). */
    private static final int BEAT = 32, FAST = 18, REGRESS = 160, BUD = 60;
    private final GeneAnimalEntity animal;
    private final LivingHabits.Dive how;
    private Mode mode = Mode.SINK;
    private int ticks, last = 60, together;
    private double lean;
    private Vec3 aim;

    public LivingDriftGoal(GeneAnimalEntity animal, LivingHabits.Dive how) {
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
    public void start() { turn(Mode.SINK, 20 + animal.getRandom().nextInt(80)); }

    private void turn(Mode to, int time) {
        mode = to;
        ticks = 0;
        last = time;
        animal.setDinoAction(switch (to) {
            case BEAT -> DinoAnimations.ACT_DIVE;
            case FLEE -> DinoAnimations.ACT_RUSH;
            case SINK -> DinoAnimations.ACT_REST;
            case MEAL -> DinoAnimations.ACT_EAT;
            case STRANDED -> DinoAnimations.ACT_FLOP;
            case REGRESS -> DinoAnimations.ACT_REGRESS;
            case COLONY -> DinoAnimations.ACT_COLONY;
            case BUD -> DinoAnimations.ACT_BUD;
        });
    }

    private boolean water(double up) { return animal.level().getFluidState(BlockPos.containing(animal.getX(), animal.getY() + up, animal.getZ())).is(FluidTags.WATER); }

    /** Water above its bell, as far as is worth knowing. */
    private double depth() {
        double top = animal.getBbHeight();
        for (int i = 0; i < 24; i++) if (!water(top + i)) return i;
        return 24.0D;
    }

    @Override
    public void tick() {
        ticks++;
        if (!(animal.level() instanceof ServerLevel level)) return;
        if (!animal.isInWater()) {
            if (mode != Mode.STRANDED) turn(Mode.STRANDED, 0);
            return;
        }
        if (animal.polypTicks > 0) {
            settle(level);
            return;
        }
        if (how.restarts && ++animal.medusaTicks > GeneAnimalEntity.OLD && !animal.isBaby()) animal.regress();
        if (mode == Mode.STRANDED || mode == Mode.BUD) turn(Mode.SINK, 40);
        if (animal.hurtTime > 0 && mode != Mode.FLEE) {
            LivingEntity by = animal.getLastHurtByMob();
            head(by == null ? animal.getRandom().nextFloat() * 360.0F : yaw(animal.position().subtract(by.position())));
            lean = 0.9D;
            aim = null;
            turn(Mode.FLEE, FAST * (5 + animal.getRandom().nextInt(4)));
        }
        if (mode != Mode.FLEE && mode != Mode.MEAL && ticks % 5 == 0) touch(level);
        switch (mode) {
            case BEAT, FLEE -> beat(level);
            case SINK -> {
                Vec3 v = animal.getDeltaMovement();
                animal.setDeltaMovement(v.x * 0.96D, Mth.lerp(0.06D, v.y, -how.cruise * 0.22D), v.z * 0.96D);
                if (ticks % 20 == 0 && (ticks > last || !water(-0.7D) || search(level) || depth() > deepest(level) + 4.0D)) up(level);
            }
            case MEAL -> {
                animal.setDeltaMovement(animal.getDeltaMovement().scale(0.85D).add(0.0D, -0.0015D, 0.0D));
                if (ticks > last) {
                    animal.heal(2.0F);
                    turn(Mode.SINK, 160);
                }
            }
            default -> {}
        }
    }

    /** Immortal jelly: a ball that falls to the ground, then a colony that stays there until its buds are ripe. */
    private void settle(ServerLevel level) {
        int left = animal.polypTicks;
        Mode now = left > GeneAnimalEntity.POLYP - REGRESS ? Mode.REGRESS : left > BUD ? Mode.COLONY : Mode.BUD;
        if (mode != now) turn(now, 0);
        Vec3 v = animal.getDeltaMovement();
        animal.setDeltaMovement(v.x * 0.6D, animal.onGround() ? -0.01D : Mth.lerp(0.1D, v.y, -0.11D), v.z * 0.6D);
        if (left > GeneAnimalEntity.POLYP - 60 && left % 6 == 0) level.sendParticles(ParticleTypes.BUBBLE, animal.getX(), animal.getY() + 0.25D, animal.getZ(), 2, 0.12D, 0.1D, 0.12D, 0.01D);
        if (!animal.onGround() && left == GeneAnimalEntity.POLYP - REGRESS + 60) return; // the ball waits until it has come down
        animal.polypTicks--;
        if (animal.polypTicks == 0) {
            animal.budOff(level);
            aim = null;
            lean = 0.2D;
            turn(Mode.BEAT, BEAT * 4);
        }
    }

    private double deepest(ServerLevel level) { return level.isDay() ? how.deep : how.deep * 0.35D; }

    /** So many beats, in a new direction, or towards what it is after. */
    private void up(ServerLevel level) {
        boolean search = aim != null;
        double low = depth() - (level.isDay() ? how.deep * 0.5D : 1.0D);
        lean = search ? 0.0D : low > 0.0D ? 0.15D + animal.getRandom().nextDouble() * 0.5D : 0.9D + animal.getRandom().nextDouble() * 0.5D;
        if (!search) head(animal.getYRot() + (animal.getRandom().nextFloat() - 0.5F) * 200.0F);
        turn(Mode.BEAT, BEAT * (search ? 4 : 3 + animal.getRandom().nextInt(5)));
    }

    /** One thrust a beat, while the bell shuts; the rest of the time it glides. */
    private void beat(ServerLevel level) {
        int length = mode == Mode.FLEE ? FAST : BEAT, t = ticks % length;
        Vec3 v = animal.getDeltaMovement();
        if (aim != null && t == 1) {
            Vec3 way = aim.subtract(animal.position().add(0.0D, animal.getBbHeight() * 0.5D, 0.0D));
            head(yaw(way));
            lean = Mth.clamp(Math.atan2(way.horizontalDistance(), way.y), 0.0D, 1.9D);
        }
        if (animal.horizontalCollision && ticks % 8 == 0) head(animal.getYRot() + 70.0F);
        if (t >= 2 && t < length * 0.3F) {
            double push = (mode == Mode.FLEE ? how.burst : how.cruise) * 0.24D;
            Vec3 flat = Vec3.directionFromRotation(0.0F, animal.getYRot());
            v = v.add(flat.x * Math.sin(lean) * push, Math.cos(lean) * push, flat.z * Math.sin(lean) * push);
        }
        v = v.scale(0.93D);
        if (v.y > 0.0D && !water(animal.getBbHeight() + 0.25D)) v = new Vec3(v.x, Math.min(v.y, 0.0D), v.z); // the surface is the end of the world
        animal.setDeltaMovement(v.x, v.y - 0.0004D, v.z);
        if (t == 0 && aim != null && !search(level)) aim = null;
        if (ticks >= last) {
            aim = null;
            turn(Mode.SINK, 160 + animal.getRandom().nextInt(260));
        }
    }

    private static float yaw(Vec3 way) { return (float) (Mth.atan2(way.z, way.x) * Mth.RAD_TO_DEG) - 90.0F; }

    private void head(float yaw) {
        animal.setYRot(Mth.wrapDegrees(yaw));
        animal.yBodyRot = animal.yHeadRot = animal.getYRot();
    }

    /** Another one that is ready for young, or food that somebody threw in. It smells both. */
    private boolean search(ServerLevel level) {
        aim = null;
        if (animal.isInLove()) for (GeneAnimalEntity g : level.getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(12.0D), o -> o != animal && animal.canMate(o))) {
            aim = g.position().add(0.0D, 0.3D, 0.0D);
            return true;
        }
        for (ItemEntity i : level.getEntitiesOfClass(ItemEntity.class, animal.getBoundingBox().inflate(6.0D), i -> i.isInWater() && animal.isFood(i.getItem()))) {
            aim = i.position();
            return true;
        }
        return false;
    }

    /** What hangs in its tentacles. */
    private void touch(ServerLevel level) {
        if (animal.isInLove()) {
            for (GeneAnimalEntity g : level.getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(1.2D), o -> o != animal && animal.canMate(o))) {
                if (animal.isMale() && (together += 5) > 60) {
                    together = 0;
                    animal.spawnChildFromBreeding(level, g); // eggs and milt simply go into the water
                }
                return;
            }
        }
        for (ItemEntity i : level.getEntitiesOfClass(ItemEntity.class, animal.getBoundingBox().inflate(0.35D), i -> animal.isFood(i.getItem()))) {
            i.getItem().shrink(1);
            if (i.getItem().isEmpty()) i.discard();
            swallow();
            return;
        }
        if (animal.isBaby() || how.prey == null || level.getGameTime() < animal.fedUntil) return;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(0.1D), e -> e != animal && e.isAlive() && !e.hasCustomName() && how.prey.test(e))) {
            e.discard();
            swallow();
            return;
        }
    }

    private void swallow() {
        animal.fedUntil = animal.level().getGameTime() + 6000L;
        animal.playSound(SoundEvents.SLIME_SQUISH_SMALL, 0.3F, 1.7F);
        aim = null;
        turn(Mode.MEAL, 120);
    }
}
