package com.ingen.ingengenes.lab;

import com.ingen.ingengenes.genetics.DnaGenome;
import com.ingen.ingengenes.item.SampleItem;
import com.ingen.ingengenes.registry.LabRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

import java.util.List;
import java.util.Random;

/** Server-side rules of the DNA chain: stamping found material, losing integrity, sequencing. */
public final class LabSampling {
    private LabSampling() {}

    /** 2.0.19: the 3 regional letters of gene 130 for a region (used to rebuild a lost race block). */
    public static String regionSignature(FossilRegion region) {
        return region.signature;
    }

    public static SampleData get(ItemStack stack) {
        return stack.get(LabRegistries.SAMPLE_DATA.get());
    }

    public static void set(ItemStack stack, SampleData data) {
        stack.set(LabRegistries.SAMPLE_DATA.get(), data);
    }

    /**
     * Data for material just found at {@code pos}: region from the biome. 2.0.13: the species and the body part are
     * decided right here (by the region's species list and the species' part weights, see {@link FossilCatalog}) and
     * never change afterwards; they stay hidden until the fossil is catalogued. Empty amber has no species.
     */
    public static SampleData found(Level level, BlockPos pos, SourceType source, RandomSource random) {
        FossilRegion region = FossilRegion.fromBiome(level.getBiome(pos));
        int quality = region.rollQuality(random);
        if (source.isAmber()) {
            quality = Math.min(98, quality + 15); // amber seals the sample away from air and water
        }
        SampleData data = new SampleData("", region.id, source.id, quality, region.rollAge(random), quality, "");
        if (source == SourceType.AMBER_EMPTY) return data.withPurity(0);
        data = withOrigin(data, region.rollSpecies(random, source), random);
        // 2.0.22: amber starts very pure, a fossil soaked in groundwater much less (see DnaPurity)
        return data.withPurity(DnaPurity.roll(data, random));
    }

    /** Gives {@code data} the species and a part of that species rolled by weight (amber: blood). */
    public static SampleData withOrigin(SampleData data, String species, RandomSource random) {
        data = data.withSpecies(species);
        if (data.sourceEnum().isAmber()) return data.withPart(BodyPart.BLOOD);
        BodyPart part = FossilCatalog.rollPart(species, random);
        int q = data.quality() + FossilCatalog.qualityBonus(species, part);
        return data.withPart(part).withQuality(q).withIntegrity(Math.max(1, Math.min(100, q)));
    }

    /**
     * 2.0.13: items from 2.0.10-2.0.12 have no part (and raw ones no species). They get a species and a part that are
     * random but stable (derived from the data itself, so the same item always gives the same answer) and stay
     * unidentified. Data that already has both is returned unchanged.
     */
    public static SampleData migrate(SampleData data) {
        if (data.sourceEnum() == SourceType.AMBER_EMPTY || (data.hasSpecies() && data.hasPart())) return data;
        long seed = stableSeed(data);
        if (!data.hasSpecies()) {
            List<String> list = FossilCatalog.speciesIn(data.regionEnum());
            data = data.withSpecies(list.get(Math.floorMod(seed, list.size())));
        }
        if (!data.hasPart()) {
            BodyPart legacy = BodyPart.fromLegacyMaterial(data.sourceEnum());
            BodyPart part = legacy == BodyPart.BLOOD || FossilCatalog.has(data.species(), legacy)
                    ? legacy : FossilCatalog.stablePart(data.species(), seed);
            data = data.withPart(part);
        }
        return data;
    }

    private static long stableSeed(SampleData d) {
        long h = 1125899906842597L;
        String key = d.region() + "|" + d.source() + "|" + d.quality() + "|" + d.ageMa() + "|" + d.integrity() + "|" + d.sequence();
        for (int i = 0; i < key.length(); i++) h = 31 * h + key.charAt(i);
        return h;
    }

