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
import org.joml.Matrix4f;
import org.joml.Vector3f;
import software.bernie.geckolib.cache.GeckoLibCache;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.cache.object.GeoCube;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * 2.0.77: the gliding skin of a sugar glider (ExtraGene.GLIDING_SKIN; EMX2 starts it in the pouch young): furred skin from the hand to the ankle along the flank, grey, with the dark band and
 * the pale hem of the animal it comes from. It hangs between the limbs wherever they are, so it folds when they stand and spreads when GenePose holds them out.
 */
public class GeneGlideLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private static final ResourceLocation PICTURE = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/glide.png");
    private static final int LONG = 10, WIDE = 5;

    /** One side: the flank from shoulder to hip (space of the body), the hand and the ankle (space of the model at rest, with the bone that moves them). */
    private record Side(Vector3f shoulder, Vector3f hip, GeoBone hand, Vector3f tip, GeoBone foot, Vector3f ankle) {}

    private static final Map<BakedGeoModel, List<Side>> BUILT = new WeakHashMap<>();

    public GeneGlideLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!bone.getName().equals("body") || !(animatable instanceof BaseDinoEntity dino) || !dino.hasGene(ExtraGene.GLIDING_SKIN) || dino.isInvisible() || bone.isHidden()) return;
        BakedGeoModel model = GeckoLibCache.getBakedModels().get(getGeoModel().getModelResource(animatable));
        if (model == null) return;
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(PICTURE));
        Matrix4f at = pose.last().pose(), home = now(bone).invert();
        Vector3f p = new Vector3f(), up = new Vector3f();
        for (Side s : BUILT.computeIfAbsent(model, GeneGlideLayer::build)) {
            Vector3f hand = home.transformPosition(now(s.hand).transformPosition(new Vector3f(s.tip))), foot = home.transformPosition(now(s.foot).transformPosition(new Vector3f(s.ankle)));
            Vector3f[][] net = new Vector3f[LONG + 1][WIDE + 1];
            for (int i = 0; i <= LONG; i++) {
                float t = i / (float) LONG, bow = (float) Math.sin(t * Math.PI) * 0.07F;
                Vector3f in = new Vector3f(s.shoulder).lerp(s.hip, t), edge = new Vector3f(hand).lerp(foot, t).lerp(in, bow);
                for (int j = 0; j <= WIDE; j++) {
                    float w = j / (float) WIDE;
                    net[i][j] = new Vector3f(in).lerp(edge, w).add(0.0F, (float) Math.sin(w * Math.PI) * (float) Math.sin(t * Math.PI) * 0.12F * in.distance(edge), 0.0F); // the air fills it
                }
            }
            up.set(net[LONG][0]).sub(net[0][0]).cross(p.set(net[LONG / 2][WIDE]).sub(net[LONG / 2][0]));
            if (up.lengthSquared() < 1.0E-8F) up.set(0.0F, 1.0F, 0.0F);
            if (up.y < 0.0F) up.negate();
            pose.last().normal().transform(up).normalize();
            for (int i = 0; i < LONG; i++) for (int j = 0; j < WIDE; j++) {
                corner(out, at, up, net[i][j], i, j, packedLight, packedOverlay);
                corner(out, at, up, net[i][j + 1], i, j + 1, packedLight, packedOverlay);
                corner(out, at, up, net[i + 1][j + 1], i + 1, j + 1, packedLight, packedOverlay);
                corner(out, at, up, net[i + 1][j], i + 1, j, packedLight, packedOverlay);
            }
        }
    }

    private static void corner(VertexConsumer out, Matrix4f at, Vector3f n, Vector3f p, int i, int j, int light, int overlay) {
        out.addVertex(at, p.x, p.y, p.z).setColor(0xFFFFFFFF).setUv(i / (float) LONG, j / (float) WIDE).setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z);
    }

    /** From the space of a bone to that of the model as it is drawn in this frame. */
    private static Matrix4f now(GeoBone b) {
        Matrix4f m = b.getParent() == null ? new Matrix4f() : now(b.getParent());
        float x = b.getPivotX() / 16.0F, y = b.getPivotY() / 16.0F, z = b.getPivotZ() / 16.0F;
        return m.translate(x - b.getPosX() / 16.0F, y + b.getPosY() / 16.0F, z + b.getPosZ() / 16.0F).rotateZ(b.getRotZ()).rotateY(b.getRotY()).rotateX(b.getRotX()).scale(b.getScaleX(), b.getScaleY(), b.getScaleZ()).translate(-x, -y, -z);
    }

    private static List<Side> build(BakedGeoModel model) {
        List<Side> out = new ArrayList<>();
        GeneShape shape = GeneShape.of(model);
        for (String s : new String[]{"l", "r"}) {
            GeoBone arm = first(model, "f" + s + "_upper", s + "_arm", s + "_wing"), leg = first(model, "b" + s + "_upper", s + "_thigh"), foot = first(model, "b" + s + "_toe", s + "_toe", "b" + s + "_foot", s + "_foot");
            if (arm == null || leg == null || foot == null) continue;
            // the point of the arm that is furthest from the shoulder
            Matrix4f rest = GeneShape.atRest(arm);
            Vector3f from = rest.transformPosition(new Vector3f(arm.getPivotX() / 16.0F, arm.getPivotY() / 16.0F, arm.getPivotZ() / 16.0F)), tip = null;
            GeoBone hand = arm;
            List<GeoBone> bones = new ArrayList<>();
            GeneShape.collect(arm, bones);
            for (GeoBone b : bones) {
                if (b.getName().contains("feather") || b.getName().contains("primaries") || b.getName().contains("secondaries") || b.getName().contains("tertials")) continue;
                Matrix4f m = GeneShape.atRest(b);
                for (GeoCube c : b.getCubes()) {
                    Vector3f mid = new Vector3f();
                    List<Vector3f> corners = GeneShape.corners(c);
                    if (corners.isEmpty()) continue;
                    corners.forEach(mid::add);
                    mid.div(corners.size());
                    if (tip == null || m.transformPosition(new Vector3f(mid)).distance(from) > GeneShape.atRest(hand).transformPosition(new Vector3f(tip)).distance(from)) {
                        tip = mid;
                        hand = b;
                    }
                }
            }
            if (tip == null) continue;
            float side = Math.signum(from.x);
            out.add(new Side(flank(shape, side, from.z), flank(shape, side, leg.getPivotZ() / 16.0F), hand, tip, foot, new Vector3f(foot.getPivotX() / 16.0F, foot.getPivotY() / 16.0F, foot.getPivotZ() / 16.0F)));
        }
        return out;
    }

    private static Vector3f flank(GeneShape shape, float side, float z) {
        GeneShape.Slice s = shape.at("body", z);
        return s == null ? new Vector3f(side * 0.1F, (shape.bodyBottom + shape.bodyTop) * 0.5F, z) : new Vector3f(side * s.half() * 0.86F, s.bottom() + s.height() * 0.42F, z);
    }

    private static GeoBone first(BakedGeoModel model, String... names) {
        for (String n : names) if (model.getBone(n).isPresent()) return model.getBone(n).get();
        return null;
    }
}
