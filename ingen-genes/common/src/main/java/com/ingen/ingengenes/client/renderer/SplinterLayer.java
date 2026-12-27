package com.ingen.ingengenes.client.renderer;

import com.ingen.ingengenes.client.model.DinoRenderDefs;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.ai.DinoSplinter;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.toy.ToyRegistries;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.cache.object.GeoCube;
import software.bernie.geckolib.cache.object.GeoQuad;
import software.bernie.geckolib.cache.object.GeoVertex;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;

/** The point of a tail spike (DinoSplinter): hides those that its owner has lost, and draws the one that sticks in the flank of a hunter. */
class SplinterLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private static final String[] BONES = {"l_tip0", "r_tip0", "l_tip1", "r_tip1"};
    /** Length of the point in blocks. */
    private static final float SIZE = 0.8F;
    private final float scale;
    /** The place on the flank of this species, in the space of the bone "body": measured once. */
    private float[] flank;

    SplinterLayer(GeoRenderer<T> renderer, String species) {
        super(renderer);
        this.scale = DinoRenderDefs.renderScale(species);
    }

    @Override
    public void preRender(PoseStack pose, T animatable, BakedGeoModel model, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!(animatable instanceof BaseDinoEntity dino)) return;
        for (int i = 0; i < BONES.length; i++) {
            boolean gone = (dino.splinters() & 1 << i) != 0;
            model.getBone(BONES[i]).ifPresent(b -> b.setHidden(gone));
        }
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!bone.getName().equals("body") || !(animatable instanceof BaseDinoEntity dino) || (dino.splinters() & DinoSplinter.STUCK) == 0 || dino.isInvisible()) return;
        if (flank == null) flank = measure(bone);
        float size = SIZE / scale;
        pose.pushPose();
        pose.translate(flank[0], flank[1], flank[2]);
        pose.mulPose(Axis.YP.rotationDegrees(24.0F));
        pose.mulPose(Axis.ZP.rotationDegrees(-6.0F)); // the picture runs from the root at the lower left to the broken end at the upper right
        pose.scale(size, size, size);
        pose.translate(0.25F, 0.25F, 0.0F);
        Minecraft.getInstance().getItemRenderer().renderStatic(new ItemStack(ToyRegistries.SPIKE_TIP.get()), ItemDisplayContext.NONE, packedLight, OverlayTexture.NO_OVERLAY, pose, buffers, dino.level(), dino.getId());
        pose.popPose();
        buffers.getBuffer(type); // back to the animal
    }

    /** The outermost spot of the trunk in the rear half of the body. */
    private static float[] measure(GeoBone bone) {
        float x = 0.0F, y = 0.0F, z = 0.0F;
        for (GeoCube cube : bone.getCubes()) {
            float cx = 0.0F, cy = 0.0F, cz = 0.0F, out = 0.0F;
            int n = 0;
            for (GeoQuad quad : cube.quads()) {
                if (quad == null) continue;
                for (GeoVertex v : quad.vertices()) {
                    cx += v.position().x();
                    cy += v.position().y();
                    cz += v.position().z();
                    n++;
                }
            }
            if (n == 0) continue;
            org.joml.Vector3f mid = new org.joml.Vector3f(cx / n, cy / n, cz / n);
            out = mid.x() + (float) cube.size().x() / 32.0F;
            if (cube.size().y() * cube.size().z() < 12.0D || out <= x) continue; // no buttons, no spines
            x = out;
            y = mid.y() + (float) cube.size().y() / 38.0F; // high up, where the legs do not cover it
            z = mid.z();
        }
        return new float[]{x * 0.8F, y, z};
    }
}
