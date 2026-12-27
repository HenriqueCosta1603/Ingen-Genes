package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.monster.Blaze;
import net.minecraft.world.entity.monster.Ghast;
import net.minecraft.world.entity.monster.RangedAttackMob;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.entity.projectile.AbstractHurtingProjectile;
import net.minecraft.world.entity.projectile.LargeFireball;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.entity.projectile.ProjectileDeflection;
import net.minecraft.world.entity.projectile.windcharge.AbstractWindCharge;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.ProjectileWeaponItem;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * The living shield (Diabloceratops, NewDinos.parries). When something shoots at a player, a villager, a farm animal, one of its herd or itself, a grown one steps into the
 * line of fire, puts its chin on its chest, so that the frill stands upright, and walks at the one who shoots, no faster than the one behind it can follow. Arrows,
 * tridents and fireballs that come at it from the front it throws back with a jerk of the head ("parry"), and an archer that lets it come close is tossed by the horns.
 * After a parry the head needs a moment, so two archers get through, and its flanks and back are open. A player who shoots at its face gets his arrow back; one who
 * hurt it is on his own for a day.
 * That the frill was a shield is an old idea about horned dinosaurs; bones show wounds from the horns of their own kind (Farke et al. 2009). The parry is a guess.
 */
public class DinoParryGoal extends Goal {
    /** How far away it notices an archer, and a ghast, which shoots from farther off. */
    private static final double SEES = 24.0D, GHAST = 44.0D;
    /** Length of the parry clip, the tick at which the frill meets the shot in it, and how long the head needs after that, all in ticks. */
    private static final int PARRY = 16, MEET = 4, RECOVER = 14;
    private static final int GRUDGE = 24000;
    /** Blocks around its head within which the frill and the spikes meet a shot. */
    private static final double REACH = 2.6D;
    /** The same for a fireball, which is a block wide and comes from above. */
    private static final double REACH_FIRE = 3.8D;

    /** For the game, when the shot has been thrown back already. */
    public static final ProjectileDeflection DONE = (shot, by, random) -> { };

    /** Back to whoever sent it, a little slower and not quite as well aimed. */
    private static final ProjectileDeflection BACK = (shot, by, random) -> {
        double speed = Math.max(1.0D, shot.getDeltaMovement().length() * 0.9D);
        Entity sender = shot.getOwner();
        Vec3 way = sender == null ? shot.getDeltaMovement().scale(-1.0D) : sender.getBoundingBox().getCenter().subtract(shot.position());
        double far = way.length();
        if (sender != null) way = way.add(new Vec3(sender.getX() - sender.xo, 0.0D, sender.getZ() - sender.zo).scale(far / speed)); // where it is going to be
        if (far < 0.01D) way = by.getLookAngle();
        else way = way.normalize();
        if (shot instanceof AbstractArrow) way = way.add(0.0D, Math.min(0.4D, 0.026D * far / (speed * speed)), 0.0D); // arrows drop on the way
        double off = 0.02D;
        shot.setDeltaMovement(way.add(random.triangle(0.0D, off), random.triangle(0.0D, off), random.triangle(0.0D, off)).normalize().scale(speed));
        Vec3 v = shot.getDeltaMovement();
        shot.setYRot((float) (Mth.atan2(v.x, v.z) * Mth.RAD_TO_DEG));
        shot.setXRot((float) (Mth.atan2(v.y, v.horizontalDistance()) * Mth.RAD_TO_DEG));
        shot.yRotO = shot.getYRot();
        shot.xRotO = shot.getXRot();
        shot.hasImpulse = true;
        shot.hurtMarked = true;
    };

    private final BaseDinoEntity dino;
    private final Map<UUID, Integer> grudges = new HashMap<>();
    @Nullable
    private Mob shooter;
    @Nullable
    private LivingEntity ward;
    @Nullable
    private Projectile coming;
    /** A ghast's own fireball on its way back to it. */
    @Nullable
    private LargeFireball returned;
    /** Ticks since it set out, and since the parry began, -1 = none. */
    private int ticks, parry = -1;
    private boolean placed, toss;
    private int readyAt, restUntil;

