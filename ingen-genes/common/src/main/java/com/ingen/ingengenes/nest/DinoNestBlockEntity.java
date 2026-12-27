package com.ingen.ingengenes.nest;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.genetics.DinoEggData;
import com.ingen.ingengenes.genetics.GeneticStress;
import com.ingen.ingengenes.item.DinoEggItem;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtOps;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

import java.util.ArrayList;
import java.util.List;

/**
 * The clutch of a {@link DinoNestBlock}: under rotting plants it takes twice as long as in an incubator at the ideal temperature. The eggs of
 * NewDinos.bakes are kept warm by hot ground as well, without plants, and grow twice as fast there.
 */
public class DinoNestBlockEntity extends BlockEntity {
    /** How long one load of plants keeps the nest warm, and when the parents bring the next one. */
    public static final int WARM_TICKS = 4800;
    public static final int RENEW = 1200;
    private static final int PERIOD = 20;
    /** How long the eggs of a ring nest stay warm without the parent. */
    public static final int BROOD_TICKS = 2400;

    private final List<DinoEggData> eggs = new ArrayList<>();
    private final List<Integer> grown = new ArrayList<>();
    private int warmth;
    /** Hot ground under the eggs of a species that uses it; looked up now and then. Not saved. */
    private boolean heated;
    /** The adult that is on its way to look after this nest, so that the others do not all come. Not saved. */
    private int keeper = -1;
    private long keeperUntil;
    /** A female with eggs that waits for the one on the nest to step aside (ring nests). Not saved. */
    private int caller = -1;
    private long callerUntil;

    public DinoNestBlockEntity(BlockPos pos, BlockState state) {
        super(NestRegistries.DINO_NEST_BE.get(), pos, state);
    }

    private boolean takes(DinoEggData egg) {
        return getBlockState().getBlock() instanceof DinoNestBlock block && block.takes(egg);
    }

    /** One of those in which the parent sits (RingNestBlock). */
    public boolean ring() {
        return getBlockState().getBlock() instanceof DinoNestBlock block && block.ring();
    }

    public int count() {
        return eggs.size();
    }

    public int room() {
        return (getBlockState().getBlock() instanceof DinoNestBlock block ? block.room() : DinoNestBlock.MAX_EGGS) - eggs.size();
    }

    public boolean warm() {
        return warmth > 0;
    }

    public boolean heated() {
        return heated;
    }

    public boolean wantsPlants() {
        return !eggs.isEmpty() && warmth < RENEW;
    }

    /** The species that lies here, or an empty string. */
    public String species() {
        return eggs.isEmpty() ? "" : eggs.get(0).species();
    }

    public boolean freeFor(Entity adult) {
        return keeper == adult.getId() || adult.level().getGameTime() > keeperUntil;
    }

    public void keep(Entity adult, int ticks) {
        keeper = adult.getId();
        keeperUntil = adult.level().getGameTime() + ticks;
    }

    public void release(Entity adult) {
        if (keeper == adult.getId()) keeperUntil = 0L;
        if (caller == adult.getId()) callerUntil = 0L;
    }

    /** Asks whoever sits here to let it lay its eggs. */
    public void call(Entity adult) {
        caller = adult.getId();
        callerUntil = adult.level().getGameTime() + 100L;
    }

    /** Somebody else asks for the place. */
    public boolean called(Entity adult) {
        return caller != adult.getId() && adult.level().getGameTime() <= callerUntil;
    }

    /** The parent on the eggs keeps them warm, and they stay so for a while after it has left. */
    public void brood() {
        boolean cold = warmth <= 0;
        warmth = BROOD_TICKS;
        if (cold) refresh();
    }

    /** How far the most advanced egg is. */
    public int percent() {
        int best = 0;
        for (int i = 0; i < eggs.size(); i++) best = Math.max(best, (int) (grown.get(i) * 100L / total(eggs.get(i))));
        return Math.min(99, best);
    }

    private static int total(DinoEggData egg) {
        return Math.max(1, DinoSpecies.get(egg.species()).incubationTicks() * 2);
    }

    public boolean add(DinoEggData egg) {
        if (room() <= 0 || !takes(egg) || !eggs.isEmpty() && !species().equals(egg.species())) return false;
        eggs.add(egg);
        grown.add(0);
        if (level != null) level.playSound(null, worldPosition, SoundEvents.SNIFFER_EGG_PLOP, SoundSource.BLOCKS, 0.8F, 1.0F);
        refresh();
        return true;
    }

    public ItemStack takeEgg() {
        int last = eggs.size() - 1;
        grown.remove(last);
        ItemStack stack = DinoEggItem.create(eggs.remove(last));
        refresh();
        return stack;
    }

