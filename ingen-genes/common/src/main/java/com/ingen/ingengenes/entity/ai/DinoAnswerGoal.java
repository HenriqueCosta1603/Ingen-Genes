package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Call and answer (Lambeosaurus). The crest is a resonator: young ones, with short air passages, call higher than the grown
 * ones (Weishampel 1981). One that has lost its herd stops and calls; the nearest grown one answers and it walks towards the
 * voice, as elephants and geese keep together. A goat horn is close enough to that voice: calm ones answer it one after the
 * other, come up to whoever blew it and stand there looking for the caller.
 */
public class DinoAnswerGoal extends Goal {
    /** How far the voice of the herd, and that of a horn, brings one back. */
    private static final double HEARD = 64.0D;
    private static final double HORN = 48.0D;
    /** The clip draws breath first. */
    private static final int BLOW = 13;
    private static final int CLIP = 60;
    private static final int GIVE_UP = 700;
    private static final int LINGER = 200;

    private final BaseDinoEntity dino;
    /** The grown one that answers, or the player with the horn. */
    @Nullable
    private LivingEntity voice;
    private int ticks;
    private int wait;
    private int there;

    public DinoAnswerGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean canUse() {
        if (!dino.mayBoom() || dino.growth() < 0.1F || dino.getRandom().nextInt(reducedTickDelay(6)) != 0 || !calm(dino)) return false;
        Player horn = horn();
        if (horn != null) {
            voice = horn;
            wait = 20;
            // the closest answers first
            for (BaseDinoEntity m : DinoSenses.mates(dino, HORN)) if (m.distanceToSqr(horn) < dino.distanceToSqr(horn)) wait += 14;
            return true;
        }
        if (dino.getRandom().nextInt(4) != 0) return false;
        voice = herd();
        wait = 0;
        return voice != null;
    }

    private static boolean calm(BaseDinoEntity d) {
        return d.isAlive() && !d.isDinoSleeping() && !d.isInWater() && !d.isPassenger() && !d.isLeashed() && !d.isHeld()
                && d.alarmTicks() <= 0 && d.getTarget() == null && d.hurtTime == 0;
    }

    @Nullable
    private Player horn() {
        Player best = null;
        for (Player p : dino.level().players()) {
            if (p.isSpectator() || !p.isUsingItem() || !p.getUseItem().is(Items.GOAT_HORN) || p == dino.getLastHurtByMob()) continue;
            double d = dino.distanceToSqr(p);
            if (d < HORN * HORN && (best == null || d < dino.distanceToSqr(best))) best = p;
        }
        return best;
    }

    /** The nearest grown one awake, when nobody of its kind is close by. */
    @Nullable
    private BaseDinoEntity herd() {
        double alone = dino.growth() < 0.8F ? 10.0D : 16.0D;
        BaseDinoEntity best = null;
        for (BaseDinoEntity m : DinoSenses.mates(dino, HEARD)) {
            double d = dino.distanceToSqr(m);
            if (m.growth() < 0.8F) continue;
            if (d < alone * alone) return null;
            if (calm(m) && (best == null || d < dino.distanceToSqr(best))) best = m;
        }
        return best;
    }

    @Override
    public boolean canContinueToUse() {
        return voice != null && voice.isAlive() && voice.level() == dino.level() && calm(dino) && ticks < GIVE_UP && there < (voice instanceof Player ? LINGER : 1);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        ticks = 0;
        there = 0;
        dino.getNavigation().stop();
        dino.setEatingFrom(null);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        // the one that answers does not wander off, nor call for the herd itself
        if (voice instanceof BaseDinoEntity mate) mate.quiet(300);
    }

    @Override
    public void tick() {
        if (voice == null) return;
        int t = ticks++ - wait;
        if (t < CLIP) {
            dino.getNavigation().stop();
            face(dino, voice);
            if (t == 0) dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            if (t == BLOW || t == BLOW + 16) sing(dino);
            return;
        }
        if (voice instanceof BaseDinoEntity mate) {
            int a = t - CLIP;
            if (a < CLIP) {
                dino.getLookControl().setLookAt(mate);
                if (!calm(mate)) return;
                mate.getNavigation().stop();
                face(mate, dino);
                if (a == 0) mate.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
                if (a == BLOW || a == BLOW + 16) sing(mate);
                return;
            }
        }
        dino.getLookControl().setLookAt(voice, 20.0F, 40.0F);
        double near = voice instanceof Player ? 2.0D + dino.getBbWidth() * 3.0D : 4.0D + dino.getBbWidth() * 1.5D;
        if (dino.distanceToSqr(voice) <= near * near) {
            dino.getNavigation().stop();
            if (voice instanceof Player) face(dino, voice);
            there++;
        } else if (t % 10 == 0) {
            dino.getNavigation().moveTo(voice, dino.growth() < 0.8F ? 1.35D : 1.15D);
        }
    }

    private static void face(BaseDinoEntity d, LivingEntity to) {
        Vec3 v = to.position().subtract(d.position());
        float yaw = (float) (Mth.atan2(v.z, v.x) * Mth.RAD_TO_DEG) - 90.0F;
        d.setYRot(Mth.approachDegrees(d.getYRot(), yaw, 6.0F));
        d.yBodyRot = d.getYRot();
        d.yHeadRot = d.getYRot();
    }

    private static void sing(BaseDinoEntity d) {
        d.callSound();
        if (d.level() instanceof ServerLevel level) {
            Vec3 head = d.position().add(Vec3.directionFromRotation(0.0F, d.getYRot()).scale(d.getBbWidth() * 1.6D));
            level.sendParticles(ParticleTypes.NOTE, head.x, d.getY() + d.getBbHeight() * 1.25D + 0.3D, head.z, 2, 0.3D, 0.2D, 0.3D, 1.0D);
        }
    }

    @Override
    public void stop() {
        dino.getNavigation().stop();
        dino.quiet(voice instanceof Player ? 600 : 400 + dino.getRandom().nextInt(400));
        voice = null;
    }

    /** From a clear high note in a hatchling to a deep one in a grown one. */
    public static float pitch(BaseDinoEntity dino) {
        return NewDinos.answers(dino.speciesId()) ? Mth.clamp(2.0F - 1.35F * dino.growth(), 0.65F, 2.0F) : 1.0F;
    }
}