    public DinoParryGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    /** A player hurt it: it does not stand up for that one for a day. */
    public void grudge(Player player) {
        grudges.put(player.getUUID(), dino.tickCount + GRUDGE);
        if (ward == player) ward = null;
    }

    private boolean able() {
        return dino.isAlive() && dino.growth() >= 0.8F && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && dino.expelledTicks() <= 0;
    }

    private static boolean catches(Projectile shot) {
        return shot instanceof AbstractArrow || shot instanceof AbstractHurtingProjectile && !(shot instanceof AbstractWindCharge);
    }

    /** Called when a shot is about to hit it: the frill takes it and throws it back, or not. */
    public boolean meets(Projectile shot) {
        if (parry >= 0 && dino.tickCount > readyAt) parry = -1; // something else kept it from finishing
        if (!catches(shot) || !able() || parry < 0 && dino.tickCount < readyAt || parry > MEET + 3 || !ahead(shot.getDeltaMovement().scale(-1.0D), 55.0F)) return false;
        if (parry < 0) {
            begin(false);
            parry = MEET - 1;
        }
        coming = null;
        ring(shot.position());
        throwBack(shot);
        return true;
    }

    /** It is its shot now: nobody is hurt by his own. */
    private void throwBack(Projectile shot) {
        if (shot instanceof LargeFireball ball && shot.getOwner() instanceof Ghast) returned = ball;
        shot.deflect(BACK, dino, dino, false);
    }

    /** The game lets only fireballs struck by players harm a ghast, which fire does not hurt; one from the frill does it too. */
    private void follow() {
        if (returned == null || !returned.isRemoved()) return;
        for (Ghast g : returned.level().getEntitiesOfClass(Ghast.class, returned.getBoundingBox().inflate(1.5D))) g.hurt(dino.damageSources().mobAttack(dino), 1000.0F);
        returned = null;
    }

    private boolean ahead(Vec3 to, float arc) {
        return Math.abs(Mth.wrapDegrees((float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F - dino.getYRot())) < arc;
    }

    private void begin(boolean horns) {
        parry = 0;
        toss = horns;
        readyAt = dino.tickCount + PARRY + RECOVER;
    }

    private void ring(Vec3 at) {
        dino.playSound(SoundEvents.SHIELD_BLOCK, 1.4F, 0.7F + dino.getRandom().nextFloat() * 0.2F);
        if (dino.level() instanceof ServerLevel level) level.sendParticles(ParticleTypes.CRIT, at.x, at.y, at.z, 10, 0.2D, 0.2D, 0.2D, 0.25D);
    }

    private boolean protects(LivingEntity e) {
        if (e == dino) return true;
        if (!e.isAlive()) return false;
        if (e instanceof Player p) return !p.isCreative() && !p.isSpectator() && grudges.getOrDefault(p.getUUID(), 0) <= dino.tickCount;
        if (e instanceof BaseDinoEntity o) return !o.temperament().hunts() && (o.getType() == dino.getType() || o.bodyMass() < dino.bodyMass());
        return e instanceof AbstractVillager || e instanceof Animal;
    }

    /** One that shoots things the frill can stop, at somebody it stands up for. */
    private boolean shoots(Mob m) {
        LivingEntity t = m.getTarget();
        if (t == null || !m.isAlive() || m.getMaxHealth() > 250.0F || m instanceof BaseDinoEntity) return false; // no quarrel with bosses
        boolean armed = m instanceof Ghast || m instanceof Blaze || m instanceof RangedAttackMob && m.isHolding(s -> s.getItem() instanceof ProjectileWeaponItem || s.is(Items.TRIDENT));
        return armed && protects(t);
    }

    private static double sees(Mob m) {
        return m instanceof Ghast ? GHAST : SEES;
    }

    @Nullable
    private Mob nearest() {
        Mob best = null;
        for (Mob m : dino.level().getEntitiesOfClass(Mob.class, dino.getBoundingBox().inflate(GHAST, 24.0D, GHAST), this::shoots)) {
            if (dino.distanceTo(m) > sees(m) || dino.distanceToSqr(m.getTarget()) > SEES * SEES) continue;
            if (best == null || dino.distanceToSqr(m) < dino.distanceToSqr(best)) best = m;
        }
        return best;
    }

    @Override
    public boolean canUse() {
        if (parry >= 0 && dino.tickCount > readyAt) parry = -1;
        if (parry >= 0) return able(); // a shot has just met the frill
        if (dino.tickCount < restUntil || dino.getRandom().nextInt(reducedTickDelay(6)) != 0 || !able() || !dino.onGround()) return false;
        shooter = nearest();
        if (shooter == null) return false;
        ward = shooter.getTarget();
        return ward == dino || !mateStands();
    }

    /** One shield is enough for the same archer. */
    private boolean mateStands() {
        for (BaseDinoEntity o : DinoSenses.mates(dino, SEES)) if (o.dinoAction() == DinoAnimations.ACT_SHIELD || o.dinoAction() == DinoAnimations.ACT_PARRY) return true;
        return false;
    }

    @Override
    public void start() {
        ticks = 0;
        placed = false;
        coming = null;
        dino.setEatingFrom(null);
        if (parry < 0) dino.callSound();
    }

    @Override
    public boolean canContinueToUse() {
        return able() && ticks < 1200 && (parry >= 0 || shooter != null);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_SHIELD || dino.dinoAction() == DinoAnimations.ACT_PARRY) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        restUntil = dino.tickCount + 20;
        parry = -1;
        shooter = null;
        ward = null;
        coming = null;
        returned = null;
    }

