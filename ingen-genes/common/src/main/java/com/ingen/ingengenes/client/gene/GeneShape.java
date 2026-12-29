package com.ingen.ingengenes.client.gene;

import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.jetbrains.annotations.Nullable;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.cache.object.GeoCube;
import software.bernie.geckolib.cache.object.GeoQuad;
import software.bernie.geckolib.cache.object.GeoVertex;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/** 2.0.75: the body of a model at rest, measured once: how high and wide every part is, for all that genes of other animals put on it (blocks, before the renderer's scale; the head looks towards -z). */
public final class GeneShape {
    private static final Map<BakedGeoModel, GeneShape> KNOWN = new WeakHashMap<>();

    /** One slice of a part, a pixel thick. over = height of the back above every pixel from the middle outwards. */
    public record Slice(float z, float top, float bottom, float half, float[] over) {
        public float height() { return top - bottom; }

        /** Height of the back this far out from the middle. */
        public float topAt(float x) {
            float at = Math.min(over.length - 1.001F, Math.max(0.0F, Math.abs(x) * 16.0F - 0.5F));
            int i = Math.max(0, (int) at);
            return i + 1 >= over.length ? over[i] : over[i] + (over[i + 1] - over[i]) * (at - i);
        }
    }

    /** Lowest and highest point of the trunk, standing. */
    public final float bodyBottom, bodyTop;
    /** Highest point of all of it, standing. */
    public final float top;
    /** Parts of the back, in the space of their own bone. */
    private final Map<String, List<Slice>> slices = new HashMap<>();
    public final int neck, tail;

    public static GeneShape of(BakedGeoModel model) {
        return KNOWN.computeIfAbsent(model, GeneShape::new);
    }

    private GeneShape(BakedGeoModel model) {
        float[] y = {Float.MAX_VALUE, -Float.MAX_VALUE, 1.0F};
        int necks = 0, tails = 0;
        List<GeoBone> all = new ArrayList<>();
        for (GeoBone b : model.topLevelBones()) collect(b, all);
        for (GeoBone b : all) {
            String name = b.getName();
            Matrix4f here = atRest(b);
            for (GeoCube c : b.getCubes()) for (Vector3f p : corners(c)) y[2] = Math.max(y[2], here.transformPosition(p).y);
            boolean neckBone = name.matches("neck(_\\d+)?"), tailBone = name.matches("tail(_\\d+)?");
            if (neckBone) necks++;
            if (tailBone) tails++;
            if (!neckBone && !tailBone && !name.equals("body") && !name.equals("head") && !name.equals("jaw")) continue;
            slices.put(name, slice(b));
            if (name.equals("body")) {
                Matrix4f at = atRest(b);
                for (GeoCube c : b.getCubes()) for (Vector3f p : corners(c)) {
                    at.transformPosition(p);
                    y[0] = Math.min(y[0], p.y);
                    y[1] = Math.max(y[1], p.y);
                }
            }
        }
        bodyBottom = y[0] > y[1] ? 0.5F : y[0];
        bodyTop = y[0] > y[1] ? 1.0F : y[1];
        top = y[2];
        neck = necks;
        tail = tails;
    }

    public List<Slice> slices(String bone) {
        return slices.getOrDefault(bone, List.of());
    }

    static void collect(GeoBone bone, List<GeoBone> into) {
        into.add(bone);
        for (GeoBone c : bone.getChildBones()) collect(c, into);
    }

    /** From the space of a bone to that of the model, nothing moved yet. */
    static Matrix4f atRest(GeoBone bone) {
        Matrix4f m = bone.getParent() == null ? new Matrix4f() : atRest(bone.getParent());
        var rest = bone.getInitialSnapshot();
        float px = bone.getPivotX() / 16.0F, py = bone.getPivotY() / 16.0F, pz = bone.getPivotZ() / 16.0F;
        m.translate(px, py, pz);
        if (rest != null) m.rotateZ(rest.getRotZ()).rotateY(rest.getRotY()).rotateX(rest.getRotX());
        return m.translate(-px, -py, -pz);
    }

