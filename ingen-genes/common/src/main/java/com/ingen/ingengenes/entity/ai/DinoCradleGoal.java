package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.ai.util.LandRandomPos;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * Carries its hatchling in the jaws (Daspletosaurus, NewDinos.cradles). It lowers the head, feels the little one with its snout, takes it
 * between the teeth without closing them and walks off with it: away from a hunter, back from where it strayed to, out of the water, or
 * just to another place. Then it lays it down again. While it hangs there no hunter can get at it. An enemy that comes too close is fought:
 * the hatchling is put down first.
 * Fact: the snout was covered with flat scales and full of openings for nerves, as in crocodiles, so it was very sensitive to touch; Carr et al.
 * (2017) think that it served among other things to handle eggs and hatchlings. Guess: that it carried them, as crocodiles do.
 */
public class DinoCradleGoal extends Goal {
    /** Moments of the clips in ticks: the jaws hold it, the jaws let go, the clip is over. */
    private static final int GRIP = 38;
    private static final int LET_GO = 23;
    private static final int END = 59;
    /** Blocks from the middle of a grown one to the hatchling when the jaws come down. */
    private static final double AHEAD = 2.8D;
    private static final double STRAYED = 13.0D;
    /** Middle of the jaws in the "nuzzle" clip, every 3 ticks: blocks ahead of the feet, above them and to the left (measured on the model). "lay" is the same backwards. */
    private static final float[][] JAWS = {
            {3.23F, 2.40F, 0.00F}, {3.26F, 2.13F, 0.00F}, {3.21F, 1.51F, 0.00F}, {3.01F, 0.90F, 0.00F}, {2.88F, 0.64F, 0.00F}, {2.80F, 0.59F, -0.14F}, {2.84F, 0.62F, -0.12F},
            {2.88F, 0.64F, -0.02F}, {2.78F, 0.58F, 0.17F}, {2.86F, 0.63F, 0.01F}, {2.81F, 0.56F, 0.00F}, {2.75F, 0.49F, 0.00F}, {2.80F, 0.52F, 0.00F}, {2.81F, 0.53F, 0.00F},
            {2.81F, 0.53F, 0.00F}, {2.97F, 0.77F, 0.00F}, {3.22F, 1.37F, 0.00F}, {3.30F, 2.07F, 0.00F}, {3.24F, 2.51F, 0.00F}, {3.22F, 2.55F, 0.00F}, {3.22F, 2.55F, 0.00F}};

    private enum Step { APPROACH, LIFT, CARRY, LAY, DONE }

    private final BaseDinoEntity dino;
    @Nullable
    private BaseDinoEntity young;
    @Nullable
    private BaseDinoEntity hunter;
    @Nullable
    private Vec3 goal;
    private Step step = Step.DONE;
    private int ticks;
    private int legs;
    private int readyAt;

    public DinoCradleGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    // ---- where the jaws are, on both sides
    public static boolean posed(BaseDinoEntity d) {
        int a = d.dinoAction();
        return a == DinoAnimations.ACT_NUZZLE || a == DinoAnimations.ACT_CARRY || a == DinoAnimations.ACT_LAY;
    }

    /** age = ticks since the pose began. */
    public static Vec3 jaws(BaseDinoEntity d, int age) {
        int a = d.dinoAction();
        float t = Mth.clamp(age - DinoAnimations.BLEND, 0, 59) / 3.0F;
        if (a == DinoAnimations.ACT_LAY) t = 20.0F - t;
        else if (a != DinoAnimations.ACT_NUZZLE) t = 19.0F;
        int i = Math.min((int) t, 19);
        float f = t - i;
        float[] p = JAWS[i], q = JAWS[i + 1];
        double k = d.getAgeScale() * d.getScale();
        Vec3 ahead = Vec3.directionFromRotation(0.0F, d.yBodyRot), left = Vec3.directionFromRotation(0.0F, d.yBodyRot - 90.0F);
        return d.position().add(ahead.scale(Mth.lerp(f, p[0], q[0]) * k)).add(left.scale(Mth.lerp(f, p[2], q[2]) * k)).add(0.0D, Mth.lerp(f, p[1], q[1]) * k, 0.0D);
    }

    private double size() {
        return dino.getAgeScale() * dino.getScale();
    }

    private boolean able() {
        return dino.isAlive() && dino.growth() >= 1.0F && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isPassenger() && !dino.isLeashed() && !dino.isInLove() && dino.hurtTime == 0;
    }

    /** Small enough for the jaws. */
    private boolean fits(BaseDinoEntity y) {
        return y.isAlive() && y.growth() < 0.3F && !y.isPassenger() && !y.isLeashed();
    }

