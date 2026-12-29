package com.ingen.ingengenes.registry;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.block.LabMachineBlock;
import com.ingen.ingengenes.block.entity.AmberCutterBlockEntity;
import com.ingen.ingengenes.block.entity.CatalogTableBlockEntity;
import com.ingen.ingengenes.block.entity.CentrifugeBlockEntity;
import com.ingen.ingengenes.lab.CatalogData;
import com.ingen.ingengenes.block.entity.CleaningTableBlockEntity;
import com.ingen.ingengenes.block.entity.DnaSequencerBlockEntity;
import com.ingen.ingengenes.block.entity.EmbryoCalcifierBlockEntity;
import com.ingen.ingengenes.block.entity.GeneSplicerBlockEntity;
import com.ingen.ingengenes.item.AnimalSampleItem;
import com.ingen.ingengenes.lab.AnimalDonor;
import com.ingen.ingengenes.lab.BodyPart;
import com.ingen.ingengenes.lab.FossilOriginFunction;
import net.minecraft.world.level.storage.loot.functions.LootItemFunctionType;
import com.ingen.ingengenes.lab.AnimalGeneData;
import net.minecraft.world.item.ItemStack;
import com.ingen.ingengenes.block.entity.FossilGrinderBlockEntity;
import com.ingen.ingengenes.block.entity.LabMachineBlockEntity;
import com.ingen.ingengenes.block.entity.LabStorageBlockEntity;
import com.ingen.ingengenes.item.DescribedBlockItem;
import com.ingen.ingengenes.item.SampleItem;
import com.ingen.ingengenes.lab.SampleData;
import com.ingen.ingengenes.lab.SourceType;
import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.menu.LabMachineMenu;
import com.ingen.ingengenes.menu.LabStorageMenu;
import net.minecraft.world.flag.FeatureFlags;
import dev.architectury.registry.registries.DeferredRegister;
import dev.architectury.registry.registries.RegistrySupplier;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;

import java.util.function.BiFunction;
import java.util.function.Supplier;

