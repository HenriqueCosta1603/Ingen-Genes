package com.ingen.ingengenes.lab;

import com.ingen.ingengenes.genetics.DnaGenome;
import com.ingen.ingengenes.genetics.GeneEditing;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.util.RandomSource;

import java.util.Random;

/**
 * 2.0.22: DNA purity (0-100). Integrity says how much of the dinosaur DNA is still readable; purity says how much of
 * what is in the vial is really dinosaur DNA and not bacteria, fungi, plant or modern (human) contamination.
 * <ul>
 *   <li>Start: amber seals the blood away from the world (mosquito 82-96%); a fossil in rock soaked up groundwater
 *       for millions of years (bone 35-50%, coprolite and footprints 10-25%). Region: tundra +8 (frozen), desert +4
 *       (dry), badlands 0, forest -3, swamp -10 (wet, full of bacteria).</li>
 *   <li>Lab: Cleaning Table +3..8, Grinder -2..5, Amber Cutter -0..3, Extractor -1..4, Centrifuge +8..15 (a second
 *       spin of purified DNA +5..10 but -3..8 integrity; spinning never goes above {@link #CENTRIFUGE_CAP}),
 *       DNA Purifier 100%.</li>
 *   <li>Sequencer: every readable filler letter has (100 - purity) x 0.12% chance to be a contaminant letter (it
 *       counts as a foreign letter, i.e. a mutation in the egg). Below 90%, (90 - purity) / 2 % chance that the race
 *       markers M1 and M2 are misread as another region's race (2.0.25: M3 keeps the real region signature).</li>
 *   <li>Embryo Calcifier: (100 - purity) x 0.15% extra chance of a visible mutation.</li>
 *   <li>Genetic stress: (100 - purity) / 5, max 15.</li>
 * </ul>
 */
public final class DnaPurity {
    public static final int CENTRIFUGE_CAP = 92;
    public static final int RACE_SAFE = 90;

    private DnaPurity() {}

    public static int clamp(int value) {
        return Math.max(0, Math.min(100, value));
    }

    /** Lowest and highest starting purity of a material. */
    private static int[] range(SourceType source) {
        return switch (source) {
            case AMBER_MOSQUITO -> new int[]{82, 96};
            case AMBER_INSECT -> new int[]{65, 82};
            case EGG -> new int[]{50, 65};
            case TOOTH -> new int[]{45, 60};
            case SKIN_FEATHER -> new int[]{40, 55};
            case BONE -> new int[]{35, 50};
            case EGGSHELL -> new int[]{30, 45};
            case COPROLITE -> new int[]{10, 25};
            case FOOTPRINT -> new int[]{10, 20};
            case AMBER_EMPTY -> new int[]{0, 0};
            default -> new int[]{30, 45}; // rock
        };
    }

    public static int regionBonus(FossilRegion region) {
        return switch (region) {
            case TUNDRA -> 8;
            case DESERT -> 4;
            case BADLANDS -> 0;
            case FOREST -> -3;
            case SWAMP -> -10;
        };
    }

    /** Material that decides the starting purity: a fossil still in rock uses its body part's material. */
    private static SourceType material(SampleData data) {
        SourceType source = data.sourceEnum();
        if (source == SourceType.ROCK && data.partEnum() != null) return data.partEnum().material();
        return source;
    }

    /** Starting purity of material just found. */
    public static int roll(SampleData data, RandomSource random) {
        int[] r = range(material(data));
        if (r[1] <= 0) return 0;
        return clamp(r[0] + random.nextInt(r[1] - r[0] + 1) + regionBonus(data.regionEnum()));
    }

    /** Purity of data made before 2.0.22: the middle of its material's range plus the region bonus (stable). */
    public static int legacyDefault(SampleData data) {
        int[] r = range(material(data));
        if (r[1] <= 0) return 0;
        return clamp((r[0] + r[1]) / 2 + regionBonus(data.regionEnum()));
    }

    /** One lab step: purity changes by a random amount between {@code min} and {@code max} (both may be negative). */
    public static SampleData step(SampleData data, int min, int max, RandomSource random) {
        int delta = min + random.nextInt(Math.max(1, max - min + 1));
        return data.withPurity(data.purityValue() + delta);
    }

    /** Like {@link #step}, but a raise never goes above {@code cap} (a purity already above it is kept). */
    public static SampleData raise(SampleData data, int min, int max, int cap, RandomSource random) {
        int now = data.purityValue();
        if (now >= cap) return data;
        int delta = min + random.nextInt(Math.max(1, max - min + 1));
        return data.withPurity(Math.min(cap, now + delta));
    }

    /** Chance (0-100) that the sequencer misreads the race marker. */
    public static int wrongRaceChance(int purity) {
        return purity >= RACE_SAFE ? 0 : Math.round((RACE_SAFE - purity) / 2.0F);
    }

    /** Chance per readable filler letter (0-1) of being a contaminant letter. */
    public static float contaminantChance(int purity) {
        return (100 - clamp(purity)) * 0.0012F;
    }

    /** Extra chance (0-1) of a visible mutation in the Embryo Calcifier. */
    public static float visibleMutationBonus(int purity) {
        return (100 - clamp(purity)) * 0.0015F;
    }

    /** Genetic stress from impurity. */
    public static int stress(int purity) {
        return Math.min(15, (100 - clamp(purity)) / 5);
    }

    /** Result of reading a strand: the strand with contaminant letters and how many there were. */
    public record Read(String strand, int contaminants, boolean wrongRace) {}

