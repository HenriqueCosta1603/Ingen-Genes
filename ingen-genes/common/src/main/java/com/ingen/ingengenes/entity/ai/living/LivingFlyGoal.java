package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.77: the flight of the living birds (LivingHabits.flight). It takes off when it is scared, now and then of its own accord and at dusk, flaps or circles with still wings,
 * and comes down on a tree top, a rock or the ground. A bird of prey looks for small animals from up there, folds its wings and strikes with its feet first.
 * One that lives on the dead (Flight.scavenges) circles over a body until the coast is clear and then feeds beside it.
 * One that lives on nectar (Flight.hovers) goes from flower to flower and stands still in the air before each; it carries pollen, and the male drives other males off.
 * <p>The state of the wings is synced (GeneAnimalEntity.flight); while it is not NONE the bird moves by its own speed alone (GeneAnimalEntity.travel).
 */
public class LivingFlyGoal extends Goal {
    private enum Phase { TAKEOFF, CRUISE, SOAR, APPROACH, DIVE, LAND, FEAST, SIP, CHASE }

    private final GeneAnimalEntity bird;
    private final LivingHabits.Flight wings;
    private Phase phase;
    private int ticks, phaseTicks, airTicks, airTime, poseTicks;
    private int wait;
    private int huntAgain = 100;
    private int side = 1;
    private int avoid, avoidFor, stuck, misses;
    private double speed, vy, floorY, ceilingY, altitude;
    private boolean climbing, fleeing, caught;
    private Vec3 point = Vec3.ZERO, danger, last = Vec3.ZERO;
    private LivingEntity quarry;
    /** A dead dinosaur or a piece of meat, and how long it has been circling over it. */
    private Entity carrion;
    private int circled;
    /** The water it took off from, or the nearest: a flight ends there (Flight.floats). */
    private BlockPos pond;
    /** The flower it drinks from, or the player who holds one; how long it has hung there, and the flowers it has emptied (until when). */
    private BlockPos flower;
    private Player cup;
    private int sipped, sipFor;
    private final java.util.Map<BlockPos, Long> emptied = new java.util.HashMap<>();
    private GeneAnimalEntity rival;
    private Vec3 post = Vec3.ZERO;
    private int calm;

