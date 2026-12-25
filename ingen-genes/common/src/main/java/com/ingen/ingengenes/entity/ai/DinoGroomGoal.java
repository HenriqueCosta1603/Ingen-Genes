package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Two of a herd clean each other (Huayangosaurus): they stand neck beside neck, facing opposite ways, and nibble with their front teeth
 * between the plates of the other's neck, where neither reaches alone. Both heal a little; then they let go for half a day.
 * A player with a brush can do the same for one of them: it holds still and nibbles the air, as a scratched horse does.
 * A guess after horses and deer; what is known are the teeth at the front of the mouth, which all later plated dinosaurs have lost.
 */
public class DinoGroomGoal extends Goal {
    /** Length of the clip "groom" in ticks. */
    private static final int CLIP = 80;
    private static final int LENGTH = CLIP * 3;
    private static final double SEARCH = 16.0D;
    /** How long it holds still for a stroke of the brush. */
    private static final int STROKE = 70;

    /** One meeting; both hold the same. */
    private static final class Meeting {
        final BaseDinoEntity a, b;
        final Vec3 atA, atB, ahead;
        final long until;
        boolean readyA, readyB, over;
        /** Game time of the first bite, 0 while they still find their places. */
        long begin;

        Meeting(BaseDinoEntity a, BaseDinoEntity b, Vec3 atA, Vec3 atB, Vec3 ahead) {
            this.a = a;
            this.b = b;
            this.atA = atA;
            this.atB = atB;
            this.ahead = ahead;
            this.until = a.level().getGameTime() + 400L;
        }
    }

    /** What an animal keeps about it between two meetings. */
    public static final class State {
        @Nullable
        private Meeting meeting;
        /** Game time from which it itches again; set at the first look, so that a new herd does not start all at once. */
        private long itchAt = -1L;
        private long brushedUntil;

        /** A player strokes it with a brush; false while the last stroke has just begun. */
        public boolean brush(BaseDinoEntity dino) {
            long now = dino.level().getGameTime();
            if (brushedUntil - now > STROKE - 10) return false;
            brushedUntil = now + STROKE;
            return true;
        }
    }

    private final BaseDinoEntity dino;
    private boolean brushed;
    private int ticks;

    public DinoGroomGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private long now() {
        return dino.level().getGameTime();
    }

    /** Nothing keeps it from standing still for a while; also asked before a player may brush it. */
    public static boolean calm(BaseDinoEntity d) {
        return d.isAlive() && !d.isDinoSleeping() && !d.isInWater() && !d.isPassenger() && !d.isLeashed() && !d.isHeld() && !d.isInLove()
                && d.alarmTicks() <= 0 && d.getTarget() == null && d.hurtTime == 0;
    }

    private static boolean itches(BaseDinoEntity d) {
        State s = d.grooming();
        long now = d.level().getGameTime();
        if (s.itchAt < 0L) s.itchAt = now + d.getRandom().nextInt(4000);
        return calm(d) && d.growth() >= 1.0F && s.meeting == null && now >= s.brushedUntil && d.hunger() < 75.0F && d.thirst() < 75.0F
                && now >= s.itchAt;
    }

    @Nullable
    private Meeting propose() {
        BaseDinoEntity with = null;
        for (BaseDinoEntity o : DinoSenses.mates(dino, SEARCH)) {
            if (itches(o) && (with == null || o.distanceToSqr(dino) < with.distanceToSqr(dino))) with = o;
        }
        if (with == null) return null;
        double size = (dino.getAgeScale() * dino.getScale() + with.getAgeScale() * with.getScale()) * 0.5D;
        double far = NewDinos.groomAhead(dino.speciesId()) * size * 0.5D, side = NewDinos.groomAside(dino.speciesId()) * size * 0.5D;
        Vec3 mid = dino.position().add(with.position()).scale(0.5D), way = with.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        way = way.lengthSqr() < 0.01D ? new Vec3(1.0D, 0.0D, 0.0D) : way.normalize();
        for (int i = 0; i < 8; i++) { // turns the line between them until both have room
            Vec3 w = way.yRot((i + 1) / 2 * (i % 2 == 0 ? 1 : -1) * 0.4F), right = new Vec3(-w.z, 0.0D, w.x);
            Vec3 half = w.scale(far).add(right.scale(side)); // each has the other ahead and to its right
            Vec3 a = DinoPairGoal.floor(dino, mid.subtract(half)), b = DinoPairGoal.floor(with, mid.add(half));
            if (a != null && b != null && Math.abs(a.y - b.y) <= 0.2D) return new Meeting(dino, with, a, b, w);
        }
        dino.grooming().itchAt = now() + 400L; // too narrow here
        return null;
    }

