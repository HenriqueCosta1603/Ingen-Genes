package com.ingen.ingengenes.track;

import com.ingen.ingengenes.entity.ai.DinoClampGoal;
import com.mojang.serialization.MapCodec;
import dev.architectury.event.EventResult;
import dev.architectury.event.events.common.InteractionEvent;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ShovelItem;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.EntityCollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Bottomless mud where a giant has trodden (DinoTracks): firm to look at and to whatever is heavy, but an animal of 10 to 200 kg sinks in
 * and is held for a while. Fact: in the Shishugou Formation of Xinjiang small dinosaurs lie one above the other in pits of mud, most likely
 * footprints of sauropods in a marsh of volcanic ash (Eberth et al. 2010). A player digs one with a shovel in mud (block "dug": it stays);
 * the footprint of a giant fills up again after some minutes.
 */
public class MireBlock extends Block {
    public static final MapCodec<MireBlock> CODEC = simpleCodec(MireBlock::new);
    public static final BooleanProperty DUG = BooleanProperty.create("dug");
    /** Lighter ones walk over it, heavier ones reach firm ground (kg). */
    private static final double LIGHT = 10.0D;
    private static final double HEAVY = 200.0D;
    /** From this weight on a foot turns mud into a pit, and from this on into a wide one (kg). */
    private static final double GIANT = 5000.0D;
    private static final double COLOSSUS = 15000.0D;
    /** What it does to every movement of the one that is stuck. */
    private static final Vec3 GRIP = new Vec3(0.2D, 0.1D, 0.2D);

    public MireBlock(Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any().setValue(DUG, false));
    }

    @Override
    protected MapCodec<? extends Block> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(DUG);
    }

    /** A player digs a pit in mud with a shovel. */
    public static void registerEvents() {
        InteractionEvent.RIGHT_CLICK_BLOCK.register((player, hand, pos, side) -> {
            ItemStack tool = player.getItemInHand(hand);
            Level level = player.level();
            if (!(tool.getItem() instanceof ShovelItem) || side != Direction.UP || player.isSpectator() || !player.mayBuild() || !level.getBlockState(pos).is(Blocks.MUD)
                    || !level.getBlockState(pos.above()).getCollisionShape(level, pos.above()).isEmpty()) return EventResult.pass();
            if (!level.isClientSide) {
                level.setBlockAndUpdate(pos, TrackRegistries.MIRE.get().defaultBlockState().setValue(DUG, true));
                level.playSound(null, pos, SoundEvents.SHOVEL_FLATTEN, SoundSource.BLOCKS, 1.0F, 0.7F);
                tool.hurtAndBreak(1, player, hand == InteractionHand.MAIN_HAND ? EquipmentSlot.MAINHAND : EquipmentSlot.OFFHAND);
            }
            return EventResult.interruptTrue();
        });
    }

    /** The foot of a giant comes down there. */
    public static void tread(ServerLevel level, Vec3 at, double mass) {
        if (mass < GIANT) return;
        BlockPos foot = BlockPos.containing(at.x, at.y - 0.3D, at.z);
        int ex = mass < COLOSSUS ? 0 : Mth.frac(at.x) >= 0.5D ? 1 : -1, ez = mass < COLOSSUS ? 0 : Mth.frac(at.z) >= 0.5D ? 1 : -1;
        for (BlockPos p : BlockPos.betweenClosed(foot, foot.offset(ex, 0, ez))) {
            if (level.getBlockState(p).is(Blocks.MUD)) level.setBlockAndUpdate(p, TrackRegistries.MIRE.get().defaultBlockState());
        }
    }

    /** Weighs as much as one that sinks in. */
    public static boolean sinks(Entity e) {
        if (!(e instanceof LivingEntity body) || !e.isPushable() && !(e instanceof Player) || e instanceof Player p && p.isSpectator()) return false;
        double mass = DinoClampGoal.mass(body);
        return mass >= LIGHT && mass <= HEAVY;
    }

    /** Stuck in a pit at this moment. */
    public static boolean holds(Entity e) {
        return !e.isPassenger() && e.level().getBlockState(e.blockPosition()).getBlock() instanceof MireBlock && sinks(e);
    }

    @Override
    protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        if (!(context instanceof EntityCollisionContext c) || c.getEntity() == null || !sinks(c.getEntity())) return Shapes.block();
        // it goes under for two thirds of its height, but at least too deep to climb out
        double bottom = Mth.clamp(1.0D - 0.6D * c.getEntity().getBbHeight(), 0.0D, 0.3D);
        return bottom <= 0.0D ? Shapes.empty() : Shapes.box(0.0D, 0.0D, 0.0D, 1.0D, bottom, 1.0D);
    }

    @Override
    protected void entityInside(BlockState state, Level level, BlockPos pos, Entity entity) {
        if (!sinks(entity) || entity.isPassenger()) return;
        entity.makeStuckInBlock(state, GRIP);
        entity.resetFallDistance();
        if (!(level instanceof ServerLevel server) || !pos.equals(entity.blockPosition()) || entity.tickCount % 20 != 0) return;
        if (server.random.nextInt(3) == 0) {
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.MUD.defaultBlockState()), entity.getX(), pos.getY() + 1.05D, entity.getZ(), 8, 0.3D, 0.05D, 0.3D, 0.05D);
            server.playSound(null, pos, state.getSoundType().getStepSound(), SoundSource.BLOCKS, 0.8F, 0.6F);
        }
        if (entity.onGround() && server.random.nextInt(entity instanceof Player ? 4 : 30) == 0) free(server, pos, entity);
    }

    /** It works itself out over the edge. */
    private static void free(ServerLevel level, BlockPos pos, Entity e) {
        BlockPos best = null;
        for (BlockPos p : BlockPos.betweenClosed(pos.offset(-2, 1, -2), pos.offset(2, 1, 2))) {
            BlockState floor = level.getBlockState(p.below());
            if (floor.getBlock() instanceof MireBlock || !floor.isFaceSturdy(level, p.below(), Direction.UP) || !level.noCollision(e, e.getDimensions(e.getPose()).makeBoundingBox(Vec3.atBottomCenterOf(p)))) continue;
            if (best == null || p.distToCenterSqr(e.position()) < best.distToCenterSqr(e.position())) best = p.immutable();
        }
        if (best == null) return;
        e.teleportTo(best.getX() + 0.5D, best.getY(), best.getZ() + 0.5D);
        level.playSound(null, best, SoundEvents.SLIME_SQUISH, SoundSource.BLOCKS, 0.8F, 0.6F);
    }

    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (!state.getValue(DUG) && random.nextInt(10) == 0 && level.getEntities((Entity) null, new net.minecraft.world.phys.AABB(pos), MireBlock::sinks).isEmpty()) {
            level.setBlockAndUpdate(pos, Blocks.MUD.defaultBlockState());
        }
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) { // gas from below
        if (random.nextInt(24) == 0) level.addParticle(ParticleTypes.BUBBLE_POP, pos.getX() + random.nextDouble(), pos.getY() + 0.95D, pos.getZ() + random.nextDouble(), 0.0D, 0.01D, 0.0D);
    }
}
