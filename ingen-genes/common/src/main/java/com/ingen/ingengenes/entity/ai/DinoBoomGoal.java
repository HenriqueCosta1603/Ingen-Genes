package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

/**
 * The lookout of the plant eaters (Corythosaurus). The hollow crest carries one low note a long way, and its ear was tuned
 * to low notes (Evans et al. 2009). The first of the herd to see a hunter stops, faces it and sounds the alarm: every plant
 * eater around runs or gets ready, whatever its species, and a hunter that was creeping up often gives up, as leopards and
 * lions do once they are found out. The herd answers one after the other. A hunter that is already close is only run from.
 */
public class DinoBoomGoal extends Goal {
    private static final double SIGHT = 30.0D;
    /** Too close to stand still. */
    private static final double DANGER = 8.0D;
    private static final double HEARD = 40.0D;
    /** The clip draws breath first. */
    private static final int BLOW = 15;
    private static final int LENGTH = 48;

    private final BaseDinoEntity dino;
    @Nullable
    private BaseDinoEntity hunter;
    private List<BaseDinoEntity> choir = List.of();
    private int ticks;

    public DinoBoomGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean canUse() {
        if (!dino.mayBoom() || dino.growth() < 0.8F || dino.isDinoSleeping() || dino.isInWater() || dino.isPassenger()
                || dino.isHeld() || dino.alarmTicks() > 0 || dino.getTarget() != null) return false;
        if (dino.getRandom().nextInt(reducedTickDelay(8)) != 0) return false;
        hunter = null;
        for (BaseDinoEntity o : dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(SIGHT, 8.0D, SIGHT), this::hunting)) {
            if (dino.distanceToSqr(o) < DANGER * DANGER || !dino.getSensing().hasLineOfSight(o)) continue;
            if (hunter == null || dino.distanceToSqr(o) < dino.distanceToSqr(hunter)) hunter = o;
        }
        return hunter != null;
    }

    /** After somebody (of any species: it is the lookout for all), or hungry and big enough for itself. One that has eaten is left alone. */
    private boolean hunting(BaseDinoEntity o) {
        DinoTemperament mood = o.temperament();
        if (!o.isAlive() || o.isDinoSleeping() || o.growth() < 0.35F || !mood.hunts() || mood.hunt() == DinoTemperament.Hunt.FISHER) return false;
        if (o.getTarget() == null) return o.hungry() && o.huntCooldown() <= 0 && DinoSenses.couldTake(o, dino);
        return o.getTarget() instanceof BaseDinoEntity t ? !t.temperament().hunts() : o.getTarget() instanceof Animal;
    }

    @Override
    public boolean canContinueToUse() {
        return hunter != null && hunter.isAlive() && ticks < LENGTH && !dino.isHeld() && dino.hurtTime == 0
                && dino.distanceToSqr(hunter) > 25.0D;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        ticks = 0;
        dino.getNavigation().stop();
        dino.setEatingFrom(null);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
        choir = new ArrayList<>(DinoSenses.mates(dino, 24.0D));
        for (BaseDinoEntity mate : choir) mate.quiet(300); // one lookout is enough: the others do not start too
    }

    @Override
    public void tick() {
        if (hunter == null) return;
        ticks++;
        dino.getNavigation().stop();
        Vec3 to = hunter.position().subtract(dino.position());
        float yaw = (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 8.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        if (ticks == BLOW) {
            dino.callSound();
            warn(hunter);
        }
        if (ticks >= BLOW && ticks % 5 == 0) note(dino);
        int turn = ticks - BLOW - 10; // the answers, one after the other
        if (turn >= 0 && turn % 7 == 0 && turn / 7 < choir.size()) {
            BaseDinoEntity mate = choir.get(turn / 7);
            if (mate.isAlive()) {
                mate.callSound();
                note(mate);
            }
        }
    }

    /** The big ones stay where they are when the hunter is too small for them. */
    private static boolean inDanger(BaseDinoEntity o, BaseDinoEntity hunter) {
        return DinoSenses.couldTake(hunter, o) || hunter.getTarget() != null && hunter.getTarget().getType() == o.getType();
    }

    private static void note(BaseDinoEntity d) {
        if (d.level() instanceof ServerLevel level) {
            Vec3 head = d.position().add(Vec3.directionFromRotation(0.0F, d.getYRot()).scale(d.getBbWidth() * 1.4D));
            level.sendParticles(ParticleTypes.NOTE, head.x, d.getY() + d.getBbHeight() + 0.5D, head.z, 3, 0.5D, 0.3D, 0.5D, 1.0D);
        }
    }

    private void warn(BaseDinoEntity hunter) {
        Vec3 from = hunter.position();
        for (BaseDinoEntity o : dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(HEARD, 16.0D, HEARD))) {
            if (o == dino || !o.isAlive()) continue;
            if (!o.temperament().hunts()) {
                if (o.getTarget() == null && inDanger(o, hunter)) o.alarm(from, 140);
            } else if (o.dinoAction() == DinoAnimations.ACT_STALK && !o.starving() && o.getRandom().nextBoolean()) {
                o.setTarget(null); // found out: the ambush is over
                o.setHuntCooldown(600);
            }
        }
        for (Animal a : dino.level().getEntitiesOfClass(Animal.class, dino.getBoundingBox().inflate(HEARD * 0.6D, 8.0D, HEARD * 0.6D))) {
            if (a instanceof BaseDinoEntity || a.isLeashed() || a.isPassenger() || a instanceof TamableAnimal t && t.isTame() || a.distanceToSqr(hunter) > 576.0D) continue;
            Vec3 away = DefaultRandomPos.getPosAway(a, 12, 6, from);
            if (away != null) a.getNavigation().moveTo(away.x, away.y, away.z, 1.4D);
        }
    }

    @Override
    public void stop() {
        dino.quiet(500 + dino.getRandom().nextInt(200));
        // now it runs as well
        if (hunter != null && hunter.isAlive() && hunter.huntCooldown() <= 0 && inDanger(dino, hunter)) dino.alarm(hunter.position(), 110);
        hunter = null;
        choir = List.of();
    }

    /** Its own voice: one note, deeper with age (Evans et al. 2009: long air passages, low notes). */
    public static float pitch(BaseDinoEntity dino) {
        return NewDinos.booms(dino.speciesId()) ? Mth.clamp(1.25F - 0.75F * dino.growth(), 0.5F, 1.25F) : 1.0F;
    }
}
