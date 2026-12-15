package com.ingen.ingengenes.genetics;

import net.minecraft.util.RandomSource;

/**
 * 2.0.12: how a hatchling gets its genome from the two parents, and how gaps in a lab strand are filled.
 * <ul>
 *   <li>Each locus (gene, 12 letters) comes whole from the mother or the father.</li>
 *   <li>Simple dominance: when the parents differ, the dominant allele wins 65% of the time. For most genes the
 *       stronger value (first codon) is dominant; for the race gene (130) the wild forest race beats the desert
 *       one, which beats the arctic one.</li>
 *   <li>Recombination: 15% of the loci cross over at a codon boundary (first codons from one parent, the rest
 *       from the other).</li>
 *   <li>Point mutation: 10% of the hatchlings get one letter changed (never in the race block, so the race always
 *       reads correctly). The result is always 72 valid letters.</li>
 *   <li>2.0.25 race block: the speed codon and race marker M1 come from the parent chosen by race dominance; the
 *       second marker M2 and the region signature M3 come each from either parent (50/50), like linked markers that
 *       recombine. A forest x desert cross can therefore carry markers of both races ("mixed" in the Analyzer) and,
 *       when M2 and M3 both come from the other parent, read as that parent's race (see RaceMarkers). The chick
 *       never reads a race neither parent has.</li>
 *   <li>Visible mutation (tint / size): 2% new, 25% if one parent has it, 75% if both do.</li>
 * </ul>
 */
public final class GeneticInheritance {
    public static final float DOMINANT_CHANCE = 0.65F;
    public static final float RECOMBINATION_CHANCE = 0.15F;
    public static final float POINT_MUTATION_CHANCE = 0.10F;
    public static final float VISIBLE_MUTATION_CHANCE = 0.02F;

    private static final char[] BASES = {'A', 'C', 'G', 'T'};
    private static final int RACE_LOCUS = 3;

    public record Result(String genome, int mutations, DinoMutation visible) {}

    private GeneticInheritance() {}

    public static Result inherit(DnaGenome mother, DnaGenome father, DinoMutation motherMut, DinoMutation fatherMut,
                                 RandomSource random) {
        String a = mother.getSequence();
        String b = father.getSequence();
        StringBuilder child = new StringBuilder(DnaGenome.TOTAL_LENGTH);
        for (int locus = 0; locus < DnaGenome.LOCUS_COUNT; locus++) {
            int start = locus * DnaGenome.LOCUS_LENGTH;
            String la = a.substring(start, start + DnaGenome.LOCUS_LENGTH);
            String lb = b.substring(start, start + DnaGenome.LOCUS_LENGTH);
            if (la.equals(lb)) {
                child.append(la);
                continue;
            }
            boolean motherDominant = locus == RACE_LOCUS
                    ? raceRank(la) <= raceRank(lb)
                    : DnaGenome.decodeCodon(la.substring(0, 3)) >= DnaGenome.decodeCodon(lb.substring(0, 3));
            boolean pickMother = random.nextFloat() < DOMINANT_CHANCE ? motherDominant : !motherDominant;
            String first = pickMother ? la : lb;
            String second = pickMother ? lb : la;
            if (locus == RACE_LOCUS) {
                String mixed = first.substring(0, 6) + (random.nextBoolean() ? la : lb).substring(6, 9)
                        + (random.nextBoolean() ? la : lb).substring(9);
                // the chick always shows the race of one of its parents: markers that would read a third race
                // (e.g. the random filler letters of a dinosaur from before 2.0.25) fall back to one parent's block
                int r = raceRank(mixed);
                child.append(r == raceRank(la) || r == raceRank(lb) ? mixed : first);
            } else if (random.nextFloat() < RECOMBINATION_CHANCE) {
                int cut = 3 * (1 + random.nextInt(3)); // after codon 1, 2 or 3
                child.append(first, 0, cut).append(second, cut, DnaGenome.LOCUS_LENGTH);
            } else {
                child.append(first);
            }
        }

        int mutations = 0;
        if (random.nextFloat() < POINT_MUTATION_CHANCE) {
            int pos;
            do {
                pos = random.nextInt(DnaGenome.TOTAL_LENGTH);
            } while (isProtected(pos));
            char old = child.charAt(pos);
            char neu;
            do {
                neu = BASES[random.nextInt(4)];
            } while (neu == old);
            child.setCharAt(pos, neu);
            mutations++;
        }

        DinoMutation visible = DinoMutation.NONE;
        boolean mHas = motherMut != DinoMutation.NONE;
        boolean fHas = fatherMut != DinoMutation.NONE;
        if (mHas && fHas && random.nextFloat() < 0.75F) {
            visible = random.nextBoolean() ? motherMut : fatherMut;
        } else if ((mHas || fHas) && random.nextFloat() < 0.25F) {
            visible = mHas ? motherMut : fatherMut;
        } else if (random.nextFloat() < VISIBLE_MUTATION_CHANCE) {
            visible = randomVisible(random);
        }
        if (visible != DinoMutation.NONE && visible != motherMut && visible != fatherMut) {
            mutations++;
        }
        return new Result(new DnaGenome(child.toString()).getSequence(), mutations, visible);
    }

    public static DinoMutation randomVisible(RandomSource random) {
        // 2.0.20: aberrations only come from the lab (or a stressed egg, 2.0.21), never at random
        return DinoMutation.random(random.nextInt(3) == 0 ? DinoMutation.Severity.MODERATE : DinoMutation.Severity.MILD, random);
    }

    /** The race block (markers M1, M2 and M3 of gene 130, 2.0.25) never mutates. */
    public static boolean isProtected(int pos) {
        return RaceMarkers.inBlock(pos);
    }

    /** 0 = forest (wild type, dominant), 1 = desert, 2 = arctic; read from the whole race block (2.0.25). */
    private static int raceRank(String raceLocus) {
        String strand = "-".repeat(RACE_LOCUS * DnaGenome.LOCUS_LENGTH) + raceLocus;
        return RaceMarkers.read(strand).race().ordinal();
    }

    /**
     * Fills every gap ('-') with a random letter: the lab has to guess. Returns the strand and how many letters
     * were guessed (a guessed race marker may change the race, which is part of the risk).
     */
    public static Result fillGapsRandomly(String strand, RandomSource random) {
        StringBuilder sb = new StringBuilder(normalise(strand));
        int guessed = 0;
        for (int i = 0; i < sb.length(); i++) {
            if (sb.charAt(i) == '-') {
                sb.setCharAt(i, BASES[random.nextInt(4)]);
                guessed++;
            }
        }
        return new Result(new DnaGenome(sb.toString()).getSequence(), guessed, DinoMutation.NONE);
    }

    /** Pads / trims to 72 characters and turns anything that is not A, C, G or T into a gap. */
    public static String normalise(String strand) {
        StringBuilder sb = new StringBuilder(DnaGenome.TOTAL_LENGTH);
        for (int i = 0; i < DnaGenome.TOTAL_LENGTH; i++) {
            char c = strand != null && i < strand.length() ? Character.toUpperCase(strand.charAt(i)) : '-';
            sb.append(c == 'A' || c == 'C' || c == 'G' || c == 'T' ? c : '-');
        }
        return sb.toString();
    }
}
