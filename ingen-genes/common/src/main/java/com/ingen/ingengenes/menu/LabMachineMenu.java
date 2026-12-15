package com.ingen.ingengenes.menu;

import com.ingen.ingengenes.registry.LabRegistries;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.inventory.SimpleContainerData;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

/** Menu of every DNA lab machine. Data slots: 0 progress, 1 total time, 2 extra (water charges of the cleaning table). */
public class LabMachineMenu extends AbstractContainerMenu {
    public static final int DATA_COUNT = 3;

    public final LabMachine kind;
    private final Container container;
    private final ContainerData data;

    /** Client side: empty mirror container, filled by the server's slot updates. */
    public LabMachineMenu(LabMachine kind, int id, Inventory inventory) {
        this(kind, id, inventory, new SimpleContainer(kind.slotCount()) {
            @Override
            public boolean canPlaceItem(int slot, ItemStack stack) {
                return kind.accepts(slot, stack);
            }
        }, new SimpleContainerData(kind.dataCount()));
    }

    public LabMachineMenu(LabMachine kind, int id, Inventory inventory, Container container, ContainerData data) {
        super(LabRegistries.menuFor(kind), id);
        checkContainerSize(container, kind.slotCount());
        checkContainerDataCount(data, kind.dataCount());
        this.kind = kind;
        this.container = container;
        this.data = data;
        container.startOpen(inventory.player);

        for (int i = 0; i < kind.slotCount(); i++) {
            int[] p = kind.slotPos(i);
            addSlot(new MachineSlot(container, i, p[0], p[1], kind));
        }
        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) {
                addSlot(new Slot(inventory, col + row * 9 + 9, 8 + col * 18, kind.inventoryY() + row * 18));
            }
        }
        for (int col = 0; col < 9; col++) {
            addSlot(new Slot(inventory, col, 8 + col * 18, kind.inventoryY() + 58));
        }
        addDataSlots(data);
    }

    public int progress() {
        return data.get(0);
    }

    public int totalTime() {
        return Math.max(1, data.get(1));
    }

    public int extra() {
        return data.get(2);
    }

    /** 2.0.20: fuel left, 0..1 (0 when the machine has no fuel slot or nothing burns). */
    public float burnFraction() {
        int max = data.get(4);
        return max <= 0 ? 0.0F : Math.min(1.0F, data.get(3) / (float) max);
    }

    /** 2.0.20: machine specific synced value (see the block entity customData). Values travel as 16-bit shorts. */
    public int custom(int index) {
        return data.get(LabMachine.BASE_DATA + index) & 0xFFFF;
    }

    public net.minecraft.world.Container container() {
        return container;
    }

    /** 2.0.20: GUI buttons (genome editor letters, race buttons...) go to the block entity on the server. */
    @Override
    public boolean clickMenuButton(Player player, int id) {
        if (container instanceof com.ingen.ingengenes.block.entity.LabMachineBlockEntity machine) {
            return machine.onButton(player, id);
        }
        return false;
    }

    /** Progress scaled to {@code width} pixels. */
    public int progressScaled(int width) {
        return Math.min(width, progress() * width / totalTime());
    }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        Slot slot = slots.get(index);
        if (!slot.hasItem()) return ItemStack.EMPTY;
        ItemStack stack = slot.getItem();
        ItemStack copy = stack.copy();
        int machineSlots = kind.slotCount();
        int end = slots.size();

        if (index < machineSlots) {
            if (!moveItemStackTo(stack, machineSlots, end, true)) return ItemStack.EMPTY;
        } else {
            boolean moved = false;
            for (int i = 0; i < kind.inputs.length && !moved; i++) {
                if (kind.accepts(i, stack)) {
                    moved = moveItemStackTo(stack, i, i + 1, false);
                }
            }
            if (!moved) return ItemStack.EMPTY;
        }
        if (stack.isEmpty()) slot.setByPlayer(ItemStack.EMPTY);
        else slot.setChanged();
        if (stack.getCount() == copy.getCount()) return ItemStack.EMPTY;
        slot.onTake(player, stack);
        return copy;
    }

    @Override
    public boolean stillValid(Player player) {
        return container.stillValid(player);
    }

    @Override
    public void removed(Player player) {
        super.removed(player);
        container.stopOpen(player);
    }

    /** Input slots follow {@link LabMachine#accepts}; output slots only let items out. */
    public static class MachineSlot extends Slot {
        private final LabMachine kind;

        public MachineSlot(Container container, int index, int x, int y, LabMachine kind) {
            super(container, index, x, y);
            this.kind = kind;
        }

        @Override
        public boolean mayPlace(ItemStack stack) {
            return kind.accepts(getContainerSlot(), stack);
        }

        public boolean isOutput() {
            return kind.isOutput(getContainerSlot());
        }
    }
}
