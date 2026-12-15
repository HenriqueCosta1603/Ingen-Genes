package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.menu.LabStorageMenu;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.NonNullList;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.tags.TagKey;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;

import java.util.function.Supplier;

/** DNA Fridge / Sample Archive: a chest that only takes items of one tag. */
public class LabStorageBlockEntity extends BaseContainerBlockEntity {
    private final int rows;
    private final TagKey<Item> filter;
    private final String nameKey;
    private final Supplier<MenuType<LabStorageMenu>> menu;
    private NonNullList<ItemStack> items;

    public LabStorageBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state, int rows, TagKey<Item> filter,
                                 String nameKey, Supplier<MenuType<LabStorageMenu>> menu) {
        super(type, pos, state);
        this.rows = rows;
        this.filter = filter;
        this.nameKey = nameKey;
        this.menu = menu;
        this.items = NonNullList.withSize(rows * 9, ItemStack.EMPTY);
    }

    @Override
    public boolean canPlaceItem(int slot, ItemStack stack) {
        return stack.is(filter);
    }

    @Override
    public int getContainerSize() {
        return rows * 9;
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
        return Component.translatable(nameKey);
    }

    @Override
    protected AbstractContainerMenu createMenu(int id, Inventory inventory) {
        return new LabStorageMenu(menu.get(), id, inventory, this, rows, filter);
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        ContainerHelper.saveAllItems(tag, items, registries);
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        items = NonNullList.withSize(getContainerSize(), ItemStack.EMPTY);
        ContainerHelper.loadAllItems(tag, items, registries);
    }
}
