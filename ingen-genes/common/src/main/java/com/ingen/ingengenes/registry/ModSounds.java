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
    // 2.0.77: the voices of the birds
    public static final RegistrySupplier<SoundEvent> EAGLE = sound("entity.golden_eagle.call");
    public static final RegistrySupplier<SoundEvent> CROW = sound("entity.crow.call");
    public static final RegistrySupplier<SoundEvent> VULTURE = sound("entity.black_vulture.hiss");
    public static final RegistrySupplier<SoundEvent> PIGEON = sound("entity.pigeon.coo");
    public static final RegistrySupplier<SoundEvent> CARDINAL = sound("entity.cardinal.song");
    public static final RegistrySupplier<SoundEvent> ROBIN = sound("entity.robin.song");
    public static final RegistrySupplier<SoundEvent> HUMMINGBIRD = sound("entity.hummingbird.chirp");
    public static final RegistrySupplier<SoundEvent> FROG_BUZZ = sound("entity.dart_frog.buzz");
    public static final RegistrySupplier<SoundEvent> FROG_TRILL = sound("entity.dart_frog.trill");
    public static final RegistrySupplier<SoundEvent> FROG_PEEP = sound("entity.glass_frog.peep");
    public static final RegistrySupplier<SoundEvent> DUCK = sound("entity.duck.quack");
    public static final RegistrySupplier<SoundEvent> PENGUIN = sound("entity.penguin.bray");
    public static final RegistrySupplier<SoundEvent> HUM = sound("entity.hummingbird.hum");

    private ModSounds() {}

    private static RegistrySupplier<SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, name)));
    }
}