    /**
     * Writes contamination into a freshly built strand: contaminant letters on filler positions (never on gene value
     * codons or the race block) and, sometimes, a race marker of another region.
     */
    public static Read contaminate(String strand, int purity, FossilRegion region, RandomSource random) {
        StringBuilder sb = new StringBuilder(strand);
        Random rng = new Random(random.nextLong());
        int count = 0;
        float chance = contaminantChance(purity);
        for (int locus = 0; locus < DnaGenome.LOCUS_COUNT && chance > 0; locus++) {
            int start = locus * DnaGenome.LOCUS_LENGTH;
            for (int i = 3; i < DnaGenome.LOCUS_LENGTH && start + i < sb.length(); i++) {
                char c = sb.charAt(start + i);
                if (c == '-' || GeneEditing.isRacePosition(locus, i) || rng.nextFloat() >= chance) continue;
                char other = "ACGT".charAt(rng.nextInt(4));
                if (other == c) other = "ACGT".charAt(("ACGT".indexOf(c) + 1 + rng.nextInt(3)) % 4);
                sb.setCharAt(start + i, other);
                count++;
            }
        }
        // 2.0.25: a misread hits markers M1 and M2 (2 of the 3 votes), so the race reads wrong, but M3 still carries
        // the real region signature: the Analyzer shows "Desert ... Swamp signature", a hint that the DNA was dirty
        boolean wrongRace = false;
        int m1 = com.ingen.ingengenes.genetics.RaceMarkers.M1;
        int m2 = com.ingen.ingengenes.genetics.RaceMarkers.M2;
        if (rng.nextInt(100) < wrongRaceChance(purity) && sb.length() >= m2 + 3
                && sb.substring(m1, m2 + 3).indexOf('-') < 0) {
            FossilRegion other = otherRace(region, rng);
            if (other != null) {
                sb.replace(m1, m1 + 3, DnaGenome.encodeCodon(other.raceCodon));
                sb.replace(m2, m2 + 3, DnaGenome.encodeCodon(other.markerCodon));
                wrongRace = true;
            }
        }
        return new Read(sb.toString(), count, wrongRace);
    }

    private static FossilRegion otherRace(FossilRegion region, Random rng) {
        java.util.List<FossilRegion> list = new java.util.ArrayList<>();
        for (FossilRegion r : FossilRegion.values()) {
            if (r.variant != region.variant) list.add(r);
        }
        return list.isEmpty() ? null : list.get(rng.nextInt(list.size()));
    }

    // ------------------------------------------------------------------ display
    public enum Grade {
        PRISTINE("pristine", ChatFormatting.AQUA, 0xFF3FD0E0),
        HIGH("high", ChatFormatting.GREEN, 0xFF4CC85A),
        MEDIUM("medium", ChatFormatting.YELLOW, 0xFFE0C83C),
        LOW("low", ChatFormatting.GOLD, 0xFFD07A2A),
        CONTAMINATED("contaminated", ChatFormatting.RED, 0xFF8A4A2A);

        public final String id;
        public final ChatFormatting color;
        public final int argb;

        Grade(String id, ChatFormatting color, int argb) {
            this.id = id;
            this.color = color;
            this.argb = argb;
        }
    }

    /** 95+ pristine, 75-94 high, 50-74 medium, 25-49 low, 0-24 contaminated. */
    public static Grade grade(int purity) {
        return purity >= 95 ? Grade.PRISTINE : purity >= 75 ? Grade.HIGH : purity >= 50 ? Grade.MEDIUM
                : purity >= 25 ? Grade.LOW : Grade.CONTAMINATED;
    }

    /** "■■■■■■□□□□ 62% (medium)" in the grade's colour. */
    public static MutableComponent bar(int purity) {
        Grade g = grade(purity);
        int filled = Math.round(clamp(purity) / 10.0F);
        MutableComponent out = Component.literal("■".repeat(filled)).withStyle(g.color);
        out.append(Component.literal("□".repeat(10 - filled)).withStyle(ChatFormatting.DARK_GRAY));
        out.append(Component.literal(" " + purity + "% ").withStyle(g.color));
        out.append(Component.literal("(").withStyle(ChatFormatting.GRAY))
                .append(Component.translatable("purity.ingen_genes." + g.id).withStyle(g.color))
                .append(Component.literal(")").withStyle(ChatFormatting.GRAY));
        return out;
    }

    /**
     * Liquid colour of a DNA vial: the stage's own colour when pure, turning yellow, then murky brown with impurity.
     * {@code pure} is the clean colour of that stage (crude extract, purified DNA, DNA sample).
     */
    public static int liquidColor(int pure, int purity) {
        int p = clamp(purity);
        int murky = 0x5C4630;
        int mid = 0xC8B048;
        float t;
        int from;
        int to;
        if (p >= 60) {
            t = (p - 60) / 40.0F;
            from = mid;
            to = pure;
        } else {
            t = p / 60.0F;
            from = murky;
            to = mid;
        }
        int r = Math.round(((from >> 16) & 0xFF) * (1 - t) + ((to >> 16) & 0xFF) * t);
        int g = Math.round(((from >> 8) & 0xFF) * (1 - t) + ((to >> 8) & 0xFF) * t);
        int b = Math.round((from & 0xFF) * (1 - t) + (to & 0xFF) * t);
        return 0xFF000000 | (r << 16) | (g << 8) | b;
    }
}
