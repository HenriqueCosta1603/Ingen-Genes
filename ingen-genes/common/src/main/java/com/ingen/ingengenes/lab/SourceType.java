package com.ingen.ingengenes.lab;

/**
 * What kind of material a sample came from. {@link #dnaFactor} scales the integrity when the fossil is ground
 * (or the amber is cut): teeth and eggs protect DNA well, footprints are only an imprint in rock.
 */
public enum SourceType {
    ROCK("rock", 1.0f),
    BONE("bone", 0.85f),
    TOOTH("tooth", 0.95f),
    FOOTPRINT("footprint", 0.25f),
    EGG("egg", 1.1f),
    EGGSHELL("eggshell", 0.7f),
    COPROLITE("coprolite", 0.5f),
    SKIN_FEATHER("skin_feather", 1.0f),
    AMBER_MOSQUITO("amber_mosquito", 0.95f),
    AMBER_INSECT("amber_insect", 0.5f),
    AMBER_EMPTY("amber_empty", 0.0f);

    public final String id;
    public final float dnaFactor;

    SourceType(String id, float dnaFactor) {
        this.id = id;
        this.dnaFactor = dnaFactor;
    }

    public String translationKey() {
        return "source.ingen_genes." + id;
    }

    public boolean isAmber() {
        return this == AMBER_MOSQUITO || this == AMBER_INSECT || this == AMBER_EMPTY;
    }

    public static SourceType byId(String id) {
        for (SourceType s : values()) {
            if (s.id.equals(id)) return s;
        }
        return ROCK;
    }
}
