package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * The hard seasons of the Majungasaurus (NewDinos.devours). A hungry adult walks up to a smaller or wounded one of its own kind
 * and shows how big it is; the lesser one presses itself to the ground. That is enough for one that is only hungry: it lets the
 * other go. One that starves pays no heed, and hunts and eats it like any other prey (DinoHuntGoal, DinoCarcassGoal).
 * Fact: bones of Majungasaurus bear the tooth marks of Majungasaurus (Rogers et al. 2003), and its land had long droughts.
 * Whether it killed its own kind or only ate the dead is not known; that the lesser one yields is a guess after the Komodo dragon.
 * Hatchlings are left alone.
 */
public class DinoDevourGoal extends Goal {
    private static final double SEES = 24.0D;
    private static final float HUNGRY = 70.0F;
    private static final int SHOW = 90;
    private static final int PAUSE = 2400;

    private final BaseDinoEntity dino;
    @Nullable
    private BaseDinoEntity other;
    /** The one that yields; the hungry one runs the timing for both. */
    private boolean lesser;
    private boolean done;
    private int ticks;
    private int shown;
    private int readyAt;

    public DinoDevourGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private static boolean free(BaseDinoEntity d) {
        return d.isAlive() && !d.isDinoSleeping() && !d.isInWater() && !d.isPassenger() && !d.isLeashed() && !d.isHeld() && !d.hook().active()
                && d.hurtTime == 0 && d.expelledTicks() <= 0;
    }

    private boolean weaker(BaseDinoEntity o) {
        return o.growth() >= 0.5F && !o.hasCustomName() && o.getTarget() == null && free(o) && (o.cowersFrom() == null || o.cowersFrom() == dino)
                && (o.bodyMass() <= dino.bodyMass() * 0.7D || o.getHealth() <= o.getMaxHealth() * 0.5F && o.dominance() < dino.dominance());
    }

    @Override
    public boolean canUse() {
        if (dino.cowersFrom() != null) {
            other = dino.cowersFrom();
            lesser = true;
            return true;
        }
        if (dino.tickCount < readyAt && !dino.starving() || dino.hunger() < HUNGRY || dino.growth() < 1.0F || dino.huntCooldown() > 0 || dino.getTarget() != null
                || dino.eatingFrom() != null || dino.isInLove() || !free(dino) || dino.getRandom().nextInt(reducedTickDelay(20)) != 0) return false;
        if (DinoSenses.findCarcass(dino, SEES) != null) return false; // a dead one is easier
        other = null;
        lesser = false;
        for (BaseDinoEntity o : DinoSenses.mates(dino, SEES)) {
            if (weaker(o) && dino.getSensing().hasLineOfSight(o) && (other == null || o.dominance() < other.dominance())) other = o;
        }
        return other != null;
    }

    @Override
    public boolean canContinueToUse() {
        if (lesser) return dino.cowersFrom() != null && dino.isAlive() && dino.expelledTicks() <= 0 && dino.getTarget() == null;
        return !done && other != null && weaker(other) && free(dino) && dino.getTarget() == null && ticks < 700 && dino.distanceToSqr(other) < 1600.0D;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        ticks = 0;
        shown = 0;
        done = false;
        dino.setEatingFrom(null);
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_NONE);
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_COWER || dino.dinoAction() == DinoAnimations.ACT_DISPLAY || dino.dinoAction() == DinoAnimations.ACT_ALERT) {
            dino.setDinoAction(DinoAnimations.ACT_NONE);
        }
        if (!lesser) readyAt = dino.tickCount + PAUSE;
        other = null;
    }

    private static double size(BaseDinoEntity d) {
        return d.getAgeScale() * d.getScale();
    }

    private void face(BaseDinoEntity to) {
        dino.getNavigation().stop();
        float yaw = (float) (Mth.atan2(to.getZ() - dino.getZ(), to.getX() - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 7.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
    }

    @Override
    public void tick() {
        BaseDinoEntity o = other;
        if (o == null) return;
        ticks++;
        if (lesser) {
            face(o);
            dino.setDinoAction(dino.cowersLow() ? DinoAnimations.ACT_COWER : DinoAnimations.ACT_ALERT);
            return;
        }
        double near = 2.6D * (size(dino) + size(o)) + 0.6D; // room for both heads
        double gap = dino.position().subtract(o.position()).horizontalDistance();
        if (gap < near * 2.0D) o.cower(dino, shown > 24);
        if (shown == 0 && gap > near) {
            dino.getLookControl().setLookAt(o, 30.0F, 30.0F);
            if (ticks % 10 == 1) dino.getNavigation().moveTo(o, DinoSpecies.STROLL_MULT * 1.3D);
            return;
        }
        face(o);
        if (shown++ == 0) dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
        if (shown == 12) dino.callSound();
        if (shown < SHOW) return;
        done = true;
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.contestResult(true);
        o.contestResult(false);
        if (dino.starving()) {
            dino.setTarget(o); // it yields in vain
            return;
        }
        Vec3 from = dino.position();
        o.cower(null, false);
        o.expel(from, 160);
    }
}
