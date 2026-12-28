package com.ingen.ingengenes.lab;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import io.netty.buffer.ByteBuf;

/**
 * Data component carried by every item of the DNA chain (raw fossil -> fossil -> powder -> extract -> DNA sample).
 *
 * @param species   entity id ("velociraptor"), or "" while it is still unknown (fossil inside rock)
 * @param region    {@link FossilRegion#id}
 * @param source    {@link SourceType#id}
 * @param quality   how well the material was preserved where it was found (0-100, never changes)
 * @param ageMa     age in millions of years
 * @param integrity how much of the DNA is still readable (0-100); every lab step may lower it
 * @param sequence  72 letters A/C/G/T, '-' for gaps; "" until the sample goes through the sequencer
 * @param foreign   2.0.12: letters filled in by the Gene Splicer that came from a poorly matching animal (each one
 *                  becomes a mutation in the egg)
 * @param donors    2.0.12: animals whose DNA filled gaps, comma separated entity ids ("minecraft:chicken")
 * @param part      2.0.13: {@link BodyPart#id} the material came from ("" = unknown, e.g. a 2.0.12 item)
 * @param identified 2.0.13: true once the fossil was catalogued (Cataloguing Table); until then the species and
 *                  part are already decided (stamped when found) but hidden: "Unidentified bone"
 * @param origins   2.0.13: where each of the 6 genes came from, ";" separated, each "species/part" (a fossil) or an
 *                  animal id ("minecraft:chicken"); "" = every gene comes from {@code species}/{@code part}
 * @param extras    2.0.75: genes of living animals written into this DNA, "201,306" (ExtraGenes)
 */
