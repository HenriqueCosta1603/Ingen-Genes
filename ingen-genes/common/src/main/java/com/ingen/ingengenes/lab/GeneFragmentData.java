package com.ingen.ingengenes.lab;

import com.ingen.ingengenes.genetics.ExtraGene;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import org.jetbrains.annotations.Nullable;

/**
 * 2.0.19: data component of a Gene Fragment (one locus of a living {@link GeneAnimal}). Persistent and synced to the
 * client like every InGen data component (so tooltips show the same letters the server uses).
 *
 * @param animal  GeneAnimal id ("ostrich")
 * @param gene    gene id 100-150, or since 2.0.75 the number of an {@link ExtraGene} of that animal
 * @param letters the 12 letters of that locus
 * @param purity  0-100; below 100 some filler letters may come out foreign when spliced
 */
public record GeneFragmentData(String animal, int gene, String letters, int purity) {
    public static final Codec<GeneFragmentData> CODEC = RecordCodecBuilder.create(i -> i.group(
            Codec.STRING.optionalFieldOf("animal", "ostrich").forGetter(GeneFragmentData::animal),
            Codec.INT.optionalFieldOf("gene", 130).forGetter(GeneFragmentData::gene),
            Codec.STRING.optionalFieldOf("letters", "").forGetter(GeneFragmentData::letters),
            Codec.INT.optionalFieldOf("purity", 85).forGetter(GeneFragmentData::purity)
    ).apply(i, GeneFragmentData::new));

    public static final StreamCodec<ByteBuf, GeneFragmentData> STREAM_CODEC = ByteBufCodecs.fromCodec(CODEC);

    @Nullable
    public GeneAnimal source() {
        return GeneAnimal.byId(animal);
    }

    /** 2.0.75: the extra gene in the vial, or null when it holds one of the six old ones. */
    @Nullable
    public ExtraGene extraGene() {
        return gene < 200 ? null : ExtraGene.byCode(gene);
    }

    /** The same drop of blood read at another gene. */
    public GeneFragmentData at(int code) {
        ExtraGene extra = ExtraGene.byCode(code);
        GeneAnimal from = source();
        if (extra != null) return new GeneFragmentData(animal, code, extra.letters(), purity);
        return from == null ? this : new GeneFragmentData(animal, from.gene, from.locusLetters(), purity);
    }

    /** Locus index 0-5 of {@link #gene}. */
    public int locus() {
        return Math.max(0, Math.min(5, (gene - 100) / 10));
    }

    public static GeneFragmentData of(GeneAnimal animal, int purity) {
        return new GeneFragmentData(animal.id, animal.gene, animal.locusLetters(), Math.max(1, Math.min(100, purity)));
    }
}
