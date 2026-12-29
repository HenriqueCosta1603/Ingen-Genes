package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/** 2.0.74: climbs up the trunk of a tree (LivingHabits.climbs), clings to it for a minute or two just below the crown, and comes down again. */
public class LivingTrunkGoal extends Goal {
    private enum Step { WALK, UP, CLING, DOWN, DONE }

    private static final double CLIMB = 0.012D;
    private final GeneAnimalEntity animal;
    private final double pace;
    private int wait = 300;
    private Step step = Step.DONE;
    private int time;
    /** The free block at the foot of the trunk, and the way from there to the wood. */
    private BlockPos foot;
    private Direction side;
    private double top;

    public LivingTrunkGoal(GeneAnimalEntity animal, double pace) {
        this.animal = animal;
        this.pace = pace;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private boolean calm() {
        return animal.hurtTime == 0 && !animal.isInLove() && !animal.isLeashed() && !animal.isInWater() && animal.rival == null && !animal.isPassenger();
    }

    @Override
    public boolean canUse() {
        if (--wait > 0) return false;
        wait = 100;
        com.ingen.ingengenes.entity.LivingHabits habits = com.ingen.ingengenes.entity.LivingHabits.of(animal.kind());
        if (habits.climber != null && animal.getVariant() != habits.climber) return false;
        double length = habits.climbLength * animal.getScale() * animal.getAgeScale();
        if (!calm() || !animal.onGround() || animal.dinoAction() != DinoAnimations.ACT_NONE || !animal.level().isDay()) return false;
        BlockPos at = animal.blockPosition();
        foot = null;
        for (int i = 0; i < 300; i++) {
            BlockPos p = at.offset(animal.getRandom().nextInt(15) - 7, animal.getRandom().nextInt(3) - 1, animal.getRandom().nextInt(15) - 7);
            if (!log(p)) continue;
            for (Direction d : Direction.Plane.HORIZONTAL) { // the nearest side of the nearest trunk
                BlockPos f = p.relative(d);
                if (foot != null && f.distSqr(at) >= foot.distSqr(at)) continue;
                int high = 0;
                while (high < 6 && log(p.above(high)) && free(f.above(high))) high++;
                if (high < 2 || high < length + 0.6D || free(f.below())) continue;
                foot = f;
                side = d.getOpposite();
                top = f.getY() + high - length - 0.1D;
            }
        }
        return foot != null;
    }

    private boolean log(BlockPos p) {
        return animal.level().getBlockState(p).is(BlockTags.LOGS);
    }

    private boolean free(BlockPos p) {
        Level level = animal.level();
        return level.getBlockState(p).getCollisionShape(level, p).isEmpty() && level.getFluidState(p).isEmpty();
    }

    /** Where its middle is while it holds on: against the bark. */
    private Vec3 hold() {
        double off = 0.5D - animal.getBbWidth() * 0.5D - 0.005D;
        return new Vec3(foot.getX() + 0.5D + side.getStepX() * off, foot.getY(), foot.getZ() + 0.5D + side.getStepZ() * off);
    }

    @Override
    public void start() {
        time = 0;
        Path path = animal.getNavigation().createPath(foot, 0); // the usual path ends a block short
        step = path != null && path.canReach() ? Step.WALK : Step.DONE;
        if (step == Step.WALK) animal.getNavigation().moveTo(path, pace);
    }

    @Override
    public boolean canContinueToUse() {
        return step != Step.DONE && calm() && (step == Step.WALK || log(BlockPos.containing(animal.position()).relative(side)));
    }

    private void go(Step s, int action) {
        step = s;
        time = 0;
        animal.setDinoAction(action);
    }

    @Override
    public void tick() {
        time++;
        Vec3 h = hold();
        if (step == Step.WALK) {
            double dx = h.x - animal.getX(), dz = h.z - animal.getZ(), d = Math.sqrt(dx * dx + dz * dz);
            if (time > 1600) step = Step.DONE;
            else if (d < 0.12D) {
                animal.getNavigation().stop();
                animal.turnTo(side.toYRot(), 12.0F);
                if (Math.abs(net.minecraft.util.Mth.wrapDegrees(side.toYRot() - animal.getYRot())) < 3.0F) {
                    animal.setNoGravity(true);
                    go(Step.UP, DinoAnimations.ACT_CLAMBER);
                }
            } else if (animal.getNavigation().isDone()) { // the last step: in front of the bark first, so that the corner of the trunk is not in the way
                boolean before = Math.abs(side.getStepX() != 0 ? dz : dx) < 0.1D;
                if (d > 2.0D) step = Step.DONE;
                else if (before) animal.getMoveControl().setWantedPosition(h.x, h.y, h.z, pace);
                else animal.getMoveControl().setWantedPosition(foot.getX() + 0.5D - side.getStepX() * 0.2D, h.y, foot.getZ() + 0.5D - side.getStepZ() * 0.2D, pace);
            }
            return;
        }
        double y = animal.getY();
        if (step == Step.UP && (y += CLIMB) >= top) go(Step.CLING, DinoAnimations.ACT_CLING);
        else if (step == Step.CLING && (time > 1200 + animal.getId() % 600 || !animal.level().isDay())) go(Step.DOWN, DinoAnimations.ACT_CLAMBER);
        else if (step == Step.DOWN && (y -= CLIMB) <= foot.getY()) {
            y = foot.getY();
            step = Step.DONE;
        }
        animal.setDeltaMovement(Vec3.ZERO);
        animal.setPos(h.x, y, h.z);
        animal.turnTo(side.toYRot(), 20.0F);
        animal.setYHeadRot(animal.getYRot());
    }

    @Override
    public void stop() {
        step = Step.DONE;
        wait = 2400 + animal.getRandom().nextInt(2400);
        animal.setNoGravity(false);
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.getNavigation().stop();
    }
}
