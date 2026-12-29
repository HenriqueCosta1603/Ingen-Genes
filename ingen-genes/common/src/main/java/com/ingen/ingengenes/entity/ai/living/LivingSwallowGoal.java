package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;

import java.util.EnumSet;

/**
 * 2.0.74: how a venomous snake eats (LivingHabits.swallows): creeps up, bites once, lets go, follows the trail while the venom works, and swallows the prey whole, so nothing is left of it.
 * One meal lasts a day.
 */
public class LivingSwallowGoal extends Goal {
    private enum Step { CREEP, BITE, FOLLOW, SWALLOW, DONE }

    private static final int WORKS = 60;
    private static final int MEAL = 160;
    private final GeneAnimalEntity animal;
    private final LivingHabits habits;
    private LivingEntity prey;
    private Step step = Step.DONE;
    private int time;
    private int wait = 200;

    public LivingSwallowGoal(GeneAnimalEntity animal, LivingHabits habits) {
        this.animal = animal;
        this.habits = habits;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private boolean calm() {
        return animal.getTarget() == null && animal.hurtTime == 0 && !animal.isInLove() && !animal.isInWater() && !animal.isLeashed();
    }

    @Override
    public boolean canUse() {
        if (--wait > 0) return false;
        wait = 40;
        if (animal.isBaby() || !calm() || animal.level().getGameTime() < animal.fedUntil) return false;
        prey = null;
        for (LivingEntity e : animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(12.0D, 3.0D, 12.0D), habits.swallows)) {
            if (e.isAlive() && !e.hasCustomName() && (prey == null || animal.distanceToSqr(e) < animal.distanceToSqr(prey)) && animal.hasLineOfSight(e)) prey = e;
        }
        return prey != null;
    }

    private void go(Step s) {
        step = s;
        time = 0;
        animal.setDinoAction(s == Step.CREEP ? DinoAnimations.ACT_STALK : s == Step.SWALLOW ? DinoAnimations.ACT_EAT : DinoAnimations.ACT_NONE);
        animal.getNavigation().stop();
    }

    @Override
    public void start() {
        go(Step.CREEP);
    }

    @Override
    public boolean canContinueToUse() {
        return step != Step.DONE && calm() && (step == Step.SWALLOW || prey.isAlive());
    }

    @Override
    public void tick() {
        time++;
        double d = animal.distanceTo(prey);
        if (step != Step.SWALLOW) animal.getLookControl().setLookAt(prey, 30.0F, 30.0F);
        switch (step) {
            case CREEP -> {
                if (time > 500 || d > 18.0D) step = Step.DONE;
                else if (d < 1.5D) {
                    go(Step.BITE);
                    animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
                } else approach(0.45D + 0.15D * (habits.rattles ? 1 : 0), d);
            }
            case BITE -> {
                animal.faceSlowly(prey, 20.0F);
                if (time < habits.hitTicks) return;
                if (d > 2.0D) {
                    step = Step.DONE; // jumped away in time
                    return;
                }
                prey.hurt(animal.damageSources().mobAttack(animal), 1.0F);
                prey.addEffect(new MobEffectInstance(MobEffects.POISON, 200, 0), animal);
                go(Step.FOLLOW);
            }
            case FOLLOW -> {
                if (time == WORKS / 2) prey.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 600, 3), animal);
                if (time == WORKS) prey.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 600, 9), animal);
                if (time > 900) step = Step.DONE;
                else if (time > WORKS && d < 1.0D) go(Step.SWALLOW);
                else if (time > 20) approach(0.8D, d);
            }
            case SWALLOW -> swallow();
            default -> { }
        }
    }

    /** A path ends a block short of its goal: the last bit goes straight on. */
    private void approach(double speed, double d) {
        if (d < 2.2D && animal.hasLineOfSight(prey)) animal.getMoveControl().setWantedPosition(prey.getX(), prey.getY(), prey.getZ(), speed);
        else if (time % 10 == 1) animal.getNavigation().moveTo(prey, speed);
    }

    private void swallow() {
        if (time < 30) animal.faceSlowly(prey, 10.0F);
        if (time % 20 == 5) animal.playSound(SoundEvents.FROG_EAT, 0.5F, 0.6F);
        if (time == 40 && prey.isAlive() && animal.level() instanceof ServerLevel level) {
            level.sendParticles(ParticleTypes.POOF, prey.getX(), prey.getY() + 0.2D, prey.getZ(), 6, 0.15D, 0.1D, 0.15D, 0.01D);
            prey.discard();
            animal.fedUntil = level.getGameTime() + 24000L;
            animal.heal(6.0F);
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
