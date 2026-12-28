package com.ingen.ingengenes.entity;

import com.ingen.ingengenes.effect.BleedingEffect;
import com.ingen.ingengenes.registry.ModRegistries;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;

/** 2.0.77: loose quills with barbs, of a porcupine and of a dinosaur with its gene (ExtraGene.LOOSE_QUILLS): they come off and stay in the flesh. */
public final class Quills {
    private Quills() {}

    /** Did this one touch it with its own body? A player only with the bare hand. */
    public static boolean touches(LivingEntity by) {
        return !(by instanceof Player p) || !p.isCreative() && !p.isSpectator() && p.getMainHandItem().isEmpty();
    }

    public static void prick(LivingEntity owner, LivingEntity victim, float damage) {
        if (!victim.isAlive() || !victim.hurt(owner.damageSources().thorns(owner), damage)) return;
        if (BleedingEffect.canBleed(victim)) victim.addEffect(new MobEffectInstance(BuiltInRegistries.MOB_EFFECT.wrapAsHolder(ModRegistries.BLEEDING.get()), 120, 0), owner);
        victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 0), owner);
        victim.setStingerCount(Math.min(12, victim.getStingerCount() + 3)); // they can be seen in a player, and fall out one by one
        owner.playSound(SoundEvents.THORNS_HIT, 0.8F, 1.3F);
    }
}
