package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * The stand of an animal with long spines on its neck (Amargasaurus; the pose is a suggestion of Hallett &amp; Wedel 2016,
 * the behaviour is modelled on a porcupine). It does not chase anybody: it bows its neck, so that the spines point ahead,
 * rattles them, keeps turning towards the enemy and shoves when it comes close. Whoever bites from the front is pricked
 * (BaseDinoEntity#hurt). It turns slowly, so its side and its back are the way in.
 */
public class DinoBristleGoal extends Goal {
    /** Degrees per tick: less than a sprinting player makes round it. */
    private static final float TURN = 3.0F;
    private static final double GIVE_UP = 14.0D;

    private final BaseDinoEntity dino;
    @Nullable
    private LivingEntity enemy;
    private int cooldown;
    private int hitIn;
    private int recover;
    private int far;
    private double gap;

    public DinoBristleGoal(BaseDinoEntity dino) {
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
        return canUse() && dino.getTarget() == enemy && far < 60;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        enemy = dino.getTarget();
        cooldown = 10;
        hitIn = 0;
        recover = 0;
        far = 0;
        gap = Double.MAX_VALUE;
        dino.getNavigation().stop();
        dino.setAggressive(true);
        dino.callSound();
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_DISPLAY) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setAggressive(false);
        if (dino.getTarget() == enemy) dino.setTarget(null); // it only defends itself
        enemy = null;
    }

    @Override
    public void tick() {
        if (enemy == null) return;
        far = dino.distanceToSqr(enemy) > GIVE_UP * GIVE_UP ? far + 1 : 0;
        if (cooldown > 0) cooldown--;
        double now = dino.distanceTo(enemy);
        double closing = gap == Double.MAX_VALUE ? 0.0D : Mth.clamp(gap - now, 0.0D, 0.6D); // blocks per tick
        gap = now;
        dino.getNavigation().stop();
        dino.getLookControl().setLookAt(enemy, 30.0F, 30.0F);
        if (hitIn > 0) {
            Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.getYRot());
            dino.setDeltaMovement(dino.getDeltaMovement().add(ahead.x * 0.05D, 0.0D, ahead.z * 0.05D)); // one step into it
            if (--hitIn == 0) shove(ahead);
            return;
        }
        Vec3 to = enemy.position().subtract(dino.position());
        float yaw = (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, TURN));
        dino.yBodyRot = dino.getYRot();
        if (recover > 0) {
            recover--;
            return;
        }
        dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
        NewDinos.NewDino d = NewDinos.get(dino.speciesId());
        // whoever comes running meets the spines half way
        int lead = d == null ? 8 : d.strikeTick;
        if (cooldown <= 0 && inReach(closing * lead) && dino.inFront(enemy.position(), 40.0F)) {
            cooldown = (d == null ? 20 : d.strikePause) + lead;
            hitIn = lead;
            recover = 14;
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        }
    }

    /** Neck and spines reach well beyond the box of the trunk. */
    private boolean inReach(double lead) {
        double more = lead + 1.0D + dino.getBbWidth() * 1.3D;
        return dino.getBoundingBox().inflate(more, 0.5D, more).intersects(enemy.getBoundingBox());
    }

    private void shove(Vec3 ahead) {
        if (!inReach(0.5D) || !dino.inFront(enemy.position(), 60.0F)) return;
        dino.swing(InteractionHand.MAIN_HAND);
        if (!dino.doHurtTarget(enemy)) return;
        double push = 1.0D * (1.0D - enemy.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE));
        if (enemy instanceof BaseDinoEntity o) push *= Mth.clamp(dino.bodyMass() / Math.max(1.0D, o.bodyMass()), 0.0D, 1.0D);
        enemy.push(ahead.x * push, 0.05D, ahead.z * push);
        enemy.hurtMarked = true;
    }
}