    /** Stamps found-data on raw items (rock fossil, amber) that do not have it yet. */
    public static void stampIfRaw(ItemStack stack, Level level, BlockPos pos, RandomSource random) {
        if (stack.isEmpty() || get(stack) != null) return;
        if (stack.getItem() instanceof SampleItem item && item.isRaw()) {
            set(stack, found(level, pos, item.source(), random));
        }
    }

    /**
     * Data of a stack, creating plausible data from the machine's biome when the stack has none
     * (items taken from the creative tab or from older versions).
     */
    public static SampleData ensure(ItemStack stack, Level level, BlockPos pos, RandomSource random) {
        SampleData data = get(stack);
        if (data != null) return migrate(data);
        SourceType source = stack.getItem() instanceof SampleItem item && item.source() != null ? item.source() : SourceType.BONE;
        data = found(level, pos, source, random);
        // a part item taken from the creative tab (e.g. Fossil Skull) keeps its own part
        if (stack.getItem() instanceof SampleItem item && item.part() != null) {
            data = data.withPart(item.part());
        }
        return data;
    }

    /** One lab step: loses between {@code min} and {@code max} points of integrity. */
    public static SampleData degrade(SampleData data, int min, int max, RandomSource random) {
        int loss = min + random.nextInt(Math.max(1, max - min + 1));
        return data.withIntegrity(data.integrity() - loss);
    }

    /** Builds the 72-letter strand. Regional letters go into gene 130; low integrity leaves gaps ('-'). */
    public static String sequence(SampleData data, RandomSource random) {
        FossilRegion region = data.regionEnum();
        Random rng = new Random(random.nextLong() ^ data.species().hashCode());
        StringBuilder sb = new StringBuilder(DnaGenome.createDefault(region.variant, rng).getSequence());

        // 2.0.25: the region's own letters in the 3 race markers (M1 and M2 jitter a little inside the race band)
        com.ingen.ingengenes.genetics.RaceMarkers.writeFound(sb, region, rng);

        // 2.0.13: the tissue decides which genes survive best (skull: aggression + night vision, hind limb: speed,
        // skin/feather: skin...): those loci get far fewer gaps, the others a few more
        float gapChance = (100 - data.integrity()) * 0.008f;
        BodyPart part = data.partEnum();
        for (int i = 0; i < sb.length(); i++) {
            float chance = part != null ? gapChance * part.gapMultiplier(i / DnaGenome.LOCUS_LENGTH) : gapChance;
            if (rng.nextFloat() < chance) sb.setCharAt(i, '-');
        }
        return sb.toString();
    }

    /** Six numeric gene codes ("100047"), "100???" when the first codon of the locus has a gap. */
    public static String[] numericCodes(String sequence) {
        int[] genes = {DnaGenome.GENE_SIZE, DnaGenome.GENE_AGGRESSION, DnaGenome.GENE_SKIN,
                DnaGenome.GENE_SPEED_RACE, DnaGenome.GENE_NIGHT_VISION, DnaGenome.GENE_REGENERATION};
        String[] out = new String[genes.length];
        for (int i = 0; i < genes.length; i++) {
            int start = i * DnaGenome.LOCUS_LENGTH;
            if (sequence.length() < start + 3) {
                out[i] = genes[i] + "???";
                continue;
            }
            String codon = sequence.substring(start, start + 3);
            if (codon.indexOf('-') >= 0) {
                out[i] = genes[i] + "???";
            } else {
                int value = Math.round(DnaGenome.decodeCodon(codon) / 63.0f * 100.0f);
                out[i] = genes[i] + String.format("%03d", value);
            }
        }
        return out;
    }

    /** Readable share of the strand (letters that are not gaps), 0-100. */
    public static int completeness(String sequence) {
        if (sequence.isEmpty()) return 0;
        int ok = 0;
        for (int i = 0; i < sequence.length(); i++) {
            if (sequence.charAt(i) != '-') ok++;
        }
        return Math.round(ok * 100.0f / sequence.length());
    }
}
