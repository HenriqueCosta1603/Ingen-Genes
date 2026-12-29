package com.ingen.ingengenes.genetics;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;

/**
 * 2.0.12: data component of a dinosaur egg. Saved with the item and synced to clients (tooltip, incubator GUI).
 * The sex is not stored: like in crocodiles and turtles it is decided by the incubation temperature.
 *
 * @param species   entity id ("velociraptor")
 * @param genome    72 letters A/C/G/T (always complete: lab gaps are filled before the egg is made)
 * @param mother    who laid it: a dinosaur name, or "" for an egg made in the lab
 * @param father    the father's name, or ""
 * @param motherDna the mother's genome ("" if unknown), shown in the guide next to the child's
 * @param fatherDna the father's genome ("" if unknown)
 * @param mutations number of letters that changed by mutation (or were guessed when gaps were filled)
 * @param mutation  rare visible mutation id ({@link DinoMutation#id}), "" for none
 * @param generation 0 for a lab egg, parents' highest generation + 1 for a bred egg
 * @param stress    2.0.21: genetic stress 0-100 ({@link GeneticStress}); 0 for eggs made before 2.0.21
 * @param markers   2.0.25: 1 = the genome has real race markers M2 / M3 (see RaceMarkers); 0 = an egg made before
 *                  2.0.25, whose genome is upgraded when read (race from marker M1, as it was read then)
 * @param extras    2.0.75: genes of living animals, "201,306" ({@link ExtraGenes})
 */
public record DinoEggData(String species, String genome, String mother, String father, String motherDna,
                          String fatherDna, int mutations, String mutation, int generation, int stress, int markers, String extras) {

    /** 2.0.25 shape (no extra genes yet). */
    public DinoEggData(String species, String genome, String mother, String father, String motherDna,
                       String fatherDna, int mutations, String mutation, int generation, int stress, int markers) {
        this(species, genome, mother, father, motherDna, fatherDna, mutations, mutation, generation, stress, markers, "");
    }

    /** 2.0.21-2.0.24 shape (no race-marker version yet); new eggs are made with real markers. */
    public DinoEggData(String species, String genome, String mother, String father, String motherDna,
                       String fatherDna, int mutations, String mutation, int generation, int stress) {
        this(species, genome, mother, father, motherDna, fatherDna, mutations, mutation, generation, stress, 1);
    }

    /** 2.0.12-2.0.20 shape (no genetic stress yet). */
    public DinoEggData(String species, String genome, String mother, String father, String motherDna,
                       String fatherDna, int mutations, String mutation, int generation) {
        this(species, genome, mother, father, motherDna, fatherDna, mutations, mutation, generation, 0);
    }

    public static final Codec<DinoEggData> CODEC = RecordCodecBuilder.create(i -> i.group(
            Codec.STRING.optionalFieldOf("species", "velociraptor").forGetter(DinoEggData::species),
            Codec.STRING.optionalFieldOf("genome", "").forGetter(DinoEggData::genome),
            Codec.STRING.optionalFieldOf("mother", "").forGetter(DinoEggData::mother),
            Codec.STRING.optionalFieldOf("father", "").forGetter(DinoEggData::father),
            Codec.STRING.optionalFieldOf("mother_dna", "").forGetter(DinoEggData::motherDna),
            Codec.STRING.optionalFieldOf("father_dna", "").forGetter(DinoEggData::fatherDna),
            Codec.INT.optionalFieldOf("mutations", 0).forGetter(DinoEggData::mutations),
            Codec.STRING.optionalFieldOf("mutation", "").forGetter(DinoEggData::mutation),
            Codec.INT.optionalFieldOf("generation", 0).forGetter(DinoEggData::generation),
            Codec.INT.optionalFieldOf("stress", 0).forGetter(DinoEggData::stress),
            Codec.INT.optionalFieldOf("markers", 0).forGetter(DinoEggData::markers),
            Codec.STRING.optionalFieldOf("extras", "").forGetter(DinoEggData::extras)
    ).apply(i, DinoEggData::new));

    public static final StreamCodec<ByteBuf, DinoEggData> STREAM_CODEC = ByteBufCodecs.fromCodec(CODEC);

    public DinoEggData withStress(int value) {
        return new DinoEggData(species, genome, mother, father, motherDna, fatherDna, mutations, mutation, generation,
                GeneticStress.clamp(value), markers, extras);
    }

    public DinoEggData withMutation(DinoMutation value) {
        return new DinoEggData(species, genome, mother, father, motherDna, fatherDna, mutations, value.id, generation, stress, markers, extras);
    }

    public DinoEggData withExtras(String value) {
        return new DinoEggData(species, genome, mother, father, motherDna, fatherDna, mutations, mutation, generation, stress, markers, value);
    }

    /** 2.0.75: laid by a female that never met a male (ExtraGene.VIRGIN_BIRTH): only males hatch, as in the Komodo dragon. */
    public boolean fatherless() {
        return !mother.isEmpty() && father.isEmpty();
    }

    public boolean fromLab() {
        return mother.isEmpty() && father.isEmpty();
    }

    /** The genome, or a valid default one if the stored string is broken (never crashes a hatch). */
    public DnaGenome genomeOrDefault() {
        try {
            if (markers == 0) { // 2.0.25: egg from an older version
                return new DnaGenome(RaceMarkers.upgradeLegacy(genome, RaceMarkers.legacyRace(genome)));
            }
            return new DnaGenome(genome);
        } catch (IllegalArgumentException e) {
            return DnaGenome.createDefault(DinoVariant.FOREST_130001, new java.util.Random(species.hashCode()));
        }
    }
}
