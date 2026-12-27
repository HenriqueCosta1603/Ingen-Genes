package com.ingen.ingengenes.entity;

import com.ingen.ingengenes.InGenGenes;
import dev.architectury.registry.registries.DeferredRegister;
import dev.architectury.registry.registries.RegistrySupplier;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/**
 * A small tree that tips over as one piece (DinoFellGoal). It holds the blocks taken out of the world, turns them about the foot of the
 * trunk (FallingTreeRenderer) and, once down, lays the trunk on the ground as logs, scatters leaves and plants a sapling where it stood.
 * It is saved like any entity, so a tree caught falling when the game closes comes down later.
 */
public class FallingTree extends Entity {
    public static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(InGenGenes.MOD_ID, Registries.ENTITY_TYPE);
    public static final RegistrySupplier<EntityType<FallingTree>> TYPE = ENTITIES.register("falling_tree",
            () -> EntityType.Builder.<FallingTree>of(FallingTree::new, MobCategory.MISC).sized(1.0F, 1.0F).noSummon().fireImmune()
                    .clientTrackingRange(8).updateInterval(20)
                    .build(ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "falling_tree").toString()));

    /** Ticks from the first crack to the ground. */
    public static final int FALL = 38;
    private static final int LEAVES = 12;

    private static final EntityDataAccessor<CompoundTag> TREE = SynchedEntityData.defineId(FallingTree.class, EntityDataSerializers.COMPOUND_TAG);
    private static final EntityDataAccessor<Direction> WAY = SynchedEntityData.defineId(FallingTree.class, EntityDataSerializers.DIRECTION);

    /** One block of the tree; its place counts from the foot of the trunk. */
    public record Part(BlockPos at, BlockState state) {}

    private List<Part> parts;
    private int age;

    public FallingTree(EntityType<? extends FallingTree> type, Level level) {
        super(type, level);
        this.noPhysics = true;
    }

    /** Takes the tree out of the world and lets it fall. */
    public static FallingTree fell(ServerLevel level, BlockPos foot, List<BlockPos> blocks, Direction way) {
        FallingTree tree = new FallingTree(TYPE.get(), level);
        List<Part> parts = new ArrayList<>();
        for (BlockPos p : blocks) parts.add(new Part(p.subtract(foot), level.getBlockState(p)));
        tree.entityData.set(TREE, write(parts));
        tree.entityData.set(WAY, way);
        tree.setPos(foot.getX() + 0.5D, foot.getY(), foot.getZ() + 0.5D);
        for (BlockPos p : blocks) level.setBlock(p, level.getFluidState(p).createLegacyBlock(), Block.UPDATE_ALL);
        level.addFreshEntity(tree);
        return tree;
    }

    private static CompoundTag write(List<Part> parts) {
        ListTag list = new ListTag();
        for (Part p : parts) {
            CompoundTag t = NbtUtils.writeBlockState(p.state);
            t.putByteArray("at", new byte[]{(byte) p.at.getX(), (byte) p.at.getY(), (byte) p.at.getZ()});
            list.add(t);
        }
        CompoundTag tag = new CompoundTag();
        tag.put("parts", list);
        return tag;
    }

    public List<Part> parts() {
        if (parts == null) {
            List<Part> read = new ArrayList<>();
            for (Tag t : this.entityData.get(TREE).getList("parts", Tag.TAG_COMPOUND)) {
                CompoundTag c = (CompoundTag) t;
                byte[] a = c.getByteArray("at");
                BlockState state = NbtUtils.readBlockState(this.level().holderLookup(Registries.BLOCK), c);
                if (a.length == 3 && !state.isAir()) read.add(new Part(new BlockPos(a[0], a[1], a[2]), state));
            }
            parts = read;
        }
        return parts;
    }

    public Direction way() {
        return this.entityData.get(WAY);
    }

    /** Degrees from upright: it hangs for a moment, then comes down faster and faster. */
    public float lean(float partial) {
        float t = Mth.clamp((age + partial) / FALL, 0.0F, 1.0F);
        return 90.0F * (0.06F * t + 0.94F * t * t * t);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(TREE, new CompoundTag());
        builder.define(WAY, Direction.NORTH);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (TREE.equals(key)) parts = null;
    }

    @Override
    public void tick() {
        super.tick();
        age++;
        if (!(this.level() instanceof ServerLevel server)) return;
        if (age == 1) server.playSound(null, this.blockPosition(), SoundEvents.CHERRY_WOOD_DOOR_OPEN, SoundSource.BLOCKS, 1.6F, 0.5F);
        if (age == 14) server.playSound(null, this.blockPosition(), SoundEvents.WOOD_BREAK, SoundSource.BLOCKS, 1.6F, 0.5F);
        if (age == 26) server.playSound(null, this.blockPosition(), SoundEvents.AZALEA_LEAVES_BREAK, SoundSource.BLOCKS, 2.0F, 0.6F);
        if (age >= FALL) {
            land(server);
            this.discard();
        }
    }

    private int height() {
        int top = 0;
        for (Part p : parts()) if (p.state.is(BlockTags.LOGS)) top = Math.max(top, p.at.getY() + 1);
        return top;
    }

    private void land(ServerLevel server) {
        Direction way = way();
        BlockPos foot = this.blockPosition();
        int high = height();
        Vec3 end = Vec3.atBottomCenterOf(foot.relative(way, high));
        server.playSound(null, BlockPos.containing(end), SoundEvents.WOOD_FALL, SoundSource.BLOCKS, 2.0F, 0.5F);
        server.playSound(null, BlockPos.containing(end), SoundEvents.AZALEA_LEAVES_FALL, SoundSource.BLOCKS, 2.0F, 0.6F);
        // whoever stands under it; the ones that felled it know where to stand
        AABB lane = new AABB(Vec3.atLowerCornerOf(foot.relative(way)), Vec3.atLowerCornerOf(foot.relative(way, high)).add(1.0D, 1.6D, 1.0D)).inflate(0.1D);
        for (LivingEntity e : server.getEntitiesOfClass(LivingEntity.class, lane, e -> e.isAlive() && !(e instanceof BaseDinoEntity d && NewDinos.fells(d.speciesId()) > 0.0D)))
            e.hurt(server.damageSources().fallingBlock(this), 5.0F);
        // the trunk: the log at height k lies k + 1 blocks from the stump
        List<BlockPos> crown = new ArrayList<>();
        BlockState leaf = null;
        for (Part p : parts()) {
            if (p.state.is(BlockTags.LEAVES)) {
                leaf = p.state;
                Vec3 at = turned(Vec3.atCenterOf(p.at));
                crown.add(BlockPos.containing(this.getX() + at.x, this.getY() + Math.max(0.2D, at.y), this.getZ() + at.z));
                continue;
            }
            BlockPos to = p.at.getX() == 0 && p.at.getZ() == 0 ? rest(server, foot.relative(way, p.at.getY() + 1)) : null;
            if (to != null && p.state.hasProperty(RotatedPillarBlock.AXIS)) {
                server.setBlock(to, p.state.setValue(RotatedPillarBlock.AXIS, way.getAxis()), Block.UPDATE_ALL);
                for (LivingEntity e : server.getEntitiesOfClass(LivingEntity.class, new AABB(to).deflate(0.05D), LivingEntity::isAlive)) // nobody ends up inside the wood
                    if (e.getY() < to.getY() + 1.0D) e.teleportTo(e.getX(), to.getY() + 1.0D, e.getZ());
            } else if (server.getGameRules().getBoolean(GameRules.RULE_DOBLOCKDROPS))
                drop(server, end.add(0.0D, 0.6D, 0.0D), new ItemStack(p.state.getBlock()));
        }
        if (leaf == null) return;
        BlockParticleOption bits = new BlockParticleOption(ParticleTypes.BLOCK, leaf);
        for (int i = 0; i < crown.size(); i += 2) {
            Vec3 c = Vec3.atCenterOf(crown.get(i));
            server.sendParticles(bits, c.x, c.y, c.z, 6, 0.4D, 0.3D, 0.4D, 0.06D);
        }
        BlockState sapling = sapling(leaf);
        if (sapling != null && server.getBlockState(foot).canBeReplaced() && sapling.canSurvive(server, foot)) server.setBlock(foot, sapling, Block.UPDATE_ALL);
        if (!server.getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT)) return;
        for (int i = 0; i < Math.min(LEAVES, crown.size() / 3); i++) {
            BlockPos p = crown.get(this.random.nextInt(crown.size()));
            drop(server, open(server, p), new ItemStack(leaf.getBlock()));
        }
        for (int i = 0; i < crown.size(); i++)
            for (ItemStack fruit : Block.getDrops(leaf, server, foot, null)) if (!fruit.is(ItemTags.LEAVES)) drop(server, open(server, crown.get(i)), fruit); // sticks, saplings, apples
    }

    /** Where a point of the tree is once it lies: turned about the foot, on the side it falls to. */
    private Vec3 turned(Vec3 p) {
        Direction w = way();
        double ahead = (p.x - 0.5D) * w.getStepX() + (p.z - 0.5D) * w.getStepZ(), aside = (p.x - 0.5D) * -w.getStepZ() + (p.z - 0.5D) * w.getStepX();
        double far = 0.5D + p.y, up = 0.5D - ahead;
        return new Vec3(w.getStepX() * far - w.getStepZ() * aside, up, w.getStepZ() * far + w.getStepX() * aside);
    }

    /** Things thrown into a hill would be pushed about: put them on top. */
    private static Vec3 open(ServerLevel server, BlockPos p) {
        BlockPos.MutableBlockPos at = p.mutable();
        for (int i = 0; i < 4 && !server.getBlockState(at).getCollisionShape(server, at).isEmpty(); i++) at.move(Direction.UP);
        return Vec3.atCenterOf(at);
    }

    /** The place on the ground where a log comes to lie, or null. */
    private static BlockPos rest(ServerLevel server, BlockPos p) {
        for (int dy = 1; dy >= -4; dy--) {
            BlockPos q = p.above(dy);
            if (server.getBlockState(q).canBeReplaced() && server.getFluidState(q).isEmpty() && server.getBlockState(q.below()).isFaceSturdy(server, q.below(), Direction.UP)) return q;
        }
        return null;
    }

    private void drop(ServerLevel server, Vec3 at, ItemStack stack) {
        ItemEntity item = new ItemEntity(server, at.x, at.y, at.z, stack, (random.nextDouble() - 0.5D) * 0.2D, 0.1D, (random.nextDouble() - 0.5D) * 0.2D);
        item.setDefaultPickUpDelay();
        server.addFreshEntity(item);
    }

    /** The sapling that belongs to these leaves, by name: oak_leaves, oak_sapling. */
    public static BlockState sapling(BlockState leaves) {
        ResourceLocation id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(leaves.getBlock());
        if (!id.getPath().endsWith("_leaves")) return null;
        return net.minecraft.core.registries.BuiltInRegistries.BLOCK.getOptional(id.withPath(id.getPath().replace("_leaves", "_sapling"))).map(Block::defaultBlockState).orElse(null);
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
        this.entityData.set(TREE, tag.getCompound("Tree"));
        this.entityData.set(WAY, Direction.from2DDataValue(tag.getByte("Way")));
        age = tag.getInt("Fallen");
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
        tag.put("Tree", this.entityData.get(TREE).copy());
        tag.putByte("Way", (byte) way().get2DDataValue());
        tag.putInt("Fallen", age);
    }

    @Override
    public boolean isPickable() {
        return false;
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public boolean isAttackable() {
        return false;
    }

    @Override
    public AABB getBoundingBoxForCulling() {
        return this.getBoundingBox().inflate(12.0D);
    }
}
