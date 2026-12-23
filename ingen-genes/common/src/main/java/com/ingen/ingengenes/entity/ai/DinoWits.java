package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

import java.util.HashMap;
import java.util.Map;

/**
 * What a clever animal has learned about those who hurt it (NewDinos.outwits). Every blow that lands teaches it something, and
 * the mates that watch learn a little less; from then on it sees more and more blows of the same attacker coming and slips aside.
 * It knows players one by one, other animals by their kind. A blow from behind always lands, and after a day it has forgotten.
 * Fact: one of the largest brains for its size among dinosaurs. Guess: that it used it like this.
 */
public final class DinoWits {
    private static final int MOST = 3;
    private static final long REMEMBERS = 24000L;
    /** Part of the blows it dodges for each lesson. */
    private static final float PER_LESSON = 0.2F;
    /** Ticks until it can slip aside again. */
    private static final int BREATH = 25;

    private record Lesson(int level, long until) {}

    private final BaseDinoEntity dino;
    private final Map<String, Lesson> lessons = new HashMap<>();
    private int readyAt;

    public DinoWits(BaseDinoEntity dino) {
        this.dino = dino;
    }

    private static String key(LivingEntity who) {
        return who instanceof Player ? who.getStringUUID() : BuiltInRegistries.ENTITY_TYPE.getKey(who.getType()).toString();
    }

    /** 0 = never been hurt by it, 3 = knows its moves. */
    public int knows(LivingEntity who) {
        Lesson l = lessons.get(key(who));
        return l == null || l.until < dino.level().getGameTime() ? 0 : l.level;
    }

    private void learn(LivingEntity who, int level) {
        if (level > 0) lessons.put(key(who), new Lesson(Math.min(MOST, Math.max(level, knows(who))), dino.level().getGameTime() + REMEMBERS));
    }

    /** A blow landed: it learns, and so do the mates that see it. */
    public void struck(DamageSource source) {
        if (!(source.getEntity() instanceof LivingEntity who) || who == dino || who.getType() == dino.getType()) return;
        int level = knows(who) + 1;
        learn(who, level);
        for (BaseDinoEntity mate : DinoSenses.mates(dino, 16.0D)) {
            if (!mate.isDinoSleeping() && mate.hasLineOfSight(dino)) mate.wits().learn(who, level - 1);
        }
    }

    /** True if it saw the blow coming and is not there any more. */
    public boolean dodges(DamageSource source) {
        if (!(source.getEntity() instanceof LivingEntity who) || source.is(DamageTypeTags.BYPASSES_ARMOR) || source.is(DamageTypeTags.IS_EXPLOSION)) return false;
        if (dino.tickCount < readyAt || dino.invulnerableTime > 10 || dino.isDinoSleeping() || dino.isHeld() || dino.isPassenger() || dino.isLeashed()
                || dino.isInWater() || !dino.onGround() || dino.growth() < 0.5F || !dino.inFront(who.position(), 100.0F)) return false;
        if (dino.getRandom().nextFloat() >= knows(who) * PER_LESSON) return false;
        readyAt = dino.tickCount + BREATH;
        Vec3 from = dino.position().subtract(who.position()).multiply(1.0D, 0.0D, 1.0D);
        from = from.lengthSqr() < 0.01D ? Vec3.directionFromRotation(0.0F, dino.getYRot() + 180.0F) : from.normalize();
        Vec3 side = from.yRot((dino.getRandom().nextBoolean() ? 1.0F : -1.0F) * 1.25F).scale(0.55D);
        dino.getNavigation().stop();
        dino.setDeltaMovement(side.x, 0.3D, side.z);
        dino.hasImpulse = true;
        dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.DODGE);
        dino.playSound(SoundEvents.PLAYER_ATTACK_NODAMAGE, 0.8F, 1.4F);
        return true;
    }

    public void save(CompoundTag tag) {
        if (lessons.isEmpty()) return;
        CompoundTag all = new CompoundTag();
        lessons.forEach((k, l) -> {
            CompoundTag one = new CompoundTag();
            one.putInt("Level", l.level);
            one.putLong("Until", l.until);
            all.put(k, one);
        });
        tag.put("InGenLessons", all);
    }

    public void load(CompoundTag tag) {
        lessons.clear();
        CompoundTag all = tag.getCompound("InGenLessons");
        for (String k : all.getAllKeys()) lessons.put(k, new Lesson(all.getCompound(k).getInt("Level"), all.getCompound(k).getLong("Until")));
    }
}
