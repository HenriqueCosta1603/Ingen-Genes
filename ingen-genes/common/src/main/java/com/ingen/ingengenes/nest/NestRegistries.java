package com.ingen.ingengenes.nest;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.item.DescribedBlockItem;
import com.ingen.ingengenes.registry.InGenCatalog;
import dev.architectury.registry.registries.DeferredRegister;
import dev.architectury.registry.registries.RegistrySupplier;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;

/** The earth nest of the animals with NewDinos.nests (Maiasaura), and the ring of eggs of those with NewDinos.broods (Gigantoraptor). */
public final class NestRegistries {
    public static final DeferredRegister<Block> BLOCKS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.BLOCK);
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.ITEM);
    public static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES =
            DeferredRegister.create(InGenGenes.MOD_ID, Registries.BLOCK_ENTITY_TYPE);

    public static final RegistrySupplier<Block> DINO_NEST = BLOCKS.register("dino_nest",
            () -> new DinoNestBlock(BlockBehaviour.Properties.of().mapColor(MapColor.DIRT).sound(SoundType.ROOTED_DIRT)
                    .strength(0.8F).noOcclusion().pushReaction(PushReaction.BLOCK)));

    public static final RegistrySupplier<Item> DINO_NEST_ITEM = ITEMS.register("dino_nest",
            () -> new DescribedBlockItem(DINO_NEST.get(), new Item.Properties()));

    public static final RegistrySupplier<Block> RING_NEST = BLOCKS.register("ring_nest",
            () -> new RingNestBlock(BlockBehaviour.Properties.of().mapColor(MapColor.DIRT).sound(SoundType.ROOTED_DIRT)
                    .strength(0.8F).noOcclusion().pushReaction(PushReaction.BLOCK)));

    public static final RegistrySupplier<Item> RING_NEST_ITEM = ITEMS.register("ring_nest",
            () -> new DescribedBlockItem(RING_NEST.get(), new Item.Properties()));

    public static final RegistrySupplier<BlockEntityType<DinoNestBlockEntity>> DINO_NEST_BE = BLOCK_ENTITIES.register("dino_nest",
            () -> BlockEntityType.Builder.of(DinoNestBlockEntity::new, DINO_NEST.get(), RING_NEST.get()).build(null));

    static {
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, DINO_NEST_ITEM);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, RING_NEST_ITEM);
    }

    private NestRegistries() {}

    public static void registerBlocks() {
        BLOCKS.register();
    }

    public static void registerItems() {
        ITEMS.register();
    }

    public static void registerRest() {
        BLOCK_ENTITIES.register();
    }
}
