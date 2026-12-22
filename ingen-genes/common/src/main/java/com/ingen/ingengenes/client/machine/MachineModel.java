package com.ingen.ingengenes.client.machine;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.ingen.ingengenes.InGenGenes;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.io.BufferedReader;
import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 2.0.68: model of a machine (assets/ingen_genes/machines/&lt;id&gt;.json, written by scripts/machines/export.py).
 * Bones with cubes, a "work" loop in seconds and a "proc" curve over the recipe progress. Space: pixels, x = right of
 * the viewer, z = towards the viewer. Rotations are applied X, then Y, then Z.
 */
public final class MachineModel {
    static final int SOLID = 0;
    static final int GLASS = 1;
    static final int GLOW = 2;
    /** Floats per vertex: x, y, z, u, v, nx, ny, nz. */
    static final int STRIDE = 8;
    private static final Map<String, MachineModel> CACHE = new HashMap<>();

    final ResourceLocation texture;
    final ResourceLocation glowTexture;
    final int width;
    final int height;
    /** Highest point, in pixels. */
    final float top;
    final Bone[] bones;
    final Emitter[] emitters;
    /** Where a finished product is shown, or null if the model itself shows it. */
    final Vector3f product;
    private final float loop;
    private final Channel[] work;
    private final Channel[] proc;

    static final class Bone {
        final String name;
        final int parent;
        final float[] pivot;
        final float[] rotation;
        final int condition;
        /** Egg slot of an incubator, or -1. */
        final int egg;
        /** [layer][tint] vertices relative to the pivot; tint 0 = none, 1 = shell, 2 = spots. */
        final float[][][] quads = new float[3][3][];
        final Matrix4f matrix = new Matrix4f();
        boolean visible;
        // pose of this frame
        float px, py, pz, rx, ry, rz, sx, sy, sz;

        Bone(String name, int parent, float[] pivot, float[] rotation, int condition) {
            this.name = name;
            this.parent = parent;
            this.pivot = pivot;
            this.rotation = rotation;
            this.condition = condition;
            this.egg = name.startsWith("item_") ? name.charAt(5) - '0' : -1;
        }
    }

    private record Channel(int bone, char kind, float[][] values) {}

    /** Dust, sparks, bubbles: small cubes that travel from {@code pos} along {@code vel} (pixels per life). */
    record Emitter(float[] pos, float[] vel, int[] colors, float size, float spread, int count, float rate, float from,
                   float to, float grow, float alpha) {}

    public static MachineModel get(String id) {
        return CACHE.computeIfAbsent(id, MachineModel::load);
    }

