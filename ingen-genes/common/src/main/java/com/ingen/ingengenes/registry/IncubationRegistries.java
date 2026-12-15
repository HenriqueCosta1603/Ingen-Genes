package com.ingen.ingengenes.registry;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.block.IncubatorBlock;
import com.ingen.ingengenes.block.entity.IncubatorBlockEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.genetics.DinoEggData;
import com.ingen.ingengenes.item.DescribedBlockItem;
import com.ingen.ingengenes.item.DinoEggItem;
import com.ingen.ingengenes.menu.IncubatorMenu;
import dev.architectury.registry.registries.DeferredRegister;
import dev.architectury.registry.registries.RegistrySupplier;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;

/** 2.0.12: dinosaur eggs and the three incubators (P, M, G). */
public final class IncubationRegistries {
    public static final DeferredRegister<DataComponentType<?>> COMPONENTS =
            DeferredRegister.create(InGenGenes.MOD_ID, Registries.DATA_COMPONENT_TYPE);
    public static final DeferredRegister<Block> BLOCKS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.BLOCK);
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.ITEM);
    public static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES =
            DeferredRegister.create(InGenGenes.MOD_ID, Registries.BLOCK_ENTITY_TYPE);
    public static final DeferredRegister<MenuType<?>> MENUS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.MENU);

    public static final RegistrySupplier<DataComponentType<DinoEggData>> EGG_DATA = COMPONENTS.register("dino_egg",
            () -> DataComponentType.<DinoEggData>builder().persistent(DinoEggData.CODEC)
                    .networkSynchronized(DinoEggData.STREAM_CODEC).cacheEncoding().build());

    // Eggs ----------------------------------------------------------------------------------------------
    public static final RegistrySupplier<Item> DINO_EGG_SMALL = egg("dino_egg_small", DinoSpecies.EggSize.SMALL);
    public static final RegistrySupplier<Item> DINO_EGG_MEDIUM = egg("dino_egg_medium", DinoSpecies.EggSize.MEDIUM);
    public static final RegistrySupplier<Item> DINO_EGG_LARGE = egg("dino_egg_large", DinoSpecies.EggSize.LARGE);

    // Incubators ------------------------------------------------------------------------------------------
    public static final RegistrySupplier<Block> INCUBATOR_SMALL = incubator("incubator_small", DinoSpecies.EggSize.SMALL);
    public static final RegistrySupplier<Block> INCUBATOR_MEDIUM = incubator("incubator_medium", DinoSpecies.EggSize.MEDIUM);
    public static final RegistrySupplier<Block> INCUBATOR_LARGE = incubator("incubator_large", DinoSpecies.EggSize.LARGE);

    public static final RegistrySupplier<Item> INCUBATOR_SMALL_ITEM = ITEMS.register("incubator_small",
            () -> new DescribedBlockItem(INCUBATOR_SMALL.get(), new Item.Properties()));
    public static final RegistrySupplier<Item> INCUBATOR_MEDIUM_ITEM = ITEMS.register("incubator_medium",
            () -> new DescribedBlockItem(INCUBATOR_MEDIUM.get(), new Item.Properties()));
    public static final RegistrySupplier<Item> INCUBATOR_LARGE_ITEM = ITEMS.register("incubator_large",
            () -> new DescribedBlockItem(INCUBATOR_LARGE.get(), new Item.Properties()));

    public static final RegistrySupplier<BlockEntityType<IncubatorBlockEntity>> INCUBATOR_BE =
            BLOCK_ENTITIES.register("incubator", () -> BlockEntityType.Builder.of(IncubatorBlockEntity::new,
                    INCUBATOR_SMALL.get(), INCUBATOR_MEDIUM.get(), INCUBATOR_LARGE.get()).build(null));

    public static final RegistrySupplier<MenuType<IncubatorMenu>> INCUBATOR_SMALL_MENU = menu("incubator_small", DinoSpecies.EggSize.SMALL);
    public static final RegistrySupplier<MenuType<IncubatorMenu>> INCUBATOR_MEDIUM_MENU = menu("incubator_medium", DinoSpecies.EggSize.MEDIUM);
    public static final RegistrySupplier<MenuType<IncubatorMenu>> INCUBATOR_LARGE_MENU = menu("incubator_large", DinoSpecies.EggSize.LARGE);

    static {
        InGenCatalog.add(InGenCatalog.Category.MACHINES, INCUBATOR_SMALL_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, INCUBATOR_MEDIUM_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, INCUBATOR_LARGE_ITEM);
    }

    private IncubationRegistries() {}

    public static void registerComponents() {
        COMPONENTS.register();
    }

    public static void registerBlocks() {
        BLOCKS.register();
    }

    public static void registerItems() {
        ITEMS.register();
    }

    public static void registerRest() {
        BLOCK_ENTITIES.register();
        MENUS.register();
    }

    public static MenuType<IncubatorMenu> menuFor(DinoSpecies.EggSize size) {
        return switch (size) {
            case SMALL -> INCUBATOR_SMALL_MENU.get();
            case MEDIUM -> INCUBATOR_MEDIUM_MENU.get();
            case LARGE -> INCUBATOR_LARGE_MENU.get();
        };
    }

    private static RegistrySupplier<Item> egg(String id, DinoSpecies.EggSize size) {
        return ITEMS.register(id, () -> new DinoEggItem(new Item.Properties().stacksTo(1).rarity(Rarity.UNCOMMON), size));
    }

    private static RegistrySupplier<Block> incubator(String id, DinoSpecies.EggSize size) {
        return BLOCKS.register(id, () -> new IncubatorBlock(BlockBehaviour.Properties.ofFullCopy(Blocks.IRON_BLOCK)
                .strength(3.0F, 6.0F).sound(SoundType.METAL).noOcclusion()
                .lightLevel(state -> state.getValue(IncubatorBlock.LIT) ? 9 : 0), size));
    }

    private static RegistrySupplier<MenuType<IncubatorMenu>> menu(String id, DinoSpecies.EggSize size) {
        return MENUS.register(id, () -> new MenuType<>((containerId, inv) ->
                new IncubatorMenu(menuFor(size), size, containerId, inv), FeatureFlags.VANILLA_SET));
    }
}
