package com.ingen.ingengenes.lab;

import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.genetics.DnaGenome;
import org.jetbrains.annotations.Nullable;

/**
 * 2.0.12: living animals whose DNA can fill the gaps of a dinosaur strand (like the frog DNA in the film, but each
 * animal fits some dinosaurs better than others). Birds are living theropods, so they match theropods best;
 * reptiles (turtle) are closer to the big herbivores; amphibians and mammals are far relatives.
 *
 * <ul>
 *   <li>{@link #compat(DinoSpecies.Clade)}: chance (0-100) that a filled letter is faithful. The rest become
 *       foreign letters, which turn into mutations when the egg is made.</li>
 *   <li>{@link #fillRate}: share of the open gaps one sample fills (times the sample's purity).</li>
 *   <li>{@link #gene}: the gene this animal is known for; its DNA pushes that gene up when it fills it.</li>
 * </ul>
 */
public enum AnimalDonor {
    //            entity                    sample     class      theropod ornith sauropod ptero fill  gene                       colour
    CHICKEN("minecraft:chicken", "feather", "bird", 90, 55, 50, 60, 0.90F, DnaGenome.GENE_SKIN, 0xF2F0EA),
    PARROT("minecraft:parrot", "feather", "bird", 85, 50, 45, 65, 0.85F, DnaGenome.GENE_SKIN, 0x3FC24A),
    TURTLE("minecraft:turtle", "blood", "reptile", 60, 80, 85, 55, 0.80F, DnaGenome.GENE_REGENERATION, 0x4C9A5A),
    FROG("minecraft:frog", "skin", "amphibian", 45, 55, 55, 45, 0.70F, DnaGenome.GENE_SPEED_RACE, 0xC9853A),
    AXOLOTL("minecraft:axolotl", "skin", "amphibian", 40, 50, 50, 40, 0.70F, DnaGenome.GENE_REGENERATION, 0xF2A6C8),
    COW("minecraft:cow", "blood", "mammal", 30, 40, 45, 30, 0.60F, DnaGenome.GENE_SIZE, 0x6E4A30),
    PIG("minecraft:pig", "blood", "mammal", 30, 40, 40, 30, 0.60F, DnaGenome.GENE_SIZE, 0xF0A0A0),
    SHEEP("minecraft:sheep", "wool", "mammal", 30, 40, 40, 30, 0.60F, DnaGenome.GENE_SKIN, 0xE8E8E8),
    GOAT("minecraft:goat", "hair", "mammal", 30, 40, 35, 30, 0.60F, DnaGenome.GENE_AGGRESSION, 0xD8D0C0),
    HORSE("minecraft:horse", "hair", "mammal", 35, 35, 40, 30, 0.60F, DnaGenome.GENE_SPEED_RACE, 0x8A5A32),
    RABBIT("minecraft:rabbit", "fur", "mammal", 30, 35, 30, 30, 0.55F, DnaGenome.GENE_SPEED_RACE, 0xB89A78),
    WOLF("minecraft:wolf", "blood", "mammal", 35, 30, 30, 30, 0.60F, DnaGenome.GENE_AGGRESSION, 0x9A9A9A),
    FOX("minecraft:fox", "fur", "mammal", 35, 30, 30, 30, 0.55F, DnaGenome.GENE_NIGHT_VISION, 0xE0782A),
    CAT("minecraft:cat", "fur", "mammal", 30, 30, 30, 30, 0.55F, DnaGenome.GENE_NIGHT_VISION, 0x6A6A6A),
    OCELOT("minecraft:ocelot", "fur", "mammal", 30, 30, 30, 30, 0.55F, DnaGenome.GENE_NIGHT_VISION, 0xE2C060);

    public final String entityId;
    /** What the syringe takes: feather, blood, skin, wool, hair or fur (lang key sample_kind.ingen_genes.*). */
    public final String sampleKind;
    /** bird, reptile, amphibian or mammal (lang key animal_class.ingen_genes.*). */
    public final String animalClass;
    private final int theropod;
    private final int ornithischian;
    private final int sauropod;
    private final int pterosaur;
    public final float fillRate;
    public final int gene;
    public final int color;

    AnimalDonor(String entityId, String sampleKind, String animalClass, int theropod, int ornithischian, int sauropod,
                int pterosaur, float fillRate, int gene, int color) {
        this.entityId = entityId;
        this.sampleKind = sampleKind;
        this.animalClass = animalClass;
        this.theropod = theropod;
        this.ornithischian = ornithischian;
        this.sauropod = sauropod;
        this.pterosaur = pterosaur;
        this.fillRate = fillRate;
        this.gene = gene;
        this.color = color;
    }

    public int compat(DinoSpecies.Clade clade) {
        return switch (clade) {
            case THEROPOD -> theropod;
            case ORNITHISCHIAN -> ornithischian;
            case SAUROPOD -> sauropod;
            case PTEROSAUR -> pterosaur;
        };
    }

    /** Translation key of the animal (vanilla entity name). */
    public String nameKey() {
        return "entity." + entityId.replace(':', '.');
    }

    @Nullable
    public static AnimalDonor byEntity(String entityId) {
        for (AnimalDonor d : values()) {
            if (d.entityId.equals(entityId)) return d;
        }
        return null;
    }

    /**
     * The animal's own 72-letter strand, the same for every sample of the species (so a chicken is always a chicken),
     * with its signature gene written high.
     */
    public String strand() {
        java.util.Random rng = new java.util.Random(entityId.hashCode() * 31L + 1234L);
        StringBuilder sb = new StringBuilder(DnaGenome.createDefault(com.ingen.ingengenes.genetics.DinoVariant.FOREST_130001, rng).getSequence());
        int locus = switch (gene) {
            case DnaGenome.GENE_SIZE -> 0;
            case DnaGenome.GENE_AGGRESSION -> 1;
            case DnaGenome.GENE_SKIN -> 2;
            case DnaGenome.GENE_SPEED_RACE -> 3;
            case DnaGenome.GENE_NIGHT_VISION -> 4;
            default -> 5;
        };
        sb.replace(locus * DnaGenome.LOCUS_LENGTH, locus * DnaGenome.LOCUS_LENGTH + 3, DnaGenome.encodeCodon(58 + rng.nextInt(6)));
        return sb.toString();
    }
}
