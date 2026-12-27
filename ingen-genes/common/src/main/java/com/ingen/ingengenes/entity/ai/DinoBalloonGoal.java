package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * A contest of balloons (Saurolophus, NewDinos.balloons; stands in for DinoDisputeGoal). Two grown males stand face to face and take turns: one
 * draws breath, blows up the skin over his nose and swings it at the other, who watches; then the other does. The weaker one gives up in the end and
 * leaves, and nobody is touched. A goat horn is taken for such a call: a player who blows one near a male has him for a rival, and who answers his
 * balloon three times over is the winner; the herd then goes with that player for a while (DinoBandGoal). Blown at too late, he has won.
 * The spike of bone and the hollow of the nose are known; that a sac of skin hung there is an idea of Hopson (1975); the contest, after hooded seals
 * and frigatebirds, is a guess.
 */
public class DinoBalloonGoal extends Goal {
    /** One breath: the "balloon" clip. */
    private static final int TURN = DinoAnimations.BLEND + 56;
    private static final int[] PUFFS = {DinoAnimations.BLEND + 13, DinoAnimations.BLEND + 18, DinoAnimations.BLEND + 23};
    private static final int LOUD = DinoAnimations.BLEND + 27;
    private static final int OUT = DinoAnimations.BLEND + 44;
    /** Goat horns: how near, how often, and how long he waits for the next one (a horn is silent for 140 ticks). */
    private static final double HORN = 16.0D;
    private static final int BLASTS = 3;
    private static final int PATIENCE = 200;
    private static final int LISTENS = 30;

    private enum Mode { LEAD, FOLLOW, LEAVE, HORN }

    private final BaseDinoEntity dino;
    private Mode mode = Mode.LEAD;
    @Nullable
    private LivingEntity other;
    private int ticks;
    /** Ticks since both stand face to face; turns in all; true when this one gives up in the end. */
    private int clock;
    private int turns;
    private boolean yields;
    private boolean done;
    /** Against a player: blasts heard, how long the present one lasts, ticks since the last one counted. */
    private int blasts;
    private int blown;
    private int since;

    public DinoBalloonGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private static boolean able(BaseDinoEntity d) {
        return d.isMale() && d.growth() >= 1.0F && !d.isDinoSleeping() && !d.isInWater() && !d.isPassenger() && !d.isHeld() && !d.isLeashed() && d.getTarget() == null
                && d.alarmTicks() <= 0 && d.hurtTime == 0;
    }

    private static boolean idle(BaseDinoEntity d) {
        return able(d) && d.onGround() && d.expelledTicks() <= 0 && d.socialPartner() == null && !d.isInLove() && d.dinoAction() != DinoAnimations.ACT_BALLOON;
    }

    private static boolean rival(BaseDinoEntity d) {
        return idle(d) && d.disputeCooldown() <= 0 && d.hunger() < 70.0F && !d.inBand();
    }

    static boolean blows(@Nullable LivingEntity p) {
        return p != null && p.isUsingItem() && p.getUseItem().is(Items.GOAT_HORN);
    }

    @Override
    public boolean canUse() {
        if (dino.socialKind() == BaseDinoEntity.SOCIAL_DISPUTE && dino.socialPartner() != null) {
            mode = Mode.FOLLOW;
            other = dino.socialPartner();
            return true;
        }
        if (dino.expelledTicks() > 0 && dino.expelledFrom() != null && able(dino)) { // it lost
            mode = Mode.LEAVE;
            other = null;
            return true;
        }
        if (!idle(dino)) return false;
        Player horn = dino.mayBoom() && !dino.inBand() ? horn() : null;
        if (horn != null) {
            mode = Mode.HORN;
            other = horn;
            return true;
        }
        if (!rival(dino) || dino.getRandom().nextInt(reducedTickDelay(900)) != 0) return false;
        for (BaseDinoEntity o : DinoSenses.mates(dino, 18.0D)) {
            if (rival(o) && dino.getSensing().hasLineOfSight(o)) {
                dino.setSocial(o, BaseDinoEntity.SOCIAL_DISPUTE, true);
                o.setSocial(dino, BaseDinoEntity.SOCIAL_DISPUTE, false);
                other = o;
                mode = Mode.LEAD;
                return true;
            }
        }
        return false;
    }

