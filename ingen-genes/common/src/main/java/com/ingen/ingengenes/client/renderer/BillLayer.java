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
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.cache.object.GeoCube;
import software.bernie.geckolib.cache.object.GeoQuad;
import software.bernie.geckolib.cache.object.GeoVertex;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;

import java.util.Map;
import java.util.WeakHashMap;

/** 2.0.77: a thing held in the front of the bill or jaws, for species without a bone of their own for it (GiftLayer): what a crow picked up, what a dinosaur with its wits fetches. */
class BillLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    /** Front end of the lower jaw: height of its upper edge, how far forward, and half its length (blocks). */
    private static final Map<GeoBone, float[]> TIP = new WeakHashMap<>();

    BillLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!bone.getName().equals("jaw") || animatable.isInvisible()) return;
        ItemStack stack = animatable instanceof BaseDinoEntity dino ? dino.carriesByNature() ? ItemStack.EMPTY : dino.gift() : animatable.getMainHandItem();
        if (stack.isEmpty()) return;
        float[] tip = TIP.computeIfAbsent(bone, BillLayer::tip);
        float size = Mth.clamp(tip[2] * 1.5F, 0.35F, 2.4F);
        pose.pushPose();
        pose.translate(0.0F, tip[0], tip[1] + tip[2] * 0.22F);
        pose.mulPose(Axis.XP.rotationDegrees(80.0F));
        pose.mulPose(Axis.ZP.rotationDegrees(45.0F));
        pose.scale(size, size, size);
        Minecraft.getInstance().getItemRenderer().renderStatic(stack, ItemDisplayContext.FIXED, packedLight, OverlayTexture.NO_OVERLAY, pose, buffers, animatable.level(), animatable.getId());
        pose.popPose();
        buffers.getBuffer(type); // back to the animal
    }

    private static float[] tip(GeoBone jaw) {
        float front = Float.MAX_VALUE, back = -Float.MAX_VALUE, top = -Float.MAX_VALUE;
        for (GeoCube c : jaw.getCubes()) for (GeoQuad q : c.quads()) if (q != null) for (GeoVertex v : q.vertices()) {
            front = Math.min(front, v.position().z());
            back = Math.max(back, v.position().z());
        }
        for (GeoCube c : jaw.getCubes()) for (GeoQuad q : c.quads()) if (q != null) for (GeoVertex v : q.vertices()) if (v.position().z() < front + (back - front) * 0.35F) top = Math.max(top, v.position().y());
        return front > back ? new float[]{0.0F, 0.0F, 0.2F} : new float[]{top, front, (back - front) * 0.5F};
    }
}
