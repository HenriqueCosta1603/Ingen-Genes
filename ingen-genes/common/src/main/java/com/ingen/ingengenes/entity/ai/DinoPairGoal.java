package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Pairs for life (Olorotitan, the "titanic swan"). A male and a female that are both free meet, stand face to face and dance by the
 * same clock: they bow, sway with a stamp on every beat, rise on the hind legs and call together. After that they are a pair: they
 * stay near each other, dance again now and then, help each other against a hunter (DinoBond.bitten) and breed with no other.
 * When one dies, the other stays beside the body for two minutes and lives alone for two days.
 * A guess, after swans and cranes; what is known is the long neck and the crest, which was there to be seen and heard.
 */
public class DinoPairGoal extends Goal {
    /** Length of the clip "dance" in ticks. */
    public static final int CLIP = 112;
    private static final int LENGTH = CLIP * 2;
    /** Beats on which a fore foot comes down. */
    private static final int[] STAMPS = {41, 56, 71};
    /** Both stand on their hind legs and call. */
    private static final int CALL = 84;
    private static final double SEARCH = 24.0D;
    private static final double APART = 14.0D;
    private static final int MOURN_CLIP = 144;

    /** One dance; both hold the same. */
    static final class Dance {
        final BaseDinoEntity a, b;
        final Vec3 atA, atB;
        final long until;
        boolean readyA, readyB, over;
        /** Game time of the first beat, 0 while they still find their places. */
        long begin;

        Dance(BaseDinoEntity a, BaseDinoEntity b, Vec3 atA, Vec3 atB) {
            this.a = a;
            this.b = b;
            this.atA = atA;
            this.atB = atB;
            this.until = a.level().getGameTime() + 500L;
        }
    }

    private enum Mode { MOURN, DANCE, FOLLOW }

    private final BaseDinoEntity dino;
    private Mode mode = Mode.FOLLOW;
    private int ticks;
    /** Where it mourns; stays the same although others push it about. */
    @Nullable
    private Vec3 spot;

    public DinoPairGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private long now() {
        return dino.level().getGameTime();
    }

    private static boolean calm(BaseDinoEntity d) {
        return d.isAlive() && !d.isDinoSleeping() && !d.isInWater() && !d.isPassenger() && !d.isLeashed() && !d.isHeld() && !d.isInLove()
                && d.alarmTicks() <= 0 && d.getTarget() == null && d.hurtTime == 0;
    }

    private static boolean inTheMood(BaseDinoEntity d) {
        return calm(d) && d.growth() >= 1.0F && d.bond().dance == null && d.bond().body() == null && d.hunger() < 70.0F && d.thirst() < 70.0F
                && d.level().getGameTime() >= d.bond().danceAt;
    }

    /** From middle to middle when the bills of a dancing pair just do not touch. */
    public static double between(BaseDinoEntity a, BaseDinoEntity b) {
        return NewDinos.pairAhead(a.speciesId()) * (a.getAgeScale() * a.getScale() + b.getAgeScale() * b.getScale());
    }

