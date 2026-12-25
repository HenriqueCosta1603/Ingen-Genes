package com.ingen.ingengenes.client.renderer;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import org.jetbrains.annotations.Nullable;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;

/** Healed bites on the face (NewDinos.scars): one more picture over the coat, by how often it was bitten. */
class ScarLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    ScarLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void render(PoseStack pose, T animatable, BakedGeoModel model, @Nullable RenderType type, MultiBufferSource buffers, @Nullable VertexConsumer buffer,
                       float partialTick, int packedLight, int packedOverlay) {
        if (!(animatable instanceof BaseDinoEntity dino) || dino.isInvisible() || dino.scars() <= 0) return;
        RenderType over = RenderType.entityTranslucent(ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/" + dino.speciesId() + "/scar/" + dino.scars() + ".png"));
        getRenderer().reRender(model, pose, buffers, animatable, over, buffers.getBuffer(over), partialTick, packedLight, packedOverlay, 0xFFFFFFFF);
    }
}
