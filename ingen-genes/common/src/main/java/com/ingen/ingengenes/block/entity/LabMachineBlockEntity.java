package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.menu.LabMachineMenu;
import com.ingen.ingengenes.block.machine.MachineAnim;
import com.ingen.ingengenes.block.machine.MachineEntity;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.Block;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.NonNullList;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Base of the simple DNA lab machines: no fuel, one recipe running at a time, a progress bar.
 * Subclasses say when they can run ({@link #canProcess()}) and what happens when the bar fills ({@link #process}).
 */
public abstract class LabMachineBlockEntity extends BaseContainerBlockEntity implements MachineEntity {
    protected final LabMachine kind;
    protected NonNullList<ItemStack> items;
    protected int progress;
    /** Machine specific counter (water charges on the cleaning table). */
    protected int extra;
    /** 2.0.20: fuel ticks left and the burn time of the last fuel item (machines with a fuel slot). */
    protected int burn;
    protected int burnMax;
    /** 2.0.68: running right now and progress per tick, known by the client for the animation. */
    private boolean working;
    private int step = 1;
    /** Something the client shows changed since the last update. */
    private boolean dirty;
    private final MachineAnim anim = new MachineAnim();

    protected final ContainerData data = new ContainerData() {
        @Override
        public int get(int index) {
            return switch (index) {
                case 0 -> progress;
                case 1 -> kind.time;
                case 2 -> extra;
                case 3 -> burn;
                case 4 -> burnMax;
                default -> customData(index - LabMachine.BASE_DATA);
            };
        }

        @Override
        public void set(int index, int value) {
            if (index == 0) progress = value;
            else if (index == 2) extra = value;
            else if (index == 3) burn = value;
            else if (index == 4) burnMax = value;
        }

        @Override
        public int getCount() {
            return kind.dataCount();
        }
    };

    protected LabMachineBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state, LabMachine kind) {
        super(type, pos, state);
        this.kind = kind;
        this.items = NonNullList.withSize(kind.slotCount(), ItemStack.EMPTY);
    }

    public static void serverTick(Level level, BlockPos pos, BlockState state, LabMachineBlockEntity machine) {
        if (!(level instanceof ServerLevel server)) return;
        boolean wasWorking = machine.working;
        int oldStep = machine.step;
        machine.working = machine.tickMachine(server);
        if (machine.working != wasWorking || machine.step != oldStep || machine.dirty
                || machine.working && level.getGameTime() % 40 == 0) {
            machine.dirty = false;
            level.sendBlockUpdated(pos, state, state, Block.UPDATE_CLIENTS);
        }
    }

    /** One tick of work; true if the machine ran. */
    private boolean tickMachine(ServerLevel server) {
        LabMachineBlockEntity machine = this;
        machine.beforeTick();
        boolean can = machine.canProcess();
        // 2.0.20: fuel. Burns only while there is work; required fuel pauses the machine, optional fuel doubles the speed
        if (machine.burn > 0) machine.burn--;
        if (can && machine.burn <= 0 && machine.kind.fuelSlot >= 0) machine.consumeFuel();
        if (!can) {
            if (machine.progress != 0) {
                machine.progress = 0;
                machine.setChanged();
            }
            return false;
        }
        if (machine.kind.fuelRequired && machine.burn <= 0) return false;
        step = machine.kind.fuelSlot >= 0 && !machine.kind.fuelRequired && machine.burn > 0 ? 2 : 1;
        machine.progress = Math.min(machine.kind.time, machine.progress + step);
        machine.whileWorking(server);
        if (machine.progress >= machine.kind.time) {
            machine.progress = 0;
            machine.process(server, server.getRandom());
            machine.setChanged();
        }
        return true;
    }

    // ------------------------------------------------------------------ 2.0.68: body, animation and hand use
    @Override
    public MachineAnim machineAnim() {
        return anim;
    }

    @Override
    public boolean machineWorking() {
        return working;
    }

    @Override
    public float machineProgress(float partialTick) {
        return Math.min(1.0F, (progress + (working ? partialTick * step : 0.0F)) / kind.time);
    }

    @Override
    public boolean machineHas(int condition) {
        return switch (condition) {
            case 2 -> !items.get(0).isEmpty();
            case 3 -> !items.get(1).isEmpty();
            default -> working || !items.get(0).isEmpty() || !machineProduct().isEmpty();
        };
    }

    @Override
    public boolean isOutputSlot(int slot) {
        return kind.isOutput(slot);
    }

    @Override
    public Component machineMissing() {
        if (canProcess()) return null;
        for (int i = 0; i < kind.inputs.length; i++) {
            if (items.get(i).isEmpty() && (i != kind.fuelSlot || kind.fuelRequired)) {
                return Component.translatable(kind.slotHintKey(i));
            }
        }
        return null;
    }

    /** Client copy between two updates: the bar keeps moving. */
    public void clientTick() {
        if (working) progress = Math.min(kind.time, progress + step);
    }

    @Override
    public void setChanged() {
        super.setChanged();
        dirty = true;
    }

    @Override
    public CompoundTag getUpdateTag(HolderLookup.Provider registries) {
        CompoundTag tag = saveWithoutMetadata(registries);
        tag.putBoolean("Working", working);
        tag.putInt("Step", step);
        return tag;
    }

    @Override
    public Packet<ClientGamePacketListener> getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }

    private void consumeFuel() {
        ItemStack fuel = items.get(kind.fuelSlot);
        int time = LabMachine.isFuel(fuel) ? dev.architectury.registry.fuel.FuelRegistry.get(fuel) : 0;
        if (time <= 0) return;
        burn = burnMax = time;
        ItemStack remainder = fuel.getItem().hasCraftingRemainingItem() ? new ItemStack(fuel.getItem().getCraftingRemainingItem()) : ItemStack.EMPTY;
        fuel.shrink(1);
        if (fuel.isEmpty() && !remainder.isEmpty()) items.set(kind.fuelSlot, remainder);
        setChanged();
    }

    /** 2.0.20: machine specific synced value {@code index} (after the 5 base values). */
    protected int customData(int index) {
        return 0;
    }

    /** 2.0.20: a GUI button was pressed (server side, from {@code AbstractContainerMenu.clickMenuButton}). */
    public boolean onButton(net.minecraft.world.entity.player.Player player, int id) {
        return false;
    }

    public LabMachine kind() {
        return kind;
    }

    /** 2.0.20: number of flasks of {@code base} in the flask row (0 if the machine has none). */
    protected int flasks(char base) {
        int slot = kind.nucleotideSlot(base);
        return slot < 0 ? 0 : items.get(slot).getCount();
    }

    /** 2.0.20: true if the flask row holds {@code cost[i]} flasks of "ACGT".charAt(i). */
    protected boolean hasFlasks(int[] cost) {
        for (int i = 0; i < 4; i++) {
            if (flasks("ACGT".charAt(i)) < cost[i]) return false;
        }
        return true;
    }

    protected void useFlasks(int[] cost) {
        for (int i = 0; i < 4; i++) {
            int slot = kind.nucleotideSlot("ACGT".charAt(i));
            if (slot >= 0) items.get(slot).shrink(cost[i]);
        }
    }

    /** Runs every tick before {@link #canProcess()} (e.g. refilling water). */
    protected void beforeTick() {}

    /** 2.0.13: runs every tick while the machine is working (particles, sounds). */
    protected void whileWorking(ServerLevel level) {}

    protected abstract boolean canProcess();

    protected abstract void process(ServerLevel level, RandomSource random);

    /** True if {@code result} fits into output {@code slot}. */
    protected boolean fits(int slot, ItemStack result) {
        ItemStack current = items.get(slot);
        if (current.isEmpty()) return true;
        return ItemStack.isSameItemSameComponents(current, result)
                && current.getCount() + result.getCount() <= current.getMaxStackSize();
    }

    protected void output(int slot, ItemStack result) {
        if (result.isEmpty()) return;
        ItemStack current = items.get(slot);
        if (current.isEmpty()) items.set(slot, result);
        else current.grow(result.getCount());
    }

    protected String progressKey() {
        return "Progress";
    }

    @Override
    public boolean canPlaceItem(int slot, ItemStack stack) {
        return kind.accepts(slot, stack);
    }

    @Override
    public int getContainerSize() {
        return kind.slotCount();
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
    protected Component getDefaultName() {
        return Component.translatable("block.ingen_genes." + kind.id);
    }

    @Override
    protected AbstractContainerMenu createMenu(int id, Inventory inventory) {
        return new LabMachineMenu(kind, id, inventory, this, data);
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        ContainerHelper.saveAllItems(tag, items, registries);
        tag.putInt(progressKey(), progress);
        tag.putInt("Extra", extra);
        tag.putInt("Burn", burn);
        tag.putInt("BurnMax", burnMax);
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        items = NonNullList.withSize(getContainerSize(), ItemStack.EMPTY);
        ContainerHelper.loadAllItems(tag, items, registries);
        progress = tag.getInt(progressKey());
        extra = tag.getInt("Extra");
        burn = tag.getInt("Burn");
        burnMax = tag.getInt("BurnMax");
        working = tag.getBoolean("Working");
        step = Math.max(1, tag.getInt("Step"));
    }
}
