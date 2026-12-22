package com.ingen.ingengenes.block.machine;

import net.minecraft.core.Direction;
import net.minecraft.world.Container;
import net.minecraft.world.WorldlyContainer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

import java.util.stream.IntStream;

/** Hoppers next to any part of a machine reach the inventory of its base block. */
record MachinePartContainer(Container base) implements WorldlyContainer {
    @Override
    public int[] getSlotsForFace(Direction side) {
        return IntStream.range(0, base.getContainerSize()).toArray();
    }

    @Override
    public boolean canPlaceItemThroughFace(int slot, ItemStack stack, Direction side) {
        return base.canPlaceItem(slot, stack);
    }

    @Override
    public boolean canTakeItemThroughFace(int slot, ItemStack stack, Direction side) {
        return base.canTakeItem(this, slot, stack);
    }

    @Override
    public int getContainerSize() {
        return base.getContainerSize();
    }

    @Override
    public boolean isEmpty() {
        return base.isEmpty();
    }

    @Override
    public ItemStack getItem(int slot) {
        return base.getItem(slot);
    }

    @Override
    public ItemStack removeItem(int slot, int amount) {
        return base.removeItem(slot, amount);
    }

    @Override
    public ItemStack removeItemNoUpdate(int slot) {
        return base.removeItemNoUpdate(slot);
    }

    @Override
    public void setItem(int slot, ItemStack stack) {
        base.setItem(slot, stack);
    }

    @Override
    public int getMaxStackSize() {
        return base.getMaxStackSize();
    }

    @Override
    public void setChanged() {
        base.setChanged();
    }

    @Override
    public boolean stillValid(Player player) {
        return base.stillValid(player);
    }

    @Override
    public boolean canPlaceItem(int slot, ItemStack stack) {
        return base.canPlaceItem(slot, stack);
    }

    @Override
    public void clearContent() {
        base.clearContent();
    }
}
