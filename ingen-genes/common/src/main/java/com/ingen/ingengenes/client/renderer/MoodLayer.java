package com.ingen.ingengenes.client.renderer;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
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

/** 2.0.74: the colours of a chameleon (LivingHabits.moods): whole coats that fade in over the calm one; the last is grey and takes the colour of what the animal sits on. */
class MoodLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    MoodLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void render(PoseStack pose, T animatable, BakedGeoModel model, @Nullable RenderType type, MultiBufferSource buffers, @Nullable VertexConsumer buffer,
                       float partialTick, int packedLight, int packedOverlay) {
        if (!(animatable instanceof GeneAnimalEntity animal) || animal.isInvisible()) return;
        ResourceLocation skin = animal.getActiveTexture();
        for (int i = 0; i < GeneAnimalEntity.MOODS.length; i++) {
            float full = animal.mood(i, partialTick) * (i == 2 ? 0.8F : 1.0F);
            if (full <= 0.02F) continue;
            String mood = GeneAnimalEntity.MOODS[i];
            RenderType over = RenderType.entityTranslucent(skin.withPath(p -> p.substring(0, p.lastIndexOf('/')) + "/" + mood + p.substring(p.lastIndexOf('/'))));
            getRenderer().reRender(model, pose, buffers, animatable, over, buffers.getBuffer(over), partialTick, packedLight, packedOverlay,
                    (int) (Math.min(1.0F, full) * 255.0F) << 24 | (i == 2 ? animal.shade() : 0xFFFFFF));
        }
    }
}
