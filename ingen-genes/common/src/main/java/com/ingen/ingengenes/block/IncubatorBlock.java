package com.ingen.ingengenes.block;

import com.ingen.ingengenes.block.entity.IncubatorBlockEntity;
import com.ingen.ingengenes.block.machine.MachineBlock;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.registry.IncubationRegistries;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jetbrains.annotations.Nullable;

/**
 * 2.0.12: incubator. Three sizes: P (small eggs), M (up to medium) and G (any egg).
 *
 * <p>2.0.68: P is one block, M two wide, G two by two. Until then every size was two blocks tall with an UPPER half;
 * the property stays so that old worlds load, and the machine removes its old hood by itself.
 */
public class IncubatorBlock extends MachineBlock {
    public static final EnumProperty<DoubleBlockHalf> HALF = BlockStateProperties.DOUBLE_BLOCK_HALF;
    public static final BooleanProperty LIT = BlockStateProperties.LIT;

    private final DinoSpecies.EggSize size;
    private final MapCodec<IncubatorBlock> codec;

    public IncubatorBlock(Properties properties, DinoSpecies.EggSize size) {
        super(properties, switch (size) {
            case SMALL -> "incubator_small";
            case MEDIUM -> "incubator_medium";
            case LARGE -> "incubator_large";
        });
        this.size = size;
        this.codec = simpleCodec(p -> new IncubatorBlock(p, size));
        registerDefaultState(defaultBlockState().setValue(HALF, DoubleBlockHalf.LOWER).setValue(LIT, false));
    }

    public DinoSpecies.EggSize size() {
        return size;
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return codec;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(HALF, LIT);
    }

    @Override
    public boolean isBase(BlockState state) {
        return state.getValue(HALF) == DoubleBlockHalf.LOWER;
    }

    // ------------------------------------------------------------------ hood of older versions
    @Override
    protected void tickBody(Level level, BlockPos pos, BlockState state) {
        if (!state.getValue(FORMED)) {
            BlockState above = level.getBlockState(pos.above());
            if (above.is(this) && !isBase(above)) {
                level.setBlock(pos.above(), Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL | Block.UPDATE_SUPPRESS_DROPS);
            }
        }
        super.tickBody(level, pos, state);
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction direction, BlockState neighbor, LevelAccessor level,
                                     BlockPos pos, BlockPos neighborPos) {
        if (!isBase(state) && direction == Direction.DOWN && !(neighbor.is(this) && isBase(neighbor))) {
            return Blocks.AIR.defaultBlockState();
        }
        return super.updateShape(state, direction, neighbor, level, pos, neighborPos);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return isBase(state) ? super.getShape(state, level, pos, context) : Shapes.empty();
    }

    @Override
    protected RenderShape getRenderShape(BlockState state) {
        return isBase(state) ? super.getRenderShape(state) : RenderShape.INVISIBLE;
    }

    // ------------------------------------------------------------------ block entity
    @Nullable
    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return isBase(state) ? new IncubatorBlockEntity(pos, state) : null;
    }

    @Nullable
    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        if (type != IncubationRegistries.INCUBATOR_BE.get()) return null;
        return bodyTicker(level, state, createTickerHelper(type, IncubationRegistries.INCUBATOR_BE.get(), IncubatorBlockEntity::serverTick));
    }

    @Override
    protected boolean hasAnalogOutputSignal(BlockState state) {
        return isBase(state);
    }

    @Override
    protected int getAnalogOutputSignal(BlockState state, Level level, BlockPos pos) {
        return level.getBlockEntity(pos) instanceof IncubatorBlockEntity be ? be.comparatorSignal() : 0;
    }
}
