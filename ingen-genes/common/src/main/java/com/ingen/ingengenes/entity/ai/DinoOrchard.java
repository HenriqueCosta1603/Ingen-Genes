package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoublePlantBlock;
import net.minecraft.world.level.block.SweetBerryBushBlock;
import net.minecraft.world.level.block.state.BlockState;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayDeque;
import java.util.Deque;

/**
 * The seeds in the belly of a fruit eater (NewDinos.orchards) and the thickets that come of them. In the belly of a close relative of Minmi lay
 * bitten-off leaves, seeds and small fruits that had been swallowed whole (Molnar and Clifford 2000). That the seeds came up again
 * where it dropped them is a guess, taken from the southern cassowary of the same country, which spreads the trees of its forest that way.
 */
public final class DinoOrchard {
    /** What may be fed to it to be sown. */
    public static final TagKey<Item> SEEDS = TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "sown_by_dinosaurs"));
    /** From the mouth to the other end. */
    private static final int THROUGH = 500;
    private static final int ROOM = 3;
    /** No more once so many of a kind stand around it: one animal does not turn a forest into a hedge. */
    private static final int ENOUGH = 24;
    /** So many bushes around one spot make a thicket. */
    static final int THICK = 3;
    /** A hunter up to this mass keeps out of the thorns; a heavier one tramples them. */
    static final double THORNS_STOP = 1500.0D;

    private final BaseDinoEntity dino;
    private final Deque<Block> belly = new ArrayDeque<>();
    private int due;
    private int stung = -1;
    private int stungUntil;

    public DinoOrchard(BaseDinoEntity dino) {
        this.dino = dino;
    }

    public boolean room() {
        return belly.size() < ROOM;
    }

    public void swallow(Block plant) {
        if (!room()) return;
        if (belly.isEmpty()) due = dino.tickCount + THROUGH;
        belly.add(plant);
    }

    /** The plant that grows from an item, null if it does not sow it. */
    @Nullable
    public static Block plant(ItemStack stack) {
        return stack.is(SEEDS) && stack.getItem() instanceof BlockItem item ? item.getBlock() : null;
    }

    /** Swallowed along with the grass. */
    public void grazed() {
        if (dino.getRandom().nextInt(3) == 0) swallow(Blocks.SWEET_BERRY_BUSH);
    }

    boolean ready() {
        return !belly.isEmpty() && dino.tickCount >= due;
    }

    @Nullable
    Block next() {
        return belly.peek();
    }

    /** Nowhere to put it: later. */
    void wait(int ticks) {
        due = dino.tickCount + ticks;
    }

    static boolean grows(LevelReader level, BlockPos pos, Block plant) {
        if (!level.getBlockState(pos).isAir() || !level.getFluidState(pos).isEmpty()) return false;
        return plant.defaultBlockState().canSurvive(level, pos) && (!(plant instanceof DoublePlantBlock) || level.getBlockState(pos.above()).isAir());
    }

    static boolean crowded(LevelReader level, BlockPos at, Block plant) {
        int n = 0;
        for (BlockPos p : BlockPos.betweenClosed(at.offset(-8, -2, -8), at.offset(8, 2, 8))) if (level.getBlockState(p).is(plant) && ++n >= ENOUGH) return true;
        return false;
    }

    /** Up to three seedlings at the place where the dung lies. */
    void sow(ServerLevel level, BlockPos at) {
        Block plant = belly.poll();
        due = dino.tickCount + THROUGH / 4;
        if (plant == null || !level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return;
        for (int i = 0, sown = 0; i < 24 && sown < 3; i++) {
            BlockPos p = i == 0 ? at : at.offset(dino.getRandom().nextInt(3) - 1, dino.getRandom().nextInt(3) - 1, dino.getRandom().nextInt(3) - 1);
            if (!grows(level, p, plant)) continue;
            BlockState state = plant.defaultBlockState();
            if (plant instanceof SweetBerryBushBlock) state = state.setValue(SweetBerryBushBlock.AGE, 1);
            if (plant instanceof DoublePlantBlock) DoublePlantBlock.placeAt(level, state, p, Block.UPDATE_ALL);
            else level.setBlock(p, state, Block.UPDATE_ALL);
            level.sendParticles(ParticleTypes.HAPPY_VILLAGER, p.getX() + 0.5D, p.getY() + 0.4D, p.getZ() + 0.5D, 5, 0.3D, 0.2D, 0.3D, 0.0D);
            sown++;
        }
    }

    static void clods(ServerLevel level, double x, double y, double z, int n) {
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.COARSE_DIRT.defaultBlockState()), x, y, z, n, 0.12D, 0.08D, 0.12D, 0.03D);
    }

    /** Thorny bushes on and around a spot. */
    static int thorns(LevelReader level, BlockPos pos) {
        int n = 0;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                BlockState s = level.getBlockState(p.set(pos.getX() + dx, pos.getY(), pos.getZ() + dz));
                if (s.is(Blocks.SWEET_BERRY_BUSH) && s.getValue(SweetBerryBushBlock.AGE) > 0) n++;
            }
        }
        return n;
    }

    /** It lies in the thorns, and this hunter has felt them already. */
    public static boolean shields(BaseDinoEntity prey, BaseDinoEntity hunter) {
        return prey.inThicket() && prey.orchard().stung == hunter.getId() && prey.tickCount < prey.orchard().stungUntil;
    }

    /** Pricked at this thicket: that hunter leaves it alone for two minutes. */
    void sting(BaseDinoEntity hunter) {
        stung = hunter.getId();
        stungUntil = dino.tickCount + 2400;
    }

    public void save(CompoundTag tag) {
        if (belly.isEmpty()) return;
        ListTag list = new ListTag();
        for (Block b : belly) list.add(StringTag.valueOf(BuiltInRegistries.BLOCK.getKey(b).toString()));
        tag.put("InGenSeeds", list);
    }

    public void load(CompoundTag tag) {
        belly.clear();
        for (Tag t : tag.getList("InGenSeeds", Tag.TAG_STRING)) {
            ResourceLocation id = ResourceLocation.tryParse(t.getAsString());
            if (id != null) BuiltInRegistries.BLOCK.getOptional(id).filter(b -> b != Blocks.AIR).ifPresent(this::swallow);
        }
    }
}
