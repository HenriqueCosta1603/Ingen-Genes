package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * The false eyes of the Chasmosaurus (NewDinos.blushes). When a hunter comes for it or for one of its herd, a grown one turns to it, puts
 * its chin on its chest, so that the frill stands upright, and lets blood shoot into the skin over the two openings: an enormous face with
 * burning eyes. A hunter in front of it jumps back and stays away for a while. The trick wears off: every time it works, that hunter believes
 * it less, and after a day it has forgotten. Whoever comes from the side or from behind sees nothing of it, so a pack gets through more easily.
 * Hunters that are not impressed get the horns (DinoHuntGoal).
 * Fact: the openings were huge and the frill too weak for a shield, so it was more likely a signal. Guess: the blood, the eyes and that it worked.
 */
public class DinoBlushGoal extends Goal {
    private static final double SEES = 13.0D;
    /** From this distance on it bows. */
    private static final double NEAR = 9.0D;
    /** Ticks until the frill is full. */
    private static final int FULL = 16;
    private static final int LASTS = 60;
    /** The picture works within this angle to its front. */
    private static final float SHOWN = 45.0F;
    /** Chance that a hunter falls for it that has seen it 0, 1, 2, 3 times. */
    private static final double[] BELIEVES = {1.0D, 0.65D, 0.35D, 0.1D};

    private final BaseDinoEntity dino;
    @Nullable
    private BaseDinoEntity rival;
    private final Set<BaseDinoEntity> judged = new HashSet<>();
    private int ticks;
    private boolean failed;
    /** Tick of the entity's life before which it does not try again. */
    private int restUntil;

    public DinoBlushGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean able() {
        return dino.growth() >= 0.8F && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && dino.hurtTime == 0;
    }

    /** Hunters that are after it or one of its herd and have not yet made up their minds. */
    private List<BaseDinoEntity> hunters() {
        return dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(SEES, 6.0D, SEES), o -> {
            LivingEntity t = o.getTarget();
            return o.isAlive() && t != null && o.getType() != dino.getType() && o.temperament().hunts() && !judged.contains(o)
                    && (t == dino || t.getType() == dino.getType() && t.distanceToSqr(dino) < 144.0D);
        });
    }

    @Nullable
    private BaseDinoEntity nearest() {
        BaseDinoEntity best = null;
        for (BaseDinoEntity o : hunters()) {
            if (dino.getSensing().hasLineOfSight(o) && (best == null || dino.distanceToSqr(o) < dino.distanceToSqr(best))) best = o;
        }
        return best;
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < restUntil || !able() || !dino.onGround()) return false;
        judged.clear();
        rival = nearest();
        double reach = NEAR + (rival == null ? 0.0D : rival.getBbWidth() * 0.5D);
        return rival != null && dino.distanceToSqr(rival) < reach * reach;
    }

    @Override
    public void start() {
        ticks = 0;
        failed = false;
        dino.setEatingFrom(null);
        dino.getNavigation().stop();
        dino.callSound();
    }

    @Override
    public boolean canContinueToUse() {
        return !failed && ticks < LASTS && rival != null && rival.isAlive() && able();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (rival == null) return;
        ticks++;
        dino.getNavigation().stop();
        Vec3 to = rival.position().subtract(dino.position());
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F, 14.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        dino.setDinoAction(DinoAnimations.ACT_BLUSH);
        List<BaseDinoEntity> all = hunters();
        if (ticks < FULL) { // something is coming up there: whoever looks at it hesitates
            for (BaseDinoEntity o : all) if (sees(o)) o.awe(3);
            return;
        }
        for (BaseDinoEntity o : all) {
            if (!sees(o)) continue;
            judged.add(o);
            if (dino.getRandom().nextDouble() < chance(o)) scare(o);
            else if (o == rival) failed = true; // it walks right through the picture: now the horns have to do
        }
        BaseDinoEntity next = judged.contains(rival) ? nearest() : null;
        if (next != null) rival = next; // the next one of the pack
    }

    private boolean sees(BaseDinoEntity o) {
        return dino.distanceToSqr(o) < SEES * SEES && dino.inFront(o.position(), SHOWN) && !o.isDinoSleeping() && o.hasLineOfSight(dino);
    }

    private double chance(BaseDinoEntity o) {
        double c = BELIEVES[Math.min(o.fooledTimes(), BELIEVES.length - 1)];
        if (o.starving()) c -= 0.25D;
        double giant = o.bodyMass() / (dino.bodyMass() * 3.0D);
        return giant > 1.0D ? c / giant : c;
    }

    /** One leap backwards, prey forgotten; it comes back after a while, and a little wiser. */
    private void scare(BaseDinoEntity o) {
        o.fooledAgain();
        Vec3 away = o.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        away = away.lengthSqr() < 0.01D ? Vec3.directionFromRotation(0.0F, dino.getYRot()) : away.normalize();
        o.getNavigation().stop();
        double light = Math.sqrt(900.0D / Math.max(900.0D, o.bodyMass()));
        if (o.onGround()) {
            o.setDeltaMovement(away.x * 0.62D * light, 0.20D + 0.16D * light, away.z * 0.62D * light);
            o.hasImpulse = true;
        }
        o.callSound();
        o.expel(dino.position(), 140);
        o.setHuntCooldown(400);
    }

    @Override
    public void stop() {
        restUntil = dino.tickCount + (failed ? 400 : 100);
        if (dino.dinoAction() == DinoAnimations.ACT_BLUSH) dino.setDinoAction(DinoAnimations.ACT_NONE);
        rival = null;
        judged.clear();
    }
}
