package com.ingen.ingengenes.block.machine;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** 2.0.68: using a machine by hand, without its GUI. */
final class MachineUse {
    private MachineUse() {}

    /** Puts the held stack into the first slot that takes it. False = not something this machine uses. */
    static boolean insert(MachineEntity machine, Level level, BlockPos pos, Player player, ItemStack held) {
        int slot = -1;
        boolean known = false;
        for (int i = 0; i < machine.getContainerSize(); i++) {
            if (machine.isOutputSlot(i)) continue;
            ItemStack current = machine.getItem(i);
            // canPlaceItem of the incubator also asks for an empty slot
            if (!machine.canPlaceItem(i, held)) continue;
            known = true;
            if (current.isEmpty()) {
                slot = i;
                break;
            }
            if (slot < 0 && ItemStack.isSameItemSameComponents(current, held) && current.getCount() < limit(machine, current)) slot = i;
        }
        if (!known) return false;
        if (level.isClientSide) return true;
        if (slot < 0) {
            player.displayClientMessage(Component.translatable("message.ingen_genes.machine.full"), true);
            return true;
        }
        ItemStack current = machine.getItem(slot);
        Component name = held.getHoverName();
        int moved = Math.min(held.getCount(), limit(machine, held) - current.getCount());
        if (current.isEmpty()) {
            machine.setItem(slot, held.copyWithCount(moved));
        } else {
            current.grow(moved);
            machine.setChanged();
        }
        held.consume(moved, player);
        level.playSound(null, pos, SoundEvents.ITEM_FRAME_ADD_ITEM, SoundSource.BLOCKS, 0.8F, 0.9F + level.random.nextFloat() * 0.2F);
        Component missing = machine.machineMissing();
        player.displayClientMessage(missing == null
                ? Component.translatable("message.ingen_genes.machine.added", moved, name)
                : Component.translatable("message.ingen_genes.machine.added_missing", moved, name, missing), true);
        return true;
    }

    private static int limit(MachineEntity machine, ItemStack stack) {
        return Math.min(machine.getMaxStackSize(), stack.getMaxStackSize());
    }

    /** Hands every finished product to the player. False = nothing ready. */
    static boolean takeOutput(MachineEntity machine, Level level, BlockPos pos, Player player) {
        if (machine.machineProduct().isEmpty()) return false;
        if (level.isClientSide) return true;
        for (int i = 0; i < machine.getContainerSize(); i++) {
            if (!machine.isOutputSlot(i) || machine.getItem(i).isEmpty()) continue;
            ItemStack out = machine.removeItemNoUpdate(i);
            if (player.getMainHandItem().isEmpty()) player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, out);
            else player.getInventory().placeItemBackInInventory(out);
        }
        machine.setChanged();
        level.playSound(null, pos, SoundEvents.ITEM_PICKUP, SoundSource.BLOCKS, 0.4F, 1.2F);
        return true;
    }
}
