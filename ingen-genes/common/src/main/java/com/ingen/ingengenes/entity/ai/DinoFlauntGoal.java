package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Quarrels settled by looks alone (Cryolophosaurus, NewDinos.flaunts; stands in for DinoDisputeGoal). The crest stands across the head,
 * so it only shows from the front: two grown ones of the same sex walk up to each other, stop face to face and take turns to show it off.
 * Then the lesser one bows its head and leaves, and nobody is hurt. A hunter of another kind of up to one and a half times its weight gets
 * the same show; it stands and stares (BaseDinoEntity#awe) and mostly walks away. A blow ends it at once, and then it bites like any hunter.
 * The crest was too thin to be a weapon, so display is the usual reading; how such a meeting went is a guess.
 */
public class DinoFlauntGoal extends Goal {
    private static final double SEES = 12.0D;
    private static final int TURN = 56; // one round of the "display" clip
    private static final int TURNS = 4;
    private static final int BOW = 48;
    private static final int COOLDOWN = 900;

    private enum Mode { LEAD, FOLLOW, STARE }

    private final BaseDinoEntity dino;
    private Mode mode = Mode.LEAD;
    @Nullable
    private BaseDinoEntity rival;
    private int ticks;
    /** Ticks since both stood face to face. */
    private int shown;
    @Nullable
    private BaseDinoEntity loser;
    private boolean done;
    /** Tick of the entity's life before which it does not face down another hunter. */
    private int restUntil;

    public DinoFlauntGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private static boolean able(BaseDinoEntity d) {
        return d.growth() >= 1.0F && !d.isDinoSleeping() && d.hurtTime == 0 && !d.isInWater() && !d.isPassenger() && !d.isHeld() && d.expelledTicks() <= 0;
    }

    /** In the mood for a contest with its own kind. */
    private static boolean idle(BaseDinoEntity d) {
        return able(d) && d.getTarget() == null && d.alarmTicks() <= 0 && d.hunger() < 70.0F && !d.isInLove() && d.disputeCooldown() <= 0 && d.socialPartner() == null;
    }

    /** Another hunter that is worth the show: near its own size, or after it. Clearly smaller ones are simply chased off (DinoTerritoryGoal). */
    private boolean stares(BaseDinoEntity o) {
        double m = o.bodyMass() / dino.bodyMass();
        return o.isAlive() && o.getType() != dino.getType() && o.temperament().hunts() && !o.isDinoSleeping() && !o.isLeashed() && o.expelledTicks() <= 0 && o.eatingFrom() == null
                && o.growth() >= 0.8F && m <= 1.5D && (o.getTarget() == dino || o.getTarget() == null && m >= 0.6D) && o.getLastHurtByMob() != dino;
    }

    @Override
    public boolean canUse() {
        if (dino.socialKind() == BaseDinoEntity.SOCIAL_DISPUTE && dino.socialPartner() != null) {
            mode = Mode.FOLLOW;
            rival = dino.socialPartner();
            return true;
        }
        if (!able(dino) || !dino.onGround()) return false;
        if (dino.tickCount >= restUntil && dino.getTarget() == null && dino.getRandom().nextInt(reducedTickDelay(10)) == 0) {
            BaseDinoEntity best = null;
            for (BaseDinoEntity o : dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(SEES, 6.0D, SEES), this::stares)) {
                if (dino.getSensing().hasLineOfSight(o) && (best == null || dino.distanceToSqr(o) < dino.distanceToSqr(best))) best = o;
            }
            if (best != null) {
                rival = best;
                mode = Mode.STARE;
                return true;
            }
        }
        if (!idle(dino) || dino.getRandom().nextInt(reducedTickDelay(300)) != 0) return false;
        for (BaseDinoEntity o : DinoSenses.mates(dino, 16.0D)) {
            if (idle(o) && o.isMale() == dino.isMale() && dino.getSensing().hasLineOfSight(o)) {
                dino.setSocial(o, BaseDinoEntity.SOCIAL_DISPUTE, true);
                o.setSocial(dino, BaseDinoEntity.SOCIAL_DISPUTE, false);
                rival = o;
                mode = Mode.LEAD;
                return true;
            }
        }
        return false;
    }

    @Override
    public void start() {
        ticks = 0;
        shown = 0;
        loser = null;
        done = false;
        dino.setEatingFrom(null);
        dino.getNavigation().stop();
        if (mode != Mode.FOLLOW) {
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            dino.callSound();
        }
    }

    @Override
    public boolean canContinueToUse() {
        if (done || rival == null || !rival.isAlive() || !able(dino) || ticks > 700) return false;
        if (mode == Mode.STARE) return dino.distanceToSqr(rival) < 400.0D && rival.hurtTime == 0;
        LivingEntity t = dino.getTarget();
        return t == null && dino.socialPartner() == rival && rival.socialPartner() == dino;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    /** Turns the whole body to the other one, since the crest shows only from the front. */
    private void face() {
        dino.getNavigation().stop();
        Vec3 to = rival.position().subtract(dino.position());
        float yaw = (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 8.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
    }

    @Override
    public void tick() {
        if (rival == null) return;
        ticks++;
        if (mode == Mode.STARE) {
            stare();
            return;
        }
        double near = (dino.getBbWidth() + rival.getBbWidth()) * 2.15D;
        if (shown == 0 && dino.distanceToSqr(rival) > near * near) {
            dino.getLookControl().setLookAt(rival, 30.0F, 30.0F);
            if (ticks % 10 == 1) dino.getNavigation().moveTo(rival, DinoSpecies.STROLL_MULT * 1.2D);
            return;
        }
        face();
        if (dino.distanceToSqr(rival) < near * near * 0.6D) { // nose to nose the crest is not to be seen: a little back
            Vec3 back = dino.position().subtract(rival.position()).multiply(1.0D, 0.0D, 1.0D).normalize().scale(0.03D);
            dino.push(back.x, 0.0D, back.z);
        }
        if (mode == Mode.FOLLOW) return; // the leader runs the timing for both
        shown++;
        if (loser == null) {
            boolean mine = (shown / TURN) % 2 == 0;
            dino.setDinoAction(mine ? DinoAnimations.ACT_DISPLAY : DinoAnimations.ACT_ALERT);
            rival.setDinoAction(mine ? DinoAnimations.ACT_ALERT : DinoAnimations.ACT_DISPLAY);
            if (shown % TURN == TURN * 2 / 3) (mine ? dino : rival).callSound();
            if (shown >= TURN * TURNS) {
                loser = splendour(dino) >= splendour(rival) ? rival : dino;
                shown = 1;
            }
            return;
        }
        BaseDinoEntity winner = loser == dino ? rival : dino;
        loser.setDinoAction(DinoAnimations.ACT_BOW);
        winner.setDinoAction(DinoAnimations.ACT_ALERT);
        if (shown == 14) {
            winner.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            winner.callSound();
        }
        if (shown < BOW) return;
        winner.contestResult(true);
        loser.contestResult(false);
        loser.setDinoAction(DinoAnimations.ACT_NONE);
        winner.setDinoAction(DinoAnimations.ACT_NONE);
        loser.expel(winner.position(), 160);
        dino.setDisputeCooldown(6000);
        rival.setDisputeCooldown(6000);
        done = true;
    }

    /** What the other one sees: size, health and standing, and some luck. */
    private static double splendour(BaseDinoEntity d) {
        return d.dominance() * (0.7D + 0.3D * d.getHealth() / d.getMaxHealth()) * (0.85D + 0.3D * d.getRandom().nextDouble());
    }

    private void stare() {
        face();
        shown++;
        dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
        if (shown % TURN == TURN * 2 / 3) dino.callSound();
        rival.awe(5);
        if (rival.getTarget() == null) rival.getNavigation().stop();
        rival.getLookControl().setLookAt(dino, 30.0F, 30.0F);
        if (shown < TURN * 2) return;
        done = true;
        double chance = 0.85D - 0.3D * Math.max(0.0D, rival.bodyMass() / dino.bodyMass() - 1.0D) - (rival.starving() ? 0.2D : 0.0D);
        if (dino.getRandom().nextDouble() < chance) {
            rival.expel(dino.position(), 200);
            rival.setHuntCooldown(1200);
        }
    }

    @Override
    public void stop() {
        if (mode == Mode.STARE) restUntil = dino.tickCount + COOLDOWN;
        BaseDinoEntity o = dino.socialPartner();
        if (o != null && o.socialPartner() == dino) o.clearSocial();
        dino.clearSocial();
        int act = dino.dinoAction();
        if (act == DinoAnimations.ACT_DISPLAY || act == DinoAnimations.ACT_ALERT || act == DinoAnimations.ACT_BOW) dino.setDinoAction(DinoAnimations.ACT_NONE);
        rival = null;
        loser = null;
    }
}
