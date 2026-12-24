package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.effect.BleedingEffect;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.registry.ModRegistries;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * The stand of an animal with one giant spine on each shoulder (Gigantspinosaurus). The spines sweep out over the flanks,
 * so it does not face its enemy: it puts itself between the enemy and its young, turns its side to it and drives the
 * whole shoulder into whoever comes within reach. The young ones stand behind its far side. Bites at the flank meet the
 * spines (BaseDinoEntity#biterOnSpines), whoever gets behind it meets the tail; the head is the weak place.
 * That the spines guarded the flanks is the usual reading of the fossil; the young behind them are a guess.
 */
public class DinoFlankGoal extends Goal {
    private static final double SEES = 24.0D;
    /** Degrees per tick: somebody who runs gets round to the head. */
    private static final float TURN = 4.5F;
    /** Within so many degrees of straight out from its side the spine finds its mark; the tail serves the same angle behind. */
    private static final float ARC = 45.0F;
    private static final int SHOVE_HIT = 6;
    private static final int GIVE_UP = 80;

    private final BaseDinoEntity dino;
    @Nullable
    private LivingEntity enemy;
    @Nullable
    private BaseDinoEntity shield;
    private boolean right;
    private boolean posted;
    private boolean tail;
    private int hitIn;
    private int cooldown;
    private int recover;
    private int idle;
    private int ticks;

    public DinoFlankGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean able() {
        return !dino.isHeld() && !dino.isPassenger() && !dino.isLeashed() && !dino.isInWater();
    }

    private static boolean worth(@Nullable LivingEntity e) {
        return e != null && e.isAlive() && !(e instanceof Player p && (p.isCreative() || p.isSpectator()))
                && !(e instanceof BaseDinoEntity o && o.expelledTicks() > 0);
    }

    private boolean ours(@Nullable LivingEntity e) {
        return e != null && e.getType() == dino.getType() && dino.distanceToSqr(e) < 900.0D;
    }

    /** Its own enemy, one that hunts its herd, or a hungry hunter that comes close. */
    @Nullable
    private LivingEntity danger() {
        if (worth(dino.getTarget())) return dino.getTarget();
        BaseDinoEntity best = null;
        double near = 10.0D + dino.getBbWidth();
        for (BaseDinoEntity o : DinoSenses.predators(dino, SEES)) {
            if (!worth(o) || !ours(o.getTarget()) && (!o.hungry() || o.huntCooldown() > 0 || dino.isDinoSleeping() || dino.distanceToSqr(o) > near * near)) continue;
            if (!dino.getSensing().hasLineOfSight(o)) continue;
            if (best == null || dino.distanceToSqr(o) < dino.distanceToSqr(best)) best = o;
        }
        return best;
    }

    private boolean young() {
        return dino.growth() < 0.5F;
    }

    /** The grown one whose far side a young one runs to. */
    @Nullable
    private BaseDinoEntity shield() {
        BaseDinoEntity best = null;
        for (BaseDinoEntity m : DinoSenses.mates(dino, 16.0D)) {
            if (m.flankFoe() != null && (best == null || dino.distanceToSqr(m) < dino.distanceToSqr(best))) best = m;
        }
        return best;
    }

    @Override
    public boolean canUse() {
        if (!able()) return false;
        if (young()) {
            if (dino.getRandom().nextInt(reducedTickDelay(6)) != 0) return false;
            shield = shield();
            return shield != null;
        }
        if (!worth(dino.getTarget()) && dino.getRandom().nextInt(reducedTickDelay(8)) != 0) return false;
        enemy = danger();
        return enemy != null;
    }

    @Override
    public boolean canContinueToUse() {
        if (!able()) return false;
        if (young()) return shield != null && shield.isAlive() && shield.flankFoe() != null;
        return worth(enemy) && idle < GIVE_UP && (dino.getTarget() == null || dino.getTarget() == enemy);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        ticks = 0;
        idle = 0;
        hitIn = 0;
        cooldown = 8;
        recover = 0;
        posted = false;
        dino.setDinoSleeping(false);
        dino.setEatingFrom(null);
        dino.setAggressive(false); // stands: no running clip
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (young() || enemy == null) return;
        dino.setFlankFoe(enemy);
        dino.callSound();
        for (BaseDinoEntity m : DinoSenses.mates(dino, 20.0D)) m.setDinoSleeping(false);
    }

    @Override
    public void stop() {
        if (dino.flanking()) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        dino.setFlankFoe(null);
        if (enemy != null && dino.getTarget() == enemy) dino.setTarget(null); // it only defends itself
        enemy = null;
        shield = null;
    }

    @Override
    public void tick() {
        ticks++;
        if (young()) {
            shelter();
            return;
        }
        if (enemy == null) return;
        double distance = dino.distanceTo(enemy);
        boolean hunts = !(enemy instanceof Mob m) || ours(m.getTarget());
        idle = distance > SEES || !hunts && distance > 9.0D ? idle + 1 : 0;
        if (cooldown > 0) cooldown--;
        if (hitIn > 0) {
            dino.getNavigation().stop();
            if (--hitIn == 0) strike();
            return;
        }
        if (recover > 0) {
            recover--;
            return;
        }
        boolean close = distance < reach(enemy) + 1.5D;
        Vec3 post = close ? null : post();
        if (post != null) {
            double off = dino.position().subtract(post).horizontalDistanceSqr();
            if (off > (posted ? 9.0D : 1.0D)) {
                posted = false;
                if (dino.flanking()) dino.setDinoAction(DinoAnimations.ACT_NONE);
                if (ticks % 5 == 1) dino.getNavigation().moveTo(post.x, post.y, post.z, DinoSpecies.STROLL_MULT * 2.6D);
                return;
            }
        }
        posted = true;
        dino.getNavigation().stop();
        // the side that is nearer turns towards the enemy; it changes sides only when the other one is much nearer
        float bearing = bearing(enemy);
        if (!dino.flanking()) right = bearing >= 0.0F;
        else if (Math.abs(bearing) < 150.0F && (right ? bearing < -30.0F : bearing > 30.0F)) right = !right;
        float off = Mth.wrapDegrees(bearing - (right ? 90.0F : -90.0F));
        dino.setYRot(dino.getYRot() + Mth.clamp(off, -TURN, TURN));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        dino.setDinoAction(right ? DinoAnimations.ACT_FLANK : DinoAnimations.ACT_FLANKB);
        if (cooldown > 0) return;
        bearing = bearing(enemy);
        if (Math.abs(bearing) > 180.0F - ARC && distance < tailReach(enemy)) {
            NewDinos.NewDino d = NewDinos.get(dino.speciesId());
            begin(true, d == null ? 7 : d.strikeTick, DinoAnimations.ATTACK);
        } else if (Math.abs(Mth.wrapDegrees(bearing - (right ? 90.0F : -90.0F))) < ARC && distance < reach(enemy) + 0.6D) {
            begin(false, SHOVE_HIT, right ? DinoAnimations.SHOVE : DinoAnimations.SHOVEB);
        }
    }

    private void begin(boolean withTail, int hit, String clip) {
        tail = withTail;
        hitIn = hit;
        cooldown = hit + 24;
        recover = 12;
        dino.triggerAnim(DinoAnimations.ACTION, clip);
    }

    /** Where somebody stands, in degrees from straight ahead; to the right is positive. */
    private float bearing(LivingEntity e) {
        float yaw = (float) (Mth.atan2(e.getZ() - dino.getZ(), e.getX() - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        return Mth.wrapDegrees(yaw - dino.getYRot());
    }

    /** From the middle of the body to the middle of somebody whom the spine just reaches. */
    private double reach(LivingEntity e) {
        return dino.getBbWidth() * 1.05D + e.getBbWidth() * 0.5D;
    }

    private double tailReach(LivingEntity e) {
        return dino.getBbWidth() * 1.45D + e.getBbWidth() * 0.5D;
    }

    /** Between the enemy and the nearest young one, up to three grown ones in a row; null if there is none to guard. */
    @Nullable
    private Vec3 post() {
        BaseDinoEntity ward = null;
        int slot = 0, wall = 1;
        for (BaseDinoEntity m : DinoSenses.mates(dino, 16.0D)) {
            if (m.flankFoe() != null) {
                wall++;
                if (m.getId() < dino.getId()) slot++;
            }
            if (m.growth() < 0.5F && (ward == null || dino.distanceToSqr(m) < dino.distanceToSqr(ward))) ward = m;
        }
        if (ward == null || enemy == null) return null;
        Vec3 to = enemy.position().subtract(ward.position()).multiply(1.0D, 0.0D, 1.0D);
        double gap = dino.getBbWidth() * 0.5D + ward.getBbWidth() * 0.5D + 0.6D;
        if (to.lengthSqr() < 1.0D || slot > 2) return null;
        Vec3 dir = to.normalize();
        double along = (slot - (Math.min(wall, 3) - 1) * 0.5D) * dino.getBbWidth() * 2.2D; // nose to tail: a wall of flanks
        return ward.position().add(dir.scale(Math.min(gap, to.length() * 0.6D))).add(-dir.z * along, 0.0D, dir.x * along);
    }

    /** A young one keeps the big body between itself and the enemy. */
    private void shelter() {
        LivingEntity foe = shield == null ? null : shield.flankFoe();
        if (foe == null) return;
        Vec3 away = shield.position().subtract(foe.position()).multiply(1.0D, 0.0D, 1.0D).normalize();
        Vec3 across = new Vec3(-away.z, 0.0D, away.x).scale((dino.getId() % 3 - 1) * 0.8D); // several stand side by side
        Vec3 to = shield.position().add(away.scale(shield.getBbWidth() * 0.5D + dino.getBbWidth() * 0.5D + 0.4D)).add(across);
        double off = dino.position().subtract(to).horizontalDistanceSqr();
        if (off < 0.4D) {
            dino.getNavigation().stop();
            dino.getLookControl().setLookAt(foe, 20.0F, 20.0F);
        } else if (off < 3.0D) {
            dino.getNavigation().stop();
            dino.getMoveControl().setWantedPosition(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 2.0D);
        } else if (ticks % 5 == 1) dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 3.0D);
    }

    private boolean foe(LivingEntity e) {
        return e == enemy || e instanceof Mob m && worth(e) && m.getTarget() != null && m.getTarget().getType() == dino.getType();
    }

    /** Everybody hostile on that side is hit, not only the first one. */
    private void strike() {
        dino.swing(InteractionHand.MAIN_HAND);
        Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.getYRot());
        Vec3 out = tail ? ahead.scale(-1.0D) : new Vec3(-ahead.z, 0.0D, ahead.x).scale(right ? 1.0D : -1.0D);
        if (!tail) dino.push(out.x * 0.35D, 0.0D, out.z * 0.35D); // the whole weight goes with it
        boolean hit = false;
        double r = dino.getBbWidth() * 3.0D;
        for (LivingEntity e : dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(r, 1.0D, r),
                e -> e != dino && e.isAlive() && e.getType() != dino.getType() && !e.isSpectator())) {
            if (!foe(e) || dino.distanceTo(e) > (tail ? tailReach(e) : reach(e)) + 0.9D) continue;
            float off = tail ? Mth.wrapDegrees(bearing(e) - 180.0F) : Mth.wrapDegrees(bearing(e) - (right ? 90.0F : -90.0F));
            if (Math.abs(off) > ARC + 20.0F || !dino.doHurtTarget(e)) continue;
            hit = true;
            if (e.isAlive() && BleedingEffect.canBleed(e)) {
                e.addEffect(new MobEffectInstance(BuiltInRegistries.MOB_EFFECT.wrapAsHolder(ModRegistries.BLEEDING.get()), tail ? 120 : 200, tail ? 0 : 1), dino);
            }
            double push = (tail ? 0.8D : 1.3D) * (1.0D - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE));
            if (e instanceof BaseDinoEntity o) push *= Mth.clamp(dino.bodyMass() / Math.max(1.0D, o.bodyMass()), 0.0D, 1.2D);
            e.push(out.x * push, 0.15D, out.z * push);
            e.hurtMarked = true;
        }
        dino.playSound(hit ? SoundEvents.GOAT_RAM_IMPACT : SoundEvents.PLAYER_ATTACK_SWEEP, 1.0F, 0.6F);
    }
}
