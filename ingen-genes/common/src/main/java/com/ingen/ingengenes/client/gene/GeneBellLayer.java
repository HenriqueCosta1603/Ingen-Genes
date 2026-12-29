package com.ingen.ingengenes.client.gene;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.genetics.ExtraGene;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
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
import java.util.Map;
import java.util.WeakHashMap;

/**
 * 2.0.78: the bell of an immortal jelly on the back (ExtraGene.STARTS_OVER): clear as glass, a red cross in it, white tentacles with red roots hanging down the flanks. It beats slowly.
 * Once the animal has started over, the cross is grey and the tentacles are short: there is no second time.
 */
public class GeneBellLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    /** 64 x 32: bell in the upper half (round it, from the top to the rim), below it a tentacle (0..4 wide) and the stomach, red (16..40) and grey (40..64). */
    private static final ResourceLocation PICTURE = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/bell.png");
    private static final int ROUND = 16, DOWN = 6, STRANDS = 22, LINKS = 5;

    /** Middle of the bell on the back (blocks, space of the body), half its width, half its length, how high it stands and how far the rim hangs down. */
    private record Seat(float y, float z, float wide, float long_, float high, float low) {}

    private static final Map<BakedGeoModel, Seat> BUILT = new WeakHashMap<>();

    public GeneBellLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!bone.getName().equals("body") || !(animatable instanceof BaseDinoEntity dino) || !dino.hasGene(ExtraGene.STARTS_OVER) || dino.isInvisible() || bone.isHidden()) return;
        BakedGeoModel model = GeckoLibCache.getBakedModels().get(getGeoModel().getModelResource(animatable));
        if (model == null) return;
        Seat s = BUILT.computeIfAbsent(model, GeneBellLayer::build);
        if (s.wide <= 0.0F) return;
        float time = dino.tickCount + partialTick, spent = dino.look(BaseDinoEntity.LOOK_SPENT, partialTick), run = Math.min(1.0F, dino.walkAnimation.speed(partialTick));
        float beat = Math.max(0.0F, Mth.sin(time * 0.09F)), shut = 1.0F - 0.07F * beat * beat, high = s.high * (1.0F + 0.10F * beat * beat);
        Matrix4f at = pose.last().pose();

        // the stomach: a cross of four lobes, solid
        VertexConsumer solid = buffers.getBuffer(RenderType.entityCutoutNoCull(PICTURE));
        int red = spent > 0.5F ? 24 : 0; // the grey one lies beside the red one
        float r = s.wide * 0.17F, top = s.y + high * 0.80F, foot = s.y + high * 0.10F;
        box(solid, pose, -r, foot, s.z - r, r, top, s.z + r, red, packedLight, packedOverlay);
        for (int i = 0; i < 4; i++) {
            float dx = i == 0 ? 1 : i == 1 ? -1 : 0, dz = i == 2 ? 1 : i == 3 ? -1 : 0, cx = dx * r * 1.9F, cz = s.z + dz * r * 1.9F;
            box(solid, pose, cx - r * 0.92F, foot + high * 0.14F, cz - r * 0.92F, cx + r * 0.92F, top - high * 0.10F, cz + r * 0.92F, red, packedLight, packedOverlay);
        }
        // tentacles
        int white = colour(spent, 255, 255, 255, 176, 178, 184);
        float reach = s.wide * 0.85F * (1.0F - 0.62F * spent), thin = Math.max(0.012F, s.wide * 0.042F);
        Vector3f a = new Vector3f(), b = new Vector3f(), n = new Vector3f();
        for (int k = 0; k < STRANDS; k++) {
            double way = Math.PI * 2.0D * (k + 0.5D) / STRANDS;
            float cx = (float) Math.sin(way), cz = (float) Math.cos(way), x = cx * s.wide * shut, z = s.z + cz * s.long_ * shut, y = rim(s, cx), own = reach * (0.78F + 0.22F * Mth.sin(k * 2.3F)) / LINKS;
            float tx = cz * thin, tz = -cx * thin;
            n.set(cx, 0.35F, cz);
            pose.last().normal().transform(n).normalize();
            for (int i = 0; i < LINKS; i++) {
                float t = i / (float) LINKS, lift = 0.95F - 1.35F * t + 0.16F * Mth.sin(time * 0.07F + k * 1.7F - i * 0.8F), over = Math.abs(cx) < 0.55F ? 0.45F : 0.0F; // those before and behind lie on the back
                float out = Mth.cos(-1.45F + lift * 0.75F + over) * own, fall = Mth.sin(-1.45F + lift * 0.75F + over) * own;
                a.set(x, y, z);
                x += cx * out;
                z += cz * out - run * own * 0.35F * t;
                y += fall;
                b.set(x, y, z);
                float v0 = (16.0F + 16.0F * t) / 32.0F, v1 = (16.0F + 16.0F * (i + 1) / LINKS) / 32.0F, w = i == LINKS - 1 ? 1.25F : 1.0F;
                put(solid, at, n, a.x - tx, a.y, a.z - tz, 0.0F, v0, white, packedLight, packedOverlay);
                put(solid, at, n, a.x + tx, a.y, a.z + tz, 4.0F / 64.0F, v0, white, packedLight, packedOverlay);
                put(solid, at, n, b.x + tx * w, b.y, b.z + tz * w, 4.0F / 64.0F, v1, white, packedLight, packedOverlay);
                put(solid, at, n, b.x - tx * w, b.y, b.z - tz * w, 0.0F, v1, white, packedLight, packedOverlay);
            }
        }
        // the glass over it, last
        VertexConsumer glass = buffers.getBuffer(RenderType.entityTranslucent(PICTURE));
        for (int i = 0; i < ROUND; i++) for (int j = 0; j < DOWN; j++) {
            Vector3f[] q = {dome(s, high, shut, i, j), dome(s, high, shut, i + 1, j), dome(s, high, shut, i + 1, j + 1), dome(s, high, shut, i, j + 1)};
            double way = Math.PI * 2.0D * (i + 0.5D) / ROUND;
            float t = (j + 0.5F) / DOWN;
            n.set((float) Math.sin(way) * t, 1.15F - t, (float) Math.cos(way) * t);
            pose.last().normal().transform(n).normalize();
            for (int c = 0; c < 4; c++) put(glass, at, n, q[c].x, q[c].y, q[c].z, (i + (c == 1 || c == 2 ? 1 : 0)) / (float) ROUND, (j + (c > 1 ? 1 : 0)) / (float) DOWN * 0.5F, white, packedLight, packedOverlay);
        }
    }

    /** The rim hangs lower at the sides than over the spine. */
    private static float rim(Seat s, float side) { return s.y - s.low * side * side; }

    private static Vector3f dome(Seat s, float high, float shut, int i, int j) {
        double way = Math.PI * 2.0D * i / ROUND, t = Math.PI * 0.5D * j / DOWN;
        float cx = (float) Math.sin(way), cz = (float) Math.cos(way), out = (float) Math.pow(Math.sin(t), 0.85D), up = (float) Math.pow(Math.cos(t), 0.8D), close = Mth.lerp(j / (float) DOWN, 1.0F, shut), low = rim(s, cx);
        return new Vector3f(cx * out * s.wide * close, low + (s.y + high - low) * up, s.z + cz * out * s.long_ * close);
    }

    private static int colour(float t, int r0, int g0, int b0, int r1, int g1, int b1) {
        return 0xFF000000 | (int) Mth.lerp(t, r0, r1) << 16 | (int) Mth.lerp(t, g0, g1) << 8 | (int) Mth.lerp(t, b0, b1);
    }

    private static void box(VertexConsumer out, PoseStack pose, float x0, float y0, float z0, float x1, float y1, float z1, int shift, int light, int overlay) {
        float[][][] f = {
                {{x0, y1, z0}, {x1, y1, z0}, {x1, y0, z0}, {x0, y0, z0}, {0, 0, -1}}, {{x1, y1, z1}, {x0, y1, z1}, {x0, y0, z1}, {x1, y0, z1}, {0, 0, 1}},
                {{x0, y1, z1}, {x0, y1, z0}, {x0, y0, z0}, {x0, y0, z1}, {-1, 0, 0}}, {{x1, y1, z0}, {x1, y1, z1}, {x1, y0, z1}, {x1, y0, z0}, {1, 0, 0}},
                {{x0, y1, z0}, {x0, y1, z1}, {x1, y1, z1}, {x1, y1, z0}, {0, 1, 0}}};
        Vector3f n = new Vector3f();
        for (float[][] q : f) {
            n.set(q[4][0], q[4][1], q[4][2]);
            pose.last().normal().transform(n).normalize();
            boolean lid = q[4][1] > 0;
            for (int c = 0; c < 4; c++) put(out, pose.last().pose(), n, q[c][0], q[c][1], q[c][2], ((lid ? 32 : 16) + shift + (c == 1 || c == 2 ? 8 : 0)) / 64.0F, (16 + (c > 1 ? lid ? 8 : 16 : 0)) / 32.0F, 0xFFFFFFFF, light, overlay);
        }
    }

    private static void put(VertexConsumer out, Matrix4f at, Vector3f n, float x, float y, float z, float u, float v, int colour, int light, int overlay) {
        out.addVertex(at, x, y, z).setColor(colour).setUv(u, v).setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z);
    }

    private static Seat build(BakedGeoModel model) {
        GeneShape shape = GeneShape.of(model);
        List<GeneShape.Slice> body = shape.slices("body");
        if (body.size() < 4) return new Seat(0, 0, 0, 0, 0, 0);
        float size = 0.0F, half = 0.0F, from = body.get(0).z(), to = body.get(body.size() - 1).z();
        for (GeneShape.Slice s : body) {
            size = Math.max(size, s.height());
            half = Math.max(half, s.half());
        }
        float mid = Mth.lerp(0.5F, from, to), wide = Mth.clamp(half * 1.12F, size * 0.36F, size * 0.72F), long_ = Math.min(Math.max(wide * 1.15F, size * 0.45F), (to - from) * 0.46F), back = -Float.MAX_VALUE;
        for (int i = -2; i <= 2; i++) back = Math.max(back, shape.at("body", mid + long_ * 0.35F * i).top());
        return new Seat(back, mid, wide, long_, wide * 0.80F, size * 0.26F);
    }
}