    @Override
    public void tick() {
        ticks++;
        follow();
        if (parry >= 0) {
            swing();
            return;
        }
        if (shooter == null || !shoots(shooter) || dino.distanceTo(shooter) > sees(shooter) + 8.0D) shooter = nearest();
        if (shooter == null) return;
        ward = shooter.getTarget();
        watch();
        if (parry >= 0) return;
        if (placed) advance();
        else approach();
    }

    /** Half its length and a little room for the one behind it; closer when the shots come from above. */
    private double room() {
        return dino.getBbWidth() * 0.5D + (high() ? 0.9D : 2.0D);
    }

    /** Up in the air, where it cannot go: it stays with the one behind it. */
    private boolean high() {
        return shooter instanceof Ghast || shooter instanceof Blaze && shooter.getY() > dino.getY() + 3.0D;
    }

    private static double reach(Projectile shot) {
        return shot instanceof AbstractHurtingProjectile ? REACH_FIRE : REACH;
    }

    /** Runs into the line of fire. */
    private void approach() {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        Vec3 to = shooter.position().subtract(ward.position()).multiply(1.0D, 0.0D, 1.0D);
        double gap = to.length();
        if (ward == dino || gap < room() + 2.0D || shields()) {
            dino.getNavigation().stop();
            placed = true;
            return;
        }
        Vec3 spot = ward.position().add(to.scale(room() / gap));
        double left = spot.subtract(dino.position()).horizontalDistance();
        if (left < 2.0D) placed = true;
        else if (ticks % 5 == 1 && !dino.getNavigation().moveTo(spot.x, ward.getY(), spot.z, 1.7D) && left < 6.0D) placed = true;
    }

    /** Does it stand between the two, close to the line? */
    private boolean shields() {
        Vec3 line = shooter.position().subtract(ward.position()).multiply(1.0D, 0.0D, 1.0D), at = dino.position().subtract(ward.position()).multiply(1.0D, 0.0D, 1.0D);
        double t = at.dot(line) / Math.max(0.01D, line.lengthSqr());
        return t > 0.02D && t < 1.0D && at.subtract(line.scale(t)).length() < 1.3D;
    }

