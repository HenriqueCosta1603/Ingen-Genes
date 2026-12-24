package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.storage.ServerLevelData;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;

/**
 * The storm (Centrosaurus). Whole herds of it, more than a thousand animals at one place, lie in layers of mud on a
 * coastal plain that storms put under water; they were poor swimmers (Eberth et al. 2010). Here the herd is ahead
 * of the flood: about a minute before the rain it raises its noses and calls, then goes up to the highest ground
 * nearby. There the young stand in the middle and the grown ones round them, facing out, heads low against the rain. The
 * hungry go off to graze and come back. When it has cleared up all go back to where they came from. That they felt a
 * storm coming and went uphill is a guess, taken from elephants, which move towards rain that is still far away.
 */
public class DinoRefugeGoal extends Goal {
    /** Ticks before the first drop at which they smell it. */
    private static final int AHEAD = 1200;
    private static final double HEARS = 32.0D;
    private static final int SEEK = 40;
    private static final int SMELL = 110;
    /** Ticks without rain before they go back. */
    private static final int CLEAR = 200;
    private static final int HOMEWARD = 900;
    private static final double PACE = DinoSpecies.STROLL_MULT * 2.0D;

    /** One storm of one herd; every member holds the same object. */
    public static final class Refuge {
        private final Vec3 top;
        private final long since;
        private long wet;
        private final List<BaseDinoEntity> herd = new ArrayList<>();

        private Refuge(Vec3 top, long now) {
            this.top = top;
            this.since = now;
            this.wet = now;
        }

        public Vec3 top() {
            return top;
        }

        private boolean back(long now) {
            return now - wet > CLEAR;
        }

        private boolean over(long now) {
            return now - wet > CLEAR + HOMEWARD;
        }

        private void join(BaseDinoEntity d) {
            if (!herd.contains(d)) herd.add(d);
            d.setRefuge(this);
        }

        /** The grown ones in a ring as wide as they need, the young inside it. */
        private Vec3 place(BaseDinoEntity d) {
            herd.removeIf(o -> !o.isAlive() || o.refuge() != this);
            boolean old = d.growth() >= 0.5F;
            int slot = 0, old_ = 0, same = 0;
            double width = 1.0D;
            for (BaseDinoEntity o : herd) {
                boolean grown = o.growth() >= 0.5F;
                if (grown) {
                    old_++;
                    width = Math.max(width, o.getBbWidth());
                }
                if (grown != old) continue;
                same++;
                if (o.getId() < d.getId()) slot++;
            }
            double ring = Math.max(old_ < herd.size() ? width * 1.8D : width * 1.3D, old_ * width * 1.5D / (2.0D * Math.PI));
            double r = old ? old_ == 1 && herd.size() == 1 ? 0.0D : ring : same == 1 ? 0.0D : Math.min(ring - width, 0.7D * Math.sqrt(slot + 1.0D));
            double a = 2.0D * Math.PI * slot / Math.max(1, same);
            return top.add(Math.cos(a) * r, 0.0D, Math.sin(a) * r);
        }
    }

    private final BaseDinoEntity dino;
    private int nextLook;
    @Nullable
    private Vec3 from;
    private int ticks;
    private int stood;
    private int grazeUntil;
    private int stuck;
    private boolean settled;
    @Nullable
    private Vec3 mark;

    public DinoRefugeGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean able() {
        return dino.isAlive() && dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.hurtTime == 0
                && !dino.isHeld() && !dino.isPassenger() && !dino.isLeashed();
    }

    /** 0 = fair, 1 = rain within a minute, 2 = rain. */
    private int weather() {
        if (!(dino.level() instanceof ServerLevel level) || !level.dimensionType().hasSkyLight()) return 0;
        if (level.isRaining()) return 2;
        if (!(level.getLevelData() instanceof ServerLevelData data)) return 0;
        if (data.isRaining()) return 2; // the first seconds, while the sky is still getting dark
        return level.getGameRules().getBoolean(GameRules.RULE_WEATHER_CYCLE) && data.getClearWeatherTime() <= 0 && data.getRainTime() > 0 && data.getRainTime() <= AHEAD ? 1 : 0;
    }

