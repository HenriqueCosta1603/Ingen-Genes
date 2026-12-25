package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.entity.ai.DinoTrail.March;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;

/**
 * The herd that keeps coming back (Patagotitan). At least six grown animals died at one spot of a flood plain, at three
 * separate times (Carballido et al. 2017), so they returned to it. Here that spot is a watering place: morning and
 * afternoon the first animal calls, the others fall in behind it with the young in the middle, all walk in its footsteps, drink
 * side by side and walk back the same way. Trip after trip the grass on that line is worn down to a trail. That it was
 * water that drew them, the single file and the trail are guesses, taken from elephants.
 */
public class DinoTrailGoal extends Goal {
    /** Metres from one grown animal to the next in the file. */
    static final double GAP = 17.0D;
    /** How far ahead of the middle of the body the mouth of a grown one touches the water ("drink" clip). */
    private static final double MOUTH = 14.3D;
    private static final int SEEK = 56;
    /** Not worth a march. */
    private static final double NEAR = 24.0D;
    private static final int CALL = 80;
    private static final int DRINK_TICKS = 200;
    private static final double PACE = DinoSpecies.STROLL_MULT * 1.8D;

    /** Where one animal stands to drink, and the water in front of its mouth. */
    record Place(Vec3 stand, Vec3 water, double width) {}

    private final BaseDinoEntity dino;
    private int nextSeek;
    @Nullable
    private Place place;
    private int drinking;
    private boolean drunk;
    private int walking;
    @Nullable
    private Vec3 mark;
    private int stuck;
    private int blocked;
    /** Ticks for which it looks for a way round something. */
    private int round;

    public DinoTrailGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private static boolean free(BaseDinoEntity d) {
        return d.isAlive() && !d.isDinoSleeping() && d.getTarget() == null && d.alarmTicks() <= 0 && d.hurtTime == 0
                && !d.isHeld() && !d.isPassenger() && !d.isLeashed() && !d.isInWater();
    }

    /** Early morning and late afternoon; at any hour of the day when it is really thirsty. */
    private boolean time() {
        long t = dino.level().getDayTime() % 24000L;
        long since = dino.level().getGameTime() - dino.trail().visited;
        if (t > 11500L) return false;
        return since > 5000L && (t > 500L && t < 3500L || t > 8000L && t < 10500L) || since > 1200L && dino.thirst() > 60.0F;
    }

    @Override
    public boolean canUse() {
        DinoTrail own = dino.trail();
        if (own.march != null) { // called by the first one of the file
            if (own.march.phase != March.OVER && own.march.file.contains(dino) && free(dino)) return true;
            own.march = null;
        }
        if (dino.tickCount < nextSeek || dino.growth() < 1.0F || !free(dino)) return false;
        nextSeek = dino.tickCount + 60 + dino.getRandom().nextInt(20);
        if (!time()) return false;
        List<BaseDinoEntity> herd = new ArrayList<>(DinoSenses.mates(dino, 40.0D));
        for (BaseDinoEntity m : herd) {
            if (m.trail().march != null) return false;
            if (m.growth() >= 1.0F && free(m) && m.dominance() > dino.dominance()) return false; // that one leads
        }
        herd.removeIf(m -> !free(m) || m.growth() < 0.15F);
        if (own.water == null) learn(herd);
        if (own.water != null && !water(dino.level(), own.water)) { // dried up or built over
            own.water = null;
            own.route = List.of();
        }
        if (own.water == null) own.water = seek();
        if (own.water == null || DinoTrail.flat(dino.position(), Vec3.atCenterOf(own.water)) < NEAR) return false;
        own.march = new March(file(herd), own.water, way());
        for (BaseDinoEntity m : own.march.file) m.trail().march = own.march;
        return true;
    }

