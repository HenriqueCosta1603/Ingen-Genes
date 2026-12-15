package com.ingen.ingengenes.genetics;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.util.RandomSource;

import java.util.ArrayList;
import java.util.List;

/**
 * 2.0.12: rare visible mutations. They tint the skin/feathers (renderer) and nudge one attribute.
 * Chance per hatchling: {@link GeneticInheritance#VISIBLE_MUTATION_CHANCE}.
 * <p>2.0.21: every mutation has a {@link Severity}: colour changes are mild, size changes moderate, and the
 * aberrations (lab accidents, or a genetically stressed egg) deform the body, cost health and fertility and make
 * the animal behave strangely (see {@code BaseDinoEntity#aberrantBehaviour}).
 */
public enum DinoMutation {
    NONE("", 0xFFFFFF, 0.0D, 0.0D, Severity.NONE),
    /** Excess black pigment: darker, a little tougher. */
    MELANISTIC("melanistic", 0x5A5A5A, 0.10D, 0.0D, Severity.MILD),
    /** Excess red pigment. */
    ERYTHRISTIC("erythristic", 0xFFB4A0, 0.0D, 0.05D, Severity.MILD),
    /** Yellow pigment instead of brown. */
    XANTHIC("xanthic", 0xFFF0A0, 0.0D, 0.05D, Severity.MILD),
    /** Pale, washed-out colours; weaker. */
    HYPOMELANISTIC("hypomelanistic", 0xF0E6DC, -0.10D, 0.0D, Severity.MILD),
    /** Grows bigger than its parents. */
    GIGANTISM("gigantism", 0xFFFFFF, 0.15D, -0.05D, Severity.MODERATE),
    /** Stays small, but quick. */
    DWARFISM("dwarfism", 0xFFFFFF, -0.10D, 0.10D, Severity.MODERATE),
    /** 2.0.20: genetic aberration (unstable hybrid or a failed Mutation Chamber run): sickly green, bigger, slower. */
    ABERRANT("aberrant", 0xB4E6A0, 0.10D, -0.08D, Severity.ABERRATION),
    /** 2.0.21: one side of the body grew more than the other (rendered wider than it is long). */
    ASYMMETRIC("asymmetric", 0xDCD2B4, -0.15D, -0.10D, Severity.ABERRATION),
    /** 2.0.21: no feathers / scales over large patches: pink, exposed skin. */
    FEATHERLESS("featherless", 0xFFBEAA, -0.20D, 0.0D, Severity.ABERRATION),
    /** 2.0.21: malformed skull, the head is drawn much bigger. */
    DEFORMED_SKULL("deformed_skull", 0xE6DCC8, -0.10D, -0.05D, Severity.ABERRATION);

    public final String id;
    /** Multiplied with the texture colour (0xFFFFFF = no change). */
    public final int tint;
    /** Extra health (fraction). Gigantism / dwarfism also change the size (see {@link #sizeBonus()}). */
    public final double healthBonus;
    public final double speedBonus;
    public final Severity severity;

    DinoMutation(String id, int tint, double healthBonus, double speedBonus, Severity severity) {
        this.id = id;
        this.tint = tint;
        this.healthBonus = healthBonus;
        this.speedBonus = speedBonus;
        this.severity = severity;
    }

    /** 2.0.21: how bad a mutation is. Stress can push a mutation one level up when the egg hatches. */
    public enum Severity {
        NONE("none", ChatFormatting.GRAY, 0),
        MILD("mild", ChatFormatting.GREEN, 3),
        MODERATE("moderate", ChatFormatting.GOLD, 8),
        ABERRATION("aberration", ChatFormatting.DARK_RED, 15);

        public final String id;
        public final ChatFormatting color;
        /** Genetic stress this severity adds to an egg made from the sample (or to the eggs of a parent). */
        public final int stress;

        Severity(String id, ChatFormatting color, int stress) {
            this.id = id;
            this.color = color;
            this.stress = stress;
        }

        public String translationKey() {
            return "severity.ingen_genes." + id;
        }

        public Severity next() {
            return this == NONE ? MILD : this == MILD ? MODERATE : ABERRATION;
        }
    }

    public boolean isAberration() {
        return severity == Severity.ABERRATION;
    }

    public double sizeBonus() {
        return this == GIGANTISM ? 0.18D : this == DWARFISM ? -0.18D : this == ABERRANT ? 0.10D : 0.0D;
    }

    /** 2.0.21: extra horizontal scale of the rendered body, {x, z} (asymmetric aberration only). */
    public float[] bodyScaleXZ() {
        return this == ASYMMETRIC ? new float[]{1.18F, 0.86F} : new float[]{1.0F, 1.0F};
    }

    /** 2.0.21: head bone scale (deformed skull aberration). */
    public float headScale() {
        return this == DEFORMED_SKULL ? 1.45F : 1.0F;
    }

    public String translationKey() {
        return "mutation.ingen_genes." + (this == NONE ? "none" : id);
    }

    /** "Melanistic (mild)", coloured by severity; just "None" without a mutation. */
    public MutableComponent describe() {
        if (this == NONE) return Component.translatable(translationKey());
        return Component.translatable("mutation.ingen_genes.with_severity", Component.translatable(translationKey()),
                Component.translatable(severity.translationKey())).withStyle(severity.color);
    }

    public static DinoMutation byId(String id) {
        if (id == null || id.isEmpty()) return NONE;
        for (DinoMutation m : values()) {
            if (m.id.equals(id)) return m;
        }
        return NONE;
    }

    /** A random mutation of the given severity (NONE for {@link Severity#NONE}). */
    public static DinoMutation random(Severity severity, RandomSource random) {
        List<DinoMutation> pool = new ArrayList<>();
        for (DinoMutation m : values()) {
            if (m.severity == severity) pool.add(m);
        }
        return pool.isEmpty() ? NONE : pool.get(random.nextInt(pool.size()));
    }

    /** 2.0.21: one severity level worse (none -> mild -> moderate -> aberration); an aberration stays as it is. */
    public DinoMutation escalate(RandomSource random) {
        return isAberration() ? this : random(severity.next(), random);
    }
}
