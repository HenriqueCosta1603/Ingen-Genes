package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.ai.util.LandRandomPos;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.animal.WaterAnimal;
import net.minecraft.world.entity.animal.horse.AbstractHorse;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;

/**
 * Steals livestock over the fence (Herrerasaurus, NewDinos.snatches). Hungry, with prey it can see but not reach, it walks to the lowest place
 * between them, waits there until one comes close, rears up, stretches both arms over the rail, closes hands and jaws on its back, heaves it
 * over and walks off with it held against the chest, to eat it in peace. A blow makes it drop the prey, alive. It is stopped by a barrier two
 * blocks high, by a roof, or by a pen wide enough for the animals to keep away from the edge.
 * Fact: the hand was longer than the upper arm, with three hooked claws to grasp and rake, and the lower jaw could bend round what it held
 * (Sereno 1993; Sereno and Novas 1993). Guess: that it lifted and carried its prey like this.
 */
public class DinoSnatchGoal extends Goal {
    private static final double SMELLS = 20.0D;
    /** From the middle of a grown one to its hands when they close, in blocks (measured on the model). */
    private static final double AHEAD = 1.6D;
    /** Moments of the clips in ticks. */
    private static final int GRAB = 22;
    private static final int[] TUGS = {29, 34, 40};
    private static final int BACK = 58;
    private static final int SNATCHED = 75;
    private static final int KILL = 38;
    private static final int TEAR = 43;
    private static final int LAID = 48;
    private static final int LAY_END = 59;
    /** Where the hands are in the clips, every 4 ticks: blocks ahead of the feet and above them (measured on the model). */
    private static final float[][] SNATCH = {{1.07F, 0.49F}, {1.36F, 0.80F}, {1.53F, 1.51F}, {1.51F, 1.65F}, {1.51F, 1.65F}, {1.57F, 1.33F}, {1.55F, 1.18F}, {1.55F, 1.12F}, {1.55F, 1.12F}, {1.55F, 1.12F},
            {1.55F, 1.18F}, {1.53F, 1.57F}, {1.46F, 1.81F}, {1.46F, 1.81F}, {1.46F, 1.81F}, {1.50F, 1.48F}, {1.50F, 1.48F}, {1.50F, 1.47F}, {1.41F, 1.11F}, {1.40F, 1.01F}};
    private static final float[][] LAY = {{1.40F, 1.01F}, {1.38F, 0.86F}, {1.33F, 0.64F}, {1.29F, 0.53F}, {1.25F, 0.24F}, {1.25F, 0.17F}, {1.25F, 0.17F}};
    private static final float[] CARRY = {1.38F, 0.93F};

    private enum Step { GO, WAIT, SNATCH, CARRY, LAY, DONE }

    /** A place to stand and the rail it reaches over. */
    private record Spot(BlockPos rail, Direction out, Vec3 stand, double least) { }

    private final BaseDinoEntity dino;
    private Step step = Step.DONE;
    @Nullable
    private LivingEntity prey;
    @Nullable
    private Spot spot;
    @Nullable
    private Vec3 goal;
    private int ticks;
    private int waited;
    private int bumps;
    private int legs;
    private int readyAt;

    public DinoSnatchGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    // ---- where the hands are, on both sides
    public static boolean posed(BaseDinoEntity d) {
        int a = d.dinoAction();
        return a == DinoAnimations.ACT_SNATCH || a == DinoAnimations.ACT_CARRY || a == DinoAnimations.ACT_LAY;
    }

    /** Where the middle of what it holds is; age = ticks since the pose began. */
    public static Vec3 hands(BaseDinoEntity d, int age, double width) {
        int a = d.dinoAction();
        float[][] way = a == DinoAnimations.ACT_LAY ? LAY : SNATCH;
        float t = Mth.clamp(age - DinoAnimations.BLEND, 0, 4 * (way.length - 1) - 1) / 4.0F, f = t - (int) t;
        float[] p = way[(int) t], q = way[(int) t + 1];
        if (a == DinoAnimations.ACT_CARRY) p = q = CARRY;
        double k = d.getAgeScale() * d.getScale();
        return d.position().add(Vec3.directionFromRotation(0.0F, d.yBodyRot).scale(Mth.lerp(f, p[0], q[0]) * k + width * 0.45D)).add(0.0D, Mth.lerp(f, p[1], q[1]) * k, 0.0D);
    }

