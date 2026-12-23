package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * The stand of an armoured animal without a club (Borealopelta; modelled on armadillos, hedgehogs and horned lizards, a guess for a nodosaur).
 * It presses its soft belly to the ground and tucks in its legs, so that only plates and spines are left to bite: most of the bite is lost, whoever
 * bites is pricked and nobody turns it over (BaseDinoEntity#hurt). Now and then it gets up and drives the long spine of one shoulder into an enemy
 * that is too close; that moment, on its feet, is the way in.
 */
public class DinoHunkerGoal extends Goal {
    private static final double DANGER = 7.0D;
    private static final double GIVE_UP = 14.0D;
    private static final int RISE = 9;
    private static final int CALM = 80;

    private final BaseDinoEntity dino;
    @Nullable
    private LivingEntity enemy;
    private int cooldown, rising, hitIn, recover, calm;

    public DinoHunkerGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean worth(@Nullable LivingEntity e) {
        return e != null && e.isAlive() && !(e instanceof Player p && (p.isCreative() || p.isSpectator()))
                && !(e instanceof BaseDinoEntity o && o.expelledTicks() > 0);
    }

    private boolean fit() {
        return dino.growth() >= 0.3F && !dino.isDinoSleeping() && !dino.isInWater() && !dino.isPassenger() && !dino.isHeld();
    }

    @Override
    public boolean canUse() {
        if (!fit()) return false;
        enemy = dino.getTarget();
        if (worth(enemy)) return true;
        if (enemy != null) dino.setTarget(null); // has had enough: nobody runs after it
        enemy = null;
        if (dino.getRandom().nextInt(reducedTickDelay(6)) != 0) return false;
        for (Mob m : dino.level().getEntitiesOfClass(Mob.class, dino.getBoundingBox().inflate(DANGER, 4.0D, DANGER), m -> m.getTarget() == dino && worth(m))) enemy = m;
        return enemy != null;
    }

    @Override
    public boolean canContinueToUse() {
        return fit() && worth(enemy) && calm < CALM;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        cooldown = 30;
        rising = hitIn = recover = calm = 0;
        dino.getNavigation().stop();
        dino.setEatingFrom(null);
        dino.setAggressive(true);
        dino.callSound();
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_DISPLAY) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setAggressive(false);
        dino.setTarget(null); // it only defends itself
        enemy = null;
    }

    @Override
    public void tick() {
        if (enemy == null) return;
        dino.getNavigation().stop();
        boolean pressed = dino.distanceToSqr(enemy) < GIVE_UP * GIVE_UP && !(enemy instanceof Mob m && m.getTarget() != dino);
        calm = pressed ? 0 : calm + 1;
        if (cooldown > 0) cooldown--;
        if (hitIn > 0) {
            Vec3 at = Vec3.directionFromRotation(0.0F, dino.getYRot());
            dino.setDeltaMovement(dino.getDeltaMovement().add(at.x * 0.05D, 0.0D, at.z * 0.05D)); // the weight goes into the blow
            if (--hitIn == 0) shove(at);
            return;
        }
        if (recover > 0) {
            recover--;
            return;
        }
        if (rising > 0) {
            Vec3 to = enemy.position().subtract(dino.position());
            float yaw = (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F;
            dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 14.0F));
            dino.yBodyRot = dino.getYRot();
            dino.yHeadRot = dino.getYRot();
            if (--rising == 0) {
                NewDinos.NewDino d = NewDinos.get(dino.speciesId());
                hitIn = d == null ? 8 : d.strikeTick;
                recover = 14;
                cooldown = 70 + dino.getRandom().nextInt(30);
                dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
            }
            return;
        }
        if (cooldown <= 0 && dino.growth() >= 0.5F && inReach(1.5D)) {
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            rising = RISE;
            return;
        }
        dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
    }

    private boolean inReach(double more) {
        double r = more + dino.getBbWidth() * 0.6D;
        return dino.getBoundingBox().inflate(r, 0.5D, r).intersects(enemy.getBoundingBox());
    }

    private void shove(Vec3 at) {
        if (!inReach(1.8D) || !dino.inFront(enemy.position(), 80.0F)) return;
        dino.swing(InteractionHand.MAIN_HAND);
        if (!dino.doHurtTarget(enemy)) return;
        double push = 0.9D * (1.0D - enemy.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE));
        if (enemy instanceof BaseDinoEntity o) push *= Mth.clamp(dino.bodyMass() / Math.max(1.0D, o.bodyMass()), 0.0D, 1.0D);
        enemy.push(at.x * push, 0.1D, at.z * push);
        enemy.hurtMarked = true;
    }
}
