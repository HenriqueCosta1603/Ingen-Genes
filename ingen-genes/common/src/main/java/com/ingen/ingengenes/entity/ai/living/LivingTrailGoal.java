package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;

/** 2.0.77: ducklings follow their mother in single file, ashore as on the water, each behind the one before it (LivingHabits.trails). */
public class LivingTrailGoal extends Goal {
    private final GeneAnimalEntity young;
    private final double pace;
    private GeneAnimalEntity ahead;
    private int again;

    public LivingTrailGoal(GeneAnimalEntity young, double pace) {
        this.young = young;
        this.pace = pace;
        setFlags(EnumSet.of(Flag.MOVE));
    }

    /** The one in front of it: the mother, or the next older of the brood. */
    private GeneAnimalEntity ahead() {
        List<GeneAnimalEntity> near = young.level().getEntitiesOfClass(GeneAnimalEntity.class, young.getBoundingBox().inflate(12.0D, 4.0D, 12.0D), o -> o != young && o.isAlive() && o.kind() == young.kind());
        GeneAnimalEntity mother = near.stream().filter(o -> !o.isBaby()).min(Comparator.comparingDouble(o -> o.distanceToSqr(young) + (o.isMale() ? 400.0D : 0.0D))).orElse(null);
        if (mother == null) return null;
        return near.stream().filter(o -> o.isBaby() && o.getId() < young.getId() && o.distanceToSqr(mother) < 64.0D).max(Comparator.comparingInt(GeneAnimalEntity::getId)).orElse(mother);
    }

    private double gap() {
        return 0.25D + (ahead.getBbWidth() + young.getBbWidth()) * 0.5D;
    }

    @Override
    public boolean canUse() {
        if (!young.isBaby() || young.isDinoSleeping() || (young.tickCount + young.getId()) % 10 != 0) return false;
        ahead = ahead();
        return ahead != null && young.distanceTo(ahead) > gap() + 0.4D;
    }

    @Override
    public boolean canContinueToUse() {
        return young.isBaby() && ahead != null && ahead.isAlive() && !ahead.isDinoFlying() && young.distanceToSqr(ahead) < 300.0D;
    }

    @Override
    public void start() { again = 0; }

    @Override
    public void tick() {
        if (--again > 0) return;
        again = adjustedTickDelay(6);
        if (young.getRandom().nextInt(12) == 0) ahead = ahead();
        if (ahead == null) return;
        double d = young.distanceTo(ahead), gap = gap();
        if (d < gap) {
            young.getNavigation().stop();
            return;
        }
        Vec3 behind = ahead.position().subtract(Vec3.directionFromRotation(0.0F, ahead.yBodyRot).scale(gap * 0.8D));
        double hurry = pace * Math.min(2.4D, 1.0D + Math.max(0.0D, d - gap) * 0.5D) * (young.isInWater() ? 2.0D : 1.0D);
        if (d < 3.0D) young.getMoveControl().setWantedPosition(behind.x, ahead.getY(), behind.z, hurry);
        else young.getNavigation().moveTo(ahead, hurry);
    }

    @Override
    public void stop() {
        ahead = null;
        young.getNavigation().stop();
    }
}
