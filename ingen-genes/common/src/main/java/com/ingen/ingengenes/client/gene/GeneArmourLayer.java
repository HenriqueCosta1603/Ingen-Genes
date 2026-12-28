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

/** 2.0.75: what genes let grow on the back: two rows of bony plates (ExtraGene.BONE_PLATES) and the shell of a turtle (ExtraGene.SHELL). Built to the measure of each species. */
public class GeneArmourLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private static final ResourceLocation PLATE = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/plate.png");
    private static final ResourceLocation SHELL = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/gene/shell.png");

    /** Corners in blocks, a lean about the long axis at the foot of the box, and the strip of the picture (0..1 from its top) that the sides show. */
    private record Box(float x0, float y0, float z0, float x1, float y1, float z1, float lean, float footX, float footY, float v0, float v1) {}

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
        if (s != null) draw(s, SHELL, FastColor.ARGB32.lerp(0.72F, tone, 0xFFF2E4C8), 1.0F, pose, buffers, packedLight, packedOverlay);
        if (p != null && s == null) draw(p, PLATE, FastColor.ARGB32.lerp(0.55F, tone, 0xFFFFF0D8), grown, pose, buffers, packedLight, packedOverlay);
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
            // plates, largest over the hips
            List<Box> row = new ArrayList<>();
            boolean left = name.hashCode() % 2 == 0;
            for (float z = from; z < to; ) {
                GeneShape.Slice s = shape.at(name, z);
                float high = Mth.clamp(s.height() * 0.58F, size * 0.10F, size * 0.62F), step = high * 0.62F;
                s = shape.at(name, Math.min(to, z + step * 0.5F));
                float mid = z + step * 0.5F, x = s.half() * 0.24F * (left ? 1.0F : -1.0F), thick = Math.max(0.035F, high * 0.075F), foot = s.top() - high * 0.10F;
                float[] wide = {0.50F, 0.86F, 1.0F, 0.72F, 0.34F};
                for (int i = 0; i < wide.length; i++) {
                    float half = high * 0.42F * wide[i], t = thick * (1.0F - 0.12F * i);
                    row.add(new Box(x - t, foot + high * i / 5.0F, mid - half, x + t, foot + high * (i + 1) / 5.0F, mid + half, left ? -0.24F : 0.24F, x, foot, 0.8F - i * 0.2F, 1.0F - i * 0.2F));
                }
                left = !left;
                z += step;
            }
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

    private static Box box(float half, float y0, float y1, float z0, float z1, float v0, float v1) {
        return new Box(-half, y0, z0, half, y1, z1, 0.0F, 0.0F, 0.0F, v0, v1);
    }

    // ------------------------------------------------------------------ drawing

    private static void draw(List<Box> boxes, ResourceLocation picture, int colour, float grown, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
        VertexConsumer out = buffers.getBuffer(RenderType.entityCutoutNoCull(picture));
        Matrix4f at = new Matrix4f();
        Matrix3f turn = new Matrix3f();
        for (Box b : boxes) {
            at.set(pose.last().pose());
            turn.set(pose.last().normal());
            if (b.lean != 0.0F) {
                at.translate(b.footX, b.footY, 0.0F).rotateZ(b.lean).scale(grown).translate(-b.footX, -b.footY, 0.0F);
                turn.rotateZ(b.lean);
                float mid = (b.z0 + b.z1) * 0.5F;
                at.translate(0.0F, 0.0F, mid / grown - mid);
            }
            float along = Math.min(1.0F, (b.z1 - b.z0) * 1.6F), across = Math.min(1.0F, (b.x1 - b.x0) * 1.6F), deep = 0.25F;
            if (b.lean == 0.0F) { // one scute of the shell to every ring
                along = 0.5F;
                across = Math.max(1, Math.round((b.x1 - b.x0) / (b.z1 - b.z0))) * 0.5F;
                deep = 0.5F;
            }
            face(out, at, turn, colour, light, overlay, 1, 0, 0, b.x1, b.y0, b.z1, b.x1, b.y0, b.z0, b.x1, b.y1, b.z0, b.x1, b.y1, b.z1, along, b.v0, b.v1);
            face(out, at, turn, colour, light, overlay, -1, 0, 0, b.x0, b.y0, b.z0, b.x0, b.y0, b.z1, b.x0, b.y1, b.z1, b.x0, b.y1, b.z0, along, b.v0, b.v1);
            face(out, at, turn, colour, light, overlay, 0, 1, 0, b.x0, b.y1, b.z1, b.x1, b.y1, b.z1, b.x1, b.y1, b.z0, b.x0, b.y1, b.z0, across, deep == 0.5F ? 0.0F : b.v0, deep == 0.5F ? 0.5F : Math.min(b.v1, b.v0 + deep));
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
