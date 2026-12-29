package com.ingen.ingengenes.neoforge;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.registry.ModRegistries;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;

@Mod(InGenGenes.MOD_ID)
public final class InGenGenesNeoForge {
    public InGenGenesNeoForge(IEventBus modEventBus) {
        InGenGenes.init();
        GeneAnimalSpawns.register(modEventBus);
        // CRITICAL: EntityAttributeCreationEvent MUST be registered on the MOD event bus!
        modEventBus.addListener(this::registerAttributes);
    }

    private void registerAttributes(EntityAttributeCreationEvent event) {
        event.put(ModRegistries.VELOCIRAPTOR.get(), BaseDinoEntity.attributesFor("velociraptor").build());
        event.put(ModRegistries.DEINONYCHUS.get(), BaseDinoEntity.attributesFor("deinonychus").build());
        event.put(ModRegistries.GALLIMIMUS.get(), BaseDinoEntity.attributesFor("gallimimus").build());
        event.put(ModRegistries.DILOPHOSAURUS.get(), BaseDinoEntity.attributesFor("dilophosaurus").build());
        event.put(ModRegistries.TYRANNOSAURUS.get(), BaseDinoEntity.attributesFor("tyrannosaurus").build());
        event.put(ModRegistries.SPINOSAURUS.get(), BaseDinoEntity.attributesFor("spinosaurus").build());
        event.put(ModRegistries.TRICERATOPS.get(), BaseDinoEntity.attributesFor("triceratops").build());
        event.put(ModRegistries.BRACHIOSAURUS.get(), BaseDinoEntity.attributesFor("brachiosaurus").build());
        event.put(ModRegistries.STEGOSAURUS.get(), BaseDinoEntity.attributesFor("stegosaurus").build());
        event.put(ModRegistries.ANKYLOSAURUS.get(), BaseDinoEntity.attributesFor("ankylosaurus").build());
        event.put(ModRegistries.PTERANODON.get(), com.ingen.ingengenes.entity.BaseDinoEntity.attributesFor("pteranodon").build());
        event.put(ModRegistries.CARNOTAURUS.get(), BaseDinoEntity.attributesFor("carnotaurus").build());
        event.put(ModRegistries.PARASAUROLOPHUS.get(), BaseDinoEntity.attributesFor("parasaurolophus").build());
        event.put(ModRegistries.PACHYCEPHALOSAURUS.get(), BaseDinoEntity.attributesFor("pachycephalosaurus").build());
        event.put(ModRegistries.COMPSOGNATHUS.get(), BaseDinoEntity.attributesFor("compsognathus").build());
        event.put(ModRegistries.MICRORAPTOR.get(), BaseDinoEntity.attributesFor("microraptor").build());
        // 2.0.19
        for (var dino : ModRegistries.DINOS_2_0_19) {
            event.put(dino.get(), BaseDinoEntity.attributesFor(dino.getId().getPath()).build());
        }
        ModRegistries.NEW_DINOS.forEach((id, type) -> event.put(type.get(), BaseDinoEntity.attributesFor(id).build()));
        ModRegistries.GENE_ANIMALS.forEach((animal, type) ->
                event.put(type.get(), com.ingen.ingengenes.entity.GeneAnimalEntity.attributesFor(animal).build()));
    }
}