public record SampleData(String species, String region, String source, int quality, int ageMa, int integrity,
                         String sequence, int foreign, String donors, String part, boolean identified, String origins,
                         String mutation, int edits, int purity, String extras) {

    public static final int GENES = 6;
    /** 2.0.22: stored purity of data made before 2.0.22; {@link #purityValue()} gives a default by material. */
    public static final int PURITY_UNKNOWN = -1;

    /** 2.0.22 shape (no extra genes yet). */
    public SampleData(String species, String region, String source, int quality, int ageMa, int integrity,
                      String sequence, int foreign, String donors, String part, boolean identified, String origins,
                      String mutation, int edits, int purity) {
        this(species, region, source, quality, ageMa, integrity, sequence, foreign, donors, part, identified, origins, mutation,
                edits, purity, "");
    }

    /** 2.0.21 shape (no DNA purity yet). */
    public SampleData(String species, String region, String source, int quality, int ageMa, int integrity,
                      String sequence, int foreign, String donors, String part, boolean identified, String origins,
                      String mutation, int edits) {
        this(species, region, source, quality, ageMa, integrity, sequence, foreign, donors, part, identified, origins, mutation,
                edits, PURITY_UNKNOWN);
    }

    /** 2.0.20 shape (no forced-edit counter yet). */
    public SampleData(String species, String region, String source, int quality, int ageMa, int integrity,
                      String sequence, int foreign, String donors, String part, boolean identified, String origins,
                      String mutation) {
        this(species, region, source, quality, ageMa, integrity, sequence, foreign, donors, part, identified, origins, mutation, 0);
    }

    /** 2.0.19 shape (no lab mutation yet). */
    public SampleData(String species, String region, String source, int quality, int ageMa, int integrity,
                      String sequence, int foreign, String donors, String part, boolean identified, String origins) {
        this(species, region, source, quality, ageMa, integrity, sequence, foreign, donors, part, identified, origins, "");
    }

    /** 2.0.13 shape before per-gene origins. */
    public SampleData(String species, String region, String source, int quality, int ageMa, int integrity,
                      String sequence, int foreign, String donors, String part, boolean identified) {
        this(species, region, source, quality, ageMa, integrity, sequence, foreign, donors, part, identified, "");
    }

    /** 2.0.12 shape (no body part yet). */
    public SampleData(String species, String region, String source, int quality, int ageMa, int integrity,
                      String sequence, int foreign, String donors) {
        this(species, region, source, quality, ageMa, integrity, sequence, foreign, donors, "", false);
    }

    /** 2.0.10 / 2.0.11 shape (no gene splicing yet). */
    public SampleData(String species, String region, String source, int quality, int ageMa, int integrity, String sequence) {
        this(species, region, source, quality, ageMa, integrity, sequence, 0, "");
    }

    public static final Codec<SampleData> CODEC = RecordCodecBuilder.create(i -> i.group(
            Codec.STRING.optionalFieldOf("species", "").forGetter(SampleData::species),
            Codec.STRING.optionalFieldOf("region", "forest").forGetter(SampleData::region),
            Codec.STRING.optionalFieldOf("source", "rock").forGetter(SampleData::source),
            Codec.INT.optionalFieldOf("quality", 50).forGetter(SampleData::quality),
            Codec.INT.optionalFieldOf("age_ma", 100).forGetter(SampleData::ageMa),
            Codec.INT.optionalFieldOf("integrity", 50).forGetter(SampleData::integrity),
            Codec.STRING.optionalFieldOf("sequence", "").forGetter(SampleData::sequence),
            Codec.INT.optionalFieldOf("foreign", 0).forGetter(SampleData::foreign),
            Codec.STRING.optionalFieldOf("donors", "").forGetter(SampleData::donors),
            Codec.STRING.optionalFieldOf("part", "").forGetter(SampleData::part),
            Codec.BOOL.optionalFieldOf("identified", false).forGetter(SampleData::identified),
            Codec.STRING.optionalFieldOf("origins", "").forGetter(SampleData::origins),
            Codec.STRING.optionalFieldOf("mutation", "").forGetter(SampleData::mutation),
            Codec.INT.optionalFieldOf("edits", 0).forGetter(SampleData::edits),
            Codec.INT.optionalFieldOf("purity", PURITY_UNKNOWN).forGetter(SampleData::purity),
            Codec.STRING.optionalFieldOf("extras", "").forGetter(SampleData::extras)
    ).apply(i, SampleData::new));

    public static final StreamCodec<ByteBuf, SampleData> STREAM_CODEC = ByteBufCodecs.fromCodec(CODEC);

    /** Null while the part is unknown. */
    public BodyPart partEnum() {
        return BodyPart.byId(part);
    }

    public boolean hasPart() {
        return partEnum() != null;
    }

    public SampleData withPart(BodyPart newPart) {
        return new SampleData(species, region, source, quality, ageMa, integrity, sequence, foreign, donors,
                newPart == null ? "" : newPart.id, identified, origins, mutation, edits, purity, extras);
    }

    public SampleData withQuality(int newQuality) {
        return new SampleData(species, region, source, Math.max(1, Math.min(100, newQuality)), ageMa, integrity, sequence,
                foreign, donors, part, identified, origins, mutation, edits, purity, extras);
    }

    /** Origin of the whole sample: "tyrannosaurus/skull" ("tyrannosaurus/" while the part is unknown). */
    public String ownOrigin() {
        return species + "/" + part;
    }

    /** Origin of each of the 6 genes (see {@link #origins}). */
    public String[] originArray() {
        String[] out = new String[GENES];
        String[] split = origins.isEmpty() ? new String[0] : origins.split(";", -1);
        for (int i = 0; i < GENES; i++) {
            out[i] = i < split.length && !split[i].isEmpty() ? split[i] : ownOrigin();
        }
        return out;
    }

    public SampleData withOrigins(String[] perGene) {
        boolean uniform = true;
        for (String o : perGene) uniform &= o.equals(ownOrigin());
        return new SampleData(species, region, source, quality, ageMa, integrity, sequence, foreign, donors, part, identified,
                uniform ? "" : String.join(";", perGene), mutation, edits, purity, extras);
    }

    /** Species of a gene origin ("tyrannosaurus/skull" -> "tyrannosaurus"); "" for an animal ("minecraft:cow"). */
    public static String originSpecies(String origin) {
        if (origin.indexOf(':') >= 0) return "";
        int slash = origin.indexOf('/');
        return slash >= 0 ? origin.substring(0, slash) : origin;
    }

    /** Part id of a gene origin ("tyrannosaurus/skull" -> "skull"), "" for an animal or an unknown part. */
    public static String originPart(String origin) {
        if (origin.indexOf(':') >= 0) return "";
        int slash = origin.indexOf('/');
        return slash >= 0 ? origin.substring(slash + 1) : "";
    }

    /**
     * 2.0.13: true if every gene comes from this sample's own species (or from a living animal used to fill gaps).
     * Only such samples can complete / calcify an egg of that species; genes of another species are for hybrids.
     */
    public boolean pureSpecies() {
        for (String o : originArray()) {
            String sp = originSpecies(o);
            if (!sp.isEmpty() && !sp.equals(species)) return false;
        }
        return true;
    }

    public SampleData withIdentified(boolean value) {
        return new SampleData(species, region, source, quality, ageMa, integrity, sequence, foreign, donors, part, value, origins, mutation, edits, purity, extras);
    }

    /** 2.0.20: visible mutation written by the Mutation Chamber / Hybrid Composer (DinoMutation id, "" = none). */
    public SampleData withMutation(String id) {
        return new SampleData(species, region, source, quality, ageMa, integrity, sequence, foreign, donors, part, identified,
                origins, id == null ? "" : id, edits, purity, extras);
    }

    /** 2.0.20: foreign letters (mutations waiting in the egg) set to {@code value}. */
    public SampleData withForeign(int value) {
        return new SampleData(species, region, source, quality, ageMa, integrity, sequence, Math.max(0, value), donors, part,
                identified, origins, mutation, edits, purity, extras);
    }

    /** 2.0.21: forced edits (Genetic Workbench letters, Mutation Chamber runs, Race Generator) add genetic stress. */
    public SampleData withEdits(int value) {
        return new SampleData(species, region, source, quality, ageMa, integrity, sequence, foreign, donors, part, identified,
                origins, mutation, Math.max(0, Math.min(1000, value)), purity, extras);
    }

    /** 2.0.20: a hybrid has genes of another species (see {@link #pureSpecies()}). */
    public boolean isHybrid() {
        return !pureSpecies();
    }

    /** 2.0.20: sequenced, species known and no gaps left. */
    public boolean isComplete() {
        return isSequenced() && hasSpecies() && sequence.length() == 72 && sequence.indexOf('-') < 0;
    }

    public boolean hasSpecies() {
        return !species.isEmpty();
    }

    public boolean isSequenced() {
        return !sequence.isEmpty();
    }

    public FossilRegion regionEnum() {
        return FossilRegion.byId(region);
    }

    public SourceType sourceEnum() {
        return SourceType.byId(source);
    }

    public SampleData withSpecies(String newSpecies) {
        return new SampleData(newSpecies, region, source, quality, ageMa, integrity, sequence, foreign, donors, part, identified, origins, mutation, edits, purity, extras);
    }

    public SampleData withSource(SourceType newSource) {
        return new SampleData(species, region, newSource.id, quality, ageMa, integrity, sequence, foreign, donors, part, identified, origins, mutation, edits, purity, extras);
    }

    public SampleData withIntegrity(int newIntegrity) {
        return new SampleData(species, region, source, quality, ageMa, Math.max(0, Math.min(100, newIntegrity)), sequence, foreign, donors, part, identified, origins, mutation, edits, purity, extras);
    }

    public SampleData withSequence(String newSequence) {
        return new SampleData(species, region, source, quality, ageMa, integrity, newSequence, foreign, donors, part, identified, origins, mutation, edits, purity, extras);
    }

    /** 2.0.12: after the Gene Splicer filled some gaps with the DNA of {@code donor}. */
    public SampleData withSplice(String newSequence, int extraForeign, String donor) {
        String list = donors.isEmpty() ? donor : (("," + donors + ",").contains("," + donor + ",") ? donors : donors + "," + donor);
        return new SampleData(species, region, source, quality, ageMa, integrity, newSequence, foreign + extraForeign, list, part, identified, origins, mutation, edits, purity, extras);
    }

    /**
     * 2.0.22: DNA purity 0-100 (how much of the extract is really dinosaur DNA, not bacteria, fungi or modern
     * contamination). Data made before 2.0.22 gets a default by material (see {@link DnaPurity#legacyDefault}).
     */
    public int purityValue() {
        return purity < 0 ? DnaPurity.legacyDefault(this) : Math.min(100, purity);
    }

    public SampleData withPurity(int value) {
        return new SampleData(species, region, source, quality, ageMa, integrity, sequence, foreign, donors, part, identified,
                origins, mutation, edits, Math.max(0, Math.min(100, value)), extras);
    }

    /** 2.0.75: the genes of living animals in this DNA (ExtraGenes). */
    public SampleData withExtras(String value) {
        return new SampleData(species, region, source, quality, ageMa, integrity, sequence, foreign, donors, part, identified,
                origins, mutation, edits, purity, value);
    }
}
