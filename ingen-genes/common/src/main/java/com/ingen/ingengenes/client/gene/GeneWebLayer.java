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
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * 2.0.77: the feet of a duck (ExtraGene.WEBBED_FEET). In the embryo of every bird there is skin between the toes; GREM1 keeps it alive in ducks, elsewhere it dies away.
 * An orange web spans the toes of every foot and stands out a little in front of them. Its outline is that of the toes themselves, taken from the model once.
 */
public class GeneWebLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private static final ResourceLocation PICTURE = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/web.png");

    /** The ankle end, the edge from one side to the other, and the way up, in the space of the foot (blocks). */
    private record Web(Vector3f heel, List<Vector3f> edge, Vector3f up) {}

    private static final Map<BakedGeoModel, Map<String, Web>> BUILT = new WeakHashMap<>();

    public GeneWebLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        String name = bone.getName();
        if (!name.endsWith("_toe") && !name.endsWith("_foot") || !(animatable instanceof BaseDinoEntity dino) || !dino.hasGene(ExtraGene.WEBBED_FEET) || dino.isInvisible() || bone.isHidden()) return;
        BakedGeoModel model = GeckoLibCache.getBakedModels().get(getGeoModel().getModelResource(animatable));
        if (model == null) return;
        Web web = BUILT.computeIfAbsent(model, m -> new HashMap<>()).computeIfAbsent(name, k -> build(bone));
        if (web.edge.isEmpty()) return;
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(PICTURE));
        Matrix4f at = pose.last().pose();
        Vector3f n = pose.last().normal().transform(new Vector3f(web.up)).normalize();
        int last = web.edge.size() - 1;
        for (int i = 0; i < last; i++) {
            float u0 = i / (float) last, u1 = (i + 1) / (float) last;
            corner(out, at, n, web.heel, u0, 0.0F, packedLight, packedOverlay);
            corner(out, at, n, web.edge.get(i), u0, 1.0F, packedLight, packedOverlay);
            corner(out, at, n, web.edge.get(i + 1), u1, 1.0F, packedLight, packedOverlay);
            corner(out, at, n, web.heel, u1, 0.0F, packedLight, packedOverlay);
        }
    }

    private static void corner(VertexConsumer out, Matrix4f at, Vector3f n, Vector3f p, float u, float v, int light, int overlay) {
        out.addVertex(at, p.x, p.y, p.z).setColor(0xFFFFFFFF).setUv(u, v).setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z);
    }

    private static Web build(GeoBone foot) {
        List<Vector3f> low = new ArrayList<>(), edge = new ArrayList<>();
        Web none = new Web(new Vector3f(), edge, new Vector3f(0.0F, 1.0F, 0.0F));
        for (GeoBone c : foot.getChildBones()) if (c.getName().endsWith("_toe")) return none; // the toes are a part of their own
        Matrix4f rest = GeneShape.atRest(foot);
        float floor = Float.MAX_VALUE, top = -Float.MAX_VALUE;
        for (GeoCube c : foot.getCubes()) for (Vector3f p : GeneShape.corners(c)) {
            rest.transformPosition(p);
            low.add(p);
            floor = Math.min(floor, p.y);
            top = Math.max(top, p.y);
        }
        if (low.isEmpty() || floor > 0.2F) return none;
        float height = floor + Math.min(top - floor, 0.12F) * 0.45F, limit = floor + Math.max(0.03F, (top - floor) * 0.5F), x0 = Float.MAX_VALUE, x1 = -Float.MAX_VALUE, front = Float.MAX_VALUE, back = -Float.MAX_VALUE;
        low.removeIf(p -> p.y > limit);
        for (Vector3f p : low) {
            x0 = Math.min(x0, p.x);
            x1 = Math.max(x1, p.x);
            front = Math.min(front, p.z);
            back = Math.max(back, p.z);
        }
        float mid = (x0 + x1) * 0.5F, half = (x1 - x0) * 0.5F, root = Math.min(back, front + Math.max(half * 2.2F, (back - front) * 0.75F));
        Matrix4f home = new Matrix4f(rest).invert();
        // five scallops from side to side: the skin hangs back between the tips of the toes
        int steps = 24;
        for (int i = 0; i <= steps; i++) {
            float a = (i / (float) steps * 2.0F - 1.0F) * 1.12F, scallop = 1.0F - 0.13F * Math.abs((float) Math.sin(i / (float) steps * Math.PI * 3.0D));
            float reach = (root - front) * 1.16F, sx = (float) Math.sin(a) * half * 1.32F, sz = (float) Math.cos(a) * reach;
            edge.add(home.transformPosition(new Vector3f(mid + sx * scallop, height, root - sz * scallop)));
        }
        return new Web(home.transformPosition(new Vector3f(mid, height + 0.01F, root)), edge, home.transformDirection(new Vector3f(0.0F, 1.0F, 0.0F)));
    }
}
