package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * 2.0.23: skittish species (Defense.FLEE) run from danger they did not feel themselves: a herd mate that was attacked
 * (alarm, see BaseDinoEntity#alertGroup) or a bigger predator of another species that is hunting nearby.
 */
public class DinoFleeGoal extends Goal {
    private final BaseDinoEntity dino;
    @Nullable
    private Vec3 threat;
    private int repath;

    public DinoFleeGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE));
    }

    @Override
    public boolean canUse() {
        if (dino.alarmTicks() > 0 && dino.alarmFrom() != null) {
            threat = dino.alarmFrom();
            return true;
        }
        if (dino.getRandom().nextInt(reducedTickDelay(20)) != 0) return false;
        threat = huntingPredator();
        return threat != null;
    }

    @Nullable
    private Vec3 huntingPredator() {
        List<BaseDinoEntity> near = dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(12.0D),
                o -> o.getType() != dino.getType() && o.isAlive() && o.temperament().hunts() && o.getTarget() != null
                        && o.getBbWidth() * o.getBbHeight() >= dino.getBbWidth() * dino.getBbHeight() * 0.5D);
        return near.isEmpty() ? null : near.get(0).position();
    }

    @Override
    public void start() {
        repath = 0;
        if (dino.isDinoSleeping()) dino.setDinoSleeping(false);
        dino.setDinoAction(com.ingen.ingengenes.entity.anim.DinoAnimations.ACT_NONE);
    }

    @Override
    public boolean canContinueToUse() {
        if (threat == null) return false;
        return dino.alarmTicks() > 0 || dino.distanceToSqr(threat) < 196.0D;
    }

    @Override
    public void tick() {
        if (threat == null) return;
        if (--repath <= 0 || dino.getNavigation().isDone()) {
            repath = 20;
            Vec3 away = DefaultRandomPos.getPosAway(dino, 16, 7, threat);
            if (away != null) dino.getNavigation().moveTo(away.x, away.y, away.z, DinoSpecies.RUN_MULT);
        }
    }

    @Override
    public void stop() {
        threat = null;
    }
}
