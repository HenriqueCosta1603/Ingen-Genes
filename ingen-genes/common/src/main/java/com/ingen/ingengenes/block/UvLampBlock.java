package com.ingen.ingengenes.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.SectionPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DirectionalBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.SimpleWaterloggedBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** 2.0.78: an ultraviolet tube for the wall, the floor or the ceiling, under water too. A click or redstone switches it. In its light green fluorescent protein shines: crystal jellies, and whoever has their gene. */
public class UvLampBlock extends DirectionalBlock implements SimpleWaterloggedBlock {
    public static final MapCodec<UvLampBlock> CODEC = simpleCodec(UvLampBlock::new);
    public static final BooleanProperty LIT = BlockStateProperties.LIT, POWERED = BlockStateProperties.POWERED, WATERLOGGED = BlockStateProperties.WATERLOGGED;
    /** How far its light makes things shine (blocks). */
    public static final int REACH = 10;

    public UvLampBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.UP).setValue(LIT, true).setValue(POWERED, false).setValue(WATERLOGGED, false));
    }

    @Override
    protected MapCodec<? extends DirectionalBlock> codec() { return CODEC; }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) { builder.add(FACING, LIT, POWERED, WATERLOGGED); }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getClickedFace()).setValue(POWERED, context.getLevel().hasNeighborSignal(context.getClickedPos()))
                .setValue(WATERLOGGED, context.getLevel().getFluidState(context.getClickedPos()).getType() == Fluids.WATER);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return switch (state.getValue(FACING)) {
            case UP -> box(1, 0, 5, 15, 5, 11);
            case DOWN -> box(1, 11, 5, 15, 16, 11);
            case NORTH -> box(1, 5, 11, 15, 11, 16);
            case SOUTH -> box(1, 5, 0, 15, 11, 5);
            case WEST -> box(11, 5, 1, 16, 11, 15);
            case EAST -> box(0, 5, 1, 5, 11, 15);
        };
    }

    @Override
    protected VoxelShape getOcclusionShape(BlockState state, BlockGetter level, BlockPos pos) { return Shapes.empty(); }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide) toggle(state, level, pos, !state.getValue(LIT));
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    private static void toggle(BlockState state, Level level, BlockPos pos, boolean on) {
        level.setBlock(pos, state.setValue(LIT, on), 3);
        level.playSound(null, pos, SoundEvents.LEVER_CLICK, SoundSource.BLOCKS, 0.4F, on ? 0.8F : 0.6F);
    }

    /** Redstone switches it whenever the signal comes or goes. */
    @Override
    protected void neighborChanged(BlockState state, Level level, BlockPos pos, Block from, BlockPos at, boolean moved) {
        boolean power = level.hasNeighborSignal(pos);
        if (level.isClientSide || power == state.getValue(POWERED)) return;
        toggle(state.setValue(POWERED, power), level, pos, power);
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction side, BlockState other, LevelAccessor level, BlockPos pos, BlockPos at) {
        if (state.getValue(WATERLOGGED)) level.scheduleTick(pos, Fluids.WATER, Fluids.WATER.getTickDelay(level));
        return super.updateShape(state, side, other, level, pos, at);
    }

    @Override
    protected FluidState getFluidState(BlockState state) { return state.getValue(WATERLOGGED) ? Fluids.WATER.getSource(false) : super.getFluidState(state); }

    @Override
    protected BlockState rotate(BlockState state, Rotation turn) { return state.setValue(FACING, turn.rotate(state.getValue(FACING))); }

    @Override
    protected BlockState mirror(BlockState state, Mirror mirror) { return state.setValue(FACING, mirror.mirror(state.getValue(FACING))); }

    private static boolean shines(BlockState s) { return s.getBlock() instanceof UvLampBlock && s.getValue(LIT); }

    /** Does the light of such a lamp fall here? Sections without one are passed over at a glance. */
    public static boolean near(Level level, BlockPos at) {
        for (int x = SectionPos.blockToSectionCoord(at.getX() - REACH); x <= SectionPos.blockToSectionCoord(at.getX() + REACH); x++)
            for (int z = SectionPos.blockToSectionCoord(at.getZ() - REACH); z <= SectionPos.blockToSectionCoord(at.getZ() + REACH); z++) {
                LevelChunk chunk = level.getChunkSource().getChunkNow(x, z);
                if (chunk == null) continue;
                for (int y = SectionPos.blockToSectionCoord(at.getY() - REACH); y <= SectionPos.blockToSectionCoord(at.getY() + REACH); y++) {
                    int i = level.getSectionIndexFromSectionY(y);
                    if (i < 0 || i >= chunk.getSectionsCount()) continue;
                    LevelChunkSection s = chunk.getSection(i);
                    if (s.hasOnlyAir() || !s.maybeHas(UvLampBlock::shines)) continue;
                    BlockPos from = new BlockPos(x << 4, y << 4, z << 4);
                    for (int n = 0; n < 4096; n++) if (shines(s.getBlockState(n & 15, n >> 8, n >> 4 & 15)) && from.offset(n & 15, n >> 8, n >> 4 & 15).distSqr(at) <= REACH * REACH) return true;
                }
            }
        return false;
    }
}
