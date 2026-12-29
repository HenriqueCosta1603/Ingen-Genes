package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/** 2.0.78: out of the water it crawls to the nearest one; if there is none in reach, anywhere. */
public class LivingBeachedGoal extends Goal {
    private final GeneAnimalEntity animal;
    private final double pace;
    private int wait;

    public LivingBeachedGoal(GeneAnimalEntity animal, double pace) {
        this.animal = animal;
        this.pace = pace;
        setFlags(EnumSet.of(Flag.MOVE));
    }

    @Override
    public boolean canUse() { return !animal.isInWater() && animal.onGround(); }

    @Override
    public void start() { wait = 0; }

    @Override
    public void stop() { animal.getNavigation().stop(); }

    @Override
    public void tick() {
        if (--wait > 0) return;
        wait = 20;
        if (animal.getNavigation().isInProgress()) return;
        BlockPos water = LivingSwimGoal.water(animal, 14, true);
        if (water != null && animal.getNavigation().moveTo(water.getX() + 0.5D, water.getY(), water.getZ() + 0.5D, pace)) return;
        Vec3 any = net.minecraft.world.entity.ai.util.DefaultRandomPos.getPos(animal, 10, 4);
        if (any != null) animal.getNavigation().moveTo(any.x, any.y, any.z, pace);
    }
}
