package com.ingen.ingengenes.toy;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.item.DescribedBlockItem;
import com.ingen.ingengenes.item.DescribedItem;
import com.ingen.ingengenes.registry.InGenCatalog;
import dev.architectury.registry.registries.DeferredRegister;
import dev.architectury.registry.registries.RegistrySupplier;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;

/** 2.0.23: enrichment toys the dinosaurs use on their own (ball, hanging log, scratching log). */
/*
 * 2.0.24: the log blocks copy the oak log's properties, whose map colour reads the pillar AXIS property (x/y/z);
 * these blocks do not have it, so NeoForge crashed while caching block states. Fixed map colour instead.
 */
public final class ToyRegistries {
    public static final DeferredRegister<Block> BLOCKS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.BLOCK);
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.ITEM);
    public static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES =
            DeferredRegister.create(InGenGenes.MOD_ID, Registries.BLOCK_ENTITY_TYPE);
    public static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(InGenGenes.MOD_ID, Registries.ENTITY_TYPE);

    public static final RegistrySupplier<Block> HANGING_LOG = BLOCKS.register("hanging_log",
            () -> new HangingLogBlock(BlockBehaviour.Properties.ofFullCopy(Blocks.OAK_LOG).mapColor(MapColor.WOOD).noOcclusion().strength(1.5F)));
    public static final RegistrySupplier<Block> SCRATCHING_LOG = BLOCKS.register("scratching_log",
            () -> new ScratchingLogBlock(BlockBehaviour.Properties.ofFullCopy(Blocks.OAK_LOG).mapColor(MapColor.WOOD).noOcclusion()));

    public static final RegistrySupplier<Item> HANGING_LOG_ITEM = ITEMS.register("hanging_log",
            () -> new DescribedBlockItem(HANGING_LOG.get(), new Item.Properties()));
    public static final RegistrySupplier<Item> SCRATCHING_LOG_ITEM = ITEMS.register("scratching_log",
            () -> new DescribedBlockItem(SCRATCHING_LOG.get(), new Item.Properties()));
    public static final RegistrySupplier<Item> TOY_BALL = ITEMS.register("toy_ball",
            () -> new ToyBallItem(new Item.Properties().stacksTo(16)));

    /** The broken point of a tail spike (DinoSplinter). */
    public static final RegistrySupplier<Item> SPIKE_TIP = ITEMS.register("spike_tip", () -> new Item(new Item.Properties()));

    public static final RegistrySupplier<BlockEntityType<HangingLogBlockEntity>> HANGING_LOG_BE =
            BLOCK_ENTITIES.register("hanging_log",
                    () -> BlockEntityType.Builder.of(HangingLogBlockEntity::new, HANGING_LOG.get()).build(null));

    public static final RegistrySupplier<EntityType<ToyBallEntity>> TOY_BALL_ENTITY = ENTITIES.register("toy_ball",
            () -> EntityType.Builder.<ToyBallEntity>of(ToyBallEntity::new, MobCategory.MISC)
                    .sized(0.5F, 0.5F)
                    .clientTrackingRange(6)
                    .updateInterval(2)
                    .build(ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "toy_ball").toString()));

    static {
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, TOY_BALL);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, SPIKE_TIP);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, HANGING_LOG_ITEM);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, SCRATCHING_LOG_ITEM);
    }

    private ToyRegistries() {}

    public static void registerBlocks() {
        BLOCKS.register();
    }

    public static void registerEntities() {
        ENTITIES.register();
    }

    public static void registerItems() {
        ITEMS.register();
    }

    public static void registerRest() {
        BLOCK_ENTITIES.register();
    }
}
