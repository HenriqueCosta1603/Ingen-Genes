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

/** 2.0.75: what genes let grow on the back: the armour of a crocodile (ExtraGene.BONE_PLATES) and the shell of a turtle (ExtraGene.SHELL). Built to the measure of each species. */
public class GeneArmourLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private static final ResourceLocation PLATE = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/plate.png");
    private static final ResourceLocation SHELL = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/shell.png");

    /** Corners in blocks, a lean about the long axis and a slope along the back at the foot of the box, and the strip of the picture (0..1 from its top) that it shows. */
    private record Box(float x0, float y0, float z0, float x1, float y1, float z1, float lean, float slope, float footX, float footY, float v0, float v1) {}

    private record Armour(Map<String, List<Box>> plates, Map<String, List<Box>> shell) {}

    private static final Map<BakedGeoModel, Armour> BUILT = new WeakHashMap<>();

    public GeneArmourLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!(animatable instanceof BaseDinoEntity dino) || dino.isInvisible() || bone.isHidden()) return;
        boolean plates = dino.hasGene(ExtraGene.BONE_PLATES), shell = dino.hasGene(ExtraGene.SHELL);
        if (!plates && !shell) return;
        ResourceLocation geo = getGeoModel().getModelResource(animatable);
        BakedGeoModel model = GeckoLibCache.getBakedModels().get(geo);
        if (model == null) return;
        Armour armour = BUILT.computeIfAbsent(model, GeneArmourLayer::build);
        List<Box> p = plates ? armour.plates.get(bone.getName()) : null, s = shell ? armour.shell.get(bone.getName()) : null;
        if (p == null && s == null) return;
        int tone = 0xFF000000 | GeneSkins.tone(dino.getActiveTexture(), geo, dino.extraGenes());
        float grown = Mth.clamp(0.35F + 0.65F * dino.growth(), 0.0F, 1.0F);
        if (s != null) draw(s, SHELL, true, FastColor.ARGB32.lerp(0.72F, tone, 0xFFF2E4C8), 1.0F, pose, buffers, packedLight, packedOverlay);
        if (p != null && s == null) draw(p, PLATE, false, FastColor.ARGB32.lerp(0.38F, tone, 0xFFE4D6B4), grown, pose, buffers, packedLight, packedOverlay);
    }

    // ------------------------------------------------------------------ building

    private static Armour build(BakedGeoModel model) {
        GeneShape shape = GeneShape.of(model);
        Map<String, List<Box>> plates = new HashMap<>(), shell = new HashMap<>();
        List<GeoBone> bones = new ArrayList<>();
        for (GeoBone b : model.topLevelBones()) GeneShape.collect(b, bones);
        float size = Math.max(0.35F, shape.bodyTop - shape.bodyBottom);
        for (GeoBone b : bones) {
            String name = b.getName();
            List<GeneShape.Slice> slices = shape.slices(name);
            if (slices.isEmpty()) continue;
            float from = slices.get(0).z(), to = slices.get(slices.size() - 1).z();
            List<Box> row = new ArrayList<>();
            armour(shape, name, from, to, size, row);
            plates.put(name, row);
            if (!name.equals("body")) continue;
            // the shell: rings of scutes from the shoulders to the hips, widest in the middle
            List<Box> dome = new ArrayList<>();
            int rings = Mth.clamp(Math.round((to - from) / (size * 0.24F)), 5, 12);
            for (int i = 0; i < rings; i++) {
                float z0 = Mth.lerp(i / (float) rings, from, to), z1 = Mth.lerp((i + 1) / (float) rings, from, to);
                float half = 0.0F, top = -99.0F, bottom = 99.0F;
                for (GeneShape.Slice s : slices) if (s.z() >= z0 - 0.04F && s.z() <= z1 + 0.04F) {
                    half = Math.max(half, s.half());
                    top = Math.max(top, s.top());
                    bottom = Math.min(bottom, s.bottom());
                }
                if (half <= 0.0F) continue;
                float k = (i + 0.5F) / rings * 2.0F - 1.0F, arch = Mth.sqrt(Math.max(0.0F, 1.0F - k * k)), tall = top - bottom, odd = (i & 1) * 0.012F;
                float rim = bottom + tall * (0.40F + 0.12F * (1.0F - arch));
                dome.add(box(half * 1.16F + odd, rim, rim + tall * 0.13F, z0, z1, 0.75F, 1.0F));
                dome.add(box(half * 1.07F + odd, rim, top + tall * 0.03F + odd, z0, z1, 0.0F, 0.5F));
                dome.add(box(half * (0.74F + 0.18F * arch) + odd, top, top + tall * (0.06F + 0.07F * arch) + odd, z0, z1, 0.25F, 0.5F));
                dome.add(box(half * (0.36F + 0.22F * arch) + odd, top, top + tall * (0.08F + 0.16F * arch) + odd, z0, z1, 0.25F, 0.5F));
            }
            shell.put(name, dome);
        }
        return new Armour(plates, shell);
    }

    /**
     * Osteoderms as a crocodile wears them: low keeled shields in cross rows that lie on the back and follow its curve, four to six abreast.
     * On the tail the two outer keels rise into a double crest of low teeth, which becomes a single one towards the tip.
     */
    private static void armour(GeneShape shape, String name, float from, float to, float size, List<Box> row) {
        boolean tail = name.startsWith("tail"), neck = name.startsWith("neck");
        int number = name.replaceAll("\\D", "").isEmpty() ? 1 : Integer.parseInt(name.replaceAll("\\D", ""));
        float along = tail ? (number - 0.5F) / Math.max(1, shape.tail) : 0.0F;
        int pairs = tail ? along < 0.3F ? 2 : along < 0.7F ? 1 : 0 : !neck && shape.at(name, (from + to) * 0.5F).half() > size * 0.42F ? 3 : 2;
        for (float z = from; z < to; ) {
            GeneShape.Slice s = shape.at(name, z);
            float pitch = Mth.clamp(s.half() * 0.90F / Math.max(1, pairs), 0.09F, Math.max(0.10F, size * 0.26F));
            GeneShape.Slice before = shape.at(name, Math.max(from, z - pitch * 0.5F)), after = shape.at(name, Math.min(to, z + pitch * 1.5F));
            float slope = Mth.clamp((float) -Math.atan2(after.topAt(0.0F) - before.topAt(0.0F), Math.max(0.05F, after.z() - before.z())), -1.2F, 1.2F);
            float step = pitch * Mth.cos(slope), end = Math.min(to, z + step), mid = (z + end) * 0.5F; // on a steep neck the rows follow the skin
            if (end - z < step * 0.45F) break;
            s = shape.at(name, mid);
            if (s.height() < shape.at(name, (from + to) * 0.5F).height() * 0.4F) { // only the lower lip of a joint
                z = end;
                continue;
            }
            float deep = (end - z) * 0.47F / Mth.cos(slope);
            if (pairs == 0) tooth(row, s, 0.0F, 0.0F, slope, mid, deep, pitch * 0.95F);
            for (int k = 0; k < pairs; k++) for (int side = -1; side <= 1; side += 2) {
                float x = side * pitch * (k + 0.5F), w = pitch * 0.46F;
                if (Math.abs(x) > s.half()) continue;
                float lean = Mth.clamp((float) Math.atan2(s.topAt(x + side * w) - s.topAt(x - side * w), 2.0F * w), neck ? -0.35F : -1.0F, 0.0F) * side;
                if (tail && k == pairs - 1) {
                    tooth(row, s, x, lean * 0.4F, slope, mid, deep, pitch * (0.42F + 0.45F * along));
                    continue;
                }
                float foot = neck ? Math.max(s.topAt(x), s.topAt(0.0F) - pitch * (0.10F + 0.35F * k)) : s.topAt(x);
                row.add(new Box(x - w, foot - pitch * 0.12F, mid - deep, x + w, foot + pitch * 0.12F, mid + deep, lean, slope, x, foot, 0.0F, 0.5F));
                row.add(new Box(x - w * 0.42F, foot, mid - deep * 0.86F, x + w * 0.42F, foot + pitch * 0.28F, mid + deep * 0.92F, lean, slope, x, foot, 0.5F, 0.75F));
                row.add(new Box(x - w * 0.18F, foot, mid - deep * 0.30F, x + w * 0.18F, foot + pitch * 0.42F, mid + deep * 0.92F, lean, slope, x, foot, 0.75F, 1.0F));
            }
            z = end;
        }
    }

    /** One tooth of the crest of the tail: a low shield whose keel stands up and leans back. */
    private static void tooth(List<Box> row, GeneShape.Slice s, float x, float lean, float slope, float mid, float deep, float high) {
        float foot = s.topAt(x), thin = Math.max(0.02F, high * 0.16F);
        row.add(new Box(x - thin * 2.2F, foot - high * 0.2F, mid - deep, x + thin * 2.2F, foot + high * 0.16F, mid + deep, lean, slope, x, foot, 0.0F, 0.5F));
        row.add(new Box(x - thin, foot, mid - deep * 0.6F, x + thin, foot + high * 0.55F, mid + deep, lean, slope, x, foot, 0.5F, 0.75F));
        row.add(new Box(x - thin * 0.7F, foot, mid + deep * 0.05F, x + thin * 0.7F, foot + high, mid + deep, lean, slope, x, foot, 0.75F, 1.0F));
    }

    private static Box box(float half, float y0, float y1, float z0, float z1, float v0, float v1) {
        return new Box(-half, y0, z0, half, y1, z1, 0.0F, 0.0F, 0.0F, 0.0F, v0, v1);
    }

    // ------------------------------------------------------------------ drawing

    private static void draw(List<Box> boxes, ResourceLocation picture, boolean rings, int colour, float grown, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(picture));
        Matrix4f at = new Matrix4f();
        Matrix3f turn = new Matrix3f();
        for (Box b : boxes) {
            at.set(pose.last().pose());
            turn.set(pose.last().normal());
            if (!rings) {
                float mid = (b.z0 + b.z1) * 0.5F;
                at.translate(b.footX, b.footY, mid).rotateZ(b.lean).rotateX(b.slope).scale(1.0F, grown, 1.0F).translate(-b.footX, -b.footY, -mid);
                turn.rotateZ(b.lean).rotateX(b.slope);
                face(out, at, turn, colour, light, overlay, 1, 0, 0, b.x1, b.y0, b.z1, b.x1, b.y0, b.z0, b.x1, b.y1, b.z0, b.x1, b.y1, b.z1, 1.0F, b.v0, b.v1);
                face(out, at, turn, colour, light, overlay, -1, 0, 0, b.x0, b.y0, b.z0, b.x0, b.y0, b.z1, b.x0, b.y1, b.z1, b.x0, b.y1, b.z0, 1.0F, b.v0, b.v1);
                face(out, at, turn, colour, light, overlay, 0, 1, 0, b.x0, b.y1, b.z1, b.x1, b.y1, b.z1, b.x1, b.y1, b.z0, b.x0, b.y1, b.z0, 1.0F, b.v0, b.v1);
                face(out, at, turn, colour, light, overlay, 0, 0, 1, b.x1, b.y0, b.z1, b.x0, b.y0, b.z1, b.x0, b.y1, b.z1, b.x1, b.y1, b.z1, 1.0F, b.v0, b.v1);
                face(out, at, turn, colour, light, overlay, 0, 0, -1, b.x0, b.y0, b.z0, b.x1, b.y0, b.z0, b.x1, b.y1, b.z0, b.x0, b.y1, b.z0, 1.0F, b.v0, b.v1);
                continue;
            }
            // one scute of the shell to every ring
            float along = 0.5F, across = Math.max(1, Math.round((b.x1 - b.x0) / (b.z1 - b.z0))) * 0.5F;
            face(out, at, turn, colour, light, overlay, 1, 0, 0, b.x1, b.y0, b.z1, b.x1, b.y0, b.z0, b.x1, b.y1, b.z0, b.x1, b.y1, b.z1, along, b.v0, b.v1);
            face(out, at, turn, colour, light, overlay, -1, 0, 0, b.x0, b.y0, b.z0, b.x0, b.y0, b.z1, b.x0, b.y1, b.z1, b.x0, b.y1, b.z0, along, b.v0, b.v1);
            face(out, at, turn, colour, light, overlay, 0, 1, 0, b.x0, b.y1, b.z1, b.x1, b.y1, b.z1, b.x1, b.y1, b.z0, b.x0, b.y1, b.z0, across, 0.0F, 0.5F);
            face(out, at, turn, colour, light, overlay, 0, -1, 0, b.x0, b.y0, b.z0, b.x1, b.y0, b.z0, b.x1, b.y0, b.z1, b.x0, b.y0, b.z1, across, 0.9F, 1.0F);
            face(out, at, turn, colour, light, overlay, 0, 0, 1, b.x1, b.y0, b.z1, b.x0, b.y0, b.z1, b.x0, b.y1, b.z1, b.x1, b.y1, b.z1, across, b.v0, b.v1);
            face(out, at, turn, colour, light, overlay, 0, 0, -1, b.x0, b.y0, b.z0, b.x1, b.y0, b.z0, b.x1, b.y1, b.z0, b.x0, b.y1, b.z0, across, b.v0, b.v1);
        }
    }

    /** Two lower corners, then two upper ones. */
    private static void face(VertexConsumer out, Matrix4f at, Matrix3f turn, int colour, int light, int overlay, float nx, float ny, float nz,
                             float ax, float ay, float az, float bx, float by, float bz, float cx, float cy, float cz, float dx, float dy, float dz, float u, float v0, float v1) {
        Vector3f n = turn.transform(new Vector3f(nx, ny, nz)).normalize();
        out.addVertex(at, ax, ay, az).setColor(colour).setUv(0.0F, v1).setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z);
        out.addVertex(at, bx, by, bz).setColor(colour).setUv(u, v1).setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z);
        out.addVertex(at, cx, cy, cz).setColor(colour).setUv(u, v0).setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z);
        out.addVertex(at, dx, dy, dz).setColor(colour).setUv(0.0F, v0).setOverlay(overlay).setLight(light).setNormal(n.x, n.y, n.z);
    }
}
