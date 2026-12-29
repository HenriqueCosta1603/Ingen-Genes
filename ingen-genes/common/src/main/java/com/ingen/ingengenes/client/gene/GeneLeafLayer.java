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

/** 2.0.78: the two wings of a leaf slug (ExtraGene.STOLEN_SUN) along the back, from the shoulders to the hips: folded together over it, and in the sun spread out like a leaf. */
public class GeneLeafLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private static final ResourceLocation PICTURE = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/leaf.png");
    private static final int LONG = 16, WIDE = 6;

    /** Where the wing grows out of the back, front to rear (blocks, space of the body), and how far it reaches at its widest. */
    private record Back(Vector3f[] root, float reach) {}

    private static final Map<BakedGeoModel, Back> BUILT = new WeakHashMap<>();

    public GeneLeafLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!bone.getName().equals("body") || !(animatable instanceof BaseDinoEntity dino) || !dino.hasGene(ExtraGene.STOLEN_SUN) || dino.isInvisible() || bone.isHidden()) return;
        BakedGeoModel model = GeckoLibCache.getBakedModels().get(getGeoModel().getModelResource(animatable));
        if (model == null) return;
        Back back = BUILT.computeIfAbsent(model, GeneLeafLayer::build);
        if (back.reach <= 0.0F) return;
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(PICTURE));
        float time = dino.tickCount + partialTick, run = Math.min(1.0F, dino.walkAnimation.speed(partialTick)), open = Mth.clamp(dino.look(BaseDinoEntity.LOOK_LEAF, partialTick) * (1.0F - 0.45F * run), 0.0F, 1.0F);
        open = open * open * (3.0F - 2.0F * open);
        Matrix4f at = pose.last().pose();
        Vector3f n = new Vector3f(), a = new Vector3f();
        for (int side = -1; side <= 1; side += 2) {
            Vector3f[][] net = new Vector3f[LONG + 1][WIDE + 1];
            for (int i = 0; i <= LONG; i++) {
                float t = i / (float) LONG, wide = back.reach * (float) Math.pow(Math.sin(Math.PI * Math.pow(t * 0.96F + 0.02F, 0.85D)), 0.7D);
                float x = back.root[i].x, y = back.root[i].y, z = back.root[i].z;
                net[i][0] = new Vector3f(side * x, y, z);
                for (int j = 1; j <= WIDE; j++) {
                    float w = j / (float) WIDE, wave = Mth.sin(time * 0.05F + t * 16.0F + side) * w * w * (0.16F + 0.2F * run);
                    float up = Mth.lerp(open, 1.22F + 0.42F * w, 0.30F - 0.34F * w) + wave; // each strip a little further over than the one before
                    x += Mth.cos(up) * wide / WIDE;
                    y += Mth.sin(up) * wide / WIDE;
                    net[i][j] = new Vector3f(side * Math.max(0.015F * (side + 2), x), y, z + w * w * back.reach * 0.10F);
                }
            }
            for (int i = 0; i < LONG; i++) for (int j = 0; j < WIDE; j++) {
                n.set(net[i][j + 1]).sub(net[i][j]).cross(a.set(net[i + 1][j]).sub(net[i][j]));
                if (n.lengthSquared() < 1.0E-10F) n.set(0.0F, 1.0F, 0.0F);
                if (n.y < 0.0F) n.negate();
                pose.last().normal().transform(n).normalize();
                corner(out, at, n, net[i][j], i, j, packedLight, packedOverlay);
                corner(out, at, n, net[i][j + 1], i, j + 1, packedLight, packedOverlay);
                corner(out, at, n, net[i + 1][j + 1], i + 1, j + 1, packedLight, packedOverlay);
                corner(out, at, n, net[i + 1][j], i + 1, j, packedLight, packedOverlay);
            }
        }
    }

    private static void corner(VertexConsumer out, Matrix4f at, Vector3f n, Vector3f p, int i, int j, int light, int overlay) {
        out.addVertex(at, p.x, p.y, p.z).setColor(0xFFFFFFFF).setUv(i / (float) LONG, j / (float) WIDE).setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z);
    }

    private static Back build(BakedGeoModel model) {
        GeneShape shape = GeneShape.of(model);
        List<GeneShape.Slice> body = shape.slices("body");
        if (body.size() < 4) return new Back(new Vector3f[0], 0.0F);
        float size = 0.0F, half = 0.0F;
        for (GeneShape.Slice s : body) {
            size = Math.max(size, s.height());
            half = Math.max(half, s.half());
        }
        float from = body.get(0).z(), to = body.get(body.size() - 1).z(), long_ = to - from;
        Vector3f[] root = new Vector3f[LONG + 1];
        for (int i = 0; i <= LONG; i++) {
            GeneShape.Slice s = shape.at("body", from + long_ * (0.03F + 0.94F * i / LONG));
            float x = Math.min(half, s.half()) * 0.46F;
            root[i] = new Vector3f(x, s.topAt(x) - 0.03F, from + long_ * (0.03F + 0.94F * i / LONG));
        }
        for (int k = 0; k < 2; k++) for (int i = 1; i < LONG; i++) root[i].set((root[i - 1].x + 2.0F * root[i].x + root[i + 1].x) / 4.0F, (root[i - 1].y + 2.0F * root[i].y + root[i + 1].y) / 4.0F, root[i].z);
        return new Back(root, Math.min(size * 0.95F, long_ * 0.62F));
    }
}
