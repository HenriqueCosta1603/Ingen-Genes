package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/** 2.0.77: stands up with its back against the trunk of a tree and rubs up and down (LivingHabits.rubs): it scratches itself and leaves its smell for the others. */
public class LivingRubGoal extends Goal {
    private static final int RUB = 240;
    private final GeneAnimalEntity animal;
    private final double pace;
    private int wait = 300, walk, time;
    private BlockPos foot;
    private Direction side;

    public LivingRubGoal(GeneAnimalEntity animal, double pace) {
        this.animal = animal;
        this.pace = pace;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private boolean calm() {
        return animal.getTarget() == null && animal.hurtTime == 0 && !animal.isInLove() && !animal.isLeashed() && !animal.isInWater() && !animal.isPassenger();
    }

    private boolean log(BlockPos p) {
        return animal.level().getBlockState(p).is(BlockTags.LOGS);
    }

    private boolean free(BlockPos p) {
        return animal.level().getBlockState(p).getCollisionShape(animal.level(), p).isEmpty() && animal.level().getFluidState(p).isEmpty();
    }

    @Override
    public boolean canUse() {
        if (--wait > 0) return false;
        wait = 100;
        if (animal.isBaby() || !calm() || !animal.onGround() || animal.dinoAction() != DinoAnimations.ACT_NONE) return false;
        BlockPos at = animal.blockPosition();
        foot = null;
        for (int i = 0; i < 200; i++) {
            BlockPos p = at.offset(animal.getRandom().nextInt(17) - 8, animal.getRandom().nextInt(3) - 1, animal.getRandom().nextInt(17) - 8);
            if (!log(p) || !log(p.above()) || !log(p.above(2))) continue;
            for (Direction d : Direction.Plane.HORIZONTAL) {
                BlockPos f = p.relative(d);
                if (foot != null && f.distSqr(at) >= foot.distSqr(at) || free(f.below()) || !free(f) || !free(f.above()) || !free(f.above(2)) || !free(f.relative(d)) || !free(f.relative(d).above())) continue;
                foot = f;
                side = d.getOpposite();
            }
        }
        return foot != null;
    }

    /** Its back touches the bark there. */
    private Vec3 place() {
        double off = 0.5D - animal.getBbWidth() * 0.5D - 0.02D;
        return new Vec3(foot.getX() + 0.5D + side.getStepX() * off, foot.getY(), foot.getZ() + 0.5D + side.getStepZ() * off);
    }

    @Override
    public void start() {
        walk = 400;
        time = 0;
        Path path = animal.getNavigation().createPath(foot, 1);
        if (path == null || !path.canReach()) walk = 0;
        else animal.getNavigation().moveTo(path, pace);
    }

    @Override
    public boolean canContinueToUse() {
        return walk > 0 && time < RUB && calm() && log(foot.relative(side));
    }

    @Override
    public void tick() {
        Vec3 to = place(), off = to.subtract(animal.position()).multiply(1.0D, 0.0D, 1.0D);
        if (time == 0) {
            walk--;
            if (off.lengthSqr() > 0.03D) {
                if (off.lengthSqr() < 4.0D || animal.getNavigation().isDone()) {
                    animal.getNavigation().stop();
                    if (off.lengthSqr() > 9.0D) walk = 0;
                    animal.getMoveControl().setWantedPosition(to.x, to.y, to.z, pace);
                }
                return;
            }
            float want = side.getOpposite().toYRot();
            animal.turnTo(want, 6.0F);
            animal.setYHeadRot(animal.getYRot());
            if (Math.abs(Mth.wrapDegrees(want - animal.getYRot())) > 3.0F) return;
            animal.setDinoAction(DinoAnimations.ACT_RUB);
        }
        time++;
        animal.getNavigation().stop();
        if (time % 20 == 0 && animal.level() instanceof ServerLevel level) {
            BlockPos bark = foot.relative(side).above();
            BlockState s = level.getBlockState(bark);
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s), foot.getX() + 0.5D + side.getStepX() * 0.45D, foot.getY() + 1.4D, foot.getZ() + 0.5D + side.getStepZ() * 0.45D, 5, 0.15D, 0.3D, 0.15D, 0.02D);
            level.playSound(null, bark, s.getSoundType().getHitSound(), animal.getSoundSource(), 0.4F, 0.7F);
        }
    }

    @Override
    public void stop() {
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.getNavigation().stop();
        wait = 3000 + animal.getRandom().nextInt(3000);
    }
}
