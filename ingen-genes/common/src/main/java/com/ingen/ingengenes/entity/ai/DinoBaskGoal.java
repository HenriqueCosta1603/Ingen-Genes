package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Warms up like a lizard: while the sun is low it looks for a place that the sun reaches, turns its left flank to it and leans
 * its hump over (the "bask" animation). Once warm it runs faster and holds out longer in a chase (BaseDinoEntity#isWarm);
 * rain, water and time cool it down. That the hump took in heat is one of the ideas of those who described Concavenator;
 * nobody knows what it was for.
 */
public class DinoBaskGoal extends Goal {
    /** Warmth taken in per tick; a full bask lasts about 27 seconds. */
    private static final int GAIN = BaseDinoEntity.WARM_FULL / 500;
    private static final int WALK = 300;

    private final BaseDinoEntity dino;
    @Nullable
    private Vec3 spot;
    private int walking;
    private boolean there;

    public DinoBaskGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    /** 1 = in the east (morning), -1 = in the west (late afternoon), 0 = too high, down, or behind clouds. */
    private int sun() {
        if (!dino.level().dimensionType().hasSkyLight() || dino.level().isRaining()) return 0;
        long time = dino.level().getDayTime() % 24000L;
        return time < 4500L ? 1 : time > 8500L && time < 11800L ? -1 : 0;
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isInWater()
                && !dino.isPassenger() && !dino.isLeashed();
    }

    @Override
    public boolean canUse() {
        if (dino.warmth() > BaseDinoEntity.WARM_FULL / 4 || !calm() || !dino.onGround() || sun() == 0) return false;
        if (dino.getRandom().nextInt(reducedTickDelay(60)) != 0) return false;
        spot = findSpot();
        return spot != null;
    }

    /** Here if the sun shines on it, or else the nearest of some places around. */
    @Nullable
    private Vec3 findSpot() {
        if (sunny(dino.position())) return dino.position();
        Vec3 best = null;
        for (int i = 0; i < 16; i++) {
            double a = dino.getRandom().nextDouble() * Math.PI * 2.0D, r = 3.0D + dino.getRandom().nextDouble() * 13.0D;
            BlockPos top = dino.level().getHeightmapPos(Heightmap.Types.MOTION_BLOCKING, BlockPos.containing(dino.getX() + Math.cos(a) * r, dino.getY(), dino.getZ() + Math.sin(a) * r));
            if (Math.abs(top.getY() - dino.getY()) > 3.0D || !dino.level().getFluidState(top.below()).isEmpty()) continue;
            Vec3 to = Vec3.atBottomCenterOf(top);
            if ((best == null || dino.distanceToSqr(to) < dino.distanceToSqr(best)) && sunny(to)) best = to;
        }
        return best;
    }

    private boolean sunny(Vec3 at) {
        Vec3 hump = at.add(0.0D, dino.getBbHeight(), 0.0D);
        double a = dino.level().getTimeOfDay(1.0F) * Math.PI * 2.0D;
        Vec3 sky = hump.add(new Vec3(-Math.sin(a), Math.max(0.1D, Math.cos(a)), 0.0D).normalize().scale(32.0D));
        return dino.level().clip(new ClipContext(hump, sky, ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, dino)).getType() == HitResult.Type.MISS;
    }

    @Override
    public void start() {
        walking = 0;
        there = false;
    }

    @Override
    public boolean canContinueToUse() {
        if (spot == null || !calm() || sun() == 0 || dino.warmth() >= BaseDinoEntity.WARM_FULL || walking > WALK || dino.hurtTime > 0) return false;
        Player near = dino.level().getNearestPlayer(dino, 5.0D);
        return near == null || !near.isSprinting();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (spot == null) return;
        if (!there) {
            walking++;
            there = dino.position().subtract(spot).horizontalDistanceSqr() < 2.0D;
            if (!there) {
                if (walking % 20 == 1 && !dino.getNavigation().moveTo(spot.x, spot.y, spot.z, DinoSpecies.STROLL_MULT)) walking = WALK + 1;
                return;
            }
        }
        dino.getNavigation().stop();
        float yaw = sun() > 0 ? 0.0F : 180.0F; // south or north: the sun is at its left
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 3.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        if (Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) > 10.0F) return;
        dino.setDinoAction(DinoAnimations.ACT_BASK);
        dino.warm(GAIN);
        if (dino.tickCount % 40 == 0 && !sunny(dino.position())) walking = WALK + 1; // the shade has come
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_BASK) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        spot = null;
    }
}
