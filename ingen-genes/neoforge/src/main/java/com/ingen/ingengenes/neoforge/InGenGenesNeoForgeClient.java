package com.ingen.ingengenes.neoforge;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.client.gui.LabMachineScreen;
import com.ingen.ingengenes.client.gui.LabStorageScreen;
import com.ingen.ingengenes.registry.LabRegistries;
import com.ingen.ingengenes.client.renderer.DinoEntityRenderer;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.registry.ModRegistries;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterColorHandlersEvent;
import com.ingen.ingengenes.client.DinoEggColors;
import com.ingen.ingengenes.client.gui.IncubatorScreen;
import com.ingen.ingengenes.client.machine.MachineClient;
import com.ingen.ingengenes.client.machine.MachineItemRenderer;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.client.extensions.common.IClientItemExtensions;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;
import com.ingen.ingengenes.registry.IncubationRegistries;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;

@EventBusSubscriber(modid = InGenGenes.MOD_ID, value = Dist.CLIENT, bus = EventBusSubscriber.Bus.MOD)
public final class InGenGenesNeoForgeClient {
    private InGenGenesNeoForgeClient() {}

    /** 2.0.10: GUIs of the DNA lab machines and storage. */
    @SubscribeEvent
    public static void registerScreens(RegisterMenuScreensEvent event) {
        event.register(LabRegistries.CLEANING_TABLE_MENU.get(), LabMachineScreen::new);
        event.register(LabRegistries.CATALOG_TABLE_MENU.get(), LabMachineScreen::new); // 2.0.13
        event.register(LabRegistries.GRINDER_MENU.get(), LabMachineScreen::new);
        event.register(LabRegistries.AMBER_CUTTER_MENU.get(), LabMachineScreen::new);
        event.register(LabRegistries.EXTRACTOR_MENU.get(), LabMachineScreen::new);
        event.register(LabRegistries.CENTRIFUGE_MENU.get(), LabMachineScreen::new);
        event.register(LabRegistries.SEQUENCER_MENU.get(), LabMachineScreen::new);
        event.register(LabRegistries.FRIDGE_MENU.get(), LabStorageScreen::new);
        event.register(LabRegistries.ARCHIVE_MENU.get(), LabStorageScreen::new);
        // 2.0.12
        event.register(LabRegistries.CALCIFIER_MENU.get(), LabMachineScreen::new);
        event.register(LabRegistries.SPLICER_MENU.get(), LabMachineScreen::new);
        event.register(LabRegistries.PURIFIER_MENU.get(), LabMachineScreen::new); // 2.0.19
        // 2.0.20: genetic engineering machines
        event.register(com.ingen.ingengenes.registry.GeneLabRegistries.WORKBENCH_MENU.get(), com.ingen.ingengenes.client.gui.GeneMachineScreen::new);
        event.register(com.ingen.ingengenes.registry.GeneLabRegistries.SYNTHESIZER_MENU.get(), com.ingen.ingengenes.client.gui.GeneMachineScreen::new);
        event.register(com.ingen.ingengenes.registry.GeneLabRegistries.CLONING_TANK_MENU.get(), com.ingen.ingengenes.client.gui.GeneMachineScreen::new);
        event.register(com.ingen.ingengenes.registry.GeneLabRegistries.COMPOSER_MENU.get(), com.ingen.ingengenes.client.gui.GeneMachineScreen::new);
        event.register(com.ingen.ingengenes.registry.GeneLabRegistries.MUTATION_MENU.get(), com.ingen.ingengenes.client.gui.GeneMachineScreen::new);
        event.register(com.ingen.ingengenes.registry.GeneLabRegistries.ANALYZER_MENU.get(), com.ingen.ingengenes.client.gui.GeneMachineScreen::new);
        event.register(com.ingen.ingengenes.registry.GeneLabRegistries.RACE_MENU.get(), com.ingen.ingengenes.client.gui.GeneMachineScreen::new);
        event.register(com.ingen.ingengenes.registry.GeneLabRegistries.GENE_BANK_MENU.get(), LabStorageScreen::new);
        event.register(IncubationRegistries.INCUBATOR_SMALL_MENU.get(), IncubatorScreen::new);
        event.register(IncubationRegistries.INCUBATOR_MEDIUM_MENU.get(), IncubatorScreen::new);
        event.register(IncubationRegistries.INCUBATOR_LARGE_MENU.get(), IncubatorScreen::new);
    }

    /** 2.0.12: egg shell / speckle colours by species. */
    /** 2.0.68: machine items show the machine itself. */
    @SubscribeEvent
    public static void registerItemRenderers(RegisterClientExtensionsEvent event) {
        event.registerItem(new IClientItemExtensions() {
            private BlockEntityWithoutLevelRenderer renderer;

            @Override
            public BlockEntityWithoutLevelRenderer getCustomRenderer() {
                if (renderer == null) {
                    Minecraft mc = Minecraft.getInstance();
                    renderer = new BlockEntityWithoutLevelRenderer(mc.getBlockEntityRenderDispatcher(), mc.getEntityModels()) {
                        @Override
                        public void renderByItem(ItemStack stack, ItemDisplayContext mode, PoseStack pose, MultiBufferSource buffers,
                                                 int light, int overlay) {
                            MachineItemRenderer.render(stack, pose, buffers, light, overlay);
                        }
                    };
                }
                return renderer;
            }
        }, MachineItemRenderer.items().toArray(new Item[0]));
    }

