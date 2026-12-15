package com.ingen.ingengenes.lab;

/**
 * 2.0.13: the part of the body a fossil comes from. Every fossil belongs to exactly one species and one part
 * (see {@link FossilCatalog} for which parts each species has and how rare they are).
 * <p>
 * {@link #dnaFactor} scales how much DNA survives grinding (replaces the old per-material factor for body parts),
 * {@link #qualityBonus} is the default quality shift of the part (a species JSON may override it) and
 * {@link #goodLoci} lists the loci (0 = gene 100 ... 5 = gene 150) that this tissue preserves best: the sequencer
 * reads them with far fewer gaps, the others with a few more. Example: a skull is best for aggression (110) and
 * night vision (140), a hind leg for speed (130), skin/feathers for skin (120).
 * <p>
 * {@link #BLOOD} is not a fossil: it marks DNA that came from a mosquito in amber and is never catalogued.
 */
public enum BodyPart {
    //            id              group  bone   dna    quality  good loci
    SKULL("skull", false, true, 0.90f, -5, 1, 4),
    JAW("jaw", false, true, 0.85f, 0, 1, 0),
    TOOTH("tooth", false, false, 0.95f, 10, 1, 5),
    SPINE("spine", false, true, 0.80f, 0, 0, 5),
    /** Group of parts: the whole rib cage (ribs + gastralia) found together. */
    RIBCAGE("ribcage", true, true, 0.85f, -5, 0, 5),
    PELVIS("pelvis", false, true, 0.80f, 0, 0, 3),
    TAIL("tail", false, true, 0.75f, -5, 3, 0),
    FORELIMB("forelimb", false, true, 0.80f, 0, 1, 3),
    HINDLIMB("hindlimb", false, true, 0.85f, 5, 3, 0),
    CLAW("claw", false, true, 0.90f, 5, 1, 3),
    SKIN_FEATHER("skin_feather", false, false, 1.00f, -10, 2, 5),
    EGG("egg", false, false, 1.10f, 5, 5, 0, 2),
    BLOOD("blood", false, false, 1.00f, 0);

    /** Parts a fossil can be (everything but blood), in book order. */
    public static final BodyPart[] FOSSIL_PARTS = {SKULL, JAW, TOOTH, SPINE, RIBCAGE, PELVIS, TAIL, FORELIMB, HINDLIMB,
            CLAW, SKIN_FEATHER, EGG};

    public final String id;
    /** True when the part is a group of bones found together (the rib cage). */
    public final boolean group;
    /** True for bones (cleaned as "unidentified bone"); teeth, skin and eggs keep their own material item. */
    public final boolean bone;
    public final float dnaFactor;
    public final int qualityBonus;
    private final int[] goodLoci;

    BodyPart(String id, boolean group, boolean bone, float dnaFactor, int qualityBonus, int... goodLoci) {
        this.id = id;
        this.group = group;
        this.bone = bone;
        this.dnaFactor = dnaFactor;
        this.qualityBonus = qualityBonus;
        this.goodLoci = goodLoci;
    }

    public String translationKey() {
        return "part.ingen_genes." + id;
    }

    /** True if this tissue preserves locus {@code locus} (0-5) well. */
    public boolean isGood(int locus) {
        for (int l : goodLoci) {
            if (l == locus) return true;
        }
        return false;
    }

    public int[] goodLoci() {
        return goodLoci.clone();
    }

    /** Multiplier on the chance that a letter of {@code locus} is unreadable after sequencing. */
    public float gapMultiplier(int locus) {
        if (this == BLOOD || goodLoci.length == 0) return 1.0f;
        return isGood(locus) ? 0.35f : 1.25f;
    }

    public boolean isFossil() {
        return this != BLOOD;
    }

    /** Material the fossil looks like once cleaned (decides which cleaned item the cleaning table gives). */
    public SourceType material() {
        return switch (this) {
            case TOOTH -> SourceType.TOOTH;
            case SKIN_FEATHER -> SourceType.SKIN_FEATHER;
            case EGG -> SourceType.EGG;
            case BLOOD -> SourceType.AMBER_MOSQUITO;
            default -> SourceType.BONE;
        };
    }

    /** Part a 2.0.12 cleaned material most likely was (trace fossils keep their closest part). */
    public static BodyPart fromLegacyMaterial(SourceType source) {
        return switch (source) {
            case TOOTH -> TOOTH;
            case SKIN_FEATHER -> SKIN_FEATHER;
            case EGG, EGGSHELL -> EGG;
            case FOOTPRINT -> HINDLIMB;
            case AMBER_MOSQUITO, AMBER_INSECT, AMBER_EMPTY -> BLOOD;
            default -> null; // bone, coprolite, rock: any part of the species
        };
    }

    /** Null for "" or an unknown id. */
    public static BodyPart byId(String id) {
        if (id == null || id.isEmpty()) return null;
        for (BodyPart p : values()) {
            if (p.id.equals(id)) return p;
        }
        return null;
    }
}
