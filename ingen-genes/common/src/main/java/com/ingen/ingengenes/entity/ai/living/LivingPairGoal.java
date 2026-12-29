package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * 2.0.77: a pair for life (LivingHabits.pairs), as the prairie vole. Two that are free lie down side by side, one combs the fur of the other, and from then on they belong together:
 * they stay close, huddle and groom again and again, sleep against each other, drive strangers of their own sex away and comfort the one that has been frightened or hurt.
 * When one dies the other stays at the spot for a while, and lives alone until somebody feeds it.
 */
public class LivingPairGoal extends Goal {
    private enum Mode { HUDDLE, FOLLOW, CHASE, MOURN }

    /** Two side by side; both hold the same. The one that combs has the other at its right, so they lie head to tail. */
    public static final class Nest {
        final GeneAnimalEntity comber, other;
        final Vec3 at;
        final float yaw;
        final boolean fresh;
        final int groom, rest;
        int waits, time = -1;
        boolean comberReady, otherReady;
        public boolean over;

        Nest(GeneAnimalEntity comber, GeneAnimalEntity other, Vec3 at, float yaw, int groom, int rest) {
            this.comber = comber;
            this.other = other;
            this.at = at;
            this.yaw = yaw;
            this.groom = groom;
            this.rest = rest;
            this.fresh = comber.mate == null;
        }
    }

    private static final double SEARCH = 12.0D;
    private final GeneAnimalEntity animal;
    private final double pace;
    private Mode mode = Mode.FOLLOW;
    private GeneAnimalEntity rival;
    private int time, wait = 60, chaseAgain;

    public LivingPairGoal(GeneAnimalEntity animal, double pace) {
        this.animal = animal;
        this.pace = pace;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    private static boolean calm(GeneAnimalEntity a) {
        return a.isAlive() && !a.isBaby() && !a.isInWater() && !a.isPassenger() && !a.isLeashed() && !a.isInLove() && a.hurtTime == 0 && !a.frightened();
    }

    private boolean night() {
        long t = animal.level().getDayTime() % 24000L;
        return t > 14000L && t < 22500L;
    }

    @Override
    public boolean canUse() {
        if (animal.isInLove()) animal.widowed = false; // somebody feeds it: life goes on
        if (!calm(animal)) return false;
        if (animal.nest != null) {
            if (animal.nest.over) animal.nest = null;
            else {
                mode = Mode.HUDDLE;
                return true;
            }
        }
        if (animal.isDinoSleeping()) return false;
        if (animal.mournTicks > 0 && animal.mournAt != null) {
            mode = Mode.MOURN;
            return true;
        }
        GeneAnimalEntity mate = animal.mate();
        if (chaseAgain > 0) chaseAgain--;
        else if (mate != null && animal.tickCount % 10 < 2 && (rival = stranger(mate)) != null) {
            mode = Mode.CHASE;
            return true;
        }
        if (mate != null && mate.distanceToSqr(animal) > (animal.isMale() ? 16.0D : 64.0D) && mate.distanceToSqr(animal) < 2304.0D && !mate.isDinoSleeping()) { // he follows her, or they would run round each other
            mode = Mode.FOLLOW;
            return true;
        }
        if (mate != null && mate.needsComfort() && !mate.frightened()) wait = Math.min(wait, 5);
        if (--wait > 0) return false;
        wait = 40;
        GeneAnimalEntity with = mate;
        if (animal.mate == null) {
            if (animal.widowed) return false;
            for (GeneAnimalEntity o : animal.level().getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(SEARCH, 3.0D, SEARCH), o -> o.kind() == animal.kind() && o.isMale() != animal.isMale() && o.mate == null && !o.widowed && o.nest == null && calm(o) && !o.isDinoSleeping()))
                if (with == null || animal.distanceToSqr(o) < animal.distanceToSqr(with)) with = o;
        }
        if (with == null || with.nest != null || with.isDinoSleeping() || !calm(with) || with.dinoAction() == DinoAnimations.ACT_COWER || with.distanceToSqr(animal) > SEARCH * SEARCH * 1.5D) return false;
        if (animal.needsComfort() && !with.needsComfort()) return false; // the other one comes
        Vec3 at = with.position();
        boolean comfort = with.needsComfort();
        Nest nest = new Nest(animal, with, at, with.yBodyRot, comfort ? 160 : 80 + 20 * animal.getRandom().nextInt(4), night() ? 1200 + animal.getRandom().nextInt(1200) : 160 + animal.getRandom().nextInt(240));
        animal.nest = with.nest = nest;
        mode = Mode.HUDDLE;
        return true;
    }

