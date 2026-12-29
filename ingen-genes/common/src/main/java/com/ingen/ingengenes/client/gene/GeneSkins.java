package com.ingen.ingengenes.client.gene;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.genetics.ExtraGene;
import com.mojang.blaze3d.platform.NativeImage;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import software.bernie.geckolib.cache.GeckoLibCache;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.cache.object.GeoCube;
import software.bernie.geckolib.cache.object.GeoQuad;

import java.io.InputStream;
import java.util.ArrayList;
import java.util.EnumSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 2.0.75: coats that come from genes of other animals. They are painted on the coat of the species while the game runs: every pixel knows where on the body
 * it sits, so that stripes run round a leg and rosettes go on from the trunk to the neck. Teeth, claws, horns and the eyes keep their own colours.
 */
public final class GeneSkins {
    private GeneSkins() {}

    /** WINTER, GREY and GLOW are drawn over the coat and come and go; COAT is the coat itself. */
    public enum Kind { COAT, WINTER, GREY, GLOW }

    private static final Set<ExtraGene> PAINTED = EnumSet.of(ExtraGene.MELANISM, ExtraGene.ALBINISM, ExtraGene.LEUCISM, ExtraGene.PARROT_COLOURS, ExtraGene.CARDINAL_RED, ExtraGene.POISON_SKIN, ExtraGene.GLASS_BODY, ExtraGene.RNA_EDITING, ExtraGene.ELECTRIC_SHOCK, ExtraGene.HEART_REGROWTH, ExtraGene.SLEEPLESS, ExtraGene.CLUB_STRIKE, ExtraGene.STOLEN_SUN, ExtraGene.GREEN_GLOW, ExtraGene.BELLY_SLIDE, ExtraGene.STRIPES, ExtraGene.ROSETTES, ExtraGene.NAKED_NECK, ExtraGene.LONG_HEALTH);
    private static final int KEPT = 96;

    private record Skin(BakedGeoModel model, ResourceLocation texture, int tone, boolean made) {}

    private static final LinkedHashMap<String, Skin> SKINS = new LinkedHashMap<>(64, 0.75F, true);
    private static int count;

    public static boolean paints(Set<ExtraGene> genes) {
        for (ExtraGene g : genes) if (PAINTED.contains(g)) return true;
        return false;
    }

    public static ResourceLocation coat(ResourceLocation base, ResourceLocation geo, Set<ExtraGene> genes) {
        return paints(genes) ? skin(base, geo, genes, Kind.COAT).texture : base;
    }

    public static ResourceLocation over(ResourceLocation base, ResourceLocation geo, Kind kind) {
        return skin(base, geo, Set.of(), kind).texture;
    }

    /** The middle colour of the coat, for what grows on it. */
    public static int tone(ResourceLocation base, ResourceLocation geo, Set<ExtraGene> genes) {
        return skin(base, geo, genes, Kind.COAT).tone;
    }