    /** The nearest player with a horn at the lips, if no other male is nearer to that player or already at it. */
    @Nullable
    private Player horn() {
        for (Player p : dino.level().players()) {
            if (p.isSpectator() || !blows(p) || p == dino.getLastHurtByMob() || dino.distanceToSqr(p) > HORN * HORN) continue;
            boolean mine = true;
            for (BaseDinoEntity o : DinoSenses.mates(dino, HORN * 2.0D)) {
                if (o.isMale() && o.growth() >= 1.0F && (o.dueling() == p || idle(o) && o.mayBoom() && o.distanceToSqr(p) < dino.distanceToSqr(p))) mine = false;
            }
            if (mine) return p;
        }
        return null;
    }

    @Override
    public void start() {
        ticks = 0;
        clock = 0;
        done = false;
        dino.setEatingFrom(null);
        dino.getNavigation().stop();
        if (mode == Mode.LEAD) {
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            dino.callSound();
        }
        if (mode == Mode.HORN) {
            blasts = 1;
            blown = ((Player) other).getTicksUsingItem();
            since = 0;
            dino.setDueling((Player) other);
        }
    }

    @Override
    public boolean canContinueToUse() {
        if (mode == Mode.LEAVE) return dino.expelledTicks() > 0 && able(dino);
        if (done || other == null || !other.isAlive() || other.isRemoved() || !able(dino) || ticks > 1200) return false;
        if (mode == Mode.HORN) return !other.isSpectator() && other.level() == dino.level() && dino.distanceToSqr(other) < HORN * HORN * 2.0D;
        return other instanceof BaseDinoEntity o && able(o) && dino.socialPartner() == o && o.socialPartner() == dino;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (mode == Mode.LEAVE) {
            if (ticks++ % 30 == 0 || dino.getNavigation().isDone()) dino.retreatFrom(dino.expelledFrom());
            return;
        }
        if (other == null) return;
        ticks++;
        if (mode == Mode.HORN) {
            horned((Player) other);
            return;
        }
        if (mode == Mode.FOLLOW) { // the leader runs the timing of both
            dino.getNavigation().stop();
            stand();
            return;
        }
        BaseDinoEntity foe = (BaseDinoEntity) other;
        double gap = Math.sqrt(flat(foe).lengthSqr()), apart = NewDinos.balloonApart(dino.speciesId()) * size(dino, foe);
        if (clock == 0 && gap > apart + 1.0D) {
            dino.getLookControl().setLookAt(foe, 30.0F, 30.0F);
            if (ticks % 10 == 1) dino.getNavigation().moveTo(foe, DinoSpecies.STROLL_MULT * 1.2D);
            return;
        }
        dino.getNavigation().stop();
        stand();
        if (clock == 0) {
            if (gap < apart - 1.0D && ticks < 300 || !dino.inFront(foe.position(), 14.0F) || !foe.inFront(dino.position(), 14.0F)) return;
            yields = strength(dino) < strength(foe);
            turns = 2 * (1 + dino.getRandom().nextInt(2)) + (yields ? 2 : 1); // the last word is the winner's
        }
        int turn = clock / TURN, t = clock % TURN;
        BaseDinoEntity now = turn % 2 == 0 ? dino : foe, then = now == dino ? foe : dino;
        if (t == 0) then.setDinoAction(DinoAnimations.ACT_ALERT);
        breath(now, t);
        if (t % 10 == 0) watched(now, foe);
        if (++clock < turns * TURN) return;
        decide(yields ? foe : dino, yields ? dino : foe);
        done = true;
    }

    /** The herd looks on; nobody stays between the two. */
    private void watched(BaseDinoEntity now, BaseDinoEntity foe) {
        Vec3 line = flat(foe), side = new Vec3(-line.z, 0.0D, line.x).normalize(), middle = dino.position().add(line.scale(0.5D));
        for (BaseDinoEntity m : DinoSenses.mates(dino, 18.0D)) {
            if (m == foe || m.isDinoSleeping()) continue;
            Vec3 off = m.position().subtract(middle).multiply(1.0D, 0.0D, 1.0D);
            double out = off.dot(side), free = 4.0D + m.getBbWidth() * 2.0D;
            if (Math.abs(out) < free && off.length() < line.length() * 0.6D + 2.0D) {
                Vec3 to = middle.add(side.scale((out < 0.0D ? -1.0D : 1.0D) * (free + 3.0D)));
                m.getNavigation().moveTo(to.x, m.getY(), to.z, DinoSpecies.STROLL_MULT * 1.5D);
            } else if (m.getNavigation().isDone()) {
                m.getLookControl().setLookAt(now, 20.0F, 30.0F);
            }
        }
    }

