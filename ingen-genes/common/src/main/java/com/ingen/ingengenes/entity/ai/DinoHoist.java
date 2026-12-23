package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

/**
 * Light prey leaves the ground (Carcharodontosaurus, NewDinos.hoists): the jaws close on it, neck and back heave it up, it is
 * shaken from side to side and thrown away. By the reckoning of Henderson and Nicholls (2015) one adult could lift about 424 kg
 * in its jaws, two together about 850 kg. That it did so to living prey is a guess.
 * The prey rides on the hunter meanwhile, so both sides place it by the same clock (BaseDinoEntity.positionRider).
 */
public final class DinoHoist {
    /** What an adult of full size lifts alone and with its partner, in kg. */
    private static final double ALONE = 424.0D;
    private static final double TOGETHER = 850.0D;
    /** Moments of the clip in ticks. */
    private static final int BITE = 3;
    private static final int[] SHAKES = {17, 28, 39};
    private static final int THROW = 54;
    private static final int END = 59;
    private static final int PAUSE = 200;
    /** Middle of the jaws in the "hoist" clip, every 3 ticks: blocks ahead of the feet, above them and to the left (measured on the model). */
    private static final float[][] JAWS = {
            {4.05F, 1.44F, 0.00F}, {4.02F, 1.23F, 0.00F}, {4.35F, 2.12F, 0.00F}, {4.31F, 3.95F, 0.00F}, {3.92F, 4.89F, 0.00F}, {3.65F, 4.83F, -1.04F}, {3.88F, 4.88F, -0.43F},
            {3.58F, 4.81F, 1.17F}, {3.92F, 4.89F, 0.00F}, {3.58F, 4.81F, -1.17F}, {3.88F, 4.88F, 0.43F}, {3.65F, 4.83F, 1.04F}, {3.77F, 4.85F, -0.79F}, {3.77F, 4.85F, -0.79F},
            {3.65F, 4.83F, 1.04F}, {3.88F, 4.88F, 0.43F}, {3.97F, 4.49F, 0.81F}, {3.88F, 3.98F, 1.36F}, {3.85F, 2.71F, -1.58F}, {4.04F, 2.79F, -1.32F}, {4.33F, 3.00F, -0.63F}};

    private final BaseDinoEntity dino;
    /** Ticks since the pose began, on both sides; the clip starts after the blend. */
    private int age;
    private int readyAt;
    private boolean running;
    @Nullable
    private LivingEntity prey;
    @Nullable
    private BaseDinoEntity partner;

    public DinoHoist(BaseDinoEntity dino) {
        this.dino = dino;
    }

    public static boolean posed(BaseDinoEntity dino) {
        return dino.dinoAction() == DinoAnimations.ACT_HOIST || dino.dinoAction() == DinoAnimations.ACT_HAUL;
    }

    /** Busy with a lift, its own or that of its partner. */
    public boolean active() {
        return running;
    }

    private boolean fit(BaseDinoEntity d) {
        return NewDinos.hoists(d.speciesId()) && d.growth() >= 0.8F && d.isAlive() && !d.isDinoSleeping() && !d.isInWater() && !d.isHeld() && !d.isPassenger() && !d.isVehicle();
    }

    private static double strength(BaseDinoEntity d) {
        double k = d.getAgeScale() * d.getScale();
        return k * k; // muscle grows with its cross-section
    }

