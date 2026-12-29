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
import net.minecraft.util.FastColor;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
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
 * 2.0.77: the fins of a plumed basilisk (ExtraGene.WATER_RUN): a round crest on the back of the head, a sail of skin between rays along the back and a second one on the root of the tail.
 * Tall on males, a low comb on females and hatchlings. Follows the back of each species.
 */
public class GeneFinLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private static final ResourceLocation PICTURE = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/fin.png");

    /** A ray of the sail: where its foot stands (blocks, space of the bone), how tall it is on a grown male, and how far along the sail it is, in picture widths. */
    private record Ray(float y, float z, float high, float u) {}

    private static final Map<BakedGeoModel, Map<String, List<Ray>>> BUILT = new WeakHashMap<>();

    public GeneFinLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        String name = bone.getName();
        if (!name.equals("body") && !name.equals("head") && !name.startsWith("tail") || !(animatable instanceof BaseDinoEntity dino) || !dino.hasGene(ExtraGene.WATER_RUN) || dino.isInvisible() || bone.isHidden()) return;
        ResourceLocation geo = getGeoModel().getModelResource(animatable);
        BakedGeoModel model = GeckoLibCache.getBakedModels().get(geo);
        if (model == null) return;
        List<Ray> rays = BUILT.computeIfAbsent(model, GeneFinLayer::build).get(name);
        if (rays == null || rays.size() < 2) return;
        int colour = 0xFF000000 | FastColor.ARGB32.lerp(0.62F, 0xFF000000 | GeneSkins.tone(dino.getActiveTexture(), geo, dino.extraGenes()), 0xFF5CC06A);
        float grown = Mth.clamp(0.2F + 0.8F * dino.growth(), 0.0F, 1.0F) * (dino.isMale() ? 1.0F : 0.42F);
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(PICTURE));
        Matrix4f at = pose.last().pose();
        Vector3f n = pose.last().normal().transform(new Vector3f(1.0F, 0.35F, 0.0F)).normalize();
        for (int i = 0; i + 1 < rays.size(); i++) {
            Ray a = rays.get(i), b = rays.get(i + 1);
            corner(out, at, n, a, 0.0F, 1.0F, colour, packedLight, packedOverlay);
            corner(out, at, n, b, 0.0F, 1.0F, colour, packedLight, packedOverlay);
            corner(out, at, n, b, b.high * grown, 0.0F, colour, packedLight, packedOverlay);
            corner(out, at, n, a, a.high * grown, 0.0F, colour, packedLight, packedOverlay);
        }
    }

    private static void corner(VertexConsumer out, Matrix4f at, Vector3f n, Ray r, float up, float v, int colour, int light, int overlay) {
        out.addVertex(at, 0.0F, r.y + up, r.z + up * 0.18F).setColor(colour).setUv(r.u, v).setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z); // the rays lean back
    }

    private static Map<String, List<Ray>> build(BakedGeoModel model) {
        GeneShape shape = GeneShape.of(model);
        Map<String, List<Ray>> out = new HashMap<>();
        List<GeneShape.Slice> trunk = shape.slices("body");
        if (trunk.isEmpty()) return out;
        float deep = 0.0F;
        for (GeneShape.Slice s : trunk) deep = Math.max(deep, s.height());
        float wide = deep * 0.55F; // of one picture (four rays)
        List<GeoBone> bones = new ArrayList<>();
        for (GeoBone b : model.topLevelBones()) GeneShape.collect(b, bones);
        for (GeoBone b : bones) {
            String name = b.getName();
            boolean tail = name.startsWith("tail"), head = name.equals("head");
            List<GeneShape.Slice> slices = shape.slices(name);
            if (!tail && !head && !name.equals("body") || slices.size() < 2) continue;
            int number = name.replaceAll("\\D", "").isEmpty() ? 1 : Integer.parseInt(name.replaceAll("\\D", ""));
            float from = slices.get(0).z(), to = slices.get(slices.size() - 1).z(), long_ = to - from;
            if (head) from = to - Math.min(long_ * 0.5F, deep * 0.6F);
            int steps = Mth.clamp(Math.round((to - from) / 0.05F), 4, 40);
            List<Ray> rays = new ArrayList<>();
            for (int i = 0; i <= steps; i++) {
                float k = i / (float) steps, z = Mth.lerp(k, from, to), high;
                GeneShape.Slice s = shape.at(name, z);
                float foot = 0.0F;
                int m = 0;
                for (int j = -2; j <= 2; j++) { // evens out the steps between the cubes
                    GeneShape.Slice o = shape.at(name, z + j * 0.05F);
                    if (o == null || o.height() < s.height() * 0.5F) continue;
                    foot += o.topAt(0.0F);
                    m++;
                }
                foot = (m == 0 ? s.topAt(0.0F) : foot / m) - 0.03F;
                if (head) high = deep * 0.52F * Mth.sqrt(Math.max(0.0F, Mth.sin((float) Math.PI * Mth.clamp(k * 0.86F, 0.0F, 1.0F))));
                else if (!tail) high = deep * (0.10F + 0.44F * Mth.sin((float) Math.PI * Mth.clamp(k * 0.94F, 0.0F, 1.0F)));
                else {
                    float at = (number - 1 + k) / Math.max(1, shape.tail);
                    if (at > 0.62F) high = 0.0F;
                    else high = deep * (0.17F + 0.20F * Mth.sin((float) Math.PI * Math.min(1.0F, at / 0.5F))) * Mth.clamp((0.62F - at) / 0.3F, 0.0F, 1.0F);
                }
                if (tail && high <= 0.0F && !rays.isEmpty() && rays.get(rays.size() - 1).high <= 0.0F) break;
                rays.add(new Ray(foot, z, high, (z - from) / wide));
            }
            out.put(name, rays);
        }
        return out;
    }
}
