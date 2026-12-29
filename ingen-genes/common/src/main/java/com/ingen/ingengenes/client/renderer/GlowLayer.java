package com.ingen.ingengenes.client.renderer;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import org.jetbrains.annotations.Nullable;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;

/** 2.0.78: light of its own (texture glow/&lt;sex&gt;_&lt;race&gt;.png): a crystal jelly flashes when something touches it, and shines green in the light of an ultraviolet lamp. */
public class GlowLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    public GlowLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void render(PoseStack pose, T animatable, BakedGeoModel model, @Nullable RenderType type, MultiBufferSource buffers, @Nullable VertexConsumer buffer,
                       float partialTick, int packedLight, int packedOverlay) {
        if (!(animatable instanceof GeneAnimalEntity animal) || animal.isInvisible()) return;
        float full = animal.shine(partialTick);
        if (full <= 0.02F) return;
        ResourceLocation skin = animal.getActiveTexture();
        RenderType over = RenderType.entityTranslucentEmissive(skin.withPath(p -> p.substring(0, p.lastIndexOf('/')) + "/glow" + p.substring(p.lastIndexOf('/'))));
        getRenderer().reRender(model, pose, buffers, animatable, over, buffers.getBuffer(over), partialTick, LightTexture.FULL_BRIGHT, packedOverlay, (int) (Math.min(1.0F, full) * 255.0F) << 24 | 0xFFFFFF);
    }
}
