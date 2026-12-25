package com.ingen.ingengenes.entity.ai;

import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

import java.util.ArrayList;
import java.util.List;

/** The wells one animal has dug (DinoDelveGoal) and the ground that was there: each dries up after a while, and at once when the animal dies. */
public final class DinoWells {
    /** Five minutes. */
    static final int LASTS = 6000;

    private record Well(BlockPos pos, BlockState ground, long until) {}

    private final List<Well> open = new ArrayList<>();

    public int open() {
        return open.size();
    }

    void dig(ServerLevel level, BlockPos pos) {
        open.add(new Well(pos.immutable(), level.getBlockState(pos), level.getGameTime() + LASTS));
        level.setBlockAndUpdate(pos, Blocks.WATER.defaultBlockState());
    }

    /** Fills in the wells whose time is over, but never over somebody who stands in one. */
    public void tick(ServerLevel level) {
        open.removeIf(w -> level.getGameTime() >= w.until && level.isLoaded(w.pos)
                && level.getEntitiesOfClass(LivingEntity.class, new AABB(w.pos)).isEmpty() && fill(level, w));
    }

    public void fill(ServerLevel level) {
        open.removeIf(w -> !level.isLoaded(w.pos) || fill(level, w));
    }

    private static boolean fill(ServerLevel level, Well w) {
        BlockState now = level.getBlockState(w.pos);
        if (now.is(Blocks.WATER) || now.isAir()) { // what a player has built there stays
            level.setBlockAndUpdate(w.pos, w.ground);
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, w.ground), w.pos.getX() + 0.5D, w.pos.getY() + 1.05D, w.pos.getZ() + 0.5D, 16, 0.3D, 0.05D, 0.3D, 0.02D);
            level.playSound(null, w.pos, SoundEvents.GRAVEL_PLACE, SoundSource.BLOCKS, 0.7F, 0.7F);
        }
        return true;
    }

    public void save(CompoundTag tag) {
        if (open.isEmpty()) return;
        ListTag list = new ListTag();
        for (Well w : open) {
            CompoundTag t = new CompoundTag();
            t.putLong("Pos", w.pos.asLong());
            t.putLong("Until", w.until);
            t.put("Ground", NbtUtils.writeBlockState(w.ground));
            list.add(t);
        }
        tag.put("InGenWells", list);
    }

    public void load(CompoundTag tag, HolderLookup.Provider registries) {
        open.clear();
        for (Tag each : tag.getList("InGenWells", Tag.TAG_COMPOUND)) {
            CompoundTag t = (CompoundTag) each;
            open.add(new Well(BlockPos.of(t.getLong("Pos")), NbtUtils.readBlockState(registries.lookupOrThrow(Registries.BLOCK), t.getCompound("Ground")), t.getLong("Until")));
        }
    }
}
