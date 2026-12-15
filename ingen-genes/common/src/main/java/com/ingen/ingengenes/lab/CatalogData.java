package com.ingen.ingengenes.lab;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * 2.0.13: data component {@code ingen_genes:fossil_catalog} on the Field Guide. Written by the Cataloguing Table
 * when a fossil is identified with the guide in its slot; read by the guide screen (it travels with the item, so the
 * client never needs the server's datapack).
 *
 * @param species species id -> what the guide knows about it
 */
public record CatalogData(Map<String, Entry> species) {
    /**
     * @param parts every part the species has (copied from the server's {@link FossilCatalog} the first time), each
     *              as "part:rarity" ("skull:rare")
     * @param found parts already catalogued, in the order they were found
     * @param count fossils of this species catalogued so far
     */
    public record Entry(List<String> parts, List<String> found, int count) {
        public static final Codec<Entry> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.STRING.listOf().optionalFieldOf("parts", List.of()).forGetter(Entry::parts),
                Codec.STRING.listOf().optionalFieldOf("found", List.of()).forGetter(Entry::found),
                Codec.INT.optionalFieldOf("count", 0).forGetter(Entry::count)
        ).apply(i, Entry::new));

        public boolean hasFound(BodyPart part) {
            return found.contains(part.id);
        }

        /** Rarity id of {@code part} ("common", "uncommon", "rare"), "" if the species does not have it. */
        public String rarity(BodyPart part) {
            for (String p : parts) {
                int c = p.indexOf(':');
                if (c > 0 && p.substring(0, c).equals(part.id)) return p.substring(c + 1);
            }
            return "";
        }

        public boolean has(BodyPart part) {
            return !rarity(part).isEmpty();
        }

        public int partCount() {
            return parts.size();
        }
    }

    public static final CatalogData EMPTY = new CatalogData(Map.of());

    public static final Codec<CatalogData> CODEC = RecordCodecBuilder.create(i -> i.group(
            Codec.unboundedMap(Codec.STRING, Entry.CODEC).optionalFieldOf("species", Map.of()).forGetter(CatalogData::species)
    ).apply(i, CatalogData::new));

    public static final StreamCodec<ByteBuf, CatalogData> STREAM_CODEC = ByteBufCodecs.fromCodec(CODEC);

    public Entry get(String id) {
        return species.get(id);
    }

    public boolean knows(String id) {
        return species.containsKey(id);
    }

    public int foundParts() {
        int n = 0;
        for (Entry e : species.values()) n += e.found().size();
        return n;
    }

    /** Result of {@link #record}: the new data and whether the species / the part was new to this guide. */
    public record Recorded(CatalogData data, boolean newSpecies, boolean newPart) {}

    /** Adds one catalogued fossil (server side: {@code partsOfSpecies} comes from {@link FossilCatalog}). */
    public Recorded record(String speciesId, BodyPart part, FossilCatalog.SpeciesParts partsOfSpecies) {
        Map<String, Entry> map = new LinkedHashMap<>(species);
        Entry old = map.get(speciesId);
        List<String> parts = new ArrayList<>();
        for (BodyPart p : BodyPart.FOSSIL_PARTS) {
            if (partsOfSpecies.parts().containsKey(p)) parts.add(p.id + ":" + partsOfSpecies.rarity(p));
        }
        List<String> found = old != null ? new ArrayList<>(old.found()) : new ArrayList<>();
        boolean newPart = !found.contains(part.id);
        if (newPart) found.add(part.id);
        map.put(speciesId, new Entry(List.copyOf(parts), List.copyOf(found), (old != null ? old.count() : 0) + 1));
        return new Recorded(new CatalogData(Map.copyOf(map)), old == null, newPart);
    }
}
