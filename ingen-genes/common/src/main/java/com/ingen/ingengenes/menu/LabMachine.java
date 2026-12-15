package com.ingen.ingengenes.menu;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.block.entity.CatalogTableBlockEntity;
import com.ingen.ingengenes.item.SampleItem;
import com.ingen.ingengenes.registry.LabRegistries;
import com.ingen.ingengenes.registry.ModRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * Layout and slot rules of every DNA lab machine. Shared by the block entity (server) and the menu (both sides),
 * so the client predicts the same slot filters the server enforces.
 */
public enum LabMachine {
    CLEANING_TABLE("fossil_cleaning_table", 100, new int[][]{{44, 20}, {26, 50}, {62, 50}}, new int[][]{{116, 34}, {142, 34}}),
    GRINDER("fossil_grinder", 80, new int[][]{{56, 34}}, new int[][]{{116, 34}}),
    AMBER_CUTTER("amber_cutter", 60, new int[][]{{56, 34}}, new int[][]{{116, 24}, {116, 46}}),
    EXTRACTOR("dna_extractor", 120, new int[][]{{56, 24}, {56, 46}}, new int[][]{{116, 34}}),
    CENTRIFUGE("centrifuge", 100, new int[][]{{56, 34}}, new int[][]{{116, 34}}),
    SEQUENCER("dna_sequencer", 160, new int[][]{{56, 34}}, new int[][]{{116, 34}}),
    /** 2.0.12: DNA sample + chicken egg -> fertile dinosaur egg. */
    EMBRYO_CALCIFIER("embryo_calcifier", 200, new int[][]{{56, 24}, {56, 46}}, new int[][]{{116, 34}}),
    /** 2.0.12: dinosaur DNA sample with gaps + animal genes -> sample with the gaps filled. */
    GENE_SPLICER("gene_splicer", 140, new int[][]{{56, 24}, {56, 46}}, new int[][]{{116, 34}}),
    /** 2.0.19: complete DNA sample (no gaps) -> purified sample (no foreign letters, filler back to the species). */
    DNA_PURIFIER("dna_purifier", 180, new int[][]{{56, 34}}, new int[][]{{116, 34}}),
    /** 2.0.13: unidentified fossil + brush/spyglass + paper (+ Field Guide) -> catalogued fossil. */
    CATALOG_TABLE("fossil_catalog_table", 80, new int[][]{{44, 20}, {26, 50}, {62, 50}, {148, 34}}, new int[][]{{116, 34}}),

    // 2.0.20: genetic engineering machines ------------------------------------------------------------
    /** Material (sand, coal, lapis, bone meal...) + empty vial (+ optional fuel, 2x speed) -> 2 nucleotide flasks. */
    NUCLEOTIDE_SYNTHESIZER("nucleotide_synthesizer", 80, new int[][]{{44, 20}, {44, 48}, {8, 48}}, new int[][]{{116, 34}},
            2, false, 166, 80, 34, 0),
    /** Genome editor: complete DNA sample + flasks A, C, G, T -> edited sample. Big GUI with the 72 letters. */
    GENETIC_WORKBENCH("genetic_workbench", 120, new int[][]{{8, 18}, {8, 116}, {26, 116}, {44, 116}, {62, 116}},
            new int[][]{{152, 116}}, -1, false, 222, 124, 117, 10),
    /** Complete DNA + empty egg + one flask of each base + fuel (required) -> cloned spawn egg with that genome. */
    CLONING_TANK("cloning_tank", 1200, new int[][]{{44, 20}, {44, 46}, {26, 72}, {44, 72}, {62, 72}, {80, 72}, {8, 46}},
            new int[][]{{116, 34}}, 6, true, 184, 80, 34, 0),
    /** Two complete DNA samples of compatible species (+ optional fuel) -> hybrid sample. */
    HYBRID_COMPOSER("hybrid_composer", 240, new int[][]{{44, 20}, {44, 48}, {8, 48}}, new int[][]{{116, 34}},
            2, false, 176, 80, 34, 0),
    /** Complete DNA + radiation catalyst (+ optional fuel) -> mutated sample (positive, negative or aberration). */
    MUTATION_CHAMBER("mutation_chamber", 200, new int[][]{{44, 20}, {44, 48}, {8, 48}}, new int[][]{{116, 34}},
            2, false, 186, 80, 34, 0),
    /** Any DNA item (+ Field Guide to record it) -> same item, analysed; the GUI shows the whole genome. */
    GENOME_ANALYZER("genome_analyzer", 100, new int[][]{{8, 20}, {8, 50}}, new int[][]{{8, 110}}, -1, false, 222, 6, 80, 0),
    /** Complete DNA + flasks -> same DNA with another race marker (130001 / 130002 / 130003). */
    RACE_GENERATOR("race_generator", 160, new int[][]{{26, 20}, {26, 52}, {44, 52}, {62, 52}, {80, 52}}, new int[][]{{134, 20}},
            -1, false, 186, 98, 20, 0);

