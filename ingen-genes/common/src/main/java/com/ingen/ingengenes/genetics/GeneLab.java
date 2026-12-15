package com.ingen.ingengenes.genetics;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.lab.FossilRegion;

import java.util.function.IntUnaryOperator;

/**
 * 2.0.20: rules of the genetic engineering machines as plain string / number code (no Minecraft types, used by the
 * block entities on the server and by the screens on the client, so both always show the same numbers).
 * <ul>
 *   <li>Genetic Workbench: edit cost (one flask per changed letter, of the new letter), error chance per letter.</li>
 *   <li>Hybrid Composer: clade compatibility table, per-locus inheritance, aberration chance.</li>
 *   <li>Mutation Chamber: success / negative / aberration odds.</li>
 *   <li>Race Generator: which race a species' DNA can take (its clade must have a fossil in that race's region).</li>
 *   <li>Predicted effect of each gene value (same formulas as {@code BaseDinoEntity}).</li>
 * </ul>
 */
public final class GeneLab {
    public static final String BASES = "ACGT";
    /** Hybrids below this compatibility are refused. */
    public static final int MIN_HYBRID_COMPAT = 30;

    private GeneLab() {}

    // ------------------------------------------------------------------ workbench
    /** True if the letter at {@code pos} (0-71) may be edited on the workbench (race block is for the Race Generator). */
    public static boolean editable(int pos) {
        return !GeneticInheritance.isProtected(pos);
    }

    /** Flasks needed to turn {@code from} into {@code to}: count of each new letter A, C, G, T. */
    public static int[] editCost(String from, String to) {
        int[] cost = new int[4];
        if (from.length() != DnaGenome.TOTAL_LENGTH || to.length() != DnaGenome.TOTAL_LENGTH) return cost;
        for (int i = 0; i < DnaGenome.TOTAL_LENGTH; i++) {
            if (from.charAt(i) != to.charAt(i)) {
                int b = BASES.indexOf(to.charAt(i));
                if (b >= 0) cost[b]++;
            }
        }
        return cost;
    }

    public static int total(int[] cost) {
        int n = 0;
        for (int c : cost) n += c;
        return n;
    }

    /** Chance (0-100) that one edited letter comes out wrong: 4% + 1% per 10 points of lost integrity + 1% per foreign letter. */
    public static int editErrorChance(int integrity, int foreign) {
        return Math.min(40, 4 + (100 - Math.max(0, Math.min(100, integrity))) / 10 + Math.min(10, foreign));
    }

    // ------------------------------------------------------------------ hybrids
    /** Compatibility (0-100) between two clades. Same clade 80, related groups less, pterosaurs only with pterosaurs. */
    public static int cladeCompat(DinoSpecies.Clade a, DinoSpecies.Clade b) {
        if (a == b) return 80;
        if (a == DinoSpecies.Clade.PTEROSAUR || b == DinoSpecies.Clade.PTEROSAUR) return 15;
        boolean theropod = a == DinoSpecies.Clade.THEROPOD || b == DinoSpecies.Clade.THEROPOD;
        boolean sauropod = a == DinoSpecies.Clade.SAUROPOD || b == DinoSpecies.Clade.SAUROPOD;
        if (theropod && sauropod) return 35; // both saurischians
        if (theropod) return 30;             // theropod x ornithischian: the most distant dinosaurs
        return 45;                           // ornithischian x sauropod: both big plant eaters
    }

    /** Compatibility of two species, 0 for the same species (that is the Gene Splicer's job) or an unknown one. */
    public static int hybridCompat(String primary, String secondary) {
        if (primary.equals(secondary) || !DinoSpecies.exists(primary) || !DinoSpecies.exists(secondary)) return 0;
        return cladeCompat(DinoSpecies.get(primary).clade(), DinoSpecies.get(secondary).clade());
    }

    /** Chance (0-100) that a hybrid comes out as an aberration. */
    public static int aberrationChance(int compat, int foreignA, int foreignB) {
        return Math.max(5, Math.min(70, (100 - compat) / 2 + (foreignA + foreignB) / 2));
    }

