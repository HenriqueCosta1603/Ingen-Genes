package com.ingen.ingengenes.registry;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.block.LabMachineBlock;
import com.ingen.ingengenes.block.entity.CloningTankBlockEntity;
import com.ingen.ingengenes.block.entity.GeneticWorkbenchBlockEntity;
import com.ingen.ingengenes.block.entity.GenomeAnalyzerBlockEntity;
import com.ingen.ingengenes.block.entity.HybridComposerBlockEntity;
import com.ingen.ingengenes.block.entity.LabMachineBlockEntity;
import com.ingen.ingengenes.block.entity.LabStorageBlockEntity;
import com.ingen.ingengenes.block.entity.MutationChamberBlockEntity;
import com.ingen.ingengenes.block.entity.NucleotideSynthesizerBlockEntity;
import com.ingen.ingengenes.block.entity.RaceGeneratorBlockEntity;
import com.ingen.ingengenes.item.ClonedEggItem;
import com.ingen.ingengenes.item.DescribedBlockItem;
import com.ingen.ingengenes.item.DescribedItem;
import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.menu.LabMachineMenu;
import com.ingen.ingengenes.menu.LabStorageMenu;
import dev.architectury.registry.registries.DeferredRegister;
import dev.architectury.registry.registries.RegistrySupplier;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;

import java.util.function.BiFunction;
import java.util.function.Supplier;

/**
 * 2.0.20: genetic engineering machines (Genetic Workbench, Nucleotide Synthesizer, Cloning Tank, Hybrid Composer,
 * Mutation Chamber, Genome Analyzer, Race Generator, Gene Bank) and their items (nucleotide flasks, empty egg,
 * radiation catalyst, cloned egg). They all work on the same 72-letter DNA sample of the 2.0.10+ lab chain.
 */