    public static final TagKey<Item> GRINDABLE = tag("grindable_fossils");
    public static final TagKey<Item> AMBER = tag("amber");
    public static final TagKey<Item> DNA_SOURCES = tag("dna_sources");
    /** 2.0.20: what the Nucleotide Synthesizer turns into each base (data driven item tags). */
    public static final TagKey<Item> MAKES_A = tag("nucleotide_source/adenine");
    public static final TagKey<Item> MAKES_C = tag("nucleotide_source/cytosine");
    public static final TagKey<Item> MAKES_G = tag("nucleotide_source/guanine");
    public static final TagKey<Item> MAKES_T = tag("nucleotide_source/thymine");
    /** 2.0.20: everything the Genome Analyzer can read. */
    public static final TagKey<Item> ANALYZABLE = tag("analyzable");
    /** 2.0.20: what the Mutation Chamber accepts as a radiation source. */
    public static final TagKey<Item> RADIATION = tag("radiation_catalysts");

    /** Number of base data slots (progress, time, extra, burn, burn max); machines may add their own after them. */
    public static final int BASE_DATA = 5;

    public final String id;
    public final int time;
    /** {x, y} of each input slot, then of each output slot (inside the GUI). */
    public final int[][] inputs;
    public final int[][] outputs;
    /** 2.0.20: index of the fuel input slot, -1 for none. */
    public final int fuelSlot;
    /** 2.0.20: true = stops without fuel; false = fuel is optional and doubles the speed. */
    public final boolean fuelRequired;
    /** 2.0.20: GUI height (the player inventory sits at the bottom, 82 pixels from the end). */
    public final int height;
    public final int arrowX;
    public final int arrowY;
    /** 2.0.20: extra data slots after {@link #BASE_DATA}. */
    public final int customData;

    LabMachine(String id, int time, int[][] inputs, int[][] outputs) {
        this(id, time, inputs, outputs, -1, false, 166, 80, 34, 0);
    }

    LabMachine(String id, int time, int[][] inputs, int[][] outputs, int fuelSlot, boolean fuelRequired, int height,
               int arrowX, int arrowY, int customData) {
        this.id = id;
        this.time = time;
        this.inputs = inputs;
        this.outputs = outputs;
        this.fuelSlot = fuelSlot;
        this.fuelRequired = fuelRequired;
        this.height = height;
        this.arrowX = arrowX;
        this.arrowY = arrowY;
        this.customData = customData;
    }

    public int dataCount() {
        return BASE_DATA + customData;
    }

    /** Y of the first player inventory row. */
    public int inventoryY() {
        return height - 82;
    }

    public static boolean isFuel(ItemStack stack) {
        return !stack.isEmpty() && dev.architectury.registry.fuel.FuelRegistry.get(stack) > 0;
    }

    /** 2.0.20: base made from {@code stack} by the synthesizer ('A', 'C', 'G', 'T'), or 0. */
    public static char synthesizedBase(ItemStack stack) {
        if (stack.is(MAKES_A)) return 'A';
        if (stack.is(MAKES_C)) return 'C';
        if (stack.is(MAKES_G)) return 'G';
        if (stack.is(MAKES_T)) return 'T';
        return 0;
    }

    /** 2.0.20: slot of the A / C / G / T flask row of this machine, -1 if it has none. */
    public int nucleotideSlot(char base) {
        int first = switch (this) {
            case GENETIC_WORKBENCH, RACE_GENERATOR -> 1;
            case CLONING_TANK -> 2;
            default -> -1;
        };
        if (first < 0) return -1;
        return first + "ACGT".indexOf(base);
    }

