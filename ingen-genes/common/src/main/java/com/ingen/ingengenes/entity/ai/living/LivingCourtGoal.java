package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/** 2.0.77: the male struts up to a female, blows up his neck, bows, coos and turns on the spot (LivingHabits.courts). She may walk off; he often follows and starts again. */
public class LivingCourtGoal extends Goal {
    /** The clip in ticks, and between which ticks he turns once round. */
    private static final int LENGTH = 72, FROM = 9, TO = 60;
    private final GeneAnimalEntity male;
    private final double pace;
    private GeneAnimalEntity bride;
    private int wait = 100, walk, t;
    private float yaw;

    public LivingCourtGoal(GeneAnimalEntity male, double pace) {
        this.male = male;
        this.pace = pace;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    private static boolean calm(GeneAnimalEntity a) {
        return a.isAlive() && !a.isBaby() && a.flight() == BaseDinoEntity.FLIGHT_NONE && a.onGround() && !a.isInWater() && a.hurtTime == 0 && !a.isDinoSleeping() && !a.isPassenger() && !a.frightened();
    }

    @Override
    public boolean canUse() {
        if (--wait > 0) return false;
        wait = 40;
        if (!male.isMale() || !calm(male) || male.dinoAction() != DinoAnimations.ACT_NONE) return false;
        bride = null;
        for (GeneAnimalEntity o : male.level().getEntitiesOfClass(GeneAnimalEntity.class, male.getBoundingBox().inflate(8.0D, 2.0D, 8.0D), o -> o.kind() == male.kind() && !o.isMale() && calm(o)))
            if (bride == null || male.distanceToSqr(o) < male.distanceToSqr(bride)) bride = o;
        return bride != null;
    }

    @Override
    public boolean canContinueToUse() { return calm(male) && bride.isAlive() && (t > 0 ? t < LENGTH : walk < 160 && calm(bride)); }

    @Override
    public void start() { walk = t = 0; }

    @Override
    public void stop() {
        male.setDinoAction(DinoAnimations.ACT_NONE);
        male.getNavigation().stop();
        wait = male.getRandom().nextInt(3) == 0 ? 20 : 300 + male.getRandom().nextInt(500);
    }

    @Override
    public void tick() {
        if (t == 0) {
            male.getLookControl().setLookAt(bride, 30.0F, 30.0F);
            Vec3 way = bride.position().subtract(male.position());
            double gap = male.getBbWidth() + 0.45D;
            if (way.horizontalDistance() > gap) {
                if (walk++ % 10 == 0) male.getNavigation().moveTo(bride, pace);
                if (way.horizontalDistance() < gap + 1.0D && male.getNavigation().isDone()) male.getMoveControl().setWantedPosition(bride.getX(), bride.getY(), bride.getZ(), pace);
                return;
            }
            male.getNavigation().stop();
            yaw = (float) (Mth.atan2(way.z, way.x) * Mth.RAD_TO_DEG) - 90.0F;
            male.setDinoAction(DinoAnimations.ACT_BOW);
            male.coo();
        }
        t++;
        if (t == 38) male.coo();
        float at = yaw + 360.0F * Mth.clamp((t - FROM) / (float) (TO - FROM), 0.0F, 1.0F);
        male.setYRot(Mth.wrapDegrees(at));
        male.yBodyRot = male.yHeadRot = male.getYRot();
    }
}
