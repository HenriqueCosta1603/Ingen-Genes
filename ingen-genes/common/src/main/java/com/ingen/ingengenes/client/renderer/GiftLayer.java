package com.ingen.ingengenes.client.renderer;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemDisplayContext;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;
import software.bernie.geckolib.util.RenderUtil;

/** What it carries between its teeth (NewDinos.woos, DinoWooGoal; NewDinos.cracks, DinoCrackGoal), crosswise on the bone "gift" of the head. */
class GiftLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private final float size;

    GiftLayer(GeoRenderer<T> renderer, float size) {
        super(renderer);
        this.size = size;
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!bone.getName().equals("gift") || !(animatable instanceof BaseDinoEntity dino) || dino.isInvisible() || dino.gift().isEmpty()) return;
        pose.pushPose();
        RenderUtil.translateAndRotateMatrixForBone(pose, bone);
        pose.mulPose(Axis.XP.rotationDegrees(78.0F));
        pose.mulPose(Axis.ZP.rotationDegrees(45.0F));
        pose.scale(size, size, size);
        Minecraft.getInstance().getItemRenderer().renderStatic(dino.gift(), ItemDisplayContext.FIXED, packedLight, OverlayTexture.NO_OVERLAY, pose, buffers, dino.level(), dino.getId());
        pose.popPose();
        buffers.getBuffer(type); // back to the animal
    }
}