    public int slotCount() {
        return inputs.length + outputs.length;
    }

    public boolean isOutput(int slot) {
        return slot >= inputs.length;
    }

    public int[] slotPos(int slot) {
        return isOutput(slot) ? outputs[slot - inputs.length] : inputs[slot];
    }

    /** What may be put into {@code slot} (by players or hoppers). Output slots accept nothing. */
    public boolean accepts(int slot, ItemStack stack) {
        if (isOutput(slot)) return false;
        if (slot == fuelSlot) return isFuel(stack);
        for (char b : new char[]{'A', 'C', 'G', 'T'}) {
            if (slot == nucleotideSlot(b)) return stack.is(com.ingen.ingengenes.registry.GeneLabRegistries.flask(b));
        }
        return switch (this) {
            case NUCLEOTIDE_SYNTHESIZER -> slot == 0 ? synthesizedBase(stack) != 0 : stack.is(LabRegistries.EMPTY_VIAL.get());
            case GENETIC_WORKBENCH, HYBRID_COMPOSER, RACE_GENERATOR -> stack.is(LabRegistries.DNA_SAMPLE.get());
            case CLONING_TANK -> slot == 0 ? stack.is(LabRegistries.DNA_SAMPLE.get())
                    : stack.is(com.ingen.ingengenes.registry.GeneLabRegistries.EMPTY_EGG.get());
            case MUTATION_CHAMBER -> slot == 0 ? stack.is(LabRegistries.DNA_SAMPLE.get()) : stack.is(RADIATION);
            case GENOME_ANALYZER -> slot == 0 ? stack.is(ANALYZABLE) : stack.is(ModRegistries.FIELD_GUIDEBOOK.get());
            case CLEANING_TABLE -> switch (slot) {
                case 0 -> stack.is(ModRegistries.REGIONAL_FOSSIL.get());
                case 1 -> stack.is(Items.BRUSH);
                default -> stack.is(Items.WATER_BUCKET);
            };
            // 2.0.13: only catalogued fossils can be ground (and therefore extracted)
            case GRINDER -> stack.is(GRINDABLE) && SampleItem.isCatalogued(stack);
            case AMBER_CUTTER -> stack.is(AMBER);
            case EXTRACTOR -> slot == 0 ? stack.is(DNA_SOURCES) : stack.is(LabRegistries.EMPTY_VIAL.get());
            case CENTRIFUGE -> stack.is(LabRegistries.CRUDE_DNA.get()) || stack.is(LabRegistries.PURIFIED_DNA.get());
            case SEQUENCER -> stack.is(LabRegistries.PURIFIED_DNA.get()) || stack.is(LabRegistries.ANIMAL_DNA.get());
            case EMBRYO_CALCIFIER -> slot == 0 ? stack.is(LabRegistries.DNA_SAMPLE.get()) : stack.is(Items.EGG);
            // 2.0.13: second slot also takes a DNA sample of the same species (checked when the machine runs)
            // 2.0.19: ... or a Gene Fragment of a gene-donor animal
            case GENE_SPLICER -> slot == 0 ? stack.is(LabRegistries.DNA_SAMPLE.get())
                    : stack.is(LabRegistries.ANIMAL_GENES.get()) || stack.is(LabRegistries.DNA_SAMPLE.get())
                    || stack.is(LabRegistries.GENE_FRAGMENT.get());
            case DNA_PURIFIER -> stack.is(LabRegistries.DNA_SAMPLE.get());
            case CATALOG_TABLE -> switch (slot) {
                case 0 -> CatalogTableBlockEntity.needsCataloguing(stack);
                case 1 -> stack.is(Items.BRUSH) || stack.is(Items.SPYGLASS);
                case 2 -> stack.is(Items.PAPER);
                default -> stack.is(ModRegistries.FIELD_GUIDEBOOK.get());
            };
        };
    }

    public String slotHintKey(int slot) {
        return "gui.ingen_genes." + id + ".slot" + slot;
    }

    private static TagKey<Item> tag(String path) {
        return TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, path));
    }
}
