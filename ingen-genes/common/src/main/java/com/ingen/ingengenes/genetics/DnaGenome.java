package com.ingen.ingengenes.genetics;

import java.util.Locale;
import java.util.Random;

/**
 * Core 72-nucleotide DNA genome divided into 6 loci of 12 nucleotides (4 codons each).
 * Gene IDs: 100 (Size), 110 (Aggression), 120 (Skin/Feathers), 130 (Speed/Race), 140 (Night Vision), 150 (Regeneration).
 */
public final class DnaGenome {
    public static final int LOCUS_COUNT = 6;
    public static final int LOCUS_LENGTH = 12;
    public static final int TOTAL_LENGTH = LOCUS_COUNT * LOCUS_LENGTH; // 72 nucleotides

    public static final int GENE_SIZE = 100;
    public static final int GENE_AGGRESSION = 110;
    public static final int GENE_SKIN = 120;
    public static final int GENE_SPEED_RACE = 130;
    public static final int GENE_NIGHT_VISION = 140;
    public static final int GENE_REGENERATION = 150;

    private static final char[] BASES = {'A', 'C', 'G', 'T'};

    private final String sequence;

    public DnaGenome(String sequence) {
        String clean = sequence == null ? "" : sequence.toUpperCase(Locale.ROOT).replaceAll("[^ACGT]", "");
        if (clean.length() != TOTAL_LENGTH) {
            throw new IllegalArgumentException("DNA string must contain exactly 72 A/C/G/T nucleotides");
        }
        this.sequence = clean;
    }

    public String getSequence() {
        return sequence;
    }

    public int readLocusValue(int geneId) {
        int index = locusIndexFor(geneId);
        String codon = sequence.substring(index * LOCUS_LENGTH, index * LOCUS_LENGTH + 3);
        int raw = decodeCodon(codon); // 0..63
        return Math.max(5, Math.min(100, Math.round((raw / 63.0f) * 100.0f)));
    }

    /** 2.0.25: race read from the three race markers of gene 130 (see RaceMarkers). */
    public DinoVariant readVariant() {
        return RaceMarkers.read(sequence).race();
    }

    public DnaGenome withNumericCode(String numericCode) {
        String digits = numericCode.replaceAll("\\D", "");
        if (digits.length() < 6) return this;
        int geneId = Integer.parseInt(digits.substring(0, 3));
        int locusIdx = locusIndexFor(geneId);
        StringBuilder sb = new StringBuilder(sequence);

        if (geneId == GENE_SPEED_RACE && (digits.equals("130001") || digits.equals("130002") || digits.equals("130003"))) {
            DinoVariant v = digits.equals("130001") ? DinoVariant.FOREST_130001
                    : digits.equals("130002") ? DinoVariant.DESERT_130002 : DinoVariant.ARCTIC_130003;
            return new DnaGenome(RaceMarkers.write(sb.toString(), RaceMarkers.home(v))); // 2.0.25: whole race block
        }

        String primary = "" + BASES[(digits.charAt(3) - '0') % 4]
                + BASES[(digits.charAt(4) - '0') % 4]
                + BASES[(digits.charAt(5) - '0') % 4];
        sb.replace(locusIdx * LOCUS_LENGTH, locusIdx * LOCUS_LENGTH + 3, primary);
        return new DnaGenome(sb.toString());
    }

    public static DnaGenome createDefault(DinoVariant variant, Random random) {
        StringBuilder sb = new StringBuilder(TOTAL_LENGTH);
        com.ingen.ingengenes.lab.FossilRegion home = RaceMarkers.home(variant);
        for (int i = 0; i < LOCUS_COUNT; i++) {
            for (int c = 0; c < 4; c++) {
                if (i == 3 && c == 1) {
                    sb.append(encodeCodon(home.raceCodon));
                } else if (i == 3 && c >= 2) {
                    // 2.0.25: M2 / M3 race markers; the random draw is still made so every other letter of a
                    // seeded genome (species reference strands, default eggs) stays exactly as before
                    random.nextInt(32);
                    sb.append(c == 2 ? encodeCodon(home.markerCodon) : home.signature);
                } else {
                    sb.append(encodeCodon(16 + random.nextInt(32)));
                }
            }
        }
        return new DnaGenome(sb.toString());
    }

    private static int locusIndexFor(int geneId) {
        return switch (geneId) {
            case GENE_SIZE -> 0;
            case GENE_AGGRESSION -> 1;
            case GENE_SKIN -> 2;
            case GENE_SPEED_RACE -> 3;
            case GENE_NIGHT_VISION -> 4;
            case GENE_REGENERATION -> 5;
            default -> throw new IllegalArgumentException("Unknown gene ID: " + geneId);
        };
    }

    public static String encodeCodon(int value) {
        int clamped = Math.max(0, Math.min(63, value));
        return "" + BASES[(clamped / 16) % 4] + BASES[(clamped / 4) % 4] + BASES[clamped % 4];
    }

    public static int decodeCodon(String codon) {
        return baseDigit(codon.charAt(0)) * 16 + baseDigit(codon.charAt(1)) * 4 + baseDigit(codon.charAt(2));
    }

    private static int baseDigit(char base) {
        return switch (base) {
            case 'A' -> 0;
            case 'C' -> 1;
            case 'G' -> 2;
            case 'T' -> 3;
            default -> 0;
        };
    }
}
