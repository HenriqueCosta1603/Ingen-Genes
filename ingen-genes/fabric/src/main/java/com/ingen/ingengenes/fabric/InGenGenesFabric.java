package com.ingen.ingengenes.fabric;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.registry.ModRegistries;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.biome.v1.BiomeModifications;
import net.fabricmc.fabric.api.biome.v1.BiomeSelectors;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.levelgen.GenerationStep;

public final class InGenGenesFabric implements ModInitializer {
    @Override
    public void onInitialize() {
        InGenGenes.init();
        FabricDefaultAttributeRegistry.register(ModRegistries.VELOCIRAPTOR.get(), BaseDinoEntity.attributesFor("velociraptor"));
        FabricDefaultAttributeRegistry.register(ModRegistries.DEINONYCHUS.get(), BaseDinoEntity.attributesFor("deinonychus"));
        FabricDefaultAttributeRegistry.register(ModRegistries.GALLIMIMUS.get(), BaseDinoEntity.attributesFor("gallimimus"));
        FabricDefaultAttributeRegistry.register(ModRegistries.DILOPHOSAURUS.get(), BaseDinoEntity.attributesFor("dilophosaurus"));
        FabricDefaultAttributeRegistry.register(ModRegistries.TYRANNOSAURUS.get(), BaseDinoEntity.attributesFor("tyrannosaurus"));
        FabricDefaultAttributeRegistry.register(ModRegistries.SPINOSAURUS.get(), BaseDinoEntity.attributesFor("spinosaurus"));
        FabricDefaultAttributeRegistry.register(ModRegistries.TRICERATOPS.get(), BaseDinoEntity.attributesFor("triceratops"));
        FabricDefaultAttributeRegistry.register(ModRegistries.BRACHIOSAURUS.get(), BaseDinoEntity.attributesFor("brachiosaurus"));
        FabricDefaultAttributeRegistry.register(ModRegistries.STEGOSAURUS.get(), BaseDinoEntity.attributesFor("stegosaurus"));
        FabricDefaultAttributeRegistry.register(ModRegistries.ANKYLOSAURUS.get(), BaseDinoEntity.attributesFor("ankylosaurus"));
        FabricDefaultAttributeRegistry.register(ModRegistries.PTERANODON.get(), com.ingen.ingengenes.entity.BaseDinoEntity.attributesFor("pteranodon"));
        FabricDefaultAttributeRegistry.register(ModRegistries.CARNOTAURUS.get(), BaseDinoEntity.attributesFor("carnotaurus"));
        FabricDefaultAttributeRegistry.register(ModRegistries.PARASAUROLOPHUS.get(), BaseDinoEntity.attributesFor("parasaurolophus"));
        FabricDefaultAttributeRegistry.register(ModRegistries.PACHYCEPHALOSAURUS.get(), BaseDinoEntity.attributesFor("pachycephalosaurus"));
        FabricDefaultAttributeRegistry.register(ModRegistries.COMPSOGNATHUS.get(), BaseDinoEntity.attributesFor("compsognathus"));
        FabricDefaultAttributeRegistry.register(ModRegistries.MICRORAPTOR.get(), BaseDinoEntity.attributesFor("microraptor"));
        // 2.0.19
        for (var dino : ModRegistries.DINOS_2_0_19) {
            FabricDefaultAttributeRegistry.register(dino.get(), BaseDinoEntity.attributesFor(dino.getId().getPath()));
        }
        ModRegistries.NEW_DINOS.forEach((id, type) -> FabricDefaultAttributeRegistry.register(type.get(), BaseDinoEntity.attributesFor(id)));
        ModRegistries.GENE_ANIMALS.forEach((animal, type) ->
                FabricDefaultAttributeRegistry.register(type.get(), com.ingen.ingengenes.entity.GeneAnimalEntity.attributesFor(animal)));

        BiomeModifications.addFeature(
                BiomeSelectors.foundInOverworld(),
                GenerationStep.Decoration.UNDERGROUND_ORES,
                ResourceKey.create(Registries.PLACED_FEATURE, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "amber_ore_placed"))
        );
        BiomeModifications.addFeature(
                BiomeSelectors.foundInOverworld(),
                GenerationStep.Decoration.UNDERGROUND_ORES,
                ResourceKey.create(Registries.PLACED_FEATURE, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "fossil_ore_placed"))
        );
    }
}
