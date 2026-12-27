package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * The wall (Dreadnoughtus, NewDinos.bulwarks). When something hunts a player, a villager, a farm animal or a plant eater near a grown one, it bellows, which makes the
 * hunter hesitate, walks in between and stands across, its left flank to the hunter and the hunted behind it. Whoever still comes close is swept away with
 * the tail. A player who hurt it is on his own for a day.
 * Fact: the name means "fears nothing", because hardly anything could harm a healthy grown one, and the first chevrons of its tail end in broad paddles, an
 * anchor for strong muscles (Lacovara et al. 2014). That it stood up for others is a guess, after humpback whales that get between orcas and their prey.
 */
public class DinoBulwarkGoal extends Goal {
    /** How far away it notices a hunt, and how near the wall a hunter counts as facing it. */
    private static final double SEES = 24.0D, FACES = 15.0D;
    /** Length of the bulwark clip, the tick at which the left fore foot comes down in it, length of the tail stroke and the tick at which it lands. */
    private static final int WALL = 80, STAMP = 56, SWAT = 36, HIT = 16;
    private static final int GRUDGE = 24000;
    /** Blocks from its middle that the tail of a grown one sweeps. */
    private static final double SWEEP = 8.0D;

    private final BaseDinoEntity dino;
    private final Map<UUID, Integer> grudges = new HashMap<>();
    @Nullable
    private Mob hunter;
    @Nullable
    private LivingEntity ward;
    /** Ticks since it set out; since it took its place, -1 = still walking; since the tail stroke began, -1 = none. */
    private int ticks, wall, swat;
    private float side;
    private int restUntil;

    public DinoBulwarkGoal(BaseDinoEntity dino) {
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

    private boolean protects(LivingEntity e) {
        if (e == dino || !e.isAlive()) return false;
        if (e instanceof Player p) return !p.isCreative() && !p.isSpectator() && grudges.getOrDefault(p.getUUID(), 0) <= dino.tickCount;
        if (e instanceof BaseDinoEntity o) return !o.temperament().hunts() && (o.getType() == dino.getType() || o.bodyMass() < dino.bodyMass() * 0.5D);
        return e instanceof AbstractVillager || e instanceof Animal;
    }

    /** Is this one after somebody it stands up for, or after itself? */
    private boolean hunts(Mob m) {
        LivingEntity t = m.getTarget();
        if (t == null || m == dino || !m.isAlive() || m.getType() == dino.getType() || !(m instanceof BaseDinoEntity) && m.getMaxHealth() > 250.0F) return false; // no quarrel with bosses
        if (m instanceof TamableAnimal pet && pet.isTame()) return false;
        return t == dino || protects(t);
    }

    private List<Mob> hunters(double radius) {
        return dino.level().getEntitiesOfClass(Mob.class, dino.getBoundingBox().inflate(radius, 8.0D, radius), this::hunts);
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < restUntil || dino.getRandom().nextInt(reducedTickDelay(8)) != 0 || !able() || !dino.onGround() || dino.getTarget() != null) return false;
        hunter = null;
        ward = null;
        double best = Double.MAX_VALUE;
        for (Mob m : hunters(SEES)) {
            LivingEntity t = m.getTarget();
            if (t == null || t == dino || dino.distanceToSqr(t) > SEES * SEES) continue;
            if (m instanceof BaseDinoEntity o && o.dinoAction() == DinoAnimations.ACT_STALK && dino.distanceToSqr(o) > 144.0D && dino.getRandom().nextInt(5) != 0) continue; // a crouched one goes unnoticed most of the time
            double d = dino.distanceToSqr(t) * (t instanceof Player ? 0.5D : 1.0D);
            if (d < best) {
                best = d;
                hunter = m;
                ward = t;
            }
        }
        return hunter != null && !mateStands();
    }

    /** One wall is enough. */
    private boolean mateStands() {
        for (BaseDinoEntity o : DinoSenses.mates(dino, SEES)) if (o.dinoAction() == DinoAnimations.ACT_BULWARK || o.dinoAction() == DinoAnimations.ACT_SWAT) return true;
        return false;
    }

    @Override
    public void start() {
        ticks = 0;
        wall = swat = -1;
        dino.setEatingFrom(null);
        dino.callSound();
        for (Mob m : hunters(SEES)) startle(m, 50);
    }

