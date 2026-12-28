package com.ingen.ingengenes.registry;

import com.ingen.ingengenes.InGenGenes;
import dev.architectury.registry.registries.DeferredRegister;
import dev.architectury.registry.registries.RegistrySupplier;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;

/** 2.0.74: sounds of the mod itself, for what no vanilla sound comes near (made by scripts/pipeline/new100/sons.py). */
public final class ModSounds {
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(InGenGenes.MOD_ID, Registries.SOUND_EVENT);
    public static final RegistrySupplier<SoundEvent> RATTLE = sound("entity.rattlesnake.rattle");

    private ModSounds() {}

    private static RegistrySupplier<SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, name)));
    }
}
