package com.ingen.ingengenes.entity;

import com.ingen.ingengenes.lab.GeneAnimal;
import com.ingen.ingengenes.registry.ModRegistries;
import dev.architectury.event.events.common.TickEvent;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.village.poi.PoiManager;
import net.minecraft.world.entity.ai.village.poi.PoiTypes;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.NaturalSpawner;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;

/** 2.0.77: pigeons live where people live. Like the cats of the game they come by themselves to a village that has beds, by day, a small flock at a time, and never to the wild. */
public final class PigeonFlocks {
    private static final int EVERY = 1200, MOST = 8;

    private PigeonFlocks() {}

    public static void init() {
        TickEvent.SERVER_LEVEL_POST.register(level -> {
            if (level.dimension() == Level.OVERWORLD && level.getGameTime() % EVERY == 0 && level.getGameRules().getBoolean(GameRules.RULE_DOMOBSPAWNING)) come(level);
        });
    }

    private static void come(ServerLevel level) {
        ServerPlayer player = level.getRandomPlayer();
        if (player == null || !level.isDay() || level.isRaining()) return;
        RandomSource r = level.random;
        for (int tries = 0; tries < 6; tries++) {
            int x = player.getBlockX() + (12 + r.nextInt(24)) * (r.nextBoolean() ? 1 : -1), z = player.getBlockZ() + (12 + r.nextInt(24)) * (r.nextBoolean() ? 1 : -1);
            BlockPos at = new BlockPos(x, player.getBlockY(), z);
            if (!level.hasChunksAt(at.offset(-10, 0, -10), at.offset(10, 0, 10))) continue;
            at = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, at);
            if (!level.isCloseToVillage(at, 2) || !free(level, at)) continue;
            if (level.getPoiManager().getCountInRange(p -> p.is(PoiTypes.HOME), at, 48, PoiManager.Occupancy.ANY) < 3) continue;
            if (level.getEntitiesOfClass(GeneAnimalEntity.class, new AABB(at).inflate(96.0D, 48.0D, 96.0D), g -> g.kind() == GeneAnimal.PIGEON).size() >= MOST) return;
            for (int i = 3 + r.nextInt(3); i > 0; i--) {
                BlockPos p = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, at.offset(r.nextInt(5) - 2, 0, r.nextInt(5) - 2));
                if (Math.abs(p.getY() - at.getY()) > 2 || !free(level, p)) continue;
                GeneAnimalEntity one = ModRegistries.GENE_ANIMALS.get(GeneAnimal.PIGEON).get().spawn(level, p, MobSpawnType.NATURAL);
                if (one != null) one.home = at;
            }
            return;
        }
    }

    private static boolean free(ServerLevel level, BlockPos p) {
        var type = ModRegistries.GENE_ANIMALS.get(GeneAnimal.PIGEON).get();
        return level.getBlockState(p.below()).isFaceSturdy(level, p.below(), net.minecraft.core.Direction.UP) && NaturalSpawner.isValidEmptySpawnBlock(level, p, level.getBlockState(p), level.getFluidState(p), type);
    }
}
