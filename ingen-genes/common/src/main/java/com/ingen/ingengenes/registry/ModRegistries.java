package com.ingen.ingengenes.registry;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.block.DnaExtractorBlock;
import com.ingen.ingengenes.block.entity.DnaExtractorBlockEntity;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.lab.GeneAnimal;
import com.ingen.ingengenes.block.RegionalOreBlock;
import com.ingen.ingengenes.genetics.DinoEggData;
import com.ingen.ingengenes.genetics.DinoVariant;
import com.ingen.ingengenes.genetics.DnaGenome;
import com.ingen.ingengenes.item.DinoEggItem;
import com.ingen.ingengenes.item.FieldGuideItem;
import com.ingen.ingengenes.item.SampleItem;
import com.ingen.ingengenes.lab.SourceType;
import dev.architectury.core.item.ArchitecturySpawnEggItem;
import dev.architectury.registry.CreativeTabRegistry;
import dev.architectury.registry.registries.DeferredRegister;
import dev.architectury.registry.registries.RegistrySupplier;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;

public final class ModRegistries {
    public static final DeferredRegister<Block> BLOCKS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.BLOCK);
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.ITEM);
    public static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES = DeferredRegister.create(InGenGenes.MOD_ID, Registries.BLOCK_ENTITY_TYPE);
    public static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(InGenGenes.MOD_ID, Registries.ENTITY_TYPE);
    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.CREATIVE_MODE_TAB);

    public static final DeferredRegister<net.minecraft.world.effect.MobEffect> EFFECTS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.MOB_EFFECT);

    /** Wound of a slicing bite (new dinosaurs with slashes()). */
    public static final RegistrySupplier<net.minecraft.world.effect.MobEffect> BLEEDING = EFFECTS.register("bleeding",
            com.ingen.ingengenes.effect.BleedingEffect::new);

    /** Venom that puts to sleep (new dinosaurs with envenoms()). */
    public static final RegistrySupplier<net.minecraft.world.effect.MobEffect> DROWSE = EFFECTS.register("drowse",
            com.ingen.ingengenes.effect.DrowseEffect::new);

    // Blocks & Ores
    public static final RegistrySupplier<Block> DNA_EXTRACTOR = BLOCKS.register("dna_extractor",
            () -> new DnaExtractorBlock(BlockBehaviour.Properties.ofFullCopy(Blocks.IRON_BLOCK).noOcclusion()));
    public static final RegistrySupplier<Block> AMBER_ORE = BLOCKS.register("amber_ore",
            () -> new RegionalOreBlock(BlockBehaviour.Properties.ofFullCopy(Blocks.DEEPSLATE_GOLD_ORE)));
    public static final RegistrySupplier<Block> FOSSIL_ORE = BLOCKS.register("fossil_ore",
            () -> new RegionalOreBlock(BlockBehaviour.Properties.ofFullCopy(Blocks.STONE).strength(2.5f)));

    // BlockItems & Genetics Items
    public static final RegistrySupplier<Item> DNA_EXTRACTOR_ITEM = ITEMS.register("dna_extractor",
            () -> new com.ingen.ingengenes.item.DescribedBlockItem(DNA_EXTRACTOR.get(), new Item.Properties()));
    public static final RegistrySupplier<Item> AMBER_ORE_ITEM = ITEMS.register("amber_ore",
            () -> new BlockItem(AMBER_ORE.get(), new Item.Properties()));
    public static final RegistrySupplier<Item> FOSSIL_ORE_ITEM = ITEMS.register("fossil_ore",
            () -> new BlockItem(FOSSIL_ORE.get(), new Item.Properties()));

    public static final RegistrySupplier<Item> MOSQUITO_AMBER = ITEMS.register("mosquito_amber",
            () -> new SampleItem(new Item.Properties(), SourceType.AMBER_MOSQUITO, true));
    public static final RegistrySupplier<Item> REGIONAL_FOSSIL = ITEMS.register("regional_fossil",
            () -> new SampleItem(new Item.Properties(), SourceType.ROCK, true));
    public static final RegistrySupplier<Item> DNA_VIAL = ITEMS.register("dna_vial",
            () -> new Item(new Item.Properties().stacksTo(1)));
    public static final RegistrySupplier<Item> DONOR_SYRINGE = ITEMS.register("donor_syringe",
            () -> new com.ingen.ingengenes.item.DonorSyringeItem(new Item.Properties().stacksTo(16)));
    public static final RegistrySupplier<Item> FIELD_GUIDEBOOK = ITEMS.register("ingen_field_guide",
            () -> new FieldGuideItem(new Item.Properties().stacksTo(1)));
    /** 2.0.72: shows how a dinosaur is doing and what it needs. */
    public static final RegistrySupplier<Item> DINO_TABLET = ITEMS.register("dino_tablet",
            () -> new com.ingen.ingengenes.tablet.DinoTabletItem(new Item.Properties().stacksTo(1)));

    // BlockEntities
    public static final RegistrySupplier<BlockEntityType<DnaExtractorBlockEntity>> DNA_EXTRACTOR_BE =
            BLOCK_ENTITIES.register("dna_extractor",
                    () -> BlockEntityType.Builder.of(DnaExtractorBlockEntity::new, DNA_EXTRACTOR.get()).build(null));

    // Entities (BaseDinoEntity); sizes in DinoSpecies
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> VELOCIRAPTOR = registerDino("velociraptor");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> DEINONYCHUS = registerDino("deinonychus");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> GALLIMIMUS = registerDino("gallimimus");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> DILOPHOSAURUS = registerDino("dilophosaurus");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> TYRANNOSAURUS = registerDino("tyrannosaurus");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> SPINOSAURUS = registerDino("spinosaurus");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> TRICERATOPS = registerDino("triceratops");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> BRACHIOSAURUS = registerDino("brachiosaurus");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> STEGOSAURUS = registerDino("stegosaurus");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> ANKYLOSAURUS = registerDino("ankylosaurus");
    // 2.0.11 species
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> CARNOTAURUS = registerDino("carnotaurus");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> PARASAUROLOPHUS = registerDino("parasaurolophus");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> PACHYCEPHALOSAURUS = registerDino("pachycephalosaurus");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> COMPSOGNATHUS = registerDino("compsognathus");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> MICRORAPTOR = registerDino("microraptor");
    // 2.0.19 species
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> ALLOSAURUS = registerDino("allosaurus");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> BARYONYX = registerDino("baryonyx");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> OVIRAPTOR = registerDino("oviraptor");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> IGUANODON = registerDino("iguanodon");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> DIPLODOCUS = registerDino("diplodocus");
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> DIMORPHODON = registerDino("dimorphodon");
    /** 2.0.19: the 2.0.19 dinosaurs, for the loaders (attributes + renderers). */
    public static final java.util.List<RegistrySupplier<EntityType<BaseDinoEntity>>> DINOS_2_0_19 =
            java.util.List.of(ALLOSAURUS, BARYONYX, OVIRAPTOR, IGUANODON, DIPLODOCUS, DIMORPHODON);

    // 2.0.19: living gene-donor animals (one entity type per GeneAnimal, same order)
    public static final java.util.Map<GeneAnimal, RegistrySupplier<EntityType<GeneAnimalEntity>>> GENE_ANIMALS = new java.util.LinkedHashMap<>();
    static {
        for (GeneAnimal animal : GeneAnimal.values()) {
            GENE_ANIMALS.put(animal, ENTITIES.register(animal.id,
                    () -> EntityType.Builder.<GeneAnimalEntity>of(GeneAnimalEntity::new, animal.aquatic() ? MobCategory.WATER_CREATURE : MobCategory.CREATURE)
                            .sized(animal.width, animal.height)
                            .eyeHeight(animal.height * 0.85F)
                            .clientTrackingRange(8)
                            .build(ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, animal.id).toString())));
        }
    }

    /** 2.0.60: a full InGen creature (genome, needs, behaviour) that flies; see DinoFlyGoal. */
    public static final RegistrySupplier<EntityType<BaseDinoEntity>> PTERANODON = registerDino("pteranodon");

    /** The 100 new dinosaurs (NewDinos), by species id; the loaders give them attributes and renderers. */
    public static final java.util.Map<String, RegistrySupplier<EntityType<BaseDinoEntity>>> NEW_DINOS = new java.util.LinkedHashMap<>();
    static {
        for (NewDinos.NewDino d : NewDinos.all()) NEW_DINOS.put(d.id, registerDino(d.id));
    }

    // Spawn eggs (one per species) -------------------------------------------------------------
    public static final RegistrySupplier<Item> VELOCIRAPTOR_EGG = egg("velociraptor", VELOCIRAPTOR, 0x544638, 0xB05428);
    public static final RegistrySupplier<Item> DEINONYCHUS_EGG = egg("deinonychus", DEINONYCHUS, 0x5C382C, 0xDA7028);
    public static final RegistrySupplier<Item> DILOPHOSAURUS_EGG = egg("dilophosaurus", DILOPHOSAURUS, 0x486C54, 0xE86234);
    public static final RegistrySupplier<Item> GALLIMIMUS_EGG = egg("gallimimus", GALLIMIMUS, 0x967854, 0xC45A52);
    public static final RegistrySupplier<Item> TYRANNOSAURUS_EGG = egg("tyrannosaurus", TYRANNOSAURUS, 0x565C3C, 0x964A32);
    public static final RegistrySupplier<Item> SPINOSAURUS_EGG = egg("spinosaurus", SPINOSAURUS, 0x2E5E68, 0xC4543A);
    public static final RegistrySupplier<Item> TRICERATOPS_EGG = egg("triceratops", TRICERATOPS, 0x76685C, 0xAA4E3A);
    public static final RegistrySupplier<Item> BRACHIOSAURUS_EGG = egg("brachiosaurus", BRACHIOSAURUS, 0x68746E, 0xBAB08C);
    public static final RegistrySupplier<Item> STEGOSAURUS_EGG = egg("stegosaurus", STEGOSAURUS, 0x705A3E, 0xDA7C2C);
    public static final RegistrySupplier<Item> ANKYLOSAURUS_EGG = egg("ankylosaurus", ANKYLOSAURUS, 0x625446, 0xD6C8A8);
    public static final RegistrySupplier<Item> PTERANODON_EGG = egg("pteranodon", PTERANODON, 0x968066, 0xCA4032);
    public static final RegistrySupplier<Item> CARNOTAURUS_EGG = egg("carnotaurus", CARNOTAURUS, 0x784838, 0xC43C28);
    public static final RegistrySupplier<Item> PARASAUROLOPHUS_EGG = egg("parasaurolophus", PARASAUROLOPHUS, 0x606844, 0xC87832);
    public static final RegistrySupplier<Item> PACHYCEPHALOSAURUS_EGG = egg("pachycephalosaurus", PACHYCEPHALOSAURUS, 0x7C644A, 0xE2D6BA);
    public static final RegistrySupplier<Item> COMPSOGNATHUS_EGG = egg("compsognathus", COMPSOGNATHUS, 0x706846, 0xAA783C);
    public static final RegistrySupplier<Item> MICRORAPTOR_EGG = egg("microraptor", MICRORAPTOR, 0x1E202C, 0x466EAA);
    public static final RegistrySupplier<Item> ALLOSAURUS_EGG = egg("allosaurus", ALLOSAURUS, 0x6E543E, 0xBE462E);
    public static final RegistrySupplier<Item> BARYONYX_EGG = egg("baryonyx", BARYONYX, 0x486058, 0xC86E3C);
    public static final RegistrySupplier<Item> OVIRAPTOR_EGG = egg("oviraptor", OVIRAPTOR, 0x604C3E, 0x4678AA);
    public static final RegistrySupplier<Item> IGUANODON_EGG = egg("iguanodon", IGUANODON, 0x626C4C, 0xB6783C);
    public static final RegistrySupplier<Item> DIPLODOCUS_EGG = egg("diplodocus", DIPLODOCUS, 0x6C6860, 0xAA8C64);
    public static final RegistrySupplier<Item> DIMORPHODON_EGG = egg("dimorphodon", DIMORPHODON, 0x3C3834, 0xD2AA28);
    // 2.0.19: gene-donor animals
    public static final RegistrySupplier<Item> OSTRICH_EGG = egg("ostrich", GENE_ANIMALS.get(GeneAnimal.OSTRICH), 0x282422, 0xECE8E2);
    public static final RegistrySupplier<Item> CROCODILE_EGG = egg("crocodile", GENE_ANIMALS.get(GeneAnimal.CROCODILE), 0x46502E, 0xCEC696);
    public static final RegistrySupplier<Item> KOMODO_DRAGON_EGG = egg("komodo_dragon", GENE_ANIMALS.get(GeneAnimal.KOMODO_DRAGON), 0x605646, 0xC8963C);
    public static final RegistrySupplier<Item> GIANT_TORTOISE_EGG = egg("giant_tortoise", GENE_ANIMALS.get(GeneAnimal.GIANT_TORTOISE), 0x4E463A, 0xAA9E80);
    public static final RegistrySupplier<Item> OWL_EGG = egg("owl", GENE_ANIMALS.get(GeneAnimal.OWL), 0x785C3E, 0xECAA28);
    public static final RegistrySupplier<Item> GECKO_EGG = egg("gecko", GENE_ANIMALS.get(GeneAnimal.GECKO), 0x6E82A0, 0xE6783C);
    public static final RegistrySupplier<Item> ELEPHANT_EGG = egg("elephant", GENE_ANIMALS.get(GeneAnimal.ELEPHANT), 0x7C7771, 0xB87C50);
    public static final RegistrySupplier<Item> GIRAFFE_EGG = egg("giraffe", GENE_ANIMALS.get(GeneAnimal.GIRAFFE), 0xE6CFA2, 0x8A4420);
    public static final RegistrySupplier<Item> RHINOCEROS_EGG = egg("rhinoceros", GENE_ANIMALS.get(GeneAnimal.RHINOCEROS), 0x8F887E, 0x4C463F);
    public static final RegistrySupplier<Item> CHEETAH_EGG = egg("cheetah", GENE_ANIMALS.get(GeneAnimal.CHEETAH), 0xDDB070, 0x2A201C);
    public static final RegistrySupplier<Item> MEERKAT_EGG = egg("meerkat", GENE_ANIMALS.get(GeneAnimal.MEERKAT), 0xB99A74, 0x2E2623);
    public static final RegistrySupplier<Item> HONEY_BADGER_EGG = egg("honey_badger", GENE_ANIMALS.get(GeneAnimal.HONEY_BADGER), 0xD8D4C8, 0x201C1C);
    public static final RegistrySupplier<Item> SPITTING_COBRA_EGG = egg("spitting_cobra", GENE_ANIMALS.get(GeneAnimal.SPITTING_COBRA), 0xC8A488, 0x1C1818);
    public static final RegistrySupplier<Item> RATTLESNAKE_EGG = egg("rattlesnake", GENE_ANIMALS.get(GeneAnimal.RATTLESNAKE), 0xA8957A, 0x4A3828);
    public static final RegistrySupplier<Item> CHAMELEON_EGG = egg("chameleon", GENE_ANIMALS.get(GeneAnimal.CHAMELEON), 0x4FB38A, 0xC8472E);
    public static final RegistrySupplier<Item> KANGAROO_EGG = egg("kangaroo", GENE_ANIMALS.get(GeneAnimal.KANGAROO), 0xA8572F, 0xD9C7AE);
    public static final RegistrySupplier<Item> PANGOLIN_EGG = egg("pangolin", GENE_ANIMALS.get(GeneAnimal.PANGOLIN), 0x7A6242, 0xCDB98C);
    public static final RegistrySupplier<Item> BROWN_BEAR_EGG = egg("brown_bear", GENE_ANIMALS.get(GeneAnimal.BROWN_BEAR), 0x7A5636, 0x33241B);
    public static final RegistrySupplier<Item> BEAVER_EGG = egg("beaver", GENE_ANIMALS.get(GeneAnimal.BEAVER), 0x6B4327, 0x241C1A);
    public static final RegistrySupplier<Item> SKUNK_EGG = egg("skunk", GENE_ANIMALS.get(GeneAnimal.SKUNK), 0x1B1819, 0xECE8E0);
    public static final RegistrySupplier<Item> PORCUPINE_EGG = egg("porcupine", GENE_ANIMALS.get(GeneAnimal.PORCUPINE), 0x2A211C, 0xEDE6D4);
    public static final RegistrySupplier<Item> GOLDEN_EAGLE_EGG = egg("golden_eagle", GENE_ANIMALS.get(GeneAnimal.GOLDEN_EAGLE), 0x3A2719, 0xC98F45);
    public static final RegistrySupplier<Item> CROW_EGG = egg("crow", GENE_ANIMALS.get(GeneAnimal.CROW), 0x17171C, 0x5A6078);
    public static final RegistrySupplier<Item> BLACK_VULTURE_EGG = egg("black_vulture", GENE_ANIMALS.get(GeneAnimal.BLACK_VULTURE), 0x1B1B1E, 0x8A8780);
    public static final RegistrySupplier<Item> PIGEON_EGG = egg("pigeon", GENE_ANIMALS.get(GeneAnimal.PIGEON), 0x7C8898, 0x3F7A62);
    public static final RegistrySupplier<Item> ROBIN_EGG = egg("robin", GENE_ANIMALS.get(GeneAnimal.ROBIN), 0x6E6448, 0xE8742A);
    public static final RegistrySupplier<Item> HUMMINGBIRD_EGG = egg("hummingbird", GENE_ANIMALS.get(GeneAnimal.HUMMINGBIRD), 0x1F8A4C, 0xC81E3C);
    public static final RegistrySupplier<Item> GLIDER_EGG = egg("glider", GENE_ANIMALS.get(GeneAnimal.GLIDER), 0x8E949C, 0x2A2624);
    public static final RegistrySupplier<Item> STAR_NOSED_MOLE_EGG = egg("star_nosed_mole", GENE_ANIMALS.get(GeneAnimal.STAR_NOSED_MOLE), 0x2A2422, 0xE58A94);
    public static final RegistrySupplier<Item> DUCK_EGG = egg("duck", GENE_ANIMALS.get(GeneAnimal.DUCK), 0x1E6B45, 0xC9B23C);
    public static final RegistrySupplier<Item> CARDINAL_EGG = egg("cardinal", GENE_ANIMALS.get(GeneAnimal.CARDINAL), 0xC21F1F, 0x1A1212);
    public static final RegistrySupplier<Item> PRAIRIE_VOLE_EGG = egg("prairie_vole", GENE_ANIMALS.get(GeneAnimal.PRAIRIE_VOLE), 0x7A6248, 0xD8B880);
    public static final RegistrySupplier<Item> NAKED_MOLE_RAT_EGG = egg("naked_mole_rat", GENE_ANIMALS.get(GeneAnimal.NAKED_MOLE_RAT), 0xE8B4A4, 0xB87468);
    public static final RegistrySupplier<Item> BASILISK_EGG = egg("basilisk", GENE_ANIMALS.get(GeneAnimal.BASILISK), 0x3FA046, 0x9FD8D0);
    public static final RegistrySupplier<Item> PYTHON_EGG = egg("python", GENE_ANIMALS.get(GeneAnimal.PYTHON), 0xB08A3C, 0x2A241C);
    public static final RegistrySupplier<Item> DART_FROG_EGG = egg("dart_frog", GENE_ANIMALS.get(GeneAnimal.DART_FROG), 0x2A62D8, 0x0C1024);
    public static final RegistrySupplier<Item> GLASS_FROG_EGG = egg("glass_frog", GENE_ANIMALS.get(GeneAnimal.GLASS_FROG), 0x9BD44A, 0xF2E45C);
    public static final RegistrySupplier<Item> PENGUIN_EGG = egg("penguin", GENE_ANIMALS.get(GeneAnimal.PENGUIN), 0x1B1D26, 0xF0EFEA);
    public static final RegistrySupplier<Item> PLATYPUS_EGG = egg("platypus", GENE_ANIMALS.get(GeneAnimal.PLATYPUS), 0x5A3B28, 0x4A5566);
    public static final RegistrySupplier<Item> OCTOPUS_EGG = egg("octopus", GENE_ANIMALS.get(GeneAnimal.OCTOPUS), 0x9A5A38, 0xE2C9A6);
    public static final RegistrySupplier<Item> SHARK_EGG = egg("shark", GENE_ANIMALS.get(GeneAnimal.SHARK), 0x59636E, 0xEDEEEA);
    public static final RegistrySupplier<Item> ELECTRIC_EEL_EGG = egg("electric_eel", GENE_ANIMALS.get(GeneAnimal.ELECTRIC_EEL), 0x3E3A33, 0xD9792F);
    public static final RegistrySupplier<Item> ZEBRAFISH_EGG = egg("zebrafish", GENE_ANIMALS.get(GeneAnimal.ZEBRAFISH), 0x2B3E78, 0xE8D48A);
    public static final RegistrySupplier<Item> CAVEFISH_EGG = egg("cavefish", GENE_ANIMALS.get(GeneAnimal.CAVEFISH), 0xF0C8BE, 0xD8786E);
    public static final RegistrySupplier<Item> MANTIS_SHRIMP_EGG = egg("mantis_shrimp", GENE_ANIMALS.get(GeneAnimal.MANTIS_SHRIMP), 0x2E8A62, 0xE8602C);
    public static final RegistrySupplier<Item> SEA_SLUG_EGG = egg("sea_slug", GENE_ANIMALS.get(GeneAnimal.SEA_SLUG), 0x2E9A3C, 0xBFE08A);
    public static final RegistrySupplier<Item> CRYSTAL_JELLY_EGG = egg("crystal_jelly", GENE_ANIMALS.get(GeneAnimal.CRYSTAL_JELLY), 0xDCEEF4, 0x5CF09A);
    public static final RegistrySupplier<Item> IMMORTAL_JELLY_EGG = egg("immortal_jelly", GENE_ANIMALS.get(GeneAnimal.IMMORTAL_JELLY), 0xDDE9EE, 0xD8301E);

    // Creative tab catalog ----------------------------------------------------------------------
    static {
        InGenCatalog.add(InGenCatalog.Category.ORES, AMBER_ORE_ITEM);
        InGenCatalog.add(InGenCatalog.Category.ORES, FOSSIL_ORE_ITEM);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, REGIONAL_FOSSIL);
        InGenCatalog.add(InGenCatalog.Category.FOSSILS, MOSQUITO_AMBER);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, DNA_VIAL);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, DONOR_SYRINGE);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, FIELD_GUIDEBOOK);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, DINO_TABLET);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, VELOCIRAPTOR_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, DEINONYCHUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, DILOPHOSAURUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, GALLIMIMUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, TYRANNOSAURUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, SPINOSAURUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, TRICERATOPS_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, BRACHIOSAURUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, STEGOSAURUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, ANKYLOSAURUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, PTERANODON_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, CARNOTAURUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, PARASAUROLOPHUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, PACHYCEPHALOSAURUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, COMPSOGNATHUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, MICRORAPTOR_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, ALLOSAURUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, BARYONYX_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, OVIRAPTOR_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, IGUANODON_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, DIPLODOCUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.DINOSAURS, DIMORPHODON_EGG);
        for (NewDinos.NewDino d : NewDinos.all()) {
            InGenCatalog.add(InGenCatalog.Category.DINOSAURS, egg(d.id, NEW_DINOS.get(d.id), d.eggColor, d.eggSpots));
        }
        InGenCatalog.add(InGenCatalog.Category.GENETICS, OSTRICH_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, CROCODILE_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, KOMODO_DRAGON_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, GIANT_TORTOISE_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, OWL_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, GECKO_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, ELEPHANT_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, GIRAFFE_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, RHINOCEROS_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, CHEETAH_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, MEERKAT_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, HONEY_BADGER_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, SPITTING_COBRA_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, RATTLESNAKE_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, CHAMELEON_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, KANGAROO_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, PANGOLIN_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, BROWN_BEAR_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, BEAVER_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, SKUNK_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, PORCUPINE_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, GOLDEN_EAGLE_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, CROW_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, BLACK_VULTURE_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, PIGEON_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, CARDINAL_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, ROBIN_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, HUMMINGBIRD_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, DUCK_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, GLIDER_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, STAR_NOSED_MOLE_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, PRAIRIE_VOLE_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, NAKED_MOLE_RAT_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, BASILISK_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, PYTHON_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, DART_FROG_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, GLASS_FROG_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, PENGUIN_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, PLATYPUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, OCTOPUS_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, SHARK_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, ELECTRIC_EEL_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, ZEBRAFISH_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, CAVEFISH_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, MANTIS_SHRIMP_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, SEA_SLUG_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, CRYSTAL_JELLY_EGG);
        InGenCatalog.add(InGenCatalog.Category.GENETICS, IMMORTAL_JELLY_EGG);
        // 2.0.12: one fertile lab egg per species (wild genome of the forest race), for creative testing
        for (DinoSpecies spec : DinoSpecies.all()) {
            InGenCatalog.addStack(InGenCatalog.Category.DINOSAURS, () -> DinoEggItem.create(new DinoEggData(spec.id(),
                    DnaGenome.createDefault(DinoVariant.FOREST_130001, new java.util.Random(spec.id().hashCode())).getSequence(),
                    "", "", "", "", 0, "", 0)));
        }
    }

    public static final RegistrySupplier<CreativeModeTab> INGEN_TAB = TABS.register("ingen_tab",
            () -> CreativeTabRegistry.create(builder -> builder
                    .title(Component.translatable("itemGroup.ingen_genes.main"))
                    .icon(() -> new ItemStack(MOSQUITO_AMBER.get()))
                    .displayItems((parameters, output) -> InGenCatalog.fill(output))));

    // 2.0.10: one sub-tab per category, next to the main tab (which keeps showing everything)
    public static final RegistrySupplier<CreativeModeTab> TAB_MACHINES = categoryTab("machines",
            () -> new ItemStack(LabRegistries.CLEANING_TABLE_ITEM.get()), InGenCatalog.Category.MACHINES);
    public static final RegistrySupplier<CreativeModeTab> TAB_FOSSILS = categoryTab("fossils",
            () -> new ItemStack(LabRegistries.FOSSIL_BONE.get()), InGenCatalog.Category.ORES, InGenCatalog.Category.FOSSILS);
    public static final RegistrySupplier<CreativeModeTab> TAB_GENETICS = categoryTab("genetics",
            () -> new ItemStack(LabRegistries.DNA_SAMPLE.get()), InGenCatalog.Category.GENETICS);
    public static final RegistrySupplier<CreativeModeTab> TAB_STORAGE = categoryTab("storage",
            () -> new ItemStack(LabRegistries.DNA_FRIDGE_ITEM.get()), InGenCatalog.Category.STORAGE);
    public static final RegistrySupplier<CreativeModeTab> TAB_DINOSAURS = categoryTab("dinosaurs",
            () -> new ItemStack(VELOCIRAPTOR_EGG.get()), InGenCatalog.Category.DINOSAURS);

    private static RegistrySupplier<CreativeModeTab> categoryTab(String id, java.util.function.Supplier<ItemStack> icon,
                                                                 InGenCatalog.Category... categories) {
        return TABS.register("ingen_tab_" + id, () -> CreativeTabRegistry.create(builder -> builder
                .title(Component.translatable("itemGroup.ingen_genes." + id))
                .icon(icon)
                .displayItems((parameters, output) -> InGenCatalog.fill(output, categories))));
    }

    private static RegistrySupplier<Item> egg(String species, RegistrySupplier<? extends EntityType<? extends Mob>> type,
                                              int background, int highlight) {
        RegistrySupplier<Item> supplier = ITEMS.register(species + "_spawn_egg",
                () -> new ArchitecturySpawnEggItem(type, background, highlight, new Item.Properties()));
        return supplier;
    }

    /** 2.0.12: hitbox and eye height come from the real adult size (DinoSpecies, 1 block = 1 m). */
    private static RegistrySupplier<EntityType<BaseDinoEntity>> registerDino(String name) {
        DinoSpecies spec = DinoSpecies.get(name);
        return ENTITIES.register(name,
                () -> EntityType.Builder.<BaseDinoEntity>of((type, level) -> new BaseDinoEntity(type, level, name), MobCategory.CREATURE)
                        .sized(spec.width(), spec.height())
                        .eyeHeight(spec.eyeHeight())
                        .build(ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, name).toString()));
    }

    public static void registerAll() {
        LabRegistries.COMPONENTS.register();
        IncubationRegistries.registerComponents();
        ModSounds.SOUNDS.register();
        BLOCKS.register();
        LabRegistries.registerBlocks();
        GeneLabRegistries.registerBlocks(); // 2.0.20
        IncubationRegistries.registerBlocks();
        com.ingen.ingengenes.toy.ToyRegistries.registerBlocks(); // 2.0.23
        com.ingen.ingengenes.nest.NestRegistries.registerBlocks();
        com.ingen.ingengenes.track.TrackRegistries.registerBlocks();
        EFFECTS.register();
        ENTITIES.register();
        com.ingen.ingengenes.toy.ToyRegistries.registerEntities();
        com.ingen.ingengenes.entity.FallingTree.ENTITIES.register();
        ITEMS.register();
        LabRegistries.registerItems();
        GeneLabRegistries.registerItems();
        IncubationRegistries.registerItems();
        com.ingen.ingengenes.toy.ToyRegistries.registerItems();
        com.ingen.ingengenes.nest.NestRegistries.registerItems();
        BLOCK_ENTITIES.register();
        LabRegistries.registerRest();
        GeneLabRegistries.registerRest();
        IncubationRegistries.registerRest();
        com.ingen.ingengenes.toy.ToyRegistries.registerRest();
        com.ingen.ingengenes.nest.NestRegistries.registerRest();
        TABS.register();
        registerGeneAnimalSpawns();
        com.ingen.ingengenes.entity.PigeonFlocks.init();
        com.ingen.ingengenes.entity.ai.living.LivingGleanGoal.init();
    }

    /**
     * 2.0.19: natural spawns of the gene-donor animals (Fabric biome API through Architectury; on NeoForge see
     * GeneAnimalSpawns there) and their placement rule (on solid ground, in daylight).
     */
    private static void registerGeneAnimalSpawns() {
        for (GeneAnimal animal : GeneAnimal.values()) {
            RegistrySupplier<EntityType<GeneAnimalEntity>> type = GENE_ANIMALS.get(animal);
            dev.architectury.registry.level.entity.SpawnPlacementsRegistry.register(type,
                    animal.aquatic() ? net.minecraft.world.entity.SpawnPlacementTypes.IN_WATER : net.minecraft.world.entity.SpawnPlacementTypes.ON_GROUND,
                    net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                    GeneAnimalEntity::checkSpawnRules);
            if (dev.architectury.platform.Platform.isNeoForge()) continue;
            dev.architectury.registry.level.biome.BiomeModifications.addProperties(
                    ctx -> animal.biomes.stream().anyMatch(ctx::hasTag),
                    (ctx, props) -> props.getSpawnProperties().addSpawn(animal.aquatic() ? MobCategory.WATER_CREATURE : MobCategory.CREATURE,
                            new net.minecraft.world.level.biome.MobSpawnSettings.SpawnerData(type.get(),
                                    animal.spawnWeight, animal.spawnMin, animal.spawnMax)));
        }
    }
}
