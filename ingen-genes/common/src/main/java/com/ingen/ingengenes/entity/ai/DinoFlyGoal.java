package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.animal.WaterAnimal;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * 2.0.60: real flight for the pterosaurs. It steers the body directly (BaseDinoEntity#travel moves it without gravity
 * while it flies) instead of using path finding, so the curves are wide like those of a large bird.
 * <ul>
 *   <li>Take-off: crouch and a jump with all four limbs (quadrupedal launch, Habib 2008), also from the water.</li>
 *   <li>Pteranodon soars: flaps to gain height, glides between points and circles in rising air, like an albatross or
 *       frigatebird. Dimorphodon makes short flapping flights.</li>
 *   <li>Fishing: looks for fish near the surface, dives and snatches one; with no fish in sight it skims the water.</li>
 *   <li>Danger: takes off at once and lands far away. The herd takes off together.</li>
 * </ul>
 */
public class DinoFlyGoal extends Goal {
    private enum Phase { TAKEOFF, CRUISE, SOAR, APPROACH, DIVE, SKIM, LAND }

    private final BaseDinoEntity dino;
    private final boolean soarer;
    private Phase phase = Phase.TAKEOFF;
    private int cooldown = 100;
    private int ticks;
    private int phaseTicks;
    private int poseTicks;
    private int airTicks;
    private int airTime;
    private double speed;
    private double vy;
    private double altitude;
    private double floorY;
    private double ceilingY;
    private boolean climbing;
    private boolean fleeing;
    private int avoid;
    private int avoidFor;
    private int side = 1;
    @Nullable
    private Vec3 danger;
    private Vec3 point = Vec3.ZERO;
    @Nullable
    private LivingEntity fish;
    private int fishCooldown;
    private int failures;
    private Vec3 lastCheck = Vec3.ZERO;

    public DinoFlyGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.soarer = "pteranodon".equals(dino.speciesId());
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private RandomSource rnd() { return dino.getRandom(); }

    /** Top speed in blocks per tick. */
    private double top() { return dino.species().topSpeedMs() / 20.0D; }

    // ------------------------------------------------------------------ when
    private boolean able() {
        return dino.growth() >= 0.25F && dino.isAlive() && !dino.isLeashed() && !dino.isPassenger() && !dino.isVehicle();
    }

    private boolean inDanger() {
        return dino.alarmTicks() > 0 || dino.getLastHurtByMob() != null && dino.tickCount - dino.getLastHurtByMobTimestamp() < 60;
    }

    @Override
    public boolean canUse() {
        if (cooldown > 0) cooldown--;
        if (fishCooldown > 0) fishCooldown--;
        if (!able()) return false;
        Vec3 pos = dino.position();
        fleeing = false;
        danger = null;
        if (!dino.onGround() && !dino.isInWater()) {
            // pushed off a cliff, or the world was loaded while it was in the air
            return dino.getDeltaMovement().y < -0.1D && pos.y - floorBelow(pos) > 4.0D;
        }
        if (inDanger()) {
            fleeing = true;
        } else if (rnd().nextInt(reducedTickDelay(10)) == 0) {
            for (BaseDinoEntity o : DinoSenses.predators(dino, 18.0D)) {
                if (o.getTarget() != null && o.dinoAction() != DinoAnimations.ACT_STALK && dino.getSensing().hasLineOfSight(o)) {
                    danger = o.position();
                    fleeing = true;
                    for (BaseDinoEntity mate : DinoSenses.mates(dino, 16.0D)) mate.alarm(danger, 60);
                    break;
                }
            }
        }
        if (fleeing) {
            if (danger == null) {
                danger = dino.alarmTicks() > 0 ? dino.alarmFrom()
                        : dino.getLastHurtByMob() != null ? dino.getLastHurtByMob().position() : null;
            }
            return headroom();
        }
        if (dino.isInWater()) return rnd().nextInt(reducedTickDelay(20)) == 0 && headroom(); // it does not stay in the water
        if (cooldown > 0 && !wantsFish() || dino.isDinoSleeping() || dino.eatingFrom() != null
                || dino.dinoAction() == DinoAnimations.ACT_EAT) return false;
        if (dino.temperament().sleepTime(dino.level()) || dino.level().isThundering()) return false;
        boolean wants = dino.takeFlightCall() || wantsFish() && rnd().nextInt(reducedTickDelay(60)) == 0
                || cooldown <= 0 && rnd().nextInt(reducedTickDelay(soarer ? 500 : 800)) == 0;
        return wants && headroom();
    }