    /** One of its own sex that comes too near to the two. */
    @Nullable
    private GeneAnimalEntity stranger(GeneAnimalEntity mate) {
        for (GeneAnimalEntity o : animal.level().getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(3.0D, 1.5D, 3.0D), o -> o != animal && o != mate && o.kind() == animal.kind() && o.isMale() == animal.isMale() && calm(o) && o.nest == null)) if (animal.hasLineOfSight(o)) return o;
        return null;
    }

    @Override
    public boolean canContinueToUse() {
        if (!calm(animal)) return false;
        return switch (mode) {
            case HUDDLE -> animal.nest != null && !animal.nest.over;
            case FOLLOW -> animal.nest == null && animal.mate() != null && time < 300 && animal.mate().distanceToSqr(animal) > 2.0D;
            case CHASE -> rival != null && rival.isAlive() && time < 120;
            case MOURN -> animal.mournTicks > 0;
        };
    }

    @Override
    public void start() {
        time = 0;
        animal.getNavigation().stop();
        animal.setDinoAction(DinoAnimations.ACT_NONE);
    }

    @Override
    public void tick() {
        time++;
        switch (mode) {
            case HUDDLE -> huddle(animal.nest);
            case FOLLOW -> {
                GeneAnimalEntity mate = animal.mate();
                if (mate != null && time % 10 == 1) animal.getNavigation().moveTo(mate, pace * (mate.distanceToSqr(animal) > 64.0D ? 1.8D : 1.2D));
            }
            case CHASE -> chase();
            case MOURN -> mourn();
        }
    }

    // ------------------------------------------------------------------ side by side

    private void huddle(@Nullable Nest n) {
        if (n == null || n.over) return;
        boolean combs = n.comber == animal;
        GeneAnimalEntity o = combs ? n.other : n.comber;
        if (!calm(o) || o.nest != n || o.distanceToSqr(animal) > 400.0D) {
            n.over = true;
            return;
        }
        float yaw = combs ? n.yaw + 180.0F : n.yaw;
        Vec3 at = n.at;
        if (combs) { // the other one lies at its right hand
            double gap = 0.100D * (animal.getScale() + o.getScale()) * 0.5D;
            at = at.add(Vec3.directionFromRotation(0.0F, yaw - 90.0F).scale(gap)).subtract(Vec3.directionFromRotation(0.0F, yaw).scale(gap)); // its muzzle in the fur of the flank
        }
        boolean there = settle(animal, at, yaw, pace, time);
        if (combs) n.comberReady |= there;
        else n.otherReady |= there;
        if (n.time < 0) {
            if (!combs) animal.getLookControl().setLookAt(o, 20.0F, 20.0F);
            else if (n.comberReady && n.otherReady) n.time = 0;
            else if (++n.waits > 260) n.over = true;
            return;
        }
        if (combs) n.time++;
        boolean combing = n.time < n.groom;
        int act = combing && combs ? DinoAnimations.ACT_GROOM : DinoAnimations.ACT_REST;
        if (animal.dinoAction() != act) animal.setDinoAction(act);
        if (!combing && n.time > n.groom + 60 && night() && !animal.isDinoSleeping()) animal.setDinoSleeping(true);
        if (n.time % 50 == 0 && combs) {
            animal.heal(1.0F);
            o.heal(1.0F);
        }
        if (n.time % 34 == 0 && combs && combing) animal.playSound(net.minecraft.sounds.SoundEvents.RABBIT_AMBIENT, 0.12F, 1.9F);
        if (n.time == n.groom && combs) {
            o.comforted();
            if (n.fresh && animal.mate == null && o.mate == null) animal.joinWith(o);
            if (animal.level() instanceof ServerLevel level) level.sendParticles(ParticleTypes.HEART, (animal.getX() + o.getX()) * 0.5D, animal.getY() + 0.35D, (animal.getZ() + o.getZ()) * 0.5D, n.fresh ? 5 : 1, 0.12D, 0.06D, 0.12D, 0.0D);
        }
        if (n.time >= n.groom + n.rest && combs) n.over = true;
    }

    /** Walks to its place, slides the last bit and turns; true once it lies there. */
    static boolean settle(GeneAnimalEntity animal, Vec3 at, float yaw, double pace, int time) {
        Vec3 off = at.subtract(animal.position()).multiply(1.0D, 0.0D, 1.0D);
        double far = off.length();
        if (far > 0.45D) {
            if (time % 10 == 1 || animal.getNavigation().isDone()) {
                if (far > 1.2D) animal.getNavigation().moveTo(at.x, at.y, at.z, 0, pace * 1.2D);
                if (animal.getNavigation().isDone()) animal.getMoveControl().setWantedPosition(at.x, at.y, at.z, pace * 1.1D);
            }
            return false;
        }
        animal.getNavigation().stop();
        if (far > 0.004D) animal.setDeltaMovement(off.scale(Math.min(0.02D, far * 0.3D) / far).add(0.0D, animal.getDeltaMovement().y, 0.0D));
        animal.setYRot(Mth.approachDegrees(animal.getYRot(), yaw, 9.0F));
        animal.yBodyRot = animal.yHeadRot = animal.getYRot();
        animal.setXRot(0.0F);
        return far < 0.03D && Math.abs(Mth.degreesDifference(animal.getYRot(), yaw)) < 4.0F;
    }

    // ------------------------------------------------------------------ strangers

    /** Rears up and chatters; whoever does not leave is run at and nipped. */
    private void chase() {
        if (rival == null) return; // driven off, and the goal ends only with the next look
        animal.getLookControl().setLookAt(rival, 40.0F, 40.0F);
        if (time < 24) {
            if (time == 1) {
                animal.setDinoAction(DinoAnimations.ACT_DISPLAY);
                animal.playSound(net.minecraft.sounds.SoundEvents.RABBIT_AMBIENT, 0.4F, 1.5F);
            }
            Vec3 to = rival.position().subtract(animal.position());
            animal.setYRot(Mth.approachDegrees(animal.getYRot(), (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F, 20.0F));
            animal.yBodyRot = animal.getYRot();
            return;
        }
        if (time == 24) animal.setDinoAction(DinoAnimations.ACT_NONE);
        if (time % 5 == 0) animal.getNavigation().moveTo(rival, pace * 1.9D);
        if (animal.getNavigation().isDone()) animal.getMoveControl().setWantedPosition(rival.getX(), rival.getY(), rival.getZ(), pace * 1.9D);
        if (animal.distanceToSqr(rival) < 0.36D) {
            animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
            animal.playSound(net.minecraft.sounds.SoundEvents.RABBIT_ATTACK, 0.3F, 1.7F);
            rival.drivenOff(animal);
            rival = null;
        }
    }

    // ------------------------------------------------------------------ the one that is left

    private void mourn() {
        Vec3 at = animal.mournAt;
        if (at == null) return;
        animal.mournTicks--;
        if (animal.position().distanceToSqr(at) > 0.3D && time < 200 && animal.dinoAction() != DinoAnimations.ACT_REST) {
            if (time % 20 == 1) animal.getNavigation().moveTo(at.x, at.y, at.z, 0, pace * 1.2D);
            return;
        }
        animal.getNavigation().stop();
        animal.setDinoAction(DinoAnimations.ACT_REST);
        if (animal.mournTicks % 120 == 0) animal.callOut();
    }

    @Override
    public void stop() {
        if (mode == Mode.HUDDLE && animal.nest != null) {
            animal.nest.over = true;
            animal.nest = null;
            animal.setDinoSleeping(false);
        }
        if (mode == Mode.CHASE) chaseAgain = 200;
        rival = null;
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.getNavigation().stop();
        wait = 250 + animal.getRandom().nextInt(350); // counts every other tick
    }
}
