package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.monster.Endermite;
import net.minecraft.world.entity.monster.Silverfish;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;

/**
 * The first short flights: a few seconds of hard wing beats up to a treetop, then it sits, looks about and preens, and glides down on the
 * insects it has seen from there. It sleeps on the tree, and flees into one, where no hunter on foot can follow.
 * Known: wing bones made for short bursts like those of a pheasant (Voeten et al. 2018), toes of a ground bird that could also climb (O'Connor et al. 2025).
 * Guess: that it slept and kept watch on high places.
 */
public class DinoPerchGoal extends Goal {
    private static final int REACH = 11;
    private static final double LOWEST = 2.5D;
    private static final double HIGHEST = 11.0D;
    /** Blocks per tick. */
    private static final double SPEED = 0.30D;
    private static final int CROUCH = 5;
    private static final float PECKISH = 30.0F;
    private static final float INSECT = 16.0F;
    private static final int MOULT = 9000;

    private enum Step { UP, PERCH, DOWN, PECK, DONE }

    private final BaseDinoEntity dino;
    private Step step = Step.DONE;
    private int ticks;
    private int stay;
    private int length;
    private int stuck;
    private int readyAt;
    private int searchAt;
    private int moultAt;
    private boolean danger;
    private Vec3 from = Vec3.ZERO;
    private Vec3 to = Vec3.ZERO;
    @Nullable
    private LivingEntity bug;

    public DinoPerchGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.moultAt = 1200 + dino.getRandom().nextInt(MOULT);
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private RandomSource rnd() { return dino.getRandom(); }

    private boolean free() {
        return dino.isAlive() && !dino.isLeashed() && !dino.isPassenger() && !dino.isHeld() && !dino.isInWater() && !dino.isInLava();
    }

    /** Hunted, hurt or warned: something on the ground is after it. */
    private boolean threatened() {
        if (dino.alarmTicks() > 0 || dino.getLastHurtByMob() != null && dino.tickCount - dino.getLastHurtByMobTimestamp() < 100) return true;
        for (BaseDinoEntity o : DinoSenses.predators(dino, 16.0D)) {
            if (o.getTarget() != null && !o.sneaks() && dino.getSensing().hasLineOfSight(o)) return true;
        }
        return false;
    }

    private boolean onTree() {
        BlockState under = dino.level().getBlockState(dino.getBlockPosBelowThatAffectsMyMovement());
        return under.is(BlockTags.LEAVES) || under.is(BlockTags.LOGS);
    }

    private boolean onGrass() {
        return dino.level().getBlockState(dino.getBlockPosBelowThatAffectsMyMovement()).is(BlockTags.DIRT);
    }

    // ------------------------------------------------------------------ when
    @Override
    public boolean canUse() {
        if (dino.growth() < 0.35F || !dino.onGround() || !free() || dino.isDinoSleeping()) return false;
        if (rnd().nextInt(reducedTickDelay(6)) != 0) return false;
        if (onTree()) { // left up there, for instance when the world was closed
            begin(Step.PERCH);
            return true;
        }
        danger = threatened();
        boolean dusk = dino.temperament().sleepTime(dino.level());
        boolean idle = dino.getTarget() == null && dino.eatingFrom() == null
                && (dino.dinoAction() == DinoAnimations.ACT_NONE || dusk && dino.dinoAction() == DinoAnimations.ACT_REST);
        if (!danger && !(idle && (dusk || dino.tickCount >= readyAt && rnd().nextInt(12) == 0))) return false;
        if (dino.tickCount >= searchAt) {
            searchAt = dino.tickCount + (danger ? 15 : dusk ? 30 : 200);
            Vec3 top = findPerch(null);
            if (top != null) {
                fly(Step.UP, top);
                return true;
            }
        }
        if (!danger && !dusk && dino.hunger() >= PECKISH && onGrass()) { // no tree here: it catches its insects on foot
            begin(Step.PECK);
            return true;
        }
        return false;
    }

