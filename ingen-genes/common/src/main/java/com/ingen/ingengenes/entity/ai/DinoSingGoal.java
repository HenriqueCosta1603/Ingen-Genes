package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.block.NoteBlock;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * Tsintaosaurus: the air ways of the left and of the right side run up the hollow crest apart from each other (Prieto-Marquez and
 * Wagner 2013), so here it sings with two voices at once. At dawn and at dusk one begins and the others fall in, each with its own
 * part; hunters that are not starving leave a choir of three or more alone for half a day. It also listens to note blocks: when the
 * player stops, it repeats the tune in the same rhythm. That living animals did this is a guess.
 */
public class DinoSingGoal extends Goal {
    /** Ticks without a note after which it takes the tune for finished. */
    static final int SILENCE = 30;
    private static final double CHOIR = 40.0D;
    private static final int ENOUGH = 3;
    private static final long PROUD = 12000L;
    private static final float STARVING = 90.0F;
    /** The song of the choir: notes of a pentatonic scale in half tones above the lowest, one every BEAT ticks; -1 is a breath. */
    private static final int[] SONG = {0, 3, 7, -1, 5, 7, 10, -1, 12, 10, 7, 5, -1, 7, 3, 0, -1, 0, 3, 7, 12, -1, 10, 7, 0};
    private static final int BEAT = 11;
    /** Parts of the choir in half tones. */
    private static final int[] PARTS = {0, 7, 12, 3};

    private final BaseDinoEntity dino;
    private final DinoTune tune;
    /** The one that began, itself included; null while it follows a note block. */
    @Nullable
    private BaseDinoEntity leader;
    /** Game time of the first beat. */
    private long begin;
    private int part;
    private int voices;
    private boolean singing;
    private int next;
    private long sungAt = Long.MIN_VALUE;
    private boolean done;

    public DinoSingGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.tune = dino.tune();
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean calm() {
        return dino.isAlive() && !dino.isDinoSleeping() && !dino.isInWater() && !dino.isPassenger() && !dino.isHeld()
                && dino.alarmTicks() <= 0 && dino.getTarget() == null && dino.hurtTime == 0;
    }

    private long now() {
        return dino.level().getGameTime();
    }

    /** Number of the present dawn or dusk, or -1 between them. */
    private long hour() {
        long t = dino.level().getDayTime(), h = Math.floorMod(t, 24000L);
        if (h >= 23000L || h < 1500L) return (t + 1000L) / 24000L * 2L;
        return h >= 11500L && h < 13000L ? t / 24000L * 2L + 1L : -1L;
    }

    @Override
    public boolean canUse() {
        if (tune == null || !calm()) return false;
        if (!tune.notes().isEmpty()) {
            if (now() - tune.last() < SILENCE * 4L) {
                leader = null;
                return true;
            }
            tune.forget();
        }
        long hour = hour();
        if (hour < 0 || hour == sungAt || dino.growth() < 0.3F) return false;
        for (BaseDinoEntity m : DinoSenses.mates(dino, CHOIR)) {
            DinoSingGoal song = m.song();
            if (song != null && song.leader == m && song.singing) { // falls in when the first one is under way
                if (dino.getRandom().nextInt(12) != 0) return false;
                leader = m;
                begin = song.begin;
                part = PARTS[++song.voices % PARTS.length];
                return true;
            }
        }
        if (dino.growth() < 0.8F || dino.getRandom().nextInt(reducedTickDelay(160)) != 0) return false;
        leader = dino;
        begin = now() + 10L;
        part = 0;
        voices = 0;
        return true;
    }

    @Override
    public boolean canContinueToUse() {
        return calm() && !done;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        done = false;
        next = 0;
        singing = leader != null;
        if (singing) {
            sungAt = hour();
            dino.song(this);
            next = (int) Math.max(0L, (now() - begin) / BEAT + 1L);
        }
        dino.getNavigation().stop();
        dino.setEatingFrom(null);
        dino.setDinoAction(singing ? DinoAnimations.ACT_SING : DinoAnimations.ACT_NONE);
    }

    @Override
    public void tick() {
        if (leader != null) choir();
        else echo();
    }

