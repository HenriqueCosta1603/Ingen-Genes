package com.ingen.ingengenes.block.machine;

import com.ingen.ingengenes.registry.LabRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.Container;
import net.minecraft.world.Containers;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.ItemInteractionResult;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jetbrains.annotations.Nullable;

/**
 * 2.0.68: base of every lab machine. The block with this state holds the inventory; the rest of the body is made of
 * {@link MachinePartBlock}s that send clicks, digging and hoppers here.
 *
 * <p>FORMED is false in machines saved before 2.0.68 (they were one block). Those are drawn small enough to fit their
 * block, keep working, and grow to the real size by themselves as soon as the blocks they need are free.
 */
public abstract class MachineBlock extends BaseEntityBlock {
    public static final DirectionProperty FACING = HorizontalDirectionalBlock.FACING;
    public static final BooleanProperty FORMED = BooleanProperty.create("formed");
    private static final int FORM_INTERVAL = 20;

    private final String bodyId;

    protected MachineBlock(Properties properties, String bodyId) {
        super(properties.noOcclusion());
        this.bodyId = bodyId;
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(FORMED, false));
    }

    public MachineBody body() {
        return MachineBody.of(bodyId);
    }

    public String bodyId() {
        return bodyId;
    }

    /** False for blocks of this type that hold no machine (upper half of a pre-2.0.68 incubator). */
    public boolean isBase(BlockState state) {
        return true;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, FORMED);
    }

    // ------------------------------------------------------------------ placing and growing
    @Nullable
    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction facing = context.getHorizontalDirection().getOpposite();
        if (!hasRoom(context, context.getClickedPos(), facing)) return null;
        return defaultBlockState().setValue(FACING, facing).setValue(FORMED, true);
    }

    /** Whether the body fits with its lower left block at {@code base}. */
    public boolean hasRoom(BlockPlaceContext context, BlockPos base, Direction facing) {
        Level level = context.getLevel();
        MachineBody body = body();
        for (int dy = 0; dy < body.height; dy++) {
            for (int dx = 0; dx < body.width; dx++) {
                BlockPos p = MachineBody.cell(base, facing, dx, dy);
                if (level.isOutsideBuildHeight(p) || !level.getWorldBorder().isWithinBounds(p)
                        || !level.getBlockState(p).canBeReplaced(context)) return false;
                if (context.getPlayer() != null && !level.isUnobstructed(blockForCollision(), p, CollisionContext.of(context.getPlayer()))) {
                    return false;
                }
            }
        }
        return true;
    }

    private static BlockState blockForCollision() {
        return Blocks.STONE.defaultBlockState();
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, @Nullable LivingEntity placer, ItemStack stack) {
        super.setPlacedBy(level, pos, state, placer, stack);
        if (!level.isClientSide && state.getValue(FORMED)) placeParts(level, pos, state);
    }

    private void placeParts(Level level, BlockPos pos, BlockState state) {
        MachineBody body = body();
        Direction facing = state.getValue(FACING);
        for (int dy = 0; dy < body.height; dy++) {
            for (int dx = 0; dx < body.width; dx++) {
                if (dx == 0 && dy == 0) continue;
                level.setBlock(MachineBody.cell(pos, facing, dx, dy), LabRegistries.MACHINE_PART.get().defaultBlockState()
                        .setValue(MachinePartBlock.FACING, facing).setValue(MachinePartBlock.DX, dx)
                        .setValue(MachinePartBlock.DY, dy), Block.UPDATE_ALL);
            }
        }
    }

    /** Server tick of the body: a machine from an older version takes its real size once there is air for it. */
    protected void tickBody(Level level, BlockPos pos, BlockState state) {
        if (state.getValue(FORMED) || (level.getGameTime() + pos.asLong()) % FORM_INTERVAL != 0) return;
        MachineBody body = body();
        Direction facing = state.getValue(FACING);
        for (int dy = 0; dy < body.height; dy++) {
            for (int dx = 0; dx < body.width; dx++) {
                if (dx == 0 && dy == 0) continue;
                BlockPos p = MachineBody.cell(pos, facing, dx, dy);
                if (!level.isLoaded(p) || level.isOutsideBuildHeight(p) || !level.isEmptyBlock(p)
                        || !level.getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(p)).isEmpty()) return;
            }
        }
        BlockState formed = state.setValue(FORMED, true);
        level.setBlock(pos, formed, Block.UPDATE_ALL);
        placeParts(level, pos, formed);
    }

    /** Ticker of both sides: animation on the client, body and {@code server} logic on the server. */
    @Nullable
    protected <T extends BlockEntity> BlockEntityTicker<T> bodyTicker(Level level, BlockState state, @Nullable BlockEntityTicker<T> server) {
        if (!isBase(state)) return null;
        if (level.isClientSide) {
            return (l, p, s, be) -> {
                if (be instanceof MachineEntity machine) {
                    machine.clientTick();
                    machine.machineAnim().tick(machine);
                }
            };
        }
        return (l, p, s, be) -> {
            tickBody(l, p, s);
            if (server != null) server.tick(l, p, l.getBlockState(p), be);
        };
    }

    // ------------------------------------------------------------------ breaking
    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean movedByPiston) {
        if (!state.is(newState.getBlock()) && isBase(state)) {
            if (level.getBlockEntity(pos) instanceof Container container) {
                Containers.dropContents(level, pos, container);
                level.updateNeighbourForOutputSignal(pos, state.getBlock());
            }
            super.onRemove(state, level, pos, newState, movedByPiston);
            if (state.getValue(FORMED)) removeParts(level, pos, state);
            return;
        }
        super.onRemove(state, level, pos, newState, movedByPiston);
    }

    private void removeParts(Level level, BlockPos pos, BlockState state) {
        MachineBody body = body();
        Direction facing = state.getValue(FACING);
        for (int dy = 0; dy < body.height; dy++) {
            for (int dx = 0; dx < body.width; dx++) {
                BlockPos p = MachineBody.cell(pos, facing, dx, dy);
                BlockState part = level.getBlockState(p);
                if (part.getBlock() instanceof MachinePartBlock && MachinePartBlock.basePos(part, p).equals(pos)) {
                    level.setBlock(p, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL | Block.UPDATE_SUPPRESS_DROPS);
                }
            }
        }
    }

    // ------------------------------------------------------------------ using it
    @Override
    protected ItemInteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player,
                                              InteractionHand hand, BlockHitResult hit) {
        if (!stack.isEmpty() && level.getBlockEntity(pos) instanceof MachineEntity machine && MachineUse.insert(machine, level, pos, player, stack)) {
            return ItemInteractionResult.sidedSuccess(level.isClientSide);
        }
        // the off hand must not open the GUI after the main hand did nothing
        return ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (player.getMainHandItem().isEmpty() && level.getBlockEntity(pos) instanceof MachineEntity machine
                && body().isOutput(pos, state.getValue(FACING), state.getValue(FORMED), hit.getLocation())
                && MachineUse.takeOutput(machine, level, pos, player)) {
            return InteractionResult.sidedSuccess(level.isClientSide);
        }
        if (!level.isClientSide && level.getBlockEntity(pos) instanceof MenuProvider provider) player.openMenu(provider);
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override
    protected boolean triggerEvent(BlockState state, Level level, BlockPos pos, int id, int param) {
        super.triggerEvent(state, level, pos, id, param);
        BlockEntity be = level.getBlockEntity(pos);
        return be != null && be.triggerEvent(id, param);
    }

    // ------------------------------------------------------------------ shape, light, rotation
    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        MachineBody body = body();
        return state.getValue(FORMED) || body.single() ? body.shape(0, 0, state.getValue(FACING)) : Shapes.block();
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
        return RenderShape.ENTITYBLOCK_ANIMATED;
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