    /**
     * Mixes two complete strands locus by locus: 55% of the loci come from the primary sample, the rest from the
     * secondary one; the race locus always stays with the primary (the hybrid keeps its race).
     *
     * @return the strand and, per locus, true if it came from the secondary sample
     */
    public static Hybrid mix(String primary, String secondary, IntUnaryOperator nextInt) {
        String a = GeneticInheritance.normalise(primary);
        String b = GeneticInheritance.normalise(secondary);
        StringBuilder sb = new StringBuilder(DnaGenome.TOTAL_LENGTH);
        boolean[] fromB = new boolean[DnaGenome.LOCUS_COUNT];
        int taken = 0;
        for (int locus = 0; locus < DnaGenome.LOCUS_COUNT; locus++) {
            int start = locus * DnaGenome.LOCUS_LENGTH;
            boolean useB = locus != GeneEditing.RACE_LOCUS && nextInt.applyAsInt(100) >= 55;
            fromB[locus] = useB;
            if (useB) taken++;
            sb.append((useB ? b : a), start, start + DnaGenome.LOCUS_LENGTH);
        }
        // a hybrid always carries at least one gene of the second species
        if (taken == 0) {
            int locus = nextInt.applyAsInt(DnaGenome.LOCUS_COUNT - 1);
            if (locus >= GeneEditing.RACE_LOCUS) locus++;
            int start = locus * DnaGenome.LOCUS_LENGTH;
            sb.replace(start, start + DnaGenome.LOCUS_LENGTH, b.substring(start, start + DnaGenome.LOCUS_LENGTH));
            fromB[locus] = true;
        }
        return new Hybrid(sb.toString(), fromB);
    }

    public record Hybrid(String strand, boolean[] fromSecondary) {}

    /** Scrambles {@code count} unprotected letters (an aberration). Returns the new strand. */
    public static String scramble(String strand, int count, IntUnaryOperator nextInt) {
        StringBuilder sb = new StringBuilder(GeneticInheritance.normalise(strand));
        for (int n = 0; n < count; n++) {
            int pos;
            do {
                pos = nextInt.applyAsInt(DnaGenome.TOTAL_LENGTH);
            } while (GeneticInheritance.isProtected(pos));
            char old = sb.charAt(pos);
            char neu;
            do {
                neu = BASES.charAt(nextInt.applyAsInt(4));
            } while (neu == old);
            sb.setCharAt(pos, neu);
        }
        return sb.toString();
    }

    // ------------------------------------------------------------------ mutation chamber
    /** Odds of a Mutation Chamber run: {success, negative, aberration}, adding up to 100. */
    public static int[] mutationOdds(int integrity, int foreign, boolean alreadyMutated) {
        int aberration = Math.min(45, 5 + foreign * 2 + (alreadyMutated ? 15 : 0));
        int negative = Math.min(100 - aberration, 20 + (100 - Math.max(0, Math.min(100, integrity))) / 3);
        int success = Math.max(0, 100 - aberration - negative);
        return new int[]{success, negative, aberration};
    }

    /** Moves the gene value (first codon) of {@code locus} by {@code delta} codon steps (0-63), clamped. */
    public static String shiftGene(String strand, int locus, int delta) {
        StringBuilder sb = new StringBuilder(GeneticInheritance.normalise(strand));
        int start = locus * DnaGenome.LOCUS_LENGTH;
        String codon = sb.substring(start, start + 3);
        if (codon.indexOf('-') >= 0) return sb.toString();
        int value = Math.max(0, Math.min(63, DnaGenome.decodeCodon(codon) + delta));
        sb.replace(start, start + 3, DnaGenome.encodeCodon(value));
        return sb.toString();
    }

    // ------------------------------------------------------------------ race generator
    /** Race marker value written for each race (inside the bands read by DnaGenome.readVariant). */
    public static int raceCodon(DinoVariant variant) {
        return switch (variant) {
            case FOREST_130001 -> FossilRegion.FOREST.raceCodon;
            case DESERT_130002 -> FossilRegion.DESERT.raceCodon;
            case ARCTIC_130003 -> FossilRegion.TUNDRA.raceCodon;
        };
    }

