package com.ingen.ingengenes.entity.goal;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.ai.DinoSenses;
import com.ingen.ingengenes.entity.ai.DinoTemperament;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.world.entity.ai.goal.Goal;

import java.util.EnumSet;
import java.util.List;

/**
 * 2.0.11: dinosaurs lie down to sleep when nothing is going on, and wake up when hurt, when they get a target or
 * when they end up in water.
 * 2.0.23: the schedule follows the species ({@link DinoTemperament#sleepTime}: diurnal at night, nocturnal raptors by
 * day, cathemeral giants only the second half of the night). Herd and pack animals walk back to the group before
 * lying down, and in a herd one animal per night stays awake as a sentinel (BaseDinoEntity#isSentinel).
 */
public class DinoSleepGoal extends Goal {
    private final BaseDinoEntity dino;
    private int gather;

    public DinoSleepGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.getLastHurtByMob() == null && dino.onGround()
                && !dino.isInWater() && !dino.isInLava() && !dino.isVehicle() && dino.alarmTicks() <= 0;
    }

    private boolean sleepTime() {
        return dino.temperament().sleepTime(dino.level()) || winter();
    }

    /** 2.0.77: the winter sleep of a bear (ExtraGene.HIBERNATION). */
    private boolean winter() {
        return dino.traits() != null && dino.traits().winterSleep();
    }

    @Override
    public boolean canUse() {
        if (dino.isDinoSleeping()) {
            return calm();
        }
        if (!sleepTime() || !calm() || dino.isSentinel() && !winter() || dino.getRandom().nextInt(winter() ? 10 : 120) != 0) return false;
        return winter() || !dino.hungry() || dino.temperament().diet() == DinoTemperament.Diet.HERBIVORE || dino.starving();
    }

    @Override
    public boolean canContinueToUse() {
        return sleepTime() && calm() && (dino.isDinoSleeping() || gather > 0);
    }

    @Override
    public void start() {
        gather = 0;
        if (!dino.isDinoSleeping() && dino.temperament().groupLiving()) {
            // sleep close to the group: walk to the nearest mate first
            List<BaseDinoEntity> mates = DinoSenses.mates(dino, 24.0D);
            BaseDinoEntity nearest = null;
            for (BaseDinoEntity m : mates) {
                if (nearest == null || dino.distanceToSqr(m) < dino.distanceToSqr(nearest)) nearest = m;
            }
            double close = dino.getBbWidth() * 2.0D + 3.0D;
            if (nearest != null && dino.distanceToSqr(nearest) > close * close) {
                dino.getNavigation().moveTo(nearest, 1.0D);
                gather = 200;
                return;
            }
        }
        lieDown();
    }

    private void lieDown() {
        gather = 0;
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setDinoSleeping(true);
    }

    @Override
    public void tick() {
        if (gather > 0) {
            gather--;
            if (dino.getNavigation().isDone() || gather == 0) lieDown();
        }
    }

    @Override
    public void stop() {
        gather = 0;
        dino.setDinoSleeping(false);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return false;
    }
}
