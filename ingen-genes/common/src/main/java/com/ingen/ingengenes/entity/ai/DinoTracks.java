package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.track.FootprintBlock;
import com.ingen.ingengenes.track.MireBlock;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayDeque;
import java.util.Deque;

/**
 * The way one dinosaur has come: prints that everybody sees on soft ground, and the trail that a tracker reads on any ground
 * (NewDinos.tracks, DinoTrackGoal) until it leads into water. The spacing follows the trackway of a large theropod at Ardley, Oxfordshire
 * (Day et al. 2002; hips 1.93 m high): walking it took steps of 1.35 m with the feet apart, running steps of 2.8 m with the feet in one line.
 */
public final class DinoTracks {
    /** One point of the trail; {@code wet}: here it went into the water. */
    public record Mark(Vec3 at, long time, boolean wet) {}

    private static final double SPACING = 2.0D;
    private static final int LENGTH = 48;
    /** Ticks a trail can be read; rain leaves a third of it. */
    private static final int FRESH = 4800;
    /** Lighter animals leave no print (kg). */
    private static final double LIGHT = 15.0D;

    private final BaseDinoEntity dino;
    private final Deque<Mark> trail = new ArrayDeque<>();
    @Nullable
    private Vec3 last;
    private double walked;
    private boolean left;

    public DinoTracks(BaseDinoEntity dino) {
        this.dino = dino;
    }

    /** Every tick, server side. */
    public void tick() {
        Vec3 now = dino.position();
        double step = last == null ? 0.0D : now.subtract(last).horizontalDistance();
        last = now;
        if (!(dino.level() instanceof ServerLevel level)) return;
        if (step > 3.0D) { // teleported
            trail.clear();
            return;
        }
        if (dino.isInWater()) {
            if (!trail.isEmpty() && !trail.getLast().wet()) mark(now, level.getGameTime(), true);
            return;
        }
        if (!dino.onGround() || dino.isPassenger() || step < 0.005D) return;
        if (trail.isEmpty() || trail.getLast().at().distanceToSqr(now) >= SPACING * SPACING) mark(now, level.getGameTime(), false);
        walked += step;
        double tall = dino.species().heightM() * dino.getAgeScale() * dino.getScale();
        boolean run = step * 20.0D > 2.0D * Math.sqrt(9.81D * tall * 0.5D) * 0.7D; // about where a walk has to become a run
        if (walked < Math.max(0.35D, tall * (run ? 1.47D : 0.71D))) return;
        walked = 0.0D;
        left = !left;
        if (dino.bodyMass() < LIGHT || !level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return;
        Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.yBodyRot);
        double side = (left ? 1.0D : -1.0D) * tall * (run ? 0.02D : 0.18D);
        MireBlock.tread(level, now.add(ahead.z * side, 0.0D, -ahead.x * side), dino.bodyMass());
        FootprintBlock.press(level, now.add(ahead.z * side, 0.0D, -ahead.x * side), dino.yBodyRot, FootprintBlock.Foot.of(dino.species().clade()),
                tall < 1.0D ? 0 : tall < 3.0D ? 1 : 2);
    }

    private void mark(Vec3 at, long time, boolean wet) {
        trail.addLast(new Mark(at, time, wet));
        if (trail.size() > LENGTH) trail.removeFirst();
    }

    private boolean fresh(Mark m) {
        return dino.level().getGameTime() - m.time() < (dino.level().isRaining() ? FRESH / 3 : FRESH);
    }

    /** The newest point of the trail that lies within reach of the nose, or null. */
    @Nullable
    public Mark near(Vec3 nose, double radius) {
        Mark best = null;
        for (Mark m : trail) {
            if (fresh(m) && Math.abs(m.at().y - nose.y) < 4.0D && m.at().subtract(nose).horizontalDistanceSqr() < radius * radius) best = m;
        }
        return best;
    }

    /** Where it leads on from there; null at the end of the trail. */
    @Nullable
    public Mark after(Mark from) {
        for (Mark m : trail) {
            if (m.time() > from.time()) return m;
        }
        return null;
    }

    public int length() {
        return trail.size();
    }

    /** The heading from one point to the next, in degrees. */
    static float heading(Vec3 from, Vec3 to) {
        return (float) (Mth.atan2(to.z - from.z, to.x - from.x) * Mth.RAD_TO_DEG) - 90.0F;
    }
}
