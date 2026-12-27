package com.ingen.ingengenes.nest;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.genetics.DinoEggData;
import com.ingen.ingengenes.item.DinoEggItem;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.ItemInteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jetbrains.annotations.Nullable;

/**
 * A hollow of earth, two blocks across, with the eggs in it. The eggs grow only while rotting plants lie over them (WARM): the parents
 * see to that, or a player does with leaves, grass or hay. Sneaking with an empty hand takes an egg, and the colony does not like it.
 */
public class DinoNestBlock extends BaseEntityBlock {
    public static final int MAX_EGGS = 5;
    public static final MapCodec<DinoNestBlock> CODEC = simpleCodec(DinoNestBlock::new);
    public static final IntegerProperty EGGS = IntegerProperty.create("eggs", 0, MAX_EGGS);
    public static final BooleanProperty WARM = BooleanProperty.create("warm");
    public static final TagKey<Item> COVER = TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "nest_cover"));
    private static final VoxelShape SHAPE = Block.box(0, 0, 0, 16, 6, 16);
    /** Low, so that the young walk in and out; they lie on top of the plants. */
    private static final VoxelShape FLOOR = Block.box(0, 0, 0, 16, 4.5, 16);

    public DinoNestBlock(Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any().setValue(eggs(), 0).setValue(WARM, false));
    }

    /** The number of eggs in the block state; the other kind of nest holds more. */
    public IntegerProperty eggs() {
        return EGGS;
    }

    public int room() {
        return MAX_EGGS;
    }

    /** The parent sits on the eggs (RingNestBlock), instead of plants. */
    public boolean ring() {
        return false;
    }

    public boolean takes(DinoEggData egg) {
        return NewDinos.nests(egg.species());
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(EGGS, WARM);
    }

    @Override
    protected RenderShape getRenderShape(BlockState state) {
        return RenderShape.MODEL;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return FLOOR;
    }

    @Override
    protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        return level.getBlockState(pos.below()).isFaceSturdy(level, pos.below(), Direction.UP);
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction side, BlockState other, LevelAccessor level, BlockPos pos, BlockPos otherPos) {
        return side == Direction.DOWN && !state.canSurvive(level, pos) ? Blocks.AIR.defaultBlockState()
                : super.updateShape(state, side, other, level, pos, otherPos);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new DinoNestBlockEntity(pos, state);
    }

    @Nullable
    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        return level.isClientSide ? null : createTickerHelper(type, NestRegistries.DINO_NEST_BE.get(), DinoNestBlockEntity::serverTick);
    }

    @Override
    protected ItemInteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
        if (!(level.getBlockEntity(pos) instanceof DinoNestBlockEntity nest)) return ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        if (stack.is(COVER) && !ring()) {
            if (level.isClientSide) return ItemInteractionResult.SUCCESS;
            if (!nest.cover()) return ItemInteractionResult.CONSUME;
            stack.consume(1, player);
            return ItemInteractionResult.SUCCESS;
        }
        DinoEggData egg = DinoEggItem.data(stack);
        if (egg == null) return ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        if (level.isClientSide) return ItemInteractionResult.SUCCESS;
        if (!takes(egg)) {
            player.displayClientMessage(Component.translatable(ring() ? "message.ingen_genes.nest.wrong_egg_ring" : "message.ingen_genes.nest.wrong_egg"), true);
        } else if (nest.add(egg)) {
            stack.consume(1, player);
        } else {
            player.displayClientMessage(Component.translatable("message.ingen_genes.nest.full"), true);
        }
        return ItemInteractionResult.CONSUME;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (level.isClientSide) return InteractionResult.SUCCESS;
        if (!(level.getBlockEntity(pos) instanceof DinoNestBlockEntity nest)) return InteractionResult.PASS;
        if (player.isShiftKeyDown() && nest.count() > 0) {
            ItemStack egg = nest.takeEgg();
            if (!player.getInventory().add(egg)) player.drop(egg, false);
            level.playSound(null, pos, SoundEvents.ITEM_PICKUP, SoundSource.BLOCKS, 0.5F, 0.8F);
            DinoNesting.anger(level, pos, player);
        } else if (nest.count() == 0) {
            player.displayClientMessage(Component.translatable("message.ingen_genes.nest.empty"), true);
        } else {
            player.displayClientMessage(Component.translatable(nest.heated() ? "message.ingen_genes.nest.heated" : nest.warm() ? "message.ingen_genes.nest.warm" : ring() ? "message.ingen_genes.nest.cold_ring" : "message.ingen_genes.nest.cold",
                    nest.count(), nest.percent()), true);
        }
        return InteractionResult.CONSUME;
    }

    @Override
    public BlockState playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
        if (!level.isClientSide && state.getValue(eggs()) > 0) DinoNesting.anger(level, pos, player);
        return super.playerWillDestroy(level, pos, state, player);
    }

    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState next, boolean moved) {
        if (!state.is(next.getBlock()) && level.getBlockEntity(pos) instanceof DinoNestBlockEntity nest) nest.spill();
        super.onRemove(state, level, pos, next, moved);
    }
}