    @Override
    public boolean canContinueToUse() { return step != Step.DONE && free(); }

    @Override
    public boolean isInterruptable() { return step != Step.UP && step != Step.DOWN && step != Step.PERCH; }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    @Override
    public void start() {
        dino.getNavigation().stop();
        dino.setEatingFrom(null);
        if (step != Step.PECK) dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (step == Step.UP && danger) {
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            dino.callSound();
        }
    }

    @Override
    public void stop() {
        dino.setFlight(BaseDinoEntity.FLIGHT_NONE);
        dino.setDinoSleeping(false);
        if (dino.dinoAction() == DinoAnimations.ACT_EAT || dino.dinoAction() == DinoAnimations.ACT_ALERT) dino.setDinoAction(DinoAnimations.ACT_NONE);
        step = Step.DONE;
        bug = null;
        readyAt = dino.tickCount + 500 + rnd().nextInt(900);
    }

    private void begin(Step next) {
        step = next;
        ticks = 0;
        if (next == Step.PERCH) stay = 300 + rnd().nextInt(700);
        dino.setFlight(BaseDinoEntity.FLIGHT_NONE);
        dino.setDinoAction(next == Step.PECK ? DinoAnimations.ACT_EAT : DinoAnimations.ACT_NONE);
    }

    private void fly(Step next, Vec3 goal) {
        step = next;
        ticks = 0;
        stuck = 0;
        from = dino.position();
        to = goal;
        length = Math.max(10, Mth.ceil(from.distanceTo(to) / SPEED));
        dino.setDinoSleeping(false);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setFlight(BaseDinoEntity.FLIGHT_TAKEOFF);
        face(to);
    }

    // ------------------------------------------------------------------ the way through the air
    /** Up: steep at first and in over the edge from above. Down: straight out over the branches, then a slope that ends level. */
    private static Vec3 way(Vec3 a, Vec3 b, double t) {
        double d = b.y - a.y, y = d > 0.0D ? a.y + d * Math.sin(t * Math.PI / 2.0D) + 0.9D * Math.sin(t * Math.PI) * Math.min(1.0D, 2.0D * t)
                : a.y + d * (0.5D - 0.5D * Math.cos(Math.max(0.0D, t - 0.22D) / 0.78D * Math.PI)) + 0.3D * Math.sin(Math.min(1.0D, 4.0D * t) * Math.PI);
        return new Vec3(Mth.lerp(t, a.x, b.x), y, Mth.lerp(t, a.z, b.z));
    }

    private boolean open(Vec3 a, Vec3 b) {
        int n = Math.max(6, Mth.ceil(a.distanceTo(b) * 2.0D));
        for (int i = 1; i <= n; i++) {
            Vec3 p = way(a, b, i / (double) n);
            if (!dino.level().noCollision(dino, dino.getDimensions(dino.getPose()).makeBoundingBox(p.add(0.0D, 0.05D, 0.0D)))) return false;
        }
        return true;
    }

    /** A treetop it can reach in one go; from an enemy also a roof or a rock. */
    @Nullable
    private Vec3 findPerch(@Nullable Vec3 not) {
        BlockPos at = dino.blockPosition();
        List<Vec3> found = new ArrayList<>();
        for (int dx = -REACH; dx <= REACH; dx++) {
            for (int dz = -REACH; dz <= REACH; dz++) {
                int x = at.getX() + dx, z = at.getZ() + dz;
                if (dx * dx + dz * dz < 4 || dx * dx + dz * dz > REACH * REACH || !dino.level().hasChunkAt(new BlockPos(x, at.getY(), z))) continue;
                int y = dino.level().getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
                double up = y - dino.getY();
                if (not == null ? up < LOWEST || up > HIGHEST : Math.abs(up) > 5.0D) continue;
                BlockPos under = new BlockPos(x, y - 1, z);
                BlockState s = dino.level().getBlockState(under);
                boolean tree = s.is(BlockTags.LEAVES) || s.is(BlockTags.LOGS);
                if (!tree && (!danger || !s.isFaceSturdy(dino.level(), under, net.minecraft.core.Direction.UP))) continue;
                Vec3 p = new Vec3(x + 0.5D, y, z + 0.5D);
                if (not == null || p.distanceToSqr(not) > 16.0D) found.add(p);
            }
        }
        Vec3 here = dino.position();
        double luck = rnd().nextDouble() * Math.PI * 2.0D; // not always the same tree
        Vec3 liked = danger ? here : here.add(Math.cos(luck) * 5.0D, 0.0D, Math.sin(luck) * 5.0D);
        found.sort(Comparator.comparingDouble(p -> p.distanceToSqr(liked)));
        for (int i = 0; i < found.size() && i < 24; i++) {
            if (open(here, found.get(i))) return found.get(i);
        }
        return null;
    }

