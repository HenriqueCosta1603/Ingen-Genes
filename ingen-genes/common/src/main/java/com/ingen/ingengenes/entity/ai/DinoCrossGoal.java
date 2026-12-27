package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;

/**
 * From island to island (Europasaurus). At least 21 of them, of all ages, lie in one layer of sea floor; one explanation
 * is that a herd drowned while it crossed a tidal flat (Carballido et al. 2020). Now and then the herd goes over to the
 * far shore of a lake, a river or a sound: it gathers at the edge, the heaviest goes in first, the other grown ones follow in a line and
 * the young swim close beside them. On land each shakes the water off. Whoever has fed one of them can sit up and is
 * carried over, with the whole herd. The line, the places of the young and the passengers are guesses.
 */
public class DinoCrossGoal extends Goal {
    /** Blocks to the edge of the water, and the width of the water. */
    private static final int WALK = 20;
    private static final int NARROWEST = 5;
    private static final int WIDEST = 56;
    private static final int GATHER = 260;
    private static final int LONGEST = 2400;
    private static final int SHAKE = 40;
    /** Ticks between two crossings of one herd on its own account. */
    private static final int REST = 12000;
    /** Blocks per tick, for a grown one. */
    private static final double SPEED = 0.115D;
    /** Share of the height that lies under water. */
    private static final double DRAUGHT = 0.66D;
    private static final double LENGTH = 6.0D;

    /** Edge, far shore and the way between them. */
    public record Lane(Vec3 from, Vec3 to, Vec3 way, double length, double surface) {}

    /** One crossing; every member holds the same object. */
    public static final class Crossing {
        private final Lane lane;
        private final List<BaseDinoEntity> file = new ArrayList<>();
        private final List<BaseDinoEntity> young = new ArrayList<>();
        private final long began;
        private boolean off;

        private Crossing(Lane lane, long now) {
            this.lane = lane;
            this.began = now;
        }

        private double along(BaseDinoEntity d) {
            return (d.getX() - lane.from.x) * lane.way.x + (d.getZ() - lane.from.z) * lane.way.z;
        }

        private void drop(BaseDinoEntity d) {
            file.remove(d);
            young.remove(d);
        }

        private int size() {
            return file.size() + young.size();
        }
    }

    private enum Step { GATHER, SHORE, SWIM, LAND, SHAKE }

    private final BaseDinoEntity dino;
    private Step step = Step.GATHER;
    private int ticks;
    private int nextLook;
    private boolean wet;

    public DinoCrossGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.nextLook = 600 + dino.getRandom().nextInt(2400);
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private static double size(BaseDinoEntity d) {
        return Math.max(0.1D, d.getAgeScale() * d.getScale());
    }

    private static boolean fit(BaseDinoEntity d) {
        return d.isAlive() && !d.isDinoSleeping() && !d.isLeashed() && !d.isPassenger() && !d.isHeld() && !d.isInLove() && d.getTarget() == null;
    }

