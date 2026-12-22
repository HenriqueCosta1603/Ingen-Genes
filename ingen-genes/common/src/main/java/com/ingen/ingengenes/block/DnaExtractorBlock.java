package com.ingen.ingengenes.block;

import com.ingen.ingengenes.block.entity.DnaExtractorBlockEntity;
import com.ingen.ingengenes.block.entity.LabMachineBlockEntity;
import com.ingen.ingengenes.block.machine.MachineBlock;
import com.ingen.ingengenes.registry.ModRegistries;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import org.jetbrains.annotations.Nullable;

/** DNA Extractor. Had no direction before 2.0.68: those face north. */
public class DnaExtractorBlock extends MachineBlock {
    public static final MapCodec<DnaExtractorBlock> CODEC = simpleCodec(DnaExtractorBlock::new);

    public DnaExtractorBlock(Properties properties) {
        super(properties, "dna_extractor");
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return CODEC;
    }

    @Nullable
    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new DnaExtractorBlockEntity(pos, state);
    }

    @Nullable
    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        if (type != ModRegistries.DNA_EXTRACTOR_BE.get()) return null;
        return bodyTicker(level, state, createTickerHelper(type, ModRegistries.DNA_EXTRACTOR_BE.get(), LabMachineBlockEntity::serverTick));
    }
}
