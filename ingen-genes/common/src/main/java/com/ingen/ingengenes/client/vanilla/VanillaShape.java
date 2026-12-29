package com.ingen.ingengenes.client.vanilla;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.ingen.ingengenes.InGenGenes;
import com.mojang.blaze3d.vertex.PoseStack;
import java.io.BufferedReader;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;

/**
 * The new shape of one of the game's own animals, read from assets/ingen_genes/shapes (made by scripts/pipeline/vanilla/geo.py).
 * It keeps the names of the game's bones, so that all that the game does with them (sitting, eating, rearing, begging) goes on working,
 * and adds joints of its own: knees, ears, jaw, neck, a second half to the tail.
 */
public final class VanillaShape {
    private final ModelPart root;
    private final Map<String, ModelPart> parts = new HashMap<>();

    private VanillaShape(ModelPart root) {
        this.root = root;
    }

    public static VanillaShape load(EntityRendererProvider.Context context, String name) {
        ResourceLocation file = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "shapes/" + name + ".json");
        try (BufferedReader reader = context.getResourceManager().openAsReader(file)) {
            JsonObject json = JsonParser.parseReader(reader).getAsJsonObject();
            MeshDefinition mesh = new MeshDefinition();
            Map<String, PartDefinition> made = new HashMap<>();
            Map<String, String> parents = new HashMap<>();
            JsonArray list = json.getAsJsonArray("parts");
            // a bone may be written before the one it hangs from
            while (made.size() < list.size()) {
                int before = made.size();
                for (JsonElement element : list) {
                    JsonObject part = element.getAsJsonObject();
                    String id = part.get("n").getAsString();
                    String up = part.get("p").isJsonNull() ? null : part.get("p").getAsString();
                    if (made.containsKey(id) || up != null && !made.containsKey(up)) continue;
                    CubeListBuilder cubes = CubeListBuilder.create();
                    for (JsonElement c : part.getAsJsonArray("c")) {
                        float[] f = floats(c.getAsJsonArray());
                        cubes.texOffs((int) f[0], (int) f[1]).addBox(f[2], f[3], f[4], f[5], f[6], f[7], new CubeDeformation(f[8]));
                    }
                    float[] at = floats(part.getAsJsonArray("at"));
                    float[] r = floats(part.getAsJsonArray("r"));
                    PartDefinition parent = up == null ? mesh.getRoot() : made.get(up);
                    made.put(id, parent.addOrReplaceChild(id, cubes, PartPose.offsetAndRotation(at[0], at[1], at[2], r[0], r[1], r[2])));
                    if (up != null) parents.put(id, up);
                }
                if (made.size() == before) throw new IllegalStateException("Broken shape " + file);
            }
            JsonArray tex = json.getAsJsonArray("tex");
            VanillaShape shape = new VanillaShape(LayerDefinition.create(mesh, tex.get(0).getAsInt(), tex.get(1).getAsInt()).bakeRoot());
            made.keySet().forEach(id -> shape.find(id, parents));
            return shape;
        } catch (IOException e) {
            throw new UncheckedIOException("Missing shape " + file, e);
        }
    }

    private static float[] floats(JsonArray array) {
        float[] out = new float[array.size()];
        for (int i = 0; i < out.length; i++) out[i] = array.get(i).getAsFloat();
        return out;
    }

    private ModelPart find(String id, Map<String, String> parents) {
        ModelPart known = parts.get(id);
        if (known != null) return known;
        String up = parents.get(id);
        ModelPart part = (up == null ? root : find(up, parents)).getChild(id);
        parts.put(id, part);
        return part;
    }

    public ModelPart root() {
        return root;
    }

    public ModelPart part(String id) {
        return parts.get(id);
    }

    /** a texture of ours in the place of one of the game's, or the fallback where a pack or another mod brings a kind we do not know */
    public static ResourceLocation texture(ResourceManager manager, Map<ResourceLocation, ResourceLocation> cache, ResourceLocation original, String fallback) {
        return cache.computeIfAbsent(original, o -> {
            ResourceLocation ours = texture(o.getPath().substring(o.getPath().indexOf("entity/") + 7));
            return "minecraft".equals(o.getNamespace()) && manager.getResource(ours).isPresent() ? ours : texture(fallback);
        });
    }

    public static ResourceLocation texture(String path) {
        return ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/vanilla/" + path);
    }

    // ---------------------------------------------------------------- movement shared by all of them

    /** one leg: swings from the hip and folds at the knee while it travels forward */
    public void step(String leg, float phase, float reach, float fold, boolean paw) {
        ModelPart hip = part(leg + "_leg");
        hip.xRot = Mth.cos(phase) * reach;
        float lift = Math.max(0, Mth.sin(phase)) * fold;
        part(leg + "_knee").xRot = lift;
        if (paw) part(leg + (parts.containsKey(leg + "_paw") ? "_paw" : "_foot")).xRot = lift * .5F - Math.min(0, hip.xRot) * .35F;
    }

    public void walk(float swing, float amount, float reach, float fold, boolean paw) {
        float p = swing * .6662F;
        float a = Math.min(amount, 1);
        step("right_hind", p, reach * a, fold * a * .8F, paw);
        step("left_hind", p + Mth.PI, reach * a, fold * a * .8F, paw);
        step("right_front", p + Mth.PI, reach * a, fold * a, paw);
        step("left_front", p, reach * a, fold * a, paw);
    }

    /** now and then each ear gives a quick flick, on its own time */
    public void ears(Entity entity, float age, float back) {
        for (int i = 0; i < 2; i++) {
            ModelPart ear = part(i == 0 ? "left_ear" : "right_ear");
            float t = (age + entity.getId() * 37 + i * 61) % (150 + i * 53);
            float flick = t < 9 ? Mth.sin(t / 9 * Mth.PI * 3) * .32F * (1 - t / 9) : 0;
            float side = i == 0 ? 1 : -1;
            ear.zRot = (flick + back * .35F) * side;
            ear.xRot = back + Math.abs(flick) * .5F;
        }
    }

    /** the tail hangs and sways, and from time to time chases a fly */
    public void sway(Entity entity, float age, float swing, float amount) {
        float t = (age + entity.getId() * 53) % 170;
        float fly = t < 26 ? Mth.sin(t / 26 * Mth.TWO_PI * 2) * Mth.sin(t / 26 * Mth.PI) * .75F : 0;
        float z = Mth.sin(age * .06F + entity.getId()) * .07F + fly + Mth.cos(swing * .6662F) * .12F * Math.min(amount, 1);
        part("tail").zRot = z;
        ModelPart tip = part("tail2");
        if (tip != null) tip.zRot = z * .8F + fly * .4F;
    }

    public static void reset(ModelPart part) {
        part.loadPose(part.getInitialPose());
    }

    /**
     * draws a young one: small, with a big head and long legs, on the ground.
     * legs = length of the grown leg in pixels, longer = how much longer the young one's are for its size
     */
    public void young(PoseStack pose, float size, float head, float legs, float longer, String headBone, Runnable draw) {
        ModelPart h = part(headBone);
        pose.pushPose();
        pose.translate(0, 1.5F * (1 - size) - legs * (longer - 1) * size / 16F, 0);
        pose.scale(size, size, size);
        h.xScale = h.yScale = h.zScale = head;
        for (String leg : LEGS) part(leg).yScale = longer;
        draw.run();
        h.xScale = h.yScale = h.zScale = 1;
        for (String leg : LEGS) part(leg).yScale = 1;
        pose.popPose();
    }

    private static final List<String> LEGS = List.of("left_front_leg", "right_front_leg", "left_hind_leg", "right_hind_leg");
}