    /** Weight, health and standing, and some luck: who has more breath. */
    private static double strength(BaseDinoEntity d) {
        return d.dominance() * (0.85D + 0.3D * d.getRandom().nextDouble());
    }

    private static double size(BaseDinoEntity a, BaseDinoEntity b) {
        return 0.5D * (a.getAgeScale() * a.getScale() + b.getAgeScale() * b.getScale());
    }

    private Vec3 flat(LivingEntity e) {
        return e.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
    }

    /** Turns to the other one; two males keep the length of their heads between them. */
    private void stand() {
        Vec3 to = flat(other);
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F, 7.0F));
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        if (other instanceof BaseDinoEntity o && to.length() < NewDinos.balloonApart(dino.speciesId()) * size(dino, o) - 0.4D) {
            dino.setDeltaMovement(to.normalize().scale(-0.06D).add(0.0D, dino.getDeltaMovement().y, 0.0D));
        }
    }

    /** One turn; t counts from 0 to TURN - 1. */
    private static void breath(BaseDinoEntity d, int t) {
        d.setDinoAction(DinoAnimations.ACT_BALLOON);
        for (int i = 0; i < PUFFS.length; i++) if (t == PUFFS[i]) d.playSound(SoundEvents.PUFFER_FISH_BLOW_UP, 1.6F, 0.5F + 0.12F * i);
        if (t == LOUD) d.callSound();
        if (t != OUT) return;
        d.playSound(SoundEvents.PUFFER_FISH_BLOW_OUT, 1.8F, 0.55F);
        if (d.level() instanceof ServerLevel server) {
            double s = d.getAgeScale() * d.getScale();
            Vec3 f = Vec3.directionFromRotation(0.0F, d.yBodyRot), nose = d.position().add(f.scale(4.0D * s));
            for (int i = 0; i < 8; i++) server.sendParticles(ParticleTypes.CLOUD, nose.x, d.getY() + 2.5D * s, nose.z, 0, f.x, -0.1D + 0.05D * i, f.z, 0.12D + 0.02D * i);
        }
    }

    /** A turn of his for every blast of the horn, until the horn is late or has sounded often enough. */
    private void horned(Player player) {
        dino.getNavigation().stop();
        stand();
        since++;
        int now = blows(player) ? player.getTicksUsingItem() : -1, t = since - LISTENS;
        boolean fresh = now >= 0 && (blown < 0 || now < blown); // with the button held down one blast follows on the other
        blown = now;
        if (fresh && t >= TURN) {
            blasts++;
            since = 0;
            return;
        }
        if (t < 0) {
            dino.setDinoAction(DinoAnimations.ACT_ALERT);
        } else if (blasts >= BLASTS) { // out of breath
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.contestResult(false);
            dino.playSound(SoundEvents.PUFFER_FISH_DEATH, 1.4F, 0.5F);
            DinoBandGoal.gather(dino, player);
            done = true;
        } else if (t < TURN) {
            breath(dino, t);
        } else if (t < PATIENCE) {
            dino.setDinoAction(DinoAnimations.ACT_ALERT);
        } else { // no answer: he has won
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            dino.callSound();
            dino.contestResult(true);
            done = true;
        }
    }

    private static void decide(BaseDinoEntity winner, BaseDinoEntity loser) {
        winner.setDinoAction(DinoAnimations.ACT_NONE);
        loser.setDinoAction(DinoAnimations.ACT_NONE);
        winner.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
        winner.callSound();
        winner.contestResult(true);
        loser.contestResult(false);
        loser.expel(winner.position(), 160);
        winner.setDisputeCooldown(6000);
        loser.setDisputeCooldown(6000);
    }

    @Override
    public void stop() {
        if (mode == Mode.HORN) {
            dino.setDueling(null);
            dino.quiet(done ? 600 : 200);
        } else {
            BaseDinoEntity o = dino.socialPartner();
            if (o != null && o.socialPartner() == dino) {
                o.clearSocial();
                rest(o);
            }
            dino.clearSocial();
        }
        rest(dino);
        dino.getNavigation().stop();
        other = null;
    }

    private static void rest(BaseDinoEntity d) {
        if (d.dinoAction() == DinoAnimations.ACT_BALLOON || d.dinoAction() == DinoAnimations.ACT_ALERT) d.setDinoAction(DinoAnimations.ACT_NONE);
    }
}
