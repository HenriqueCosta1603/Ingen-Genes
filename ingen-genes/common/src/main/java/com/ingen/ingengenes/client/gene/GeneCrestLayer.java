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
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * 2.0.77: the crest of a fancy pigeon (ExtraGene.FEATHER_CREST): the feathers of the nape grow upwards and stand round the back of the head like a shell.
 * It opens further when the dinosaur is in love, angry or afraid. Built to the measure of each head.
 */
public class GeneCrestLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private static final ResourceLocation PICTURE = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/crest.png");
    private static final int SHEETS = 4;

    /** Root of a feather (blocks, space of the head), the way it faces (0 = back, +-1.5 = to the side), how far it leans outwards at rest and raised, half its width, its length, its picture. */
    private record Feather(float x, float y, float z, float turn, float rest, float raised, float half, float length, int sheet) {}

    private static final Map<BakedGeoModel, List<Feather>> BUILT = new WeakHashMap<>();

    public GeneCrestLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!bone.getName().equals("head") || !(animatable instanceof BaseDinoEntity dino) || !dino.hasGene(ExtraGene.FEATHER_CREST) || dino.isInvisible() || bone.isHidden()) return;
        BakedGeoModel model = GeckoLibCache.getBakedModels().get(getGeoModel().getModelResource(animatable));
        if (model == null) return;
        float up = Mth.sin(dino.look(BaseDinoEntity.LOOK_BRISTLE, partialTick) * Mth.HALF_PI);
        float grown = Mth.clamp(0.35F + 0.65F * dino.growth(), 0.0F, 1.0F), sway = 0.03F * Mth.sin((dino.tickCount + partialTick) * 0.13F);
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(PICTURE));
        Matrix4f at = new Matrix4f();
        Matrix3f turn = new Matrix3f();
        for (Feather f : BUILT.computeIfAbsent(model, m -> build(m, bone))) {
            float lean = Mth.lerp(up, f.rest, f.raised) + sway, u0 = f.sheet / (float) SHEETS, u1 = u0 + 1.0F / SHEETS, far = f.length * grown;
            at.set(pose.last().pose()).translate(f.x, f.y, f.z).rotateY(f.turn).rotateX(lean);
            Vector3f n = turn.set(pose.last().normal()).rotateY(f.turn).rotateX(lean).transform(new Vector3f(0.0F, 0.5F, 0.85F)).normalize();
            corner(out, at, n, -f.half * 0.8F, 0.0F, u0, 1.0F, packedLight, packedOverlay);
            corner(out, at, n, f.half * 0.8F, 0.0F, u1, 1.0F, packedLight, packedOverlay);
            corner(out, at, n, f.half * 1.2F, far, u1, 0.0F, packedLight, packedOverlay);
            corner(out, at, n, -f.half * 1.2F, far, u0, 0.0F, packedLight, packedOverlay);
        }
    }

    private static void corner(VertexConsumer out, Matrix4f at, Vector3f n, float x, float y, float u, float v, int light, int overlay) {
        out.addVertex(at, x, y, 0.0F).setColor(0xFFFFFFFF).setUv(u, v).setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z);
    }

    /** Two rows in a half ring behind the eyes; the skull is measured there, so that horns, frills and long snouts do not matter. */
    private static List<Feather> build(BakedGeoModel model, GeoBone head) {
        List<GeneShape.Slice> slices = GeneShape.of(model).slices("head");
        List<Feather> all = new ArrayList<>();
        if (slices.isEmpty()) return all;
        float eye = Float.NaN, back = slices.get(slices.size() - 1).z(), front = slices.get(0).z(), tall = 0.0F;
        for (GeoBone lid : head.getChildBones()) if (lid.getName().equals("l_lid") && !lid.getCubes().isEmpty()) {
            float sum = 0.0F;
            List<Vector3f> corners = GeneShape.corners(lid.getCubes().get(0));
            for (Vector3f p : corners) sum += p.z;
            eye = sum / corners.size();
        }
        if (Float.isNaN(eye)) eye = Mth.lerp(0.6F, front, back);
        float reach = Math.min(back - eye, Mth.clamp((back - front) * 0.4F, 0.06F, 0.6F)), middle = eye + reach * 0.35F;
        GeneShape shape = GeneShape.of(model);
        GeneShape.Slice skull = shape.at("head", middle);
        float half = skull.half() * 0.8F, depth = Math.max(reach * 0.6F, half * 0.5F);
        tall = Math.min(skull.height(), skull.half() * 2.6F);
        for (int row = 0; row < 2; row++) {
            int n = row == 0 ? 9 : 8;
            for (int i = 0; i < n; i++) {
                float a = (i - (n - 1) * 0.5F) / ((n - 1) * 0.5F) * (row == 0 ? 1.5F : 1.25F), k = 1.0F - 0.38F * Math.abs(a) / 1.5F;
                float in = row == 0 ? 1.0F : 0.72F, x = Mth.sin(a) * half * in, z = middle + Mth.cos(a) * depth * in;
                GeneShape.Slice s = shape.at("head", z);
                float y = Math.max(s.topAt(Math.abs(x)), s.top() - s.height() * 0.4F) - tall * 0.06F;
                all.add(new Feather(x, y, z, a, row == 0 ? 0.62F : 0.38F, row == 0 ? 0.30F : 0.05F, Math.max(half * 0.44F, tall * 0.17F), tall * (row == 0 ? 0.85F : 1.05F) * k, (i * 3 + row) % SHEETS));
            }
        }
        return all;
    }
}
