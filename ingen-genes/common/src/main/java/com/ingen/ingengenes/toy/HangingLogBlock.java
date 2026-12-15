package com.ingen.ingengenes.toy;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jetbrains.annotations.Nullable;

/**
 * 2.0.23: a log hanging from a chain under a block. Dinosaurs (and players) hit it and it swings like a pendulum
 * (the swing is a block event, so every client animates it without custom packets; see HangingLogRenderer).
 */
public class HangingLogBlock extends BaseEntityBlock {
    public static final MapCodec<HangingLogBlock> CODEC = simpleCodec(HangingLogBlock::new);
    public static final EnumProperty<Direction.Axis> AXIS = BlockStateProperties.HORIZONTAL_AXIS;
    private static final VoxelShape SHAPE_X = Shapes.or(Block.box(0, 1, 4, 16, 9, 12), Block.box(7, 9, 7, 9, 16, 9));
    private static final VoxelShape SHAPE_Z = Shapes.or(Block.box(4, 1, 0, 12, 9, 16), Block.box(7, 9, 7, 9, 16, 9));
    public static final int EVENT_SWING = 1;

    public HangingLogBlock(Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any().setValue(AXIS, Direction.Axis.X));
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(AXIS);
    }

    @Nullable
    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction.Axis axis = context.getHorizontalDirection().getClockWise().getAxis();
        BlockState state = this.defaultBlockState().setValue(AXIS, axis);
        return state.canSurvive(context.getLevel(), context.getClickedPos()) ? state : null;
    }

    @Override
    protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        return Block.canSupportCenter(level, pos.above(), Direction.DOWN) || level.getBlockState(pos.above()).is(this);
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction direction, BlockState neighbor, LevelAccessor level,
                                     BlockPos pos, BlockPos neighborPos) {
        if (direction == Direction.UP && !state.canSurvive(level, pos)) {
            return net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();
        }
        return super.updateShape(state, direction, neighbor, level, pos, neighborPos);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return state.getValue(AXIS) == Direction.Axis.X ? SHAPE_X : SHAPE_Z;
    }

    @Override
    protected RenderShape getRenderShape(BlockState state) {
        return RenderShape.ENTITYBLOCK_ANIMATED;
    }

    @Override
    protected void attack(BlockState state, Level level, BlockPos pos, Player player) {
        hit(level, pos, player.getLookAngle(), 1.0F);
        super.attack(state, level, pos, player);
    }

    /** Swing the log away from {@code from} (a direction, e.g. the hitter's look); strength 0.5 nudge - 2 hard hit. */
    public static void hit(Level level, BlockPos pos, Vec3 direction, float strength) {
        BlockState state = level.getBlockState(pos);
        if (!(state.getBlock() instanceof HangingLogBlock) || level.isClientSide) return;
        double along = state.getValue(AXIS) == Direction.Axis.X ? direction.z : direction.x;
        int push = (int) Math.round(Math.signum(along == 0 ? 1 : along) * Math.min(30.0F, 9.0F * strength));
        level.blockEvent(pos, state.getBlock(), EVENT_SWING, push);
        level.playSound(null, pos, net.minecraft.sounds.SoundEvents.WOOD_HIT, net.minecraft.sounds.SoundSource.BLOCKS,
                0.8F, 0.8F + level.random.nextFloat() * 0.2F);
        level.playSound(null, pos, net.minecraft.sounds.SoundEvents.CHAIN_STEP, net.minecraft.sounds.SoundSource.BLOCKS, 0.5F, 1.0F);
    }

    @Nullable
    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new HangingLogBlockEntity(pos, state);
    }

    @Nullable
    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        return level.isClientSide ? createTickerHelper(type, ToyRegistries.HANGING_LOG_BE.get(), HangingLogBlockEntity::clientTick) : null;
    }
}