    private boolean wantsFish() { return (dino.hungry() || dino.huntsForYoung()) && fishCooldown <= 0; }

    private boolean headroom() {
        return ceilingAbove(dino.position()) - dino.getY() >= (soarer ? 7.0D : 4.0D);
    }

    @Override
    public boolean isInterruptable() { return false; }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    @Override
    public boolean canContinueToUse() {
        return dino.flight() != BaseDinoEntity.FLIGHT_NONE && dino.isAlive() && !dino.isLeashed() && !dino.isPassenger();
    }

    @Override
    public void start() {
        ticks = 0;
        airTicks = 0;
        avoid = 0;
        avoidFor = 0;
        vy = 0.0D;
        speed = 0.0D;
        fish = null;
        failures = 0;
        climbing = true;
        airTime = soarer ? 700 + rnd().nextInt(800) : 160 + rnd().nextInt(260);
        altitude = soarer ? 14.0D + rnd().nextInt(12) : 6.0D + rnd().nextInt(6);
        lastCheck = dino.position();
        dino.setDinoSleeping(false);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setEatingFrom(null);
        dino.getNavigation().stop();
        dino.home();
        measure();
        if (dino.onGround() || dino.isInWater()) {
            set(Phase.TAKEOFF);
            dino.setFlight(BaseDinoEntity.FLIGHT_TAKEOFF);
            dino.setYRot(openHeading());
        } else {
            speed = top() * 0.5D;
            dino.setFlight(BaseDinoEntity.FLIGHT_FLAP);
            nextPoint();
            set(Phase.CRUISE);
        }
        if (!fleeing && dino.temperament().groupLiving()) {
            for (BaseDinoEntity mate : DinoSenses.mates(dino, 16.0D)) {
                if (mate.flight() == BaseDinoEntity.FLIGHT_NONE && rnd().nextInt(3) != 0) mate.callToFly();
            }
        }
    }

    @Override
    public void stop() {
        dino.setFlight(BaseDinoEntity.FLIGHT_NONE);
        dino.setDeltaMovement(dino.getDeltaMovement().scale(0.3D));
        dino.resetFallDistance();
        fish = null;
        cooldown = (soarer ? 600 : 900) + rnd().nextInt(1200);
    }

    private void set(Phase p) {
        phase = p;
        phaseTicks = 0;
    }

    // ------------------------------------------------------------------ the air around it
    private double floorBelow(Vec3 p) {
        BlockHitResult hit = dino.level().clip(new ClipContext(p.add(0.0D, 0.5D, 0.0D), p.add(0.0D, -60.0D, 0.0D),
                ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, dino));
        return hit.getType() == HitResult.Type.MISS ? Math.max(p.y - 60.0D, dino.home().getY() - 10.0D) : hit.getLocation().y; // nothing below: stay near the home height
    }

    private double ceilingAbove(Vec3 p) {
        Vec3 from = p.add(0.0D, dino.getBbHeight() * 0.5D, 0.0D);
        BlockHitResult hit = dino.level().clip(new ClipContext(from, from.add(0.0D, 40.0D, 0.0D),
                ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, dino));
        return hit.getType() == HitResult.Type.MISS ? p.y + 60.0D : hit.getLocation().y;
    }

    private void measure() {
        floorY = floorBelow(dino.position());
        ceilingY = ceilingAbove(dino.position());
    }

