package com.ingen.ingengenes.track;

import com.ingen.ingengenes.InGenGenes;
import dev.architectury.registry.registries.DeferredRegister;
import dev.architectury.registry.registries.RegistrySupplier;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.PushReaction;

/** The footprints dinosaurs leave behind them. There is no item: only a foot makes one. */
public final class TrackRegistries {
    public static final DeferredRegister<Block> BLOCKS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.BLOCK);

    public static final RegistrySupplier<Block> FOOTPRINT = BLOCKS.register("footprint",
            () -> new FootprintBlock(BlockBehaviour.Properties.of().noCollission().noOcclusion().replaceable().instabreak().noLootTable()
                    .randomTicks().sound(SoundType.EMPTY).pushReaction(PushReaction.DESTROY)));

    /** Bottomless mud, trodden by a giant or dug with a shovel. No item either: it breaks into mud. */
    public static final RegistrySupplier<Block> MIRE = BLOCKS.register("mire",
            () -> new MireBlock(BlockBehaviour.Properties.ofFullCopy(Blocks.MUD).noOcclusion().dropsLike(Blocks.MUD).randomTicks()
                    .isSuffocating((state, level, pos) -> false).isViewBlocking((state, level, pos) -> false)));

    private TrackRegistries() {}

    public static void registerBlocks() {
        BLOCKS.register();
        MireBlock.registerEvents();
        com.ingen.ingengenes.item.DonorSyringeItem.registerEvents();
        com.ingen.ingengenes.entity.ai.DinoAttractGoal.registerEvents();
        com.ingen.ingengenes.effect.DrowseEffect.registerEvents();
    }
}
