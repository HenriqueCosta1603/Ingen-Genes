package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.74: the hunt of a living animal (LivingHabits.prey): creeps up crouched, sprints as long as its breath lasts, trips the prey, gets its breath back beside it and eats.
 * Many hunts fail. Once fed it leaves everything alone for half a day.
 */
public class LivingHuntGoal extends Goal {
    private enum Step { STALK, SPRINT, PANT, EAT, DONE }

    private static final double DASH = 9.0D;
    private final GeneAnimalEntity animal;
    private final LivingHabits habits;
    private LivingEntity prey;
    private Step step;
    private int time;
    private int windup;
    private boolean caught;
    private int wait = 200;

    public LivingHuntGoal(GeneAnimalEntity animal, LivingHabits habits) {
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
        if (animal.isBaby() || !calm() || animal.level().getGameTime() < animal.fedUntil || animal.level().isNight()) return false;
        prey = null;
        for (LivingEntity e : animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(24.0D, 5.0D, 24.0D), habits.prey)) {
            if (e.isAlive() && (prey == null || animal.distanceToSqr(e) < animal.distanceToSqr(prey)) && animal.hasLineOfSight(e)) prey = e;
        }
        return prey != null;
    }

    private void go(Step s) {
        step = s;
        time = 0;
        windup = -1;
        animal.setAggressive(s == Step.SPRINT);
        animal.setDinoAction(s == Step.STALK ? DinoAnimations.ACT_STALK : s == Step.PANT ? DinoAnimations.ACT_PANT : s == Step.EAT ? DinoAnimations.ACT_EAT : DinoAnimations.ACT_NONE);
        if (s != Step.SPRINT) animal.getNavigation().stop();
    }

    @Override
    public void start() {
        caught = false;
        go(Step.STALK);
    }

    @Override
    public boolean canContinueToUse() {
        return step != Step.DONE && calm();
    }

    @Override
    public void tick() {
        time++;
        switch (step) {
            case STALK -> stalk();
            case SPRINT -> sprint();
            case PANT -> {
                if (time % 12 == 1) animal.playSound(SoundEvents.WOLF_PANT, 0.5F, 1.2F);
                if (time >= 168) go(caught ? Step.EAT : Step.DONE);
            }
            case EAT -> eat();
            default -> { }
        }
    }

    private void stalk() {
        if (!prey.isAlive() || time > 600 || animal.distanceTo(prey) > 30.0F) {
            step = Step.DONE;
            return;
        }
        animal.getLookControl().setLookAt(prey, 20.0F, 20.0F);
        if (time % 10 == 1) animal.getNavigation().moveTo(prey, 0.62D);
        if (time > 20 && animal.distanceTo(prey) < DASH) go(Step.SPRINT);
    }

    private void sprint() {
        if (!prey.isAlive()) { // somebody else was faster, or it fell to its death
            go(Step.PANT);
            return;
        }
        double d = animal.distanceTo(prey);
        if (time > habits.breath || d > 34.0D) {
            go(Step.PANT); // out of breath
            return;
        }
        animal.getLookControl().setLookAt(prey, 40.0F, 40.0F);
        if (time % 4 == 1) animal.getNavigation().moveTo(prey, Math.min(habits.sprint, 1.4D + time * 0.08D));
        if (prey instanceof PathfinderMob m && time % 10 == 1) {
            Vec3 away = DefaultRandomPos.getPosAway(m, 14, 5, animal.position());
            if (away != null) m.getNavigation().moveTo(away.x, away.y, away.z, 1.9D);
        }
        double reach = 1.3D + prey.getBbWidth() * 0.5D;
        if (windup < 0 && d < reach + 0.8D) {
            windup = 4;
            animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        } else if (windup >= 0 && windup-- == 0 && d < reach + 1.0D) {
            prey.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 4)); // tripped
            animal.doHurtTarget(prey);
            if (!prey.isAlive()) {
                caught = true;
                animal.fedUntil = animal.level().getGameTime() + 12000L;
                go(Step.PANT);
            }
        }
    }

    private void eat() {
        if (time % 24 == 8 && animal.level() instanceof ServerLevel level) {
            Vec3 f = Vec3.directionFromRotation(0.0F, animal.yBodyRot).scale(0.95D * animal.getScale());
            level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.MUTTON)), animal.getX() + f.x, animal.getY() + 0.2D, animal.getZ() + f.z, 6, 0.1D, 0.05D, 0.1D, 0.04D);
            animal.playSound(SoundEvents.FOX_EAT, 0.7F, 0.9F);
        }
        if (time == 60) {
            for (ItemEntity e : animal.level().getEntitiesOfClass(ItemEntity.class, animal.getBoundingBox().inflate(3.0D), i -> animal.isFood(i.getItem()))) {
                e.getItem().shrink(1); // its share; the rest stays
                if (e.getItem().isEmpty()) e.discard();
                break;
            }
        }
        if (time < 192) return;
        animal.heal(8.0F);
        animal.playSound(SoundEvents.CAT_PURR, 1.0F, 0.7F);
        step = Step.DONE;
    }

    @Override
    public void stop() {
        animal.setAggressive(false);
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.getNavigation().stop();
        if (!caught) wait = 1200; // tries again in a minute
        prey = null;
    }
}
