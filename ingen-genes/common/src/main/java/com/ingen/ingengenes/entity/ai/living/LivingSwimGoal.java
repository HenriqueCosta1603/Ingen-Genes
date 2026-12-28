package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.LandRandomPos;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/** 2.0.77: goes into the water now and then, swims about on the surface and comes out again (LivingHabits.swims). Frightened, it stays in. */
public class LivingSwimGoal extends Goal {
    private final GeneAnimalEntity animal;
    private final double pace;
    private int wait = 100, legs, time;

    public LivingSwimGoal(GeneAnimalEntity animal, double pace) {
        this.animal = animal;
        this.pace = pace;
        setFlags(EnumSet.of(Flag.MOVE, Flag.JUMP));
    }

    /** The surface of water at least two blocks wide, the nearest of some tries. */
    @Nullable
    public static BlockPos water(GeneAnimalEntity animal, int range, boolean nearest) {
        BlockPos at = animal.blockPosition(), best = null;
        for (int i = 0; i < 160; i++) {
            BlockPos p = at.offset(animal.getRandom().nextInt(2 * range + 1) - range, animal.getRandom().nextInt(5) - 3, animal.getRandom().nextInt(2 * range + 1) - range);
            if (!open(animal, p) || !open(animal, p.east()) && !open(animal, p.west()) || !open(animal, p.north()) && !open(animal, p.south())) continue;
            if (!nearest && p.distSqr(at) > 9.0D) return p;
            if (best == null || p.distSqr(at) < best.distSqr(at)) best = p;
        }
        return best;
    }

    private static boolean open(GeneAnimalEntity animal, BlockPos p) {
        return animal.level().isLoaded(p) && animal.level().getFluidState(p).is(FluidTags.WATER) && animal.level().getBlockState(p.above()).isAir();
    }

    private boolean calm() {
        return animal.getTarget() == null && !animal.isInLove() && !animal.isLeashed() && !animal.isDinoSleeping();
    }

    @Override
    public boolean canUse() {
        if (!calm()) return false;
        if (animal.isInWater()) {
            legs = animal.frightened() ? 3 : 1;
            return true;
        }
        if (--wait > 0) return false;
        wait = 200;
        if (animal.getRandom().nextInt(3) != 0) return false;
        legs = 5 + animal.getRandom().nextInt(6);
        return water(animal, 16, true) != null;
    }

    @Override
    public void start() {
        time = 0;
        next();
    }

    private void next() {
        time = 0;
        legs--;
        BlockPos p = legs > 0 || animal.frightened() ? water(animal, animal.isInWater() ? 9 : 16, !animal.isInWater()) : null;
        if (p != null) {
            animal.getNavigation().moveTo(p.getX() + 0.5D, p.getY(), p.getZ() + 0.5D, speed());
            return;
        }
        Vec3 land = LandRandomPos.getPos(animal, 14, 5);
        if (land != null) animal.getNavigation().moveTo(land.x, land.y, land.z, speed());
    }

    /** Clumsy ashore, quick in the water. */
    private double speed() {
        return pace * (animal.isInWater() ? 2.6D : 1.0D) * (animal.frightened() ? 1.6D : 1.0D);
    }

    @Override
    public boolean canContinueToUse() {
        return calm() && (legs > 0 || animal.isInWater() || animal.getNavigation().isInProgress() && time < 300);
    }

    @Override
    public void tick() {
        if (++time > 300 || animal.getNavigation().isDone() && time > 10) next();
    }

    @Override
    public void stop() {
        animal.getNavigation().stop();
        wait = 800 + animal.getRandom().nextInt(1200);
    }
}
