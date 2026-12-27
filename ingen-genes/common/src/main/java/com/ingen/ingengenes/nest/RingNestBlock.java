package com.ingen.ingengenes.nest;

import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.genetics.DinoEggData;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * The nest of NewDinos.broods, three blocks across: long eggs in pairs, in a ring round an empty middle, where the parent sits. No plants
 * help here, the eggs grow only while an adult sits on the nest and for a while after it has left (WARM).
 */
public class RingNestBlock extends DinoNestBlock {
    public static final int MAX_RING = 16;
    public static final MapCodec<RingNestBlock> CODEC = simpleCodec(RingNestBlock::new);
    public static final IntegerProperty RING = IntegerProperty.create("eggs", 0, MAX_RING);
    private static final VoxelShape SHAPE = Block.box(0, 0, 0, 16, 4, 16);
    private static final VoxelShape FLOOR = Block.box(0, 0, 0, 16, 2, 16);

    public RingNestBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(RING, WARM);
    }

    @Override
    public IntegerProperty eggs() {
        return RING;
    }

    @Override
    public int room() {
        return MAX_RING;
    }

    @Override
    public boolean ring() {
        return true;
    }

    @Override
    public boolean takes(DinoEggData egg) {
        return NewDinos.broods(egg.species());
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return FLOOR;
    }
}
