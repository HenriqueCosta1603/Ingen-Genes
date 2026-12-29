package com.ingen.ingengenes.fabric;

import com.ingen.ingengenes.client.gui.LabMachineScreen;
import com.ingen.ingengenes.client.gui.LabStorageScreen;
import com.ingen.ingengenes.registry.LabRegistries;
import dev.architectury.registry.menu.MenuRegistry;
import com.ingen.ingengenes.client.renderer.DinoEntityRenderer;
import com.ingen.ingengenes.client.vanilla.VanillaRenderers;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.registry.ModRegistries;
import net.fabricmc.api.ClientModInitializer;
import com.ingen.ingengenes.client.DinoEggColors;
import com.ingen.ingengenes.client.gui.IncubatorScreen;
import com.ingen.ingengenes.client.machine.MachineClient;
import com.ingen.ingengenes.client.machine.MachineItemRenderer;
import com.ingen.ingengenes.registry.IncubationRegistries;
import dev.architectury.registry.client.rendering.BlockEntityRendererRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.BuiltinItemRendererRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.ColorProviderRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;

public final class InGenGenesFabricClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        VanillaRenderers.register(EntityRendererRegistry::register); // 2.0.80: the game's own animals
        EntityRendererRegistry.register(ModRegistries.VELOCIRAPTOR.get(), DinoEntityRenderer.<BaseDinoEntity>of("velociraptor"));
        EntityRendererRegistry.register(ModRegistries.DEINONYCHUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("deinonychus"));
        EntityRendererRegistry.register(ModRegistries.GALLIMIMUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("gallimimus"));
        EntityRendererRegistry.register(ModRegistries.DILOPHOSAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("dilophosaurus"));
        EntityRendererRegistry.register(ModRegistries.TYRANNOSAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("tyrannosaurus"));
        EntityRendererRegistry.register(ModRegistries.SPINOSAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("spinosaurus"));
        EntityRendererRegistry.register(ModRegistries.TRICERATOPS.get(), DinoEntityRenderer.<BaseDinoEntity>of("triceratops"));
        EntityRendererRegistry.register(ModRegistries.BRACHIOSAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("brachiosaurus"));
        EntityRendererRegistry.register(ModRegistries.STEGOSAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("stegosaurus"));
        EntityRendererRegistry.register(ModRegistries.ANKYLOSAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("ankylosaurus"));
        EntityRendererRegistry.register(ModRegistries.PTERANODON.get(), DinoEntityRenderer.<com.ingen.ingengenes.entity.BaseDinoEntity>of("pteranodon"));
        EntityRendererRegistry.register(ModRegistries.CARNOTAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("carnotaurus"));
        EntityRendererRegistry.register(ModRegistries.PARASAUROLOPHUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("parasaurolophus"));
        EntityRendererRegistry.register(ModRegistries.PACHYCEPHALOSAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("pachycephalosaurus"));
        EntityRendererRegistry.register(ModRegistries.COMPSOGNATHUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("compsognathus"));
        EntityRendererRegistry.register(ModRegistries.MICRORAPTOR.get(), DinoEntityRenderer.<BaseDinoEntity>of("microraptor"));
        // 2.0.19
        for (var dino : ModRegistries.DINOS_2_0_19) {
            EntityRendererRegistry.register(dino.get(), DinoEntityRenderer.<BaseDinoEntity>of(dino.getId().getPath()));
        }
        ModRegistries.NEW_DINOS.forEach((id, type) -> EntityRendererRegistry.register(type.get(), DinoEntityRenderer.<BaseDinoEntity>of(id)));
        ModRegistries.GENE_ANIMALS.forEach((animal, type) -> EntityRendererRegistry.register(type.get(),
                DinoEntityRenderer.<com.ingen.ingengenes.entity.GeneAnimalEntity>of(animal.id)));

        // 2.0.10: GUIs of the DNA lab machines and storage
        MenuRegistry.registerScreenFactory(LabRegistries.CLEANING_TABLE_MENU.get(), LabMachineScreen::new);
        MenuRegistry.registerScreenFactory(LabRegistries.CATALOG_TABLE_MENU.get(), LabMachineScreen::new); // 2.0.13
        MenuRegistry.registerScreenFactory(LabRegistries.GRINDER_MENU.get(), LabMachineScreen::new);
        MenuRegistry.registerScreenFactory(LabRegistries.AMBER_CUTTER_MENU.get(), LabMachineScreen::new);
        MenuRegistry.registerScreenFactory(LabRegistries.EXTRACTOR_MENU.get(), LabMachineScreen::new);
        MenuRegistry.registerScreenFactory(LabRegistries.CENTRIFUGE_MENU.get(), LabMachineScreen::new);
        MenuRegistry.registerScreenFactory(LabRegistries.SEQUENCER_MENU.get(), LabMachineScreen::new);
        MenuRegistry.registerScreenFactory(LabRegistries.FRIDGE_MENU.get(), LabStorageScreen::new);
        MenuRegistry.registerScreenFactory(LabRegistries.ARCHIVE_MENU.get(), LabStorageScreen::new);

        // 2.0.12: embryo calcifier, incubators (GUI, eggs inside, see-through hood) and egg colours
        MenuRegistry.registerScreenFactory(LabRegistries.CALCIFIER_MENU.get(), LabMachineScreen::new);
        MenuRegistry.registerScreenFactory(LabRegistries.SPLICER_MENU.get(), LabMachineScreen::new);
        MenuRegistry.registerScreenFactory(LabRegistries.PURIFIER_MENU.get(), LabMachineScreen::new); // 2.0.19
        // 2.0.20: genetic engineering machines
        MenuRegistry.registerScreenFactory(com.ingen.ingengenes.registry.GeneLabRegistries.WORKBENCH_MENU.get(), com.ingen.ingengenes.client.gui.GeneMachineScreen::new);
        MenuRegistry.registerScreenFactory(com.ingen.ingengenes.registry.GeneLabRegistries.SYNTHESIZER_MENU.get(), com.ingen.ingengenes.client.gui.GeneMachineScreen::new);
        MenuRegistry.registerScreenFactory(com.ingen.ingengenes.registry.GeneLabRegistries.CLONING_TANK_MENU.get(), com.ingen.ingengenes.client.gui.GeneMachineScreen::new);
        MenuRegistry.registerScreenFactory(com.ingen.ingengenes.registry.GeneLabRegistries.COMPOSER_MENU.get(), com.ingen.ingengenes.client.gui.GeneMachineScreen::new);
        MenuRegistry.registerScreenFactory(com.ingen.ingengenes.registry.GeneLabRegistries.MUTATION_MENU.get(), com.ingen.ingengenes.client.gui.GeneMachineScreen::new);
        MenuRegistry.registerScreenFactory(com.ingen.ingengenes.registry.GeneLabRegistries.ANALYZER_MENU.get(), com.ingen.ingengenes.client.gui.GeneMachineScreen::new);
        MenuRegistry.registerScreenFactory(com.ingen.ingengenes.registry.GeneLabRegistries.RACE_MENU.get(), com.ingen.ingengenes.client.gui.GeneMachineScreen::new);
        MenuRegistry.registerScreenFactory(com.ingen.ingengenes.registry.GeneLabRegistries.GENE_BANK_MENU.get(), LabStorageScreen::new);
        MenuRegistry.registerScreenFactory(IncubationRegistries.INCUBATOR_SMALL_MENU.get(), IncubatorScreen::new);
        MenuRegistry.registerScreenFactory(IncubationRegistries.INCUBATOR_MEDIUM_MENU.get(), IncubatorScreen::new);
        MenuRegistry.registerScreenFactory(IncubationRegistries.INCUBATOR_LARGE_MENU.get(), IncubatorScreen::new);
        // 2.0.68: machines, storage and incubators (block and item)
        net.fabricmc.fabric.api.blockrenderlayer.v1.BlockRenderLayerMap.INSTANCE.putBlock(com.ingen.ingengenes.track.TrackRegistries.FOOTPRINT.get(), net.minecraft.client.renderer.RenderType.translucent()); // NeoForge reads it from the model
        MachineClient.registerRenderers(BlockEntityRendererRegistry::register);
        for (var item : MachineItemRenderer.items()) {
            BuiltinItemRendererRegistry.INSTANCE.register(item, (stack, mode, pose, buffers, light, overlay) ->
                    MachineItemRenderer.render(stack, pose, buffers, light, overlay));
        }
        // 2.0.23: toys
        BlockEntityRendererRegistry.register(com.ingen.ingengenes.toy.ToyRegistries.HANGING_LOG_BE.get(),
                com.ingen.ingengenes.client.renderer.HangingLogRenderer::new);
        EntityRendererRegistry.register(com.ingen.ingengenes.entity.FallingTree.TYPE.get(), com.ingen.ingengenes.client.renderer.FallingTreeRenderer::new);
        EntityRendererRegistry.register(com.ingen.ingengenes.toy.ToyRegistries.TOY_BALL_ENTITY.get(),
                ctx -> new net.minecraft.client.renderer.entity.ThrownItemRenderer<>(ctx, 1.6F, false));
        ColorProviderRegistry.ITEM.register(DinoEggColors::color, IncubationRegistries.DINO_EGG_SMALL.get(),
                IncubationRegistries.DINO_EGG_MEDIUM.get(), IncubationRegistries.DINO_EGG_LARGE.get());
        ColorProviderRegistry.ITEM.register(com.ingen.ingengenes.item.AnimalSampleItem::fillColor, LabRegistries.ANIMAL_SAMPLE.get(),
                LabRegistries.ANIMAL_DNA.get(), LabRegistries.ANIMAL_GENES.get());
        // 2.0.22: DNA vials change colour with purity
        ColorProviderRegistry.ITEM.register(com.ingen.ingengenes.item.SampleItem::liquidColor, LabRegistries.CRUDE_DNA.get(),
                LabRegistries.PURIFIED_DNA.get(), LabRegistries.DNA_SAMPLE.get());
    }
}
