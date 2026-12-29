package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.ai.goal.Goal;

import java.util.EnumSet;

/** 2.0.74: short sleeps in the deep of the night; wakes up when hurt or when somebody who does not sneak comes near. */
public class LivingSleepGoal extends Goal {
    private final GeneAnimalEntity animal;
    private int left;
    private int wait;

    public LivingSleepGoal(GeneAnimalEntity animal) {
        this.animal = animal;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean night() {
        long t = animal.level().getDayTime() % 24000L;
        return com.ingen.ingengenes.entity.LivingHabits.of(animal.kind()).nocturnal ? t > 2000L && t < 10000L : t > 15000L && t < 22500L;
    }

    /** Winter: a cold land, where a bear lies down for days. */
    private boolean winter() {
        return com.ingen.ingengenes.entity.LivingHabits.of(animal.kind()).hibernates && animal.level().getBiome(animal.blockPosition()).value().coldEnoughToSnow(animal.blockPosition());
    }

    private boolean undisturbed() {
        if (animal.getTarget() != null || animal.hurtTime > 0 || animal.frightened() || animal.isInWater() || !animal.onGround()) return false;
        var p = animal.level().getNearestPlayer(animal.getX(), animal.getY(), animal.getZ(), winter() ? 4.0D : 7.0D, EntitySelector.NO_CREATIVE_OR_SPECTATOR);
        return p == null || p.isShiftKeyDown();
    }

    @Override
    public boolean canUse() {
        if (wait > 0) {
            wait--;
            return false;
        }
        if (com.ingen.ingengenes.entity.LivingHabits.of(animal.kind()).burrows && LivingBurrowGoal.soft(animal)) return false; // spends the night below
        return (night() || winter() && animal.dinoAction() == com.ingen.ingengenes.entity.anim.DinoAnimations.ACT_NONE && animal.getRandom().nextInt(10) == 0) && animal.getRandom().nextInt(60) == 0 && undisturbed();
    }

    @Override
    public void start() {
        left = adjustedTickDelay((winter() ? 24000 : 2400) + animal.getRandom().nextInt(winter() ? 24000 : 2400));
        animal.getNavigation().stop();
        animal.setDinoSleeping(true);
    }

    @Override
    public boolean canContinueToUse() {
        if (winter() && animal.getRandom().nextInt(40) == 0) animal.heal(1.0F);
        return --left > 0 && (night() || winter()) && undisturbed();
    }

    @Override
    public void stop() {
        animal.setDinoSleeping(false);
        wait = adjustedTickDelay(com.ingen.ingengenes.entity.LivingHabits.of(animal.kind()).nocturnal ? 2400 : winter() ? 6000 : 400); // the day sleeper is seen about now and then
    }
}
