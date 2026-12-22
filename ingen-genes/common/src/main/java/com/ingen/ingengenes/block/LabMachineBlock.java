package com.ingen.ingengenes.block;

import com.ingen.ingengenes.block.machine.MachineBlock;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import org.jetbrains.annotations.Nullable;

import java.util.function.BiFunction;
import java.util.function.Supplier;

/**
 * Block of a DNA lab machine or storage: faces the player when placed, right-click uses it or opens the GUI,
 * breaking it drops the contents. {@code ticker} is null for storage blocks. Body and interaction: {@link MachineBlock}.
 */
public class LabMachineBlock extends MachineBlock {
    private final Supplier<? extends BlockEntityType<?>> type;
    private final BiFunction<BlockPos, BlockState, BlockEntity> factory;
    @Nullable
    private final BlockEntityTicker<BlockEntity> ticker;
    private final MapCodec<LabMachineBlock> codec;

    public LabMachineBlock(Properties properties, String bodyId, Supplier<? extends BlockEntityType<?>> type,
                           BiFunction<BlockPos, BlockState, BlockEntity> factory, @Nullable BlockEntityTicker<BlockEntity> ticker) {
        super(properties, bodyId);
        this.type = type;
        this.factory = factory;
        this.ticker = ticker;
        this.codec = simpleCodec(p -> new LabMachineBlock(p, bodyId, type, factory, ticker));
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return codec;
    }

    @Nullable
    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return factory.apply(pos, state);
    }

    @Nullable
    @Override
    @SuppressWarnings("unchecked")
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> given) {
        return given != type.get() ? null : bodyTicker(level, state, (BlockEntityTicker<T>) ticker);
    }
}