    /** Fresh plants over the eggs; false if there is no need. */
    public boolean cover() {
        if (warmth > WARM_TICKS * 3 / 4) return false;
        warmth = WARM_TICKS;
        if (level instanceof ServerLevel server) {
            server.playSound(null, worldPosition, SoundEvents.AZALEA_LEAVES_PLACE, SoundSource.BLOCKS, 1.0F, 0.8F);
            server.sendParticles(ParticleTypes.COMPOSTER, worldPosition.getX() + 0.5D, worldPosition.getY() + 0.5D, worldPosition.getZ() + 0.5D, 10, 0.4D, 0.1D, 0.4D, 0.0D);
        }
        refresh();
        return true;
    }

    private void refresh() {
        setChanged();
        if (level == null || level.isClientSide || !(getBlockState().getBlock() instanceof DinoNestBlock block)) return;
        BlockState now = getBlockState().setValue(block.eggs(), eggs.size()).setValue(DinoNestBlock.WARM, warm());
        if (now != getBlockState()) level.setBlock(worldPosition, now, Block.UPDATE_ALL);
    }

    public static void serverTick(Level level, BlockPos pos, BlockState state, DinoNestBlockEntity nest) {
        if (level.getGameTime() % PERIOD != 0) return;
        if (nest.eggs.isEmpty()) nest.heated = false;
        else if (NewDinos.bakes(nest.species()) && (nest.heated || level.getGameTime() % (PERIOD * 5) == 0)) nest.heated = DinoNesting.heated(level, pos);
        if (nest.heated) {
            nest.warmth = Math.max(nest.warmth, RENEW + PERIOD);
            ((ServerLevel) level).sendParticles(ParticleTypes.WHITE_SMOKE, pos.getX() + 0.5D, pos.getY() + 0.4D, pos.getZ() + 0.5D, 1, 0.5D, 0.05D, 0.5D, 0.005D);
        }
        if (nest.warmth <= 0) return;
        nest.warmth = Math.max(0, nest.warmth - PERIOD);
        for (int i = nest.eggs.size() - 1; i >= 0; i--) {
            int now = nest.grown.get(i) + (nest.heated ? PERIOD * 2 : PERIOD);
            nest.grown.set(i, now);
            if (now < total(nest.eggs.get(i))) continue;
            nest.grown.remove(i);
            nest.hatch((ServerLevel) level, nest.eggs.remove(i));
        }
        nest.refresh();
    }

    /** Half of the clutch are males: the parents keep the temperature right. */
    private void hatch(ServerLevel level, DinoEggData egg) {
        GeneticStress.Hatch roll = GeneticStress.hatchAndReport(level, worldPosition, egg);
        if (roll.dead()) return;
        egg = roll.egg();
        Entity young = BuiltInRegistries.ENTITY_TYPE.get(ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, egg.species())).create(level);
        if (young == null) return;
        double wide = ring() ? 2.4D : 0.5D; // out of the ring of eggs, or out of the hollow
        double x = worldPosition.getX() + 0.5D + (level.getRandom().nextDouble() - 0.5D) * wide, z = worldPosition.getZ() + 0.5D + (level.getRandom().nextDouble() - 0.5D) * wide;
        young.moveTo(x, worldPosition.getY() + 0.35D, z, level.getRandom().nextFloat() * 360.0F, 0.0F);
        if (young instanceof BaseDinoEntity dino) {
            dino.finalizeSpawn(level, level.getCurrentDifficultyAt(worldPosition), MobSpawnType.BREEDING, null);
            dino.hatchFrom(egg, level.getRandom().nextBoolean());
        }
        level.addFreshEntity(young);
        level.playSound(null, worldPosition, SoundEvents.TURTLE_EGG_HATCH, SoundSource.BLOCKS, 1.0F, 0.9F + level.getRandom().nextFloat() * 0.2F);
        level.sendParticles(ParticleTypes.HAPPY_VILLAGER, x, worldPosition.getY() + 0.7D, z, 10, 0.3D, 0.2D, 0.3D, 0.0D);
    }

    /** The nest is gone: the eggs lie on the ground. */
    public void spill() {
        for (DinoEggData egg : eggs) Block.popResource(level, worldPosition, DinoEggItem.create(egg));
        eggs.clear();
        grown.clear();
    }

    static ListTag write(List<DinoEggData> eggs) {
        ListTag list = new ListTag();
        for (DinoEggData egg : eggs) DinoEggData.CODEC.encodeStart(NbtOps.INSTANCE, egg).result().ifPresent(list::add);
        return list;
    }

    static void read(ListTag list, List<DinoEggData> into) {
        into.clear();
        for (Tag t : list) DinoEggData.CODEC.parse(NbtOps.INSTANCE, t).result().ifPresent(into::add);
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        tag.put("Eggs", write(eggs));
        tag.putIntArray("Grown", grown);
        tag.putInt("Warmth", warmth);
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        read(tag.getList("Eggs", Tag.TAG_COMPOUND), eggs);
        int[] saved = tag.getIntArray("Grown");
        grown.clear();
        for (int i = 0; i < eggs.size(); i++) grown.add(i < saved.length ? saved[i] : 0);
        warmth = tag.getInt("Warmth");
    }
}
