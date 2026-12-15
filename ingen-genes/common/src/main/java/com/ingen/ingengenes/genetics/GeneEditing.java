package com.ingen.ingengenes.genetics;

import java.util.Random;
import java.util.function.IntUnaryOperator;

/**
 * 2.0.19: the two gene-editing steps of the lab, as plain string rules (no Minecraft types, so they are easy to test).
 * <ul>
 *   <li>{@link #complete}: a Gene Fragment (12 letters of one locus, from a living gene-donor animal) fills the gaps
 *       ('-') of that locus in a dinosaur strand. The gene codon (first 3 letters) is always taken faithfully; filler
 *       letters fit the dinosaur with the animal's compatibility, otherwise they are foreign (mutations later).
 *       The race marker and the region signature of gene 130 are never taken from the animal: they are rebuilt from
 *       the fossil's region, so the race is kept.</li>
 *   <li>{@link #purify}: a complete strand (no gaps) keeps the gene codon of every locus (the gene values), the race
 *       marker and the region signature; every filler letter goes back to the species' reference strand, which wipes
 *       out the accumulated mutations. The sex is not written in the strand (the incubator temperature decides it), so
 *       purifying never changes it.</li>
 * </ul>
 */
public final class GeneEditing {
    public static final int RACE_LOCUS = 3;
    private static final char[] BASES = {'A', 'C', 'G', 'T'};

    /** Result of a completion: new strand, foreign letters added, letters filled. */
    public record Completion(String strand, int foreign, int filled) {}

    private GeneEditing() {}

    /** True if {@code locus} (0-5) of {@code strand} still has gaps. */
    public static boolean hasGaps(String strand, int locus) {
        String s = GeneticInheritance.normalise(strand);
        int start = locus * DnaGenome.LOCUS_LENGTH;
        return s.substring(start, start + DnaGenome.LOCUS_LENGTH).indexOf('-') >= 0;
    }

    /** True if the position belongs to the race block: markers M1, M2 and M3 (codons 2-4 of gene 130, 2.0.25). */
    public static boolean isRacePosition(int locus, int offset) {
        return locus == RACE_LOCUS && offset >= 3 && offset < 12;
    }

    /**
     * @param strand      72-letter strand with gaps
     * @param locus       locus index 0-5 the fragment belongs to
     * @param fragment    the 12 letters of the fragment
     * @param compat      0-100, how well the animal fits the dinosaur's group
     * @param purity      0-100, purity of the fragment
     * @param raceCodon   value written into the race marker if it is a gap (FossilRegion.raceCodon)
     * @param markerCodon 2.0.25: value written into the second race marker M2 if it is a gap (FossilRegion.markerCodon)
     * @param regionSig   3 letters written into the region signature if it is a gap
     * @param nextInt     random source: nextInt.applyAsInt(bound) returns 0..bound-1
     */
    public static Completion complete(String strand, int locus, String fragment, int compat, int purity, int raceCodon,
                                      int markerCodon, String regionSig, IntUnaryOperator nextInt) {
        StringBuilder sb = new StringBuilder(GeneticInheritance.normalise(strand));
        String frag = GeneticInheritance.normalise(fragment + "-".repeat(DnaGenome.TOTAL_LENGTH)).substring(0, DnaGenome.LOCUS_LENGTH);
        String race = DnaGenome.encodeCodon(raceCodon);
        String marker = DnaGenome.encodeCodon(markerCodon);
        int faithful = Math.max(0, Math.min(100, Math.round(compat * (50 + purity / 2.0F) / 100.0F)));
        int start = locus * DnaGenome.LOCUS_LENGTH;
        int foreign = 0;
        int filled = 0;
        for (int i = 0; i < DnaGenome.LOCUS_LENGTH; i++) {
            if (sb.charAt(start + i) != '-') continue;
            char letter;
            if (locus == RACE_LOCUS && i >= 3 && i < 6) {
                letter = race.charAt(i - 3);
            } else if (locus == RACE_LOCUS && i >= 6 && i < 9) {
                letter = marker.charAt(i - 6);
            } else if (locus == RACE_LOCUS && i >= 9) {
                letter = regionSig.length() >= 3 ? regionSig.charAt(i - 9) : 'A';
            } else {
                letter = frag.charAt(i) != '-' ? frag.charAt(i) : BASES[nextInt.applyAsInt(4)];
                if (i >= 3 && nextInt.applyAsInt(100) >= faithful) {
                    foreign++;
                    if (nextInt.applyAsInt(2) == 0) letter = BASES[nextInt.applyAsInt(4)];
                }
            }
            sb.setCharAt(start + i, letter);
            filled++;
        }
        return new Completion(sb.toString(), foreign, filled);
    }

    /** The species' reference strand (wild forest genome with a seed fixed by the species id). */
    public static String reference(String species) {
        return DnaGenome.createDefault(DinoVariant.FOREST_130001, new Random(species.hashCode())).getSequence();
    }

    /**
     * Purifies a complete strand (no gaps): keeps the gene codon of each locus, the race marker and the region
     * signature, puts every other letter back to {@link #reference(String)}. Returns the strand unchanged if it still
     * has gaps.
     */
    public static String purify(String strand, String species) {
        String s = GeneticInheritance.normalise(strand);
        if (s.indexOf('-') >= 0) return s;
        String ref = reference(species);
        StringBuilder sb = new StringBuilder(s);
        for (int locus = 0; locus < DnaGenome.LOCUS_COUNT; locus++) {
            int start = locus * DnaGenome.LOCUS_LENGTH;
            for (int i = 3; i < DnaGenome.LOCUS_LENGTH; i++) {
                if (!isRacePosition(locus, i)) sb.setCharAt(start + i, ref.charAt(start + i));
            }
        }
        return new DnaGenome(sb.toString()).getSequence();
    }

    /** Letters that differ from the species reference outside the gene codons and the race block (0 = pure). */
    public static int impurity(String strand, String species) {
        String s = GeneticInheritance.normalise(strand);
        String ref = reference(species);
        int n = 0;
        for (int locus = 0; locus < DnaGenome.LOCUS_COUNT; locus++) {
            int start = locus * DnaGenome.LOCUS_LENGTH;
            for (int i = 3; i < DnaGenome.LOCUS_LENGTH; i++) {
                if (!isRacePosition(locus, i) && s.charAt(start + i) != ref.charAt(start + i)) n++;
            }
        }
        return n;
    }
}
