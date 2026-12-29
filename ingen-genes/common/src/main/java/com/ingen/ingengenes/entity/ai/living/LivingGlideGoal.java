package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;
import java.util.List;

/**
 * 2.0.77: the life of a gliding possum (LivingHabits.glides = blocks it gets ahead for every block it loses). Up a trunk, a while at the sap, then a leap into the dark: it glides to
 * the next trunk, swings its feet forward just before it and holds on. In danger it barks and is up the nearest tree at once; a hand with something sweet brings it down in a glide.
 */
public class LivingGlideGoal extends Goal {
    private enum Step { WALK, UP, CLING, DOWN, LEAP, AIR, DONE }

    private static final double CLIMB = 0.05D, SPEED = 0.42D;
    private static final int FAR = 26;
    private final GeneAnimalEntity animal;
    private final LivingHabits habits;
    private int wait = 60;
    /** When it may look for a tree again in its fear (tickCount). */
    private int hasty;
    private Step step = Step.DONE;
    private int time, stay, tries;
    private boolean fleeing;
    /** The free block at the foot of the trunk and the way from there to the wood; how high it goes. */
    private Hold hold;
    private double height;
    /** Where the glide ends: a trunk, or the ground. */
    private Hold next;
    private Vec3 goal = Vec3.ZERO;
    private double speed;

    /** One side of a trunk: lowest free block beside it, direction of the wood, height of the wood there. */
    private record Hold(BlockPos foot, Direction side, double top) {}

    public LivingGlideGoal(GeneAnimalEntity animal, LivingHabits habits) {
        this.animal = animal;
        this.habits = habits;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private RandomSource rnd() { return animal.getRandom(); }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    // ------------------------------------------------------------------ when
    private boolean free() {
        return !animal.isLeashed() && !animal.isPassenger() && !animal.isInWater();
    }

    private boolean day() {
        long t = animal.level().getDayTime() % 24000L;
        return t > 500L && t < 11500L;
    }

    /** What puts it to flight: a wound, the bark of another, a hunter or a player who comes too near. */
    private Vec3 threat() {
        if (animal.hurtTime > 0) return animal.getLastHurtByMob() != null ? animal.getLastHurtByMob().position() : animal.position();
        if (animal.scare != null) return animal.scare;
        Player p = animal.level().getNearestPlayer(animal.getX(), animal.getY(), animal.getZ(), 3.5D, EntitySelector.NO_CREATIVE_OR_SPECTATOR);
        if (p != null && !p.isShiftKeyDown() && !sweet(p) && animal.level().getGameTime() >= animal.trustUntil) return p.position();
        if ((animal.tickCount + animal.getId()) % 10 > 1) return null;
        for (LivingEntity e : animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(9.0D, 5.0D, 9.0D), this::hunter)) if (animal.hasLineOfSight(e)) return e.position();
        return null;
    }

    private boolean hunter(LivingEntity e) {
        if (!e.isAlive()) return false;
        if (e instanceof net.minecraft.world.entity.animal.Cat || e instanceof net.minecraft.world.entity.animal.Ocelot || e instanceof net.minecraft.world.entity.animal.Fox) return true;
        if (e instanceof GeneAnimalEntity g) return g.kind() == com.ingen.ingengenes.lab.GeneAnimal.OWL;
        return e instanceof BaseDinoEntity d && d.temperament().hunts() && !d.isDinoSleeping() && d.getBbWidth() < 1.6F;
    }

    private boolean sweet(Player p) {
        return animal.isFood(p.getMainHandItem()) || animal.isFood(p.getOffhandItem());
    }

    private Player host(double r) {
        Player p = animal.level().getNearestPlayer(animal.getX(), animal.getY(), animal.getZ(), r, EntitySelector.NO_SPECTATORS);
        return p != null && sweet(p) ? p : null;
    }