public final class GeneLabRegistries {
    public static final DeferredRegister<Block> BLOCKS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.BLOCK);
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.ITEM);
    public static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES =
            DeferredRegister.create(InGenGenes.MOD_ID, Registries.BLOCK_ENTITY_TYPE);
    public static final DeferredRegister<MenuType<?>> MENUS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.MENU);

    public static final TagKey<Item> GENE_BANK_STORABLE = TagKey.create(Registries.ITEM,
            ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "gene_bank_storable"));

    private static final BlockEntityTicker<BlockEntity> MACHINE_TICKER =
            (level, pos, state, be) -> LabMachineBlockEntity.serverTick(level, pos, state, (LabMachineBlockEntity) be);

    // Items -----------------------------------------------------------------------------------------
    public static final RegistrySupplier<Item> NUCLEOTIDE_A = item("nucleotide_adenine", 64, Rarity.COMMON);
    public static final RegistrySupplier<Item> NUCLEOTIDE_C = item("nucleotide_cytosine", 64, Rarity.COMMON);
    public static final RegistrySupplier<Item> NUCLEOTIDE_G = item("nucleotide_guanine", 64, Rarity.COMMON);
    public static final RegistrySupplier<Item> NUCLEOTIDE_T = item("nucleotide_thymine", 64, Rarity.COMMON);
    public static final RegistrySupplier<Item> EMPTY_EGG = item("empty_egg", 16, Rarity.COMMON);
    public static final RegistrySupplier<Item> RADIATION_CATALYST = item("radiation_catalyst", 16, Rarity.UNCOMMON);
    public static final RegistrySupplier<Item> CLONED_EGG = ITEMS.register("cloned_egg",
            () -> new ClonedEggItem(new Item.Properties().stacksTo(1).rarity(Rarity.RARE)));

    // Block entities (registered by id; the blocks below are looked up lazily) ----------------------
    public static final RegistrySupplier<BlockEntityType<GeneticWorkbenchBlockEntity>> WORKBENCH_BE =
            BLOCK_ENTITIES.register("genetic_workbench", () -> BlockEntityType.Builder.of(GeneticWorkbenchBlockEntity::new,
                    GeneLabRegistries.WORKBENCH.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<NucleotideSynthesizerBlockEntity>> SYNTHESIZER_BE =
            BLOCK_ENTITIES.register("nucleotide_synthesizer", () -> BlockEntityType.Builder.of(NucleotideSynthesizerBlockEntity::new,
                    GeneLabRegistries.SYNTHESIZER.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<CloningTankBlockEntity>> CLONING_TANK_BE =
            BLOCK_ENTITIES.register("cloning_tank", () -> BlockEntityType.Builder.of(CloningTankBlockEntity::new,
                    GeneLabRegistries.CLONING_TANK.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<HybridComposerBlockEntity>> COMPOSER_BE =
            BLOCK_ENTITIES.register("hybrid_composer", () -> BlockEntityType.Builder.of(HybridComposerBlockEntity::new,
                    GeneLabRegistries.COMPOSER.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<MutationChamberBlockEntity>> MUTATION_BE =
            BLOCK_ENTITIES.register("mutation_chamber", () -> BlockEntityType.Builder.of(MutationChamberBlockEntity::new,
                    GeneLabRegistries.MUTATION_CHAMBER.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<GenomeAnalyzerBlockEntity>> ANALYZER_BE =
            BLOCK_ENTITIES.register("genome_analyzer", () -> BlockEntityType.Builder.of(GenomeAnalyzerBlockEntity::new,
                    GeneLabRegistries.ANALYZER.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<RaceGeneratorBlockEntity>> RACE_BE =
            BLOCK_ENTITIES.register("race_generator", () -> BlockEntityType.Builder.of(RaceGeneratorBlockEntity::new,
                    GeneLabRegistries.RACE_GENERATOR.get()).build(null));
    public static final RegistrySupplier<BlockEntityType<LabStorageBlockEntity>> GENE_BANK_BE =
            BLOCK_ENTITIES.register("gene_bank", () -> BlockEntityType.Builder.of(GeneLabRegistries::newGeneBank,
                    GeneLabRegistries.GENE_BANK.get()).build(null));

    // Blocks ----------------------------------------------------------------------------------------
    public static final RegistrySupplier<Block> WORKBENCH = machine("genetic_workbench", Blocks.IRON_BLOCK,
            () -> WORKBENCH_BE.get(), GeneticWorkbenchBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> SYNTHESIZER = machine("nucleotide_synthesizer", Blocks.IRON_BLOCK,
            () -> SYNTHESIZER_BE.get(), NucleotideSynthesizerBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> CLONING_TANK = machine("cloning_tank", Blocks.IRON_BLOCK,
            () -> CLONING_TANK_BE.get(), CloningTankBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> COMPOSER = machine("hybrid_composer", Blocks.IRON_BLOCK,
            () -> COMPOSER_BE.get(), HybridComposerBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> MUTATION_CHAMBER = machine("mutation_chamber", Blocks.IRON_BLOCK,
            () -> MUTATION_BE.get(), MutationChamberBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> ANALYZER = machine("genome_analyzer", Blocks.IRON_BLOCK,
            () -> ANALYZER_BE.get(), GenomeAnalyzerBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> RACE_GENERATOR = machine("race_generator", Blocks.IRON_BLOCK,
            () -> RACE_BE.get(), RaceGeneratorBlockEntity::new, MACHINE_TICKER);
    public static final RegistrySupplier<Block> GENE_BANK = machine("gene_bank", Blocks.IRON_BLOCK,
            () -> GENE_BANK_BE.get(), GeneLabRegistries::newGeneBank, null);

    public static final RegistrySupplier<Item> WORKBENCH_ITEM = blockItem("genetic_workbench", WORKBENCH);
    public static final RegistrySupplier<Item> SYNTHESIZER_ITEM = blockItem("nucleotide_synthesizer", SYNTHESIZER);
    public static final RegistrySupplier<Item> CLONING_TANK_ITEM = blockItem("cloning_tank", CLONING_TANK);
    public static final RegistrySupplier<Item> COMPOSER_ITEM = blockItem("hybrid_composer", COMPOSER);
    public static final RegistrySupplier<Item> MUTATION_CHAMBER_ITEM = blockItem("mutation_chamber", MUTATION_CHAMBER);
    public static final RegistrySupplier<Item> ANALYZER_ITEM = blockItem("genome_analyzer", ANALYZER);
    public static final RegistrySupplier<Item> RACE_GENERATOR_ITEM = blockItem("race_generator", RACE_GENERATOR);
    public static final RegistrySupplier<Item> GENE_BANK_ITEM = blockItem("gene_bank", GENE_BANK);

    // Menus -----------------------------------------------------------------------------------------
    public static final RegistrySupplier<MenuType<LabMachineMenu>> WORKBENCH_MENU = machineMenu(LabMachine.GENETIC_WORKBENCH);
    public static final RegistrySupplier<MenuType<LabMachineMenu>> SYNTHESIZER_MENU = machineMenu(LabMachine.NUCLEOTIDE_SYNTHESIZER);
    public static final RegistrySupplier<MenuType<LabMachineMenu>> CLONING_TANK_MENU = machineMenu(LabMachine.CLONING_TANK);
    public static final RegistrySupplier<MenuType<LabMachineMenu>> COMPOSER_MENU = machineMenu(LabMachine.HYBRID_COMPOSER);
    public static final RegistrySupplier<MenuType<LabMachineMenu>> MUTATION_MENU = machineMenu(LabMachine.MUTATION_CHAMBER);
    public static final RegistrySupplier<MenuType<LabMachineMenu>> ANALYZER_MENU = machineMenu(LabMachine.GENOME_ANALYZER);
    public static final RegistrySupplier<MenuType<LabMachineMenu>> RACE_MENU = machineMenu(LabMachine.RACE_GENERATOR);
    public static final RegistrySupplier<MenuType<LabStorageMenu>> GENE_BANK_MENU = MENUS.register("gene_bank",
            () -> new MenuType<>((id, inv) -> new LabStorageMenu(GeneLabRegistries.GENE_BANK_MENU.get(), id, inv, 6,
                    GENE_BANK_STORABLE), FeatureFlags.VANILLA_SET));

    static {
        // creative tab, in the order of the chain: analyse -> edit / combine / mutate -> clone
        InGenCatalog.add(InGenCatalog.Category.MACHINES, ANALYZER_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, SYNTHESIZER_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, WORKBENCH_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, RACE_GENERATOR_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, COMPOSER_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, MUTATION_CHAMBER_ITEM);
        InGenCatalog.add(InGenCatalog.Category.MACHINES, CLONING_TANK_ITEM);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, NUCLEOTIDE_A);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, NUCLEOTIDE_C);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, NUCLEOTIDE_G);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, NUCLEOTIDE_T);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, EMPTY_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, RADIATION_CATALYST);
        InGenCatalog.add(InGenCatalog.Category.STORAGE, GENE_BANK_ITEM);
    }

    private GeneLabRegistries() {}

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

    /** Flask item of a base letter. */
    public static Item flask(char base) {
        return switch (base) {
            case 'A' -> NUCLEOTIDE_A.get();
            case 'C' -> NUCLEOTIDE_C.get();
            case 'G' -> NUCLEOTIDE_G.get();
            default -> NUCLEOTIDE_T.get();
        };
    }

    public static MenuType<LabMachineMenu> menuFor(LabMachine kind) {
        return switch (kind) {
            case GENETIC_WORKBENCH -> WORKBENCH_MENU.get();
            case NUCLEOTIDE_SYNTHESIZER -> SYNTHESIZER_MENU.get();
            case CLONING_TANK -> CLONING_TANK_MENU.get();
            case HYBRID_COMPOSER -> COMPOSER_MENU.get();
            case MUTATION_CHAMBER -> MUTATION_MENU.get();
            case GENOME_ANALYZER -> ANALYZER_MENU.get();
            case RACE_GENERATOR -> RACE_MENU.get();
            default -> throw new IllegalArgumentException("Not a genetic machine: " + kind);
        };
    }

    private static LabStorageBlockEntity newGeneBank(BlockPos pos, BlockState state) {
        return new LabStorageBlockEntity(GENE_BANK_BE.get(), pos, state, 6, GENE_BANK_STORABLE, "block.ingen_genes.gene_bank",
                GENE_BANK_MENU);
    }

    private static RegistrySupplier<Item> item(String id, int stack, Rarity rarity) {
        return ITEMS.register(id, () -> new DescribedItem(new Item.Properties().stacksTo(stack).rarity(rarity)));
    }

    private static RegistrySupplier<Block> machine(String id, Block copy, Supplier<? extends BlockEntityType<?>> type,
                                                   BiFunction<BlockPos, BlockState, BlockEntity> factory,
                                                   BlockEntityTicker<BlockEntity> ticker) {
        return BLOCKS.register(id, () -> new LabMachineBlock(BlockBehaviour.Properties.ofFullCopy(copy).lightLevel(s -> 3), id,
                type, factory, ticker));
    }

    private static RegistrySupplier<Item> blockItem(String id, RegistrySupplier<Block> block) {
        return ITEMS.register(id, () -> new DescribedBlockItem(block.get(), new Item.Properties()));
    }

    private static RegistrySupplier<MenuType<LabMachineMenu>> machineMenu(LabMachine kind) {
        return MENUS.register(kind.id, () -> new MenuType<>((id, inv) -> new LabMachineMenu(kind, id, inv), FeatureFlags.VANILLA_SET));
    }
}
