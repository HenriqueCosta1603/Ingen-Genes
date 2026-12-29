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

/** 2.0.78: the soft bill of a platypus (ExtraGene.ELECTRIC_SENSE) over the tip of the snout, with the shield that turns up in front of the forehead. Built to the measure of each snout. */
public class GeneBillLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private static final ResourceLocation PICTURE = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/bill.png");

    /** Blocks, space of the head (it looks towards -z): height of the upper side, tip of the snout, half its width there, length of the bill, thickness, slope of the snout (radians). */
    private record Bill(float y, float z, float half, float length, float thick, float slope) {}

    private static final Map<BakedGeoModel, Bill> BUILT = new WeakHashMap<>();

    public GeneBillLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!bone.getName().equals("head") || !(animatable instanceof BaseDinoEntity dino) || !dino.hasGene(ExtraGene.ELECTRIC_SENSE) || dino.isInvisible() || bone.isHidden()) return;
        BakedGeoModel model = GeckoLibCache.getBakedModels().get(getGeoModel().getModelResource(animatable));
        if (model == null) return;
        Bill b = BUILT.computeIfAbsent(model, GeneBillLayer::build);
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(PICTURE));
        float l = b.length, w = b.half, t = b.thick;
        Matrix4f at = new Matrix4f(pose.last().pose()).translate(0.0F, b.y, b.z).rotateX(-b.slope);
        Matrix3f turn = new Matrix3f(pose.last().normal()).rotateX(-b.slope);
        // on the snout, then wider in front of it, then the round tip
        box(out, at, turn, w * 1.08F, -t * 0.35F, t * 0.55F, l * 0.45F, -l * 0.05F, 0.45F, 0.72F, packedLight, packedOverlay);
        box(out, at, turn, w * 1.30F, -t * 0.55F, t * 0.35F, 0.0F, -l * 0.42F, 0.13F, 0.50F, packedLight, packedOverlay);
        box(out, at, turn, w * 1.06F, -t * 0.50F, t * 0.25F, -l * 0.42F, -l * 0.55F, 0.0F, 0.13F, packedLight, packedOverlay);
        Matrix4f up = new Matrix4f(at).translate(0.0F, t * 0.45F, l * 0.42F).rotateX(0.75F);
        Matrix3f upTurn = new Matrix3f(turn).rotateX(0.75F);
        box(out, up, upTurn, w * 1.22F, -t * 0.12F, t * 0.18F, l * 0.24F, 0.0F, 0.75F, 0.97F, packedLight, packedOverlay);
    }

    /** From z0 (behind) to z1 (in front); v0 and v1 = rows of the picture for the front and the hind end. */
    private static void box(VertexConsumer out, Matrix4f at, Matrix3f turn, float w, float y0, float y1, float z0, float z1, float v0, float v1, int light, int overlay) {
        float[][] c = {{-w, y1}, {w, y1}, {w, y0}, {-w, y0}};
        float[][] n = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}}, u = {{0.0F, 0.5F}, {0.5F, 0.5625F}, {1.0F, 0.5625F}, {0.5625F, 0.5F}};
        for (int i = 0; i < 4; i++) {
            float[] a = c[i], b = c[(i + 1) % 4];
            Vector3f to = turn.transform(new Vector3f(n[i][0], n[i][1], 0.0F)).normalize();
            corner(out, at, to, a[0], a[1], z0, u[i][0], v1, light, overlay);
            corner(out, at, to, b[0], b[1], z0, u[i][1], v1, light, overlay);
            corner(out, at, to, b[0], b[1], z1, u[i][1], v0, light, overlay);
            corner(out, at, to, a[0], a[1], z1, u[i][0], v0, light, overlay);
        }
        for (float z : new float[]{z0, z1}) {
            Vector3f to = turn.transform(new Vector3f(0.0F, 0.0F, z == z1 ? -1.0F : 1.0F)).normalize();
            for (int i = 0; i < 4; i++) corner(out, at, to, c[i][0], c[i][1], z, i == 1 || i == 2 ? 0.5F : 0.0F, i > 1 ? v0 + 0.06F : v0, light, overlay);
        }
    }

    private static void corner(VertexConsumer out, Matrix4f at, Vector3f n, float x, float y, float z, float u, float v, int light, int overlay) {
        out.addVertex(at, x, y, z).setColor(0xFFFFFFFF).setUv(u, v).setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z);
    }

    private static Bill build(BakedGeoModel model) {
        List<GeneShape.Slice> slices = GeneShape.of(model).slices("head");
        if (slices.isEmpty()) return new Bill(0.0F, 0.0F, 0.05F, 0.12F, 0.03F, 0.0F);
        GeneShape.Slice tip = slices.get(0);
        float size = 0.0F, long1 = Math.max(0.05F, slices.get(slices.size() - 1).z() - tip.z());
        for (GeneShape.Slice s : slices) size = Math.max(size, s.height());
        float length = Mth.clamp(long1 * 0.62F, size * 0.6F, size * 1.5F);
        GeneShape.Slice first = null, behind = tip; // a hooked or knobbly tip is passed over
        for (GeneShape.Slice s : slices) {
            if (first == null && s.z() - tip.z() > length * 0.08F) first = s;
            if (s.z() - tip.z() < length * 0.45F) behind = s;
        }
        if (first == null) first = tip;
        float half = Math.max(size * 0.28F, Math.max(first.half(), behind.half() * 0.85F));
        float slope = Mth.clamp((float) Math.atan2(behind.top() - first.top(), Math.max(0.01F, behind.z() - first.z())), -0.1F, 0.7F);
        return new Bill(Mth.lerp(0.12F, first.top(), first.bottom()), first.z(), half, length, size * 0.20F, slope);
    }
}
