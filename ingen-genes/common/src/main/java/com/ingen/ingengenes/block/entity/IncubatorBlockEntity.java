package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.block.IncubatorBlock;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.genetics.DinoEggData;
import com.ingen.ingengenes.item.DinoEggItem;
import com.ingen.ingengenes.menu.IncubatorMenu;
import com.ingen.ingengenes.registry.IncubationRegistries;
import com.ingen.ingengenes.block.machine.MachineAnim;
import com.ingen.ingengenes.block.machine.MachineEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.NonNullList;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/**
 * 2.0.12: incubator. Three egg slots. The player sets a target temperature in the GUI; the chamber warms or cools
 * towards it (0.1 °C every half second). An egg develops at full speed within 1 °C of its species' ideal
 * temperature, at half speed within 3 °C, and not at all further away. Like crocodiles and turtles, the sex of
 * the hatchling depends on the average temperature: warmer means more males.
 */
public class IncubatorBlockEntity extends BaseContainerBlockEntity implements MachineEntity {
    public static final int SLOTS = 3;
    public static final int DATA_COUNT = 8;
    public static final int MIN_TEMP = 200;
    public static final int MAX_TEMP = 450;
    public static final int AMBIENT_TEMP = 200;

    private NonNullList<ItemStack> items = NonNullList.withSize(SLOTS, ItemStack.EMPTY);
    private final int[] progress = new int[SLOTS];
    private final long[] tempSum = new long[SLOTS];
    private final int[] tempCount = new int[SLOTS];
    /** Tenths of a degree Celsius. */
    private int temperature = AMBIENT_TEMP;
    private int target = 365;

    /** 0-2 progress per mille of each slot, 3 temperature, 4 target, 5-7 ideal temperature of each slot (0 = empty). */
    private final ContainerData data = new ContainerData() {
        @Override
        public int get(int index) {
            if (index < SLOTS) return permille(index);
            if (index == 3) return temperature;
            if (index == 4) return target;
            if (index < DATA_COUNT) return idealOf(index - 5);
            return 0;
        }

        @Override
        public void set(int index, int value) {
            if (index == 4) target = Mth.clamp(value, MIN_TEMP, MAX_TEMP);
        }

        @Override
        public int getCount() {
            return DATA_COUNT;
        }
    };

    public IncubatorBlockEntity(BlockPos pos, BlockState state) {
        super(IncubationRegistries.INCUBATOR_BE.get(), pos, state);
    }

    // ------------------------------------------------------------------ 2.0.68: body and animation
    private final MachineAnim anim = new MachineAnim();

    @Override
    public MachineAnim machineAnim() {
        return anim;
    }

    @Override
    public boolean machineWorking() {
        return getBlockState().getValue(IncubatorBlock.LIT);
    }

    /** The egg closest to hatching. */
    @Override
    public float machineProgress(float partialTick) {
        return Math.max(progressOf(0), Math.max(progressOf(1), progressOf(2)));
    }

    public DinoSpecies.EggSize size() {
        return getBlockState().getBlock() instanceof IncubatorBlock block ? block.size() : DinoSpecies.EggSize.SMALL;
    }

    /** True if this egg may go into this incubator (an egg too big for the incubator does not fit). */
    public static boolean accepts(DinoSpecies.EggSize incubator, ItemStack stack) {
        return stack.getItem() instanceof DinoEggItem egg && egg.size().fitsIn(incubator);
    }

    @Override
    public boolean canPlaceItem(int slot, ItemStack stack) {
        return accepts(size(), stack) && items.get(slot).isEmpty();
    }

    @Override
    public int getMaxStackSize() {
        return 1;
    }

    // ------------------------------------------------------------------ ticking
    public static void serverTick(Level level, BlockPos pos, BlockState state, IncubatorBlockEntity be) {
        if (!(level instanceof ServerLevel server)) return;
        boolean changed = false;
        if (server.getGameTime() % 10 == 0 && be.temperature != be.target) {
            be.temperature += Integer.signum(be.target - be.temperature);
            changed = true;
        }
        boolean working = false;
        for (int i = 0; i < SLOTS; i++) {
            ItemStack egg = be.items.get(i);
            DinoEggData eggData = DinoEggItem.data(egg);
            if (egg.isEmpty() || eggData == null) {
                if (be.progress[i] != 0 || be.tempCount[i] != 0) {
                    be.progress[i] = 0;
                    be.tempSum[i] = 0;
                    be.tempCount[i] = 0;
                    changed = true;
                }
                continue;
            }
            DinoSpecies spec = DinoSpecies.get(eggData.species());
            int diff = Math.abs(be.temperature - DinoEggItem.idealTemperature(spec));
            int step = diff <= 10 ? 2 : diff <= 30 ? 1 : 0;
            if (step == 0) continue;
            working = true;
            be.progress[i] += step;
            be.tempSum[i] += be.temperature;
            be.tempCount[i]++;
            if (be.progress[i] >= spec.incubationTicks() * 2) {
                be.hatch(server, i, eggData, spec);
                changed = true;
            }
        }
        if (state.getValue(IncubatorBlock.LIT) != working) {
            level.setBlock(pos, state.setValue(IncubatorBlock.LIT, working), Block.UPDATE_ALL);
        }
        if (changed || (working && server.getGameTime() % 40 == 0)) {
            be.setChangedAndSync();
        }
    }

