package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.block.BushBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/** 2.0.77: a hunter comes: into the nearest tuft of grass, and flat on the ground until it is gone; nobody finds it there who does not step on it (LivingHabits.hides). */
public class LivingHideGoal extends Goal {
    private final GeneAnimalEntity animal;
    private final double flee;
    @Nullable
    private BlockPos cover;
    private Vec3 from;
    private int time, quiet, wait;

    public LivingHideGoal(GeneAnimalEntity animal, double flee) {
        this.animal = animal;
        this.flee = flee;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    /** Grass, fern, flowers, crops: anything that grows and can be walked through. */
    public static boolean covers(BlockState s) {
        return s.getBlock() instanceof BushBlock && !s.is(BlockTags.SAPLINGS) && s.getFluidState().isEmpty() && !s.is(net.minecraft.world.level.block.Blocks.LILY_PAD) && !s.is(net.minecraft.world.level.block.Blocks.SWEET_BERRY_BUSH) && !s.is(net.minecraft.world.level.block.Blocks.WITHER_ROSE);
    }

    @Nullable
    private LivingEntity hunter(double r) {
        LivingEntity best = null;
        for (LivingEntity e : animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(r, 4.0D, r), e -> LivingTunnelGoal.frightening(animal, e)))
            if ((best == null || animal.distanceToSqr(e) < animal.distanceToSqr(best)) && animal.hasLineOfSight(e)) best = e;
        return best;
    }

    @Override
    public boolean canUse() {
        if (wait > 0) wait--;
        if (animal.isInWater() || animal.isLeashed() || animal.isPassenger() || wait > 0 && !animal.frightened()) return false;
        LivingEntity e = animal.getLastHurtByMob() != null && animal.frightened() ? animal.getLastHurtByMob() : (animal.tickCount + animal.getId()) % 6 < 2 ? hunter(8.0D) : null;
        if (e == null) return false;
        from = e.position();
        return true;
    }

    @Override
    public void start() {
        time = quiet = 0;
        animal.setDinoSleeping(false);
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.callOut();
        animal.frighten(1);
        GeneAnimalEntity mate = animal.mate();
        if (mate != null && mate.distanceToSqr(animal) < 100.0D) mate.frighten(40);
        find();
    }

    /** The nearest cover that is not on the way to the hunter. */
    private void find() {
        cover = null;
        BlockPos me = animal.blockPosition();
        double best = Double.MAX_VALUE;
        for (BlockPos p : BlockPos.betweenClosed(me.offset(-10, -1, -10), me.offset(10, 1, 10))) {
            if (!covers(animal.level().getBlockState(p))) continue;
            Vec3 c = Vec3.atBottomCenterOf(p);
            double mine = Math.sqrt(c.distanceToSqr(animal.position())), its = Math.sqrt(c.distanceToSqr(from));
            if (its < 2.0D || its < mine) continue;
            double score = mine - its * 0.3D;
            if (score < best) {
                best = score;
                cover = p.immutable();
            }
        }
        if (cover != null && !animal.getNavigation().moveTo(cover.getX() + 0.5D, cover.getY(), cover.getZ() + 0.5D, 0, flee)) cover = null;
        if (cover == null) {
            Vec3 away = net.minecraft.world.entity.ai.util.DefaultRandomPos.getPosAway(animal, 12, 4, from);
            if (away != null) animal.getNavigation().moveTo(away.x, away.y, away.z, flee);
        }
    }

    @Override
    public boolean canContinueToUse() {
        return !animal.isInWater() && time < 1200 && quiet < 60;
    }

    @Override
    public void tick() {
        time++;
        boolean under = covers(animal.level().getBlockState(animal.blockPosition()));
        if (animal.dinoAction() == DinoAnimations.ACT_COWER) {
            animal.getNavigation().stop();
            LivingEntity e = time % 10 == 0 ? hunter(10.0D) : null;
            if (time % 10 == 0) quiet = e == null ? quiet + 10 : 0;
            if (!under || animal.hurtTime > 0 || e != null && e.distanceToSqr(animal) < 0.7D) { // found: on to the next tuft
                if (e != null) from = e.position();
                animal.setDinoAction(DinoAnimations.ACT_NONE);
                find();
            }
            return;
        }
        if (cover != null && under && (animal.getNavigation().isDone() || animal.blockPosition().equals(cover) && cover.distToCenterSqr(animal.getX(), cover.getY() + 0.5D, animal.getZ()) < 0.09D)) {
            animal.getNavigation().stop();
            animal.setDinoAction(DinoAnimations.ACT_COWER);
            for (Mob m : animal.level().getEntitiesOfClass(Mob.class, animal.getBoundingBox().inflate(16.0D, 6.0D, 16.0D), m -> m.getTarget() == animal)) animal.loseInterest(m);
            return;
        }
        if (animal.getNavigation().isDone()) {
            LivingEntity e = hunter(12.0D);
            if (e == null) quiet += 5;
            else from = e.position();
            if (e != null || animal.frightened()) find();
        }
    }

    @Override
    public void stop() {
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.getNavigation().stop();
        wait = 10;
    }
}
