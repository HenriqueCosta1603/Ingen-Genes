package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.effect.BleedingEffect;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.registry.ModRegistries;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * The stand of an animal with spikes on its tail (Kentrosaurus; Mallison 2010 and 2011: the tail covers 180 degrees and
 * the weight rests on the hind legs, so it turns quickly on the spot). It does not chase anybody: it keeps its rump to
 * the enemy and sweeps the tail from side to side. The blow hits every enemy behind it, not only the first one. Its head
 * and neck have no such weapon: whoever gets round to the front is safe until it has turned.
 * One with brittle points (Tuojiangosaurus, NewDinos.splinters) may lose one in a big hunter: see DinoSplinter.
 * With a club at the end (Euoplocephalus, NewDinos.clubs) the blow comes in low, at the shins: no wound, but a grown one
 * breaks a leg (Arbour 2009: large clubs could break bone, small ones could not), and a hunter with a broken leg gives up.
 * With flat blades along the sides (Gastonia, NewDinos.shears) the tail does not only pass by: it shuts against the left
 * flank like scissors (idea of Kirkland 1998), keeps hold of one enemy, presses twice and lets go of it with a cut leg.
 */
public class DinoSweepGoal extends Goal {
    /** Degrees per tick: a running player gets round it, a walking one does not. */
    private static final float TURN = 4.5F;
    private static final double GIVE_UP = 14.0D;
    /** Half of the arc of the tail. */
    private static final float ARC = 90.0F;
    /** The club breaks the leg of whoever weighs up to so many times as much as its owner. */
    private static final double BREAKS = 2.0D;
    private static final float GROWN = 0.9F;
    private static final int LIMP = 200;
    /** The clip "wrench": its length in ticks and what is left of it when the point breaks, at 1.7 s. */
    private static final int WRENCH = 48, BREAK = 14;
    /** Ticks after the blow, matched to the attack clip: it presses at .95 s and 1.32 s and opens at 1.6 s. */
    private static final int SHUT = 23;
    private static final int PRESS_ONE = 13;
    private static final int PRESS_TWO = 6;
    /** What weighs more than this share of the owner, or is wider than the gap, is cut in passing but not held. */
    private static final double HOLDS = 0.6D;
    private static final float GAP = 1.7F;

    private final BaseDinoEntity dino;
    @Nullable
    private LivingEntity enemy;
    private int cooldown;
    private int hitIn;
    private int recover;
    @Nullable
    private LivingEntity caught;
    private int shutFor;
    /** The hunter in which a spike is stuck, and for how long (NewDinos.splinters). */
    @Nullable
    private BaseDinoEntity speared;
    private int wrench;
    private int idle;
    private double lastDistance;

    public DinoSweepGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean worth(@Nullable LivingEntity e) {
        return e != null && e.isAlive() && !(e instanceof Player p && (p.isCreative() || p.isSpectator()))
                && !(e instanceof BaseDinoEntity o && o.expelledTicks() > 0);
    }

    @Override
    public boolean canUse() {
        return worth(dino.getTarget()) && dino.growth() >= 0.5F && !dino.isDinoSleeping() && !dino.isInWater() && !dino.isPassenger();
    }

    @Override
    public boolean canContinueToUse() {
        return (shutFor > 0 || wrench > 0) && dino.isAlive() || canUse() && dino.getTarget() == enemy && idle < 80; // finishes the cut
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        enemy = dino.getTarget();
        cooldown = 5;
        hitIn = 0;
        recover = 0;
        idle = 0;
        lastDistance = 0.0D;
        dino.getNavigation().stop();
        dino.setAggressive(false); // stands: no running clip
        dino.callSound();
    }

    @Override
    public void stop() {
        caught = null;
        shutFor = 0;
        speared = null;
        wrench = 0;
        if (dino.dinoAction() == DinoAnimations.ACT_DISPLAY) dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (dino.getTarget() == enemy) dino.setTarget(null); // it only defends itself
        enemy = null;
    }

    @Override
    public void tick() {
        if (enemy == null) return;
        double distance = dino.distanceTo(enemy);
        boolean coming = distance < lastDistance - 0.02D;
        lastDistance = distance;
        // too far away, or an animal that has lost interest in it and its herd
        idle = distance > GIVE_UP || enemy instanceof BaseDinoEntity o && !foeOfHerd(o) ? idle + 1 : 0;
        if (cooldown > 0) cooldown--;
        dino.getNavigation().stop();
        if (dino.isHeld()) {
            hitIn = 0;
            shutFor = 0;
            caught = null;
            speared = null;
            wrench = 0;
            return;
        }
        if (wrench > 0) {
            wrench--;
            tear();
            return;
        }
        if (shutFor > 0) {
            shutFor--;
            recover--;
            press();
            return;
        }
        turnBack(dino, enemy.position(), hitIn > 0 ? TURN * 0.4F : TURN);
        if (hitIn > 0) {
            if (--hitIn == 0) sweep();
            return;
        }
        if (recover > 0) {
            recover--;
            return;
        }
        dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
        // begins a little early: whoever comes running arrives together with the spikes
        if (cooldown <= 0 && inReach(enemy, coming ? 1.2D : 0.1D) && behind(enemy, 60.0F)) {
            NewDinos.NewDino d = NewDinos.get(dino.speciesId());
            hitIn = d == null ? 7 : d.strikeTick;
            cooldown = (d == null ? 22 : d.strikePause) + hitIn;
            recover = NewDinos.shears(dino.speciesId()) ? 37 : 14;
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        }
    }