    private static Vec3 heading(float yaw) {
        double r = Math.toRadians(yaw);
        return new Vec3(-Math.sin(r), 0.0D, Math.cos(r));
    }

    private static float yawTo(Vec3 v) { return (float) Math.toDegrees(Math.atan2(v.z, v.x)) - 90.0F; }

    /** Is the world running there? It would hang still in the air past the simulation distance. */
    private boolean alive(Vec3 p) {
        BlockPos at = BlockPos.containing(p);
        return dino.level().hasChunkAt(at) && (!(dino.level() instanceof ServerLevel server) || server.isPositionEntityTicking(at));
    }

    /** Free distance in that direction, up to the given length. Unloaded land counts as a wall. */
    private double free(Vec3 dir, double length) {
        Vec3 from = dino.position().add(0.0D, dino.getBbHeight() * 0.5D, 0.0D);
        Vec3 to = from.add(dir.scale(length));
        if (!alive(to)) return 0.0D;
        BlockHitResult hit = dino.level().clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, dino));
        return hit.getType() == HitResult.Type.MISS ? length : hit.getLocation().distanceTo(from);
    }

    /** The clearest way to start: away from the danger, or at random. */
    private float openHeading() {
        float base = danger == null ? rnd().nextFloat() * 360.0F : yawTo(dino.position().subtract(danger));
        float best = base;
        double most = -1.0D;
        for (int i = 0; i < 8; i++) {
            float yaw = base + (i % 2 == 0 ? 1 : -1) * ((i + 1) / 2) * 45.0F;
            double f = free(heading(yaw).add(0.0D, 0.7D, 0.0D), 14.0D);
            if (f > most + 1.0D) {
                most = f;
                best = yaw;
            }
        }
        return best;
    }

    private void nextPoint() {
        Vec3 from = Vec3.atBottomCenterOf(dino.home());
        if (fleeing && danger != null) {
            from = dino.position().add(dino.position().subtract(danger).multiply(1.0D, 0.0D, 1.0D).normalize().scale(30.0D));
        }
        double reach = fleeing ? 8.0D : soarer ? 40.0D : 18.0D;
        double a = rnd().nextDouble() * Math.PI * 2.0D, r = reach * (0.35D + 0.65D * rnd().nextDouble());
        point = new Vec3(from.x + Math.cos(a) * r, 0.0D, from.z + Math.sin(a) * r);
    }

    // ------------------------------------------------------------------ every tick
    @Override
    public void tick() {
        ticks++;
        phaseTicks++;
        if (fishCooldown > 0) fishCooldown--;
        dino.resetFallDistance();
        if (phase == Phase.TAKEOFF) {
            takeOff();
            return;
        }
        airTicks++;
        if (ticks % 5 == 0) measure();
        if (inDanger() && airTicks > 60 && phase == Phase.LAND) {
            fleeing = true;
            airTime = airTicks + 200;
            nextPoint();
            set(Phase.CRUISE);
        }
        if (ticks % 60 == 0) {
            if (dino.position().distanceTo(lastCheck) < 2.5D) {          // caught in a tree or a corner
                if (++failures > 6) {
                    dino.setFlight(BaseDinoEntity.FLIGHT_NONE);
                    return;
                }
                dino.setYRot(openHeading());
                if (phase != Phase.LAND) {
                    nextPoint();
                    set(Phase.CRUISE);
                }
            }
            lastCheck = dino.position();
        }
        if (dino.onGround() && airTicks > 10 && (phase == Phase.CRUISE || phase == Phase.SOAR)) {
            if (!soarer && !fleeing) {
                dino.setFlight(BaseDinoEntity.FLIGHT_NONE);               // a treetop is a good perch for a Dimorphodon
                return;
            }
            vy = 0.35D;
            climbing = true;
        }
        switch (phase) {
            case CRUISE -> cruise();
            case SOAR -> soar();
            case APPROACH -> approach();
            case DIVE -> dive();
            case SKIM -> skim();
            case LAND -> land();
            default -> { }
        }
        if (dino.flight() == BaseDinoEntity.FLIGHT_FLAP && ticks % (soarer ? 28 : 16) == 0) {
            dino.playSound(SoundEvents.PHANTOM_FLAP, soarer ? 0.5F : 0.2F, soarer ? 0.9F : 1.5F);
        }
    }

    private void takeOff() {
        if (phaseTicks < 8) {
            dino.setDeltaMovement(0.0D, dino.isInWater() ? 0.05D : -0.08D, 0.0D);
            return;
        }
        Vec3 dir = heading(dino.getYRot());
        speed = Math.min(top() * 0.6D, 0.06D * (phaseTicks - 7));
        vy = soarer ? 0.55D : 0.42D;
        dino.setDeltaMovement(dir.x * speed, vy, dir.z * speed);
        if (phaseTicks == 12) dino.setFlight(BaseDinoEntity.FLIGHT_FLAP);
        if (phaseTicks >= 18 || dino.verticalCollision && phaseTicks > 12) {
            dino.setFlight(BaseDinoEntity.FLIGHT_FLAP);
            nextPoint();
            measure();
            set(Phase.CRUISE);
        }
    }

    private void cruise() {
        double wanted = Math.min(floorY + altitude, ceilingY - dino.getBbHeight() - 1.5D), band = soarer ? 6.0D : 2.0D;
        if (dino.getY() < wanted - band) climbing = true;
        if (dino.getY() >= wanted) climbing = false;
        double rise = climbing ? (soarer ? 0.16D : 0.2D) : dino.getY() > wanted + 8.0D ? -0.15D : -0.05D;
        steer(point, fleeing ? top() : top() * 0.65D, rise, 4.0F);
        pose(climbing || fleeing && airTicks < 120);
        if (airTicks > 160 && dino.alarmTicks() <= 0) fleeing = false;
        if (ticks % 20 == 0 && !fleeing && wantsFish() && airTicks > 40) {
            lookForFish();
            if (phase != Phase.CRUISE) return;
        }
        boolean there = dino.position().multiply(1.0D, 0.0D, 1.0D).distanceToSqr(point.x, 0.0D, point.z) < 64.0D;
        if (!there && phaseTicks < 400) return;
        boolean tired = airTicks > airTime || dino.temperament().sleepTime(dino.level());
        if (tired && !fleeing) {
            chooseLanding();
        } else if (soarer && !fleeing && !dino.level().isRaining() && ceilingY > dino.getY() + 12.0D && rnd().nextInt(5) < 3) {
            side = rnd().nextBoolean() ? 1 : -1;
            set(Phase.SOAR);
        } else {
            nextPoint();
            set(Phase.CRUISE);
        }
    }

    /** Where to aim to keep circling the point at that distance. */
    private Vec3 circle(double radius) {
        Vec3 out = dino.position().subtract(point).multiply(1.0D, 0.0D, 1.0D);
        Vec3 r = out.lengthSqr() < 0.01D ? new Vec3(1.0D, 0.0D, 0.0D) : out.normalize();
        Vec3 tangent = new Vec3(-r.z * side, 0.0D, r.x * side);
        double off = (out.length() - radius) / radius;
        return dino.position().add(tangent.add(r.scale(-Mth.clamp(off, -0.8D, 0.8D))).scale(12.0D));
    }

    /** Wide circles with still wings, rising slowly on warm air. */
    private void soar() {
        double rise = dino.getY() > Math.min(floorY + altitude + 14.0D, ceilingY - 4.0D) ? -0.02D : 0.05D;
        steer(circle(soarer ? 11.0D : 5.0D), top() * 0.6D, rise, 4.5F);
        pose(false);
        if (ticks % 20 == 0 && wantsFish()) lookForFish();
        if (phase == Phase.SOAR && (phaseTicks > 260 || inDanger())) {
            fleeing = inDanger();
            nextPoint();
            set(Phase.CRUISE);
        }
    }

    /** A series of wing beats or a glide lasts at least a second. */
    private void pose(boolean flap) {
        poseTicks++;
        int now = dino.flight(), want = flap || avoid > 0 ? BaseDinoEntity.FLIGHT_FLAP : BaseDinoEntity.FLIGHT_GLIDE;
        if (now != want && (poseTicks > 20 || now != BaseDinoEntity.FLIGHT_FLAP && now != BaseDinoEntity.FLIGHT_GLIDE)) {
            dino.setFlight(want);
            poseTicks = 0;
        }
    }

    /** Turns towards the target by at most {@code turn} degrees, keeps clear of walls and sets the velocity. */
    private void steer(Vec3 target, double wantedSpeed, double wantedVy, float turn) {
        Vec3 to = target.subtract(dino.position());
        float wantYaw = to.horizontalDistanceSqr() < 0.04D ? dino.getYRot() : yawTo(to);
        if (phase != Phase.DIVE && phase != Phase.SKIM) {
            if (ticks % 4 == 0 || dino.horizontalCollision) {
                double look = phase == Phase.LAND ? 3.0D : 5.0D + speed * 14.0D;
                if (dino.horizontalCollision || free(heading(dino.getYRot()), look) < look) {
                    double l = free(heading(dino.getYRot() - 50.0F), look), r = free(heading(dino.getYRot() + 50.0F), look);
                    if (avoid <= 0) side = l > r ? -1 : 1;
                    avoid = phase == Phase.LAND ? 6 : 14;
                }
            }
            if (avoid <= 0) {
                avoidFor = 0;
            } else {
                avoid--;
                // walls all around for seconds: back home, over the top
                wantYaw = ++avoidFor > 70 ? yawTo(Vec3.atBottomCenterOf(dino.home()).subtract(dino.position())) : dino.getYRot() + side * 60.0F;
                turn = Math.max(turn, 9.0F);
                wantedSpeed *= 0.6D;
                if (phase != Phase.LAND && dino.getY() < ceilingY - dino.getBbHeight() - 2.0D) wantedVy = Math.max(wantedVy, 0.25D);
            }
        }
        float yaw = Mth.approachDegrees(dino.getYRot(), wantYaw, turn);
        dino.setYRot(yaw);
        dino.setYHeadRot(yaw);
        dino.yBodyRot = yaw;
        speed += (wantedSpeed - speed) * 0.08D;
        vy += (wantedVy - vy) * 0.15D;
        Vec3 dir = heading(yaw);
        dino.setDeltaMovement(dir.x * speed, vy, dir.z * speed);
    }

    // ------------------------------------------------------------------ fishing
    private boolean water(BlockPos p) { return dino.level().getFluidState(p).is(FluidTags.WATER); }

    /** In water with open air above, and not deeper than the beak reaches. */
    private boolean catchable(LivingEntity e) {
        BlockPos.MutableBlockPos p = e.blockPosition().mutable();
        for (int i = 0; i < 5; i++) {
            if (!water(p)) {
                return p.getY() - e.getY() <= (soarer ? 2.6D : 1.6D) && dino.level().getBlockState(p).isAir();
            }
            p.move(0, 1, 0);
        }
        return false;
    }

    private void lookForFish() {
        double reach = soarer ? 40.0D : 24.0D;
        fish = null;
        for (WaterAnimal e : dino.level().getEntitiesOfClass(WaterAnimal.class, dino.getBoundingBox().inflate(reach, 40.0D, reach),
                e -> DinoSenses.isPrey(dino, e) && catchable(e))) {
            if (fish == null || dino.distanceToSqr(e) < dino.distanceToSqr(fish)) fish = e;
        }
        if (fish != null) {
            set(Phase.APPROACH);
            return;
        }
        // nothing to see: try its luck along the surface of open water
        for (int i = 0; i < 6; i++) {
            double a = rnd().nextDouble() * Math.PI * 2.0D, r = 10.0D + rnd().nextDouble() * (reach - 12.0D);
            Vec3 p = new Vec3(dino.getX() + Math.cos(a) * r, dino.getY(), dino.getZ() + Math.sin(a) * r);
            if (!alive(p)) continue;
            double y = floorBelow(p);
            BlockPos top = BlockPos.containing(p.x, y - 0.3D, p.z);
            boolean open = true;
            for (int dx = -3; dx <= 3 && open; dx += 3) {
                for (int dz = -3; dz <= 3 && open; dz += 3) {
                    open = water(top.offset(dx, 0, dz)) && dino.level().getBlockState(top.offset(dx, 1, dz)).isAir();
                }
            }
            if (open) {
                point = new Vec3(p.x, y, p.z);
                set(Phase.SKIM);
                return;
            }
        }
        fishCooldown = 300;
    }

    private void approach() {
        if (fish == null || !fish.isAlive() || !catchable(fish) || phaseTicks > 300) {
            fish = null;
            fishCooldown = 60;
            nextPoint();
            set(Phase.CRUISE);
            return;
        }
        Vec3 to = fish.position().subtract(dino.position());
        double flat = to.horizontalDistance(), above = -to.y;
        steer(fish.position(), top() * 0.6D, Mth.clamp((fish.getY() + (soarer ? 9.0D : 5.0D) - dino.getY()) * 0.05D, -0.3D, 0.2D), 6.0F);
        pose(vy > 0.02D);
        float off = Math.abs(Mth.wrapDegrees(yawTo(to) - dino.getYRot()));
        if (flat < above * 1.6D + 3.0D && flat > 3.0D && off < 25.0F) {
            dino.setFlight(BaseDinoEntity.FLIGHT_DIVE);
            set(Phase.DIVE);
        }
    }

    private void dive() {
        if (fish == null || !fish.isAlive() || phaseTicks > 70) {
            pullUp(60);
            return;
        }
        Vec3 to = fish.position().subtract(dino.position());
        double flat = Math.max(0.5D, to.horizontalDistance());
        double fall = Mth.clamp(to.y / flat * Math.max(0.2D, speed), -0.75D, 0.1D);
        vy += (fall - vy) * 0.3D;
        steer(fish.position(), Math.min(top(), Math.max(0.25D, flat * 0.18D)), vy, 12.0F);
        if (dino.getBoundingBox().inflate(0.9D, 0.8D, 0.9D).intersects(fish.getBoundingBox())) {
            splash();
            if (fish.getBbWidth() * fish.getBbHeight() < 0.5D) {
                dino.onKill(fish);
                dino.feed(25.0F);
                fish.discard();                                           // swallowed whole
                dino.playSound(SoundEvents.GENERIC_EAT, 0.8F, 1.2F);
            } else {
                dino.doHurtTarget(fish);
                if (!fish.isAlive()) dino.onKill(fish);
            }
            pullUp(dino.hungry() ? 60 : 400);
        } else if (dino.onGround() || dino.horizontalCollision) {
            pullUp(100);
        }
    }

    private void skim() {
        double flat = point.subtract(dino.position()).horizontalDistance();
        steer(point, top() * 0.5D, Mth.clamp((point.y + 0.25D - dino.getY()) * (flat > 12.0D ? 0.04D : 0.15D), -0.4D, 0.15D), 6.0F);
        pose(vy > 0.02D);
        boolean low = dino.getY() - floorY < 1.2D;
        if (low && phaseTicks % 3 == 0) splash();
        if (flat < 2.5D || phaseTicks > 240 || dino.horizontalCollision) {
            if (low && water(BlockPos.containing(dino.getX(), floorY - 0.3D, dino.getZ())) && rnd().nextInt(5) < 2) {
                dino.feed(40.0F);
                dino.playSound(SoundEvents.GENERIC_EAT, 0.8F, 1.2F);
            }
            pullUp(dino.hungry() ? 80 : 400);
        }
    }

    private void splash() {
        if (dino.level() instanceof ServerLevel server) {
            Vec3 beak = dino.position().add(heading(dino.getYRot()).scale(dino.getBbWidth()));
            server.sendParticles(ParticleTypes.SPLASH, beak.x, beak.y + 0.3D, beak.z, 12, 0.3D, 0.1D, 0.3D, 0.1D);
        }
        if (ticks % 6 == 0 || phase == Phase.DIVE) dino.playSound(SoundEvents.DOLPHIN_SPLASH, 0.4F, 1.3F);
    }

    private void pullUp(int wait) {
        fish = null;
        fishCooldown = wait;
        climbing = true;
        dino.setFlight(BaseDinoEntity.FLIGHT_FLAP);
        nextPoint();
        set(Phase.CRUISE);
    }

    // ------------------------------------------------------------------ landing
    private void chooseLanding() {
        for (int i = 0; i < 16; i++) {
            Vec3 c = i < 10 ? Vec3.atBottomCenterOf(dino.home()) : dino.position();
            double a = rnd().nextDouble() * Math.PI * 2.0D, r = 4.0D + rnd().nextDouble() * 18.0D;
            Vec3 p = new Vec3(c.x + Math.cos(a) * r, dino.getY(), c.z + Math.sin(a) * r);
            if (!alive(p)) continue;
            double y = floorBelow(p);
            BlockPos under = BlockPos.containing(p.x, y - 0.1D, p.z);
            BlockState state = dino.level().getBlockState(under);
            if (!state.getFluidState().isEmpty() || state.is(BlockTags.LEAVES) || !state.isFaceSturdy(dino.level(), under, Direction.UP)) continue;
            Vec3 spot = new Vec3(p.x, y, p.z);
            if (danger != null && spot.distanceToSqr(danger) < 400.0D) continue;
            if (!dino.level().noCollision(dino, dino.getDimensions(dino.getPose()).makeBoundingBox(spot.add(0.0D, 0.1D, 0.0D)))) continue;
            point = spot;
            set(Phase.LAND);
            return;
        }
        nextPoint();
        airTime = airTicks + 100;
        set(Phase.CRUISE);
    }

    private void land() {
        Vec3 to = point.subtract(dino.position());
        double flat = to.horizontalDistance(), above = -to.y;
        if (dino.flight() != BaseDinoEntity.FLIGHT_LAND && above > 9.0D + flat * 0.5D) {
            steer(circle(soarer ? 11.0D : 5.0D), top() * 0.55D, -0.24D, 6.0F);       // too high: spirals down
            pose(false);
        } else if (dino.flight() != BaseDinoEntity.FLIGHT_LAND && !(flat < 5.0D && above < 8.0D)) {
            // comes down on a slope of about one in two, slower and slower
            double slope = Mth.clamp((point.y + 1.5D + flat * 0.5D - dino.getY()) * 0.06D, -0.3D, 0.15D);
            steer(point, top() * (flat > 16.0D ? 0.6D : 0.4D), slope, flat > 16.0D ? 5.0F : 10.0F);
            pose(vy > 0.02D);
        } else {
            dino.setFlight(BaseDinoEntity.FLIGHT_LAND);                    // flare: body up, wings beating against the fall
            steer(point, Math.min(top() * 0.3D, flat * 0.12D), above > 3.0D ? -0.16D : -0.1D, 14.0F);
        }
        if (dino.onGround()) {
            dino.setFlight(BaseDinoEntity.FLIGHT_NONE);
            return;
        }
        if (phaseTicks > 360 || dino.isInWater()) {
            if (++failures > 6) {
                dino.setFlight(BaseDinoEntity.FLIGHT_NONE);
                return;
            }
            dino.setFlight(BaseDinoEntity.FLIGHT_FLAP);
            climbing = true;
            nextPoint();
            set(Phase.CRUISE);
        }
    }
}