    // ------------------------------------------------------------------ the way over
    /** Water at the top of this column: height of its surface, or NaN on land. */
    private static double water(Level level, int x, int z) {
        BlockPos p = new BlockPos(x, level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) - 1, z);
        return level.getFluidState(p).is(FluidTags.WATER) ? p.getY() + level.getFluidState(p).getHeight(level, p) : Double.NaN;
    }

    private static int ground(Level level, int x, int z) {
        return level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
    }

    /** The shortest way over open water near this animal, or null. */
    @Nullable
    public static Lane look(BaseDinoEntity dino) {
        Level level = dino.level();
        Lane best = null;
        double score = Double.MAX_VALUE;
        for (int a = 0; a < 32; a++) {
            double dx = Math.cos(a * Math.PI / 16.0D), dz = Math.sin(a * Math.PI / 16.0D);
            int edge = -1;
            double top = 0.0D;
            for (int i = 1; i <= WALK + WIDEST; i++) {
                int x = Mth.floor(dino.getX() + dx * i), z = Mth.floor(dino.getZ() + dz * i);
                if (!level.hasChunk(x >> 4, z >> 4)) break;
                double w = water(level, x, z);
                if (edge < 0) {
                    if (Double.isNaN(w)) {
                        if (i > WALK) break;
                        continue;
                    }
                    edge = i;
                    top = w;
                    continue;
                }
                if (!Double.isNaN(w)) {
                    if (Math.abs(w - top) > 0.6D || i - edge > WIDEST) break; // a fall, or the open sea
                    continue;
                }
                int land = ground(level, x, z);
                if (i - edge < NARROWEST || land - top > 1.2D || land < top - 0.5D) break;
                int bx = Mth.floor(dino.getX() + dx * (i + 3)), bz = Mth.floor(dino.getZ() + dz * (i + 3));
                if (!Double.isNaN(water(level, bx, bz)) || Math.abs(ground(level, bx, bz) - land) > 2) break; // a mere rock
                double half = (edge + i) * 0.5D, aside = Math.max(4.0D, (i - edge) * 0.4D);
                boolean corner = false; // cutting a corner is no crossing: there it would simply walk round
                for (int k = -1; k <= 1; k += 2) corner |= Double.isNaN(water(level, Mth.floor(dino.getX() + dx * half - dz * aside * k), Mth.floor(dino.getZ() + dz * half + dx * aside * k)));
                if (corner) break;
                double s = edge * 0.7D + (i - edge);
                if (s < score) {
                    score = s;
                    double e = edge - 0.8D;
                    Vec3 from = new Vec3(dino.getX() + dx * e, ground(level, Mth.floor(dino.getX() + dx * e), Mth.floor(dino.getZ() + dz * e)), dino.getZ() + dz * e);
                    best = new Lane(from, new Vec3(dino.getX() + dx * (i + 0.5D), land, dino.getZ() + dz * (i + 0.5D)), new Vec3(dx, 0.0D, dz), i + 0.5D - e, top);
                }
                break;
            }
        }
        return best;
    }

    /** Takes the herd over; the one named goes first. */
    public static boolean begin(BaseDinoEntity first, Lane lane) {
        Crossing c = new Crossing(lane, first.level().getGameTime());
        c.file.add(first);
        List<BaseDinoEntity> herd = new ArrayList<>(DinoSenses.mates(first, 24.0D));
        herd.removeIf(d -> d.crossing() != null || !fit(d));
        herd.sort(Comparator.comparingDouble(d -> -d.bodyMass()));
        for (BaseDinoEntity d : herd) {
            if (d.growth() >= 0.6F) {
                if (c.file.size() < 10) c.file.add(d);
            } else if (c.young.size() < 10) c.young.add(d);
        }
        for (BaseDinoEntity d : c.file) d.cross(c);
        for (BaseDinoEntity d : c.young) d.cross(c);
        first.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
        first.callSound();
        return true;
    }

    /** A player who has fed it sits up: true if there is a far shore to go to, or if they are on their way already. */
    public static boolean board(BaseDinoEntity dino, Player player) {
        if (dino.isVehicle() || dino.growth() < 0.8F || !fit(dino) && dino.crossing() == null) return false;
        if (dino.crossing() == null) {
            Lane lane = look(dino);
            if (lane == null) return false;
            begin(dino, lane);
        }
        return player.startRiding(dino);
    }

    // ------------------------------------------------------------------ goal
    @Override
    public boolean canUse() {
        Crossing c = dino.crossing();
        if (c != null) return true;
        if (dino.tickCount < nextLook || dino.growth() < 0.8F) return false;
        nextLook = dino.tickCount + 300 + dino.getRandom().nextInt(300);
        if (!fit(dino) || dino.alarmTicks() > 0 || !dino.level().isDay() || dino.isVehicle()) return false;
        long now = dino.level().getGameTime();
        if (now < dino.crossedAt() + REST) return false;
        List<BaseDinoEntity> herd = DinoSenses.mates(dino, 24.0D);
        if (herd.isEmpty()) return false;
        for (BaseDinoEntity d : herd) {
            if (d.crossing() != null || d.isVehicle() || d.getTarget() != null) return false;
            if (d.growth() >= 0.8F && d.bodyMass() > dino.bodyMass()) return false; // the heaviest decides
        }
        Lane lane = look(dino);
        return lane != null && begin(dino, lane);
    }

    @Override
    public boolean canContinueToUse() {
        return dino.crossing() != null;
    }

    /** In the water nothing holds it up. */
    @Override
    public boolean isInterruptable() {
        return !dino.isInWater() && step != Step.SWIM;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        if (step == Step.GATHER) ticks = 0;
        dino.getNavigation().stop();
    }

    @Override
    public void stop() {
        int a = dino.dinoAction();
        if (a == DinoAnimations.ACT_SWIM || a == DinoAnimations.ACT_SHAKE) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        if (dino.crossing() == null) step = Step.GATHER;
    }

    private void to(Step next) {
        step = next;
        ticks = 0;
    }

    @Override
    public void tick() {
        Crossing c = dino.crossing();
        if (c == null) return;
        long now = dino.level().getGameTime();
        c.file.removeIf(d -> !d.isAlive() || d.crossing() != c);
        c.young.removeIf(d -> !d.isAlive() || d.crossing() != c);
        if (now - c.began > LONGEST) {
            finish(c);
            return;
        }
        ticks++;
        if (dino.isInWater()) wet = true;
        switch (step) {
            case GATHER -> gather(c, now);
            case SHORE -> shore(c);
            case SWIM -> swim(c);
            case LAND -> land(c);
            case SHAKE -> shake(c);
        }
    }

    /** Where it stands in the line: how far behind the first, and how far aside. */
    private double behind(Crossing c) {
        int i = c.file.indexOf(dino);
        if (i > 0) return c.along(c.file.get(i - 1)) - LENGTH * (size(dino) + size(c.file.get(i - 1))) * 0.5D;
        BaseDinoEntity beside = i < 0 ? beside(c) : null;
        return beside == null ? Double.MAX_VALUE : c.along(beside) + (0.5D - c.young.indexOf(dino) / 2 % 2) * size(beside);
    }

    /** The young swim beside the second, the third and so on; with only one grown one, beside that. */
    @Nullable
    private BaseDinoEntity beside(Crossing c) {
        int n = c.file.size(), k = c.young.indexOf(dino);
        return n == 0 ? null : n == 1 ? c.file.get(0) : c.file.get(1 + k / 2 % (n - 1));
    }

    private double aside(Crossing c) {
        int k = c.young.indexOf(dino);
        if (k < 0) return 0.0D;
        BaseDinoEntity g = beside(c);
        return g == null ? 0.0D : (k % 2 == 0 ? 1.0D : -1.0D) * (g.getBbWidth() * 0.5D + dino.getBbWidth() * 0.5D + 0.35D);
    }

    private void gather(Crossing c, long now) {
        int i = c.file.indexOf(dino), n = i >= 0 ? i : c.file.size() + c.young.indexOf(dino);
        Vec3 side = new Vec3(-c.lane.way.z, 0.0D, c.lane.way.x);
        Vec3 at = c.lane.from.subtract(c.lane.way.scale(1.0D + n / 2 * 2.6D)).add(side.scale((n % 2 == 0 ? 1.0D : -1.0D) * (n == 0 ? 0.0D : 1.4D)));
        if (ticks % 20 == 1 && dino.position().distanceToSqr(at) > 4.0D) walk(at, 1.5D);
        else if (dino.getNavigation().isDone()) dino.getLookControl().setLookAt(c.lane.to.x, c.lane.to.y + 1.0D, c.lane.to.z);
        if (i == 0 && !c.off) {
            boolean all = true;
            for (BaseDinoEntity d : c.file) all &= c.lane.from.distanceToSqr(d.position()) < 90.0D;
            for (BaseDinoEntity d : c.young) all &= c.lane.from.distanceToSqr(d.position()) < 90.0D;
            if (all && now - c.began > 40L || now - c.began > GATHER) {
                c.off = true;
                dino.callSound();
                for (BaseDinoEntity d : new ArrayList<>(c.file)) if (c.lane.from.distanceToSqr(d.position()) > 900.0D) leave(d, c);
                for (BaseDinoEntity d : new ArrayList<>(c.young)) if (c.lane.from.distanceToSqr(d.position()) > 900.0D) leave(d, c);
            }
        }
        if (c.file.isEmpty()) finish(c);
        else if (c.off && (i == 0 || behind(c) > -2.0D)) to(Step.SHORE);
    }

    private static void leave(BaseDinoEntity d, Crossing c) {
        c.drop(d);
        d.cross(null);
    }

    private void walk(Vec3 at, double pace) {
        dino.getNavigation().moveTo(at.x, at.y, at.z, DinoSpecies.STROLL_MULT * pace);
    }

    /** To the edge on its feet. */
    private void shore(Crossing c) {
        double d = dino.position().subtract(c.lane.from).horizontalDistanceSqr();
        if (d < 5.0D || c.along(dino) > -0.5D && d < 25.0D || dino.isInWater() || ticks > 160) {
            dino.getNavigation().stop();
            to(Step.SWIM);
            return;
        }
        if (ticks % 10 == 1) walk(c.lane.from, 1.6D);
    }

    /** Straight over; it wades where it can and swims where it must. */
    private void swim(Crossing c) {
        Lane l = c.lane;
        double p = c.along(dino);
        boolean in = dino.isInWater();
        if (p > l.length - 0.4D && !in && dino.onGround() || ticks > 40 && !in && dino.onGround() && p > l.length * 0.6D) {
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            to(Step.LAND);
            return;
        }
        double want = SPEED * Mth.clamp(0.55D + size(dino) * 0.45D, 0.6D, 1.1D);
        double gap = behind(c) - p;
        double v = gap > 1.0E6D ? want : Mth.clamp(gap * 0.12D, 0.0D, want * 1.35D); // the others keep their place in the line
        if (gap <= 1.0E6D && p > l.length - 4.0D) v = Math.max(v, want * 0.7D); // near the shore each for itself
        double off = (dino.getX() - l.from.x) * -l.way.z + (dino.getZ() - l.from.z) * l.way.x;
        double aim = p > l.length - 3.0D ? off : aside(c);
        double s = Mth.clamp((aim - off) * 0.06D, -0.05D, 0.05D);
        double deep = dino.getFluidHeight(FluidTags.WATER), y = dino.getDeltaMovement().y;
        if (in) {
            double keel = dino.getBbHeight() * DRAUGHT;
            y = deep > keel - 0.35D ? Mth.clamp((deep - keel) * 0.18D, -0.06D, 0.12D) + 0.005D : -0.04D;
            if (dino.horizontalCollision) y = Math.max(y, 0.30D); // up the bank
            boolean floats = !dino.onGround();
            int a = floats ? DinoAnimations.ACT_SWIM : DinoAnimations.ACT_NONE;
            if (dino.dinoAction() != a) dino.setDinoAction(a);
            if (dino.level() instanceof ServerLevel server && dino.tickCount % 4 == 0) {
                double b = dino.getBbWidth();
                server.sendParticles(ParticleTypes.SPLASH, dino.getX() + l.way.x * b, l.surface + 0.1D, dino.getZ() + l.way.z * b, 4, b * 0.4D, 0.02D, b * 0.4D, 0.0D);
                if (dino.tickCount % 28 == 0) dino.playSound(SoundEvents.GENERIC_SWIM, 0.35F, 0.7F + dino.getRandom().nextFloat() * 0.3F);
            }
        } else if (dino.dinoAction() == DinoAnimations.ACT_SWIM) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setDeltaMovement(l.way.x * v - l.way.z * s, y, l.way.z * v + l.way.x * s);
        float yaw = (float) Math.toDegrees(Math.atan2(-l.way.x, l.way.z));
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 7.0F));
        dino.yBodyRot = dino.getYRot();
        dino.getLookControl().setLookAt(dino.getX() + l.way.x * 12.0D, dino.getEyeY(), dino.getZ() + l.way.z * 12.0D);
        dino.fallDistance = 0.0F;
    }

    /** Off the bank, so that the next can land. */
    private void land(Crossing c) {
        if (ticks == 1) {
            int i = c.file.indexOf(dino), n = i >= 0 ? i : c.young.indexOf(dino) + 1;
            Vec3 side = new Vec3(-c.lane.way.z, 0.0D, c.lane.way.x);
            Vec3 at = c.lane.to.add(c.lane.way.scale(4.0D + Math.max(0, c.file.size() - 1 - n) * 3.0D)).add(side.scale((n % 2 == 0 ? 1.0D : -1.0D) * (i >= 0 ? 1.8D : 3.2D)));
            walk(new Vec3(at.x, ground(dino.level(), Mth.floor(at.x), Mth.floor(at.z)), at.z), 1.6D);
        }
        if (ticks > 10 && dino.getNavigation().isDone() || ticks > 160) {
            dino.getNavigation().stop();
            for (Entity e : List.copyOf(dino.getPassengers())) e.stopRiding(); // before it shakes itself
            to(Step.SHAKE);
        }
    }

    private void shake(Crossing c) {
        if (!wet) {
            finish(c);
            return;
        }
        if (dino.dinoAction() != DinoAnimations.ACT_SHAKE) dino.setDinoAction(DinoAnimations.ACT_SHAKE);
        if (dino.level() instanceof ServerLevel server && ticks > 6 && ticks < 34) {
            double b = dino.getBbWidth(), h = dino.getBbHeight();
            server.sendParticles(ParticleTypes.SPLASH, dino.getX(), dino.getY() + h * 0.8D, dino.getZ(), 10, b * 0.8D, h * 0.2D, b * 0.8D, 0.2D);
            server.sendParticles(ParticleTypes.FALLING_WATER, dino.getX(), dino.getY() + h * 0.7D, dino.getZ(), 3, b * 0.6D, h * 0.2D, b * 0.6D, 0.0D);
            if (ticks == 8) dino.playSound(SoundEvents.WOLF_SHAKE, 0.8F, 0.6F / (float) Math.max(0.5D, size(dino)));
        }
        if (ticks >= SHAKE) finish(c);
    }

    private void finish(Crossing c) {
        c.drop(dino);
        dino.cross(null);
        wet = false;
        step = Step.GATHER;
        nextLook = dino.tickCount + 1200;
    }

    /** Keeps its head up in the water in its own way when it is alone there. */
    public static class Paddle extends FloatGoal {
        private final BaseDinoEntity dino;

        public Paddle(BaseDinoEntity dino) {
            super(dino);
            this.dino = dino;
        }

        @Override
        public boolean canUse() {
            return dino.crossing() == null && super.canUse();
        }

        @Override
        public void tick() {
            super.tick();
            if (dino.dinoAction() == DinoAnimations.ACT_NONE && !dino.onGround()) dino.setDinoAction(DinoAnimations.ACT_SWIM);
        }

        @Override
        public void stop() {
            if (dino.dinoAction() == DinoAnimations.ACT_SWIM) dino.setDinoAction(DinoAnimations.ACT_NONE);
        }
    }
}
