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

    private boolean undisturbed() {
        if (animal.getTarget() != null || animal.hurtTime > 0 || animal.isInWater() || !animal.onGround()) return false;
        var p = animal.level().getNearestPlayer(animal.getX(), animal.getY(), animal.getZ(), 7.0D, EntitySelector.NO_CREATIVE_OR_SPECTATOR);
        return p == null || p.isShiftKeyDown();
    }

    @Override
    public boolean canUse() {
        if (wait > 0) {
            wait--;
            return false;
        }
        if (com.ingen.ingengenes.entity.LivingHabits.of(animal.kind()).burrows && LivingBurrowGoal.soft(animal)) return false; // spends the night below
        return night() && animal.getRandom().nextInt(60) == 0 && undisturbed();
    }

    @Override
    public void start() {
        left = 1200 + animal.getRandom().nextInt(1200);
        animal.getNavigation().stop();
        animal.setDinoSleeping(true);
    }

    @Override
    public boolean canContinueToUse() {
        return --left > 0 && night() && undisturbed();
    }

    @Override
    public void stop() {
        animal.setDinoSleeping(false);
        wait = adjustedTickDelay(com.ingen.ingengenes.entity.LivingHabits.of(animal.kind()).nocturnal ? 2400 : 400); // the day sleeper is seen about now and then
    }
}
