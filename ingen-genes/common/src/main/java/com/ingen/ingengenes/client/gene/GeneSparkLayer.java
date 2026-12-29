package com.ingen.ingengenes.client.gene;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.genetics.ExtraGene;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import software.bernie.geckolib.cache.GeckoLibCache;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;

import java.util.List;
import java.util.Random;

/** 2.0.78: arcs that run over the skin of an electric eel, or of a dinosaur with its gene (ExtraGene.ELECTRIC_SHOCK): a single small one now and then, all over the body while it discharges. */
public class GeneSparkLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    public GeneSparkLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        boolean full;
        if (animatable instanceof GeneAnimalEntity eel) full = eel.sparking();
        else if (animatable instanceof BaseDinoEntity dino && dino.hasGene(ExtraGene.ELECTRIC_SHOCK)) full = dino.sparking();
        else return;
        String name = bone.getName();
        if (animatable.isInvisible() || bone.isHidden() || !name.equals("body") && !name.equals("head") && !name.startsWith("neck") && !name.startsWith("tail")) return;
        int beat = animatable.tickCount / 2, salt = name.hashCode() * 31 + animatable.getId() * 977;
        if (!full && Math.floorMod(new Random(beat / 3 * 7919L + animatable.getId()).nextInt(), 14) != 0) return; // the weak pulse with which it feels its way
        if (!full && new Random(beat / 3 * 131L + salt).nextInt(4) != 0) return;
        BakedGeoModel model = GeckoLibCache.getBakedModels().get(getGeoModel().getModelResource(animatable));
        if (model == null) return;
        GeneShape shape = GeneShape.of(model);
        List<GeneShape.Slice> all = shape.slices(name);
        if (all.size() < 3) return;
        float size = shape.bodyTop - shape.bodyBottom;
        Matrix4f at = pose.last().pose();
        VertexConsumer out = buffers.getBuffer(RenderType.lightning());
        Random rng = new Random(beat * 48271L + salt);
        for (int n = full ? 3 : 1; n > 0; n--) arc(out, at, all, rng, size, full);
    }

    private static void arc(VertexConsumer out, Matrix4f at, List<GeneShape.Slice> all, Random rng, float size, boolean full) {
        int steps = full ? 7 : 5, from = rng.nextInt(all.size());
        float reach = Math.min(all.size(), size * 16.0F * (0.6F + rng.nextFloat() * 0.8F)) / steps * (rng.nextBoolean() ? 1.0F : -1.0F), angle = rng.nextFloat() * 6.2832F, turn = (rng.nextFloat() - 0.5F) * 0.7F, wide = size * (full ? 0.030F : 0.018F);
        Vector3f last = null;
        for (int i = 0; i <= steps; i++) {
            GeneShape.Slice s = all.get(Mth.clamp(from + Math.round(reach * i), 0, all.size() - 1));
            float a = angle + turn * i + (rng.nextFloat() - 0.5F) * 0.7F, out1 = 1.05F + rng.nextFloat() * (full ? 0.22F : 0.08F);
            Vector3f p = new Vector3f(Mth.cos(a) * s.half() * out1, (s.top() + s.bottom()) * 0.5F + Mth.sin(a) * s.height() * 0.5F * out1, s.z());
            if (last != null && last.distanceSquared(p) > 1.0E-6F) {
                line(out, at, last, p, wide * 2.4F, 0x503C78FF);
                line(out, at, last, p, wide, 0xF0DCF4FF);
            }
            last = p;
        }
    }

    /** A bright ribbon from a to b, seen from every side: two strips across each other, both faces. */
    private static void line(VertexConsumer out, Matrix4f at, Vector3f a, Vector3f b, float w, int colour) {
        Vector3f way = new Vector3f(b).sub(a).normalize(), side = Math.abs(way.y) < 0.9F ? new Vector3f(0.0F, 1.0F, 0.0F) : new Vector3f(1.0F, 0.0F, 0.0F);
        Vector3f u = new Vector3f(way).cross(side).normalize().mul(w * 0.5F), v = new Vector3f(way).cross(u).normalize().mul(w * 0.5F);
        for (Vector3f d : new Vector3f[]{u, v}) {
            Vector3f[] q = {new Vector3f(a).add(d), new Vector3f(b).add(d), new Vector3f(b).sub(d), new Vector3f(a).sub(d)};
            for (int i = 0; i < 4; i++) out.addVertex(at, q[i].x, q[i].y, q[i].z).setColor(colour);
            for (int i = 3; i >= 0; i--) out.addVertex(at, q[i].x, q[i].y, q[i].z).setColor(colour);
        }
    }
}