    /** Frill up, step by step towards the archer; waits for the one behind it. */
    private void advance() {
        dino.setDinoAction(DinoAnimations.ACT_SHIELD);
        turn(shooter.position(), 9.0F);
        double left = dino.distanceTo(shooter) - dino.getBbWidth() * 0.5D;
        if (left < 2.4D && Math.abs(shooter.getY() - dino.getY()) < 2.5D) {
            dino.getNavigation().stop();
            if (dino.tickCount >= readyAt - RECOVER) {
                begin(true);
                swing();
            }
            return;
        }
        boolean follows = ward == dino || dino.distanceToSqr(ward) < 36.0D;
        if (!follows || high() && (ward == dino || shields())) dino.getNavigation().stop();
        else if (ticks % 5 == 1) { // along the line of fire, its face to the archer all the way
            Vec3 line = shooter.position().subtract(ward.position()).multiply(1.0D, 0.0D, 1.0D);
            double gap = Math.max(1.0D, line.length()), t = dino.position().subtract(ward.position()).dot(line) / (gap * gap);
            Vec3 spot = ward == dino ? shooter.position() : ward.position().add(line.scale(high() ? room() / gap : Mth.clamp(t + 3.0D / gap, Math.min(0.6D, room() / gap), 1.0D)));
            if (ward != dino && dino.position().subtract(ward.position()).subtract(line.scale(t)).horizontalDistance() > 5.0D) placed = false;
            else dino.getNavigation().moveTo(spot.x, ward == dino ? shooter.getY() : ward.getY(), spot.z, ward == dino || shields() ? 0.9D : 1.3D);
        }
    }

    private void turn(Vec3 at, float step) {
        Vec3 to = at.subtract(dino.position());
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F, step));
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
    }

    /** The middle of the frill. */
    private Vec3 frill() {
        double size = dino.getAgeScale() * dino.getScale();
        return dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(1.7D * size)).add(0.0D, 1.5D * size, 0.0D);
    }

    /** Looks out for a shot that will pass within reach of the frill, and starts the jerk so that the two meet. */
    private void watch() {
        if (dino.tickCount < readyAt) return;
        Vec3 frill = frill();
        for (Projectile p : dino.level().getEntitiesOfClass(Projectile.class, dino.getBoundingBox().inflate(12.0D), DinoParryGoal::catches)) {
            Vec3 v = p.getDeltaMovement();
            if (v.lengthSqr() < 0.04D || !(p.getOwner() instanceof Mob m) || !shoots(m) || !ahead(v.scale(-1.0D), 60.0F)) continue;
            double t = frill.subtract(p.position()).dot(v) / v.lengthSqr();
            if (t < 0.0D || t > MEET + 1.5D || p.position().add(v.scale(t)).distanceTo(frill) > reach(p)) continue;
            coming = p;
            begin(false);
            swing();
            return;
        }
    }

    private void swing() {
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_PARRY);
        if (shooter != null) turn(shooter.position(), 6.0F);
        if (coming != null && coming.isAlive()) {
            Vec3 v = coming.getDeltaMovement();
            if (coming.position().add(v.scale(0.5D)).distanceTo(frill()) < reach(coming) || frill().subtract(coming.position()).dot(v) < v.lengthSqr()) {
                ring(coming.position());
                throwBack(coming);
                coming = null;
            }
        }
        if (toss && parry == MEET && shooter != null && dino.distanceTo(shooter) - dino.getBbWidth() * 0.5D < 3.2D) {
            shooter.hurt(dino.damageSources().mobAttack(dino), (float) dino.getAttributeValue(Attributes.ATTACK_DAMAGE));
            Vec3 out = Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(0.9D);
            shooter.push(out.x, 0.5D, out.z);
            shooter.hurtMarked = true;
            dino.playSound(SoundEvents.GOAT_RAM_IMPACT, 1.5F, 0.7F);
        }
        if (++parry >= PARRY) {
            parry = -1;
            coming = null;
        }
    }
}