    private double size() {
        return dino.getAgeScale() * dino.getScale();
    }

    private boolean able() {
        return dino.isAlive() && dino.growth() >= 0.8F && !dino.isDinoSleeping() && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isHeld() && !dino.isPassenger() && !dino.isLeashed()
                && !dino.isInWater() && dino.hurtTime == 0;
    }

    /** Light enough to be lifted, and nobody's pet. */
    private boolean fits(LivingEntity e) {
        if (!e.isAlive() || e == dino || e.isPassenger() || e.isVehicle() || DinoClampGoal.mass(e) > dino.bodyMass() * 0.75D) return false;
        if (e instanceof Player p) return dino.getLastHurtByMob() == p && !p.isCreative() && !p.isSpectator();
        if (DinoSenses.isPrey(dino, e)) return true;
        return e instanceof Animal && !(e instanceof WaterAnimal) && !(e instanceof GeneAnimalEntity) && !e.hasCustomName() && !(e instanceof Mob m && m.isLeashed()) && !(e instanceof TamableAnimal t && t.isTame())
                && !(e instanceof AbstractHorse h && h.isTamed());
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < readyAt || dino.isVehicle() || !able() || !dino.onGround()) return false;
        LivingEntity foe = dino.getTarget();
        if (foe == null && (!dino.hungry() || dino.huntCooldown() > 0)) return false;
        readyAt = dino.tickCount + 30;
        if (foe != null) return !fits(foe) ? false : choose(List.of(foe));
        List<LivingEntity> near = dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(SMELLS, 4.0D, SMELLS), this::fits);
        near.sort(Comparator.comparingDouble(dino::distanceToSqr));
        return choose(near.subList(0, Math.min(4, near.size())));
    }

    private boolean choose(List<LivingEntity> near) {
        for (LivingEntity e : near) {
            Spot s = spot(e);
            if (s == null) continue;
            Path straight = dino.getNavigation().createPath(e, 1);
            if (straight != null && straight.canReach()) continue; // nothing in the way: an ordinary hunt
            Path way = dino.getNavigation().createPath(BlockPos.containing(s.stand()), 1);
            if (way == null || !way.canReach()) continue;
            prey = e;
            spot = s;
            return true;
        }
        return false;
    }

    private boolean open(BlockPos p) {
        return dino.level().getBlockState(p).getCollisionShape(dino.level(), p).isEmpty();
    }

    /** The nearest rail round that animal which it can reach over from the other side. */
    @Nullable
    private Spot spot(LivingEntity e) {
        BlockPos home = e.blockPosition();
        Spot best = null;
        double least = Double.MAX_VALUE;
        for (Direction out : Direction.Plane.HORIZONTAL) {
            for (int i = 1; i <= 9; i++) {
                BlockPos rail = home.relative(out, i);
                if (open(rail)) continue;
                Spot s = over(rail, out);
                if (s != null) {
                    double d = i * 2.5D + Math.sqrt(dino.distanceToSqr(s.stand()));
                    if (d < least) {
                        least = d;
                        best = s;
                    }
                }
                break; // what is behind it does not matter
            }
        }
        return best;
    }

    /** One block high, nothing above it, and room to stand and rear up on the far side. */
    @Nullable
    private Spot over(BlockPos rail, Direction out) {
        BlockState s = dino.level().getBlockState(rail);
        if (s.getCollisionShape(dino.level(), rail).max(Direction.Axis.Y) < 0.8D) return null;
        BlockPos in = rail.relative(out.getOpposite());
        for (int up = 1; up <= 2; up++) if (!open(rail.above(up)) || !open(in.above(up))) return null; // too high, or a roof
        for (int far = 1; far <= 2; far++) {
            BlockPos p = rail.relative(out, far);
            if (open(p.below()) || !open(p) || !open(p.above()) || !open(p.above(2))) return null;
        }
        AABB box = s.getCollisionShape(dino.level(), rail).bounds();
        double thick = out.getStepX() > 0 ? box.maxX - 0.5D : out.getStepX() < 0 ? 0.5D - box.minX : out.getStepZ() > 0 ? box.maxZ - 0.5D : 0.5D - box.minZ;
        double least = thick + dino.getBbWidth() * 0.5D + 0.06D, off = Math.max(AHEAD * size() - 0.72D, least);
        return new Spot(rail.immutable(), out, Vec3.atBottomCenterOf(rail).add(out.getStepX() * off, 0.0D, out.getStepZ() * off), least);
    }

    @Override
    public void start() {
        waited = 0;
        bumps = 0;
        legs = 0;
        next(Step.GO, DinoAnimations.ACT_NONE);
        dino.setTarget(null);
        dino.setAggressive(false);
    }

    private void next(Step s, int action) {
        step = s;
        ticks = 0;
        dino.setDinoAction(action);
    }

    @Override
    public boolean canContinueToUse() {
        return step != Step.DONE && prey != null && !prey.isRemoved() && (prey.isAlive() || step == Step.LAY) && able();
    }

    @Override
    public boolean isInterruptable() {
        return step == Step.GO || step == Step.WAIT;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (prey == null || spot == null) return;
        if (dino.getTarget() == prey) dino.setTarget(null); // no use running against the fence
        ticks++;
        switch (step) {
            case GO -> go();
            case WAIT -> await();
            case SNATCH -> snatch();
            case CARRY -> carry();
            case LAY -> lay();
            default -> { }
        }
    }

    private float yawTo(Vec3 at) {
        return (float) (Mth.atan2(at.z - dino.getZ(), at.x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
    }

    private void still(@Nullable Vec3 at, float turn) {
        dino.getNavigation().stop();
        if (at != null) dino.setYRot(Mth.approachDegrees(dino.getYRot(), yawTo(at), turn));
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
    }

    private void go() {
        if (ticks > 500) {
            step = Step.DONE;
            return;
        }
        Vec3 to = spot.stand();
        double dx = to.x - dino.getX(), dz = to.z - dino.getZ(), far = Math.sqrt(dx * dx + dz * dz);
        if (far > 1.3D && !(far < 2.6D && dino.getNavigation().isDone() && ticks > 5)) { // the last steps go straight
            if (ticks % 10 == 1) dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * (far > 7.0D ? 1.6D : 1.0D));
            return;
        }
        still(Vec3.atBottomCenterOf(spot.rail()), 9.0F);
        if (far > 0.12D) {
            Vec3 way = new Vec3(dx / far, 0.0D, dz / far).scale(Math.min(far, 0.07D));
            dino.setDeltaMovement(way.x, dino.getDeltaMovement().y, way.z);
        } else if (Math.abs(Mth.degreesDifference(dino.getYRot(), yawTo(Vec3.atBottomCenterOf(spot.rail())))) < 6.0F) {
            next(Step.WAIT, DinoAnimations.ACT_ALERT);
            return;
        }
        if (dino.horizontalCollision && far < 0.35D && ++bumps > 15) next(Step.WAIT, DinoAnimations.ACT_ALERT);
    }

    /** Is that one where the hands come down? */
    private boolean inReach(LivingEntity e) {
        Vec3 way = e.position().subtract(dino.position());
        double far = way.horizontalDistance();
        return Math.abs(way.y) < 0.8D && Math.abs(far - AHEAD * size()) < 0.45D + e.getBbWidth() * 0.15D && dino.inFront(e.position(), 32.0F);
    }

    /** Along the rail and closer to it, so that the hands come down on the prey. */
    private void sidle() {
        Direction out = spot.out();
        Vec3 rail = Vec3.atBottomCenterOf(spot.rail()), to = prey.position().subtract(rail);
        double deep = -(to.x * out.getStepX() + to.z * out.getStepZ()), aside = Mth.clamp(out.getAxis() == Direction.Axis.X ? to.z : to.x, -0.6D, 0.6D);
        double off = Mth.clamp(AHEAD * size() - deep, spot.least(), spot.least() + 0.6D);
        Vec3 way = rail.add(out.getStepX() * off, 0.0D, out.getStepZ() * off).add(out.getAxis() == Direction.Axis.X ? new Vec3(0.0D, 0.0D, aside) : new Vec3(aside, 0.0D, 0.0D)).subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        double far = way.length();
        way = far < 0.06D ? Vec3.ZERO : way.scale(Math.min(far, 0.05D) / far);
        dino.setDeltaMovement(way.x, Math.min(0.0D, dino.getDeltaMovement().y), way.z);
        still(rail.subtract(out.getStepX() * 1.5D, 0.0D, out.getStepZ() * 1.5D), 4.0F);
    }

    private void await() {
        waited++;
        dino.getNavigation().stop();
        sidle();
        dino.getLookControl().setLookAt(prey, 20.0F, 30.0F);
        for (LivingEntity e : dino.level().getEntitiesOfClass(LivingEntity.class, new AABB(spot.rail()).inflate(1.5D, 1.0D, 1.5D), e -> fits(e) && inReach(e))) { // the first that comes too near
            prey = e;
            next(Step.SNATCH, DinoAnimations.ACT_SNATCH);
            return;
        }
        if (waited > (prey instanceof Player ? 80 : 900) || open(spot.rail())) {
            step = Step.DONE;
            return;
        }
        if (ticks % 50 == 0) { // they have moved: another side of the pen
            Spot s = spot(prey);
            if (s == null) step = Step.DONE;
            else if (!s.rail().equals(spot.rail())) {
                Path way = dino.getNavigation().createPath(BlockPos.containing(s.stand()), 1);
                if (way != null && way.canReach()) {
                    spot = s;
                    next(Step.GO, DinoAnimations.ACT_NONE);
                }
            }
        }
    }

    private void snatch() {
        dino.setDinoAction(DinoAnimations.ACT_SNATCH);
        int t = ticks - DinoAnimations.BLEND;
        still(t < GRAB ? prey.position() : null, 5.0F);
        dino.setDeltaMovement(0.0D, Math.min(0.0D, dino.getDeltaMovement().y), 0.0D);
        if (t == 6) dino.playSound(SoundEvents.FOX_SNIFF, 0.7F, 0.6F);
        if (t == GRAB) {
            if (!inReach(prey) || !prey.startRiding(dino, true)) { // it jumped away in time
                dino.playSound(SoundEvents.FOX_BITE, 1.0F, 0.6F);
                next(Step.WAIT, DinoAnimations.ACT_ALERT);
                return;
            }
            dino.setSnatching(true);
            dino.playSound(SoundEvents.EVOKER_FANGS_ATTACK, 0.8F, 0.9F);
            wound(0.15F);
        } else if (t > GRAB && prey.getVehicle() != dino) {
            step = Step.DONE; // it slipped out
            return;
        }
        for (int s : TUGS) if (s == t) dino.playSound(SoundEvents.WOOD_HIT, 0.8F, 0.7F);
        if (t >= BACK && t < SNATCHED - 3) { // draws back from the fence
            Vec3 back = Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(-0.05D);
            dino.setDeltaMovement(back.x, dino.getDeltaMovement().y, back.z);
        }
        if (t >= SNATCHED) {
            next(Step.CARRY, DinoAnimations.ACT_CARRY);
            leave();
        }
    }

    /** Away from the pen and from any player. */
    private void leave() {
        Player near = dino.level().getNearestPlayer(dino, 20.0D);
        Vec3 from = near != null && !near.isSpectator() ? near.position() : Vec3.atBottomCenterOf(spot.rail());
        goal = null;
        for (int i = 0; i < 8 && goal == null; i++) {
            Vec3 to = i < 6 ? DefaultRandomPos.getPosAway(dino, 16, 5, from) : LandRandomPos.getPos(dino, 14, 4);
            if (to == null || to.distanceToSqr(Vec3.atBottomCenterOf(spot.rail())) < 64.0D) continue;
            Path way = dino.getNavigation().createPath(BlockPos.containing(to), 1);
            if (way != null && way.canReach()) goal = to;
        }
        legs++;
    }

    private void carry() {
        if (prey.getVehicle() != dino) {
            step = Step.DONE;
            return;
        }
        dino.setDinoAction(DinoAnimations.ACT_CARRY);
        dino.setXRot(0.0F);
        if (prey instanceof BaseDinoEntity down) down.hold(5);
        if (ticks % 50 == 25) wound(0.06F); // the claws
        boolean there = goal == null || ticks > 25 && dino.getNavigation().isDone() || goal.distanceToSqr(dino.position()) < 4.0D;
        if (there && legs < 3 && ticks < 200 && spot != null && dino.distanceToSqr(Vec3.atBottomCenterOf(spot.rail())) < 100.0D) {
            leave();
            there = false;
        }
        if (there && !dino.isInWater() || ticks > 400) {
            next(Step.LAY, DinoAnimations.ACT_LAY);
            return;
        }
        if (goal != null && ticks % 15 == 1 || dino.getNavigation().isDone() && goal != null) dino.getNavigation().moveTo(goal.x, goal.y, goal.z, DinoSpecies.STROLL_MULT * 1.35D);
    }

    private void lay() {
        still(null, 0.0F);
        dino.setDeltaMovement(0.0D, Math.min(0.0D, dino.getDeltaMovement().y), 0.0D);
        dino.setDinoAction(DinoAnimations.ACT_LAY);
        int t = ticks - DinoAnimations.BLEND;
        if (prey.isAlive()) {
            if (t < LAID && prey.getVehicle() != dino) {
                step = Step.DONE;
                return;
            }
            if (t == KILL || t == TEAR) {
                dino.playSound(SoundEvents.FOX_BITE, 1.0F, 0.6F);
                wound(prey instanceof Player ? 0.4F : 1.0F);
            }
            if (!prey.isAlive()) {
                drop();
                dino.onKill(prey);
            } else if (t == LAID) { // still alive: it has to be hunted down
                LivingEntity e = prey;
                drop();
                dino.setTarget(e);
            }
        }
        if (t >= LAY_END) step = Step.DONE;
    }

    private void wound(float part) {
        if (prey instanceof BaseDinoEntity down) down.hold(8);
        prey.hurt(dino.damageSources().mobAttack(dino), (float) dino.getAttributeValue(Attributes.ATTACK_DAMAGE) * part);
        if (!prey.isAlive() && step != Step.LAY) {
            LivingEntity dead = prey;
            drop();
            dino.onKill(dead);
            step = Step.DONE;
        }
    }

    /** It stands or falls where the hands were, on free ground. */
    private void drop() {
        dino.setSnatching(false);
        if (prey == null || prey.getVehicle() != dino) return;
        Vec3 at = prey.position();
        prey.stopRiding();
        double y = Math.max(dino.getY(), at.y);
        if (!prey.level().noCollision(prey, prey.getDimensions(prey.getPose()).makeBoundingBox(at.x, y, at.z))) at = dino.position(); // in the fence: between its feet
        prey.teleportTo(at.x, y, at.z);
        prey.setDeltaMovement(Vec3.ZERO);
        prey.fallDistance = 0.0F;
    }

    @Override
    public void stop() {
        boolean caught = step.ordinal() >= Step.CARRY.ordinal();
        drop();
        if (posed(dino) || dino.dinoAction() == DinoAnimations.ACT_ALERT) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        readyAt = dino.tickCount + (caught ? 200 : 100);
        prey = null;
        spot = null;
        goal = null;
        step = Step.DONE;
    }
}
