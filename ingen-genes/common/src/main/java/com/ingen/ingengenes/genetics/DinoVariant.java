package com.ingen.ingengenes.genetics;

import com.ingen.ingengenes.InGenGenes;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.BiomeTags;
import net.minecraft.world.level.biome.Biome;

public enum DinoVariant {
    FOREST_130001("forest", "130001"),
    DESERT_130002("desert", "130002"),
    ARCTIC_130003("arctic", "130003");

    private final String key;
    private final String raceCode;

    DinoVariant(String key, String raceCode) {
        this.key = key;
        this.raceCode = raceCode;
    }

    public String getKey() {
        return key;
    }

    public String getRaceCode() {
        return raceCode;
    }

    public static DinoVariant fromBiome(Holder<Biome> biome) {
        if (biome.is(BiomeTags.IS_BADLANDS) || biome.is(BiomeTags.HAS_DESERT_PYRAMID) || biome.is(BiomeTags.IS_SAVANNA)) {
            return DESERT_130002;
        }
        if (biome.is(BiomeTags.IS_TAIGA) || biome.is(BiomeTags.IS_MOUNTAIN) || biome.value().getBaseTemperature() < 0.25f) {
            return ARCTIC_130003;
        }
        return FOREST_130001;
    }

    /**
     * Established texture path convention:
     * textures/entity/<species>/<sex>_<variant>.png
     */
    public ResourceLocation resolveTexture(String speciesId, boolean isMale) {
        String sex = isMale ? "male" : "female";
        return ResourceLocation.fromNamespaceAndPath(
                InGenGenes.MOD_ID,
                "textures/entity/" + speciesId + "/" + sex + "_" + key + ".png"
        );
    }
}