    @Nullable
    private Dance propose() {
        BaseDinoEntity with = null;
        if (dino.bond().paired()) {
            with = dino.bond().mate();
            if (with != null && (!inTheMood(with) || with.distanceToSqr(dino) > SEARCH * SEARCH)) with = null;
        } else if (dino.bond().free()) {
            for (BaseDinoEntity o : DinoSenses.mates(dino, SEARCH)) {
                if (o.isMale() != dino.isMale() && o.bond().free() && inTheMood(o) && (with == null || o.distanceToSqr(dino) < with.distanceToSqr(dino))) with = o;
            }
        }
        if (with == null) return null;
        Vec3 way = with.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D), mid = dino.position().add(with.position()).scale(0.5D);
        way = way.lengthSqr() < 0.01D ? new Vec3(1.0D, 0.0D, 0.0D) : way.normalize();
        double half = between(dino, with) * 0.5D;
        for (int i = 0; i < 8; i++) { // turns the line between them until both have room
            Vec3 w = way.yRot((i + 1) / 2 * (i % 2 == 0 ? 1 : -1) * 0.4F).scale(half);
            Vec3 a = floor(dino, mid.subtract(w)), b = floor(with, mid.add(w));
            if (a != null && b != null && Math.abs(a.y - b.y) <= 0.6D) return new Dance(dino, with, a, b);
        }
        dino.bond().danceAt = now() + 600L;
        return null;
    }

    /** Dry ground with room for the animal within a block and a half of this height. */
    @Nullable
    private static Vec3 floor(BaseDinoEntity d, Vec3 at) {
        for (double y = 1.5D; y >= -1.5D; y -= 0.5D) {
            Vec3 p = new Vec3(at.x, Math.floor((at.y + y) * 2.0D) / 2.0D, at.z);
            var box = d.getDimensions(d.getPose()).makeBoundingBox(p).deflate(0.05D);
            if (d.level().noCollision(d, box) && !d.level().noCollision(d, box.move(0.0D, -0.6D, 0.0D)) && !d.level().containsAnyLiquid(box)) return p;
        }
        return null;
    }

    @Override
    public boolean canUse() {
        if (!calm(dino)) return false;
        DinoBond bond = dino.bond();
        BaseDinoEntity body = bond.body();
        if (body != null) {
            mode = Mode.MOURN;
            return dino.hunger() < 90.0F && dino.thirst() < 90.0F && body.distanceToSqr(dino) < 48.0D * 48.0D;
        }
        if (bond.dance != null && bond.dance.over) bond.dance = null;
        if (bond.dance == null && dino.level().isDay() && inTheMood(dino) && dino.getRandom().nextInt(reducedTickDelay(60)) == 0) {
            Dance d = propose();
            if (d != null) d.a.bond().dance = d.b.bond().dance = d;
        }
        if (bond.dance != null) {
            mode = Mode.DANCE;
            return true;
        }
        if (dino.getRandom().nextInt(reducedTickDelay(20)) != 0 || dino.hunger() >= 60.0F || dino.thirst() >= 60.0F) return false;
        BaseDinoEntity m = bond.mate();
        mode = Mode.FOLLOW;
        return m != null && !m.isDinoSleeping() && dino.isMale() && m.distanceToSqr(dino) > APART * APART && m.distanceToSqr(dino) < 64.0D * 64.0D; // one follows, or they would run round each other
    }

    @Override
    public boolean canContinueToUse() {
        if (!calm(dino)) return false;
        DinoBond bond = dino.bond();
        return switch (mode) {
            case MOURN -> bond.body() != null && dino.hunger() < 95.0F && dino.thirst() < 95.0F;
            case DANCE -> bond.dance != null && !bond.dance.over;
            case FOLLOW -> bond.dance == null && bond.mate() != null && ticks < 400 && bond.mate().distanceToSqr(dino) > 49.0D;
        };
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        ticks = 0;
        spot = null;
        dino.setEatingFrom(null);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }

    @Override
    public void tick() {
        ticks++;
        switch (mode) {
            case MOURN -> mourn();
            case DANCE -> dance();
            case FOLLOW -> {
                BaseDinoEntity m = dino.bond().mate();
                if (m == null) return;
                dino.getLookControl().setLookAt(m, 10.0F, 20.0F);
                if (ticks % 15 == 1) dino.getNavigation().moveTo(m, DinoSpecies.STROLL_MULT * 1.5D);
            }
        }
    }

    // ------------------------------------------------------------------ the dance

    private void dance() {
        Dance d = dino.bond().dance;
        if (d == null || d.over) return;
        boolean first = d.a == dino;
        BaseDinoEntity other = first ? d.b : d.a;
        if (!calm(other) || d.begin == 0L && now() > d.until) {
            d.over = true;
            return;
        }
        Vec3 at = first ? d.atA : d.atB;
        if (d.begin == 0L) {
            boolean ready = settle(at, first ? d.atB : d.atA, 0.45D);
            if (first) d.readyA = ready; else d.readyB = ready;
            if (d.readyA && d.readyB) d.begin = now() + 6L;
            return;
        }
        settle(at, first ? d.atB : d.atA, 0.45D);
        long t = now() - d.begin;
        if (t < 0L) return;
        dino.setDinoAction(DinoAnimations.ACT_DANCE);
        beat(dino, other, (int) (t % CLIP), first);
        if (first && t % 10L == 0L) {
            for (BaseDinoEntity m : DinoSenses.mates(dino, 16.0D)) { // the herd looks on
                if (m != other && m.getNavigation().isDone()) m.getLookControl().setLookAt(d.atA.x + (d.atB.x - d.atA.x) * 0.5D, dino.getEyeY(), d.atA.z + (d.atB.z - d.atA.z) * 0.5D, 20.0F, 20.0F);
            }
        }
        if (t >= LENGTH - 1) {
            d.over = true;
            d.a.bond().danceAt = d.b.bond().danceAt = now() + 9000L + dino.getRandom().nextInt(6000);
            DinoBond.join(d.a, d.b);
        }
    }

    /** Sound, dust and hearts of one tick of the clip; also for the courtship (DinoCourtshipGoal). */
    public static void beat(BaseDinoEntity dino, BaseDinoEntity other, int t, boolean first) {
        if (!(dino.level() instanceof ServerLevel level)) return;
        Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.yBodyRot);
        double size = dino.getAgeScale() * dino.getScale();
        for (int s : STAMPS) {
            if (s != t) continue;
            BlockState ground = level.getBlockState(dino.getBlockPosBelowThatAffectsMyMovement());
            Vec3 foot = dino.position().add(ahead.scale(1.9D * size));
            if (!ground.isAir()) {
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), foot.x, foot.y + 0.1D, foot.z, 8, 0.25D, 0.05D, 0.25D, 0.05D);
                dino.playSound(ground.getSoundType().getStepSound(), 0.9F, 0.6F);
            }
        }
        if (t == CALL + (first ? 0 : 7)) {
            dino.callSound();
            level.sendParticles(ParticleTypes.NOTE, dino.getX() + ahead.x * 2.8D * size, dino.getY() + 4.6D * size, dino.getZ() + ahead.z * 2.8D * size, 0, first ? 0.2D : 0.5D, 0.0D, 0.0D, 1.0D);
        }
        if (first && (t == CALL || t == CALL + 8)) {
            Vec3 mid = dino.position().add(other.position()).scale(0.5D);
            level.sendParticles(ParticleTypes.HEART, mid.x, mid.y + 4.2D * size, mid.z, 3, 0.7D, 0.4D, 0.7D, 0.0D);
        }
    }

    /** Walks to its place and turns to the other; true once it stands there. */
    private boolean settle(Vec3 at, Vec3 face, double near) {
        Vec3 off = at.subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        double far = off.length();
        if (far > 2.0D && dino.dinoAction() != DinoAnimations.ACT_DANCE && dino.dinoAction() != DinoAnimations.ACT_MOURN) {
            if (ticks % 12 == 1 || dino.getNavigation().isDone()) {
                if (!dino.getNavigation().moveTo(at.x, at.y, at.z, 0, DinoSpecies.STROLL_MULT * 1.4D)) dino.getMoveControl().setWantedPosition(at.x, at.y, at.z, DinoSpecies.STROLL_MULT * 1.4D);
            }
            return false;
        }
        dino.getNavigation().stop();
        if (far > near * 0.5D) dino.setDeltaMovement(off.scale(Math.min(0.07D, far * 0.3D) / far).add(0.0D, dino.getDeltaMovement().y, 0.0D)); // the last steps sideways or back
        return turn(dino, face, 6.0F) && far <= near;
    }

    public static boolean turn(BaseDinoEntity dino, Vec3 to, float speed) {
        float yaw = (float) (Mth.atan2(to.z - dino.getZ(), to.x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, speed));
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        return Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) < 6.0F;
    }

    // ------------------------------------------------------------------ the one that is left

    private void mourn() {
        BaseDinoEntity body = dino.bond().body();
        if (body == null) return;
        double size = dino.getAgeScale() * dino.getScale(), other = body.getAgeScale() * body.getScale();
        Vec3 ahead = Vec3.directionFromRotation(0.0F, body.yBodyRot), side = new Vec3(-ahead.z, 0.0D, ahead.x);
        Vec3 neck = body.position().add(ahead.scale(3.0D * other)); // before the breast, clear of the legs
        if (spot == null) {
            double far = NewDinos.pairAhead(dino.speciesId()) * 0.94D * size;
            spot = neck.add(side.scale(dino.position().subtract(neck).dot(side) >= 0.0D ? far : -far));
        }
        boolean there = settle(spot, neck, 0.8D);
        if (dino.dinoAction() != DinoAnimations.ACT_MOURN) {
            if (!there && !(ticks > 200 && dino.distanceToSqr(neck) < 64.0D)) return;
            ticks = 0;
        }
        dino.setDinoAction(DinoAnimations.ACT_MOURN);
        if (ticks % MOURN_CLIP == 112) dino.callSound(); // it lifts its head and calls, and nobody answers
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_DANCE || dino.dinoAction() == DinoAnimations.ACT_MOURN) dino.setDinoAction(DinoAnimations.ACT_NONE);
        DinoBond bond = dino.bond();
        if (bond.dance != null) {
            if (bond.dance.begin == 0L || now() - bond.dance.begin < LENGTH - 1) bond.danceAt = now() + 600L; // disturbed: later
            bond.dance.over = true;
            bond.dance = null;
        }
        dino.getNavigation().stop();
    }
}
