package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * 2.0.23, rewritten in 2.0.59: running from predators. Who runs: skittish species (Defense.FLEE), every animal under
 * 100 kg and all hatchlings, and only from a predator that could really take them (DinoSenses#couldTake).
 * <ul>
 *   <li>It is hunting: everybody who sees it bolts and warns the herd. A crouched stalker is easy to miss.</li>
 *   <li>It is just there: keep an eye on it and walk off, as zebras do with a resting lion.</li>
 *   <li>Small animals zigzag. Hatchlings run behind the nearest adult that stands its ground.</li>
 * </ul>
 */
public class DinoFleeGoal extends Goal {
    private final BaseDinoEntity dino;
    /** Where the danger is (follows the predator while it is known). */
    @Nullable
    private Vec3 threat;
    @Nullable
    private BaseDinoEntity predator;
    private boolean wary;
    private int waryCooldown;
    private int repath;
    private int ticks;

    public DinoFleeGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean timid() {
        if (dino.hasGene(com.ingen.ingengenes.genetics.ExtraGene.FEARLESS) && dino.growth() >= 0.5F) return false;
        return dino.temperament().defense() == DinoTemperament.Defense.FLEE || dino.growth() < 0.5F || dino.species().massKg() < 100.0D;
    }

    @Override
    public boolean canUse() {
        if (waryCooldown > 0) waryCooldown--;
        if (!timid() || dino.bitesOn()) return false;
        if (dino.getTarget() != null && DinoClampGoal.faces(dino, dino.getTarget())) return false; // this one it can hold
        if (dino.alarmTicks() > 0 && dino.alarmFrom() != null) {
            threat = dino.alarmFrom();
            predator = scan(true);
            wary = false;
            return true;
        }
        if (dino.getRandom().nextInt(reducedTickDelay(10)) != 0) return false;
        predator = scan(true);
        wary = false;
        if (predator == null && waryCooldown <= 0 && !dino.isDinoSleeping() && dino.getTarget() == null && dino.eatingFrom() == null) {
            predator = scan(false);
            wary = true;
        }
        if (predator == null) return false;
        threat = predator.position();
        return true;
    }

    /** Nearest dangerous predator in sight: one on the hunt, or one that is just standing too close. */
    @Nullable
    private BaseDinoEntity scan(boolean hunting) {
        double radius = dino.isDinoSleeping() ? 6.0D : hunting ? 24.0D : 8.0D;
        BaseDinoEntity best = null;
        for (BaseDinoEntity o : DinoSenses.predators(dino, radius)) {
            if (hunting != (o.getTarget() != null)) continue;
            if (NewDinos.leads(dino.speciesId()) && o.getTarget() != dino && (dino.guides() || DinoLeadGoal.hopes(dino))) continue; // it needs just that one
            if (hunting) {
                boolean mine = o.getTarget() == dino || o.getTarget().getType() == dino.getType();
                boolean stalks = o.sneaks();
                // a crouched stalker goes unnoticed most of the time, even close by
                if (stalks && (dino.distanceToSqr(o) > 144.0D || dino.getRandom().nextInt(5) != 0)) continue;
                if (!mine && dino.distanceToSqr(o) > 144.0D) continue;
            }
            if (best != null && dino.distanceToSqr(o) >= dino.distanceToSqr(best)) continue;
            if (!dino.getSensing().hasLineOfSight(o)) continue;
            if (DinoClampGoal.faces(dino, o)) { // small enough for its beak: turns round instead
                if (o.getTarget() == dino && dino.getTarget() == null && !dino.isDinoSleeping()) dino.setTarget(o);
                continue;
            }
            best = o;
        }
        return best;
    }

    @Override
    public void start() {
        repath = 0;
        ticks = 0;
        if (dino.isDinoSleeping()) dino.setDinoSleeping(false);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setEatingFrom(null);
        if (!wary && predator != null && dino.alarmTicks() <= 0) {
            // the first one to see it warns the others
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            dino.callSound();
            if (dino.temperament().groupLiving()) {
                for (BaseDinoEntity mate : DinoSenses.mates(dino, 16.0D)) mate.alarm(predator.position(), 60);
            }
        }
    }

    private boolean stillHunted() {
        return predator != null && predator.isAlive() && predator.getTarget() != null && dino.distanceToSqr(predator) < 900.0D;
    }

    @Override
    public boolean canContinueToUse() {
        if (threat == null || ticks > 900) return false;
        if (wary) {
            return predator != null && predator.isAlive() && ticks < 200 && dino.alarmTicks() <= 0
                    && predator.getTarget() == null && dino.distanceToSqr(predator) < 196.0D;
        }
        return dino.alarmTicks() > 0 || stillHunted() || ticks < 60;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        ticks++;
        if (threat == null) return;
        if (predator != null && predator.isAlive()) threat = predator.position();
        if (!wary && predator != null && predator.getTarget() == dino && NewDinos.jinks(dino.speciesId()) && dino.jink().from(predator)) {
            repath = 9; // lands first
            return;
        }
        if (wary) {
            if (predator != null) dino.getLookControl().setLookAt(predator, 30.0F, 30.0F);
            if (ticks < 30) {
                dino.getNavigation().stop();
                dino.setDinoAction(DinoAnimations.ACT_ALERT);
                return;
            }
            dino.setDinoAction(DinoAnimations.ACT_NONE);
        }
        BaseDinoEntity guard = wary || dino.growth() >= 0.5F ? null : guardian();
        boolean small = dino.species().massKg() < 100.0D;
        if (--repath > 0 && (guard != null || !dino.getNavigation().isDone() || !dino.onGround() && NewDinos.jinks(dino.speciesId()))) return;
        if (guard != null) {
            repath = 8;
            Vec3 out = guard.position().subtract(threat).multiply(1.0D, 0.0D, 1.0D).normalize().scale(guard.getBbWidth() * 0.5D + 1.5D);
            Vec3 behind = guard.position().add(out);
            if (dino.position().distanceToSqr(behind) < 1.5D) {
                dino.getNavigation().stop();
            } else {
                dino.getNavigation().moveTo(behind.x, behind.y, behind.z, DinoSpecies.RUN_MULT);
            }
            return;
        }
        repath = small && !wary ? 8 : 16;
        Vec3 from = threat;
        if (small && !wary) {
            // zigzag: pretend the danger comes from one side, then from the other
            Vec3 to = dino.position().subtract(threat).multiply(1.0D, 0.0D, 1.0D).normalize();
            double side = (ticks / 8) % 2 == 0 ? 0.8D : -0.8D;
            from = dino.position().subtract(to.add(-to.z * side, 0.0D, to.x * side).scale(6.0D));
        }
        Vec3 away = null;
        if (!small && !wary) { // a big one runs straight, it does not wander from side to side
            Vec3 far = dino.position().add(dino.position().subtract(threat).multiply(1.0D, 0.0D, 1.0D).normalize().scale(20.0D));
            away = DefaultRandomPos.getPosTowards(dino, 16, 7, far, Math.PI / 7.0D);
        }
        if (away == null) away = DefaultRandomPos.getPosAway(dino, 16, 7, from);
        if (away == null && from != threat) away = DefaultRandomPos.getPosAway(dino, 16, 7, threat);
        if (away == null) away = DefaultRandomPos.getPos(dino, 12, 7); // cornered: anywhere but here
        if (away != null) {
            dino.getNavigation().moveTo(away.x, away.y, away.z, wary ? DinoSpecies.STROLL_MULT * 1.4D : runSpeed());
        }
    }

    /** Flat out for eight seconds, then it tires: a persistent hunter gets its chance. */
    private double runSpeed() {
        return DinoSpecies.RUN_MULT * (ticks < 160 || dino.hasGene(com.ingen.ingengenes.genetics.ExtraGene.OSTRICH_STAMINA) || dino.hasGene(com.ingen.ingengenes.genetics.ExtraGene.GIRAFFE_HEART) ? 1.0D : 0.8D);
    }

    /** Nearest adult of its species that does not run away itself. */
    @Nullable
    private BaseDinoEntity guardian() {
        BaseDinoEntity best = null;
        for (BaseDinoEntity m : DinoSenses.mates(dino, 24.0D)) {
            if (m.growth() < 0.8F || m.temperament().defense() == DinoTemperament.Defense.FLEE) continue;
            if (best == null || dino.distanceToSqr(m) < dino.distanceToSqr(best)) best = m;
        }
        return best;
    }

    @Override
    public void stop() {
        if (wary) waryCooldown = 150;
        if (dino.dinoAction() == DinoAnimations.ACT_ALERT) dino.setDinoAction(DinoAnimations.ACT_NONE);
        threat = null;
        predator = null;
        dino.getNavigation().stop();
    }
}
