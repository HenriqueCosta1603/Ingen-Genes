package com.ingen.ingengenes.client.gene;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.genetics.ExtraGene;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import org.jetbrains.annotations.Nullable;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;

/** 2.0.75: coats of genes that come and go: white in the snow, the colours of a mood, those of the ground, and spots that shine in the dark. */
public class GeneCoatLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    /** Angry, afraid, courting (ExtraTraits.MOOD_*). */
    private static final int[] MOODS = {0xE0402C, 0x4A4C5C, 0x46E0C4};

    public GeneCoatLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void render(PoseStack pose, T animatable, BakedGeoModel model, @Nullable RenderType type, MultiBufferSource buffers, @Nullable VertexConsumer buffer,
                       float partialTick, int packedLight, int packedOverlay) {
        if (!(animatable instanceof BaseDinoEntity dino) || dino.isInvisible() || dino.extraGenes().isEmpty()) return;
        if (dino.hasGene(ExtraGene.WINTER_COAT)) over(GeneSkins.Kind.WINTER, dino.look(BaseDinoEntity.LOOK_WINTER, partialTick), 0xFFFFFF, pose, animatable, model, buffers, partialTick, packedLight, packedOverlay);
        if (dino.hasGene(ExtraGene.MOOD_COLOURS)) for (int i = 0; i < MOODS.length; i++)
            over(GeneSkins.Kind.GREY, dino.look(BaseDinoEntity.LOOK_MOOD + i, partialTick) * 0.62F, MOODS[i], pose, animatable, model, buffers, partialTick, packedLight, packedOverlay);
        if (dino.hasGene(ExtraGene.RNA_EDITING)) {
            over(GeneSkins.Kind.GREY, dino.look(BaseDinoEntity.LOOK_HEAT, partialTick) * 0.62F, 0xF0C274, pose, animatable, model, buffers, partialTick, packedLight, packedOverlay);
            over(GeneSkins.Kind.GREY, dino.look(BaseDinoEntity.LOOK_FROST, partialTick) * 0.66F, 0xD4E6FA, pose, animatable, model, buffers, partialTick, packedLight, packedOverlay);
        }
        if (dino.hasGene(ExtraGene.LIVING_CAMOUFLAGE)) over(GeneSkins.Kind.GREY, dino.look(BaseDinoEntity.LOOK_GROUND, partialTick) * 0.88F, dino.groundColour(), pose, animatable, model, buffers, partialTick, packedLight, packedOverlay);
        if (dino.hasGene(ExtraGene.GREEN_GLOW)) { // green fluorescent protein in every cell: the coat gives back ultraviolet light as green
            float full = dino.look(BaseDinoEntity.LOOK_UV, partialTick);
            if (full > 0.02F) {
                RenderType over = RenderType.entityTranslucentEmissive(GeneSkins.over(dino.getActiveTexture(), getGeoModel().getModelResource(animatable), GeneSkins.Kind.GREY));
                getRenderer().reRender(model, pose, buffers, animatable, over, buffers.getBuffer(over), partialTick, LightTexture.FULL_BRIGHT, packedOverlay, (int) (full * 226.0F) << 24 | 0x3CFF62);
            }
        }
        if (dino.hasGene(ExtraGene.GLOW)) {
            int sky = Math.max(0, LightTexture.sky(packedLight) - dino.level().getSkyDarken()), light = Math.max(LightTexture.block(packedLight), sky);
            if (dino.level().isClientSide && dino.level().getTimeOfDay(partialTick) > 0.27F && dino.level().getTimeOfDay(partialTick) < 0.73F) light = LightTexture.block(packedLight); // the client doesn't keep the darkness of the sky
            float shine = Mth.clamp((12 - light) / 6.0F, 0.0F, 1.0F) * (0.82F + 0.18F * Mth.sin((dino.tickCount + partialTick) * 0.06F));
            if (shine > 0.02F) {
                RenderType over = RenderType.entityTranslucentEmissive(GeneSkins.over(dino.getActiveTexture(), getGeoModel().getModelResource(animatable), GeneSkins.Kind.GLOW));
                getRenderer().reRender(model, pose, buffers, animatable, over, buffers.getBuffer(over), partialTick, LightTexture.FULL_BRIGHT, packedOverlay, (int) (shine * 255.0F) << 24 | 0xFFFFFF);
            }
        }
    }

    private void over(GeneSkins.Kind kind, float full, int colour, PoseStack pose, T animatable, BakedGeoModel model, MultiBufferSource buffers, float partialTick, int light, int overlay) {
        if (full <= 0.02F) return;
        ResourceLocation skin = GeneSkins.over(((BaseDinoEntity) (Object) animatable).getActiveTexture(), getGeoModel().getModelResource(animatable), kind);
        RenderType over = RenderType.entityTranslucent(skin);
        getRenderer().reRender(model, pose, buffers, animatable, over, buffers.getBuffer(over), partialTick, light, overlay, (int) (Math.min(1.0F, full) * 255.0F) << 24 | colour);
    }
}