/** Registrations of the DNA lab chain (2.0.10): fossils, amber, lab machines, samples and storage. */
public final class LabRegistries {
    public static final DeferredRegister<DataComponentType<?>> COMPONENTS =
            DeferredRegister.create(InGenGenes.MOD_ID, Registries.DATA_COMPONENT_TYPE);
    public static final DeferredRegister<Block> BLOCKS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.BLOCK);
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.ITEM);
    public static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES =
            DeferredRegister.create(InGenGenes.MOD_ID, Registries.BLOCK_ENTITY_TYPE);
    public static final DeferredRegister<MenuType<?>> MENUS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.MENU);
    /** 2.0.13: loot function that stamps dropped fossils with species + body part. */
    public static final DeferredRegister<LootItemFunctionType<?>> LOOT_FUNCTIONS =
            DeferredRegister.create(InGenGenes.MOD_ID, Registries.LOOT_FUNCTION_TYPE);
    public static final RegistrySupplier<LootItemFunctionType<FossilOriginFunction>> FOSSIL_ORIGIN =
            LOOT_FUNCTIONS.register("fossil_origin", () -> new LootItemFunctionType<>(FossilOriginFunction.CODEC));

    public static final TagKey<Item> FRIDGE_STORABLE = tag("fridge_storable");
    public static final TagKey<Item> ARCHIVE_STORABLE = tag("archive_storable");

    private static final BlockEntityTicker<BlockEntity> MACHINE_TICKER =
            (level, pos, state, be) -> LabMachineBlockEntity.serverTick(level, pos, state, (LabMachineBlockEntity) be);

    // Data component -------------------------------------------------------------------------------
    public static final RegistrySupplier<DataComponentType<SampleData>> SAMPLE_DATA = COMPONENTS.register("sample",
            () -> DataComponentType.<SampleData>builder().persistent(SampleData.CODEC)
                    .networkSynchronized(SampleData.STREAM_CODEC).cacheEncoding().build());

    /** 2.0.13: fossil catalogue written into the Field Guide by the Cataloguing Table. */
    public static final RegistrySupplier<DataComponentType<CatalogData>> CATALOG_DATA = COMPONENTS.register("fossil_catalog",
            () -> DataComponentType.<CatalogData>builder().persistent(CatalogData.CODEC)
                    .networkSynchronized(CatalogData.STREAM_CODEC).cacheEncoding().build());

    /** 2.0.12: animal DNA chain (syringe sample -> animal DNA -> animal genes). */
    public static final RegistrySupplier<DataComponentType<AnimalGeneData>> ANIMAL_GENE_DATA = COMPONENTS.register("animal_genes",
            () -> DataComponentType.<AnimalGeneData>builder().persistent(AnimalGeneData.CODEC)
                    .networkSynchronized(AnimalGeneData.STREAM_CODEC).cacheEncoding().build());

    /** 2.0.19: Gene Fragment of a living gene-donor animal (one locus). */
    public static final RegistrySupplier<DataComponentType<com.ingen.ingengenes.lab.GeneFragmentData>> GENE_FRAGMENT_DATA =
            COMPONENTS.register("gene_fragment", () -> DataComponentType.<com.ingen.ingengenes.lab.GeneFragmentData>builder()
                    .persistent(com.ingen.ingengenes.lab.GeneFragmentData.CODEC)
                    .networkSynchronized(com.ingen.ingengenes.lab.GeneFragmentData.STREAM_CODEC).cacheEncoding().build());

    // Etapa 1: fossils and amber -------------------------------------------------------------------
    public static final RegistrySupplier<Item> FOSSIL_BONE = fossil("fossil_bone", SourceType.BONE);
    public static final RegistrySupplier<Item> FOSSIL_TOOTH = fossil("fossil_tooth", SourceType.TOOTH);
    public static final RegistrySupplier<Item> FOSSIL_FOOTPRINT = fossil("fossil_footprint", SourceType.FOOTPRINT);
    public static final RegistrySupplier<Item> FOSSIL_EGG = fossil("fossil_egg", SourceType.EGG);
    public static final RegistrySupplier<Item> FOSSIL_EGGSHELL = fossil("fossil_eggshell", SourceType.EGGSHELL);
    public static final RegistrySupplier<Item> COPROLITE = fossil("coprolite", SourceType.COPROLITE);
    public static final RegistrySupplier<Item> FOSSIL_SKIN = fossil("fossil_skin_feather", SourceType.SKIN_FEATHER);

    // 2.0.13: catalogued bones, one item per body part (teeth, skin/feather and eggs keep the items above)
    public static final RegistrySupplier<Item> FOSSIL_SKULL = partFossil("fossil_skull", BodyPart.SKULL);
    public static final RegistrySupplier<Item> FOSSIL_JAW = partFossil("fossil_jaw", BodyPart.JAW);
    public static final RegistrySupplier<Item> FOSSIL_SPINE = partFossil("fossil_spine", BodyPart.SPINE);
    public static final RegistrySupplier<Item> FOSSIL_RIBCAGE = partFossil("fossil_ribcage", BodyPart.RIBCAGE);
    public static final RegistrySupplier<Item> FOSSIL_PELVIS = partFossil("fossil_pelvis", BodyPart.PELVIS);
    public static final RegistrySupplier<Item> FOSSIL_TAIL = partFossil("fossil_tail", BodyPart.TAIL);
    public static final RegistrySupplier<Item> FOSSIL_FORELIMB = partFossil("fossil_forelimb", BodyPart.FORELIMB);
    public static final RegistrySupplier<Item> FOSSIL_HINDLIMB = partFossil("fossil_hindlimb", BodyPart.HINDLIMB);
    public static final RegistrySupplier<Item> FOSSIL_CLAW = partFossil("fossil_claw", BodyPart.CLAW);

    public static final RegistrySupplier<Item> INSECT_AMBER = ITEMS.register("insect_amber",
            () -> new SampleItem(new Item.Properties(), SourceType.AMBER_INSECT, true));
    public static final RegistrySupplier<Item> EMPTY_AMBER = ITEMS.register("empty_amber",
            () -> new SampleItem(new Item.Properties(), SourceType.AMBER_EMPTY, true));

    // Etapa 2-4: intermediate products ---------------------------------------------------------------
    public static final RegistrySupplier<Item> FOSSIL_POWDER = stage("fossil_powder", 64);
    public static final RegistrySupplier<Item> AMBER_SAMPLE = stage("amber_sample", 64);
    public static final RegistrySupplier<Item> AMBER_SHARD = ITEMS.register("amber_shard", () -> new Item(new Item.Properties()));
    public static final RegistrySupplier<Item> EMPTY_VIAL = ITEMS.register("empty_vial",
            () -> new SampleItem(new Item.Properties().stacksTo(16), null, false));
    public static final RegistrySupplier<Item> CRUDE_DNA = stage("crude_dna", 16);
    public static final RegistrySupplier<Item> PURIFIED_DNA = stage("purified_dna", 16);
    public static final RegistrySupplier<Item> DNA_SAMPLE = stage("dna_sample", 16);

    // 2.0.12: animal genes
    public static final RegistrySupplier<Item> ANIMAL_SAMPLE = ITEMS.register("animal_sample",
            () -> new AnimalSampleItem(new Item.Properties().stacksTo(16)));
    public static final RegistrySupplier<Item> ANIMAL_DNA = ITEMS.register("animal_dna",
            () -> new AnimalSampleItem(new Item.Properties().stacksTo(16)));
    public static final RegistrySupplier<Item> ANIMAL_GENES = ITEMS.register("animal_genes",
            () -> new AnimalSampleItem(new Item.Properties().stacksTo(16)));

    // 2.0.19: gene fragments of the living gene-donor animals
    public static final RegistrySupplier<Item> GENE_FRAGMENT = ITEMS.register("gene_fragment",
            () -> new com.ingen.ingengenes.item.GeneFragmentItem(new Item.Properties().stacksTo(16)));

    // Machines ---------------------------------------------------------------------------------------
    public static final RegistrySupplier<BlockEntityType<CleaningTableBlockEntity>> CLEANING_TABLE_BE =
            BLOCK_ENTITIES.register("fossil_cleaning_table", () -> BlockEntityType.Builder.of(CleaningTableBlockEntity::new,
                    LabRegistries.CLEANING_TABLE.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<CatalogTableBlockEntity>> CATALOG_TABLE_BE =
            BLOCK_ENTITIES.register("fossil_catalog_table", () -> BlockEntityType.Builder.of(CatalogTableBlockEntity::new,
                    LabRegistries.CATALOG_TABLE.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<FossilGrinderBlockEntity>> GRINDER_BE =
            BLOCK_ENTITIES.register("fossil_grinder", () -> BlockEntityType.Builder.of(FossilGrinderBlockEntity::new,
                    LabRegistries.GRINDER.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<AmberCutterBlockEntity>> AMBER_CUTTER_BE =
            BLOCK_ENTITIES.register("amber_cutter", () -> BlockEntityType.Builder.of(AmberCutterBlockEntity::new,
                    LabRegistries.AMBER_CUTTER.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<CentrifugeBlockEntity>> CENTRIFUGE_BE =
            BLOCK_ENTITIES.register("centrifuge", () -> BlockEntityType.Builder.of(CentrifugeBlockEntity::new,
                    LabRegistries.CENTRIFUGE.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<DnaSequencerBlockEntity>> SEQUENCER_BE =
            BLOCK_ENTITIES.register("dna_sequencer", () -> BlockEntityType.Builder.of(DnaSequencerBlockEntity::new,
                    LabRegistries.SEQUENCER.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<EmbryoCalcifierBlockEntity>> CALCIFIER_BE =
            BLOCK_ENTITIES.register("embryo_calcifier", () -> BlockEntityType.Builder.of(EmbryoCalcifierBlockEntity::new,
                    LabRegistries.CALCIFIER.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<GeneSplicerBlockEntity>> SPLICER_BE =
            BLOCK_ENTITIES.register("gene_splicer", () -> BlockEntityType.Builder.of(GeneSplicerBlockEntity::new,
                    LabRegistries.SPLICER.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<com.ingen.ingengenes.block.entity.DnaPurifierBlockEntity>> PURIFIER_BE =
            BLOCK_ENTITIES.register("dna_purifier", () -> BlockEntityType.Builder.of(com.ingen.ingengenes.block.entity.DnaPurifierBlockEntity::new,
                    LabRegistries.PURIFIER.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<LabStorageBlockEntity>> FRIDGE_BE =
            BLOCK_ENTITIES.register("dna_fridge", () -> BlockEntityType.Builder.of(LabRegistries::newFridge,
                    LabRegistries.DNA_FRIDGE.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<LabStorageBlockEntity>> ARCHIVE_BE =
            BLOCK_ENTITIES.register("sample_archive", () -> BlockEntityType.Builder.of(LabRegistries::newArchive,
                    LabRegistries.SAMPLE_ARCHIVE.get()).build(null));

    public static final RegistrySupplier<Block> CLEANING_TABLE = machine("fossil_cleaning_table", Blocks.CRAFTING_TABLE,
            () -> LabRegistries.CLEANING_TABLE_BE.get(), CleaningTableBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> CATALOG_TABLE = machine("fossil_catalog_table", Blocks.CARTOGRAPHY_TABLE,
            () -> LabRegistries.CATALOG_TABLE_BE.get(), CatalogTableBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> GRINDER = machine("fossil_grinder", Blocks.IRON_BLOCK,
            () -> LabRegistries.GRINDER_BE.get(), FossilGrinderBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> AMBER_CUTTER = machine("amber_cutter", Blocks.IRON_BLOCK,
            () -> LabRegistries.AMBER_CUTTER_BE.get(), AmberCutterBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> CENTRIFUGE = machine("centrifuge", Blocks.IRON_BLOCK,
            () -> LabRegistries.CENTRIFUGE_BE.get(), CentrifugeBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> SEQUENCER = machine("dna_sequencer", Blocks.IRON_BLOCK,
            () -> LabRegistries.SEQUENCER_BE.get(), DnaSequencerBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> CALCIFIER = machine("embryo_calcifier", Blocks.IRON_BLOCK,
            () -> LabRegistries.CALCIFIER_BE.get(), EmbryoCalcifierBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> SPLICER = machine("gene_splicer", Blocks.IRON_BLOCK,
            () -> LabRegistries.SPLICER_BE.get(), GeneSplicerBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> PURIFIER = machine("dna_purifier", Blocks.IRON_BLOCK,
            () -> LabRegistries.PURIFIER_BE.get(), com.ingen.ingengenes.block.entity.DnaPurifierBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> DNA_FRIDGE = machine("dna_fridge", Blocks.IRON_BLOCK,
            () -> LabRegistries.FRIDGE_BE.get(), LabRegistries::newFridge, null);
    public static final RegistrySupplier<Block> SAMPLE_ARCHIVE = machine("sample_archive", Blocks.BARREL,
            () -> LabRegistries.ARCHIVE_BE.get(), LabRegistries::newArchive, null);

    /** 2.0.68: the other blocks of a machine bigger than one block. */
    /** 2.0.78: ultraviolet tube (UvLampBlock). */
    public static final RegistrySupplier<Block> UV_LAMP = BLOCKS.register("uv_lamp", () -> new com.ingen.ingengenes.block.UvLampBlock(BlockBehaviour.Properties.ofFullCopy(Blocks.LANTERN).strength(1.0F)
            .noOcclusion().lightLevel(st -> st.getValue(com.ingen.ingengenes.block.UvLampBlock.LIT) ? 6 : 0).emissiveRendering((st, level, pos) -> st.getValue(com.ingen.ingengenes.block.UvLampBlock.LIT))));
    public static final RegistrySupplier<Item> UV_LAMP_ITEM = blockItem("uv_lamp", UV_LAMP);
    public static final RegistrySupplier<Block> MACHINE_PART = BLOCKS.register("machine_part",
            () -> new com.ingen.ingengenes.block.machine.MachinePartBlock(BlockBehaviour.Properties.ofFullCopy(Blocks.IRON_BLOCK)
                    .noOcclusion().noLootTable().dynamicShape().pushReaction(net.minecraft.world.level.material.PushReaction.BLOCK)));

    public static final RegistrySupplier<Item> CLEANING_TABLE_ITEM = blockItem("fossil_cleaning_table", CLEANING_TABLE);
    public static final RegistrySupplier<Item> CATALOG_TABLE_ITEM = blockItem("fossil_catalog_table", CATALOG_TABLE);
    public static final RegistrySupplier<Item> GRINDER_ITEM = blockItem("fossil_grinder", GRINDER);
    public static final RegistrySupplier<Item> AMBER_CUTTER_ITEM = blockItem("amber_cutter", AMBER_CUTTER);
    public static final RegistrySupplier<Item> CENTRIFUGE_ITEM = blockItem("centrifuge", CENTRIFUGE);
    public static final RegistrySupplier<Item> SEQUENCER_ITEM = blockItem("dna_sequencer", SEQUENCER);
    public static final RegistrySupplier<Item> CALCIFIER_ITEM = blockItem("embryo_calcifier", CALCIFIER);
    public static final RegistrySupplier<Item> SPLICER_ITEM = blockItem("gene_splicer", SPLICER);
    public static final RegistrySupplier<Item> PURIFIER_ITEM = blockItem("dna_purifier", PURIFIER);
    public static final RegistrySupplier<Item> DNA_FRIDGE_ITEM = blockItem("dna_fridge", DNA_FRIDGE);
    public static final RegistrySupplier<Item> SAMPLE_ARCHIVE_ITEM = blockItem("sample_archive", SAMPLE_ARCHIVE);

    // Menus ------------------------------------------------------------------------------------------
    public static final RegistrySupplier<MenuType<LabMachineMenu>> CLEANING_TABLE_MENU = machineMenu(LabMachine.CLEANING_TABLE);
    public static final RegistrySupplier<MenuType<LabMachineMenu>> CATALOG_TABLE_MENU = machineMenu(LabMachine.CATALOG_TABLE);
    public static final RegistrySupplier<MenuType<LabMachineMenu>> GRINDER_MENU = machineMenu(LabMachine.GRINDER);
    public static final RegistrySupplier<MenuType<LabMachineMenu>> AMBER_CUTTER_MENU = machineMenu(LabMachine.AMBER_CUTTER);
    public static final RegistrySupplier<MenuType<LabMachineMenu>> EXTRACTOR_MENU = machineMenu(LabMachine.EXTRACTOR);
    public static final RegistrySupplier<MenuType<LabMachineMenu>> CENTRIFUGE_MENU = machineMenu(LabMachine.CENTRIFUGE);
    public static final RegistrySupplier<MenuType<LabMachineMenu>> SEQUENCER_MENU = machineMenu(LabMachine.SEQUENCER);
    public static final RegistrySupplier<MenuType<LabMachineMenu>> CALCIFIER_MENU = machineMenu(LabMachine.EMBRYO_CALCIFIER);
    public static final RegistrySupplier<MenuType<LabMachineMenu>> SPLICER_MENU = machineMenu(LabMachine.GENE_SPLICER);
    public static final RegistrySupplier<MenuType<LabMachineMenu>> PURIFIER_MENU = machineMenu(LabMachine.DNA_PURIFIER);
    public static final RegistrySupplier<MenuType<LabStorageMenu>> FRIDGE_MENU = MENUS.register("dna_fridge",
            () -> new MenuType<>((id, inv) -> new LabStorageMenu(LabRegistries.FRIDGE_MENU.get(), id, inv, 3, FRIDGE_STORABLE), FeatureFlags.VANILLA_SET));
    public static final RegistrySupplier<MenuType<LabStorageMenu>> ARCHIVE_MENU = MENUS.register("sample_archive",
            () -> new MenuType<>((id, inv) -> new LabStorageMenu(LabRegistries.ARCHIVE_MENU.get(), id, inv, 6, ARCHIVE_STORABLE), FeatureFlags.VANILLA_SET));

    static {
        InGenCatalog.add(InGenCatalog.Category.MACHINES, CLEANING_TABLE_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, CATALOG_TABLE_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, GRINDER_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, AMBER_CUTTER_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, ModRegistries.DNA_EXTRACTOR_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, CENTRIFUGE_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, SEQUENCER_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, SPLICER_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, PURIFIER_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, CALCIFIER_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, UV_LAMP_ITEM);

        InGenCatalog.add(InGenCatalog.Category.FOSSILS, FOSSIL_BONE);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, FOSSIL_TOOTH);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, FOSSIL_FOOTPRINT);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, FOSSIL_EGG);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, FOSSIL_EGGSHELL);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, COPROLITE);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, FOSSIL_SKIN);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, FOSSIL_SKULL);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, FOSSIL_JAW);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, FOSSIL_SPINE);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, FOSSIL_RIBCAGE);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, FOSSIL_PELVIS);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, FOSSIL_TAIL);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, FOSSIL_FORELIMB);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, FOSSIL_HINDLIMB);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, FOSSIL_CLAW);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, INSECT_AMBER);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, EMPTY_AMBER);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, AMBER_SHARD);

        InGenCatalog.add(InGenCatalog.Category.GENETICS, FOSSIL_POWDER);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, AMBER_SAMPLE);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, EMPTY_VIAL);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, CRUDE_DNA);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, PURIFIED_DNA);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, DNA_SAMPLE);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, ANIMAL_SAMPLE);
        // 2.0.12: one sequenced gene vial per animal, for creative testing
        for (AnimalDonor donor : AnimalDonor.values()) {
            InGenCatalog.addStack(InGenCatalog.Category.GENETICS, () -> {
                ItemStack stack = new ItemStack(ANIMAL_GENES.get());
                stack.set(ANIMAL_GENE_DATA.get(), new AnimalGeneData(donor.entityId, 90, donor.strand()));
                return stack;
            });
        }

        // 2.0.19: one gene fragment per gene-donor animal, for creative testing
        for (com.ingen.ingengenes.lab.GeneAnimal animal : com.ingen.ingengenes.lab.GeneAnimal.values()) {
            InGenCatalog.addStack(InGenCatalog.Category.GENETICS, () -> {
                ItemStack stack = new ItemStack(GENE_FRAGMENT.get());
                stack.set(GENE_FRAGMENT_DATA.get(), com.ingen.ingengenes.lab.GeneFragmentData.of(animal, 90));
                return stack;
            });
        }

        // 2.0.75: one vial per extra gene, set to it
        for (com.ingen.ingengenes.genetics.ExtraGene gene : com.ingen.ingengenes.genetics.ExtraGene.values()) {
            InGenCatalog.addStack(InGenCatalog.Category.GENETICS, () -> {
                com.ingen.ingengenes.lab.GeneAnimal animal = com.ingen.ingengenes.lab.GeneAnimal.byId(gene.donor);
                AnimalDonor donor = AnimalDonor.byEntity(gene.donor);
                ItemStack stack = new ItemStack(animal != null ? GENE_FRAGMENT.get() : ANIMAL_GENES.get());
                if (animal != null) stack.set(GENE_FRAGMENT_DATA.get(), com.ingen.ingengenes.lab.GeneFragmentData.of(animal, 100).at(gene.code));
                else if (donor != null) stack.set(ANIMAL_GENE_DATA.get(), new AnimalGeneData(donor.entityId, 100, donor.strand(), gene.code));
                return stack;
            });
        }

        InGenCatalog.add(InGenCatalog.Category.STORAGE, DNA_FRIDGE_ITEM);
        InGenCatalog.add(InGenCatalog.Category.STORAGE, SAMPLE_ARCHIVE_ITEM);
    }

    private LabRegistries() {}

    public static void registerBlocks() {
        BLOCKS.register();
    }

    public static void registerItems() {
        ITEMS.register();
    }

    public static void registerRest() {
        BLOCK_ENTITIES.register();
        MENUS.register();
        LOOT_FUNCTIONS.register();
    }

    public static MenuType<LabMachineMenu> menuFor(LabMachine kind) {
        return switch (kind) {
            case CLEANING_TABLE -> CLEANING_TABLE_MENU.get();
            case GRINDER -> GRINDER_MENU.get();
            case AMBER_CUTTER -> AMBER_CUTTER_MENU.get();
            case EXTRACTOR -> EXTRACTOR_MENU.get();
            case CENTRIFUGE -> CENTRIFUGE_MENU.get();
            case SEQUENCER -> SEQUENCER_MENU.get();
            case EMBRYO_CALCIFIER -> CALCIFIER_MENU.get();
            case GENE_SPLICER -> SPLICER_MENU.get();
            case DNA_PURIFIER -> PURIFIER_MENU.get();
            case CATALOG_TABLE -> CATALOG_TABLE_MENU.get();
            default -> GeneLabRegistries.menuFor(kind); // 2.0.20
        };
    }

    public static Item fossilItem(SourceType type) {
        return switch (type) {
            case TOOTH -> FOSSIL_TOOTH.get();
            case FOOTPRINT -> FOSSIL_FOOTPRINT.get();
            case EGG -> FOSSIL_EGG.get();
            case EGGSHELL -> FOSSIL_EGGSHELL.get();
            case COPROLITE -> COPROLITE.get();
            case SKIN_FEATHER -> FOSSIL_SKIN.get();
            default -> FOSSIL_BONE.get();
        };
    }

    /** 2.0.13: item a catalogued fossil of {@code part} becomes (Fossil Skull, Fossil Claw, Fossil Tooth...). */
    public static Item partItem(BodyPart part) {
        return switch (part) {
            case SKULL -> FOSSIL_SKULL.get();
            case JAW -> FOSSIL_JAW.get();
            case TOOTH -> FOSSIL_TOOTH.get();
            case SPINE -> FOSSIL_SPINE.get();
            case RIBCAGE -> FOSSIL_RIBCAGE.get();
            case PELVIS -> FOSSIL_PELVIS.get();
            case TAIL -> FOSSIL_TAIL.get();
            case FORELIMB -> FOSSIL_FORELIMB.get();
            case HINDLIMB -> FOSSIL_HINDLIMB.get();
            case CLAW -> FOSSIL_CLAW.get();
            case SKIN_FEATHER -> FOSSIL_SKIN.get();
            case EGG -> FOSSIL_EGG.get();
            case BLOOD -> AMBER_SAMPLE.get();
        };
    }

    private static RegistrySupplier<Item> partFossil(String id, BodyPart part) {
        return ITEMS.register(id, () -> new SampleItem(new Item.Properties(), SourceType.BONE, false, part));
    }

    private static LabStorageBlockEntity newFridge(BlockPos pos, BlockState state) {
        return new LabStorageBlockEntity(FRIDGE_BE.get(), pos, state, 3, FRIDGE_STORABLE, "block.ingen_genes.dna_fridge",
                FRIDGE_MENU);
    }

    private static LabStorageBlockEntity newArchive(BlockPos pos, BlockState state) {
        return new LabStorageBlockEntity(ARCHIVE_BE.get(), pos, state, 6, ARCHIVE_STORABLE, "block.ingen_genes.sample_archive",
                ARCHIVE_MENU);
    }

    private static RegistrySupplier<Item> fossil(String id, SourceType source) {
        return ITEMS.register(id, () -> new SampleItem(new Item.Properties(), source, false));
    }

    private static RegistrySupplier<Item> stage(String id, int stack) {
        return ITEMS.register(id, () -> new SampleItem(new Item.Properties().stacksTo(stack), null, false));
    }

    private static RegistrySupplier<Block> machine(String id, Block copy, Supplier<? extends BlockEntityType<?>> type,
                                                   BiFunction<BlockPos, BlockState, BlockEntity> factory,
                                                   BlockEntityTicker<BlockEntity> ticker) {
        return BLOCKS.register(id, () -> new LabMachineBlock(BlockBehaviour.Properties.ofFullCopy(copy), id,
                type, factory, ticker));
    }

    private static RegistrySupplier<Item> blockItem(String id, RegistrySupplier<Block> block) {
        return ITEMS.register(id, () -> new DescribedBlockItem(block.get(), new Item.Properties()));
    }

    private static RegistrySupplier<MenuType<LabMachineMenu>> machineMenu(LabMachine kind) {
        return MENUS.register(kind.id, () -> new MenuType<>((id, inv) -> new LabMachineMenu(kind, id, inv), FeatureFlags.VANILLA_SET));
    }

    private static TagKey<Item> tag(String path) {
        return TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, path));
    }
}
