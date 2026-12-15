package com.ingen.ingengenes.genetics;

import com.ingen.ingengenes.lab.FossilRegion;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;

/**
 * 2.0.25: the race is read from three markers at fixed positions of gene 130 (the "race block", letters 40-48 of
 * the 72-letter strand), like real genotyping reads a few known positions (SNPs) instead of the whole genome.
 * <pre>
 *   gene 130:  [speed codon] [M1 race marker] [M2 second marker] [M3 region signature]
 *   letters:    37-39          40-42             43-45              46-48
 * </pre>
 * <ul>
 *   <li><b>M1</b>: value bands, as before 2.0.25: under 18 forest, 18-29 desert, 30+ arctic.</li>
 *   <li><b>M2</b>: same bands. Before 2.0.25 these letters were filler.</li>
 *   <li><b>M3</b>: the 3 letters of a region (FossilRegion.signature), or one letter away from exactly one of them.
 *       It votes for that region's race and also tells where the fossil was found.</li>
 * </ul>
 * Each marker has one vote; the race with 2 or 3 votes wins. If all three differ M1 wins. A marker with a gap ('-')
 * does not vote; nothing voting at all reads as the wild forest race. Lab samples from before 2.0.25 have M1 and M3
 * of the same region, so they keep their race; genomes of dinosaurs and bred eggs from before 2.0.25 had random
 * letters in M2 / M3 and are upgraded once with {@link #upgradeLegacy} (race taken from M1, as it was read then).
 * <p>
 * Each fossil region has its own letters in all three markers (see FossilRegion), so DNA from a swamp fossil and a
 * forest fossil are both forest race but read slightly different letters; the sequencer adds a small jitter on top.
 */
public final class RaceMarkers {
    public static final int LOCUS = 3;
    /** First letter (0-based) of each marker in the 72-letter strand. */
    public static final int M1 = LOCUS * DnaGenome.LOCUS_LENGTH + 3;
    public static final int M2 = LOCUS * DnaGenome.LOCUS_LENGTH + 6;
    public static final int M3 = LOCUS * DnaGenome.LOCUS_LENGTH + 9;
    public static final int WEIGHT_TOTAL = 3;

    private RaceMarkers() {}

    /**
     * @param race      race read from the strand
     * @param votes     votes per race (DinoVariant ordinal), 0-3 in all
     * @param m1        race of each marker, null when it has a gap / does not vote
     * @param signature region whose signature M3 carries, null if none matches
     * @param codons    the 9 letters of the block, '-' for gaps
     */
    public record Reading(DinoVariant race, int[] votes, DinoVariant m1, DinoVariant m2, DinoVariant m3,
                          FossilRegion signature, String codons) {
        public int agreeing() {
            return votes[race.ordinal()];
        }

        /** Markers of more than one race: a cross-bred or edited dinosaur. */
        public boolean mixed() {
            int n = 0;
            for (int v : votes) if (v > 0) n++;
            return n > 1;
        }
    }

    /** True if position {@code pos} (0-71) is part of the race block (M1, M2 or M3). */
    public static boolean inBlock(int pos) {
        return pos >= M1 && pos < M3 + 3;
    }

    /** Race of a marker value (0-63): the bands DnaGenome used before 2.0.25. */
    public static DinoVariant band(int value) {
        if (value >= 30) return DinoVariant.ARCTIC_130003;
        if (value >= 18) return DinoVariant.DESERT_130002;
        return DinoVariant.FOREST_130001;
    }

    /** Region of a race, used when the block has to be (re)written for a race (Race Generator, wild spawns). */
    public static FossilRegion home(DinoVariant variant) {
        return switch (variant) {
            case FOREST_130001 -> FossilRegion.FOREST;
            case DESERT_130002 -> FossilRegion.DESERT;
            case ARCTIC_130003 -> FossilRegion.TUNDRA;
        };
    }

    /** Region whose signature is {@code letters}, or exactly one letter away from it (and from no other). */
    public static FossilRegion signatureRegion(String letters) {
        if (letters == null || letters.length() < 3 || letters.indexOf('-') >= 0) return null;
        FossilRegion best = null;
        int bestDist = 99;
        boolean tie = false;
        for (FossilRegion r : FossilRegion.values()) {
            int d = 0;
            for (int i = 0; i < 3; i++) if (r.signature.charAt(i) != letters.charAt(i)) d++;
            if (d < bestDist) {
                bestDist = d;
                best = r;
                tie = false;
            } else if (d == bestDist) {
                tie = true;
            }
        }
        return bestDist <= 1 && !tie ? best : null;
    }

    private static DinoVariant codonRace(String strand, int start) {
        String codon = strand.substring(start, start + 3);
        return codon.indexOf('-') >= 0 ? null : band(DnaGenome.decodeCodon(codon));
    }