    /** Region whose 3-letter signature goes with a race (used to rewrite the race block). */
    public static FossilRegion raceRegion(DinoVariant variant) {
        return switch (variant) {
            case FOREST_130001 -> FossilRegion.FOREST;
            case DESERT_130002 -> FossilRegion.DESERT;
            case ARCTIC_130003 -> FossilRegion.TUNDRA;
        };
    }

    /**
     * "Compatible base": a species can take a race if a dinosaur of its clade has fossils in a region of that race
     * (its group really lived in that climate). Sauropods never lived in the tundra formation, pterosaurs neither.
     */
    public static boolean raceCompatible(String species, DinoVariant variant) {
        if (!DinoSpecies.exists(species)) return false;
        DinoSpecies.Clade clade = DinoSpecies.get(species).clade();
        for (FossilRegion region : FossilRegion.values()) {
            if (region.variant != variant) continue;
            for (String other : region.species) {
                if (DinoSpecies.exists(other) && DinoSpecies.get(other).clade() == clade) return true;
            }
        }
        return false;
    }

    /** 2.0.25: strand with the whole race block (M1, M2, M3) rewritten for {@code variant}'s home region. */
    public static String withRace(String strand, DinoVariant variant) {
        return RaceMarkers.write(strand, raceRegion(variant));
    }

    /** Race read from a strand (2.0.25: markers with gaps do not vote, see RaceMarkers). */
    public static DinoVariant raceOf(String strand) {
        return RaceMarkers.read(strand).race();
    }

    // ------------------------------------------------------------------ effects
    /** Gene value 5-100 of a 3-letter codon (same formula as DnaGenome.readLocusValue). */
    public static int geneValue(String codon) {
        if (codon.length() < 3 || codon.indexOf('-') >= 0) return -1;
        return Math.max(5, Math.min(100, Math.round(DnaGenome.decodeCodon(codon) / 63.0F * 100.0F)));
    }

    /**
     * Predicted effect of a gene value, as a translation key + one number (see BaseDinoEntity.applyGenomeTraits).
     * Returns {key, number}; number is a signed percentage or plain value depending on the key.
     */
    public static Effect effect(int locus, int value) {
        if (value < 0) return new Effect("gui.ingen_genes.effect.unknown", 0, Severity.NEUTRAL);
        int pct;
        return switch (locus) {
            case 0 -> {
                pct = Math.round((value - 50) / 50.0F * 15.0F);
                yield new Effect("gui.ingen_genes.effect.size", pct, pct >= 0 ? Severity.GOOD : Severity.BAD);
            }
            case 1 -> value >= BaseDinoEntity.HUNTS_PLAYERS_FROM
                    ? new Effect("gui.ingen_genes.effect.aggression.hunts", value, Severity.DANGER)
                    : value >= 50 ? new Effect("gui.ingen_genes.effect.aggression.wary", value, Severity.NEUTRAL)
                    : new Effect("gui.ingen_genes.effect.aggression.calm", value, Severity.GOOD);
            case 2 -> {
                int armor = Math.max(0, Math.round((value - 50) / 50.0F * 4.0F));
                yield new Effect("gui.ingen_genes.effect.skin", armor, armor > 0 ? Severity.GOOD : Severity.NEUTRAL);
            }
            case 3 -> {
                pct = Math.round((value - 50) / 50.0F * 12.0F);
                yield new Effect("gui.ingen_genes.effect.speed", pct, pct >= 0 ? Severity.GOOD : Severity.BAD);
            }
            case 4 -> {
                pct = Math.round((value - 50) / 50.0F * 25.0F);
                yield new Effect("gui.ingen_genes.effect.night", pct, pct >= 0 ? Severity.GOOD : Severity.BAD);
            }
            default -> value >= 70 ? new Effect("gui.ingen_genes.effect.regen.on", value, Severity.GOOD)
                    : new Effect("gui.ingen_genes.effect.regen.off", value, Severity.NEUTRAL);
        };
    }

    public enum Severity { GOOD, NEUTRAL, BAD, DANGER }

    public record Effect(String key, int number, Severity severity) {}
}
