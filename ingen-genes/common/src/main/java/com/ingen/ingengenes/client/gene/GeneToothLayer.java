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
import net.minecraft.world.entity.LivingEntity;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import software.bernie.geckolib.cache.GeckoLibCache;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/** 2.0.78: the teeth of a shark (ExtraGene.SHARK_TEETH): broad triangles along both jaws, a second row leaning in behind the first. Built to the measure of each head. */
public class GeneToothLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private static final ResourceLocation PICTURE = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/teeth.png");

    /** A stretch of teeth between two points of the edge of the jaw (blocks, space of the bone); u = teeth counted from its beginning. */
    private record Row(Vector3f a, Vector3f b, Vector3f tipA, Vector3f tipB, float u0, float u1, float v) {}

    private static final Map<BakedGeoModel, Map<String, List<Row>>> BUILT = new WeakHashMap<>();

    public GeneToothLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        String name = bone.getName();
        if (!name.equals("head") && !name.equals("jaw") || !(animatable instanceof BaseDinoEntity dino) || !dino.hasGene(ExtraGene.SHARK_TEETH) || dino.isInvisible() || bone.isHidden()) return;
        BakedGeoModel model = GeckoLibCache.getBakedModels().get(getGeoModel().getModelResource(animatable));
        if (model == null) return;
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(PICTURE));
        Matrix4f at = pose.last().pose();
        Matrix3f turn = pose.last().normal();
        for (Row r : BUILT.computeIfAbsent(model, GeneToothLayer::build).getOrDefault(name, List.of())) {
            Vector3f n = new Vector3f(r.b).sub(r.a).cross(new Vector3f(r.tipA).sub(r.a));
            if (n.lengthSquared() < 1.0E-12F) continue;
            turn.transform(n.normalize()).normalize();
            corner(out, at, n, r.a, r.u0, r.v, packedLight, packedOverlay);
            corner(out, at, n, r.b, r.u1, r.v, packedLight, packedOverlay);
            corner(out, at, n, r.tipB, r.u1, r.v + 0.5F, packedLight, packedOverlay);
            corner(out, at, n, r.tipA, r.u0, r.v + 0.5F, packedLight, packedOverlay);
        }
    }

    private static void corner(VertexConsumer out, Matrix4f at, Vector3f n, Vector3f p, float u, float v, int light, int overlay) {
        out.addVertex(at, p.x, p.y, p.z).setColor(0xFFFFFFFF).setUv(u, v).setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z);
    }

    private static Map<String, List<Row>> build(BakedGeoModel model) {
        Map<String, List<Row>> out = new HashMap<>();
        GeneShape shape = GeneShape.of(model);
        List<GeneShape.Slice> head = shape.slices("head"), jaw = shape.slices("jaw");
        if (head.isEmpty()) return out;
        float size = 0.0F;
        for (GeneShape.Slice s : head) size = Math.max(size, s.height());
        float length = head.get(head.size() - 1).z() - head.get(0).z();
        out.put("head", row(head, length * 0.52F, size, false));
        if (!jaw.isEmpty()) out.put("jaw", row(jaw, length * 0.46F, size, true));
        return out;
    }

    /** Along the edge from one corner of the mouth round the tip to the other. up = a lower jaw. */
    private static List<Row> row(List<GeneShape.Slice> all, float length, float size, boolean up) {
        List<Vector3f> right = new ArrayList<>();
        float tip = all.get(0).z(), next = -1.0F, step = Math.max(0.0625F, length / 7.0F), high = size * 0.19F, wide = size * 0.16F, most = 0.0F;
        for (GeneShape.Slice s : all) if (s.z() - tip <= length) most = Math.max(most, s.half());
        for (GeneShape.Slice s : all) {
            float d = s.z() - tip;
            if (d < next || d > length || right.isEmpty() && d < length * 0.5F && s.half() < most * 0.4F) continue; // not from the very tip, which is often round
            next = d + step;
            right.add(new Vector3f(s.half() + size * 0.012F, (up ? s.top() - size * 0.02F : s.bottom() + size * 0.02F), s.z()));
        }
        if (right.isEmpty()) return List.of();
        if (right.size() > 1) right.get(0).y = right.get(1).y; // the gum does not climb with the end of the snout
        tip = right.get(0).z;
        List<Vector3f> way = new ArrayList<>();
        for (int i = right.size() - 1; i >= 0; i--) way.add(right.get(i));
        for (Vector3f p : right) way.add(new Vector3f(-p.x, p.y, p.z));
        List<Row> out = new ArrayList<>();
        for (int k = 0; k < 2; k++) {
            float u = k * 0.5F, in = k * size * 0.05F, tall = high * (k == 0 ? 1.0F : 0.8F) * (up ? 0.8F : 1.0F);
            for (int i = 0; i + 1 < way.size(); i++) {
                Vector3f a = inside(way.get(i), in, tip), b = inside(way.get(i + 1), in, tip);
                float u1 = u + a.distance(b) / wide;
                out.add(new Row(a, b, new Vector3f(a.x * 0.97F, a.y + (up ? tall : -tall), a.z), new Vector3f(b.x * 0.97F, b.y + (up ? tall : -tall), b.z), u / 4.0F, u1 / 4.0F, k * 0.5F));
                u = u1;
            }
        }
        return out;
    }

    private static Vector3f inside(Vector3f p, float in, float tip) {
        return new Vector3f(p.x - Math.signum(p.x) * Math.min(in, Math.abs(p.x) * 0.5F), p.y, Math.max(p.z, tip + in));
    }
}
