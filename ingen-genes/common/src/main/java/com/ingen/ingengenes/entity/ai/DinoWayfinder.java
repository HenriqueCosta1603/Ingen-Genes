package com.ingen.ingengenes.entity.ai;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.level.pathfinder.PathType;
import org.jetbrains.annotations.Nullable;

/** Over land to a place far beyond the reach of a path: one leg of about twenty blocks after the other, each of them a path that the animal knows it can walk, round water and cliffs. */
public class DinoWayfinder {
    /** What step says: on its way; as near as it gets (the place is in a wall, under the ground or on a tower); no way through. */
    public static final int GOING = 0, NEAR = 1, LOST = 2;
    private static final int LEG = 20;
    /** Directions that it tries for the next leg, in degrees off the straight one; the first side is the one it took last. */
    private static final int[] ASIDE = {0, 30, -30, 60, -60, 90, -90, 125, -125, 160};
    private final Mob mob;
    @Nullable
    private BlockPos leg;
    private int ticks, idle, tries, side = 1;
    private double best, closest = Double.MAX_VALUE;

    public DinoWayfinder(Mob mob) { this.mob = mob; }

    /** Stops where it is; the next step looks for a new leg. */
    public void halt() { leg = null; }

    /** Sets out anew. */
    public void forget() {
        leg = null;
        tries = 0;
        closest = Double.MAX_VALUE;
    }

    /** Once a tick. */
    public int step(ServerLevel level, BlockPos goal, double speed) {
        ticks++;
        double left = flat(goal);
        if (left < closest - 3.0D) {
            closest = left;
            tries = 0;
        }
        if (leg != null) {
            double d = flat(leg);
            if (d < best - 0.5D) {
                best = d;
                idle = 0;
            } else idle++;
            if (d < 3.0D || idle > 60 || mob.getNavigation().isDone()) leg = null;
            else if (ticks % 10 == 0) mob.getNavigation().setSpeedModifier(speed);
            return GOING;
        }
        if (ticks % 5 != 0) return GOING;
        Path way = choose(level, goal, left);
        if (way == null || ++tries > 24) return left < 16.0D ? NEAR : LOST;
        leg = way.getTarget();
        best = Double.MAX_VALUE;
        idle = 0;
        mob.getNavigation().moveTo(way, speed);
        return GOING;
    }

    @Nullable
    private Path choose(ServerLevel level, BlockPos goal, double left) {
        double course = Math.atan2(goal.getZ() + 0.5D - mob.getZ(), goal.getX() + 0.5D - mob.getX());
        Path second = null;
        // each leg that brought it no nearer lets it turn off further, always to the same side, so that it walks round a lake instead of to and fro
        for (int i = Math.min(tries / 2, 5); i < ASIDE.length; i++) {
            double a = course + side * ASIDE[i] * Mth.DEG_TO_RAD, far = ASIDE[i] == 0 ? Math.min(LEG, left) : LEG;
            BlockPos p = far == left ? goal : BlockPos.containing(mob.getX() + far * Math.cos(a), mob.getY(), mob.getZ() + far * Math.sin(a));
            if (!level.hasChunkAt(p)) continue;
            BlockPos top = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, p);
            if (level.getFluidState(top.below()).is(FluidTags.WATER) || level.getFluidState(top.below()).is(FluidTags.LAVA)) continue;
            Path way = mob.getNavigation().createPath(far == left && Math.abs(goal.getY() - mob.getY()) < 8.0D ? goal : top, 2);
            if (way == null || way.getEndNode() == null) continue;
            double done = Math.sqrt(way.getEndNode().distanceToSqr(mob.blockPosition()));
            if (tries < 12 && !mob.isInWater() && wet(way)) { // swims only when there is no way round
                if (second == null) second = way;
                continue;
            }
            if (way.canReach() || done > 0.6D * far) {
                if (ASIDE[i] != 0) side = ASIDE[i] * side > 0 ? 1 : -1;
                return way;
            }
            if (second == null && done > 4.0D) second = way;
        }
        return second;
    }

    private static boolean wet(Path way) {
        for (int i = 0; i < way.getNodeCount(); i++) if (way.getNode(i).type == PathType.WATER) return true;
        return false;
    }

    private double flat(BlockPos p) { return Math.hypot(p.getX() + 0.5D - mob.getX(), p.getZ() + 0.5D - mob.getZ()); }
}