    private static Skin skin(ResourceLocation base, ResourceLocation geo, Set<ExtraGene> genes, Kind kind) {
        StringBuilder key = new StringBuilder(base.getPath()).append('|').append(kind.ordinal());
        for (ExtraGene g : PAINTED) if (genes.contains(g)) key.append('|').append(g.code);
        BakedGeoModel model = GeckoLibCache.getBakedModels().get(geo);
        Skin known = SKINS.get(key.toString());
        if (known != null && known.model == model) return known; // another model means that the resources were loaded anew
        if (known != null && known.made) Minecraft.getInstance().getTextureManager().release(known.texture);
        Skin fresh = new Skin(model, base, 0xFFFFFF, false);
        if (model != null) {
            try (InputStream in = Minecraft.getInstance().getResourceManager().open(base); NativeImage from = NativeImage.read(in)) {
                int[] tone = {0xFFFFFF};
                NativeImage to = paint(from, model, genes, kind, tone, !base.getPath().contains("/female"));
                ResourceLocation id = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "gene_skin/" + count++);
                Minecraft.getInstance().getTextureManager().register(id, new DynamicTexture(to));
                fresh = new Skin(model, id, tone[0], true);
            } catch (Exception e) {
                InGenGenes.LOGGER.error("[InGen] could not paint {} for {}", base, genes, e);
            }
        }
        SKINS.put(key.toString(), fresh);
        if (SKINS.size() > KEPT) {
            var oldest = SKINS.entrySet().iterator();
            Skin gone = oldest.next().getValue();
            oldest.remove();
            if (gone.made) Minecraft.getInstance().getTextureManager().release(gone.texture);
        }
        return fresh;
    }

    // ------------------------------------------------------------------ painting

    private static NativeImage paint(NativeImage from, BakedGeoModel model, Set<ExtraGene> genes, Kind kind, int[] tone, boolean male) {
        int w = from.getWidth(), h = from.getHeight();
        NativeImage to = new NativeImage(NativeImage.Format.RGBA, w, h, false);
        for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) to.setPixelRGBA(x, y, kind == Kind.COAT ? from.getPixelRGBA(x, y) : 0);
        List<GeoBone> bones = new ArrayList<>();
        for (GeoBone b : model.topLevelBones()) GeneShape.collect(b, bones);
        GeneShape shape = GeneShape.of(model);

        // where the eyes are: right under the lids
        List<float[]> eyes = new ArrayList<>();
        for (GeoBone b : bones) if (b.getName().equals("l_lid") || b.getName().equals("r_lid")) {
            Matrix4f at = GeneShape.atRest(b);
            float[] box = {Float.MAX_VALUE, Float.MAX_VALUE, Float.MAX_VALUE, -Float.MAX_VALUE, -Float.MAX_VALUE, -Float.MAX_VALUE};
            for (GeoCube c : b.getCubes()) for (Vector3f p : GeneShape.corners(c)) {
                at.transformPosition(p);
                for (int i = 0; i < 3; i++) {
                    box[i] = Math.min(box[i], p.get(i) - 0.02F);
                    box[i + 3] = Math.max(box[i + 3], p.get(i) + 0.02F);
                }
            }
            eyes.add(box);
        }

        // from the eyes (0) to the tip of the snout (1)
        float eyeZ = 0.0F, tipZ = Float.MAX_VALUE;
        for (float[] e : eyes) eyeZ += (e[2] + e[5]) * 0.5F / eyes.size();
        for (GeoBone b : bones) if (b.getName().equals("head")) {
            Matrix4f at = GeneShape.atRest(b);
            for (GeoCube c : b.getCubes()) for (Vector3f q : GeneShape.corners(c)) tipZ = Math.min(tipZ, at.transformPosition(q).z);
        }

        // how bright the coat is in the middle: light and shade are kept as they were painted
        long sum = 0, r = 0, g = 0, bl = 0;
        int n = 0;
        for (GeoBone b : bones) if (b.getName().equals("body")) for (GeoCube c : b.getCubes()) for (GeoQuad q : c.quads()) {
            if (q == null) continue;
            int[] area = area(q, w, h);
            for (int v = area[1]; v < area[3]; v += 2) for (int u = area[0]; u < area[2]; u += 2) {
                int p = from.getPixelRGBA(u, v);
                if (p >>> 24 < 128) continue;
                sum += lum(p);
                r += p & 255;
                g += p >> 8 & 255;
                bl += p >> 16 & 255;
                n++;
            }
        }
        float mean = n == 0 ? 110.0F : Math.max(12.0F, sum / (float) n);

        float size = Math.max(0.35F, shape.bodyTop - shape.bodyBottom);
        float[] trunk = {Float.MAX_VALUE, -Float.MAX_VALUE}; // chest and rump
        for (GeoBone b : bones) if (b.getName().equals("body")) {
            Matrix4f at = GeneShape.atRest(b);
            for (GeoCube c : b.getCubes()) for (Vector3f q : GeneShape.corners(c)) {
                float z = at.transformPosition(q).z;
                trunk[0] = Math.min(trunk[0], z);
                trunk[1] = Math.max(trunk[1], z);
            }
        }
        boolean[] done = new boolean[w * h];
        Vector3f p = new Vector3f();
        int[] rgb = new int[3];
        for (GeoBone b : bones) {
            String name = b.getName();
            if (name.equals("gift") || name.startsWith("tongue") || name.startsWith("horn")) continue;
            Part part = Part.of(name);
            Matrix4f bone = GeneShape.atRest(b);
            for (GeoCube c : b.getCubes()) {
                if (c.size().x * c.size().y * c.size().z <= 4.0D && Math.max(c.size().x, Math.max(c.size().y, c.size().z)) < 4.0D && part != Part.LID) continue; // teeth, claws
                Matrix4f at = new Matrix4f(bone).mul(GeneShape.ofCube(c));
                for (GeoQuad q : c.quads()) {
                    if (q == null) continue;
                    boolean mouth = name.equals("jaw") && q.direction() == Direction.UP || name.equals("head") && q.direction() == Direction.DOWN;
                    int[] area = area(q, w, h);
                    float u0 = q.vertices()[0].texU() * w, u1 = q.vertices()[1].texU() * w, v0 = q.vertices()[0].texV() * h, v1 = q.vertices()[3].texV() * h;
                    for (int v = area[1]; v < area[3]; v++) for (int u = area[0]; u < area[2]; u++) {
                        if (done[v * w + u]) continue;
                        done[v * w + u] = true;
                        int old = from.getPixelRGBA(u, v);
                        if (old >>> 24 < 16) continue;
                        rgb[0] = old & 255;
                        rgb[1] = old >> 8 & 255;
                        rgb[2] = old >> 16 & 255;
                        if (mouth && rgb[0] > rgb[1] * 1.45F && rgb[0] > 80) continue;
                        at.transformPosition(GeneShape.point(q, u1 == u0 ? 0 : (u + 0.5F - u0) / (u1 - u0), v1 == v0 ? 0 : (v + 0.5F - v0) / (v1 - v0), p));
                        float shade = Mth.clamp(lum(old) / mean, 0.25F, 1.8F);
                        boolean eye = false;
                        if (part == Part.HEAD) for (float[] e : eyes) eye |= p.x > e[0] && p.y > e[1] && p.z > e[2] && p.x < e[3] && p.y < e[4] && p.z < e[5];
                        int alpha = old >>> 24;
                        switch (kind) {
                            case COAT -> {
                                if (eye) {
                                    if (genes.contains(ExtraGene.ALBINISM)) set(rgb, 205, 52, 62, 0.35F + 0.5F * Math.min(1.3F, lum(old) / 120.0F));
                                    else if (genes.contains(ExtraGene.SLEEPLESS)) set(rgb, 198, 124, 120, 0.94F + 0.1F * noise(p.x * 20.0F, p.y * 20.0F, p.z * 20.0F)); // skin has grown over them
                                    else continue;
                                } else {
                                    coat(rgb, genes, part, p, shape, size, shade);
                                    if (genes.contains(ExtraGene.GLASS_BODY)) alpha = glass(rgb, part, p, shape, size, trunk, shade);
                                    if (genes.contains(ExtraGene.CARDINAL_RED)) cardinal(rgb, part, eyes.isEmpty() || part != Part.HEAD || name.equals("crest") || name.equals("frill") ? -1.0F : (p.z - eyeZ) / Math.min(-0.01F, tipZ - eyeZ), shade, male);
                                }
                            }
                            case WINTER -> {
                                if (eye) continue;
                                set(rgb, 240, 244, 249, 0.74F + 0.24F * Math.min(1.2F, shade));
                            }
                            case GREY -> {
                                if (eye) continue;
                                set(rgb, 255, 255, 255, Math.min(1.0F, 0.32F + 0.5F * shade));
                            }
                            case GLOW -> {
                                if (eye || part == Part.LIMB || part == Part.LID) continue;
                                float level = (p.y - shape.bodyBottom) / size;
                                float cell = Math.max(0.28F, size * 0.21F);
                                float[] near = cell(p.x / cell + 40.0F, p.y / cell, p.z / cell);
                                if (near[1] < 0.42F || near[0] > 0.17F + 0.16F * near[1] || part == Part.BODY && level < 0.25F) continue;
                                set(rgb, 118, 255, 214, near[0] < 0.17F ? 1.0F : 0.72F);
                            }
                        }
                        to.setPixelRGBA(u, v, alpha << 24 | Mth.clamp(rgb[2], 0, 255) << 16 | Mth.clamp(rgb[1], 0, 255) << 8 | Mth.clamp(rgb[0], 0, 255));
                    }
                }
            }
        }
        if (n > 0) {
            rgb[0] = (int) (r / n);
            rgb[1] = (int) (g / n);
            rgb[2] = (int) (bl / n);
            whole(rgb, genes, Part.BODY, new Vector3f(0.0F, shape.bodyTop, 0.0F), shape, size, 1.0F);
            if (genes.contains(ExtraGene.CARDINAL_RED)) cardinal(rgb, Part.BODY, -1.0F, 1.0F, male);
            tone[0] = Mth.clamp(rgb[0], 0, 255) << 16 | Mth.clamp(rgb[1], 0, 255) << 8 | Mth.clamp(rgb[2], 0, 255);
        }
        return to;
    }

    private enum Part {
        BODY, NECK, HEAD, TAIL, LIMB, LID;

        static Part of(String bone) {
            if (bone.endsWith("_lid")) return LID;
            if (bone.startsWith("neck")) return NECK;
            if (bone.startsWith("tail") || bone.startsWith("club")) return TAIL;
            if (bone.equals("head") || bone.equals("jaw") || bone.equals("crest") || bone.equals("frill") || bone.endsWith("_ear")) return HEAD;
            if (bone.matches("(l|r|fl|fr|bl|br)_(thigh|shin|foot|toe|arm|forearm|hand|upper|lower).*")) return LIMB;
            return BODY;
        }
    }

    /** The colours of the whole animal. */
    private static void whole(int[] rgb, Set<ExtraGene> genes, Part part, Vector3f p, GeneShape shape, float size, float shade) {
        if (genes.contains(ExtraGene.PARROT_COLOURS)) {
            float level = (p.y - shape.bodyBottom) / size + (noise(p.x * 3.0F, p.y * 3.0F, p.z * 3.0F) - 0.5F) * 0.25F;
            float light = 0.45F + 0.55F * shade;
            if (part == Part.LIMB) set(rgb, 222, 178, 52, light);
            else if (part == Part.HEAD || part == Part.LID) set(rgb, 236, 196, 48, light);
            else if (level < 0.3F && part == Part.BODY) set(rgb, 240, 208, 66, light);
            else if (part == Part.TAIL && level < 0.45F) set(rgb, 48, 120, 176, light);
            else set(rgb, 58, 164, 66, light);
        }
        if (genes.contains(ExtraGene.POISON_SKIN)) { // the coat of the blue dart frog: sky blue above, azure limbs, round black spots of which no two are alike
            float light = 0.50F + 0.50F * Math.min(1.35F, shade), cell = Math.max(0.24F, size * 0.26F) * (part == Part.LIMB || part == Part.HEAD ? 0.72F : 1.0F);
            boolean above = part != Part.LIMB && (part != Part.BODY || p.y - shape.bodyBottom > size * 0.38F);
            float[] near = cell(p.x / cell + 60.0F, p.y / cell * 0.8F, p.z / cell);
            float spot = above ? 0.36F : part == Part.LIMB ? 0.17F : 0.0F;
            if (part != Part.LID && near[0] < spot + 0.10F * (noise(p.x / cell * 3.0F, p.y / cell * 3.0F, p.z / cell * 3.0F) - 0.5F)) set(rgb, 12, 13, 30, 0.8F + 0.3F * shade);
            else if (part == Part.LIMB) set(rgb, 30, 62, 190, light);
            else if (above) set(rgb, 78, 158, 246, light);
            else set(rgb, 38, 88, 206, light);
        }
        if (genes.contains(ExtraGene.BELLY_SLIDE)) { // black back, white front, black head with a white ring round the eye
            float light = 0.55F + 0.45F * Math.min(1.3F, shade), level = (p.y - shape.bodyBottom) / size + (noise(p.x * 3.0F, p.y * 3.0F, p.z * 3.0F) - 0.5F) * 0.08F;
            boolean white = part == Part.LID || part == Part.BODY && level < 0.52F || part == Part.TAIL && level < 0.45F; // the throat stays black, as an Adelie has it
            if (part == Part.LIMB) {
                if (level < -0.35F || p.y < 0.10F) set(rgb, 226, 164, 150, light);
                else set(rgb, level < 0.35F ? 236 : 26, level < 0.35F ? 236 : 29, level < 0.35F ? 232 : 38, light);
            } else set(rgb, white ? 240 : 26, white ? 240 : 29, white ? 236 : 38, light);
        }
        if (genes.contains(ExtraGene.ELECTRIC_SHOCK)) eel(rgb, part, p, shape, size, shade);
        if (genes.contains(ExtraGene.STOLEN_SUN)) leaf(rgb, part, p, shape, size, shade);
        if (genes.contains(ExtraGene.CLUB_STRIKE)) mantis(rgb, part, p, shape, size, shade);
        if (genes.contains(ExtraGene.SLEEPLESS)) cave(rgb, part, p, shape, size, shade);
        if (genes.contains(ExtraGene.HEART_REGROWTH)) danio(rgb, part, p, shape, size, shade);
        if (genes.contains(ExtraGene.RNA_EDITING)) octopus(rgb, part, p, shape, size, shade);
        if (genes.contains(ExtraGene.LEUCISM)) set(rgb, 238, 232, 220, 0.70F + 0.28F * Math.min(1.15F, shade));
        if (genes.contains(ExtraGene.ALBINISM)) set(rgb, 250, 232, 224, 0.72F + 0.27F * Math.min(1.1F, shade));
        if (genes.contains(ExtraGene.GREEN_GLOW)) { // even by day bare skin has a breath of green, as in mice with this gene
            float level = (p.y - shape.bodyBottom) / size, much = part == Part.LID ? 0.5F : part == Part.LIMB ? (p.y < size * 0.3F ? 0.42F : 0.14F) : part == Part.BODY && level < 0.3F ? 0.36F : part == Part.HEAD ? 0.24F : 0.10F, light = 0.55F + 0.45F * Math.min(1.3F, shade);
            int[] c = {158, 236, 92};
            for (int i = 0; i < 3; i++) rgb[i] = (int) Mth.clamp(rgb[i] + (c[i] * light - rgb[i]) * much, 0.0F, 255.0F);
        }
        if (genes.contains(ExtraGene.MELANISM)) for (int i = 0; i < 3; i++) rgb[i] = (int) (rgb[i] * 0.13F + (i == 2 ? 30 : 25) * (0.45F + 0.55F * shade));
    }

    /** The skin of an electric eel: nearly black, throat and belly glowing orange, a row of pale pores down each side. */
    private static void eel(int[] rgb, Part part, Vector3f p, GeneShape shape, float size, float shade) {
        float light = 0.55F + 0.45F * Math.min(1.35F, shade), wave = noise(p.x * 2.0F / size, p.y * 2.0F / size, p.z * 4.0F / size) - 0.5F, level = (p.y - shape.bodyBottom) / size;
        GeneShape.Slice s = part == Part.HEAD || part == Part.NECK || part == Part.TAIL ? shape.at(part == Part.HEAD ? "head" : part == Part.TAIL ? "tail" : "neck", p.z) : null;
        if (s != null) level = (p.y - s.bottom()) / Math.max(0.01F, s.height());
        float edge = switch (part) {
            case BODY -> 0.36F;
            case NECK -> 0.44F;
            case HEAD -> 0.34F;
            case TAIL -> 0.26F;
            default -> -9.0F;
        } + wave * 0.16F;
        if (part == Part.LID) set(rgb, 74, 66, 56, light);
        else if (level < edge) set(rgb, 232, 118, 42, light * (level > edge - 0.06F ? 0.8F : 1.0F));
        else if (part == Part.LIMB && p.y < size * 0.16F) set(rgb, 150, 78, 40, light);
        else set(rgb, wave > 0.12F ? 66 : 50, wave > 0.12F ? 59 : 45, wave > 0.12F ? 52 : 41, light);
        if (part == Part.LIMB || part == Part.LID || part == Part.HEAD) return;
        float step = Math.max(0.125F, size * 0.13F) * (part == Part.TAIL && s != null ? Mth.clamp(s.height() / size * 1.6F, 0.45F, 1.0F) : 1.0F), on = p.z / step - Mth.floor(p.z / step) - 0.5F, tall = s == null ? size : s.height();
        float up = (level - 0.60F) * tall / step;
        if (Math.abs(on) < 0.22F && Math.abs(up) < 0.22F) set(rgb, 226, 208, 160, light);
    }

    /** The skin of an eastern emerald elysia: green as a leaf with a net of paler veins, specks of white and a few of red, sole and eyelids pale. */
    private static void leaf(int[] rgb, Part part, Vector3f p, GeneShape shape, float size, float shade) {
        float light = 0.55F + 0.45F * Math.min(1.35F, shade), level = (p.y - shape.bodyBottom) / size, cell = Math.max(0.22F, size * 0.21F) * (part == Part.LIMB || part == Part.HEAD ? 0.75F : 1.0F);
        GeneShape.Slice s = part == Part.HEAD || part == Part.NECK || part == Part.TAIL ? shape.at(part == Part.HEAD ? "head" : part == Part.TAIL ? "tail" : "neck", p.z) : null;
        if (s != null) level = (p.y - s.bottom()) / Math.max(0.01F, s.height());
        float grain = noise(p.x * 4.0F / size, p.y * 4.0F / size, p.z * 4.0F / size);
        if (part == Part.LID) set(rgb, 206, 220, 160, light);
        else if (part != Part.LIMB && level < 0.16F) set(rgb, 150, 196, 104, light);
        else if (part == Part.LIMB && p.y < size * 0.12F) set(rgb, 128, 182, 92, light);
        else {
            float d = cell(p.x / cell, p.y / cell, p.z / cell)[0];
            boolean vein = d > 0.66F;
            if (vein) set(rgb, 118, 190, 84, light);
            else set(rgb, grain > 0.58F ? 40 : 24, grain > 0.58F ? 142 : 116, grain > 0.58F ? 52 : 42, light);
        }
        if (part == Part.LID) return;
        float speck = Math.max(0.0625F, size * 0.045F), h = hash(Mth.floor(p.x / speck), Mth.floor(p.y / speck), Mth.floor(p.z / speck));
        if (h > 0.985F) set(rgb, 240, 246, 226, light);
        else if (h < 0.007F) set(rgb, 200, 48, 40, light);
    }

    /** The colours of a peacock mantis shrimp: sea green, the hind edge of every ring dark, leopard spots on neck and shoulders, orange legs, blue and red at the end of the tail. */
    private static void mantis(int[] rgb, Part part, Vector3f p, GeneShape shape, float size, float shade) {
        float light = 0.56F + 0.44F * Math.min(1.35F, shade), level = (p.y - shape.bodyBottom) / size, tall = size;
        GeneShape.Slice s = part == Part.HEAD || part == Part.NECK || part == Part.TAIL ? shape.at(part == Part.HEAD ? "head" : part == Part.TAIL ? "tail" : "neck", p.z) : null;
        if (s != null) {
            tall = s.height();
            level = (p.y - s.bottom()) / Math.max(0.01F, tall);
        }
        if (part == Part.LID) set(rgb, 128, 134, 196, light);
        else if (part == Part.LIMB) {
            if (p.y < size * 0.16F) set(rgb, 196, 48, 34, light);
            else set(rgb, 236, 112, 40, light);
        } else {
            float grain = noise(p.x * 5.0F / size, p.y * 5.0F / size, p.z * 5.0F / size);
            if (level > 0.62F) set(rgb, grain > 0.6F ? 34 : 24, grain > 0.6F ? 122 : 104, grain > 0.6F ? 86 : 76, light);
            else if (level > 0.22F) set(rgb, grain > 0.6F ? 74 : 44, grain > 0.6F ? 168 : 142, grain > 0.6F ? 104 : 92, light);
            else set(rgb, 238, 132, 58, light);
            boolean front = part == Part.NECK || part == Part.BODY && p.z < 0.0F;
            if (part == Part.TAIL || part == Part.BODY && !front) { // the rings
                float step = Math.max(0.16F, size * 0.17F), z = p.z / step - Mth.floor(p.z / step);
                if (z > 0.76F) set(rgb, 10, 48, 44, light);
                else if (z < 0.2F && level > 0.22F) set(rgb, 110, 186, 112, light);
            } else if (front && level > 0.2F && level < 0.74F) { // pale spots, each with a dark ring
                float step = Math.max(0.34F, size * 0.25F), row = p.y / step - Mth.floor(p.y / step), z = p.z / step + 0.5F * (Mth.floor(p.y / step) & 1);
                float d = (float) Math.hypot(z - Mth.floor(z) - 0.5F, row - 0.5F);
                if (d < 0.22F) set(rgb, 246, 240, 214, light);
                else if (d < 0.40F) set(rgb, 62, 30, 24, light);
            }
        }
    }

    /** The skin of a cavefish: no colour but that of the blood under it, a pearly gleam, down each side and over the head the pale dots with which it feels. */
    private static void cave(int[] rgb, Part part, Vector3f p, GeneShape shape, float size, float shade) {
        float light = 0.66F + 0.34F * Math.min(1.3F, shade), level = (p.y - shape.bodyBottom) / size, cell = Math.max(0.15F, size * 0.10F);
        GeneShape.Slice s = part == Part.HEAD || part == Part.NECK || part == Part.TAIL ? shape.at(part == Part.HEAD ? "head" : part == Part.TAIL ? "tail" : "neck", p.z) : null;
        if (s != null) level = (p.y - s.bottom()) / Math.max(0.01F, s.height());
        float pearl = noise(p.x / cell, p.y / cell, p.z / cell);
        if (part == Part.LID) set(rgb, 206, 134, 128, light);
        else if (part == Part.LIMB && p.y < size * 0.14F) set(rgb, 214, 128, 124, light); // feet full of blood
        else if (part != Part.LIMB && level < 0.24F) set(rgb, 224, 146, 140, light);
        else set(rgb, pearl > 0.62F ? 252 : 238, pearl > 0.62F ? 228 : 196, pearl > 0.62F ? 226 : 186, light);
        if (part == Part.LIMB || part == Part.LID) return;
        float tall = s == null ? size : s.height(), step = Math.max(0.125F, tall * (part == Part.HEAD ? 0.22F : 0.13F)), z = p.z / step - Mth.floor(p.z / step), up = (level - 0.58F) * tall / step;
        if (part == Part.HEAD) up -= Mth.floor(up + 0.5F);
        if (Math.abs(z - 0.5F) < 0.20F && Math.abs(up) < 0.20F) set(rgb, 176, 92, 92, light);
    }

    /** The coat of a zebrafish: even dark blue stripes along the whole body into the tail, gold between them, a silver belly. */
    private static void danio(int[] rgb, Part part, Vector3f p, GeneShape shape, float size, float shade) {
        float light = 0.58F + 0.42F * Math.min(1.35F, shade), level = (p.y - shape.bodyBottom) / size;
        GeneShape.Slice s = part == Part.HEAD || part == Part.NECK || part == Part.TAIL ? shape.at(part == Part.HEAD ? "head" : part == Part.TAIL ? "tail" : "neck", p.z) : null;
        if (s != null) level = (p.y - s.bottom()) / Math.max(0.01F, s.height());
        level += (noise(p.x * 2.0F / size, p.y * 2.0F / size, p.z * 3.0F / size) - 0.5F) * 0.05F;
        if (part == Part.LID) set(rgb, 206, 200, 176, light);
        else if (part == Part.LIMB) { // like the fins: pale, with a few bars
            float bar = p.y / (size * 0.30F);
            boolean ink = bar - Mth.floor(bar) < 0.34F;
            set(rgb, ink ? 40 : 226, ink ? 54 : 212, ink ? 112 : 160, light);
        } else if (part == Part.HEAD) {
            if (level > 0.62F) set(rgb, 42, 58, 116, light);
            else set(rgb, level > 0.30F ? 190 : 232, level > 0.30F ? 204 : 234, level > 0.30F ? 216 : 226, light);
        } else {
            float low = part == Part.BODY ? 0.24F : 0.10F, n = 3.0F, at = (level - low) / (1.0F - low) * n;
            if (level < low) set(rgb, 234, 234, 226, light);
            else if (level > 0.93F || at - Mth.floor(at) > 0.48F) set(rgb, 34, 48, 104, light);
            else set(rgb, 228, 194, 100, light);
        }
    }

    /** The skin of an octopus: russet patches with dark grooves between them, a pale under side, and along its edge, down the tail and the legs, round suckers in rows. */
    private static void octopus(int[] rgb, Part part, Vector3f p, GeneShape shape, float size, float shade) {
        float light = 0.55F + 0.45F * Math.min(1.35F, shade), level = (p.y - shape.bodyBottom) / size, cell = Math.max(0.20F, size * 0.20F) * (part == Part.HEAD ? 0.7F : 1.0F);
        float groove = Math.abs(noise(p.x / cell + 7.0F, p.y / cell, p.z / cell) - 0.5F), patch = noise(p.x / cell * 0.5F + 31.0F, p.y / cell * 0.5F, p.z / cell * 0.5F);
        boolean pale = part == Part.BODY && level < 0.24F || part == Part.LID;
        if (pale) set(rgb, 236, 210, 184, light);
        else if (groove < 0.045F) set(rgb, 92, 40, 26, light);
        else if (patch > 0.66F) set(rgb, 206, 142, 104, light);
        else set(rgb, patch < 0.38F ? 136 : 164, patch < 0.38F ? 66 : 88, patch < 0.38F ? 42 : 56, light);
        if (part == Part.LID || part == Part.HEAD) return;
        // the suckers: evenly spaced discs with a dark middle, two rows
        float step = Math.max(0.17F, size * 0.145F), along, across;
        if (part == Part.LIMB) {
            along = p.y;
            across = p.z - Math.round(p.z / 40.0F) * 40.0F;
            step *= 0.62F;
            if (level > 0.32F || Math.abs(p.x) < 0.02F) return;
            float row = across / step - (float) Math.floor(across / step) - 0.5F, on = along / step - (float) Math.floor(along / step) - 0.5F;
            if ((Mth.floor(across / step) & 3) != 0) return;
            sucker(rgb, Mth.sqrt(row * row + on * on), light);
            return;
        }
        float middle = part == Part.BODY ? shape.bodyBottom + size * 0.30F : Float.NaN;
        if (part == Part.TAIL || part == Part.NECK) {
            GeneShape.Slice s = shape.at(part == Part.TAIL ? "tail" : "neck", p.z);
            if (s == null) return;
            middle = s.bottom() + (s.top() - s.bottom()) * 0.34F;
            step = Math.min(step, Math.max(0.10F, (s.top() - s.bottom()) * 0.24F));
        }
        along = p.z / step;
        across = (p.y - middle) / step;
        int row = Mth.floor(across + 1.0F); // 0 and 1 are the two rows, shifted against each other
        if (row != 0 && row != 1) return;
        float on = along + row * 0.5F;
        on -= Mth.floor(on) + 0.5F;
        float up = across + 1.0F - row - 0.5F;
        sucker(rgb, Mth.sqrt(on * on + up * up), light);
    }

    private static void sucker(int[] rgb, float r, float light) {
        if (r < 0.17F) set(rgb, 122, 62, 52, light);
        else if (r < 0.44F) set(rgb, 250, 232, 208, light);
        else if (r < 0.52F) set(rgb, 92, 40, 26, light);
    }

    /** The coat of a glass frog: lime green above with yellow dots, clear below, where the red heart, the pale liver and the white gut show. Returns how solid the pixel is. */
    private static int glass(int[] rgb, Part part, Vector3f p, GeneShape shape, float size, float[] trunk, float shade) {
        float light = 0.55F + 0.45F * Math.min(1.3F, shade), level = (p.y - shape.bodyBottom) / size + (noise(p.x * 4.0F, p.y * 4.0F, p.z * 4.0F) - 0.5F) * 0.10F;
        if (part == Part.LID) {
            set(rgb, 150, 206, 84, light);
            return 255;
        }
        float cell = Math.max(0.22F, size * 0.22F) * (part == Part.BODY ? 1.0F : 0.7F);
        boolean dot = cell(p.x / cell + 80.0F, p.y / cell, p.z / cell)[0] < 0.17F;
        if (part == Part.LIMB) {
            set(rgb, 172, 226, 128, light);
            return level > 0.45F ? 190 : 140;
        }
        if (part == Part.BODY) {
            float along = (p.z - trunk[0]) / Math.max(0.1F, trunk[1] - trunk[0]), high = (p.y - shape.bodyBottom) / size, far = (trunk[1] - trunk[0]) / size;
            if (organ(along - 0.20F, high - 0.34F, far, 0.13F, p)) {
                set(rgb, 208, 26, 36, light);
                return 250;
            }
            if (organ(along - 0.40F, high - 0.38F, far, 0.17F, p)) {
                set(rgb, 224, 186, 172, light);
                return 235;
            }
            if (organ(along - 0.58F, high - 0.32F, far, 0.17F, p) || organ(along - 0.74F, high - 0.36F, far, 0.14F, p)) {
                set(rgb, 238, 242, 236, light);
                return 235;
            }
            if (level < 0.50F) {
                set(rgb, 214, 240, 204, light);
                return 96;
            }
        }
        if (dot) set(rgb, 238, 236, 104, light);
        else set(rgb, 136, 208, 70, light);
        return part == Part.BODY && level < 0.62F ? 170 : part == Part.TAIL ? 185 : 228;
    }

    private static boolean organ(float along, float high, float far, float r, Vector3f p) {
        float d = (float) Math.sqrt(along * along * far * far + high * high);
        return d < r + 0.05F * (noise(p.x * 9.0F, p.y * 9.0F, p.z * 9.0F) - 0.5F);
    }

    private static void coat(int[] rgb, Set<ExtraGene> genes, Part part, Vector3f p, GeneShape shape, float size, float shade) {
        whole(rgb, genes, part, p, shape, size, shade);
        float level = Mth.clamp((p.y - shape.bodyBottom) / size, 0.0F, 1.0F);
        if (part == Part.NECK || part == Part.TAIL || part == Part.HEAD) level = 0.8F;
        if (genes.contains(ExtraGene.STRIPES) && part != Part.LID) {
            float period = Math.max(0.36F, size * 0.30F) * (part == Part.HEAD ? 0.6F : 1.0F);
            float along = part == Part.LIMB ? p.y * 1.25F : p.z + (p.y - shape.bodyTop) * 0.18F;
            float wave = along / period + (noise(p.x / period * 0.8F + 9.0F, p.y / period * 0.8F, p.z / period * 0.8F) - 0.5F) * 1.1F;
            float in = Math.abs(wave - (float) Math.floor(wave) - 0.5F) * 2.0F; // 0 in the middle of a stripe
            float wide = (part == Part.LIMB ? 0.36F : 0.16F + 0.34F * level) * (0.7F + 0.6F * noise(p.x * 2.0F, p.y / period, (float) Math.floor(wave) * 7.3F));
            if (in < wide) darken(rgb, in < wide * 0.75F ? 0.80F : 0.55F);
        }
        if (genes.contains(ExtraGene.ROSETTES) && part != Part.LID) {
            boolean spots = part == Part.LIMB || part == Part.HEAD || part == Part.TAIL;
            float cell = Math.max(0.30F, size * 0.24F) * (spots ? 0.62F : 1.0F);
            float[] near = cell(p.x / cell + 20.0F, p.y / cell, p.z / cell);
            if (spots) {
                if (near[0] < 0.30F) darken(rgb, 0.78F);
            } else if (near[0] < 0.24F) mix(rgb, 150, 92, 40, 0.35F);
            else if (near[0] < 0.43F && noise(p.x / cell * 2.3F, p.y / cell * 2.3F, p.z / cell * 2.3F + 5.0F) > 0.36F) darken(rgb, 0.80F);
        }
        if (genes.contains(ExtraGene.LONG_HEALTH) && part != Part.LID) { // loose skin that hangs in rings, rosy in the folds
            float period = Math.max(0.19F, size * 0.17F) * (part == Part.NECK || part == Part.HEAD ? 0.75F : part == Part.LIMB ? 0.8F : 1.0F);
            float wave = (part == Part.LIMB ? p.y : p.z + (p.y - shape.bodyTop) * 0.10F) / period + (noise(p.x / period * 0.35F + 3.0F, p.y / period * 0.35F, p.z / period * 0.35F) - 0.5F) * 1.2F;
            float in = wave - (float) Math.floor(wave);
            mix(rgb, (int) (226 * Math.min(1.15F, 0.45F + 0.5F * shade)), (int) (158 * Math.min(1.15F, 0.45F + 0.5F * shade)), (int) (142 * Math.min(1.15F, 0.45F + 0.5F * shade)), 0.68F);
            if (in < 0.30F) {
                darken(rgb, 0.34F);
                mix(rgb, 150, 72, 66, 0.22F);
            } else if (in < 0.58F) mix(rgb, 255, 226, 210, 0.16F);
        }
        if (genes.contains(ExtraGene.NAKED_NECK) && part == Part.NECK) {
            float fold = noise(p.x * 5.0F, p.y * 9.0F, p.z * 9.0F);
            set(rgb, 208, 128, 112, (0.62F + 0.36F * Math.min(1.3F, shade)) * (0.88F + 0.2F * fold));
        }
    }

    /** Crimson with a black mask and a coral snout; the female keeps her own coat with a red tinge on tail and legs. */
    private static void cardinal(int[] rgb, Part part, float snout, float shade, boolean male) {
        float light = 0.42F + 0.58F * Math.min(1.35F, shade);
        if (snout > 0.08F && snout < 0.70F) {
            if (male) set(rgb, 30, 22, 24, light);
            else mix(rgb, 62, 52, 50, 0.6F);
        } else if (snout >= 0.70F) set(rgb, 236, 96, 50, light);
        else if (male) set(rgb, part == Part.LIMB || part == Part.TAIL ? 176 : 206, part == Part.LIMB || part == Part.TAIL ? 24 : 30, 28, light);
        else {
            boolean red = part == Part.TAIL || part == Part.LIMB || part == Part.HEAD;
            mix(rgb, (int) ((red ? 192 : 186) * light), (int) ((red ? 58 : 128) * light), (int) ((red ? 44 : 92) * light), red ? 0.72F : 0.6F);
        }
    }

    private static void set(int[] rgb, int r, int g, int b, float light) {
        rgb[0] = (int) (r * light);
        rgb[1] = (int) (g * light);
        rgb[2] = (int) (b * light);
    }

    private static void mix(int[] rgb, int r, int g, int b, float k) {
        rgb[0] += (int) ((r - rgb[0]) * k);
        rgb[1] += (int) ((g - rgb[1]) * k);
        rgb[2] += (int) ((b - rgb[2]) * k);
    }

    /** Towards a warm black. */
    private static void darken(int[] rgb, float k) {
        mix(rgb, 26, 20, 16, k);
    }

    private static int lum(int abgr) {
        return ((abgr & 255) * 77 + (abgr >> 8 & 255) * 150 + (abgr >> 16 & 255) * 29) >> 8;
    }

    /** The pixels of a face: left, top, right, bottom. */
    private static int[] area(GeoQuad q, int w, int h) {
        float u0 = 1.0F, v0 = 1.0F, u1 = 0.0F, v1 = 0.0F;
        for (var v : q.vertices()) {
            u0 = Math.min(u0, v.texU());
            u1 = Math.max(u1, v.texU());
            v0 = Math.min(v0, v.texV());
            v1 = Math.max(v1, v.texV());
        }
        return new int[]{Mth.clamp((int) Math.floor(u0 * w + 0.01F), 0, w), Mth.clamp((int) Math.floor(v0 * h + 0.01F), 0, h), Mth.clamp((int) Math.ceil(u1 * w - 0.01F), 0, w), Mth.clamp((int) Math.ceil(v1 * h - 0.01F), 0, h)};
    }

    private static float hash(int x, int y, int z) {
        int n = x * 374761393 + y * 668265263 + z * 1440662683;
        n = (n ^ n >>> 13) * 1274126177;
        return ((n ^ n >>> 16) & 0xFFFF) / 65535.0F;
    }

    private static float noise(float x, float y, float z) {
        int i = Mth.floor(x), j = Mth.floor(y), k = Mth.floor(z);
        float a = (float) Mth.smoothstep(x - i), b = (float) Mth.smoothstep(y - j), c = (float) Mth.smoothstep(z - k);
        return Mth.lerp(c, Mth.lerp(b, Mth.lerp(a, hash(i, j, k), hash(i + 1, j, k)), Mth.lerp(a, hash(i, j + 1, k), hash(i + 1, j + 1, k))),
                Mth.lerp(b, Mth.lerp(a, hash(i, j, k + 1), hash(i + 1, j, k + 1)), Mth.lerp(a, hash(i, j + 1, k + 1), hash(i + 1, j + 1, k + 1))));
    }

    /** Distance to the nearest of many scattered points, and a number of that point. */
    private static float[] cell(float x, float y, float z) {
        int i = Mth.floor(x), j = Mth.floor(y), k = Mth.floor(z);
        float best = 9.0F, id = 0.0F;
        for (int a = i - 1; a <= i + 1; a++) for (int b = j - 1; b <= j + 1; b++) for (int c = k - 1; c <= k + 1; c++) {
            float dx = a + 0.2F + 0.6F * hash(a, b, c) - x, dy = b + 0.2F + 0.6F * hash(a + 71, b, c) - y, dz = c + 0.2F + 0.6F * hash(a, b + 37, c) - z;
            float d = Mth.sqrt(dx * dx + dy * dy + dz * dz);
            if (d < best) {
                best = d;
                id = hash(a, b, c + 53);
            }
        }
        return new float[]{best, id};
    }
}