    /** Hunters after this hatchling, or hungry ones close to it. */
    @Nullable
    private BaseDinoEntity threat(BaseDinoEntity y) {
        BaseDinoEntity worst = null;
        for (BaseDinoEntity o : y.level().getEntitiesOfClass(BaseDinoEntity.class, y.getBoundingBox().inflate(20.0D, 8.0D, 20.0D))) {
            if (!o.isAlive() || o.getType() == dino.getType() || o.growth() < 0.5F || o.isDinoSleeping() || !o.temperament().hunts()) continue;
            if (o.getTarget() != y && !(o.hungry() && o.distanceToSqr(y) < 196.0D)) continue;
            if (worst == null || o.distanceToSqr(y) < worst.distanceToSqr(y)) worst = o;
        }
        return worst;
    }

    @Override
    public boolean canUse() {
        if (dino.isVehicle() || !able() || dino.getRandom().nextInt(reducedTickDelay(8)) != 0) return false;
        boolean busy = dino.getTarget() != null, rested = dino.tickCount >= readyAt;
        boolean whim = rested && dino.getRandom().nextInt(300) == 0;
        for (BaseDinoEntity y : DinoSenses.mates(dino, 28.0D)) {
            if (!fits(y) || taken(y)) continue;
            double far = dino.distanceTo(y);
            BaseDinoEntity foe = threat(y);
            if (foe != null) {
                // too late to run: it fights (alertGroup, DinoHuntGoal); one that is already at it goes on
                if (foe.distanceToSqr(y) < 30.0D || foe.distanceTo(y) < far * 0.8D || busy && dino.getTarget() != foe) continue;
                return pick(y, foe, null);
            }
            if (busy || !rested || dino.hunger() >= 80.0F) continue;
            if (y.isInWater() && y.getFluidHeight(net.minecraft.tags.FluidTags.WATER) > y.getBbHeight() * 0.5D || far > STRAYED) return pick(y, null, dino.position());
            if (whim && far < 10.0D && y.onGround()) {
                Vec3 to = LandRandomPos.getPos(dino, 16, 4);
                if (to != null && to.distanceToSqr(dino.position()) > 81.0D) return pick(y, null, to);
            }
        }
        return false;
    }

    /** The other parent is already on its way to it. */
    private boolean taken(BaseDinoEntity y) {
        for (BaseDinoEntity m : DinoSenses.mates(dino, 28.0D)) if (m != y && m.cradling() == y) return true;
        return false;
    }

    private boolean pick(BaseDinoEntity y, @Nullable BaseDinoEntity foe, @Nullable Vec3 to) {
        young = y;
        hunter = foe;
        goal = to;
        return true;
    }

    @Override
    public void start() {
        step = Step.APPROACH;
        ticks = 0;
        legs = 0;
        dino.setCradling(young);
        if (hunter != null) {
            dino.setTarget(null);
            for (BaseDinoEntity m : DinoSenses.mates(dino, 24.0D)) { // the other parent goes for the hunter meanwhile
                if (m.growth() >= 1.0F && m.getTarget() == null && !m.isDinoSleeping() && m.cradling() == null) {
                    m.setTarget(hunter);
                    break;
                }
            }
        }
    }

    @Override
    public boolean canContinueToUse() {
        return step != Step.DONE && young != null && young.isAlive() && dino.isAlive() && !dino.isDinoSleeping() && !dino.isHeld() && dino.hurtTime == 0 && (dino.getTarget() == null || hunter != null);
    }

    @Override
    public boolean isInterruptable() {
        return !dino.isVehicle() && step != Step.LIFT;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (young == null) return;
        if (dino.getTarget() != null) dino.setTarget(null); // the hatchling first
        ticks++;
        switch (step) {
            case APPROACH -> approach();
            case LIFT -> lift();
            case CARRY -> carry();
            case LAY -> lay();
            default -> { }
        }
    }

    private void still(@Nullable Vec3 at, float turn) {
        dino.getNavigation().stop();
        if (at != null) dino.setYRot(Mth.approachDegrees(dino.getYRot(), yawTo(at), turn));
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
    }