    private void hatch(ServerLevel level, int slot, DinoEggData eggData, DinoSpecies spec) {
        float avg = tempCount[slot] > 0 ? tempSum[slot] / (float) tempCount[slot] : DinoEggItem.idealTemperature(spec);
        float maleChance = Mth.clamp(0.5F + (avg - DinoEggItem.idealTemperature(spec)) / 10.0F * 0.25F, 0.1F, 0.9F);
        boolean male = level.getRandom().nextFloat() < maleChance;

        // 2.0.21: a genetically stressed egg may die, or hatch with a worse mutation
        com.ingen.ingengenes.genetics.GeneticStress.Hatch roll =
                com.ingen.ingengenes.genetics.GeneticStress.hatchAndReport(level, worldPosition, eggData);
        if (roll.dead()) {
            items.set(slot, ItemStack.EMPTY);
            progress[slot] = 0;
            tempSum[slot] = 0;
            tempCount[slot] = 0;
            return;
        }
        eggData = roll.egg();

        EntityType<?> type = BuiltInRegistries.ENTITY_TYPE.get(ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, eggData.species()));
        Entity entity = type.create(level);
        Direction front = getBlockState().getValue(IncubatorBlock.FACING);
        BlockPos out = worldPosition.relative(front);
        if (entity != null) {
            entity.moveTo(out.getX() + 0.5D, out.getY(), out.getZ() + 0.5D, front.toYRot(), 0.0F);
            if (entity instanceof BaseDinoEntity dino) {
                dino.finalizeSpawn(level, level.getCurrentDifficultyAt(out), MobSpawnType.BREEDING, null);
                dino.hatchFrom(eggData, male);
            }
            level.addFreshEntity(entity);
        }
        level.playSound(null, worldPosition, SoundEvents.TURTLE_EGG_HATCH, SoundSource.BLOCKS, 1.0F, 0.9F + level.getRandom().nextFloat() * 0.2F);
        level.sendParticles(ParticleTypes.HAPPY_VILLAGER, worldPosition.getX() + 0.5D, worldPosition.getY() + 1.1D,
                worldPosition.getZ() + 0.5D, 12, 0.3D, 0.2D, 0.3D, 0.0D);
        items.set(slot, ItemStack.EMPTY);
        progress[slot] = 0;
        tempSum[slot] = 0;
        tempCount[slot] = 0;
    }

    // ------------------------------------------------------------------ GUI values
    private int permille(int slot) {
        DinoEggData eggData = DinoEggItem.data(items.get(slot));
        if (eggData == null) return 0;
        int total = DinoSpecies.get(eggData.species()).incubationTicks() * 2;
        return Math.min(1000, (int) (progress[slot] * 1000L / Math.max(1, total)));
    }

    private int idealOf(int slot) {
        DinoEggData eggData = DinoEggItem.data(items.get(slot));
        return eggData == null ? 0 : DinoEggItem.idealTemperature(DinoSpecies.get(eggData.species()));
    }

    /** 0-1 progress of a slot, for the egg renderer (client copy is synced every 2 seconds). */
    public float progressOf(int slot) {
        return permille(slot) / 1000.0F;
    }

    public int comparatorSignal() {
        int count = 0;
        for (ItemStack s : items) if (!s.isEmpty()) count++;
        return count * 5;
    }

    // ------------------------------------------------------------------ container plumbing
    @Override
    public int getContainerSize() {
        return SLOTS;
    }

    @Override
    protected NonNullList<ItemStack> getItems() {
        return items;
    }

    @Override
    protected void setItems(NonNullList<ItemStack> newItems) {
        this.items = newItems;
    }

    @Override
    public void setItem(int slot, ItemStack stack) {
        super.setItem(slot, stack);
        progress[slot] = 0;
        tempSum[slot] = 0;
        tempCount[slot] = 0;
        setChangedAndSync();
    }

    @Override
    public ItemStack removeItem(int slot, int amount) {
        ItemStack out = super.removeItem(slot, amount);
        if (!out.isEmpty()) {
            progress[slot] = 0;
            tempSum[slot] = 0;
            tempCount[slot] = 0;
            setChangedAndSync();
        }
        return out;
    }

    public void setChangedAndSync() {
        setChanged();
        if (level != null && !level.isClientSide) {
            level.sendBlockUpdated(worldPosition, getBlockState(), getBlockState(), Block.UPDATE_CLIENTS);
        }
    }

    @Override
    protected Component getDefaultName() {
        return Component.translatable(getBlockState().getBlock().getDescriptionId());
    }

    @Override
    protected AbstractContainerMenu createMenu(int id, Inventory inventory) {
        return new IncubatorMenu(IncubationRegistries.menuFor(size()), size(), id, inventory, this, data);
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        ContainerHelper.saveAllItems(tag, items, registries);
        tag.putIntArray("Progress", progress);
        tag.putLongArray("TempSum", tempSum);
        tag.putIntArray("TempCount", tempCount);
        tag.putInt("Temperature", temperature);
        tag.putInt("Target", target);
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        items = NonNullList.withSize(SLOTS, ItemStack.EMPTY);
        ContainerHelper.loadAllItems(tag, items, registries);
        copy(tag.getIntArray("Progress"), progress);
        long[] sums = tag.getLongArray("TempSum");
        for (int i = 0; i < SLOTS && i < sums.length; i++) tempSum[i] = sums[i];
        copy(tag.getIntArray("TempCount"), tempCount);
        if (tag.contains("Temperature")) temperature = tag.getInt("Temperature");
        if (tag.contains("Target")) target = tag.getInt("Target");
    }

    private static void copy(int[] from, int[] to) {
        for (int i = 0; i < to.length && i < from.length; i++) to[i] = from[i];
    }

    @Override
    public CompoundTag getUpdateTag(HolderLookup.Provider registries) {
        return saveWithoutMetadata(registries);
    }

    @Override
    public Packet<ClientGamePacketListener> getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }
}