    static Matrix4f ofCube(GeoCube c) {
        float px = (float) c.pivot().x / 16.0F, py = (float) c.pivot().y / 16.0F, pz = (float) c.pivot().z / 16.0F;
        return new Matrix4f().translate(px, py, pz).rotateZ((float) c.rotation().z).rotateY((float) c.rotation().y).rotateX((float) c.rotation().x).translate(-px, -py, -pz);
    }

    static List<Vector3f> corners(GeoCube c) {
        Matrix4f m = ofCube(c);
        List<Vector3f> out = new ArrayList<>();
        for (GeoQuad q : c.quads()) if (q != null) for (GeoVertex v : q.vertices()) out.add(m.transformPosition(new Vector3f(v.position())));
        return out;
    }

    /** The point s along the top edge of a face and t down its side. */
    static Vector3f point(GeoQuad q, float s, float t, Vector3f into) {
        Vector3f a = q.vertices()[0].position(), b = q.vertices()[1].position(), d = q.vertices()[3].position();
        return into.set(a.x + (b.x - a.x) * s + (d.x - a.x) * t, a.y + (b.y - a.y) * s + (d.y - a.y) * t, a.z + (b.z - a.z) * s + (d.z - a.z) * t);
    }

    /** Only the thick cubes count: plates, sails and feathers that are there already are no back to stand on. */
    private static List<Slice> slice(GeoBone bone) {
        double widest = 0.0D;
        for (GeoCube c : bone.getCubes()) widest = Math.max(widest, c.size().x);
        Map<Integer, float[]> bins = new java.util.TreeMap<>();
        Map<Integer, Map<Integer, Float>> backs = new HashMap<>();
        Vector3f p = new Vector3f();
        for (GeoCube c : bone.getCubes()) {
            if (c.size().x < widest * 0.22D) continue;
            boolean thick = c.size().x >= widest * 0.45D; // a narrow ridge along the spine only lifts what lies on it
            Matrix4f m = ofCube(c);
            for (GeoQuad q : c.quads()) {
                if (q == null) continue;
                Vector3f a = q.vertices()[0].position(), b = q.vertices()[1].position(), d = q.vertices()[3].position();
                int ns = Math.max(1, (int) Math.ceil(a.distance(b) * 32.0F)), nt = Math.max(1, (int) Math.ceil(a.distance(d) * 32.0F));
                for (int i = 0; i <= ns; i++) for (int j = 0; j <= nt; j++) {
                    m.transformPosition(point(q, i / (float) ns, j / (float) nt, p));
                    backs.computeIfAbsent((int) Math.floor(p.z * 16.0F), k -> new HashMap<>()).merge((int) (Math.abs(p.x) * 16.0F), p.y, Math::max);
                    if (!thick) continue;
                    float[] bin = bins.computeIfAbsent((int) Math.floor(p.z * 16.0F), k -> new float[]{-Float.MAX_VALUE, Float.MAX_VALUE, 0.0F});
                    bin[0] = Math.max(bin[0], p.y);
                    bin[1] = Math.min(bin[1], p.y);
                    bin[2] = Math.max(bin[2], Math.abs(p.x));
                }
            }
        }
        List<Slice> out = new ArrayList<>();
        bins.forEach((z, bin) -> {
            float[] over = new float[(int) (bin[2] * 16.0F) + 1];
            float last = Math.max(bin[0], backs.get(z).getOrDefault(0, bin[0]));
            for (int i = 0; i < over.length; i++) over[i] = last = Math.min(last, backs.get(z).getOrDefault(i, last)); // never higher again further out
            out.add(new Slice((z + 0.5F) / 16.0F, bin[0], bin[1], bin[2], over));
        });
        return out;
    }

    /** The slice nearest to z. */
    @Nullable
    public Slice at(String bone, float z) {
        Slice best = null;
        for (Slice s : slices(bone)) if (best == null || Math.abs(s.z - z) < Math.abs(best.z - z)) best = s;
        return best;
    }
}
