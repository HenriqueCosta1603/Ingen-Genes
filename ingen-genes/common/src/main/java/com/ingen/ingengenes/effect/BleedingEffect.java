package com.ingen.ingengenes.effect;

import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.entity.LivingEntity;

/**
 * An open cut: slicing teeth (Giganotosaurus and its relatives) do less at once than a crushing bite, but the wound
 * keeps draining the prey. Takes 2% of the full health every second and a half, at least half a heart, and slows
 * by a tenth; each new cut makes it worse.
 * Cured like any other effect, by milk. The living only: see {@link #canBleed}.
 */
public class BleedingEffect extends MobEffect {
    private static final int INTERVAL = 30;

    public BleedingEffect() {
        super(MobEffectCategory.HARMFUL, 0x8E1414);
        addAttributeModifier(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED,
                net.minecraft.resources.ResourceLocation.fromNamespaceAndPath(com.ingen.ingengenes.InGenGenes.MOD_ID, "effect.bleeding"),
                -0.10D, net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
    }

    public static boolean canBleed(LivingEntity e) {
        return !e.getType().is(net.minecraft.tags.EntityTypeTags.UNDEAD)
                && !(e instanceof net.minecraft.world.entity.animal.AbstractGolem)
                && !(e instanceof net.minecraft.world.entity.decoration.ArmorStand);
    }

    @Override
    public boolean shouldApplyEffectTickThisTick(int duration, int amplifier) {
        return duration % INTERVAL == 0;
    }

    @Override
    public boolean applyEffectTick(LivingEntity entity, int amplifier) {
        entity.hurt(entity.damageSources().generic(), Math.max(1.0F, entity.getMaxHealth() * 0.02F) * (amplifier + 1));
        return true;
    }
}