    public LivingFlyGoal(GeneAnimalEntity bird, LivingHabits.Flight wings) {
        this.bird = bird;
        this.wings = wings;
        this.wait = 100 + bird.getRandom().nextInt(200);
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private RandomSource rnd() { return bird.getRandom(); }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    // ------------------------------------------------------------------ when
    /** Whoever comes too near: a player on foot who neither sneaks nor holds food, or whoever hurt it. */
    private Vec3 threat() {
        if (bird.hurtTime > 0) return bird.getLastHurtByMob() != null ? bird.getLastHurtByMob().position() : bird.position().add(rnd().nextGaussian(), 0.0D, rnd().nextGaussian());
        if (bird.scare != null) return bird.scare;
        if (wings.shy <= 0.0D || bird.isInLove()) return null;
        Player p = bird.level().getNearestPlayer(bird.getX(), bird.getY(), bird.getZ(), wings.shy, EntitySelector.NO_CREATIVE_OR_SPECTATOR);
        if (p == null || p.isShiftKeyDown() || bird.isFood(p.getMainHandItem()) || bird.isFood(p.getOffhandItem()) || bird.level().getGameTime() < bird.trustUntil) return null;
        return p.position();
    }

    private boolean dusk() {
        long t = bird.level().getDayTime() % 24000L;
        return !LivingHabits.of(bird.kind()).nocturnal && t > 12000L && t < 22500L;
    }

    /** Where it will spend the night: on a tree, or on the water or beside it for a mallard. */
    private boolean settled() {
        return bird.perched() || wings.floats && bird.getVariant() == com.ingen.ingengenes.genetics.DinoVariant.FOREST_130001;
    }

    private boolean hungry() {
        return (wings.swoops != null || wings.scavenges) && !dusk() && bird.level().getGameTime() >= bird.fedUntil && huntAgain <= 0;
    }

    @Override
    public boolean canUse() {
        if (wait > 0) wait--;
        if (huntAgain > 0) huntAgain--;
        if (bird.isBaby() || bird.isPassenger() || bird.isLeashed() || bird.isVehicle()) return false;
        if (!bird.onGround() && !bird.isInWater() && bird.fallDistance > 0.7F) return begin(false); // nothing under its feet: opens its wings
        if ((bird.tickCount + bird.getId()) % 4 != 0) return false;
        if (bird.isInWater() && !wings.floats) return begin(false);
        danger = threat();
        bird.scare = null;
        if (danger != null) {
            if (wings.flock) for (GeneAnimalEntity m : mates(12.0D)) if (m.flight() == BaseDinoEntity.FLIGHT_NONE) {
                m.scare = danger;
                if (bird.joins == null && m.joins == null) m.joins = bird; // they stay together
            }
            return begin(true);
        }
        if (bird.isDinoSleeping() || bird.isInLove() || bird.dinoAction() == DinoAnimations.ACT_EAT) return false;
        if (hungry() && bird.tickCount % 20 < 4) {
            quarry = spy();
            if (quarry == null) carrion = carrion();
            if (quarry != null || carrion != null) return begin(false);
        }
        if (bird.joins != null) return begin(false);
        if (wings.hovers && !dusk() && (cup = cup()) != null) return begin(false);
        if (wait > 0 || bird.dinoAction() != DinoAnimations.ACT_NONE) return false;
        if (dusk() && settled()) return false; // stays where it will sleep
        return begin(false);
    }

    private boolean begin(boolean flee) {
        fleeing = flee;
        return true;
    }

    private java.util.List<GeneAnimalEntity> mates(double r) {
        return bird.level().getEntitiesOfClass(GeneAnimalEntity.class, bird.getBoundingBox().inflate(r, r * 0.5D, r), o -> o != bird && o.kind() == bird.kind() && !o.isBaby() && o.isAlive());
    }

    /** The nearest small animal in the open that it could strike. */
    private LivingEntity spy() {
        LivingEntity best = null;
        if (wings.swoops == null) return null;
        double r = wings.sight;
        for (LivingEntity e : bird.level().getEntitiesOfClass(LivingEntity.class, bird.getBoundingBox().inflate(r, r, r), wings.swoops)) {
            if (!e.isAlive() || e == bird || e.isInWater() || best != null && bird.distanceToSqr(e) >= bird.distanceToSqr(best)) continue;
            if (bird.level().canSeeSky(BlockPos.containing(e.getEyePosition())) && bird.hasLineOfSight(e)) best = e;
        }
        return best;
    }

    /** The nearest dead body or meat in the open; the turkey vulture smells it under trees as well. */
    private Entity carrion() {
        if (!wings.scavenges) return null;
        Entity best = null;
        double r = wings.sight;
        boolean nose = bird.getVariant() == wings.smells;
        for (Entity e : bird.level().getEntitiesOfClass(Entity.class, bird.getBoundingBox().inflate(r, 48.0D, r), this::edible)) {
            if (best != null && bird.distanceToSqr(e) >= bird.distanceToSqr(best)) continue;
            if (alive(e.position()) && bird.level().canSeeSky(e.blockPosition().above()) || nose && bird.distanceToSqr(e) < r * r * 0.25D) best = e;
        }
        return best;
    }

    private boolean edible(Entity e) {
        return !e.isRemoved() && !e.isInWater() && (e instanceof BaseDinoEntity d ? d.meat() > 0.0F && !d.isStashed() : e instanceof net.minecraft.world.entity.item.ItemEntity i && i.onGround() && bird.isFood(i.getItem()));
    }

    /** Nobody at the body but its own kind: no player, no hunter that still eats. */
    private boolean coast(Entity body) {
        return bird.level().getNearestPlayer(body.getX(), body.getY(), body.getZ(), wings.shy + 1.0D, EntitySelector.NO_CREATIVE_OR_SPECTATOR) == null
                && bird.level().getEntitiesOfClass(BaseDinoEntity.class, body.getBoundingBox().inflate(6.0D, 3.0D, 6.0D), d -> d.isAlive() && d.temperament().hunts() && !d.isDinoSleeping()).isEmpty();
    }

    @Override
    public boolean canContinueToUse() {
        return bird.isAlive() && !bird.isPassenger() && (bird.flight() != BaseDinoEntity.FLIGHT_NONE || phase == Phase.FEAST);
    }

    @Override
    public void start() {
        ticks = circled = airTicks = poseTicks = avoid = avoidFor = stuck = misses = 0;
        vy = speed = 0.0D;
        climbing = true;
        caught = false;
        flower = null;
        rival = null;
        calm = 0;
        airTime = fleeing ? 100 + rnd().nextInt(100) : wings.air / 2 + rnd().nextInt(wings.air);
        altitude = wings.height * (0.7D + 0.6D * rnd().nextDouble());
        last = bird.position();
        bird.setDinoSleeping(false);
        bird.setDinoAction(DinoAnimations.ACT_NONE);
        bird.getNavigation().stop();
        measure();
        if (bird.onGround() || bird.isInWater()) {
            set(Phase.TAKEOFF);
            bird.setFlight(BaseDinoEntity.FLIGHT_TAKEOFF);
            bird.setYRot(openHeading());
            if (fleeing && rnd().nextInt(3) == 0) bird.callOut();
        } else {
            speed = Math.max(bird.getDeltaMovement().horizontalDistance(), wings.top * 0.4D);
            vy = bird.getDeltaMovement().y;
            bird.setFlight(BaseDinoEntity.FLIGHT_FLAP);
            aloft();
        }
        if (wings.flock && !fleeing && bird.joins == null) for (GeneAnimalEntity m : mates(14.0D)) if (rnd().nextInt(4) != 0) m.joins = bird;
        if (bird.joins != null && bird.joins.joins == bird) bird.joins = null; // two that follow each other would never come down
        if (bird.joins != null) airTime = 80 + rnd().nextInt(200);
        if (wings.floats) {
            BlockPos near = bird.isInWater() ? bird.blockPosition() : LivingSwimGoal.water(bird, 20, true);
            if (near != null) pond = near;
        }
    }

    @Override
    public void stop() {
        bird.setFlight(BaseDinoEntity.FLIGHT_NONE);
        if (phase == Phase.FEAST) bird.setDinoAction(DinoAnimations.ACT_NONE);
        bird.setDeltaMovement(bird.getDeltaMovement().scale(0.3D));
        bird.resetFallDistance();
        quarry = null;
        carrion = null;
        bird.joins = null;
        cup = null;
        wait = wings.rest / 2 + rnd().nextInt(wings.rest);
        if (dusk() && !settled()) wait = 40;
        if (airTicks > 60 && !fleeing) bird.findGift();
    }

    private void set(Phase p) {
        phase = p;
        phaseTicks = 0;
    }

    /** Off the ground: after the prey, or to the next point. */
    private void aloft() {
        if (quarry != null) set(Phase.APPROACH);
        else if (!thirsty()) {
            nextPoint();
            set(Phase.CRUISE);
        }
    }

    // ------------------------------------------------------------------ the air around it
    private double floorBelow(Vec3 p) {
        BlockHitResult hit = bird.level().clip(new ClipContext(p.add(0.0D, 0.4D, 0.0D), p.add(0.0D, -64.0D, 0.0D), ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, bird));
        return hit.getType() == HitResult.Type.MISS ? p.y - 64.0D : hit.getLocation().y;
    }

    private void measure() {
        floorY = floorBelow(bird.position());
        Vec3 from = bird.position().add(0.0D, bird.getBbHeight() * 0.5D, 0.0D);
        BlockHitResult hit = bird.level().clip(new ClipContext(from, from.add(0.0D, 32.0D, 0.0D), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, bird));
        ceilingY = hit.getType() == HitResult.Type.MISS ? bird.getY() + 48.0D : hit.getLocation().y;
    }

    private static Vec3 heading(float yaw) { return Vec3.directionFromRotation(0.0F, yaw); }

    private static float yawTo(Vec3 v) { return (float) Math.toDegrees(Math.atan2(v.z, v.x)) - 90.0F; }

    /** Is the world running there? It would hang still in the air past the simulation distance. */
    private boolean alive(Vec3 p) {
        BlockPos at = BlockPos.containing(p);
        return bird.level().hasChunkAt(at) && (!(bird.level() instanceof ServerLevel server) || server.isPositionEntityTicking(at));
    }

    /** Free distance in that direction, up to the given length. Unloaded land counts as a wall. */
    private double free(Vec3 dir, double length) {
        Vec3 from = bird.position().add(0.0D, bird.getBbHeight() * 0.5D, 0.0D), to = from.add(dir.scale(length));
        if (!alive(to)) return 0.0D;
        BlockHitResult hit = bird.level().clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, bird));
        return hit.getType() == HitResult.Type.MISS ? length : hit.getLocation().distanceTo(from);
    }

    /** The clearest way to start: away from the danger, towards the prey, or at random. */
    private float openHeading() {
        float base = danger != null ? yawTo(bird.position().subtract(danger)) : quarry != null ? yawTo(quarry.position().subtract(bird.position())) : rnd().nextFloat() * 360.0F, best = base;
        double most = -1.0D;
        for (int i = 0; i < 8; i++) {
            float yaw = base + (i % 2 == 0 ? 1 : -1) * ((i + 1) / 2) * 45.0F;
            double f = free(heading(yaw).add(0.0D, 0.7D, 0.0D), 9.0D);
            if (f > most + 1.0D) {
                most = f;
                best = yaw;
            }
        }
        return best;
    }

    private void nextPoint() {
        if (bird.joins != null && bird.joins.isAlive() && bird.joins.isDinoFlying()) { // stays with the one that started
            point = bird.joins.position().add(bird.joins.getDeltaMovement().scale(20.0D)).add(rnd().nextGaussian() * 2.0D, 0.0D, rnd().nextGaussian() * 2.0D);
            altitude = Math.max(3.0D, bird.joins.getY() - floorY + rnd().nextGaussian());
            return;
        }
        if (pond != null && !fleeing && pond.distToCenterSqr(bird.getX(), pond.getY(), bird.getZ()) > wings.range * wings.range) { // rounds over its own water
            point = new Vec3(pond.getX() + rnd().nextGaussian() * 5.0D, 0.0D, pond.getZ() + rnd().nextGaussian() * 5.0D);
            return;
        }
        if (bird.home != null && !fleeing && bird.home.distToCenterSqr(bird.getX(), bird.getY(), bird.getZ()) > wings.range * wings.range) { // too far out: back to where it lives
            point = new Vec3(bird.home.getX() + rnd().nextGaussian() * 6.0D, 0.0D, bird.home.getZ() + rnd().nextGaussian() * 6.0D);
            return;
        }
        Vec3 from = fleeing && danger != null ? bird.position().add(bird.position().subtract(danger).multiply(1.0D, 0.0D, 1.0D).normalize().scale(24.0D)) : bird.position();
        double a = rnd().nextDouble() * Math.PI * 2.0D, r = (fleeing ? 0.3D : 1.0D) * wings.range * (0.4D + 0.6D * rnd().nextDouble());
        point = new Vec3(from.x + Math.cos(a) * r, 0.0D, from.z + Math.sin(a) * r);
    }

    // ------------------------------------------------------------------ every tick
    @Override
    public void tick() {
        ticks++;
        phaseTicks++;
        if (huntAgain > 0) huntAgain--;
        bird.resetFallDistance();
        if (phase == Phase.FEAST) {
            feast();
            return;
        }
        if (phase == Phase.TAKEOFF) {
            takeOff();
            return;
        }
        airTicks++;
        if (ticks % 5 == 0) measure();
        if (wings.hovers && (ticks + bird.getId()) % 10 == 0) quarrel();
        if (ticks % 40 == 0) {
            if (bird.position().distanceTo(last) < 1.5D && phase != Phase.LAND && !wings.hovers) { // caught in a tree or a corner
                if (++stuck > 6) {
                    bird.setFlight(BaseDinoEntity.FLIGHT_NONE);
                    return;
                }
                bird.setYRot(openHeading());
                quarry = null;
                nextPoint();
                set(Phase.CRUISE);
            }
            last = bird.position();
        }
        if (bird.onGround() && airTicks > 10 && (phase == Phase.CRUISE || phase == Phase.SOAR)) {
            if (!fleeing) {
                bird.setFlight(BaseDinoEntity.FLIGHT_NONE);
                return;
            }
            vy = 0.3D;
            climbing = true;
        }
        if (hungry() && quarry == null && ticks % 20 == 0 && airTicks > 40 && (phase == Phase.CRUISE || phase == Phase.SOAR) && !fleeing) {
            quarry = spy();
            if (quarry != null) set(Phase.APPROACH);
            else if (carrion == null && (carrion = carrion()) != null) {
                bird.joins = null;
                set(Phase.CRUISE);
            }
        }
        switch (phase) {
            case CRUISE -> cruise();
            case SOAR -> soar();
            case APPROACH -> approach();
            case DIVE -> dive();
            case LAND -> land();
            case SIP -> sip();
            case CHASE -> chase();
            default -> { }
        }
        if ((bird.flight() == BaseDinoEntity.FLIGHT_FLAP || bird.flight() == BaseDinoEntity.FLIGHT_HOVER || bird.flight() == BaseDinoEntity.FLIGHT_LAND) && ticks % wings.beat == 0) flap(1.0F, 1.0F);
    }

    private void flap(float loud, float pitch) {
        bird.playSound(wings.hovers ? com.ingen.ingengenes.registry.ModSounds.HUM.get() : SoundEvents.PARROT_FLY, wings.loud * loud, wings.pitch * pitch);
    }

    private void takeOff() {
        if (phaseTicks < wings.crouch) {
            bird.setDeltaMovement(0.0D, bird.isInWater() ? 0.05D : -0.08D, 0.0D);
            return;
        }
        Vec3 dir = heading(bird.getYRot());
        bird.yBodyRot = bird.getYRot();
        bird.setYHeadRot(bird.getYRot());
        speed = Math.min(wings.top * 0.6D, 0.06D * (phaseTicks - wings.crouch + 1));
        vy = wings.climb * 1.6D;
        bird.setDeltaMovement(dir.x * speed, vy, dir.z * speed);
        if (phaseTicks == wings.crouch) flap(1.5F, 0.9F);
        if (phaseTicks == wings.crouch + 4) bird.setFlight(BaseDinoEntity.FLIGHT_FLAP);
        if (phaseTicks >= wings.crouch + 9 || bird.verticalCollision && phaseTicks > wings.crouch + 4) {
            bird.setFlight(BaseDinoEntity.FLIGHT_FLAP);
            measure();
            aloft();
        }
    }

    private void cruise() {
        if (carrion != null && !fleeing) {
            wheel();
            return;
        }
        if (bird.joins != null && ticks % 10 == 0) nextPoint();
        double wanted = Math.min(floorY + altitude, ceilingY - bird.getBbHeight() - 1.0D), band = wings.soars ? 4.0D : 1.0D;
        if (bird.getY() < wanted - band) climbing = true;
        if (bird.getY() >= wanted) climbing = false;
        double rise = climbing ? wings.climb : bird.getY() > wanted + 6.0D ? -0.15D : -0.04D;
        steer(point, fleeing ? wings.top : wings.top * 0.75D, rise, wings.turn);
        pose(climbing || !wings.soars && (airTicks / 12) % 5 < 3 || fleeing && airTicks < 80);
        if (fleeing && airTicks > (wings.hovers ? 50 : 100)) fleeing = false;
        boolean there = bird.position().multiply(1.0D, 0.0D, 1.0D).distanceToSqr(point.x, 0.0D, point.z) < 16.0D + (wings.soars ? 48.0D : 0.0D);
        boolean late = dusk() && airTicks > 60 && !fleeing;
        if (!late && airTicks < airTime && phaseTicks % 40 == 20 && thirsty()) return;
        if (!there && !late && phaseTicks < 300 && !(airTicks > airTime && phaseTicks > 60)) return;
        boolean leader = bird.joins != null && bird.joins.isDinoFlying() && airTicks < airTime + 200;
        if ((airTicks > airTime || late) && !fleeing && !leader) {
            chooseLanding();
        } else if (wings.soars && !fleeing && !bird.level().isRaining() && ceilingY > bird.getY() + 12.0D && rnd().nextInt(5) < 4) {
            side = rnd().nextBoolean() ? 1 : -1;
            point = new Vec3(bird.getX(), 0.0D, bird.getZ()).add(heading(bird.getYRot() + side * 90.0F).scale(wings.circle));
            set(Phase.SOAR);
        } else {
            nextPoint();
            set(Phase.CRUISE);
        }
    }

    /** Over to the body, round and round above it, and down when nobody is there any more. */
    private void wheel() {
        if (!edible(carrion) || dusk() || ++circled > 1600) {
            if (circled > 1600) huntAgain = 1200;
            carrion = null;
            nextPoint();
            return;
        }
        Vec3 out = bird.position().subtract(carrion.position()).multiply(1.0D, 0.0D, 1.0D);
        double wanted = Math.min(carrion.getY() + altitude * 0.7D, ceilingY - bird.getBbHeight() - 1.0D);
        climbing = bird.getY() < wanted - (climbing ? 0.0D : 4.0D);
        Vec3 r = out.lengthSqr() < 0.01D ? new Vec3(1.0D, 0.0D, 0.0D) : out.normalize();
        double off = Mth.clamp((out.length() - wings.circle) / wings.circle, -0.8D, 0.8D);
        boolean far = out.length() > wings.circle * 2.5D;
        steer(far ? carrion.position() : bird.position().add(new Vec3(-r.z * side, 0.0D, r.x * side).add(r.scale(-off)).scale(12.0D)), wings.top * (far ? 0.8D : 0.62D), climbing ? wings.climb : bird.getY() > wanted + 5.0D ? -0.12D : 0.0D, wings.turn);
        pose(climbing || far && (airTicks / 30) % 4 == 0);
        if (far || circled < 140 || (circled + bird.getId()) % 20 != 0 || !coast(carrion)) return;
        double a = rnd().nextDouble() * Math.PI * 2.0D, d = carrion.getBbWidth() * 0.5D + 0.45D;
        point = carrion.position().add(Math.cos(a) * d, 0.0D, Math.sin(a) * d);
        caught = true;
        set(Phase.LAND);
    }

    /** Wide circles with still wings, rising slowly on warm air. */
    private void soar() {
        Vec3 out = bird.position().subtract(point).multiply(1.0D, 0.0D, 1.0D), r = out.lengthSqr() < 0.01D ? new Vec3(1.0D, 0.0D, 0.0D) : out.normalize();
        double off = Mth.clamp((out.length() - wings.circle) / wings.circle, -0.8D, 0.8D);
        steer(bird.position().add(new Vec3(-r.z * side, 0.0D, r.x * side).add(r.scale(-off)).scale(12.0D)), wings.top * 0.65D, bird.getY() > Math.min(floorY + altitude + 14.0D, ceilingY - 4.0D) ? -0.02D : 0.05D, wings.turn);
        pose(false);
        if (phaseTicks > 260 || airTicks > airTime || dusk()) {
            nextPoint();
            set(Phase.CRUISE);
        }
    }

    /** A series of wing beats or a glide lasts at least half a second. */
    private void pose(boolean flap) {
        poseTicks++;
        int now = bird.flight(), want = flap || avoid > 0 ? BaseDinoEntity.FLIGHT_FLAP : BaseDinoEntity.FLIGHT_GLIDE;
        if (now != want && (poseTicks > (wings.soars ? 20 : 8) || now != BaseDinoEntity.FLIGHT_FLAP && now != BaseDinoEntity.FLIGHT_GLIDE)) {
            bird.setFlight(want);
            poseTicks = 0;
        }
    }

    private void face(float yaw) {
        bird.setYRot(yaw);
        bird.setYHeadRot(yaw);
        bird.yBodyRot = yaw;
    }

    /** Turns towards the target by at most {@code turn} degrees, keeps clear of walls and sets the velocity. */
    private void steer(Vec3 target, double wantedSpeed, double wantedVy, float turn) {
        Vec3 to = target.subtract(bird.position());
        float wantYaw = to.horizontalDistanceSqr() < 0.04D ? bird.getYRot() : yawTo(to);
        if (ticks % 4 == 0 || bird.horizontalCollision) {
            double look = phase == Phase.LAND ? 1.5D : 3.0D + speed * 14.0D;
            if (bird.horizontalCollision || free(heading(bird.getYRot()), look) < look) {
                double l = free(heading(bird.getYRot() - 50.0F), look), r = free(heading(bird.getYRot() + 50.0F), look);
                if (avoid <= 0) side = l > r ? -1 : 1;
                avoid = phase == Phase.LAND ? 5 : 12;
            }
        }
        if (avoid <= 0) {
            avoidFor = 0;
        } else {
            avoid--;
            if (++avoidFor < 70) wantYaw = bird.getYRot() + side * 60.0F; // walls all around for seconds: straight on, over the top
            turn = Math.max(turn, 9.0F);
            wantedSpeed *= 0.6D;
            if (bird.getY() < ceilingY - bird.getBbHeight() - 1.0D) wantedVy = Math.max(wantedVy, wings.climb * 1.2D);
        }
        float yaw = Mth.approachDegrees(bird.getYRot(), wantYaw, turn);
        face(yaw);
        speed += (wantedSpeed - speed) * 0.1D;
        vy += (wantedVy - vy) * 0.18D;
        Vec3 dir = heading(yaw);
        bird.setDeltaMovement(dir.x * speed, vy, dir.z * speed);
    }

    // ------------------------------------------------------------------ the strike
    private void giveUp(int ticks) {
        quarry = null;
        huntAgain = ticks;
        climbing = true;
        nextPoint();
        set(Phase.CRUISE);
    }

    /** Gets above and behind it. */
    private void approach() {
        if (quarry == null || !quarry.isAlive() || phaseTicks > 400 || quarry.isInWater()) {
            giveUp(200);
            return;
        }
        Vec3 to = quarry.position().subtract(bird.position());
        double flat = to.horizontalDistance(), above = -to.y;
        steer(flat < 5.0D && above < 6.0D ? bird.position().add(heading(bird.getYRot()).scale(20.0D)) : quarry.position(), wings.top * 0.8D, Mth.clamp((quarry.getY() + 13.0D - bird.getY()) * 0.06D, -0.2D, wings.climb * 1.3D), wings.turn * 1.4F);
        pose(vy > 0.03D);
        float off = Math.abs(Mth.wrapDegrees(yawTo(to) - bird.getYRot()));
        if (above > 5.0D && flat < above * 1.8D + 3.0D && flat > 3.0D && off < 30.0F && bird.hasLineOfSight(quarry)) {
            bird.setFlight(BaseDinoEntity.FLIGHT_DIVE);
            set(Phase.DIVE);
        }
    }

    /** Straight down on it with folded wings, the feet thrown forward at the last moment. */
    private void dive() {
        if (quarry == null || !quarry.isAlive() || phaseTicks > 60) {
            giveUp(200);
            return;
        }
        Vec3 to = quarry.getBoundingBox().getCenter().add(quarry.getKnownMovement().scale(3.0D)).subtract(bird.position());
        double d = to.length(), v = Math.min(wings.top * 1.7D, 0.45D + phaseTicks * 0.05D);
        if (d < v * 6.0D) bird.setFlight(BaseDinoEntity.FLIGHT_LAND);
        Vec3 now = to.normalize().scale(Math.min(v, Math.max(0.3D, d)));
        face(Mth.approachDegrees(bird.getYRot(), yawTo(to), 15.0F));
        bird.setDeltaMovement(now);
        speed = now.horizontalDistance();
        vy = now.y;
        if (bird.getBoundingBox().inflate(0.45D, 0.35D, 0.45D).intersects(quarry.getBoundingBox())) {
            bird.swing(net.minecraft.world.InteractionHand.MAIN_HAND);
            bird.doHurtTarget(quarry);
            bird.playSound(SoundEvents.PLAYER_ATTACK_STRONG, 0.6F, 1.3F);
            if (!quarry.isAlive()) {
                caught = true;
                bird.fedUntil = bird.level().getGameTime() + 12000L;
                point = quarry.position();
                quarry = null;
                speed *= 0.3D;
                set(Phase.LAND);
            } else if (++misses > 2) giveUp(1200);
            else {
                climbing = true;
                vy = wings.climb;
                bird.setFlight(BaseDinoEntity.FLIGHT_FLAP);
                set(Phase.APPROACH);
            }
        } else if (bird.onGround() || bird.horizontalCollision) {
            misses++;
            if (misses > 2) giveUp(1200);
            else {
                vy = wings.climb;
                bird.setFlight(BaseDinoEntity.FLIGHT_FLAP);
                set(Phase.APPROACH);
            }
        }
    }

    /** Tears its catch to pieces where it lies. */
    private void feast() {
        if (carrion != null) {
            pick();
            return;
        }
        if (phaseTicks == 1) bird.setDinoAction(DinoAnimations.ACT_EAT);
        if (phaseTicks % 24 == 10) {
            bird.playSound(SoundEvents.FOX_EAT, 0.5F, 1.4F);
            if (bird.level() instanceof ServerLevel level) {
                Vec3 f = heading(bird.yBodyRot).scale(0.35D);
                level.sendParticles(new net.minecraft.core.particles.ItemParticleOption(net.minecraft.core.particles.ParticleTypes.ITEM, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.RABBIT)), bird.getX() + f.x, bird.getY() + 0.1D, bird.getZ() + f.z, 5, 0.06D, 0.03D, 0.06D, 0.03D);
            }
        }
        if (phaseTicks == 80) for (net.minecraft.world.entity.item.ItemEntity e : bird.level().getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, bird.getBoundingBox().inflate(2.5D), i -> bird.isFood(i.getItem()))) {
            e.getItem().shrink(1);
            if (e.getItem().isEmpty()) e.discard();
            break;
        }
        danger = phaseTicks % 5 == 0 ? threat() : null;
        if (phaseTicks < 260 && danger == null) return;
        if (phaseTicks >= 260) bird.heal(6.0F);
        bird.setDinoAction(DinoAnimations.ACT_NONE);
        phase = Phase.LAND; // over: canContinueToUse
    }

    /** Beside the dead body: walks up to it, tears at it with the others until it is full or nothing is left. */
    private void pick() {
        danger = phaseTicks % 5 == 0 ? threat() : null;
        boolean left = edible(carrion);
        if (!left || danger != null || phaseTicks > 900 || bird.isInWater()) {
            if (phaseTicks > 300) {
                bird.fedUntil = bird.level().getGameTime() + 6000L;
                bird.heal(6.0F);
            } else huntAgain = 200;
            bird.setDinoAction(DinoAnimations.ACT_NONE);
            carrion = null;
            phase = Phase.LAND; // over: canContinueToUse
            return;
        }
        Vec3 to = carrion.position().subtract(bird.position());
        if (to.horizontalDistance() > carrion.getBbWidth() * 0.5D + 0.7D) {
            bird.setDinoAction(DinoAnimations.ACT_NONE);
            bird.getMoveControl().setWantedPosition(carrion.getX(), carrion.getY(), carrion.getZ(), 0.9D);
            return;
        }
        face(Mth.approachDegrees(bird.getYRot(), yawTo(to), 12.0F));
        bird.setDinoAction(DinoAnimations.ACT_EAT);
        if (phaseTicks % 24 != 10) return;
        bird.playSound(SoundEvents.FOX_EAT, 0.5F, 1.1F);
        if (rnd().nextInt(8) == 0) bird.playSound(com.ingen.ingengenes.registry.ModSounds.VULTURE.get(), 0.6F, 1.0F);
        if (carrion instanceof BaseDinoEntity body) body.pickAt(0.15F);
        else if (phaseTicks > 120 && carrion instanceof net.minecraft.world.entity.item.ItemEntity i) {
            i.getItem().shrink(1);
            if (i.getItem().isEmpty()) i.discard();
            phaseTicks = Math.max(phaseTicks, 700);
        }
        if (bird.level() instanceof ServerLevel level) {
            Vec3 f = heading(bird.yBodyRot).scale(0.45D);
            level.sendParticles(new net.minecraft.core.particles.ItemParticleOption(net.minecraft.core.particles.ParticleTypes.ITEM, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.BEEF)), bird.getX() + f.x, bird.getY() + 0.15D, bird.getZ() + f.z, 4, 0.06D, 0.03D, 0.06D, 0.03D);
        }
    }

    // ------------------------------------------------------------------ nectar
    private static final java.util.Set<net.minecraft.world.level.block.Block> LOVED = java.util.Set.of(net.minecraft.world.level.block.Blocks.POPPY, net.minecraft.world.level.block.Blocks.RED_TULIP, net.minecraft.world.level.block.Blocks.ORANGE_TULIP,
            net.minecraft.world.level.block.Blocks.PINK_TULIP, net.minecraft.world.level.block.Blocks.ROSE_BUSH, net.minecraft.world.level.block.Blocks.PEONY, net.minecraft.world.level.block.Blocks.PINK_PETALS, net.minecraft.world.level.block.Blocks.TORCHFLOWER);

    /** A player who holds out something sweet. */
    private Player cup() {
        return bird.level().getNearestPlayer(bird.getX(), bird.getY(), bird.getZ(), 10.0D, e -> e instanceof Player p && !p.isSpectator() && (bird.isFood(p.getMainHandItem()) || bird.isFood(p.getOffhandItem())) && bird.hasLineOfSight(p));
    }

    private boolean blooms(BlockPos at) {
        BlockState s = bird.level().getBlockState(at);
        if (s.getBlock() instanceof net.minecraft.world.level.block.FlowerPotBlock pot) return pot.getPotted().defaultBlockState().is(BlockTags.FLOWERS) && pot.getPotted() != net.minecraft.world.level.block.Blocks.WITHER_ROSE;
        return s.is(BlockTags.FLOWERS) && !s.is(net.minecraft.world.level.block.Blocks.WITHER_ROSE) && s.getCollisionShape(bird.level(), at).isEmpty()
                && !(s.hasProperty(net.minecraft.world.level.block.DoublePlantBlock.HALF) && s.getValue(net.minecraft.world.level.block.DoublePlantBlock.HALF) == net.minecraft.world.level.block.state.properties.DoubleBlockHalf.LOWER);
    }

    /** Chooses the next one to drink from: a hand before a flower, red before other colours, near before far. False = nothing in bloom around it. */
    private boolean thirsty() {
        if (!wings.hovers || fleeing || dusk()) return false;
        flower = null;
        sipped = 0;
        sipFor = 30 + rnd().nextInt(40);
        if (cup == null || !sweet(cup)) cup = cup();
        if (cup != null) {
            set(Phase.SIP);
            return true;
        }
        long now = bird.level().getGameTime();
        emptied.values().removeIf(t -> t < now);
        double best = -1.0E9D;
        BlockPos from = BlockPos.containing(bird.getX(), Math.min(bird.getY(), floorY + 2.0D), bird.getZ());
        for (BlockPos p : BlockPos.betweenClosed(from.offset(-9, -4, -9), from.offset(9, 4, 9))) {
            if (!bird.level().hasChunkAt(p) || !blooms(p) || emptied.containsKey(p)) continue;
            double score = (LOVED.contains(bird.level().getBlockState(p).getBlock()) ? 3.0D : 0.0D) - Math.sqrt(p.distToCenterSqr(bird.position())) + rnd().nextDouble() * 4.0D;
            if (score > best) {
                best = score;
                flower = p.immutable();
            }
        }
        if (flower == null) return false;
        set(Phase.SIP);
        return true;
    }

    private boolean sweet(Player p) {
        return p.isAlive() && !p.isSpectator() && p.distanceToSqr(bird) < 196.0D && (bird.isFood(p.getMainHandItem()) || bird.isFood(p.getOffhandItem()));
    }

    /** The middle of the flower itself, or the hand. */
    private Vec3 nectar() {
        if (cup != null) {
            boolean right = bird.isFood(cup.getMainHandItem()) == (cup.getMainArm() == net.minecraft.world.entity.HumanoidArm.RIGHT);
            return cup.getEyePosition().add(heading(cup.getYRot()).scale(0.75D)).add(heading(cup.getYRot() + (right ? 90.0F : -90.0F)).scale(0.3D)).add(0.0D, -0.25D, 0.0D);
        }
        BlockState s = bird.level().getBlockState(flower);
        net.minecraft.world.phys.shapes.VoxelShape shape = s.getShape(bird.level(), flower);
        double top = s.getBlock() instanceof net.minecraft.world.level.block.FlowerPotBlock ? 0.8D : shape.isEmpty() ? 0.6D : shape.max(net.minecraft.core.Direction.Axis.Y);
        Vec3 o = s.getOffset(bird.level(), flower);
        return new Vec3(flower.getX() + 0.5D + o.x, flower.getY() + Math.max(0.15D, top - 0.12D), flower.getZ() + 0.5D + o.z);
    }

    /** Darts to it, stands still in the air with the bill inside, backs off a little and comes in again. */
    private void sip() {
        if (cup != null ? !sweet(cup) : flower == null || !blooms(flower)) {
            cup = null;
            onwards();
            return;
        }
        if (dusk()) {
            chooseLanding();
            return;
        }
        double size = bird.getScale() * bird.getAgeScale();
        Vec3 at = nectar(), away = bird.position().subtract(at).multiply(1.0D, 0.0D, 1.0D);
        away = away.lengthSqr() < 1.0E-4D ? heading(bird.getYRot() + 180.0F) : away.normalize();
        double back = sipped > 0 && (sipped / 9) % 3 == 2 ? 0.14D : 0.0D;
        Vec3 to = at.add(away.scale(0.11D * size + 0.08D + back)).add(0.0D, -0.04D * size + Math.sin(ticks * 0.35D) * 0.006D, 0.0D).subtract(bird.position());
        double d = to.length();
        if (d > 1.6D) {
            if (phaseTicks > 160) {
                skip();
                return;
            }
            steer(at, wings.top * Mth.clamp(d * 0.25D, 0.35D, 1.0D), Mth.clamp((at.y + Math.min(1.0D, d * 0.15D) - bird.getY()) * 0.2D, -0.25D, wings.climb), wings.turn);
            pose(true);
            return;
        }
        // the last stretch, and while it hangs there: straight in whatever direction, as no other bird can
        Vec3 v = to.scale(0.3D);
        double max = 0.22D;
        if (v.length() > max) v = v.normalize().scale(max);
        bird.setDeltaMovement(v);
        speed = 0.0D;
        vy = 0.0D;
        face(Mth.approachDegrees(bird.getYRot(), yawTo(at.subtract(bird.position())), 24.0F));
        bird.setFlight(BaseDinoEntity.FLIGHT_HOVER);
        if (d > 0.2D) {
            if (phaseTicks > 260 && sipped == 0) skip();
            return;
        }
        sipped++;
        if (sipped % 9 == 1 && rnd().nextInt(4) == 0 && bird.level() instanceof ServerLevel level) level.sendParticles(net.minecraft.core.particles.ParticleTypes.FALLING_NECTAR, at.x, at.y, at.z, 1, 0.02D, 0.0D, 0.02D, 0.0D);
        if (sipped < sipFor || cup != null && sipped < 160) return;
        bird.heal(1.0F);
        if (cup != null) {
            bird.trustUntil = bird.level().getGameTime() + 6000L;
            cup = null;
            sipped = 0;
            onwards();
            return;
        }
        pollinate();
        skip();
    }

    private void skip() {
        if (flower != null) emptied.put(flower, bird.level().getGameTime() + 1200L + rnd().nextInt(1200));
        flower = null;
        cup = null;
        onwards();
    }

    /** The next flower; to a branch when it has flown long enough or found none. */
    private void onwards() {
        if (airTicks > airTime) {
            chooseLanding();
            return;
        }
        if (thirsty()) return;
        nextPoint();
        set(Phase.CRUISE);
    }

    /** Pollen on its forehead: now and then another flower of the same kind comes up beside this one. */
    private void pollinate() {
        if (rnd().nextInt(25) != 0 || !(bird.level() instanceof ServerLevel level)) return;
        BlockState s = level.getBlockState(flower);
        if (!s.is(BlockTags.SMALL_FLOWERS)) return;
        int near = 0;
        for (BlockPos p : BlockPos.betweenClosed(flower.offset(-3, -1, -3), flower.offset(3, 1, 3))) if (level.getBlockState(p).is(BlockTags.FLOWERS) && ++near > 9) return;
        for (int i = 0; i < 8; i++) {
            BlockPos p = flower.offset(rnd().nextInt(5) - 2, rnd().nextInt(3) - 1, rnd().nextInt(5) - 2);
            if (!level.isEmptyBlock(p) || !s.canSurvive(level, p)) continue;
            level.setBlock(p, s, 3);
            level.sendParticles(net.minecraft.core.particles.ParticleTypes.HAPPY_VILLAGER, p.getX() + 0.5D, p.getY() + 0.4D, p.getZ() + 0.5D, 5, 0.2D, 0.2D, 0.2D, 0.0D);
            return;
        }
    }

    /** One male cannot stand another at his flowers: the one who is at home there goes for the newcomer. */
    private void quarrel() {
        if (bird.scare != null) { // driven off while in the air
            danger = bird.scare;
            bird.scare = null;
            fleeing = true;
            airTicks = Math.min(airTicks, 20);
            rival = null;
            nextPoint();
            set(Phase.CRUISE);
            return;
        }
        if (fleeing || ticks < calm || phase == Phase.CHASE || phase == Phase.LAND || !bird.isMale() || dusk()) return;
        for (GeneAnimalEntity m : mates(6.0D)) {
            if (!m.isMale() || m.getId() < bird.getId() || !bird.hasLineOfSight(m)) continue;
            rival = m;
            post = bird.position();
            flower = null;
            bird.callOut();
            set(Phase.CHASE);
            return;
        }
    }

    private void chase() {
        if (rival == null || !rival.isAlive() || phaseTicks > 28 || rival.distanceToSqr(bird) > 144.0D) {
            rival = null;
            calm = ticks + 200;
            point = post; // back to his flowers
            set(Phase.CRUISE);
            return;
        }
        if (phaseTicks % 10 == 1) rival.scare = bird.position();
        if (phaseTicks % 25 == 0) bird.callOut();
        steer(rival.position(), wings.top * 1.15D, Mth.clamp((rival.getY() + 0.1D - bird.getY()) * 0.25D, -0.25D, wings.climb), wings.turn * 1.3F);
        pose(true);
    }

    // ------------------------------------------------------------------ landing
    /** The best of some tries: a tree top or another height, or the ground for those that feed there. */
    private void chooseLanding() {
        if (pond != null && airTicks < airTime + 300 && (!dusk() || settled()) && pond.distToCenterSqr(bird.getX(), pond.getY(), bird.getZ()) > 400.0D && alive(Vec3.atCenterOf(pond))) { // home to its own water first
            point = new Vec3(pond.getX() + 0.5D, 0.0D, pond.getZ() + 0.5D);
            set(Phase.CRUISE);
            return;
        }
        boolean lake = wings.floats && (!dusk() || settled()), down = (!dusk() || lake) && rnd().nextFloat() < wings.ground;
        Vec3 best = null;
        double value = -1.0E9D;
        for (int i = 0; i < 100; i++) {
            double a = rnd().nextDouble() * Math.PI * 2.0D, r = 3.0D + rnd().nextDouble() * 24.0D;
            Vec3 p = new Vec3(bird.getX() + Math.cos(a) * r, bird.getY(), bird.getZ() + Math.sin(a) * r);
            if (!alive(p)) continue;
            BlockPos top = bird.level().getHeightmapPos(Heightmap.Types.MOTION_BLOCKING, BlockPos.containing(p));
            BlockState on = bird.level().getBlockState(top.below());
            boolean wet = lake && on.getFluidState().is(net.minecraft.tags.FluidTags.WATER);
            if (!wet && !on.getFluidState().isEmpty() || !wet && on.getCollisionShape(bird.level(), top.below()).isEmpty()) continue;
            if (danger != null && top.distToCenterSqr(danger) < 300.0D) continue;
            boolean tree = on.is(BlockTags.LEAVES) || on.is(BlockTags.LOGS);
            double score = down ? (tree ? -20.0D : 0.0D) + rnd().nextDouble() * 6.0D : (tree ? 7.0D : 0.0D) + Math.min(20, top.getY() - floorY) * 0.8D + rnd().nextDouble() * 5.0D;
            if (wet) score += 16.0D;
            if (top.getY() > bird.getY() + 6.0D) score -= 8.0D;
            if (score > value) {
                value = score;
                best = Vec3.atBottomCenterOf(top).add(0.0D, wet ? -0.3D : on.getCollisionShape(bird.level(), top.below()).max(net.minecraft.core.Direction.Axis.Y) - 1.0D, 0.0D);
            }
        }
        if (best == null) {
            nextPoint();
            airTime = airTicks + 60;
            set(Phase.CRUISE);
            return;
        }
        point = best;
        set(Phase.LAND);
    }

    private void land() {
        Vec3 to = point.subtract(bird.position());
        double flat = to.horizontalDistance(), above = -to.y;
        if (bird.flight() != BaseDinoEntity.FLIGHT_LAND && !(flat < 2.2D && above > -0.4D && above < 5.0D)) {
            // comes down on a slope, slower and slower; too high = keeps circling above it
            boolean high = above > 5.0D + flat;
            double slope = Mth.clamp((point.y + 0.8D + flat * 0.45D - bird.getY()) * 0.08D, -0.3D, wings.climb * 1.2D);
            steer(high && flat < wings.circle ? bird.position().add(heading(bird.getYRot() + side * 40.0F).scale(10.0D)) : point, wings.top * (flat > 12.0D ? 0.7D : 0.45D), slope, flat > 12.0D ? wings.turn : 14.0F);
            pose(vy > 0.02D || !wings.soars);
        } else {
            bird.setFlight(BaseDinoEntity.FLIGHT_LAND);                    // flare: body up, wings beating against the fall
            double v = Math.min(0.24D, flat * 0.2D);
            if (flat > 0.15D) face(Mth.approachDegrees(bird.getYRot(), yawTo(to), 14.0F));
            vy += ((above < 0.0D ? 0.12D : above > 2.0D ? -0.2D : -0.11D) - vy) * 0.3D;
            Vec3 dir = flat < 0.05D ? Vec3.ZERO : to.multiply(1.0D, 0.0D, 1.0D).normalize().scale(v);
            speed = v;
            bird.setDeltaMovement(dir.x, vy, dir.z);
        }
        if (bird.onGround()) {
            bird.setFlight(BaseDinoEntity.FLIGHT_NONE);
            if (caught) {
                caught = false;
                bird.setDeltaMovement(Vec3.ZERO);
                set(Phase.FEAST);
            }
            return;
        }
        if (wings.floats && bird.isInWater()) { // glides out on the water with its feet forward
            if (bird.level() instanceof ServerLevel level) level.sendParticles(net.minecraft.core.particles.ParticleTypes.SPLASH, bird.getX(), bird.getY() + 0.25D, bird.getZ(), 14, 0.25D, 0.02D, 0.25D, 0.1D);
            bird.playSound(SoundEvents.GENERIC_SPLASH, 0.35F, 1.5F);
            bird.setFlight(BaseDinoEntity.FLIGHT_NONE);
            return;
        }
        if (phaseTicks > 300 || bird.isInWater()) {
            if (++stuck > 6) {
                bird.setFlight(BaseDinoEntity.FLIGHT_NONE);
                return;
            }
            caught = false;
            bird.setFlight(BaseDinoEntity.FLIGHT_FLAP);
            climbing = true;
            nextPoint();
            set(Phase.CRUISE);
        }
    }
}
