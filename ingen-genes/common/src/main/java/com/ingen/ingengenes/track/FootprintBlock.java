package com.ingen.ingengenes.track;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * The print of a dinosaur foot on soft ground (DinoTracks). It cannot be touched and is in nobody's way: whatever is placed or
 * flows there replaces it. It fades within some minutes, rain washes it off.
 */
public class FootprintBlock extends Block {
    public enum Foot implements StringRepresentable {
        /** Three slender toes with claws. */
        CLAWED("clawed"),
        /** Three short, blunt toes. */
        BLUNT("blunt"),
        /** A round pad. */
        ROUND("round");

        private final String id;

        Foot(String id) {
            this.id = id;
        }

        @Override
        public String getSerializedName() {
            return id;
        }

        public static Foot of(DinoSpecies.Clade clade) {
            return switch (clade) {
                case SAUROPOD -> ROUND;
                case ORNITHISCHIAN -> BLUNT;
                default -> CLAWED;
            };
        }
    }

    public static final MapCodec<FootprintBlock> CODEC = simpleCodec(FootprintBlock::new);
    /** Ground soft enough to take a print. */
    public static final TagKey<Block> SOFT = TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "takes_footprints"));
    public static final EnumProperty<Foot> FOOT = EnumProperty.create("foot", Foot.class);
    public static final IntegerProperty SIZE = IntegerProperty.create("size", 0, 2);
    /** Where the toes point, in eighths of a turn, clockwise from the north. */
    public static final IntegerProperty TURN = IntegerProperty.create("turn", 0, 7);
    /** Quarter of the block the print lies in: 1 = east half, 2 = south half. */
    public static final IntegerProperty QUARTER = IntegerProperty.create("quarter", 0, 3);

    public FootprintBlock(Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any().setValue(FOOT, Foot.CLAWED).setValue(SIZE, 1).setValue(TURN, 0).setValue(QUARTER, 0));
    }

    @Override
    protected MapCodec<? extends Block> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FOOT, SIZE, TURN, QUARTER);
    }

    /** Leaves a print where the foot stands, if the ground takes one and nothing else is there. */
    public static void press(ServerLevel level, Vec3 at, float yaw, Foot foot, int size) {
        BlockPos pos = BlockPos.containing(at.x, at.y + 0.3D, at.z); // a foot sinks into mud
        BlockState there = level.getBlockState(pos);
        Block print = TrackRegistries.FOOTPRINT.get();
        if (!there.isAir() && !there.is(print) || !level.getBlockState(pos.below()).is(SOFT)) return;
        BlockState s = print.defaultBlockState().setValue(FOOT, foot).setValue(SIZE, size)
                .setValue(TURN, Math.floorMod(Math.round((yaw + 180.0F) / 45.0F), 8))
                .setValue(QUARTER, (Mth.frac(at.x) >= 0.5D ? 1 : 0) + (Mth.frac(at.z) >= 0.5D ? 2 : 0));
        if (s != there) level.setBlock(pos, s, Block.UPDATE_CLIENTS);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return Shapes.empty(); // the ground under it is what a player aims at
    }

    @Override
    protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        return level.getBlockState(pos.below()).is(SOFT);
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction side, BlockState other, LevelAccessor level, BlockPos pos, BlockPos otherPos) {
        return side == Direction.DOWN && !state.canSurvive(level, pos) ? Blocks.AIR.defaultBlockState() : super.updateShape(state, side, other, level, pos, otherPos);
    }

    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (level.isRainingAt(pos) || random.nextInt(4) == 0) level.removeBlock(pos, false);
    }
}
