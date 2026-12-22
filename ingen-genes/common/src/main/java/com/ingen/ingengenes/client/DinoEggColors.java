package com.ingen.ingengenes.client;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.genetics.DinoEggData;
import com.ingen.ingengenes.item.DinoEggItem;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FastColor;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SpawnEggItem;

/**
 * 2.0.12: colours of a dinosaur egg item. Layer 0 is the shell (pale version of the species' spawn-egg colour),
 * layer 1 the speckles (the spawn egg's spot colour). Registered by each loader's client entry point.
 */
public final class DinoEggColors {
    private DinoEggColors() {}

    /** 2.0.68: shell of the egg lying in an incubator: seen behind glass, so with more of the species' colour. */
    public static int nestColor(ItemStack stack) {
        DinoEggData data = DinoEggItem.data(stack);
        SpawnEggItem egg = data == null ? null : SpawnEggItem.byId(BuiltInRegistries.ENTITY_TYPE.get(
                ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, data.species())));
        return egg == null ? 0xFFFFFFFF : FastColor.ARGB32.lerp(0.5F, 0xFFF6E8CC, FastColor.ARGB32.opaque(egg.getColor(0)));
    }

    public static int color(ItemStack stack, int tintIndex) {
        DinoEggData data = DinoEggItem.data(stack);
        if (data == null) return 0xFFFFFFFF;
        EntityType<?> type = BuiltInRegistries.ENTITY_TYPE.get(ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, data.species()));
        SpawnEggItem egg = SpawnEggItem.byId(type);
        if (egg == null) return 0xFFFFFFFF;
        int c = egg.getColor(tintIndex == 0 ? 0 : 1);
        if (tintIndex == 0) {
            // eggshell: mostly cream, a hint of the species colour
            int r = (FastColor.ARGB32.red(c) + 3 * 236) / 4;
            int g = (FastColor.ARGB32.green(c) + 3 * 228) / 4;
            int b = (FastColor.ARGB32.blue(c) + 3 * 206) / 4;
            return FastColor.ARGB32.color(255, r, g, b);
        }
        return FastColor.ARGB32.opaque(c);
    }
}