    /** Turns so that the tail points at that place. The clip turns the head, so the head bone stays in line with the body. */
    static void turnBack(BaseDinoEntity dino, Vec3 pos, float step) {
        Vec3 away = dino.position().subtract(pos);
        float yaw = (float) (Mth.atan2(away.z, away.x) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, step));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
    }

    /** The tail is about as long as the rest of the animal: 0.62 of its length from the hips to the last spikes. */
    private boolean inReach(LivingEntity e, double more) {
        NewDinos.NewDino d = NewDinos.get(dino.speciesId());
        double tail = (d == null ? 4.5D : d.length) * 0.62D * dino.getBbWidth() / (d == null ? dino.getBbWidth() : d.width);
        double r = tail + e.getBbWidth() * 0.5D + more, dx = e.getX() - dino.getX(), dz = e.getZ() - dino.getZ();
        return dx * dx + dz * dz < r * r && e.getY() < dino.getY() + dino.getBbHeight() + 1.0D && e.getY() + e.getBbHeight() > dino.getY();
    }

    private boolean behind(LivingEntity e, float half) {
        return !dino.inFront(e.position(), 180.0F - half);
    }

    /** Its enemies, those of its herd and nobody else: a villager that happens to stand there is only brushed aside. */
    private boolean foe(LivingEntity e) {
        return e == enemy || e instanceof Mob m && foeOfHerd(m) && worth(e);
    }

    private boolean foeOfHerd(Mob m) {
        return m.getTarget() != null && (m.getTarget().getType() == dino.getType()
                || dino.ward() != null && m.getTarget().getType() == dino.ward().getType()); // or of the giants it walks with
    }

    private void sweep() {
        dino.swing(InteractionHand.MAIN_HAND);
        dino.playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 1.0F, 0.6F);
        Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.getYRot());
        Vec3 left = new Vec3(ahead.z, 0.0D, -ahead.x); // the clip sweeps from its right to its left
        double r = dino.getBbWidth() * 3.0D + 2.0D;
        LivingEntity between = NewDinos.shears(dino.speciesId()) ? between(r) : null;
        for (LivingEntity e : dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(r, 1.0D, r),
                e -> e != dino && e.isAlive() && e.getType() != dino.getType() && !e.isSpectator())) {
            if (!foe(e) || !inReach(e, 0.2D) || !behind(e, ARC)) continue;
            if (!dino.doHurtTarget(e)) continue;
            if (e == between && e.isAlive()) {
                caught = e;
                shutFor = SHUT;
                continue;
            }
            if (NewDinos.clubs(dino.speciesId())) {
                if (e.isAlive()) breakLeg(e);
            } else {
                wound(e, 160);
                if (NewDinos.shears(dino.speciesId()) && dino.growth() >= GROWN) e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 100, 0), dino);
            }
            if (speared == null && wrench == 0 && e.isAlive() && dino.splinter().catches(e)) {
                speared = (BaseDinoEntity) e;
                wrench = WRENCH;
                dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.WRENCH);
                dino.playSound(SoundEvents.TRIDENT_HIT, 1.2F, 0.6F);
                continue;
            }
            double push = 1.1D * (1.0D - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE));
            if (e instanceof BaseDinoEntity o) push *= Mth.clamp(dino.bodyMass() / Math.max(1.0D, o.bodyMass()), 0.0D, 1.0D);
            Vec3 to = left.scale(0.8D).subtract(ahead.scale(0.6D)).scale(push);
            e.push(to.x, 0.1D, to.z);
            e.hurtMarked = true;
        }
    }

    /** The one that ends up between tail and flank: the enemy itself, or else the nearest of the others. */
    @Nullable
    private LivingEntity between(double r) {
        if (dino.growth() < GROWN) return null;
        LivingEntity best = null;
        for (LivingEntity e : dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(r, 1.0D, r), e -> e != dino && e.isAlive()
                && e.getType() != dino.getType() && !e.isSpectator())) {
            if (!foe(e) || !inReach(e, 0.2D) || !behind(e, ARC) || e.getBbWidth() > GAP * dino.getScale() || e.isPassenger()
                    || e instanceof BaseDinoEntity o && o.bodyMass() > dino.bodyMass() * HOLDS) continue;
            if (e == enemy) return e;
            if (best == null || dino.distanceToSqr(e) < dino.distanceToSqr(best)) best = e;
        }
        return best;
    }

    /** The place between tail and flank, beside its left hip. */
    private Vec3 gap(LivingEntity e) {
        Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.getYRot());
        Vec3 left = new Vec3(ahead.z, 0.0D, -ahead.x);
        double w = dino.getBbWidth();
        return dino.position().add(left.scale(w * 0.5D + e.getBbWidth() * 0.5D + 0.05D)).subtract(ahead.scale(w * 0.45D));
    }

    private void press() {
        LivingEntity e = caught;
        if (e == null || !e.isAlive() || dino.distanceToSqr(e) > 36.0D) {
            shutFor = 0;
            caught = null;
            return;
        }
        Vec3 to = gap(e).subtract(e.position()).scale(0.45D);
        e.setDeltaMovement(Mth.clamp(to.x, -0.6D, 0.6D), Math.min(0.0D, e.getDeltaMovement().y), Mth.clamp(to.z, -0.6D, 0.6D));
        e.hurtMarked = true;
        if (e instanceof BaseDinoEntity held) held.hold(3);
        else e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 5, 5, false, false), dino);
        if (shutFor == PRESS_ONE || shutFor == PRESS_TWO) {
            e.invulnerableTime = 0;
            e.hurt(dino.damageSources().mobAttack(dino), (float) dino.getAttributeValue(Attributes.ATTACK_DAMAGE) * 0.4F);
            dino.playSound(SoundEvents.SHEEP_SHEAR, 1.2F, 0.5F);
        }
        if (shutFor > 0) return;
        caught = null;
        if (!e.isAlive()) return;
        wound(e, 240);
        e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, LIMP, 1), dino);
        if (e instanceof BaseDinoEntity hunter) hunter.expel(dino.position(), LIMP);
    }

    /** Both hang together while it pulls; then the point breaks and stays in the hunter. */
    private void tear() {
        BaseDinoEntity e = speared;
        if (e == null) return; // the tail swings free
        if (!e.isAlive() || dino.distanceToSqr(e) > 144.0D) {
            speared = null;
            return;
        }
        Vec3 back = Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(-1.0D);
        double far = NewDinos.honeBack(dino.speciesId()) * 1.2D * dino.getScale() + e.getBbWidth() * 0.4D;
        Vec3 to = dino.position().add(back.scale(far)).subtract(e.position()).scale(0.3D);
        e.setDeltaMovement(Mth.clamp(to.x, -0.3D, 0.3D), Math.min(0.0D, e.getDeltaMovement().y), Mth.clamp(to.z, -0.3D, 0.3D));
        e.hurtMarked = true;
        e.hold(3);
        if (wrench % 12 == 6) dino.playSound(SoundEvents.BONE_BLOCK_HIT, 0.9F, 0.6F);
        if (wrench > BREAK) return;
        speared = null;
        e.setDeltaMovement(back.x * 0.5D, 0.15D, back.z * 0.5D);
        dino.splinter().snap(e);
    }

    private void wound(LivingEntity e, int ticks) {
        if (e.isAlive() && BleedingEffect.canBleed(e)) {
            e.addEffect(new MobEffectInstance(BuiltInRegistries.MOB_EFFECT.wrapAsHolder(ModRegistries.BLEEDING.get()), ticks, 0), dino);
        }
    }

    /** A raptor that leaps on a grown animal of this kind comes down on the spikes of the shoulders: it bleeds, falls off and cannot pin it. */
    public static boolean spikes(LivingEntity prey, BaseDinoEntity raptor) {
        if (!(prey instanceof BaseDinoEntity owner) || !NewDinos.shears(owner.speciesId()) || owner.growth() < GROWN || owner.isHeld()) return false;
        raptor.hurt(owner.damageSources().thorns(owner), (float) owner.getAttributeValue(Attributes.ATTACK_DAMAGE) * 0.6F);
        if (raptor.isAlive() && BleedingEffect.canBleed(raptor)) {
            raptor.addEffect(new MobEffectInstance(BuiltInRegistries.MOB_EFFECT.wrapAsHolder(ModRegistries.BLEEDING.get()), 160, 0), owner);
        }
        Vec3 off = raptor.position().subtract(owner.position()).multiply(1.0D, 0.0D, 1.0D);
        off = (off.lengthSqr() < 1.0E-3D ? Vec3.directionFromRotation(0.0F, owner.getYRot() + 90.0F) : off.normalize()).scale(0.7D);
        raptor.setDeltaMovement(off.x, 0.3D, off.z);
        raptor.hasImpulse = true;
        owner.playSound(SoundEvents.THORNS_HIT, 1.0F, 0.7F);
        if (owner.getTarget() == null) owner.setTarget(raptor);
        return true;
    }

    /** Limps for ten seconds; a hunter of its size leaves it alone. */
    private void breakLeg(LivingEntity e) {
        if (dino.growth() < GROWN || e instanceof BaseDinoEntity o && o.bodyMass() > dino.bodyMass() * BREAKS) return;
        e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, LIMP, 1), dino);
        dino.playSound(SoundEvents.BONE_BLOCK_BREAK, 1.2F, 0.6F);
        if (e instanceof BaseDinoEntity hunter) hunter.expel(dino.position(), LIMP);
    }
}