    /** Reads the race block of a strand (72 letters, gaps allowed). */
    public static Reading read(String strand) {
        String s = GeneticInheritance.normalise(strand);
        DinoVariant m1 = codonRace(s, M1);
        DinoVariant m2 = codonRace(s, M2);
        FossilRegion sig = signatureRegion(s.substring(M3, M3 + 3));
        DinoVariant m3 = sig == null ? null : sig.variant;
        int[] votes = new int[DinoVariant.values().length];
        if (m1 != null) votes[m1.ordinal()] += 1;
        if (m2 != null) votes[m2.ordinal()] += 1;
        if (m3 != null) votes[m3.ordinal()] += 1;
        int max = 0;
        for (int v : votes) max = Math.max(max, v);
        DinoVariant race = DinoVariant.FOREST_130001;
        if (max > 0) {
            if (m1 != null && votes[m1.ordinal()] == max) {
                race = m1;
            } else {
                for (DinoVariant v : DinoVariant.values()) { // forest (wild type) first
                    if (votes[v.ordinal()] == max) {
                        race = v;
                        break;
                    }
                }
            }
        }
        return new Reading(race, votes, m1, m2, m3, sig, s.substring(M1, M3 + 3));
    }

    /** Strand with the whole race block written for {@code region} (gaps outside the block are kept). */
    public static String write(String strand, FossilRegion region) {
        StringBuilder sb = new StringBuilder(GeneticInheritance.normalise(strand));
        sb.replace(M1, M1 + 3, DnaGenome.encodeCodon(region.raceCodon));
        sb.replace(M2, M2 + 3, DnaGenome.encodeCodon(region.markerCodon));
        sb.replace(M3, M3 + 3, region.signature);
        return sb.toString();
    }

    /**
     * Genome written before 2.0.25 (M2 and M3 were random filler in dinosaurs and bred eggs): M2 and M3 are rewritten
     * for {@code race}, keeping M3 when it already is a signature of that race (a lab dinosaur from a swamp fossil
     * stays swamp). M1 and every other letter are kept. Strands with gaps are returned unchanged.
     */
    public static String upgradeLegacy(String strand, DinoVariant race) {
        String s = GeneticInheritance.normalise(strand);
        if (s.indexOf('-') >= 0) return strand;
        FossilRegion sig = signatureRegion(s.substring(M3, M3 + 3));
        FossilRegion region = sig != null && sig.variant == race ? sig : home(race);
        StringBuilder sb = new StringBuilder(s);
        sb.replace(M2, M2 + 3, DnaGenome.encodeCodon(region.markerCodon));
        sb.replace(M3, M3 + 3, region.signature);
        return sb.toString();
    }

    /** Race of the M1 marker alone (how every version before 2.0.25 read the race), forest on a gap. */
    public static DinoVariant legacyRace(String strand) {
        DinoVariant r = codonRace(GeneticInheritance.normalise(strand), M1);
        return r == null ? DinoVariant.FOREST_130001 : r;
    }

    /**
     * Race block of material from {@code region} as the sequencer reads it: M1 jitters by 1 and M2 by 2 (both stay
     * inside their race band), M3 is the region's signature.
     */
    public static void writeFound(StringBuilder sb, FossilRegion region, java.util.Random rng) {
        sb.replace(M1, M1 + 3, DnaGenome.encodeCodon(region.raceCodon + rng.nextInt(3) - 1));
        sb.replace(M2, M2 + 3, DnaGenome.encodeCodon(region.markerCodon + rng.nextInt(5) - 2));
        sb.replace(M3, M3 + 3, region.signature);
    }

    // ------------------------------------------------------------------ display
    private static ChatFormatting color(DinoVariant race) {
        if (race == null) return ChatFormatting.DARK_GRAY;
        return switch (race) {
            case FOREST_130001 -> ChatFormatting.GREEN;
            case DESERT_130002 -> ChatFormatting.GOLD;
            case ARCTIC_130003 -> ChatFormatting.AQUA;
        };
    }

    /** "CGA CTA TAC" with each marker in the colour of the race it votes for (grey = gap / no vote). */
    public static MutableComponent markers(Reading r) {
        MutableComponent out = Component.empty();
        DinoVariant[] races = {r.m1(), r.m2(), r.m3()};
        for (int i = 0; i < 3; i++) {
            if (i > 0) out.append(Component.literal(" ").withStyle(ChatFormatting.DARK_GRAY));
            out.append(Component.literal(r.codons().substring(i * 3, i * 3 + 3)).withStyle(color(races[i])));
        }
        return out;
    }

    /** "Desert 4/4 · CGA CTA TAC" (mixed markers add "mixed"). */
    public static MutableComponent summary(Reading r) {
        MutableComponent out = Component.translatable("race_short.ingen_genes." + r.race().getKey()).withStyle(color(r.race()));
        out.append(Component.literal(" " + r.agreeing() + "/" + WEIGHT_TOTAL + " ").withStyle(ChatFormatting.GRAY));
        out.append(markers(r));
        if (r.mixed()) {
            out.append(Component.literal(" ").append(Component.translatable("tooltip.ingen_genes.race_markers.mixed"))
                    .withStyle(ChatFormatting.LIGHT_PURPLE));
        }
        return out;
    }
}