    @Override
    public boolean canUse() {
        if (wait > 0) wait--;
        if (!free()) return false;
        if (!animal.onGround() && animal.fallDistance > 0.8F && animal.dinoAction() != DinoAnimations.ACT_CLAMBER) { // nothing under its feet: spreads its skin
            hold = null;
            fleeing = false;
            return true;
        }
        if (!animal.onGround()) return false;
        Vec3 danger = threat();
        animal.scare = null;
        if (danger != null) {
            if (animal.dinoAction() != DinoAnimations.ACT_NONE) animal.setDinoAction(DinoAnimations.ACT_NONE);
            animal.setDinoSleeping(false);
            bark(danger);
            fleeing = true;
            if (animal.tickCount < hasty) return false;
            hasty = animal.tickCount + 20;
            return find(16);
        }
        if (wait > 0 || day() || animal.isDinoSleeping() || animal.isInLove() || animal.dinoAction() != DinoAnimations.ACT_NONE || host(12.0D) != null) return false;
        wait = 60;
        fleeing = false;
        return find(12);
    }

    /** One barks, the whole family is up. */
    private void bark(Vec3 danger) {
        if (animal.level().getGameTime() < animal.barkAgain) return;
        animal.barkAgain = animal.level().getGameTime() + 160L;
        animal.callOut();
        for (GeneAnimalEntity m : family(16.0D)) {
            m.barkAgain = animal.level().getGameTime() + 160L;
            if (m.scare == null) m.scare = danger;
        }
    }

