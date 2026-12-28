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

/**
 * 2.0.77: the banded quills of a porcupine (ExtraGene.LOOSE_QUILLS), from the middle of the back to the root of the tail. They lie flat and point backwards;
 * when the dinosaur is angry or afraid they open like a fan, the front ones upright. Built to the measure of each species, as the armour is.
 */
public class GeneQuillLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private static final ResourceLocation PICTURE = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/quill.png");
    /** Sheets of quills side by side in the picture. */
    private static final int SHEETS = 4;

    /** Foot of a sheet of quills (blocks), its lean to the side, how steep it stands at rest and bristling, its size, and which sheet of the picture it shows. */
    private record Tuft(float x, float y, float z, float lean, float rest, float raised, float half, float length, int sheet) {}

    private static final Map<BakedGeoModel, Map<String, List<Tuft>>> BUILT = new WeakHashMap<>();

    public GeneQuillLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!(animatable instanceof BaseDinoEntity dino) || !dino.hasGene(ExtraGene.LOOSE_QUILLS) || dino.isInvisible() || bone.isHidden()) return;
        BakedGeoModel model = GeckoLibCache.getBakedModels().get(getGeoModel().getModelResource(animatable));
        if (model == null) return;
        List<Tuft> tufts = BUILT.computeIfAbsent(model, GeneQuillLayer::build).get(bone.getName());
        if (tufts == null) return;
        float up = Mth.sin(dino.look(BaseDinoEntity.LOOK_BRISTLE, partialTick) * Mth.HALF_PI);
        float grown = Mth.clamp(0.25F + 0.75F * dino.growth(), 0.0F, 1.0F);
        float shiver = up * 0.035F * Mth.sin((dino.tickCount + partialTick) * 2.1F);
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(PICTURE));
        Matrix4f at = new Matrix4f();
        Matrix3f turn = new Matrix3f();
        for (Tuft t : tufts) {
            float pitch = -Mth.lerp(up, t.rest, t.raised) - shiver, u0 = t.sheet / (float) SHEETS, u1 = u0 + 1.0F / SHEETS, far = t.length * grown;
            at.set(pose.last().pose()).translate(t.x, t.y, t.z).rotateZ(t.lean).rotateX(pitch);
            Vector3f n = turn.set(pose.last().normal()).rotateZ(t.lean).rotateX(pitch).transform(new Vector3f(0.0F, 1.0F, 0.0F)).normalize();
            corner(out, at, n, -t.half, 0.0F, u0, 1.0F, packedLight, packedOverlay);
            corner(out, at, n, t.half, 0.0F, u1, 1.0F, packedLight, packedOverlay);
            corner(out, at, n, t.half * 1.25F, far, u1, 0.0F, packedLight, packedOverlay);
            corner(out, at, n, -t.half * 1.25F, far, u0, 0.0F, packedLight, packedOverlay);
        }
    }

    private static void corner(VertexConsumer out, Matrix4f at, Vector3f n, float x, float z, float u, float v, int light, int overlay) {
        out.addVertex(at, x, 0.0F, z).setColor(0xFFFFFFFF).setUv(u, v).setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z);
    }

    private static Map<String, List<Tuft>> build(BakedGeoModel model) {
        GeneShape shape = GeneShape.of(model);
        Map<String, List<Tuft>> all = new HashMap<>();
        float size = Math.max(0.2F, shape.bodyTop - shape.bodyBottom), length = Mth.clamp(size * 1.05F, 0.2F, 2.0F);
        for (String name : List.of("body", shape.slices("tail_1").isEmpty() ? "tail" : "tail_1")) {
            List<GeneShape.Slice> slices = shape.slices(name);
            if (slices.isEmpty()) continue;
            boolean tail = !name.equals("body");
            float from = slices.get(0).z(), to = slices.get(slices.size() - 1).z(), whole = to - from;
            if (tail) to = from + Math.min(whole, length);
            else from += whole * 0.34F;
            int rows = Mth.clamp(Math.round((to - from) / (length * 0.27F)), 2, 9);
            List<Tuft> tufts = new ArrayList<>();
            for (int r = 0; r < rows; r++) {
                float k = (r + 0.5F) / rows, z = Mth.lerp(k, from, to);
                GeneShape.Slice s = shape.at(name, z);
                float long_ = length * (tail ? 0.75F - 0.3F * k : 0.72F + 0.28F * Mth.sin(k * Mth.PI)), half = Math.min(length * 0.20F, s.half() * 0.6F);
                int side = Mth.clamp((int) Math.ceil(s.half() * 0.95F / (half * 1.8F)), 1, 4);
                float raised = tail ? 0.45F : Mth.lerp(k, 1.35F, 0.55F);
                for (int i = -side; i <= side; i++) for (int lay = 0; lay < 2; lay++) {
                    float a = i / (side + 0.4F), x = a * s.half();
                    float y = Math.max(s.topAt(Math.abs(x)), s.top() - s.height() * 0.42F) - half * 0.12F;
                    int odd = Math.floorMod(r * 5 + i * 3 + lay * 7, SHEETS);
                    tufts.add(new Tuft(x, y, z + (i & 1) * length * 0.09F, -a * 1.15F, (tail ? 0.14F : 0.38F) + 0.22F * lay, raised + 0.16F * lay, half, long_ * (1.0F - 0.16F * lay - 0.25F * Math.abs(a)), odd));
                }
            }
            all.put(name, tufts);
        }
        return all;
    }
}
