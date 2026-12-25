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

/** The dust of the last bath (NewDinos.dusts): a grey picture over the coat, in the colour of the ground it came from. */
class DustLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    DustLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void render(PoseStack pose, T animatable, BakedGeoModel model, @Nullable RenderType type, MultiBufferSource buffers, @Nullable VertexConsumer buffer,
                       float partialTick, int packedLight, int packedOverlay) {
        if (!(animatable instanceof BaseDinoEntity dino) || dino.isInvisible()) return;
        float thick = dino.dustShown();
        if (thick <= 0.02F) return;
        RenderType over = RenderType.entityTranslucent(ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/" + dino.speciesId() + "/dust/" + (dino.isMale() ? "male" : "female") + ".png"));
        getRenderer().reRender(model, pose, buffers, animatable, over, buffers.getBuffer(over), partialTick, packedLight, packedOverlay, (int) (thick * 220.0F) << 24 | dino.dustTone());
    }
}