    private List<GeneAnimalEntity> family(double r) {
        return animal.level().getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(r), o -> o != animal && o.kind() == animal.kind() && o.isAlive());
    }

    // ------------------------------------------------------------------ the trees around it
    private boolean log(BlockPos p) { return animal.level().getBlockState(p).is(BlockTags.LOGS); }

    private boolean open(BlockPos p) {
        return animal.level().isLoaded(p) && animal.level().getBlockState(p).getCollisionShape(animal.level(), p).isEmpty() && animal.level().getFluidState(p).isEmpty();
    }

    private double length() { return habits.climbLength * animal.getScale() * animal.getAgeScale(); }

    /** This side of the trunk from its lowest free block to where the wood or the free air ends; null = nothing to hold on to. */
    private Hold side(BlockPos wood, Direction d) {
        BlockPos f = wood.relative(d);
        if (!log(wood) || !open(f)) return null;
        while (log(f.relative(d.getOpposite()).below()) && open(f.below())) f = f.below();
        int high = 0;
        while (high < 24 && log(f.above(high).relative(d.getOpposite())) && open(f.above(high))) high++;
        return high < 2 ? null : new Hold(f, d.getOpposite(), f.getY() + high - length() - 0.1D);
    }

    /** The nearest trunk it can walk to. */
    private boolean find(int range) {
        BlockPos at = animal.blockPosition();
        hold = null;
        for (int dx = -range; dx <= range; dx++) for (int dz = -range; dz <= range; dz++) for (int dy = -1; dy <= 1; dy++) {
            BlockPos p = at.offset(dx, dy, dz);
            if (hold != null && p.distSqr(at) > hold.foot.distSqr(at) + 9.0D || !animal.level().isLoaded(p) || !log(p)) continue;
            for (Direction d : Direction.Plane.HORIZONTAL) {
                Hold h = side(p, d);
                if (h == null || open(h.foot.below()) || h.top - h.foot.getY() < 1.2D || hold != null && h.foot.distSqr(at) >= hold.foot.distSqr(at)) continue;
                hold = h;
            }
        }
        return hold != null;
    }

    /** Where its middle is while it holds on. */
    private Vec3 at(Hold h, double y) {
        double off = 0.5D - animal.getBbWidth() * 0.5D - 0.005D;
        return new Vec3(h.foot.getX() + 0.5D + h.side.getStepX() * off, y, h.foot.getZ() + 0.5D + h.side.getStepZ() * off);
    }

    private Vec3 off(Hold h) { return new Vec3(-h.side.getStepX(), 0.0D, -h.side.getStepZ()); }

    /** Nothing between here and there for something with its skin spread. */
    private boolean clear(Vec3 from, Vec3 to) {
        Vec3 side = to.subtract(from).multiply(1.0D, 0.0D, 1.0D).normalize().yRot(Mth.HALF_PI).scale(0.35D);
        for (int i = -1; i <= 1; i++) {
            Vec3 o = side.scale(i).add(0.0D, 0.15D, 0.0D);
            if (animal.level().clip(new ClipContext(from.add(o), to.add(o), ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, animal)).getType() != HitResult.Type.MISS) return false;
        }
        return true;
    }

    /** From here to a trunk within its reach, rather a far one and one where its family is; or down to the ground if nothing else. */
    private boolean plan() {
        Vec3 from = animal.position().add(hold == null ? Vec3.ZERO : off(hold).scale(0.6D));
        next = null;
        Player p = fleeing ? null : host(20.0D);
        if (p != null) {
            Vec3 to = p.position().add(from.subtract(p.position()).multiply(1.0D, 0.0D, 1.0D).normalize().scale(1.2D));
            if (from.y - p.getY() > 1.5D && clear(from, to.add(0.0D, 0.3D, 0.0D))) {
                goal = to;
                return true;
            }
        }
        double best = -1.0D;
        List<GeneAnimalEntity> family = family(30.0D);
        for (int dx = -FAR; dx <= FAR; dx++) for (int dz = -FAR; dz <= FAR; dz++) {
            double r = Math.sqrt(dx * dx + dz * dz);
            if (r < 5.0D || r > FAR) continue;
            double y = from.y - r / habits.glides + 0.4D;
            BlockPos w = BlockPos.containing(from.x + dx, y, from.z + dz);
            if (!animal.level().isLoaded(w) || !log(w)) continue;
            Vec3 back = from.subtract(Vec3.atCenterOf(w));
            Direction d = Direction.getNearest(back.x, 0.0D, back.z);
            Hold h = side(w, d);
            if (h == null || h.top < h.foot.getY() + 0.6D) continue;
            Vec3 to = at(h, Mth.clamp(y, h.foot.getY() + 0.5D, Math.max(h.foot.getY() + 0.5D, h.top)));
            double v = r * 0.5D + rnd().nextDouble() * 6.0D;
            for (GeneAnimalEntity m : family) if (m.distanceToSqr(to) < 9.0D) v += 5.0D;
            if (v <= best || !clear(from, to.add(off(h).scale(0.4D)))) continue;
            best = v;
            next = h;
            goal = to;
        }
        return next != null;
    }

    /** Down in front of it, as far as it gets. */
    private void drift() {
        next = null;
        Vec3 from = animal.position(), best = from;
        for (int i = 0; i < 12; i++) {
            Vec3 dir = hold != null ? off(hold).yRot((rnd().nextFloat() - 0.5F) * 2.6F) : Vec3.directionFromRotation(0.0F, animal.getYRot() + (i == 0 ? 0.0F : rnd().nextInt(360)));
            double fall = from.y - animal.level().getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Mth.floor(from.x + dir.x * 4.0D), Mth.floor(from.z + dir.z * 4.0D));
            Vec3 to = from.add(dir.scale(Mth.clamp(fall * habits.glides, 2.0D, 24.0D))).subtract(0.0D, Math.max(0.0D, fall - 0.3D), 0.0D);
            best = to;
            if (clear(from.add(dir.scale(0.6D)), to)) break;
        }
        goal = best;
    }

    // ------------------------------------------------------------------ what it does
    @Override
    public void start() {
        time = tries = 0;
        speed = 0.0D;
        if (hold == null) { // it is falling
            if (!plan() || !(goal.y < animal.getY() - 0.5D)) drift();
            step = Step.AIR;
            animal.setFlight(BaseDinoEntity.FLIGHT_GLIDE);
            return;
        }
        step = Step.WALK;
        approach();
    }

    /** The way to the trunk; a few tries, as the first is not always found from a run or a doze. */
    private void approach() {
        Path path = animal.getNavigation().createPath(hold.foot, 0);
        if (path != null && path.canReach()) animal.getNavigation().moveTo(path, fleeing ? habits.flee : habits.pace * 1.4D);
        else if (++tries > 4) step = Step.DONE;
    }

    @Override
    public boolean canContinueToUse() {
        return step != Step.DONE && free() && animal.isAlive();
    }

    private void go(Step s, int action) {
        step = s;
        time = 0;
        animal.setDinoAction(action);
    }

    private void grab(Hold h, double y) {
        tries = 0;
        hold = h;
        height = y;
        animal.setNoGravity(true);
        stay = fleeing ? 200 + rnd().nextInt(200) : 80 + rnd().nextInt(260);
    }

    @Override
    public void tick() {
        time++;
        animal.resetFallDistance();
        switch (step) {
            case WALK -> walk();
            case UP, CLING, DOWN -> climb();
            case LEAP -> leap();
            case AIR -> air();
            default -> { }
        }
    }

    private void walk() {
        Vec3 h = at(hold, hold.foot.getY());
        Direction side = hold.side;
        double dx = h.x - animal.getX(), dz = h.z - animal.getZ(), d = Math.sqrt(dx * dx + dz * dz);
        double pace = fleeing ? habits.flee : habits.pace * 1.4D;
        if (time > 500) step = Step.DONE;
        else if (d < 0.2D) { // straight up from the run
            animal.getNavigation().stop();
            animal.turnTo(side.toYRot(), 40.0F);
            if (Math.abs(Mth.wrapDegrees(side.toYRot() - animal.getYRot())) < 5.0F) {
                grab(hold, animal.getY());
                go(Step.UP, DinoAnimations.ACT_CLAMBER);
            }
        } else if (animal.getNavigation().isDone()) {
            boolean before = Math.abs(side.getStepX() != 0 ? dz : dx) < 0.12D;
            if (d > 1.5D) {
                if (time % 5 == 0) approach();
                if (time % 40 == 0 && ++tries > 4) step = Step.DONE;
            }
            else if (before) animal.getMoveControl().setWantedPosition(h.x, h.y, h.z, pace);
            else animal.getMoveControl().setWantedPosition(hold.foot.getX() + 0.5D - side.getStepX() * 0.2D, h.y, hold.foot.getZ() + 0.5D - side.getStepZ() * 0.2D, pace);
        }
    }

    private void climb() {
        if (!log(BlockPos.containing(at(hold, height + 0.1D)).relative(hold.side))) { // somebody has felled the tree
            animal.setNoGravity(false);
            animal.setDinoAction(DinoAnimations.ACT_NONE);
            drift();
            step = Step.AIR;
            animal.setFlight(BaseDinoEntity.FLIGHT_GLIDE);
            return;
        }
        if (step != Step.DOWN && animal.hurtTime == 9) { // hit on the trunk: away
            fleeing = true;
            time = stay;
            if (step == Step.UP) step = Step.CLING;
        }
        double pace = CLIMB * (fleeing ? 1.8D : 1.0D);
        if (step == Step.UP && (height += pace) >= hold.top) {
            height = Math.max(hold.foot.getY(), hold.top);
            go(Step.CLING, DinoAnimations.ACT_CLING);
        } else if (step == Step.CLING) cling();
        else if (step == Step.DOWN && (height -= CLIMB) <= hold.foot.getY()) {
            height = hold.foot.getY();
            step = Step.DONE;
        }
        Vec3 h = at(hold, height);
        animal.setDeltaMovement(Vec3.ZERO);
        animal.setPos(h.x, h.y, h.z);
        animal.turnTo(hold.side.toYRot(), 40.0F);
        animal.setYHeadRot(animal.getYRot());
    }

    /** Licks the sap that runs from the bark, until it is time to move on. */
    private void cling() {
        if (height < hold.top - 0.4D && time > 20 + stay / 6) { // landed low: up again first
            go(Step.UP, DinoAnimations.ACT_CLAMBER);
            return;
        }
        if (time % 40 == 20 && !fleeing && rnd().nextInt(3) == 0) {
            animal.playSound(SoundEvents.HONEY_DRINK, 0.15F, 1.8F);
            animal.heal(0.5F);
        }
        if (animal.scare != null) {
            animal.scare = null;
            fleeing = true;
        }
        if (animal.follow > 0 && --animal.follow == 0) time = Math.max(time, stay);
        boolean called = !fleeing && time % 20 == 0 && host(20.0D) != null;
        if (time < stay && !called) return;
        if (height - hold.foot.getY() > 1.5D && plan()) {
            step = Step.LEAP;
            time = 0;
            return;
        }
        if (called || fleeing && ++tries < 4) {
            time = Math.min(time, stay - 40);
            return;
        }
        if (day() || rnd().nextBoolean() || open(hold.foot.below())) { // no other tree in reach
            drift();
            step = Step.LEAP;
            time = 0;
        } else go(Step.DOWN, DinoAnimations.ACT_CLAMBER);
    }

    /** Turns about and springs off. */
    private void leap() {
        Vec3 out = goal.subtract(animal.position()).multiply(1.0D, 0.0D, 1.0D).normalize(), away = off(hold);
        if (time == 1) {
            animal.setDinoAction(DinoAnimations.ACT_NONE);
            animal.setFlight(BaseDinoEntity.FLIGHT_TAKEOFF);
            animal.playSound(SoundEvents.AZALEA_LEAVES_STEP, 0.5F, 1.4F);
        }
        float yaw = (float) Math.toDegrees(Math.atan2(-out.x, out.z));
        turn(yaw, 60.0F);
        double k = Math.min(1.0D, time / 6.0D);
        speed = SPEED * (0.4D + 0.6D * k);
        Vec3 dir = away.scale(1.0D - k).add(out.scale(k)).normalize();
        animal.setDeltaMovement(dir.x * speed, 0.10D - 0.03D * time, dir.z * speed);
        if (time < 7) return;
        animal.setNoGravity(false);
        hold = null;
        step = Step.AIR;
        time = 0;
        animal.setFlight(BaseDinoEntity.FLIGHT_GLIDE);
        // the others see it go
        if (!fleeing && next != null) for (GeneAnimalEntity m : family(12.0D)) if (rnd().nextInt(3) != 0) m.follow = 20 + rnd().nextInt(60);
    }

    private void turn(float yaw, float by) {
        float y = Mth.approachDegrees(animal.getYRot(), yaw, by);
        animal.setYRot(y);
        animal.yBodyRot = y;
        animal.setYHeadRot(y);
    }

    /** Falls first, then the skin bears it; a last swing upwards takes the speed away before the bark. */
    private void air() {
        Vec3 to = goal.subtract(animal.position());
        double flat = to.horizontalDistance();
        if (next != null && (flat < 0.45D || animal.horizontalCollision && flat < 1.2D)) {
            if (log(BlockPos.containing(at(next, animal.getY() + 0.1D)).relative(next.side))) {
                Hold h = next;
                next = null;
                animal.setFlight(BaseDinoEntity.FLIGHT_NONE);
                animal.playSound(SoundEvents.WOOD_STEP, 0.5F, 1.5F);
                grab(h, Mth.clamp(animal.getY(), h.foot.getY(), Math.max(h.foot.getY(), h.top)));
                go(Step.CLING, DinoAnimations.ACT_CLING);
                return;
            }
        }
        if (animal.onGround() || animal.isInWater() || time > 240) {
            step = Step.DONE;
            return;
        }
        if (animal.horizontalCollision && time > 3) { // a branch: goes down beside it
            next = null;
            speed = 0.1D;
            goal = animal.position().add(Vec3.directionFromRotation(0.0F, animal.getYRot() + 150.0F).scale(4.0D)).subtract(0.0D, 6.0D, 0.0D);
        }
        boolean trunk = next != null;
        speed += ((trunk && flat < 1.6D ? 0.24D : SPEED) - speed) * 0.15D;
        if (flat > 0.3D) turn((float) Math.toDegrees(Math.atan2(-to.x, to.z)), trunk ? 14.0F : 8.0F);
        double ticks = Math.max(1.0D, flat / Math.max(0.1D, speed)), dip = trunk ? Math.min(1.1D, flat * 0.18D) : 0.0D; // aims below the mark and swings up to it
        double want = Mth.clamp((to.y - dip) / ticks, -0.42D, trunk && flat < 2.5D ? 0.14D : -0.05D);
        if (!trunk && flat < 1.0D) want = -0.22D;
        double vy = Mth.lerp(0.25D, animal.getDeltaMovement().y, want);
        Vec3 dir = Vec3.directionFromRotation(0.0F, animal.getYRot());
        animal.setDeltaMovement(dir.x * speed, vy, dir.z * speed);
        animal.setFlight(trunk && flat < 1.7D ? BaseDinoEntity.FLIGHT_LAND : BaseDinoEntity.FLIGHT_GLIDE);
        if (time % 14 == 0) animal.playSound(SoundEvents.PHANTOM_FLAP, 0.06F, 1.9F);
    }

    @Override
    public void stop() {
        boolean rushed = fleeing;
        step = Step.DONE;
        if (rushed) hasty = animal.tickCount + 60;
        wait = 200 + rnd().nextInt(500);
        fleeing = false;
        hold = next = null;
        animal.setNoGravity(false);
        animal.setFlight(BaseDinoEntity.FLIGHT_NONE);
        int a = animal.dinoAction();
        if (a == DinoAnimations.ACT_CLING || a == DinoAnimations.ACT_CLAMBER) animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.setDeltaMovement(animal.getDeltaMovement().scale(0.3D));
        animal.resetFallDistance();
        animal.getNavigation().stop();
    }
}