    /** Firm ground on a long flat slope from up here. */
    @Nullable
    private Vec3 findGround(boolean grass) {
        Vec3 here = dino.position();
        for (int i = 0; i < 32; i++) {
            double a = rnd().nextDouble() * Math.PI * 2.0D, r = 7.0D + rnd().nextDouble() * 11.0D;
            int x = Mth.floor(here.x + Math.cos(a) * r), z = Mth.floor(here.z + Math.sin(a) * r);
            if (!dino.level().hasChunkAt(new BlockPos(x, Mth.floor(here.y), z))) continue;
            BlockPos p = new BlockPos(x, dino.level().getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z), z);
            if (p.getY() > here.y - 1.5D || p.getY() < here.y - 24.0D || !DinoSenses.firm(dino.level(), p)) continue;
            BlockState under = dino.level().getBlockState(p.below());
            if (under.is(BlockTags.LOGS) || grass && !under.is(BlockTags.DIRT)) continue;
            Vec3 spot = Vec3.atBottomCenterOf(p);
            if (open(here, spot)) return spot;
        }
        return null;
    }

    /** The insects this world has. */
    @Nullable
    private LivingEntity findBug() {
        LivingEntity best = null;
        for (LivingEntity e : dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(14.0D, 12.0D, 14.0D),
                e -> (e instanceof Silverfish || e instanceof Endermite) && e.isAlive() && e.onGround() && !e.hasCustomName())) {
            if ((best == null || dino.distanceToSqr(e) < dino.distanceToSqr(best)) && open(dino.position(), e.position())) best = e;
        }
        return best;
    }

    // ------------------------------------------------------------------ every tick
    @Override
    public void tick() {
        ticks++;
        dino.getNavigation().stop();
        switch (step) {
            case UP, DOWN -> inTheAir();
            case PERCH -> perch();
            case PECK -> peck();
            default -> { }
        }
    }

    private void face(Vec3 p) {
        Vec3 d = p.subtract(dino.position());
        if (d.horizontalDistanceSqr() < 0.01D) return;
        float yaw = Mth.approachDegrees(dino.getYRot(), (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90.0F, 30.0F);
        dino.setYRot(yaw);
        dino.yBodyRot = yaw;
        dino.setYHeadRot(yaw);
    }

    private void inTheAir() {
        dino.resetFallDistance();
        face(to);
        if (ticks <= CROUCH) {
            dino.setDeltaMovement(Vec3.ZERO);
            return;
        }
        int t = ticks - CROUCH;
        if (step == Step.DOWN && bug != null && bug.isAlive() && t < length - 6) to = bug.position();
        Vec3 last = dino.position(), next = way(from, to, Math.min(1.0D, t / (double) length)), move = next.subtract(last);
        if (move.length() > SPEED * 2.5D) move = move.normalize().scale(SPEED * 2.5D);
        dino.setDeltaMovement(move);
        int left = length - t;
        boolean beats = step == Step.UP || left < 0;
        dino.setFlight(left < 7 ? BaseDinoEntity.FLIGHT_LAND : beats ? BaseDinoEntity.FLIGHT_FLAP : BaseDinoEntity.FLIGHT_GLIDE);
        if (dino.flight() != BaseDinoEntity.FLIGHT_GLIDE && ticks % 6 == 0) dino.playSound(SoundEvents.PARROT_FLY, 0.35F, 1.1F + rnd().nextFloat() * 0.2F);
        if (dino.horizontalCollision || dino.verticalCollision && !dino.onGround()) stuck++;
        boolean there = dino.position().distanceToSqr(to) < 0.12D;
        if (there || left < -12 || stuck > 8) {
            dino.setDeltaMovement(Vec3.ZERO);
            arrive(there);
        }
    }

    private void arrive(boolean there) {
        Step came = step;
        if (came == Step.UP && there) {
            begin(Step.PERCH);
        } else if (came == Step.DOWN && bug != null && bug.isAlive() && dino.distanceToSqr(bug) < 2.6D) {
            begin(Step.PECK);
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
            bug.hurt(dino.damageSources().mobAttack(dino), 10.0F);
            if (!bug.isAlive()) dino.feed(INSECT * 1.5F);
            step = Step.DONE;
        } else if (came == Step.DOWN && there && dino.hunger() >= PECKISH * 0.5F && !danger) {
            begin(Step.PECK);
        } else {
            step = Step.DONE;
        }
        bug = null;
    }

    private void perch() {
        if (!dino.onGround() && ticks > 5) { // the leaves are gone
            step = Step.DONE;
            return;
        }
        if (dino.hurtTime > 0) { // reached even here: on to the next tree, or away over the ground
            danger = true;
            Vec3 next = findPerch(dino.position());
            boolean tree = next != null;
            if (!tree) next = findGround(false);
            if (next != null) fly(tree ? Step.UP : Step.DOWN, next);
            else step = Step.DONE;
            return;
        }
        if (ticks % 20 == 0) danger = threatened();
        if (dino.temperament().sleepTime(dino.level()) && !danger) {
            if (!dino.isDinoSleeping() && ticks > 60) dino.setDinoSleeping(true);
            return;
        }
        if (dino.isDinoSleeping()) {
            dino.setDinoSleeping(false);
            ticks = 0;
        }
        dino.setDinoAction(danger ? DinoAnimations.ACT_ALERT : DinoAnimations.ACT_NONE);
        if (dino.tickCount >= moultAt && !danger) {
            moultAt = dino.tickCount + MOULT + rnd().nextInt(MOULT);
            if (dino.growth() >= 1.0F && dino.level().getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT)) dino.spawnAtLocation(Items.FEATHER);
        }
        if (danger) return;
        if (ticks % 40 == 0 && ticks > 60) {
            bug = findBug();
            if (bug != null) {
                fly(Step.DOWN, bug.position());
                return;
            }
        }
        if (ticks % 20 == 0 && (ticks > stay || ticks > 120 && dino.hunger() >= PECKISH + 10.0F)) {
            Vec3 down = findGround(dino.hunger() >= PECKISH);
            if (down == null) down = findGround(false);
            if (down != null) fly(Step.DOWN, down);
            else if (ticks > stay + 200) step = Step.DONE; // no open way: it hops down through the branches
        }
    }

    /** Picks about in the grass. */
    private void peck() {
        if (ticks % 16 == 0 && dino.level() instanceof ServerLevel server) {
            BlockPos under = dino.getBlockPosBelowThatAffectsMyMovement();
            Vec3 snout = dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(0.3D));
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, server.getBlockState(under)), snout.x, dino.getY() + 0.05D, snout.z, 1, 0.05D, 0.02D, 0.05D, 0.02D);
        }
        if (threatened()) step = Step.DONE;
        if (ticks < 50) return;
        dino.feed(INSECT);
        dino.playEatSound();
        step = Step.DONE;
    }
}