    private static MachineModel load(String id) {
        ResourceLocation file = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "machines/" + id + ".json");
        try (BufferedReader in = Minecraft.getInstance().getResourceManager().openAsReader(file)) {
            return new MachineModel(id, JsonParser.parseReader(in).getAsJsonObject());
        } catch (IOException e) {
            throw new IllegalStateException("Missing machine model " + file, e);
        }
    }

    private MachineModel(String id, JsonObject json) {
        this.texture = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/machine/" + id + ".png");
        this.glowTexture = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/machine/" + id + "_glow.png");
        this.width = json.get("w").getAsInt();
        this.height = json.get("h").getAsInt();
        this.top = json.get("top").getAsFloat();
        this.loop = json.get("L").getAsFloat();
        float size = json.get("size").getAsFloat();
        this.product = json.has("item") ? new Vector3f(floats(json.get("item"))) : null;

        Map<String, Integer> index = new HashMap<>();
        List<Bone> list = new ArrayList<>();
        for (JsonElement e : json.getAsJsonArray("bones")) {
            JsonObject b = e.getAsJsonObject();
            String name = b.get("n").getAsString();
            index.put(name, list.size());
            // parents always come before their children in the file
            list.add(new Bone(name, b.has("up") ? index.get(b.get("up").getAsString()) : -1, floats(b.get("p")),
                    b.has("r") ? floats(b.get("r")) : new float[3], b.has("if") ? b.get("if").getAsInt() : 0));
        }
        this.bones = list.toArray(new Bone[0]);

        Map<String, List<float[]>> quads = new HashMap<>();
        for (JsonElement e : json.getAsJsonArray("cubes")) {
            JsonObject c = e.getAsJsonObject();
            int bone = index.get(c.get("b").getAsString());
            int tint = c.has("tint") ? c.get("tint").getAsInt() : 0;
            String glow = c.has("glow") ? c.get("glow").getAsString() : "";
            Matrix4f m = new Matrix4f().translate(-bones[bone].pivot[0], -bones[bone].pivot[1], -bones[bone].pivot[2]);
            if (c.has("r")) {
                float[] p = floats(c.get("p"));
                float[] r = floats(c.get("r"));
                m.translate(p[0], p[1], p[2]).rotateZ(r[2] * Mth.DEG_TO_RAD).rotateY(r[1] * Mth.DEG_TO_RAD)
                        .rotateX(r[0] * Mth.DEG_TO_RAD).translate(-p[0], -p[1], -p[2]);
            }
            float[] from = floats(c.get("f"));
            float[] to = floats(c.get("t"));
            for (Map.Entry<String, JsonElement> face : c.getAsJsonObject("uv").entrySet()) {
                char f = face.getKey().charAt(0);
                float[] quad = quad(f, from, to, floats(face.getValue()), size, m);
                quads.computeIfAbsent(bone + "/" + (c.has("glass") ? GLASS : SOLID) + "/" + tint, k -> new ArrayList<>()).add(quad);
                if (glow.indexOf(f) >= 0) quads.computeIfAbsent(bone + "/" + GLOW + "/" + tint, k -> new ArrayList<>()).add(quad);
            }
        }
        quads.forEach((key, faces) -> {
            String[] k = key.split("/");
            float[] all = new float[faces.size() * 4 * STRIDE];
            for (int i = 0; i < faces.size(); i++) System.arraycopy(faces.get(i), 0, all, i * 4 * STRIDE, 4 * STRIDE);
            bones[Integer.parseInt(k[0])].quads[Integer.parseInt(k[1])][Integer.parseInt(k[2])] = all;
        });

        this.work = channels(json, "work", index);
        this.proc = channels(json, "proc", index);

        List<Emitter> emits = new ArrayList<>();
        for (JsonElement e : json.getAsJsonArray("emits")) {
            JsonObject o = e.getAsJsonObject();
            JsonArray colors = o.getAsJsonArray("colors");
            int[] rgb = new int[colors.size()];
            for (int i = 0; i < rgb.length; i++) rgb[i] = Integer.parseInt(colors.get(i).getAsString(), 16);
            emits.add(new Emitter(floats(o.get("pos")), floats(o.get("vel")), rgb, o.get("size").getAsFloat(), o.get("spread").getAsFloat(),
                    o.get("n").getAsInt(), Math.max(1, Math.round(o.get("rate").getAsFloat() * loop)) / loop, o.get("p0").getAsFloat(),
                    o.get("p1").getAsFloat(), o.get("grow").getAsFloat(), o.get("alpha").getAsFloat()));
        }
        this.emitters = emits.toArray(new Emitter[0]);
    }

    private static Channel[] channels(JsonObject json, String name, Map<String, Integer> index) {
        if (!json.has(name)) return new Channel[0];
        List<Channel> list = new ArrayList<>();
        for (JsonElement e : json.getAsJsonArray(name)) {
            JsonObject o = e.getAsJsonObject();
            JsonArray v = o.getAsJsonArray("v");
            float[][] values = new float[v.size()][];
            for (int i = 0; i < values.length; i++) values[i] = floats(v.get(i));
            list.add(new Channel(index.get(o.get("b").getAsString()), o.get("ch").getAsString().charAt(0), values));
        }
        return list.toArray(new Channel[0]);
    }

    static float[] floats(JsonElement json) {
        JsonArray a = json.getAsJsonArray();
        float[] out = new float[a.size()];
        for (int i = 0; i < out.length; i++) out[i] = a.get(i).getAsFloat();
        return out;
    }

    /** One face, counter-clockwise from outside, starting at the top left corner of its picture. */
    private static float[] quad(char face, float[] a, float[] b, float[] uv, float size, Matrix4f m) {
        float x0 = a[0], y0 = a[1], z0 = a[2], x1 = b[0], y1 = b[1], z1 = b[2];
        float[][] p = switch (face) {
            case 'f' -> new float[][]{{x0, y1, z1}, {x0, y0, z1}, {x1, y0, z1}, {x1, y1, z1}, {0, 0, 1}};
            case 'b' -> new float[][]{{x1, y1, z0}, {x1, y0, z0}, {x0, y0, z0}, {x0, y1, z0}, {0, 0, -1}};
            case 'r' -> new float[][]{{x1, y1, z1}, {x1, y0, z1}, {x1, y0, z0}, {x1, y1, z0}, {1, 0, 0}};
            case 'l' -> new float[][]{{x0, y1, z0}, {x0, y0, z0}, {x0, y0, z1}, {x0, y1, z1}, {-1, 0, 0}};
            case 't' -> new float[][]{{x0, y1, z0}, {x0, y1, z1}, {x1, y1, z1}, {x1, y1, z0}, {0, 1, 0}};
            default -> new float[][]{{x0, y0, z1}, {x0, y0, z0}, {x1, y0, z0}, {x1, y0, z1}, {0, -1, 0}};
        };
        float in = 0.02F;
        float u0 = (uv[0] + in) / size, v0 = (uv[1] + in) / size, u1 = (uv[0] + uv[2] - in) / size, v1 = (uv[1] + uv[3] - in) / size;
        float[] us = {u0, u0, u1, u1};
        float[] vs = {v0, v1, v1, v0};
        Vector3f n = m.transformDirection(new Vector3f(p[4])).normalize();
        float[] out = new float[4 * STRIDE];
        for (int i = 0; i < 4; i++) {
            Vector3f v = m.transformPosition(new Vector3f(p[i]));
            int o = i * STRIDE;
            out[o] = v.x;
            out[o + 1] = v.y;
            out[o + 2] = v.z;
            out[o + 3] = us[i];
            out[o + 4] = vs[i];
            out[o + 5] = n.x;
            out[o + 6] = n.y;
            out[o + 7] = n.z;
        }
        return out;
    }

    // ------------------------------------------------------------------ pose
    /** Puts every bone where it is after {@code seconds} of work, at recipe progress {@code progress}. */
    void pose(float seconds, float progress) {
        for (Bone b : bones) {
            b.px = b.py = b.pz = 0;
            b.rx = b.rotation[0];
            b.ry = b.rotation[1];
            b.rz = b.rotation[2];
            b.sx = b.sy = b.sz = 1;
            b.visible = true;
        }
        apply(work, (seconds % loop) / loop);
        apply(proc, Mth.clamp(progress, 0.0F, 1.0F));
    }

    private void apply(Channel[] channels, float at) {
        for (Channel c : channels) {
            Bone b = bones[c.bone];
            int last = c.values.length - 1;
            float f = at * last;
            int i = Math.min(last - 1, (int) f);
            float k = f - i;
            float[] v0 = c.values[i];
            float[] v1 = c.values[i + 1];
            float x = Mth.lerp(k, v0[0], v1[0]), y = Mth.lerp(k, v0[1], v1[1]), z = Mth.lerp(k, v0[2], v1[2]);
            switch (c.kind) {
                case 'p' -> {
                    b.px += x;
                    b.py += y;
                    b.pz += z;
                }
                case 'r' -> {
                    b.rx += x;
                    b.ry += y;
                    b.rz += z;
                }
                default -> {
                    b.sx = x;
                    b.sy = y;
                    b.sz = z;
                }
            }
        }
    }

    /** Computes the bone matrices from the pose, in pixels. */
    void finish() {
        for (Bone b : bones) {
            Bone up = b.parent < 0 ? null : bones[b.parent];
            b.visible &= (up == null || up.visible) && b.sy > 0.001F;
            if (!b.visible) continue;
            if (up == null) b.matrix.identity().translate(b.pivot[0] + b.px, b.pivot[1] + b.py, b.pivot[2] + b.pz);
            else b.matrix.set(up.matrix).translate(b.pivot[0] - up.pivot[0] + b.px, b.pivot[1] - up.pivot[1] + b.py, b.pivot[2] - up.pivot[2] + b.pz);
            b.matrix.rotateZ(b.rz * Mth.DEG_TO_RAD).rotateY(b.ry * Mth.DEG_TO_RAD).rotateX(b.rx * Mth.DEG_TO_RAD)
                    .scale(b.sx, b.sy, b.sz);
        }
    }
}
