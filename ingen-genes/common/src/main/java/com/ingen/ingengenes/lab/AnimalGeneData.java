package com.ingen.ingengenes.lab;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import org.jetbrains.annotations.Nullable;

/**
 * 2.0.12: data component of the animal DNA chain (sample -> extracted DNA -> sequenced genes).
 *
 * @param animal entity id ("minecraft:chicken"), see {@link AnimalDonor}
 * @param purity 0-100, lowered a little by each lab step; scales how many gaps the genes fill
 * @param genes  72 letters once sequenced, "" before
 */
public record AnimalGeneData(String animal, int purity, String genes) {
    public static final Codec<AnimalGeneData> CODEC = RecordCodecBuilder.create(i -> i.group(
            Codec.STRING.optionalFieldOf("animal", "minecraft:chicken").forGetter(AnimalGeneData::animal),
            Codec.INT.optionalFieldOf("purity", 90).forGetter(AnimalGeneData::purity),
            Codec.STRING.optionalFieldOf("genes", "").forGetter(AnimalGeneData::genes)
    ).apply(i, AnimalGeneData::new));

    public static final StreamCodec<ByteBuf, AnimalGeneData> STREAM_CODEC = ByteBufCodecs.fromCodec(CODEC);

    @Nullable
    public AnimalDonor donor() {
        return AnimalDonor.byEntity(animal);
    }

    public AnimalGeneData withPurity(int value) {
        return new AnimalGeneData(animal, Math.max(0, Math.min(100, value)), genes);
    }

    public AnimalGeneData withGenes(String strand) {
        return new AnimalGeneData(animal, purity, strand);
    }
}
