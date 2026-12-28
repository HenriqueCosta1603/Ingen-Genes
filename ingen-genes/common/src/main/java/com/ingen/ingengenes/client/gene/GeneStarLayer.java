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

import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/** 2.0.77: the star of a star-nosed mole (ExtraGene.STAR_NOSE): 22 pink rays round the tip of the snout, eleven a side, that never keep still. Built to the measure of each snout. */
public class GeneStarLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private static final ResourceLocation PICTURE = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/star.png");
    private static final int RAYS = 22;

    /** Middle of the star (blocks, space of the head), half its width and height at the skin, length and thickness of a ray. */
    private record Star(float y, float z, float wide, float high, float length, float thick) {}

    private static final Map<BakedGeoModel, Star> BUILT = new WeakHashMap<>();

    public GeneStarLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!bone.getName().equals("head") || !(animatable instanceof BaseDinoEntity dino) || !dino.hasGene(ExtraGene.STAR_NOSE) || dino.isInvisible() || bone.isHidden()) return;
        BakedGeoModel model = GeckoLibCache.getBakedModels().get(getGeoModel().getModelResource(animatable));
        if (model == null) return;
        Star s = BUILT.computeIfAbsent(model, GeneStarLayer::build);
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(PICTURE));
        boolean asleep = dino.isDinoSleeping(), feels = dino.dinoAction() == DinoAnimations.ACT_SNIFF || dino.dinoAction() == DinoAnimations.ACT_EAT;
        float time = (dino.tickCount + partialTick) * (asleep ? 0.03F : feels ? 0.9F : 0.35F), stir = asleep ? 0.04F : feels ? 0.30F : 0.14F;
        Matrix4f at = new Matrix4f();
        Matrix3f turn = new Matrix3f();
        for (int i = 0; i < RAYS; i++) {
            float a = (i + 0.5F) / RAYS * Mth.TWO_PI, top = Math.abs(Mth.cos(a)), lean = (asleep ? 0.35F : 1.05F) - 0.25F * top + stir * Mth.sin(time + i * 1.9F);
            float long1 = s.length * (1.0F - 0.3F * top), w = s.thick * 0.5F;
            // z of the ray points outwards; the head looks towards -z
            at.set(pose.last().pose()).translate(Mth.sin(a) * s.wide, s.y + Mth.cos(a) * s.high, s.z).rotateZ(-a).rotateX(lean).translate(0.0F, 0.0F, 0.0F);
            turn.set(pose.last().normal()).rotateZ(-a).rotateX(lean);
            box(out, at, turn, w, long1, packedLight, packedOverlay);
        }
    }

    /** From z = 0 to -length. */
    private static void box(VertexConsumer out, Matrix4f at, Matrix3f turn, float w, float len, int light, int overlay) {
        float[][] c = {{-w, -w}, {w, -w}, {w, w}, {-w, w}};
        float[][] n = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}};
        for (int i = 0; i < 4; i++) {
            float[] a = c[i], b = c[(i + 1) % 4];
            Vector3f up = turn.transform(new Vector3f(n[i][0], n[i][1], 0.0F)).normalize();
            corner(out, at, up, a[0], a[1], 0.02F, 0.0F, 1.0F, light, overlay);
            corner(out, at, up, b[0], b[1], 0.02F, 0.25F, 1.0F, light, overlay);
            corner(out, at, up, b[0], b[1], -len, 0.25F, 0.0F, light, overlay);
            corner(out, at, up, a[0], a[1], -len, 0.0F, 0.0F, light, overlay);
        }
        Vector3f front = turn.transform(new Vector3f(0.0F, 0.0F, -1.0F)).normalize();
        for (int i = 0; i < 4; i++) corner(out, at, front, c[i][0], c[i][1], -len, i == 1 || i == 2 ? 0.25F : 0.0F, i > 1 ? 0.125F : 0.0F, light, overlay);
    }

    private static void corner(VertexConsumer out, Matrix4f at, Vector3f n, float x, float y, float z, float u, float v, int light, int overlay) {
        out.addVertex(at, x, y, z).setColor(0xFFFFFFFF).setUv(u, v).setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z);
    }

    private static Star build(BakedGeoModel model) {
        List<GeneShape.Slice> slices = GeneShape.of(model).slices("head");
        if (slices.isEmpty()) return new Star(0.0F, 0.0F, 0.03F, 0.03F, 0.08F, 0.02F);
        GeneShape.Slice tip = slices.get(0), behind = slices.get(Math.min(slices.size() - 1, 2));
        float size = 0.0F;
        for (GeneShape.Slice s : slices) size = Math.max(size, s.height());
        float wide = Math.min(tip.half(), size * 0.35F), high = Math.min(tip.height() * 0.5F, size * 0.28F), length = Math.max(size * 0.55F, 0.05F);
        return new Star((tip.top() + tip.bottom()) * 0.5F, Math.min(tip.z(), behind.z()), Math.max(wide * 0.75F, 0.02F), Math.max(high * 0.8F, 0.02F), length, Math.max(length * 0.17F, 0.016F));
    }
}