    @SubscribeEvent
    public static void registerItemColors(RegisterColorHandlersEvent.Item event) {
        event.register(DinoEggColors::color, IncubationRegistries.DINO_EGG_SMALL.get(),
                IncubationRegistries.DINO_EGG_MEDIUM.get(), IncubationRegistries.DINO_EGG_LARGE.get());
        event.register(com.ingen.ingengenes.item.AnimalSampleItem::fillColor, LabRegistries.ANIMAL_SAMPLE.get(),
                LabRegistries.ANIMAL_DNA.get(), LabRegistries.ANIMAL_GENES.get());
        // 2.0.22: DNA vials change colour with purity
        event.register(com.ingen.ingengenes.item.SampleItem::liquidColor, LabRegistries.CRUDE_DNA.get(),
                LabRegistries.PURIFIED_DNA.get(), LabRegistries.DNA_SAMPLE.get());
    }

    @SubscribeEvent
    public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        com.ingen.ingengenes.client.vanilla.VanillaRenderers.register(event::registerEntityRenderer); // 2.0.80: the game's own animals
        event.registerEntityRenderer(ModRegistries.VELOCIRAPTOR.get(), DinoEntityRenderer.<BaseDinoEntity>of("velociraptor"));
        event.registerEntityRenderer(ModRegistries.DEINONYCHUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("deinonychus"));
        event.registerEntityRenderer(ModRegistries.GALLIMIMUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("gallimimus"));
        event.registerEntityRenderer(ModRegistries.DILOPHOSAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("dilophosaurus"));
        event.registerEntityRenderer(ModRegistries.TYRANNOSAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("tyrannosaurus"));
        event.registerEntityRenderer(ModRegistries.SPINOSAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("spinosaurus"));
        event.registerEntityRenderer(ModRegistries.TRICERATOPS.get(), DinoEntityRenderer.<BaseDinoEntity>of("triceratops"));
        event.registerEntityRenderer(ModRegistries.BRACHIOSAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("brachiosaurus"));
        event.registerEntityRenderer(ModRegistries.STEGOSAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("stegosaurus"));
        event.registerEntityRenderer(ModRegistries.ANKYLOSAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("ankylosaurus"));
        event.registerEntityRenderer(ModRegistries.PTERANODON.get(), DinoEntityRenderer.<com.ingen.ingengenes.entity.BaseDinoEntity>of("pteranodon"));
        event.registerEntityRenderer(ModRegistries.CARNOTAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("carnotaurus"));
        event.registerEntityRenderer(ModRegistries.PARASAUROLOPHUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("parasaurolophus"));
        event.registerEntityRenderer(ModRegistries.PACHYCEPHALOSAURUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("pachycephalosaurus"));
        event.registerEntityRenderer(ModRegistries.COMPSOGNATHUS.get(), DinoEntityRenderer.<BaseDinoEntity>of("compsognathus"));
        event.registerEntityRenderer(ModRegistries.MICRORAPTOR.get(), DinoEntityRenderer.<BaseDinoEntity>of("microraptor"));
        // 2.0.19
        for (var dino : ModRegistries.DINOS_2_0_19) {
            event.registerEntityRenderer(dino.get(), DinoEntityRenderer.<BaseDinoEntity>of(dino.getId().getPath()));
        }
        ModRegistries.NEW_DINOS.forEach((id, type) -> event.registerEntityRenderer(type.get(), DinoEntityRenderer.<BaseDinoEntity>of(id)));
        ModRegistries.GENE_ANIMALS.forEach((animal, type) -> event.registerEntityRenderer(type.get(),
                DinoEntityRenderer.<com.ingen.ingengenes.entity.GeneAnimalEntity>of(animal.id)));
        // 2.0.68: machines, storage and incubators
        MachineClient.registerRenderers(event::registerBlockEntityRenderer);
        // 2.0.23: toys
        event.registerBlockEntityRenderer(com.ingen.ingengenes.toy.ToyRegistries.HANGING_LOG_BE.get(),
                com.ingen.ingengenes.client.renderer.HangingLogRenderer::new);
        event.registerEntityRenderer(com.ingen.ingengenes.entity.FallingTree.TYPE.get(), com.ingen.ingengenes.client.renderer.FallingTreeRenderer::new);
        event.registerEntityRenderer(com.ingen.ingengenes.toy.ToyRegistries.TOY_BALL_ENTITY.get(),
                ctx -> new net.minecraft.client.renderer.entity.ThrownItemRenderer<>(ctx, 1.6F, false));
    }
}
