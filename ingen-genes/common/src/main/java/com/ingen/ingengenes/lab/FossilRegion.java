package com.ingen.ingengenes.lab;

import com.ingen.ingengenes.genetics.DinoVariant;
import net.minecraft.core.Holder;
import net.minecraft.tags.BiomeTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biomes;

import java.util.List;

/**
 * Where a fossil or piece of amber was found. Each region stands for a real fossil formation:
 * it decides which species can show up, how well the material was preserved (quality) and how old it is.
 * <p>
 * {@link #raceCodon} is the value written into the race codon of gene 130. The three entity races keep
 * their bands ({@code <18} forest, {@code 18..29} desert, {@code >=30} arctic, see DnaGenome.readVariant),
 * so swamp and badlands only shift a few letters inside the forest/desert bands.
 */
public enum FossilRegion {
    // id, race codon (M1), 2.0.25 marker codon (M2), signature (M3), entity race, quality min/max, age min/max (Ma), species
    FOREST("forest", 12, 6, "GAT", DinoVariant.FOREST_130001, 45, 70, 145, 195,
            List.of("brachiosaurus", "stegosaurus", "dilophosaurus", "compsognathus", "allosaurus", "iguanodon", "diplodocus")),
    SWAMP("swamp", 15, 9, "CTA", DinoVariant.FOREST_130001, 25, 55, 95, 125,
            List.of("deinonychus", "spinosaurus", "microraptor", "baryonyx", "iguanodon", "dimorphodon")),
    DESERT("desert", 24, 21, "TAC", DinoVariant.DESERT_130002, 60, 85, 71, 95,
            List.of("velociraptor", "gallimimus", "spinosaurus", "carnotaurus", "oviraptor")),
    BADLANDS("badlands", 27, 26, "AGT", DinoVariant.DESERT_130002, 55, 80, 66, 86,
            List.of("tyrannosaurus", "triceratops", "ankylosaurus", "pteranodon", "parasaurolophus", "pachycephalosaurus",
                    "allosaurus", "diplodocus")),
    TUNDRA("tundra", 36, 44, "CCG", DinoVariant.ARCTIC_130003, 70, 95, 66, 72,
            List.of("tyrannosaurus", "gallimimus", "triceratops"));

    public final String id;
    public final int raceCodon;
    /** 2.0.25: centre of the second race marker (M2, codon 3 of gene 130), inside the same race band. */
    public final int markerCodon;
    /** 3 regional letters of the region signature (M3, codon 4 of gene 130). Any two differ in 2+ letters. */
    public final String signature;
    public final DinoVariant variant;
    public final int qualityMin;
    public final int qualityMax;
    public final int ageMin;
    public final int ageMax;
    public final List<String> species;

    FossilRegion(String id, int raceCodon, int markerCodon, String signature, DinoVariant variant, int qualityMin, int qualityMax,
                 int ageMin, int ageMax, List<String> species) {
        this.id = id;
        this.raceCodon = raceCodon;
        this.markerCodon = markerCodon;
        this.signature = signature;
        this.variant = variant;
        this.qualityMin = qualityMin;
        this.qualityMax = qualityMax;
        this.ageMin = ageMin;
        this.ageMax = ageMax;
        this.species = species;
    }

    public String translationKey() {
        return "region.ingen_genes." + id;
    }

    public String formationKey() {
        return "region.ingen_genes." + id + ".formation";
    }

    public int rollQuality(RandomSource random) {
        return qualityMin + random.nextInt(qualityMax - qualityMin + 1);
    }

    public int rollAge(RandomSource random) {
        return ageMin + random.nextInt(ageMax - ageMin + 1);
    }

    public String rollSpecies(RandomSource random) {
        List<String> all = FossilCatalog.speciesIn(this); // 2.0.13: plus species a datapack added to this region
        return all.get(random.nextInt(all.size()));
    }

    /**
     * 2.0.11: like {@link #rollSpecies(RandomSource)}, but a species whose best-known fossil is this kind of
     * material is three times as likely (see {@link SpeciesDna}). The 2.0.10 species have no signature, so for
     * them the odds are the same as before.
     */
    public String rollSpecies(RandomSource random, SourceType source) {
        List<String> all = FossilCatalog.speciesIn(this);
        int total = 0;
        for (String s : all) total += SpeciesDna.weight(s, source);
        int roll = random.nextInt(Math.max(1, total));
        for (String s : all) {
            roll -= SpeciesDna.weight(s, source);
            if (roll < 0) return s;
        }
        return rollSpecies(random);
    }

    public static FossilRegion byId(String id) {
        for (FossilRegion r : values()) {
            if (r.id.equals(id)) return r;
        }
        return FOREST;
    }

    public static FossilRegion fromBiome(Holder<Biome> biome) {
        if (biome.is(BiomeTags.IS_BADLANDS)) return BADLANDS;
        if (biome.is(Biomes.SWAMP) || biome.is(Biomes.MANGROVE_SWAMP)) return SWAMP;
        if (biome.is(Biomes.DESERT) || biome.is(BiomeTags.HAS_DESERT_PYRAMID) || biome.is(BiomeTags.IS_SAVANNA)) return DESERT;
        if (biome.is(BiomeTags.IS_TAIGA) || biome.value().getBaseTemperature() < 0.25f) return TUNDRA;
        return FOREST;
    }
}