    @Override
    public boolean canUse() {
        State s = dino.grooming();
        if (s.meeting != null && s.meeting.over) s.meeting = null;
        if (!calm(dino)) return false;
        brushed = now() < s.brushedUntil;
        if (brushed) return true;
        if (s.meeting == null && dino.getRandom().nextInt(reducedTickDelay(40)) == 0 && itches(dino)) {
            Meeting m = propose();
            if (m != null) m.a.grooming().meeting = m.b.grooming().meeting = m;
        }
        return s.meeting != null;
    }

    @Override
    public boolean canContinueToUse() {
        if (!calm(dino)) return false;
        State s = dino.grooming();
        return brushed ? now() < s.brushedUntil : s.meeting != null && !s.meeting.over;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        ticks = 0;
        dino.setEatingFrom(null);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }

    @Override
    public void tick() {
        ticks++;
        if (brushed) {
            dino.getNavigation().stop();
            dino.setDinoAction(DinoAnimations.ACT_GROOM);
            return;
        }
        Meeting m = dino.grooming().meeting;
        if (m == null || m.over) return;
        boolean first = m.a == dino;
        BaseDinoEntity other = first ? m.b : m.a;
        if (!calm(other) || m.begin == 0L && now() > m.until) {
            m.over = true;
            return;
        }
        boolean ready = settle(dino, first ? m.atA : m.atB, first ? m.ahead : m.ahead.reverse(), ticks, DinoAnimations.ACT_GROOM);
        if (m.begin == 0L) {
            if (first) m.readyA = ready; else m.readyB = ready;
            if (m.readyA && m.readyB) m.begin = now() + 4L;
            return;
        }
        int t = (int) (now() - m.begin);
        if (t < 0) return;
        dino.setDinoAction(DinoAnimations.ACT_GROOM);
        nibble(t, other);
        if (t >= LENGTH) {
            m.over = true;
            m.a.grooming().itchAt = now() + 9000L + dino.getRandom().nextInt(6000);
            m.b.grooming().itchAt = now() + 9000L + dino.getRandom().nextInt(6000);
            hearts(m.a);
            hearts(m.b);
        }
    }

    /** Crumbs of old skin fall from the neck of the other; every other second it is a little better off. */
    private void nibble(int t, BaseDinoEntity other) {
        if (!(dino.level() instanceof ServerLevel level) || t % 10 != 5) return;
        int beat = t % CLIP;
        if (beat > 35 && beat < 45) return; // both rest with half closed eyes
        Vec3 neck = other.position().add(Vec3.directionFromRotation(0.0F, other.yBodyRot).scale(1.35D * other.getScale())).add(0.0D, 1.15D * other.getScale(), 0.0D);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.PACKED_MUD.defaultBlockState()), neck.x, neck.y, neck.z, 2, 0.12D, 0.1D, 0.12D, 0.0D);
        dino.playSound(SoundEvents.BRUSH_GENERIC, 0.35F, 1.5F + dino.getRandom().nextFloat() * 0.3F);
        if (t % 40 == 5) other.heal(1.0F);
    }

    public static void hearts(BaseDinoEntity d) {
        if (d.level() instanceof ServerLevel level) level.sendParticles(ParticleTypes.HEART, d.getX(), d.getY() + d.getBbHeight() + 0.2D, d.getZ(), 2, 0.4D, 0.2D, 0.4D, 0.0D);
    }

    /** Walks to its place and turns that way; true once it stands there. While it holds the given pose it is only pushed back into place. */
    static boolean settle(BaseDinoEntity dino, Vec3 at, Vec3 ahead, int ticks, int pose) {
        Vec3 off = at.subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        double far = off.length();
        if (far > 1.5D && dino.dinoAction() != pose) {
            if (ticks % 12 == 1 || dino.getNavigation().isDone()) {
                if (!dino.getNavigation().moveTo(at.x, at.y, at.z, 0, DinoSpecies.STROLL_MULT * 1.3D)) dino.getMoveControl().setWantedPosition(at.x, at.y, at.z, DinoSpecies.STROLL_MULT * 1.3D);
            }
            return false;
        }
        dino.getNavigation().stop();
        if (far > 0.05D) dino.setDeltaMovement(off.scale(Math.min(0.06D, far * 0.3D) / far).add(0.0D, dino.getDeltaMovement().y, 0.0D)); // the last steps sideways or back
        return DinoPairGoal.turn(dino, dino.position().add(ahead.scale(8.0D)), 5.0F) && far <= 0.15D;
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_GROOM) dino.setDinoAction(DinoAnimations.ACT_NONE);
        State s = dino.grooming();
        if (brushed) {
            s.itchAt = Math.max(s.itchAt, now() + 6000L);
        } else if (s.meeting != null) {
            if (!s.meeting.over || s.meeting.begin == 0L || now() - s.meeting.begin < LENGTH) s.itchAt = now() + 600L; // disturbed: later
            s.meeting.over = true;
            s.meeting = null;
        }
        dino.getNavigation().stop();
    }
}
