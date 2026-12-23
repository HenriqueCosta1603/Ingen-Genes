package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * The bite of an animal with a parrot beak and no horns (Protoceratops). The "fighting dinosaurs" of Mongolia died like
 * this: a Velociraptor on its side, its arm in the closed beak of a Protoceratops, its claw at the other's neck. It
 * stands with the frill up, snaps at whoever comes near and does not let go of an enemy of up to twice its own weight.
 * The one it holds cannot leave but keeps scratching; every blow that the holder takes may make it open its beak.
 */
public class DinoClampGoal extends Goal {
    private static final float TURN = 9.0F;
    private static final double GIVE_UP = 12.0D;
    /** It goes to meet its enemy only over this distance. */
    private static final double SALLY = 6.0D;
    /** Heaviest enemy it can hold, in its own weights. */
    private static final double HOLDS = 2.0D;
    /** From something this heavy it runs. */
    private static final double FEARS = 5.0D;

    private final BaseDinoEntity dino;
    @Nullable
    private LivingEntity enemy;
    private int cooldown;
    private int hitIn;
    private int recover;
    private int clamped;
    private int far;

    public DinoClampGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    /** An adult of such a species does not run from this one (DinoFleeGoal). */
    public static boolean faces(BaseDinoEntity dino, LivingEntity e) {
        return NewDinos.clamps(dino.speciesId()) && dino.growth() >= 0.5F && mass(e) <= dino.bodyMass() * HOLDS;
    }

    private boolean worth(@Nullable LivingEntity e) {
        return e != null && e.isAlive() && !(e instanceof Player p && (p.isCreative() || p.isSpectator()))
                && !(e instanceof BaseDinoEntity o && o.expelledTicks() > 0);
    }

    @Override
    public boolean canUse() {
        LivingEntity t = dino.getTarget();
        if (t != null && mass(t) > dino.bodyMass() * FEARS) {
            dino.setTarget(null);
            dino.alarm(t.position(), 160);
            return false;
        }
        return worth(dino.getTarget()) && dino.growth() >= 0.5F && !dino.isDinoSleeping() && !dino.isInWater() && !dino.isPassenger();
    }

    @Override
    public boolean canContinueToUse() {
        // once in the beak, it does not matter whether the enemy still wants to fight
        if (clamped > 0 && enemy != null && enemy.isAlive() && !enemy.isRemoved() && !dino.isInWater()) return !(enemy instanceof Player p && (p.isCreative() || p.isSpectator()));
        return canUse() && dino.getTarget() == enemy && far < 60;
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
        clamped = 0;
        far = 0;
        dino.getNavigation().stop();
        dino.callSound();
    }

    @Override
    public void stop() {
        int a = dino.dinoAction();
        if (a == DinoAnimations.ACT_DISPLAY || a == DinoAnimations.ACT_PIN) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setAggressive(false);
        dino.getNavigation().stop();
        clamped = 0;
        if (dino.getTarget() == enemy) dino.setTarget(null); // it only defends itself
        enemy = null;
    }

