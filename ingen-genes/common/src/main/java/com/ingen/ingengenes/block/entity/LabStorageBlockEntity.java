package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.menu.LabStorageMenu;
import com.ingen.ingengenes.block.machine.MachineAnim;
import com.ingen.ingengenes.block.machine.MachineBlock;
import com.ingen.ingengenes.block.machine.MachineEntity;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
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
public class LabStorageBlockEntity extends BaseContainerBlockEntity implements MachineEntity {
    private final int rows;
    private final TagKey<Item> filter;
    private final String nameKey;
    private final Supplier<MenuType<LabStorageMenu>> menu;
    private NonNullList<ItemStack> items;
    private final MachineAnim anim = new MachineAnim();

    public LabStorageBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state, int rows, TagKey<Item> filter,
                                 String nameKey, Supplier<MenuType<LabStorageMenu>> menu) {
        super(type, pos, state);
        this.rows = rows;
        this.filter = filter;
        this.nameKey = nameKey;
        this.menu = menu;
        this.items = NonNullList.withSize(rows * 9, ItemStack.EMPTY);
    }

    // ------------------------------------------------------------------ 2.0.68: lid, drawer and drum
    @Override
    public MachineAnim machineAnim() {
        return anim;
    }

    /** The gene bank's drum never stops; the others only move when opened. */
    @Override
    public boolean machineWorking() {
        return !machineOpens();
    }

    @Override
    public boolean machineOpens() {
        return getBlockState().getBlock() instanceof MachineBlock block && !block.bodyId().equals("gene_bank");
    }

    @Override
    public float machineProgress(float partialTick) {
        return 0.0F;
    }

    @Override
    public void startOpen(Player player) {
        viewers(player, 1);
    }

    @Override
    public void stopOpen(Player player) {
        viewers(player, -1);
    }

    private void viewers(Player player, int change) {
        if (level == null || level.isClientSide || player.isSpectator()) return;
        int before = anim.viewers;
        anim.viewers = Math.max(0, before + change);
        if (machineOpens() && (before == 0) != (anim.viewers == 0)) {
            level.playSound(null, worldPosition, before == 0 ? SoundEvents.BARREL_OPEN : SoundEvents.BARREL_CLOSE,
                    SoundSource.BLOCKS, 0.5F, 0.95F + level.random.nextFloat() * 0.1F);
        }
        level.blockEvent(worldPosition, getBlockState().getBlock(), 1, anim.viewers);
    }

    @Override
    public boolean triggerEvent(int id, int value) {
        if (id != 1) return super.triggerEvent(id, value);
        anim.viewers = value;
        return true;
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
