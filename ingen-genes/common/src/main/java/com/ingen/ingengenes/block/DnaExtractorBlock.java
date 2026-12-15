package com.ingen.ingengenes.block;

import com.ingen.ingengenes.block.entity.DnaExtractorBlockEntity;
import com.ingen.ingengenes.block.entity.LabMachineBlockEntity;
import com.ingen.ingengenes.registry.ModRegistries;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import org.jetbrains.annotations.Nullable;

public class DnaExtractorBlock extends BaseEntityBlock {
    public static final MapCodec<DnaExtractorBlock> CODEC = simpleCodec(DnaExtractorBlock::new);

    public DnaExtractorBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return CODEC;
    }

    @Override
    public RenderShape getRenderShape(BlockState state) {
        return RenderShape.MODEL;
    }

    @Nullable
    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new DnaExtractorBlockEntity(pos, state);
    }

    @Nullable
    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        return level.isClientSide ? null : createTickerHelper(type, ModRegistries.DNA_EXTRACTOR_BE.get(), LabMachineBlockEntity::serverTick);
    }

    /** 2.0.10: right-click opens the extractor GUI (2.0.9 had no way to put items in). */
    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        return LabMachineBlock.openMenu(level, pos, player);
    }

    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean movedByPiston) {
        LabMachineBlock.dropContents(state, level, pos, newState);
        super.onRemove(state, level, pos, newState, movedByPiston);
    }
}
