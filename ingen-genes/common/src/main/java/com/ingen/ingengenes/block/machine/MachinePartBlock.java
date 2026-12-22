package com.ingen.ingengenes.block.machine;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.ItemInteractionResult;
import net.minecraft.world.WorldlyContainer;
import net.minecraft.world.WorldlyContainerHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * 2.0.68: invisible block that fills the rest of a machine bigger than one block. It has no item, no drop and no data:
 * everything goes to the base block, {@code DX} blocks to the left and {@code DY} down.
 */
public class MachinePartBlock extends HorizontalDirectionalBlock implements WorldlyContainerHolder {
    public static final MapCodec<MachinePartBlock> CODEC = simpleCodec(MachinePartBlock::new);
    public static final IntegerProperty DX = IntegerProperty.create("dx", 0, 2);
    public static final IntegerProperty DY = IntegerProperty.create("dy", 0, 2);

    public MachinePartBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(DX, 0).setValue(DY, 0));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, DX, DY);
    }

    public static BlockPos basePos(BlockState state, BlockPos pos) {
        return pos.relative(MachineBody.right(state.getValue(FACING)), -state.getValue(DX)).below(state.getValue(DY));
    }

    /** State of the machine this part belongs to, or null if it is an orphan. */
    private static BlockState base(BlockState state, BlockGetter level, BlockPos pos) {
        BlockState base = level.getBlockState(basePos(state, pos));
        return base.getBlock() instanceof MachineBlock block && block.isBase(base) && base.getValue(MachineBlock.FORMED)
                && base.getValue(MachineBlock.FACING) == state.getValue(FACING)
                && state.getValue(DX) < block.body().width && state.getValue(DY) < block.body().height ? base : null;
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction direction, BlockState neighbor, LevelAccessor level, BlockPos pos,
                                     BlockPos neighborPos) {
        if (level.hasChunkAt(basePos(state, pos)) && base(state, level, pos) == null) return Blocks.AIR.defaultBlockState();
        return super.updateShape(state, direction, neighbor, level, pos, neighborPos);
    }

    // ------------------------------------------------------------------ digging one part digs the machine
    @Override
    protected float getDestroyProgress(BlockState state, Player player, BlockGetter level, BlockPos pos) {
        BlockState base = base(state, level, pos);
        return base == null ? 1.0F : base.getDestroyProgress(player, level, basePos(state, pos));
    }

    @Override
    public BlockState playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
        BlockState base = base(state, level, pos);
        if (!level.isClientSide && base != null) {
            level.destroyBlock(basePos(state, pos), !player.isCreative() && player.hasCorrectToolForDrops(base), player);
        }
        return super.playerWillDestroy(level, pos, state, player);
    }

    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean movedByPiston) {
        super.onRemove(state, level, pos, newState, movedByPiston);
        // explosions, /setblock...: the machine goes with its part
        if (!level.isClientSide && !newState.is(this) && base(state, level, pos) != null) {
            level.destroyBlock(basePos(state, pos), true);
        }
    }

    @Override
    public ItemStack getCloneItemStack(LevelReader level, BlockPos pos, BlockState state) {
        BlockState base = base(state, level, pos);
        return base == null ? ItemStack.EMPTY : new ItemStack(base.getBlock());
    }

    // ------------------------------------------------------------------ using
    @Override
    protected ItemInteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player,
                                              InteractionHand hand, BlockHitResult hit) {
        BlockState base = base(state, level, pos);
        return base == null ? ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION
                : base.useItemOn(stack, level, player, hand, hit.withPosition(basePos(state, pos)));
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        BlockState base = base(state, level, pos);
        return base == null ? InteractionResult.PASS : base.useWithoutItem(level, player, hit.withPosition(basePos(state, pos)));
    }

    @Override
    public WorldlyContainer getContainer(BlockState state, LevelAccessor level, BlockPos pos) {
        return base(state, level, pos) != null
                && level.getBlockEntity(basePos(state, pos)) instanceof net.minecraft.world.Container container
                ? new MachinePartContainer(container) : null;
    }

    @Override
    protected boolean hasAnalogOutputSignal(BlockState state) {
        return true;
    }

    @Override
    protected int getAnalogOutputSignal(BlockState state, Level level, BlockPos pos) {
        BlockState base = base(state, level, pos);
        return base != null && base.hasAnalogOutputSignal() ? base.getAnalogOutputSignal(level, basePos(state, pos)) : 0;
    }

    // ------------------------------------------------------------------ shape and light
    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        BlockState base = base(state, level, pos);
        return base == null ? Shapes.block()
                : ((MachineBlock) base.getBlock()).body().shape(state.getValue(DX), state.getValue(DY), state.getValue(FACING));
    }

    @Override
    protected VoxelShape getVisualShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return Shapes.empty();
    }

    @Override
    protected float getShadeBrightness(BlockState state, BlockGetter level, BlockPos pos) {
        return 1.0F;
    }

    @Override
    protected boolean propagatesSkylightDown(BlockState state, BlockGetter level, BlockPos pos) {
        return true;
    }

    @Override
    protected RenderShape getRenderShape(BlockState state) {
        return RenderShape.INVISIBLE;
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        return state.setValue(FACING, rotation.rotate(state.getValue(FACING)));
    }

    @Override
    protected BlockState mirror(BlockState state, Mirror mirror) {
        return state.rotate(mirror.getRotation(state.getValue(FACING)));
    }
}
