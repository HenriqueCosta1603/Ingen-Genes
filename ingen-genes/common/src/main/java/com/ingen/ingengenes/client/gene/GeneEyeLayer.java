package com.ingen.ingengenes.client.gene;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.genetics.ExtraGene;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import org.joml.Vector3f;
import software.bernie.geckolib.animation.Animation;
import software.bernie.geckolib.animation.keyframe.BoneAnimation;
import software.bernie.geckolib.animation.keyframe.Keyframe;
import software.bernie.geckolib.cache.GeckoLibCache;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.cache.object.GeoCube;
import software.bernie.geckolib.cache.object.GeoQuad;
import software.bernie.geckolib.cache.object.GeoVertex;
import software.bernie.geckolib.loading.object.BakedAnimations;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;
import software.bernie.geckolib.util.RenderUtil;

import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/** 2.0.77: the amber eyes of an eagle (ExtraGene.EAGLE_EYE). They sit where the closed lid of the species comes to lie, and are gone while it is shut. */
public class GeneEyeLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private static final ResourceLocation PICTURE = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/eagle_eye.png");
    /** How far the lid moves to close (pixels), once for every model. */
    private static final Map<BakedGeoModel, Vector3f> SHUT = new WeakHashMap<>();

    public GeneEyeLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!(animatable instanceof BaseDinoEntity dino) || !dino.hasGene(ExtraGene.EAGLE_EYE) || dino.isInvisible() || bone.isHidden()) return;
        for (GeoBone lid : bone.getChildBones()) {
            if (!lid.getName().equals("l_lid") && !lid.getName().equals("r_lid") || lid.getCubes().isEmpty()) continue;
            BakedGeoModel model = GeckoLibCache.getBakedModels().get(getGeoModel().getModelResource(animatable));
            if (model == null) return;
            Vector3f shut = SHUT.computeIfAbsent(model, m -> shut(animatable));
            float far = shut.length(), now = new Vector3f(lid.getPosX(), lid.getPosY(), lid.getPosZ()).length();
            if (far < 0.01F || now > far * 0.5F) continue;
            boolean left = lid.getName().equals("l_lid");
            eye(pose, lid.getCubes().get(0), (left ? -shut.x : shut.x) / 16.0F, shut.y / 16.0F, shut.z / 16.0F, buffers.getBuffer(RenderType.entityCutoutNoCull(PICTURE)), packedLight, packedOverlay);
        }
    }

    private static void eye(PoseStack pose, GeoCube lid, float x, float y, float z, VertexConsumer out, int light, int overlay) {
        GeoQuad side = null;
        float best = 0.0F;
        for (GeoQuad q : lid.quads()) {
            if (q == null || q.direction().getAxis() != Direction.Axis.X) continue;
            float at = q.vertices()[0].position().x();
            if (side == null || Math.abs(at) > best) {
                side = q;
                best = Math.abs(at);
            }
        }
        if (side == null) return;
        float y0 = Float.MAX_VALUE, y1 = -y0, z0 = y0, z1 = y1, at = side.vertices()[0].position().x();
        for (GeoVertex v : side.vertices()) {
            y0 = Math.min(y0, v.position().y());
            y1 = Math.max(y1, v.position().y());
            z0 = Math.min(z0, v.position().z());
            z1 = Math.max(z1, v.position().z());
        }
        float outwards = Math.signum(at), size = Math.min(y1 - y0, z1 - z0) * 0.5F, cy = (y0 + y1) * 0.5F, cz = (z0 + z1) * 0.5F;
        at += outwards * 0.004F;
        pose.pushPose();
        pose.translate(x, y, z);
        RenderUtil.translateToPivotPoint(pose, lid);
        RenderUtil.rotateMatrixAroundCube(pose, lid);
        RenderUtil.translateAwayFromPivotPoint(pose, lid);
        PoseStack.Pose p = pose.last();
        float[][] corners = {{-1, -1}, {-1, 1}, {1, 1}, {1, -1}};
        for (float[] c : corners)
            out.addVertex(p, at, cy + c[1] * size, cz + c[0] * size).setColor(0xFFFFFFFF).setUv((1 + c[0]) * 0.5F, (1 - c[1]) * 0.5F).setOverlay(overlay).setLight(light).setNormal(p, outwards, 0.0F, 0.0F);
        pose.popPose();
    }

    /** The farthest the left lid goes in any animation. */
    private Vector3f shut(T animatable) {
        Vector3f far = new Vector3f();
        BakedAnimations all = GeckoLibCache.getBakedAnimations().get(getGeoModel().getAnimationResource(animatable));
        if (all == null) return far;
        for (Animation a : all.animations().values()) for (BoneAnimation b : a.boneAnimations()) {
            if (!b.boneName().equals("l_lid")) continue;
            Vector3f v = new Vector3f(farthest(b.positionKeyFrames().xKeyframes()), farthest(b.positionKeyFrames().yKeyframes()), farthest(b.positionKeyFrames().zKeyframes()));
            if (v.lengthSquared() > far.lengthSquared()) far = v;
        }
        return far;
    }

    private static float farthest(List<? extends Keyframe<?>> frames) {
        double far = 0.0D;
        for (Keyframe<?> k : frames) if (k.endValue() instanceof software.bernie.geckolib.loading.math.MathValue m && Math.abs(m.get()) > Math.abs(far)) far = m.get();
        return (float) far;
    }
}
