package com.ingen.ingengenes.client.machine;

import com.ingen.ingengenes.block.machine.MachineBlock;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;

import java.util.LinkedHashSet;
import java.util.Set;
import java.util.function.BiConsumer;

/** 2.0.68: gives the renderer of every machine block entity to the loader's registration call. */
public final class MachineClient {
    private MachineClient() {}

    @SuppressWarnings({"unchecked", "rawtypes"})
    public static void registerRenderers(BiConsumer<BlockEntityType<BlockEntity>, BlockEntityRendererProvider<BlockEntity>> register) {
        Set<BlockEntityType<?>> types = new LinkedHashSet<>();
        for (Block block : BuiltInRegistries.BLOCK) {
            if (!(block instanceof MachineBlock)) continue;
            for (BlockEntityType<?> type : BuiltInRegistries.BLOCK_ENTITY_TYPE) {
                if (type.isValid(block.defaultBlockState())) types.add(type);
            }
        }
        for (BlockEntityType<?> type : types) {
            register.accept((BlockEntityType<BlockEntity>) type, context -> new MachineRenderer(context));
        }
    }
}