    /** From the herd mate that was there last. */
    private void learn(List<BaseDinoEntity> herd) {
        herd.stream().filter(m -> m.trail().water != null).max(Comparator.comparingLong(m -> m.trail().visited)).ifPresent(m -> {
            dino.trail().water = m.trail().water;
            dino.trail().route = m.trail().route;
        });
    }

    /** The strongest first, another grown one last, the young between them. */
    private List<BaseDinoEntity> file(List<BaseDinoEntity> herd) {
        List<BaseDinoEntity> old = new ArrayList<>(herd.stream().filter(m -> m.growth() >= 0.8F).sorted(Comparator.comparingDouble(m -> -m.dominance())).toList());
        List<BaseDinoEntity> young = herd.stream().filter(m -> m.growth() < 0.8F).sorted(Comparator.comparingDouble(m -> -m.growth())).toList();
        List<BaseDinoEntity> out = new ArrayList<>();
        out.add(dino);
        int front = old.size() / 2;
        out.addAll(old.subList(0, front));
        out.addAll(young);
        out.addAll(old.subList(front, old.size()));
        return out;
    }

    private static boolean water(Level level, BlockPos p) {
        return level.getFluidState(p).is(FluidTags.WATER) && level.getFluidState(p).isSource() && level.getBlockState(p.above()).isAir();
    }

