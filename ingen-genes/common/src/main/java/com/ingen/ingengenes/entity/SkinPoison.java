package com.ingen.ingengenes.entity;

import com.ingen.ingengenes.genetics.ExtraGene;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;

import org.jetbrains.annotations.Nullable;

/**
 * 2.0.77: poison in the skin, for whoever touches it (dart frogs, and dinosaurs with ExtraGene.POISON_SKIN). A hunter that has tasted it once knows those bright colours for life and leaves them alone,
 * also on one that happens to be harmless.
 */
public final class SkinPoison {
    private static final String KNOWS = "ingen_genes_knows_poison";

    private SkinPoison() {}

    /** Wears the colours that say: do not touch. */
    public static boolean bright(@Nullable LivingEntity e) {
        return e instanceof BaseDinoEntity d && d.hasGene(ExtraGene.POISON_SKIN) || e instanceof GeneAnimalEntity g && LivingHabits.of(g.kind()).skinPoison;
    }

    /** It learned its lesson, and does not go for this one unless it has to defend itself. */
    public static boolean refuses(LivingEntity hunter, @Nullable LivingEntity target) {
        return target != null && hunter.getTags().contains(KNOWS) && bright(target) && hunter.getLastHurtByMob() != target;
    }

    /** strength 1 = blue dart frog or dinosaur, 2 = golden poison frog. */
    public static void sting(LivingEntity from, LivingEntity who, int strength) {
        MobEffectInstance has = who.getEffect(MobEffects.POISON);
        if (has == null || has.getDuration() < 40) { // a new dose only when the last one is over
            if (!who.addEffect(new MobEffectInstance(MobEffects.POISON, strength > 1 ? 300 : 120, strength > 1 ? 1 : 0), from)) return; // the undead feel nothing
            who.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, strength > 1 ? 300 : 80, strength > 1 ? 3 : 1), from);
            if (strength > 1) who.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 200, 0), from);
        }
        if (who instanceof Mob m && !m.getTags().contains(KNOWS)) {
            m.addTag(KNOWS);
            if (m.getTarget() == from) {
                m.setTarget(null);
                m.getNavigation().stop();
            }
        }
    }

    /** It has been hit: with bare hands, teeth or claws, but not with a weapon. */
    public static void struck(LivingEntity from, DamageSource source, int strength) {
        if (!(source.getEntity() instanceof LivingEntity by) || source.getDirectEntity() != by || by == from || source.is(net.minecraft.world.damagesource.DamageTypes.THORNS)) return;
        if (by instanceof Player p ? soft(p) && p.getMainHandItem().isEmpty() : by.getMainHandItem().isEmpty()) sting(from, by, strength);
    }

    /** Whoever brushes against it; the armour on that part of the body keeps a player safe. */
    public static void brush(LivingEntity from, int strength, EquipmentSlot cover) {
        if (!(from.level() instanceof ServerLevel level) || !from.isAlive()) return;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, from.getBoundingBox().inflate(0.06D), e -> e != from && e.isAlive() && e.getType() != from.getType() && !e.isPassengerOfSameVehicle(from))) {
            if (e instanceof Player p ? soft(p) && p.getItemBySlot(cover).isEmpty() : e instanceof Enemy || e instanceof Mob m && m.getTarget() == from) sting(from, e, strength);
        }
    }

    private static boolean soft(Player p) {
        return !p.isCreative() && !p.isSpectator();
    }
}
