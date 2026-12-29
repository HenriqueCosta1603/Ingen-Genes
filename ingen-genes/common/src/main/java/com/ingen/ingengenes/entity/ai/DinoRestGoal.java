package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;

import java.util.EnumSet;

/**
 * 2.0.23: lying down awake. After a meal, in the midday heat (siesta) or just now and then, a calm dinosaur lies down
 * and looks around for 20-60 s. A herd sentinel stands guard instead (head up, scanning) during the herd's night.
 */
public class DinoRestGoal extends Goal {
    private final BaseDinoEntity dino;
    private int ticks;
    private boolean guard;

    public DinoRestGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.JUMP));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.onGround() && !dino.isInWater() && dino.alarmTicks() <= 0
                && !dino.isDinoSleeping() && dino.getLastHurtByMob() == null;
    }

    @Override
    public boolean canUse() {
        if (!calm()) return false;
        if (dino.isSentinel() && dino.bedtime()) {
            if (dino.getRandom().nextInt(reducedTickDelay(80)) != 0) return false;
            guard = true;
            return true;
        }
        guard = false;
        if (dino.hungry() || dino.thirst() > 60.0F) return false;
        int oneIn = 900;
        if (dino.restAfterMeal() > 0) oneIn = 60;
        else if (DinoTemperament.midday(dino.level()) && dino.temperament().activity() != DinoTemperament.Activity.NOCTURNAL) oneIn = 300;
        else if (dino.temperament().activity() == DinoTemperament.Activity.NOCTURNAL && dino.level().isDay()) oneIn = 200;
        if (dino.hasGene(com.ingen.ingengenes.genetics.ExtraGene.SLEEPLESS)) oneIn *= 4;
        return dino.getRandom().nextInt(reducedTickDelay(oneIn)) == 0;
    }

    @Override
    public void start() {
        ticks = guard ? 300 + dino.getRandom().nextInt(300) : 400 + dino.getRandom().nextInt(800);
        dino.getNavigation().stop();
        dino.setDinoAction(guard ? DinoAnimations.ACT_ALERT : DinoAnimations.ACT_REST);
    }

    @Override
    public boolean canContinueToUse() {
        if (!calm() || ticks <= 0) return false;
        // a player running at it makes it get up (unless it is a big predator that does not care)
        Player near = dino.level().getNearestPlayer(dino, 4.0D);
        return near == null || !near.isSprinting() || dino.temperament().defense() == DinoTemperament.Defense.FIGHT;
    }

    @Override
    public void tick() {
        ticks--;
        dino.getNavigation().stop();
        if (guard && ticks % 60 == 0 && dino.getRandom().nextInt(4) == 0) {
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
        }
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_REST || dino.dinoAction() == DinoAnimations.ACT_ALERT) {
            dino.setDinoAction(DinoAnimations.ACT_NONE);
        }
    }
}
