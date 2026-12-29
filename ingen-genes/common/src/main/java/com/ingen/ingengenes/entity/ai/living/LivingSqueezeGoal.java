package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.77: how a python eats (LivingHabits.squeezes): creeps up or waits until the prey walks by, seizes it with the teeth from two blocks away, throws its coils round it, tightens them every
 * time the prey breathes out, and swallows it whole, head first. Then it is full for two days.
 */
public class LivingSqueezeGoal extends Goal {
    private enum Step { CREEP, STRIKE, HOLD, SWALLOW, DONE }

    /** Ticks from one breath of the prey to the next: twice in a turn of the clip. */
    private static final int BREATH = 30;
    private static final int MEAL = 160;
    private final GeneAnimalEntity animal;
    private final LivingHabits habits;
    private LivingEntity prey;
    private Step step = Step.DONE;
    private int time;
    private int wait = 200;
    private int pause;

    public LivingSqueezeGoal(GeneAnimalEntity animal, LivingHabits habits) {
        this.animal = animal;
        this.habits = habits;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private boolean calm() {
        return animal.getTarget() == null && animal.hurtTime == 0 && !animal.isInLove() && !animal.isLeashed();
    }

    @Override
    public boolean canUse() {
        if (--wait > 0) return false;
        wait = 40;
        if (animal.isBaby() || !calm() || animal.isInWater() || animal.level().getGameTime() < animal.fedUntil) return false;
        prey = null;
        for (LivingEntity e : animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(12.0D, 3.0D, 12.0D), habits.squeezes)) {
            if (e.isAlive() && !e.hasCustomName() && !e.isInWater() && !e.isPassenger() && (prey == null || animal.distanceToSqr(e) < animal.distanceToSqr(prey)) && animal.hasLineOfSight(e)) prey = e;
        }
        return prey != null;
    }

    private void go(Step s) {
        step = s;
        time = 0;
        animal.setDinoAction(s == Step.CREEP ? DinoAnimations.ACT_STALK : s == Step.HOLD ? DinoAnimations.ACT_COIL : s == Step.SWALLOW ? DinoAnimations.ACT_EAT : DinoAnimations.ACT_NONE);
        animal.getNavigation().stop();
    }

    @Override
    public void start() {
        pause = 0;
        go(Step.CREEP);
    }

    @Override
    public boolean canContinueToUse() {
        return step != Step.DONE && calm() && (step == Step.SWALLOW || prey != null && prey.isAlive());
    }

    /** From its middle to its mouth. */
    private double mouth() {
        return 1.95D * animal.getScale();
    }

    @Override
    public void tick() {
        time++;
        double d = animal.distanceTo(prey);
        if (step == Step.CREEP || step == Step.STRIKE) animal.getLookControl().setLookAt(prey, 30.0F, 30.0F);
        switch (step) {
            case CREEP -> {
                if (time > 600 || d > 18.0D) step = Step.DONE;
                else if (d < mouth() + 0.35D) {
                    animal.faceSlowly(prey, 12.0F);
                    animal.getNavigation().stop();
                    if (++pause < 12) return; // the last look
                    go(Step.STRIKE);
                    animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
                } else if (time % 10 == 1) animal.getNavigation().moveTo(prey, 0.5D);
            }
            case STRIKE -> {
                animal.faceSlowly(prey, 20.0F);
                if (time < habits.hitTicks) return;
                if (d > mouth() + 1.0D) {
                    step = Step.DONE; // jumped away in time
                    return;
                }
                prey.hurt(animal.damageSources().mobAttack(animal), 1.0F);
                go(Step.HOLD);
            }
            case HOLD -> hold();
            case SWALLOW -> swallow();
            default -> { }
        }
    }

    /** Its legs give way, so that the coils lie round the body (blocks). */
    private double sunk() {
        return prey.getBbHeight() * 0.28D;
    }

    /** Snake and prey come together in the middle, and there it stays. */
    private void hold() {
        prey.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 20, 9, false, false), animal);
        prey.setDeltaMovement(Vec3.ZERO);
        Vec3 gap = prey.position().subtract(animal.position());
        if (time < 12) {
            animal.move(MoverType.SELF, new Vec3(gap.x * 0.2D, 0.0D, gap.z * 0.2D));
            prey.setPos(prey.getX() - gap.x * 0.1D, prey.getY(), prey.getZ() - gap.z * 0.1D);
        } else if (gap.horizontalDistance() < 1.2D) prey.setPos(animal.getX(), Mth.lerp(0.2D, prey.getY(), animal.getY() - sunk()), animal.getZ());
        else {
            step = Step.DONE; // somebody pulled it out
            return;
        }
        if (time == 8) animal.playSound(SoundEvents.CAT_HISS, 0.6F, 0.5F);
        if (time < 20 || time % BREATH != 10) return;
        float grip = 2.0F + prey.getMaxHealth() * 0.15F;
        animal.playSound(SoundEvents.LEASH_KNOT_PLACE, 0.8F, 0.5F);
        if (prey.getHealth() > grip) prey.hurt(animal.damageSources().mobAttack(animal), grip);
        else {
            prey.playSound(SoundEvents.PLAYER_BREATH, 0.5F, 0.7F); // the heart stops
            go(Step.SWALLOW);
        }
    }

    private void swallow() {
        if (time <= 60) {
            if (!prey.isAlive()) {
                step = Step.DONE;
                return;
            }
            prey.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 20, 9, false, false), animal);
            prey.setDeltaMovement(Vec3.ZERO);
            double at = mouth() * (time < 20 ? time / 20.0D : 1.0D - Math.max(0, time - 40) * 0.015D);
            Vec3 way = Vec3.directionFromRotation(0.0F, animal.yBodyRot).scale(at);
            prey.setPos(animal.getX() + way.x, animal.getY() - sunk() - Math.max(0, time - 30) * 0.008D, animal.getZ() + way.z);
            prey.setYRot(animal.yBodyRot + 180.0F); // head first
            prey.yBodyRot = prey.yHeadRot = prey.getYRot();
        }
        if (time % 20 == 5) animal.playSound(SoundEvents.FROG_EAT, 0.7F, 0.5F);
        if (time == 60 && animal.level() instanceof ServerLevel level) {
            level.sendParticles(ParticleTypes.POOF, prey.getX(), prey.getY() + 0.2D, prey.getZ(), 6, 0.15D, 0.1D, 0.15D, 0.01D);
            prey.discard();
            animal.fedUntil = level.getGameTime() + 48000L;
            animal.heal(12.0F);
        }
        if (time >= MEAL) step = Step.DONE;
    }

    @Override
    public void stop() {
        step = Step.DONE;
        prey = null;
        wait = 400;
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.getNavigation().stop();
    }
}