    private void choir() {
        dino.getNavigation().stop();
        if (leader != dino && leader != null) face(leader.position());
        long t = now() - begin;
        if (next >= SONG.length) {
            if (t < (SONG.length + 1L) * BEAT) return;
            if (leader == dino && voices + 1 >= ENOUGH) {
                proud(dino);
                for (BaseDinoEntity m : DinoSenses.mates(dino, CHOIR)) proud(m);
            }
            done = true;
            return;
        }
        if (t < (long) next * BEAT) return;
        int half = SONG[next++];
        if (half >= 0) sing(half + part, 0.8F);
    }

    /** The whole herd gains, the young ones and those that kept silent too. */
    private static void proud(BaseDinoEntity d) {
        if (d.tune() != null) d.tune().proudUntil = d.level().getGameTime() + PROUD;
    }

    private void echo() {
        Vec3 from = tune.from();
        List<DinoTune.Note> notes = tune.notes();
        if (from == null || notes.isEmpty()) {
            done = true;
            return;
        }
        if (!singing) {
            dino.getLookControl().setLookAt(from.x, from.y + 1.0D, from.z, 20.0F, 40.0F);
            double near = 4.0D + dino.getBbWidth() * 1.5D;
            if (dino.distanceToSqr(from) > near * near) {
                if (dino.tickCount % 10 == 0) dino.getNavigation().moveTo(from.x, from.y, from.z, 1.1D);
            } else {
                dino.getNavigation().stop();
                face(from);
            }
            if (now() - tune.last() < SILENCE) return;
            dino.getNavigation().stop();
            singing = true;
            tune.deaf = true;
            begin = tune.last() + SILENCE + 10L; // all that heard it start together
            next = 0;
            dino.setDinoAction(DinoAnimations.ACT_SING);
        }
        face(from);
        long t = now() - begin;
        if (next < notes.size()) {
            if (t < notes.get(next).at()) return;
            int note = notes.get(next++).note();
            voices(dino, NoteBlock.getPitchFromNote(note), 1.0F);
            particle(note);
        } else if (t > notes.get(notes.size() - 1).at() + 20) {
            tune.forget();
            done = true;
        }
    }

    private void sing(int half, float loud) {
        voices(dino, pitch(dino) * (float) Math.pow(2.0D, half / 12.0D), loud);
        particle(Math.min(24, half));
    }

    private void particle(int note) {
        if (!(dino.level() instanceof ServerLevel level)) return;
        Vec3 head = dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(dino.getBbWidth() * 2.1D));
        for (int side = -1; side <= 1; side += 2) // one from each side of the crest
            level.sendParticles(ParticleTypes.NOTE, head.x + side * 0.3D, dino.getY() + dino.getBbHeight() * 1.15D + 0.3D, head.z, 0, note / 24.0D, 0.0D, 0.0D, 1.0D);
    }

    private void face(Vec3 to) {
        Vec3 v = to.subtract(dino.position());
        float yaw = (float) (Mth.atan2(v.z, v.x) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 4.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
    }

    /** Two notes at once, a fifth apart: one for each side of the crest. */
    public static void voices(BaseDinoEntity d, float pitch, float loud) {
        float p = Mth.clamp(pitch, 0.5F, 2.0F);
        d.playSound(SoundEvents.NOTE_BLOCK_DIDGERIDOO.value(), 2.2F * loud, p);
        d.playSound(SoundEvents.NOTE_BLOCK_FLUTE.value(), 0.9F * loud, p * 1.498F <= 2.0F ? p * 1.498F : p * 0.749F);
    }

    /** Lowest note of its voice: a hatchling sings an octave above a grown one. */
    public static float pitch(BaseDinoEntity d) {
        return Mth.clamp(1.0F - 0.45F * d.growth(), 0.5F, 1.0F);
    }

    /** A hunter that is not starving looks for easier prey than a herd that has sung in full voice. */
    static boolean deters(BaseDinoEntity hunter, LivingEntity prey) {
        return prey instanceof BaseDinoEntity d && NewDinos.sings(d.speciesId()) && hunter.hunger() < STARVING
                && d.tune() != null && d.tune().proudUntil > d.level().getGameTime();
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_SING) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        if (leader == null && tune != null && singing) tune.forget();
        if (tune != null) tune.deaf = false;
        singing = false;
        leader = null;
        dino.song(null);
    }
}