    /** Instead of a bite: true if it takes this one off the ground. */
    public boolean begin(LivingEntity target) {
        if (running || dino.tickCount < readyAt || !fit(dino) || !dino.onGround()) return false;
        if (target.isPassenger() || target.isVehicle() || target.getMaxHealth() > 200.0F || target.getBbWidth() > 2.4F || !dino.inFront(target.position(), 50.0F)) return false;
        double mass = DinoClampGoal.mass(target), k = strength(dino);
        BaseDinoEntity mate = null;
        if (mass > ALONE * k) {
            if (mass > TOGETHER * k) return false;
            mate = helper(target);
            if (mate == null) return false;
        }
        Vec3 high = dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(3.9D * size())).add(0.0D, 3.0D * size(), 0.0D);
        double r = target.getBbWidth() * 0.5D;
        if (!dino.level().noCollision(dino, new AABB(high.x - r, high.y, high.z - r, high.x + r, high.y + 2.6D * size(), high.z + r))) return false; // no room under the trees
        prey = target;
        partner = mate;
        start(DinoAnimations.ACT_HOIST);
        if (mate != null) mate.hoist().assist(target);
        return true;
    }

    @Nullable
    private BaseDinoEntity helper(LivingEntity target) {
        for (BaseDinoEntity m : DinoSenses.mates(dino, 16.0D)) {
            if (m.getTarget() == target && fit(m) && !m.hoist().active() && m.onGround() && m.distanceTo(target) < 7.5D * size()) return m;
        }
        return null;
    }

    private void assist(LivingEntity target) {
        prey = target;
        partner = null;
        start(DinoAnimations.ACT_HAUL);
    }

    private void start(int action) {
        running = true;
        age = 0;
        dino.getNavigation().stop();
        dino.setAggressive(false);
        dino.setDinoAction(action);
    }

    /** Every tick on both sides. */
    public void tick() {
        age = posed(dino) ? age + 1 : 0;
        if (dino.level().isClientSide) return;
        if (!running) {
            if (dino.isVehicle()) dino.ejectPassengers(); // the world was closed in the middle of it
            if (posed(dino)) dino.setDinoAction(DinoAnimations.ACT_NONE);
            return;
        }
        boolean lifts = dino.dinoAction() == DinoAnimations.ACT_HOIST;
        if (!dino.isAlive() || dino.isHeld() || dino.isInWater() || !posed(dino) || prey == null || prey.isRemoved() || prey instanceof Player p && (p.isCreative() || p.isSpectator())) {
            finish(20);
            return;
        }
        dino.getNavigation().stop();
        dino.setDeltaMovement(0.0D, Math.min(0.0D, dino.getDeltaMovement().y), 0.0D);
        int t = age - DinoAnimations.BLEND;
        if (t < BITE) {
            face(prey.position(), 12.0F);
            if (lifts && prey instanceof BaseDinoEntity down) down.hold(3);
        } else if (!lifts) { // keeps to its side of the prey until the other lets go
            if (t < THROW && !prey.isPassenger()) finish(40);
        } else if (t == BITE) {
            if (!prey.isAlive() || dino.distanceTo(prey) > 5.5D * size() + prey.getBbWidth() * 0.5D || !prey.startRiding(dino, true)) {
                finish(30); // it got away
                return;
            }
            dino.playSound(SoundEvents.EVOKER_FANGS_ATTACK, 1.0F, 0.6F);
            wound(0.5F);
        } else if (t < THROW && prey.getVehicle() != dino) {
            finish(40); // it slipped out
            return;
        }
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        if (lifts && t > BITE && t < THROW) {
            for (int s : SHAKES) if (s == t) {
                dino.playSound(SoundEvents.FOX_BITE, 1.0F, 0.5F);
                wound(0.25F);
            }
            if (!prey.isAlive()) { // dead in the jaws: it drops it and eats
                finish(PAUSE);
                return;
            }
        }
        if (lifts && t == THROW) fling();
        if (t >= END) finish(PAUSE);
    }

    private void wound(float part) {
        if (prey instanceof BaseDinoEntity down) down.hold(8);
        prey.hurt(dino.damageSources().mobAttack(dino), (float) dino.getAttributeValue(Attributes.ATTACK_DAMAGE) * part);
    }

    private void fling() {
        LivingEntity thrown = prey;
        Vec3 at = thrown.position(), ahead = Vec3.directionFromRotation(0.0F, dino.getYRot()), left = Vec3.directionFromRotation(0.0F, dino.getYRot() - 90.0F);
        double k = Mth.clamp(1.15D - DinoClampGoal.mass(thrown) / 900.0D, 0.35D, 1.1D);
        wound(0.4F);
        thrown.stopRiding();
        thrown.teleportTo(at.x, at.y, at.z);
        thrown.setDeltaMovement(ahead.scale(0.75D).add(left.scale(-0.8D)).scale(k).add(0.0D, 0.25D + 0.2D * k, 0.0D));
        thrown.hasImpulse = true;
        thrown.hurtMarked = true;
        if (thrown instanceof BaseDinoEntity down) down.hold(25);
        dino.playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 1.2F, 0.5F);
    }

    private void finish(int pause) {
        running = false;
        readyAt = dino.tickCount + pause;
        if (dino.isVehicle()) {
            LivingEntity e = prey;
            Vec3 at = e == null ? null : e.position();
            dino.ejectPassengers();
            if (at != null && !e.isRemoved()) e.teleportTo(at.x, at.y, at.z); // falls from where the jaws were
        }
        if (posed(dino)) dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (partner != null && partner.hoist().active() && partner.hoist().age < THROW) partner.hoist().finish(pause);
        prey = null;
        partner = null;
    }

    private void face(Vec3 to, float step) {
        float yaw = (float) (Mth.atan2(to.z - dino.getZ(), to.x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, step));
    }

    private double size() {
        return dino.getAgeScale() * dino.getScale();
    }

    /** Where the jaws are now. */
    public Vec3 jaws() {
        float t = Mth.clamp(age - DinoAnimations.BLEND, 0, 59) / 3.0F;
        int i = (int) t;
        float f = t - i;
        float[] a = JAWS[i], b = JAWS[i + 1];
        double k = size();
        Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.yBodyRot), left = Vec3.directionFromRotation(0.0F, dino.yBodyRot - 90.0F);
        return dino.position().add(ahead.scale(Mth.lerp(f, a[0], b[0]) * k)).add(left.scale(Mth.lerp(f, a[2], b[2]) * k)).add(0.0D, Mth.lerp(f, a[1], b[1]) * k, 0.0D);
    }
}
