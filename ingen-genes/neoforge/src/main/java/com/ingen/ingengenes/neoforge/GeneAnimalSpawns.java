package com.ingen.ingengenes.neoforge;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.lab.GeneAnimal;
import com.ingen.ingengenes.registry.ModRegistries;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.Holder;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.MobSpawnSettings;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.common.world.BiomeModifier;
import net.neoforged.neoforge.common.world.ModifiableBiomeInfo;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/**
 * 2.0.74: natural spawns of the gene-donor animals. Architectury registers its biome modifier on NeoForge but ships no
 * data file that switches it on, so nothing it was given ever spawned; this one is switched on by
 * data/ingen_genes/neoforge/biome_modifier/gene_animal_spawns.json.
 */
public final class GeneAnimalSpawns implements BiomeModifier {
    private static final MapCodec<GeneAnimalSpawns> CODEC = MapCodec.unit(GeneAnimalSpawns::new);

    static void register(IEventBus modEventBus) {
        DeferredRegister<MapCodec<? extends BiomeModifier>> serializers =
                DeferredRegister.create(NeoForgeRegistries.Keys.BIOME_MODIFIER_SERIALIZERS, InGenGenes.MOD_ID);
        serializers.register("gene_animal_spawns", () -> CODEC);
        serializers.register(modEventBus);
    }

    @Override
    public void modify(Holder<Biome> biome, Phase phase, ModifiableBiomeInfo.BiomeInfo.Builder builder) {
        if (phase != Phase.ADD) return;
        for (GeneAnimal animal : GeneAnimal.values()) {
            if (animal.biomes.stream().anyMatch(biome::is)) {
                builder.getMobSpawnSettings().addSpawn(animal.aquatic() ? MobCategory.WATER_CREATURE : MobCategory.CREATURE, new MobSpawnSettings.SpawnerData(
                        ModRegistries.GENE_ANIMALS.get(animal).get(), animal.spawnWeight, animal.spawnMin, animal.spawnMax));
            }
        }
    }

    @Override
    public MapCodec<? extends BiomeModifier> codec() {
        return CODEC;
    }
}