    /** The bellow, and then the sight of forty tonnes across the way. */
    private static void startle(Mob m, int time) {
        if (m instanceof BaseDinoEntity o) o.awe(time);
        else m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, time, 2, false, false));
    }

    @Override
    public boolean canContinueToUse() {
        if (!able() || dino.getTarget() != null || ticks > 900) return false;
        return swat >= 0 || hunter != null;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_BULWARK || dino.dinoAction() == DinoAnimations.ACT_SWAT) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        restUntil = dino.tickCount + 60;
        hunter = null;
        ward = null;
    }

    @Override
    public void tick() {
        ticks++;
        if (swat >= 0) {
            swing();
            return;
        }
        if (hunter == null || !hunts(hunter) || dino.distanceToSqr(hunter) > (SEES + 6.0D) * (SEES + 6.0D)) hunter = nearest();
        if (hunter == null) return;
        if (ward == null || !ward.isAlive() || hunter.getTarget() != ward) ward = hunter.getTarget();
        if (ward == null) return;
        if (ticks % 10 == 1 && ward instanceof PathfinderMob w && w != dino && w.getType() != dino.getType()) shelter(w);
        if (wall < 0) approach();
        else stand();
    }

    @Nullable
    private Mob nearest() {
        Mob best = null;
        for (Mob m : hunters(FACES)) if (best == null || dino.distanceToSqr(m) < dino.distanceToSqr(best)) best = m;
        return best;
    }

    /** Half its width and a little room for the one behind it. */
    private double room() {
        return dino.getBbWidth() * 0.5D + 2.0D;
    }

    private void approach() {
        Vec3 to = hunter.position().subtract(ward.position()).multiply(1.0D, 0.0D, 1.0D);
        double gap = to.length();
        to = gap < 0.1D ? hunter.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D).normalize() : to.scale(1.0D / gap);
        Vec3 spot = ward.position().add(to.scale(Math.min(room(), Math.max(gap - 1.0D, 0.0D))));
        double left = spot.subtract(dino.position()).horizontalDistance();
        if (left < 2.5D || dino.distanceToSqr(hunter) < 49.0D || ticks > 200 && dino.distanceToSqr(hunter) < FACES * FACES) {
            dino.getNavigation().stop();
            wall = 0;
            return;
        }
        if (ticks % 5 == 1) dino.getNavigation().moveTo(spot.x, ward.getY(), spot.z, 1.7D);
        if (ticks > 300) hunter = null;
    }

    private void stand() {
        wall++;
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_BULWARK);
        side = yawAcross(hunter);
        turn(side, 6.0F);
        int t = wall % WALL;
        if (t == 12) dino.callSound();
        List<Mob> all = hunters(FACES);
        if (wall % 5 == 0) for (Mob m : all) if (wall < WALL || !stubborn(m)) startle(m, 12);
        if (t == STAMP) {
            dino.tread().stamp();
            for (Mob m : all) if (!stubborn(m)) drive(m);
        }
        if (wall > 24 && Math.abs(Mth.wrapDegrees(side - dino.getYRot())) < 25.0F) {
            for (Mob m : all) if (inSweep(m)) {
                swat = 0;
                return;
            }
        }
    }

    /** Too hungry or too big to be sent away by a stamp: it tries its luck after a while and meets the tail. */
    private boolean stubborn(Mob m) {
        return m instanceof BaseDinoEntity o && (o.starving() || o.bodyMass() > dino.bodyMass() * 0.3D);
    }

    /** The facing at which that one is on its left. */
    private float yawAcross(LivingEntity e) {
        Vec3 to = e.position().subtract(dino.position());
        return (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG);
    }

    private void turn(float yaw, float step) {
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, step));
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
    }

    private double sweep() {
        return SWEEP * dino.getAgeScale() * dino.getScale();
    }

    /** On the side of the hunters and within reach of the tail. */
    private boolean inSweep(LivingEntity e) {
        Vec3 to = e.position().subtract(dino.position());
        double a = side * Mth.DEG_TO_RAD;
        return to.horizontalDistance() - e.getBbWidth() * 0.5D < sweep() && Math.abs(to.y) < 4.0D && to.x * Math.cos(a) + to.z * Math.sin(a) > 0.0D;
    }

    /** It turns its hips into the stroke, so that the tail comes round to where the hunter stood. */
    private void swing() {
        swat++;
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_SWAT);
        turn(swat < 6 ? side - 10.0F : swat < 20 ? side + 50.0F : side, swat < 20 ? 6.0F : 4.0F);
        if (swat == HIT) hit();
        if (swat < SWAT) return;
        swat = -1;
        wall = 0;
        hunter = nearest();
    }

    private void hit() {
        dino.playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 2.0F, 0.4F);
        boolean any = false;
        float damage = (float) dino.getAttributeValue(Attributes.ATTACK_DAMAGE) * 0.6F;
        for (Mob m : hunters(sweep())) {
            if (!inSweep(m) || !m.hurt(dino.damageSources().mobAttack(dino), damage)) continue;
            any = true;
            double weight = Mth.clamp(dino.bodyMass() * 0.1D / Math.max(1.0D, DinoClampGoal.mass(m)), 0.1D, 1.0D) * (1.0D - m.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE) * 0.5D);
            Vec3 out = m.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D).normalize().scale(1.5D * weight);
            m.push(out.x, 0.55D * weight, out.z);
            m.hurtMarked = true;
            if (m.isAlive()) drive(m);
        }
        if (any) dino.playSound(SoundEvents.GOAT_RAM_IMPACT, 2.0F, 0.5F);
    }

    /** Gives up and leaves. Monsters forget soon, dinosaurs hunt elsewhere for a while. */
    private void drive(Mob m) {
        m.setTarget(null);
        if (m instanceof BaseDinoEntity o) {
            o.expel(dino.position(), 240);
            o.setHuntCooldown(1200);
        } else if (m instanceof PathfinderMob p) {
            Vec3 away = DefaultRandomPos.getPosAway(p, 16, 6, dino.position());
            if (away != null) p.getNavigation().moveTo(away.x, away.y, away.z, 1.2D);
        }
    }

    /** The hunted one runs behind the wall. */
    private void shelter(PathfinderMob w) {
        Vec3 from = dino.position().subtract(hunter.position()).multiply(1.0D, 0.0D, 1.0D);
        if (from.lengthSqr() < 0.01D) return;
        Vec3 lee = dino.position().add(from.normalize().scale(room() + w.getBbWidth() * 0.5D));
        w.getNavigation().moveTo(lee.x, lee.y, lee.z, 1.4D);
    }
}
