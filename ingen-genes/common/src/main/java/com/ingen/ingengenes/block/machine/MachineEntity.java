package com.ingen.ingengenes.block.machine;

import net.minecraft.network.chat.Component;
import net.minecraft.world.Container;
import net.minecraft.world.item.ItemStack;
import org.jetbrains.annotations.Nullable;

/** 2.0.68: what the renderer and the hand interaction need to know about a machine's block entity. */
public interface MachineEntity extends Container {
    MachineAnim machineAnim();

    /** True while it is doing its job (synced to clients). */
    boolean machineWorking();

    /** Every client tick, before the animation. */
    default void clientTick() {}

    /** Recipe progress, 0..1. */
    float machineProgress(float partialTick);

    /** True for storage blocks, whose "progress" is the lid or drawer opening while someone looks inside. */
    default boolean machineOpens() {
        return false;
    }

    /** 1 = has a sample or a product, 2 = first input filled, 3 = second input filled. */
    default boolean machineHas(int condition) {
        return true;
    }

    default boolean isOutputSlot(int slot) {
        return false;
    }

    /** First finished product, or empty. */
    default ItemStack machineProduct() {
        for (int i = 0; i < getContainerSize(); i++) {
            if (isOutputSlot(i) && !getItem(i).isEmpty()) return getItem(i);
        }
        return ItemStack.EMPTY;
    }

    /** What the machine still waits for, shown after an item was put in by hand; null when it can run. */
    @Nullable
    default Component machineMissing() {
        return null;
    }
}
