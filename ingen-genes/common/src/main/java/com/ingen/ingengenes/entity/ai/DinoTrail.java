package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

/** What one animal knows of the way to the watering place of its herd (Patagotitan, NewDinos.trails), and the march it is on. */
public final class DinoTrail {
    /** Part of the footfalls of a march that leave bare ground. */
    private static final float WEAR = 0.6F;

    /** Water at the shore the herd always goes back to. */
    @Nullable
    BlockPos water;
    /** The way there, from the water to the pasture, a point every few blocks; the herd shares the same list. */
    List<BlockPos> route = List.of();
    /** Game time of the last visit. */
    long visited = -24000L;
    @Nullable
    March march;

    /** Walking in the file; for tests and other goals. */
    public boolean marching() {
        return march != null;
    }

    @Nullable
    public BlockPos water() {
        return water;
    }

    /** One herd on its way: who walks where in the file, and the line the first one has walked. */
    static final class March {
        static final int MUSTER = 0, GO = 1, DRINK = 2, BACK = 3, OVER = 4;

        final List<BaseDinoEntity> file;
        final BlockPos water;
        /** Points still ahead of the first animal. */
        List<Vec3> line;
        int next;
        int phase = MUSTER;
        int since;
        boolean home;
        /** How far the others have closed up at the end of the way back. */
        double closing;
        /** Where the first one has been, one point a metre. */
        final List<Vec3> crumbs = new ArrayList<>();
        final List<DinoTrailGoal.Place> taken = new ArrayList<>();
        int done;

        March(List<BaseDinoEntity> file, BlockPos water, List<Vec3> line) {
            this.file = file;
            this.water = water;
            this.line = line;
        }

        void phase(int to) {
            phase = to;
            since = 0;
        }

        void crumb(Vec3 at) {
            if (crumbs.isEmpty() || crumbs.get(crumbs.size() - 1).subtract(at).horizontalDistanceSqr() >= 1.0D) crumbs.add(at);
        }

        /** How far behind the first one that animal walks, in metres. */
        double behind(BaseDinoEntity d) {
            double sum = 0.0D;
            for (int i = 1; i < file.size(); i++) {
                BaseDinoEntity a = file.get(i - 1), b = file.get(i);
                sum += DinoTrailGoal.GAP * 0.5D * (size(a) + size(b));
                if (b == d) return sum;
            }
            return sum;
        }
    }

    static double size(BaseDinoEntity d) {
        return d.getAgeScale() * d.getScale();
    }

    /** The foot of an animal in the file presses plants flat and, time after time, wears the grass away. */
    void wear(ServerLevel level, Vec3 at) {
        if (march == null || march.phase != March.GO && march.phase != March.BACK || !level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return;
        BlockPos feet = BlockPos.containing(at.x, at.y + 0.2D, at.z);
        press(level, feet, WEAR);
        press(level, feet.relative(Direction.Plane.HORIZONTAL.getRandomDirection(level.getRandom())), WEAR * 0.6F); // a foot is wider than one block
    }

    private static void press(ServerLevel level, BlockPos feet, float wear) {
        BlockState plant = level.getBlockState(feet);
        if (plant.is(DinoMowGoal.GROUND_COVER)) level.destroyBlock(feet, false);
        BlockPos ground = feet.below();
        if (level.getBlockState(ground).is(Blocks.GRASS_BLOCK) && level.isEmptyBlock(feet) && level.getRandom().nextFloat() < wear) {
            level.setBlockAndUpdate(ground, Blocks.DIRT_PATH.defaultBlockState());
        }
    }

    public void save(CompoundTag tag) {
        if (water == null) return;
        tag.putLong("InGenWater", water.asLong());
        tag.putLong("InGenWaterVisit", visited);
        tag.putLongArray("InGenRoute", route.stream().mapToLong(BlockPos::asLong).toArray());
    }

    public void load(CompoundTag tag) {
        if (!tag.contains("InGenWater")) return;
        water = BlockPos.of(tag.getLong("InGenWater"));
        visited = tag.getLong("InGenWaterVisit");
        List<BlockPos> r = new ArrayList<>();
        for (long l : tag.getLongArray("InGenRoute")) r.add(BlockPos.of(l));
        route = List.copyOf(r);
    }

    static double flat(Vec3 a, Vec3 b) {
        return Mth.length(a.x - b.x, a.z - b.z);
    }
}
