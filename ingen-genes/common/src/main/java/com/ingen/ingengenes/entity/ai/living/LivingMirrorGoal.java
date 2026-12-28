package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/** 2.0.77: the male takes his picture in a window for a rival and goes for it, again and again (LivingHabits.fightsMirror). The glass does not mind. */
public class LivingMirrorGoal extends Goal {
    private static final int EVERY = 14;
    private final GeneAnimalEntity bird;
    private final double pace;
    private BlockPos glass, stand;
    private int wait = 60, walk, t, blows;

    public LivingMirrorGoal(GeneAnimalEntity bird, double pace) {
        this.bird = bird;
        this.pace = pace;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    private boolean calm() {
        return bird.isMale() && !bird.isBaby() && bird.flight() == BaseDinoEntity.FLIGHT_NONE && bird.hurtTime == 0 && !bird.isDinoSleeping() && !bird.isInLove() && !bird.isPassenger() && !bird.frightened() && bird.level().isDay();
    }

    private boolean mirrors(BlockPos p) {
        BlockState s = bird.level().getBlockState(p);
        return s.is(BlockTags.IMPERMEABLE) || s.getBlock() instanceof IronBarsBlock && !s.is(Blocks.IRON_BARS);
    }

    private boolean open(BlockPos p) {
        return bird.level().getBlockState(p).getCollisionShape(bird.level(), p).isEmpty() && bird.level().getFluidState(p).isEmpty() && bird.level().getBlockState(p.below()).isFaceSturdy(bird.level(), p.below(), Direction.UP);
    }

    @Override
    public boolean canUse() {
        if (--wait > 0) return false;
        wait = 60;
        if (!calm() || !bird.onGround()) return false;
        glass = null;
        double best = 101.0D;
        for (BlockPos p : BlockPos.betweenClosed(bird.blockPosition().offset(-9, -1, -9), bird.blockPosition().offset(9, 1, 9))) {
            double d = p.distToCenterSqr(bird.getX(), bird.getY(), bird.getZ());
            if (d >= best || !mirrors(p)) continue;
            for (Direction side : Direction.Plane.HORIZONTAL) {
                BlockPos at = p.relative(side);
                double from = at.distToCenterSqr(bird.getX(), bird.getY(), bird.getZ());
                if (from >= best || !open(at)) continue;
                best = from;
                glass = p.immutable();
                stand = at;
            }
        }
        return glass != null;
    }

    @Override
    public boolean canContinueToUse() { return calm() && mirrors(glass) && walk < 200 && t < blows * EVERY; }

    @Override
    public void start() {
        walk = t = 0;
        blows = 6 + bird.getRandom().nextInt(6);
        bird.setDinoAction(DinoAnimations.ACT_NONE);
    }

    @Override
    public void stop() {
        bird.getNavigation().stop();
        wait = t > 0 ? 900 + bird.getRandom().nextInt(1500) : 200;
    }

    @Override
    public void tick() {
        Vec3 pane = Vec3.atCenterOf(glass), edge = pane.add(Vec3.atCenterOf(stand).subtract(pane).scale(bird.level().getBlockState(glass).getBlock() instanceof IronBarsBlock ? 0.36D : 0.72D));
        Vec3 way = edge.subtract(bird.position()).multiply(1.0D, 0.0D, 1.0D);
        if (t == 0 && way.length() > 0.22D) {
            bird.getLookControl().setLookAt(pane.x, pane.y, pane.z);
            if (walk++ % 10 == 0 && way.length() > 1.2D) bird.getNavigation().moveTo(stand.getX() + 0.5D, stand.getY(), stand.getZ() + 0.5D, pace * 1.3D);
            if (way.length() <= 1.2D || bird.getNavigation().isDone()) bird.getMoveControl().setWantedPosition(edge.x, stand.getY(), edge.z, pace);
            return;
        }
        bird.getNavigation().stop();
        float yaw = (float) (Mth.atan2(pane.z - bird.getZ(), pane.x - bird.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        bird.setYRot(Mth.approachDegrees(bird.getYRot(), yaw, 25.0F));
        bird.yBodyRot = bird.yHeadRot = bird.getYRot();
        int at = t++ % EVERY;
        if (t == 1) bird.callOut();
        if (at == 2 && bird.onGround()) bird.setDeltaMovement(0.0D, 0.2D, 0.0D); // jumps at him
        if (at == 3) bird.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        if (at == 7) bird.level().playSound(null, bird.getX(), bird.getY(), bird.getZ(), SoundEvents.GLASS_HIT, bird.getSoundSource(), 0.5F, 1.5F + bird.getRandom().nextFloat() * 0.3F);
    }
}
