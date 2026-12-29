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

/** 2.0.78: the two clubs of a mantis shrimp (ExtraGene.CLUB_STRIKE), folded under the front of the chest; they shoot out when it strikes. Built to the measure of each chest. */
public class GeneClubLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private static final ResourceLocation PICTURE = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/club.png");

    /** Shoulder (blocks, space of the body bone, which looks towards -z) and length of the upper arm. */
    private record Chest(float x, float y, float z, float arm) {}

    private static final Map<BakedGeoModel, Chest> BUILT = new WeakHashMap<>();

    public GeneClubLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!bone.getName().equals("body") || !(animatable instanceof BaseDinoEntity dino) || !dino.hasGene(ExtraGene.CLUB_STRIKE) || dino.isInvisible() || bone.isHidden()) return;
        BakedGeoModel model = GeckoLibCache.getBakedModels().get(getGeoModel().getModelResource(animatable));
        if (model == null) return;
        Chest c = BUILT.computeIfAbsent(model, GeneClubLayer::build);
        if (c.arm <= 0.0F) return;
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(PICTURE));
        float hit = dino.look(BaseDinoEntity.LOOK_PUNCH, partialTick), a = c.arm, t = a * 0.17F, sway = Mth.sin((dino.tickCount + partialTick) * 0.09F) * 0.04F;
        for (int side = -1; side <= 1; side += 2) {
            Matrix4f at = new Matrix4f(pose.last().pose()).translate(side * c.x, c.y, c.z);
            Matrix3f turn = new Matrix3f(pose.last().normal());
            float yaw = -side * Mth.lerp(hit, 0.30F, 0.10F), up = Mth.lerp(hit, -0.42F + sway, 0.02F), fold = Mth.lerp(hit, -2.45F - sway, -0.04F);
            at.rotateY(yaw).rotateX(up);
            turn.rotateY(yaw).rotateX(up);
            box(out, at, turn, t, -t * 1.5F, t * 1.5F, a * 0.10F, -a, 0, 0, packedLight, packedOverlay);
            box(out, at, turn, t * 1.15F, -t * 1.15F, t * 1.15F, -a * 0.88F, -a * 1.14F, 1, 0, packedLight, packedOverlay);
            at.translate(0.0F, 0.0F, -a).rotateX(fold);
            turn.rotateX(fold);
            float f = a * 0.86F;
            box(out, at, turn, t * 0.8F, -t * 0.9F, t * 0.9F, 0.0F, -f, 0, 1, packedLight, packedOverlay);
            box(out, at, turn, t * 1.45F, -t * 1.7F, t * 1.3F, -f * 0.86F, -f * 1.30F, 1, 1, packedLight, packedOverlay);
            box(out, at, turn, t * 1.05F, -t * 1.25F, t * 0.9F, -f * 0.80F, -f * 1.40F, 1, 1, packedLight, packedOverlay);
        }
    }

    /** From z0 (behind) to z1 (in front), the quarter (u, v) of the picture on every side. */
    private static void box(VertexConsumer out, Matrix4f at, Matrix3f turn, float w, float y0, float y1, float z0, float z1, int u, int v, int light, int overlay) {
        float u0 = u * 0.5F, u1 = u0 + 0.5F, v0 = v * 0.5F, v1 = v0 + 0.5F;
        float[][] c = {{-w, y1}, {w, y1}, {w, y0}, {-w, y0}}, n = {{0, 1}, {1, 0}, {0, -1}, {-1, 0}};
        for (int i = 0; i < 4; i++) {
            float[] a = c[i], b = c[(i + 1) % 4];
            Vector3f to = turn.transform(new Vector3f(n[i][0], n[i][1], 0.0F)).normalize();
            corner(out, at, to, a[0], a[1], z0, u0, v1, light, overlay);
            corner(out, at, to, b[0], b[1], z0, u0, v0, light, overlay);
            corner(out, at, to, b[0], b[1], z1, u1, v0, light, overlay);
            corner(out, at, to, a[0], a[1], z1, u1, v1, light, overlay);
        }
        for (float z : new float[]{z0, z1}) {
            Vector3f to = turn.transform(new Vector3f(0.0F, 0.0F, z == z1 ? -1.0F : 1.0F)).normalize();
            for (int i = 0; i < 4; i++) corner(out, at, to, c[i][0], c[i][1], z, i == 1 || i == 2 ? u1 : u0, i > 1 ? v1 : v0, light, overlay);
        }
    }

    private static void corner(VertexConsumer out, Matrix4f at, Vector3f n, float x, float y, float z, float u, float v, int light, int overlay) {
        out.addVertex(at, x, y, z).setColor(0xFFFFFFFF).setUv(u, v).setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z);
    }

    private static Chest build(BakedGeoModel model) {
        List<GeneShape.Slice> body = GeneShape.of(model).slices("body");
        if (body.isEmpty()) return new Chest(0.0F, 0.0F, 0.0F, 0.0F);
        float front = body.get(0).z(), size = 0.0F, deep = body.get(body.size() - 1).z() - front;
        for (GeneShape.Slice s : body) size = Math.max(size, s.height());
        GeneShape.Slice at = body.get(0);
        for (GeneShape.Slice s : body) {
            at = s;
            if (s.z() - front >= Math.min(deep * 0.12F, size * 0.25F) && s.height() > size * 0.5F) break;
        }
        return new Chest(at.half() * 0.92F, Mth.lerp(0.30F, at.bottom(), at.top()), at.z(), size * 0.62F);
    }
}