    private float yawTo(Vec3 at) {
        return (float) (Mth.atan2(at.z - dino.getZ(), at.x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
    }

    private void approach() {
        if (ticks > 400 || !fits(young)) {
            step = Step.DONE;
            return;
        }
        double k = size(), dx = young.getX() - dino.getX(), dz = young.getZ() - dino.getZ(), far = Math.sqrt(dx * dx + dz * dz), want = AHEAD * k;
        if (far > want + 1.2D) {
            if (ticks % 10 == 1) dino.getNavigation().moveTo(young, hunter != null ? DinoSpecies.STROLL_MULT * 2.4D : DinoSpecies.STROLL_MULT * 1.4D);
            dino.getLookControl().setLookAt(young, 20.0F, 30.0F);
            if (far < want + 4.0D) young.hold(5); // it sees its parent come and keeps still
            return;
        }
        young.hold(5);
        still(young.position(), 7.0F);
        boolean faces = Math.abs(Mth.degreesDifference(dino.getYRot(), yawTo(young.position()))) < 4.0F;
        double off = far - want;
        if (Math.abs(off) > 0.12D) {
            Vec3 way = new Vec3(dx / Math.max(far, 0.01D), 0.0D, dz / Math.max(far, 0.01D)).scale(Mth.clamp(off, -0.07D, 0.07D));
            dino.setDeltaMovement(way.x, dino.getDeltaMovement().y, way.z);
        } else if (faces) {
            next(Step.LIFT, DinoAnimations.ACT_NUZZLE);
        }
    }

    private void next(Step s, int action) {
        step = s;
        ticks = 0;
        dino.setDinoAction(action);
    }

    private void lift() {
        still(null, 0.0F);
        dino.setDeltaMovement(0.0D, Math.min(0.0D, dino.getDeltaMovement().y), 0.0D);
        dino.setDinoAction(DinoAnimations.ACT_NUZZLE);
        young.hold(5);
        int t = ticks - DinoAnimations.BLEND;
        if (t == 14 || t == 21) dino.playSound(SoundEvents.FOX_SNIFF, 0.8F, 0.6F);
        if (t == 24 && dino.level() instanceof ServerLevel level) level.sendParticles(ParticleTypes.HEART, young.getX(), young.getY() + young.getBbHeight() + 0.4D, young.getZ(), 1, 0.1D, 0.1D, 0.1D, 0.0D);
        if (t == GRIP) {
            if (young.distanceToSqr(jaws(dino, ticks)) > 4.0D || !young.startRiding(dino, true)) {
                step = Step.DONE;
                return;
            }
            for (BaseDinoEntity o : dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(24.0D, 8.0D, 24.0D), o -> o.getTarget() == young)) o.setTarget(null); // out of reach
        }
        if (t >= END) {
            next(Step.CARRY, DinoAnimations.ACT_CARRY);
            leave();
        }
    }

    /** Away from the hunter, or to where it wanted to go. */
    private void leave() {
        if (hunter != null) goal = DefaultRandomPos.getPosAway(dino, 18, 6, hunter.position());
        if (goal == null) goal = LandRandomPos.getPos(dino, 14, 4);
        legs++;
    }

    private void carry() {
        if (young.getVehicle() != dino) { // it slipped out
            step = Step.DONE;
            return;
        }
        young.hold(5);
        dino.setDinoAction(DinoAnimations.ACT_CARRY);
        dino.setXRot(0.0F);
        boolean chased = hunter != null && hunter.isAlive() && !hunter.isRemoved();
        if (chased && hunter.distanceToSqr(dino) < 30.0D && hunter.getTarget() != null) { // caught up: down with it, and then the teeth
            LivingEntity foe = hunter;
            stop();
            step = Step.DONE;
            dino.setTarget(foe);
            return;
        }
        if (goal == null || ticks > 500) {
            next(Step.LAY, DinoAnimations.ACT_LAY);
            return;
        }
        double dx = goal.x - dino.getX(), dz = goal.z - dino.getZ();
        boolean there = dx * dx + dz * dz < 6.0D || ticks > 30 && dino.getNavigation().isDone();
        if (there) {
            if (chased && legs < 4 && hunter.distanceToSqr(dino) < 400.0D) leave();
            else if (!dino.isInWater()) {
                next(Step.LAY, DinoAnimations.ACT_LAY);
                return;
            }
        }
        if (ticks % 15 == 1 || there) dino.getNavigation().moveTo(goal.x, goal.y, goal.z, DinoSpecies.STROLL_MULT * (chased ? 2.0D : 1.4D));
    }

    private void lay() {
        still(null, 0.0F);
        dino.setDeltaMovement(0.0D, Math.min(0.0D, dino.getDeltaMovement().y), 0.0D);
        dino.setDinoAction(DinoAnimations.ACT_LAY);
        young.hold(5);
        int t = ticks - DinoAnimations.BLEND;
        if (t == LET_GO) release();
        if (t == 36) dino.playSound(SoundEvents.FOX_SNIFF, 0.8F, 0.6F);
        if (t >= END) step = Step.DONE;
    }

    /** The hatchling stands where the jaws were, on firm ground. */
    private void release() {
        if (young == null || young.getVehicle() != dino) return;
        Vec3 at = jaws(dino, ticks);
        young.stopRiding();
        double y = Math.max(dino.getY(), at.y - young.getBbHeight());
        if (!young.level().noCollision(young, young.getDimensions(young.getPose()).makeBoundingBox(at.x, y, at.z))) at = dino.position(); // a wall ahead: between its feet
        young.teleportTo(at.x, y, at.z);
        young.setDeltaMovement(Vec3.ZERO);
        young.fallDistance = 0.0F;
    }

    @Override
    public void stop() {
        release();
        if (posed(dino)) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setCradling(null);
        readyAt = dino.tickCount + (hunter != null ? 100 : 1200);
        young = null;
        hunter = null;
        goal = null;
        step = Step.DONE;
    }
}