    /** The surface of the water in that column, or null. */
    @Nullable
    private static BlockPos surface(Level level, int x, int z) {
        BlockPos p = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING, new BlockPos(x, 0, z)).below();
        return water(level, p) ? p : null;
    }

    /** The nearest shore within sight of so high a head. */
    @Nullable
    private BlockPos seek() {
        BlockPos at = dino.blockPosition();
        BlockPos best = null;
        double far = SEEK * SEEK;
        for (int x = -SEEK; x <= SEEK; x += 3) {
            for (int z = -SEEK; z <= SEEK; z += 3) {
                double d = x * x + z * z;
                if (d >= far || !dino.level().hasChunkAt(at.offset(x, 0, z))) continue;
                BlockPos p = surface(dino.level(), at.getX() + x, at.getZ() + z);
                if (p == null || Math.abs(p.getY() - at.getY()) > 16) continue;
                best = p;
                far = d;
            }
        }
        return best;
    }

    /** The trail of the herd from where it comes closest, or straight there. */
    private List<Vec3> way() {
        DinoTrail own = dino.trail();
        List<Vec3> out = new ArrayList<>();
        int near = -1;
        double best = 32.0D;
        for (int i = 0; i < own.route.size(); i++) {
            double d = DinoTrail.flat(dino.position(), Vec3.atBottomCenterOf(own.route.get(i)));
            if (d < best) {
                best = d;
                near = i;
            }
        }
        for (int i = near; i >= 0; i--) out.add(Vec3.atBottomCenterOf(own.route.get(i)));
        if (out.isEmpty()) {
            Vec3 to = Vec3.atBottomCenterOf(own.water);
            Vec3 back = dino.position().subtract(to).multiply(1.0D, 0.0D, 1.0D).normalize();
            Vec3 end = to.add(back.scale(MOUTH * DinoTrail.size(dino) + 2.0D));
            int n = Math.max(1, Mth.ceil(DinoTrail.flat(dino.position(), end) / 12.0D));
            for (int i = 1; i <= n; i++) out.add(ground(dino.position().lerp(end, i / (double) n)));
        }
        return out;
    }

    private Vec3 ground(Vec3 p) {
        return new Vec3(p.x, dino.level().getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Mth.floor(p.x), Mth.floor(p.z)), p.z);
    }

    private March march() {
        return dino.trail().march;
    }

    private boolean first() {
        return march().file.get(0) == dino;
    }

    @Override
    public void start() {
        place = null;
        drinking = 0;
        drunk = false;
        walking = 0;
        mark = null;
        stuck = 0;
        blocked = 0;
        dino.getNavigation().stop();
    }

    @Override
    public boolean canContinueToUse() {
        March m = march();
        return m != null && m.phase != March.OVER && free(dino) && (first() || m.file.get(0).isAlive() && m.file.get(0).trail().march == m);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        March m = march();
        if (m == null) return; // the first one has just ended it
        if (first()) lead(m);
        switch (m.phase) {
            case March.MUSTER -> {
                dino.getNavigation().stop();
                int turn = m.file.indexOf(dino) * 12; // one after the other raises its head
                if (m.since >= turn) dino.setDinoAction(DinoAnimations.ACT_MUSTER);
                if (first() && m.since == 12 || !first() && m.since == turn + 20) dino.playAmbientSound();
            }
            case March.GO, March.BACK -> {
                if (dino.dinoAction() != DinoAnimations.ACT_NONE) dino.setDinoAction(DinoAnimations.ACT_NONE);
                if (!first()) follow(m);
            }
            case March.DRINK -> drink(m);
            default -> { }
        }
    }

    // ---- the first one
    private void lead(March m) {
        m.since++;
        m.file.removeIf(d -> d != dino && (!d.isAlive() || d.trail().march != m));
        switch (m.phase) {
            case March.MUSTER -> {
                mark = null;
                if (m.since < CALL) return;
                m.next = 0;
                m.crumbs.clear();
                m.phase(m.home ? March.BACK : March.GO);
            }
            case March.GO, March.BACK -> {
                m.crumb(dino.position());
                while (m.next < m.line.size() && DinoTrail.flat(dino.position(), m.line.get(m.next)) < (m.next < m.line.size() - 1 ? 6.0D : 3.0D)) m.next++;
                if (m.next >= m.line.size() || m.since > 6000 || stuck > 6) {
                    dino.getNavigation().stop();
                    if (m.phase == March.BACK && m.closing < m.behind(m.file.get(m.file.size() - 1)) - 12.0D) {
                        m.closing += 0.07D; // home: the rest of the file closes up
                        return;
                    }
                    stuck = 0;
                    if (m.phase == March.GO && DinoTrail.flat(dino.position(), Vec3.atCenterOf(m.water)) < MOUTH * DinoTrail.size(dino) + 14.0D) {
                        m.phase(March.DRINK);
                    } else {
                        end(m, m.phase == March.BACK);
                    }
                    return;
                }
                if (waits(m)) {
                    mark = null;
                    dino.getNavigation().stop();
                    return;
                }
                if (m.since % 20 == 1 || dino.getNavigation().isDone()) {
                    Vec3 to = m.line.get(m.next);
                    if (dino.getNavigation().moveTo(to.x, to.y, to.z, PACE)) {
                        blocked = 0;
                    } else if (DinoTrail.flat(dino.position(), to) < 10.0D && !dino.horizontalCollision) { // too short a way for so wide an animal
                        dino.getMoveControl().setWantedPosition(to.x, to.y, to.z, PACE);
                    } else if (++blocked % 4 == 0) {
                        stuck += 2;
                        if (m.next < m.line.size() - 1) m.next++;
                    }
                }
                if (m.since % 100 == 0) {
                    if (mark != null && DinoTrail.flat(mark, dino.position()) < 1.0D) {
                        stuck += 2;
                        if (m.next < m.line.size() - 1) m.next++;
                    }
                    mark = dino.position();
                }
            }
            case March.DRINK -> {
                if (m.done < m.file.size() && m.since < 2400) return;
                long now = dino.level().getGameTime();
                List<BlockPos> route = route(m);
                for (BaseDinoEntity d : m.file) {
                    d.trail().water = m.water;
                    d.trail().route = route;
                    d.trail().visited = now;
                }
                m.line = route.stream().map(Vec3::atBottomCenterOf).toList();
                m.home = true;
                m.phase(March.MUSTER);
            }
            default -> { }
        }
    }

    /** The way it knew plus the way it has just come, from the water outwards. */
    private List<BlockPos> route(March m) {
        List<BlockPos> known = dino.trail().route;
        List<BlockPos> out = new ArrayList<>();
        for (int i = m.crumbs.size() - 1; i >= 0; i -= 6) out.add(BlockPos.containing(m.crumbs.get(i).add(0.0D, 0.5D, 0.0D)));
        if (known.size() < 2) return List.copyOf(out);
        Vec3 from = m.crumbs.isEmpty() ? dino.position() : m.crumbs.get(0);
        return DinoTrail.flat(from, Vec3.atBottomCenterOf(known.get(known.size() - 1))) < 32.0D ? known : List.copyOf(out); // a new pasture: a new trail
    }

    /** Stands until the one behind it has caught up. */
    private boolean waits(March m) {
        if (m.file.size() < 2) return false;
        BaseDinoEntity second = m.file.get(1);
        double gap = m.behind(second), at = DinoTrail.flat(dino.position(), second.position());
        return at > gap + 14.0D && at < 60.0D;
    }

    private void end(March m, boolean home) {
        m.phase(March.OVER);
        for (BaseDinoEntity d : m.file) {
            if (!home) d.trail().visited = dino.level().getGameTime() - 3000L; // did not get there: try again later
            if (d.trail().march == m) d.trail().march = null;
        }
    }

    // ---- the others
    private void follow(March m) {
        double aim = m.crumbs.size() - 1 - Math.max(m.behind(dino) - m.closing, Math.min(m.behind(dino), 7.0D + 5.0D * m.file.indexOf(dino)));
        if (aim < 0.0D) {
            if (!m.crumbs.isEmpty()) dino.getLookControl().setLookAt(m.file.get(0));
            return;
        }
        Vec3 to = m.crumbs.get((int) aim);
        double far = DinoTrail.flat(dino.position(), to);
        if (far < 1.2D) return;
        double pace = PACE * Mth.clamp(0.75D + far * 0.08D, 0.8D, 1.35D);
        if (dino.horizontalCollision) round = 40;
        if (far > 20.0D || --round > 0) {
            if (++walking % 10 == 1) dino.getNavigation().moveTo(to.x, to.y, to.z, pace);
        } else {
            dino.getNavigation().stop();
            Vec3 on = m.crumbs.get(Math.min(m.crumbs.size() - 1, (int) aim + 2)); // in the footsteps of the one before it
            dino.getMoveControl().setWantedPosition(on.x, on.y, on.z, pace);
        }
    }

    // ---- side by side at the water
    private void drink(March m) {
        if (drunk) {
            if (dino.dinoAction() == DinoAnimations.ACT_DRINK) dino.setDinoAction(DinoAnimations.ACT_NONE);
            return;
        }
        if (place == null) {
            place = choose(m);
            if (place == null) {
                finish(m);
                return;
            }
            m.taken.add(place);
            walking = 0;
        }
        double far = DinoTrail.flat(dino.position(), place.stand);
        if (drinking == 0 && far > 0.6D && walking++ < 1400) {
            if (far < 5.0D && (dino.getNavigation().isDone() || far < 1.8D)) {
                dino.getNavigation().stop();
                dino.getMoveControl().setWantedPosition(place.stand.x, place.stand.y, place.stand.z, PACE);
            } else if (walking % 10 == 1) {
                dino.getNavigation().moveTo(place.stand.x, place.stand.y, place.stand.z, PACE);
            }
            return;
        }
        dino.getNavigation().stop();
        float to = (float) (Mth.atan2(place.water.z - dino.getZ(), place.water.x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), to, 1.5F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        if (drinking == 0 && Math.abs(Mth.degreesDifference(dino.getYRot(), to)) > 3.0F) return;
        drinking++;
        dino.setDinoAction(DinoAnimations.ACT_DRINK);
        if (drinking % 20 == 5 && dino.level() instanceof ServerLevel server) {
            Vec3 mouth = dino.position().add(Vec3.directionFromRotation(0.0F, to).scale(MOUTH * DinoTrail.size(dino)));
            BlockPos p = surface(server, Mth.floor(mouth.x), Mth.floor(mouth.z));
            if (p != null) server.sendParticles(ParticleTypes.SPLASH, mouth.x, p.getY() + 1.0D, mouth.z, 8, 0.3D, 0.05D, 0.3D, 0.0D);
            dino.playSound(SoundEvents.GENERIC_DRINK, 0.7F, 0.6F + dino.getRandom().nextFloat() * 0.2F);
        }
        if (drinking >= DRINK_TICKS) {
            dino.quench();
            finish(m);
        }
    }

    private void finish(March m) {
        drunk = true;
        m.done++;
        dino.setDinoAction(DinoAnimations.ACT_NONE);
    }

    /** A free stretch of shore: dry level ground where it stands, water under its mouth, room to its neighbours. */
    @Nullable
    private Place choose(March m) {
        Level level = dino.level();
        double reach = MOUTH * DinoTrail.size(dino), width = dino.getBbWidth();
        Vec3 from = dino.position();
        Place best = null;
        double score = Double.MAX_VALUE;
        for (int x = -20; x <= 20; x++) {
            for (int z = -20; z <= 20; z++) {
                BlockPos w = surface(level, m.water.getX() + x, m.water.getZ() + z);
                if (w == null || Math.abs(w.getY() - m.water.getY()) > 1 || !shore(level, w)) continue;
                Vec3 mouth = Vec3.atCenterOf(w);
                for (int a = 0; a < 16; a++) {
                    double r = a * Math.PI / 8.0D;
                    Vec3 stand = ground(mouth.add(Math.cos(r) * reach, 0.0D, Math.sin(r) * reach));
                    double s = DinoTrail.flat(from, stand) + 0.35D * Math.sqrt(x * x + z * z);
                    if (s >= score || !room(m, stand, mouth, width) || !dry(level, stand, mouth, w.getY(), width)) continue;
                    best = new Place(stand, mouth, width);
                    score = s;
                }
            }
        }
        return best;
    }

    private static boolean shore(Level level, BlockPos w) {
        for (Direction d : Direction.Plane.HORIZONTAL) {
            BlockState s = level.getBlockState(w.relative(d));
            if (s.getFluidState().isEmpty() && s.isSolidRender(level, w.relative(d))) return true;
        }
        return false;
    }

    /** Neither bodies nor necks may cross: the two lines from body to mouth keep apart. */
    private static boolean room(March m, Vec3 stand, Vec3 mouth, double width) {
        for (Place p : m.taken) {
            for (int i = -2; i <= 4; i++) {
                for (int k = -2; k <= 4; k++) { // from behind the hips to the mouth
                    double need = i <= 1 || k <= 1 ? (width + p.width) * 0.5D + 1.0D : 1.4D;
                    if (DinoTrail.flat(stand.lerp(mouth, i / 4.0D), p.stand.lerp(p.water, k / 4.0D)) < need) return false;
                }
            }
        }
        return true;
    }

    private boolean dry(Level level, Vec3 stand, Vec3 mouth, int y, double width) {
        if (Math.abs(stand.y - y - 1.0D) > 1.1D) return false;
        for (double f : new double[]{0.0D, 0.3D, 0.6D}) {
            Vec3 p = stand.lerp(mouth, f);
            if (surface(level, Mth.floor(p.x), Mth.floor(p.z)) != null) return false;
        }
        return level.noCollision(dino, dino.getDimensions(dino.getPose()).makeBoundingBox(stand.add(0.0D, 0.6D, 0.0D)));
    }

    @Override
    public void stop() {
        March m = march();
        if (m != null) {
            if (first()) end(m, m.home);
            else if (!drunk && m.phase == March.DRINK) m.done++;
        }
        dino.trail().march = null;
        int a = dino.dinoAction();
        if (a == DinoAnimations.ACT_MUSTER || a == DinoAnimations.ACT_DRINK) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }
}
