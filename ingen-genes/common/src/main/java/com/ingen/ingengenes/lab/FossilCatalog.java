package com.ingen.ingengenes.lab;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.ingen.ingengenes.InGenGenes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimpleJsonResourceReloadListener;
import net.minecraft.util.GsonHelper;
import net.minecraft.util.RandomSource;
import net.minecraft.util.profiling.ProfilerFiller;

import java.util.ArrayList;
import java.util.Collections;
import java.util.EnumMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

/**
 * 2.0.13: which body parts each species has, how common each part is and how well it keeps.
 * <p>
 * Data driven: one JSON per species in {@code data/<namespace>/fossil_parts/<species>.json} (any datapack can add
 * or replace them):
 * <pre>
 * {
 *   "species": "tyrannosaurus",          // optional, defaults to the file name
 *   "regions": ["badlands", "tundra"],   // optional, extra fossil regions where the species can be found
 *   "parts": {
 *     "skull": { "weight": 1, "quality": -5 },   // weight: relative chance (higher = more common)
 *     "tooth": { "weight": 8 }                   // quality: shift of the fossil's quality (default per part)
 *   }
 * }
 * </pre>
 * A species without a JSON gets every fossil part with weight 1. This catalog lives on the server (fossils are
 * stamped there); the client learns the parts of a species from the Field Guide's catalog component.
 */
public final class FossilCatalog {
    public record PartInfo(BodyPart part, int weight, int quality) {}

    public record SpeciesParts(String species, Map<BodyPart, PartInfo> parts, List<String> regions) {
        public int totalWeight() {
            int t = 0;
            for (PartInfo p : parts.values()) t += p.weight();
            return Math.max(1, t);
        }

        /** "common" / "uncommon" / "rare" from the part's share of the total weight. */
        public String rarity(BodyPart part) {
            PartInfo info = parts.get(part);
            if (info == null) return "absent";
            float share = info.weight() / (float) totalWeight();
            return share >= 0.12f ? "common" : share >= 0.06f ? "uncommon" : "rare";
        }
    }

    private static final Gson GSON = new GsonBuilder().create();
    private static final Map<String, SpeciesParts> LOADED = new LinkedHashMap<>();

    private FossilCatalog() {}

    /** Parts of {@code species}: from the datapack, or every fossil part with weight 1. */
    public static SpeciesParts of(String species) {
        SpeciesParts loaded = LOADED.get(species);
        if (loaded != null) return loaded;
        Map<BodyPart, PartInfo> parts = new EnumMap<>(BodyPart.class);
        for (BodyPart p : BodyPart.FOSSIL_PARTS) parts.put(p, new PartInfo(p, 1, p.qualityBonus));
        return new SpeciesParts(species, parts, List.of());
    }

    public static boolean has(String species, BodyPart part) {
        return part != null && of(species).parts().containsKey(part);
    }

    /** Species of the region, plus those a datapack added to it with "regions". */
    public static List<String> speciesIn(FossilRegion region) {
        List<String> out = new ArrayList<>(region.species);
        for (SpeciesParts sp : LOADED.values()) {
            if (sp.regions().contains(region.id) && !out.contains(sp.species())) out.add(sp.species());
        }
        return out;
    }

    /** Random part of the species, by weight. */
    public static BodyPart rollPart(String species, RandomSource random) {
        return pick(of(species), random.nextInt(of(species).totalWeight()));
    }

    /** Same part every time for the same seed (used to migrate 2.0.12 items without a part). */
    public static BodyPart stablePart(String species, long seed) {
        SpeciesParts sp = of(species);
        return pick(sp, new Random(seed ^ species.hashCode()).nextInt(sp.totalWeight()));
    }

    private static BodyPart pick(SpeciesParts sp, int roll) {
        for (PartInfo p : sp.parts().values()) {
            roll -= p.weight();
            if (roll < 0) return p.part();
        }
        return sp.parts().isEmpty() ? BodyPart.SPINE : sp.parts().keySet().iterator().next();
    }

    /** Quality shift of this part for this species. */
    public static int qualityBonus(String species, BodyPart part) {
        PartInfo info = of(species).parts().get(part);
        return info != null ? info.quality() : part.qualityBonus;
    }

    public static Map<String, SpeciesParts> loaded() {
        return Collections.unmodifiableMap(LOADED);
    }

    /** Server data reload listener for {@code data/<ns>/fossil_parts/*.json}. */
    public static final class Loader extends SimpleJsonResourceReloadListener {
        public static final ResourceLocation ID = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "fossil_parts");

        public Loader() {
            super(GSON, "fossil_parts");
        }

        @Override
        protected void apply(Map<ResourceLocation, JsonElement> files, ResourceManager manager, ProfilerFiller profiler) {
            LOADED.clear();
            for (Map.Entry<ResourceLocation, JsonElement> e : files.entrySet()) {
                try {
                    JsonObject json = GsonHelper.convertToJsonObject(e.getValue(), "fossil_parts");
                    String species = GsonHelper.getAsString(json, "species", e.getKey().getPath());
                    Map<BodyPart, PartInfo> parts = new EnumMap<>(BodyPart.class);
                    JsonObject partsJson = GsonHelper.getAsJsonObject(json, "parts");
                    for (Map.Entry<String, JsonElement> pe : partsJson.entrySet()) {
                        BodyPart part = BodyPart.byId(pe.getKey());
                        if (part == null || !part.isFossil()) {
                            InGenGenes.LOGGER.warn("fossil_parts {}: unknown part '{}'", e.getKey(), pe.getKey());
                            continue;
                        }
                        JsonObject p = GsonHelper.convertToJsonObject(pe.getValue(), pe.getKey());
                        int weight = Math.max(1, GsonHelper.getAsInt(p, "weight", 1));
                        int quality = Math.max(-40, Math.min(40, GsonHelper.getAsInt(p, "quality", part.qualityBonus)));
                        parts.put(part, new PartInfo(part, weight, quality));
                    }
                    if (parts.isEmpty()) continue;
                    List<String> regions = new ArrayList<>();
                    if (json.has("regions")) {
                        for (JsonElement r : GsonHelper.getAsJsonArray(json, "regions")) regions.add(r.getAsString());
                    }
                    LOADED.put(species, new SpeciesParts(species, parts, List.copyOf(regions)));
                } catch (RuntimeException ex) {
                    InGenGenes.LOGGER.error("Could not read fossil_parts {}: {}", e.getKey(), ex.getMessage());
                }
            }
            InGenGenes.LOGGER.info("Loaded fossil parts for {} species", LOADED.size());
        }
    }
}