    @Override
    public void tick() {
        if (enemy == null) return;
        double distance = dino.distanceTo(enemy);
        far = distance > GIVE_UP ? far + 1 : 0;
        if (cooldown > 0) cooldown--;
        if (dino.isHeld()) { // a bigger hunter stands on it
            clamped = 0;
            hitIn = 0;
            return;
        }
        if (clamped > 0) {
            holdOn();
            return;
        }
        dino.getLookControl().setLookAt(enemy, 30.0F, 30.0F);
        if (hitIn > 0) {
            face(TURN * 0.5F);
            Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.getYRot());
            dino.setDeltaMovement(dino.getDeltaMovement().add(ahead.x * 0.06D, 0.0D, ahead.z * 0.06D)); // the whole body goes into the snap
            if (--hitIn == 0) snap();
            return;
        }
        if (recover > 0) {
            recover--;
            dino.getNavigation().stop();
            face(TURN);
            return;
        }
        if (cooldown <= 0 && inReach(0.5D) && dino.inFront(enemy.position(), 45.0F)) {
            NewDinos.NewDino d = NewDinos.get(dino.speciesId());
            hitIn = d == null ? 4 : d.strikeTick;
            cooldown = (d == null ? 20 : d.strikePause) + hitIn;
            recover = 10;
            dino.getNavigation().stop();
            dino.setAggressive(false);
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
            return;
        }
        if (cooldown <= 0 && distance < SALLY && !inReach(0.2D) && dino.getNavigation().moveTo(enemy, DinoSpecies.RUN_MULT)) {
            if (dino.dinoAction() == DinoAnimations.ACT_DISPLAY) dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.setAggressive(true);
            return;
        }
        dino.setAggressive(false);
        dino.getNavigation().stop();
        face(TURN);
        dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
    }

    private void face(float step) {
        Vec3 to = enemy.position().subtract(dino.position());
        float yaw = (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, step));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
    }

    /** The head reaches about half the length of the trunk beyond the box. */
    private double beak() {
        return dino.getBbWidth() * 1.2D;
    }

    private boolean inReach(double more) {
        double r = beak() + enemy.getBbWidth() * 0.5D + more, dx = enemy.getX() - dino.getX(), dz = enemy.getZ() - dino.getZ();
        return dx * dx + dz * dz < r * r && enemy.getY() < dino.getY() + dino.getBbHeight() + 0.5D && enemy.getY() + enemy.getBbHeight() > dino.getY();
    }

    private static double mass(LivingEntity e) {
        return e instanceof BaseDinoEntity o ? o.bodyMass() : 130.0D * e.getBbWidth() * e.getBbWidth() * e.getBbHeight();
    }

    private void snap() {
        dino.playSound(SoundEvents.EVOKER_FANGS_ATTACK, 0.7F, 1.5F);
        if (!inReach(0.8D) || !dino.inFront(enemy.position(), 60.0F)) return;
        dino.swing(InteractionHand.MAIN_HAND);
        if (!dino.doHurtTarget(enemy) || !enemy.isAlive() || mass(enemy) > dino.bodyMass() * HOLDS) return;
        clamped = enemy instanceof Player ? 60 : 100;
        if (enemy instanceof BaseDinoEntity down) down.hold(4); // before it can turn and run
        enemy.setDeltaMovement(0.0D, Math.min(0.0D, enemy.getDeltaMovement().y), 0.0D); // the bite knocks nobody back: the beak stays shut
        enemy.hurtMarked = true;
        dino.setDinoAction(DinoAnimations.ACT_PIN);
    }

    private void holdOn() {
        clamped--;
        dino.getNavigation().stop();
        if (dino.dinoAction() != DinoAnimations.ACT_PIN) dino.setDinoAction(DinoAnimations.ACT_PIN); // being hit resets it
        face(3.0F);
        boolean struck = dino.hurtTime > 0 && dino.hurtTime == dino.hurtDuration - 1;
        if (clamped == 0 || slipped() || struck && dino.getRandom().nextInt(dino.getLastHurtByMob() == enemy && enemy instanceof BaseDinoEntity ? 6 : 3) == 0) {
            letGo();
            return;
        }
        // the head tugs back once in every round of the "pin" clip, and the enemy comes with it
        Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.getYRot());
        double at = beak() + enemy.getBbWidth() * 0.3D;
        Vec3 pull = dino.position().add(ahead.scale(at)).subtract(enemy.position()).multiply(1.0D, 0.0D, 1.0D);
        enemy.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 5, 5, false, false), dino);
        if (enemy instanceof BaseDinoEntity down) down.hold(4);
        if (pull.lengthSqr() > 0.06D) {
            Vec3 v = pull.scale(0.3D);
            enemy.setDeltaMovement(v.x, Math.min(0.0D, enemy.getDeltaMovement().y), v.z);
            enemy.hurtMarked = true;
        }
        if (clamped % 32 == 20) dino.setDeltaMovement(dino.getDeltaMovement().add(ahead.scale(-0.18D)));
        if (clamped % 20 == 10) {
            enemy.hurt(dino.damageSources().mobAttack(dino), (float) dino.getAttributeValue(Attributes.ATTACK_DAMAGE) * 0.3F);
        }
        // a predator on its side still has its claws
        if (clamped % 30 == 5 && enemy instanceof BaseDinoEntity o && o.isAlive() && o.temperament().hunts()) {
            dino.hurt(dino.damageSources().mobAttack(o), (float) o.getAttributeValue(Attributes.ATTACK_DAMAGE) * 0.5F);
        }
    }

    /** Something else carried one of the two away. */
    private boolean slipped() {
        double r = beak() + enemy.getBbWidth() * 0.5D + 2.0D;
        return dino.distanceToSqr(enemy) > r * r;
    }

    private void letGo() {
        clamped = 0;
        cooldown = 50;
        recover = 6;
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (enemy == null) return;
        Vec3 away = enemy.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D).normalize().scale(0.35D);
        enemy.push(away.x, 0.1D, away.z);
        enemy.hurtMarked = true;
    }
}