    @Override
    public boolean canUse() {
        long now = dino.level().getGameTime();
        Refuge r = dino.refuge();
        if (r != null) {
            if (!r.over(now)) return able() && (dino.tickCount >= grazeUntil || r.back(now));
            dino.setRefuge(null);
            from = null;
        }
        if (dino.tickCount < nextLook) return false;
        nextLook = dino.tickCount + 40 + dino.getRandom().nextInt(40);
        if (!able() || weather() == 0) return false;
        List<BaseDinoEntity> mates = DinoSenses.mates(dino, HEARS);
        for (BaseDinoEntity m : mates) {
            if (m.refuge() == null || m.refuge().back(now)) continue;
            m.refuge().join(dino);
            return true;
        }
        if (dino.growth() < 0.5F) return false; // the grown ones know the land
        r = new Refuge(highest(), now);
        r.join(dino);
        for (BaseDinoEntity m : mates) if (m.refuge() == null) r.join(m);
        return true;
    }

    private static Vec3 ground(Level level, double x, double z) {
        return new Vec3(x, level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Mth.floor(x), Mth.floor(z)), z);
    }

    /** The best height within reach: high, not far, with room for a herd, away from water. On flat land they stay where they are. */
    private Vec3 highest() {
        Level level = dino.level();
        record Spot(Vec3 at, double score) {}
        List<Spot> spots = new ArrayList<>();
        BlockPos at = dino.blockPosition();
        for (int x = -SEEK; x <= SEEK; x += 4) {
            for (int z = -SEEK; z <= SEEK; z += 4) {
                double far = Math.sqrt(x * x + z * z);
                if (far > SEEK || !level.hasChunkAt(at.offset(x, 0, z))) continue;
                Vec3 p = ground(level, at.getX() + x + 0.5D, at.getZ() + z + 0.5D);
                BlockPos b = BlockPos.containing(p);
                if (Math.abs(p.y - dino.getY()) > 24.0D || level.getBlockState(b.below()).is(BlockTags.LOGS) || !DinoSenses.firm(level, b)) continue;
                spots.add(new Spot(p, p.y - 0.12D * far));
            }
        }
        spots.sort(Comparator.comparingDouble(s -> -s.score()));
        Vec3 best = dino.position();
        double score = best.y + room(level, best) + 1.0D; // not for a single step
        for (int i = 0; i < Math.min(40, spots.size()); i++) {
            Spot s = spots.get(i);
            if (s.score() <= score) break; // the rest is lower still
            double v = s.score() + room(level, s.at()) - 4.0D * walls(level, dino.position(), s.at());
            if (v > score) {
                score = v;
                best = s.at();
            }
        }
        return best;
    }

    /** 0 = level all round; less for every side on which it drops, rises or is wet. */
    private static double room(Level level, Vec3 p) {
        double out = 0.0D;
        for (int i = 0; i < 8; i++) {
            double a = i * Math.PI / 4.0D;
            Vec3 q = ground(level, p.x + Math.cos(a) * 5.0D, p.z + Math.sin(a) * 5.0D);
            if (!level.getFluidState(BlockPos.containing(q).below()).isEmpty()) out -= 1.0D;
            else if (Math.abs(q.y - p.y) > 1.5D) out -= 0.6D;
        }
        return out;
    }

    /** Steps on the straight way that it cannot climb, and water. */
    private static int walls(Level level, Vec3 a, Vec3 b) {
        int n = Math.max(1, Mth.ceil(a.distanceTo(b))), out = 0;
        double y = a.y;
        for (int i = 1; i <= n; i++) {
            Vec3 q = a.lerp(b, i / (double) n);
            q = ground(level, q.x, q.z);
            if (Math.abs(q.y - y) > 1.3D || !level.getFluidState(BlockPos.containing(q).below()).isEmpty()) out++;
            y = q.y;
        }
        return out;
    }

    @Override
    public void start() {
        ticks = 0;
        stood = 0;
        stuck = 0;
        settled = false;
        mark = null;
        if (from == null) from = dino.position();
        dino.setDinoSleeping(false);
        dino.setEatingFrom(null);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }

    @Override
    public boolean canContinueToUse() {
        Refuge r = dino.refuge();
        return r != null && able() && !r.over(dino.level().getGameTime()) && dino.tickCount >= grazeUntil;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void stop() {
        int a = dino.dinoAction();
        if (a == DinoAnimations.ACT_SCENT || a == DinoAnimations.ACT_BRACE || a == DinoAnimations.ACT_REST) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }

    @Override
    public void tick() {
        Refuge r = dino.refuge();
        if (r == null) return;
        long now = dino.level().getGameTime();
        int sky = weather();
        if (sky > 0) r.wet = now;
        ticks++;
        if (r.back(now)) {
            home(r);
        } else if (now - r.since < SMELL) {
            smell(r, now);
        } else if (!settled) {
            climb(r);
        } else {
            stand(r, sky, now);
        }
    }

    private void act(int action) {
        if (dino.dinoAction() != action) dino.setDinoAction(action);
    }

    /** Noses into the wind, one after the other; the first one calls. */
    private void smell(Refuge r, long now) {
        dino.getNavigation().stop();
        int turn = Math.max(0, r.herd.indexOf(dino)) * 6;
        if (now - r.since < turn) return;
        if (dino.growth() >= 0.3F) act(DinoAnimations.ACT_SCENT);
        if (now - r.since == Math.min(turn, 40) + 30 && dino.growth() >= 0.5F && r.herd.indexOf(dino) < 3) dino.callSound();
    }

    private void climb(Refuge r) {
        act(DinoAnimations.ACT_NONE);
        Vec3 to = r.place(dino);
        to = ground(dino.level(), to.x, to.z);
        if (to.y < r.top.y - 3.0D) to = r.top; // over the edge: rather a little crowded
        double far = DinoTrail.flat(dino.position(), to);
        if (far < 1.3D || stuck > 5 || stuck > 1 && far < 7.0D) {
            settled = true;
            stood = 0;
            dino.getNavigation().stop();
            return;
        }
        go(to, far, dino.growth() < 0.5F ? PACE * 1.2D : PACE);
    }

    /** In stretches that its navigation can plan; round an obstacle when it gets no further. */
    private void go(Vec3 to, double far, double pace) {
        if (ticks % 60 == 0) {
            if (mark != null && DinoTrail.flat(mark, dino.position()) < 1.2D) {
                stuck++;
                Vec3 round = DefaultRandomPos.getPosTowards(dino, 10, 5, to, Math.PI / 1.5D);
                if (round != null) dino.getNavigation().moveTo(round.x, round.y, round.z, pace);
                mark = dino.position();
                return;
            }
            mark = dino.position();
        }
        if (ticks % 20 != 1 && !dino.getNavigation().isDone()) return;
        Vec3 next = far > 12.0D ? dino.position().lerp(to, 12.0D / far) : to;
        next = far > 12.0D ? ground(dino.level(), next.x, next.z) : to;
        if (!dino.getNavigation().moveTo(next.x, next.y, next.z, pace) && far < 6.0D) dino.getMoveControl().setWantedPosition(to.x, to.y, to.z, pace); // too short a way for so wide an animal
    }

    /** The grown ones turn their backs on the young; those lie down between them. */
    private void stand(Refuge r, int sky, long now) {
        dino.getNavigation().stop();
        stood++;
        if (stood % 40 == 0 && DinoTrail.flat(dino.position(), r.top) > 14.0D && stuck <= 5) { // pushed away
            settled = false;
            return;
        }
        boolean old = dino.growth() >= 0.5F;
        if (old && r.herd.size() > 1) {
            Vec3 out = dino.position().subtract(r.top);
            float to = (float) (Mth.atan2(out.z, out.x) * Mth.RAD_TO_DEG) - 90.0F;
            dino.setYRot(Mth.approachDegrees(dino.getYRot(), to, 2.0F));
            dino.yBodyRot = dino.getYRot();
            dino.yHeadRot = dino.getYRot();
        }
        if (stood < 30) return;
        act(sky < 2 ? old ? DinoAnimations.ACT_SCENT : DinoAnimations.ACT_NONE : old ? DinoAnimations.ACT_BRACE : DinoAnimations.ACT_REST);
        if (sky == 2 && old && stood % 100 == 95 && dino.level() instanceof ServerLevel server && server.isRainingAt(dino.blockPosition().above(2))) { // shakes the water off
            server.sendParticles(ParticleTypes.SPLASH, dino.getX(), dino.getY() + dino.getBbHeight() * 0.8D, dino.getZ(), 30, dino.getBbWidth() * 0.5D, 0.3D, dino.getBbWidth() * 0.5D, 0.1D);
            dino.playSound(SoundEvents.WOLF_SHAKE, 0.6F, 0.6F);
        }
        if (stood > 500 + dino.getId() % 7 * 40 && (dino.hunger() > 45.0F || dino.thirst() > 60.0F || !old)) grazeUntil = dino.tickCount + 300;
    }

    private void home(Refuge r) {
        act(DinoAnimations.ACT_NONE);
        double far = from == null ? 0.0D : DinoTrail.flat(dino.position(), from);
        if (far < 5.0D || stuck > 8) {
            dino.setRefuge(null);
            from = null;
            return;
        }
        go(from, far, DinoSpecies.STROLL_MULT * 1.3D);
    }
}
