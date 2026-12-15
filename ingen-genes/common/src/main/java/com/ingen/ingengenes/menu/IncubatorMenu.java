package com.ingen.ingengenes.menu;

import com.ingen.ingengenes.block.entity.IncubatorBlockEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.inventory.SimpleContainerData;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

/**
 * 2.0.12: incubator GUI. Three egg slots; the temperature buttons are sent with the vanilla
 * "container button" packet (ids 0-3: -1.0, -0.1, +0.1, +1.0 °C), so no custom networking is needed.
 */
public class IncubatorMenu extends AbstractContainerMenu {
    public static final int[] SLOT_X = {44, 80, 116};
    public static final int SLOT_Y = 18;
    private static final int[] STEPS = {-10, -1, 1, 10};

    public final DinoSpecies.EggSize size;
    private final Container container;
    private final ContainerData data;

    /** Client side. */
    public IncubatorMenu(MenuType<?> type, DinoSpecies.EggSize size, int id, Inventory inventory) {
        this(type, size, id, inventory, new SimpleContainer(IncubatorBlockEntity.SLOTS) {
            @Override
            public boolean canPlaceItem(int slot, ItemStack stack) {
                return IncubatorBlockEntity.accepts(size, stack);
            }
        }, new SimpleContainerData(IncubatorBlockEntity.DATA_COUNT));
    }

    public IncubatorMenu(MenuType<?> type, DinoSpecies.EggSize size, int id, Inventory inventory, Container container, ContainerData data) {
        super(type, id);
        checkContainerSize(container, IncubatorBlockEntity.SLOTS);
        checkContainerDataCount(data, IncubatorBlockEntity.DATA_COUNT);
        this.size = size;
        this.container = container;
        this.data = data;
        container.startOpen(inventory.player);
        for (int i = 0; i < IncubatorBlockEntity.SLOTS; i++) {
            addSlot(new EggSlot(container, i, SLOT_X[i], SLOT_Y, size));
        }
        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) {
                addSlot(new Slot(inventory, col + row * 9 + 9, 8 + col * 18, 84 + row * 18));
            }
        }
        for (int col = 0; col < 9; col++) {
            addSlot(new Slot(inventory, col, 8 + col * 18, 142));
        }
        addDataSlots(data);
    }

    public int progressPermille(int slot) {
        return data.get(slot);
    }

    public int temperature() {
        return data.get(3);
    }

    public int target() {
        return data.get(4);
    }

    public int ideal(int slot) {
        return data.get(5 + slot);
    }

    @Override
    public boolean clickMenuButton(Player player, int id) {
        if (id < 0 || id >= STEPS.length) return false;
        int value = Math.max(IncubatorBlockEntity.MIN_TEMP, Math.min(IncubatorBlockEntity.MAX_TEMP, target() + STEPS[id]));
        data.set(4, value);
        return true;
    }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        Slot slot = slots.get(index);
        if (!slot.hasItem()) return ItemStack.EMPTY;
        ItemStack stack = slot.getItem();
        ItemStack copy = stack.copy();
        int own = IncubatorBlockEntity.SLOTS;
        if (index < own) {
            if (!moveItemStackTo(stack, own, slots.size(), true)) return ItemStack.EMPTY;
        } else {
            boolean moved = false;
            for (int i = 0; i < own && !moved; i++) {
                if (slots.get(i).mayPlace(stack) && !slots.get(i).hasItem()) {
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

    public static class EggSlot extends Slot {
        private final DinoSpecies.EggSize size;

        public EggSlot(Container container, int index, int x, int y, DinoSpecies.EggSize size) {
            super(container, index, x, y);
            this.size = size;
        }

        @Override
        public boolean mayPlace(ItemStack stack) {
            return IncubatorBlockEntity.accepts(size, stack);
        }

        @Override
        public int getMaxStackSize() {
            return 1;
        }
    }
}
