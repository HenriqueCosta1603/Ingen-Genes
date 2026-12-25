package com.ingen.ingengenes.client.renderer;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import org.jetbrains.annotations.Nullable;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;

/** The frill full of blood (NewDinos.blushes): a second picture, empty but for the skin over the openings, fades in over the first and throbs. */
class BlushLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    BlushLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void render(PoseStack pose, T animatable, BakedGeoModel model, @Nullable RenderType type, MultiBufferSource buffers, @Nullable VertexConsumer buffer,
                       float partialTick, int packedLight, int packedOverlay) {
        if (!(animatable instanceof BaseDinoEntity dino) || dino.isInvisible()) return;
        float full = dino.blush(partialTick);
        if (full <= 0.01F) return;
        full *= 0.93F + 0.07F * Mth.sin((dino.tickCount + partialTick) * 0.45F); // the beat of the heart
        ResourceLocation skin = dino.getActiveTexture();
        RenderType over = RenderType.entityTranslucent(skin.withPath(p -> p.substring(0, p.lastIndexOf('/')) + "/blush" + p.substring(p.lastIndexOf('/'))));
        getRenderer().reRender(model, pose, buffers, animatable, over, buffers.getBuffer(over), partialTick, packedLight, packedOverlay, (int) (Mth.clamp(full, 0.0F, 1.0F) * 255.0F) << 24 | 0xFFFFFF);
    }
}
