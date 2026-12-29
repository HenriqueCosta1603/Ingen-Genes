package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;
import java.util.EnumSet;

/**
 * 2.0.78: the life of an octopus (LivingHabits.seabed). By day it sits in its den, a corner between blocks that it keeps; from dusk on it creeps about, steals up on fish and throws
 * itself over them. Whoever comes too close is first shown a pale, spread-out body; then it is gone, mantle first, by jets of water. A mother stays with her eggs and does not eat.
 */
public class LivingSeabedGoal extends Goal {
    private enum Mode { CREEP, STILL, DEN, STALK, POUNCE, MEAL, THREAT, JET, PAIR }

    private static final int PULSE = 18;
    protected final GeneAnimalEntity animal;
    protected final LivingHabits.Dive how;
    private Mode mode = Mode.STILL;
    private int ticks, last = 60, calmUntil, lookDen, together;
    private Vec3 aim;
    private LivingEntity other;

    public LivingSeabedGoal(GeneAnimalEntity animal, LivingHabits.Dive how) {
        this.animal = animal;
        this.how = how;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    @Override
    public boolean canUse() { return animal.isInWater() && animal.isAlive() && !animal.isPassenger(); }

    @Override
    public boolean canContinueToUse() { return canUse(); }

    @Override
    public void start() {
        animal.getNavigation().stop();
        animal.diving = true;
        turn(Mode.STILL, 40);
    }

    @Override
    public void stop() {
        animal.diving = false;
        animal.setDinoSleeping(false);
        animal.setDinoAction(DinoAnimations.ACT_NONE);
    }

    private void turn(Mode to, int time) {
        mode = to;
        ticks = 0;
        last = time;
        animal.setDinoSleeping(false);
        animal.setDinoAction(switch (to) {
            case DEN -> DinoAnimations.ACT_REST;
            case STALK -> DinoAnimations.ACT_STALK;
            case MEAL -> DinoAnimations.ACT_EAT;
            case THREAT -> DinoAnimations.ACT_DISPLAY;
            case JET -> DinoAnimations.ACT_DIVE;
            default -> DinoAnimations.ACT_NONE;
        });
    }

    protected boolean water(BlockPos p) { return animal.level().getFluidState(p).is(FluidTags.WATER); }

    protected boolean solid(BlockPos p) { return animal.level().getBlockState(p).isSolidRender(animal.level(), p) || !animal.level().getBlockState(p).getCollisionShape(animal.level(), p).isEmpty(); }

    @Override
    public void tick() {
        ticks++;
        if (!(animal.level() instanceof ServerLevel level)) return;
        long now = level.getGameTime();
        if (animal.clutch != null && now >= animal.hatchAt) {
            animal.hatch(level);
            animal.setHealth(Math.min(animal.getHealth(), 2.0F)); // the real mother dies now; this one is only worn out
            animal.fedUntil = 0L;
        }
        if (mode != Mode.JET && animal.frightened()) flee(animal.getLastHurtByMob());
        else if (mode != Mode.JET && mode != Mode.THREAT && mode != Mode.POUNCE && ticks % 5 == 0 && animal.tickCount > calmUntil) {
            LivingEntity foe = foe(3.2D);
            if (foe != null) {
                other = foe;
                turn(Mode.THREAT, 45);
                calmUntil = animal.tickCount + 200;
                animal.playSound(SoundEvents.SQUID_AMBIENT, 0.6F, 0.7F);
            }
        }
        switch (mode) {
            case CREEP -> creep(level);
            case STILL -> {
                settle();
                if (ticks > 20 && ticks % 10 == 0 && !busy() && ticks > last) next(level);
            }
            case DEN -> den(level);
            case STALK -> stalk();
            case POUNCE -> pounce(level);
            case MEAL -> {
                settle();
                if (ticks % 14 == 0) crumbs(level, food);
                if (ticks > last) {
                    animal.heal(4.0F);
                    turn(Mode.STILL, 100);
                }
            }
            case THREAT -> {
                settle();
                if (other != null) face(other.position().subtract(animal.position()), 12.0F);
                if (ticks > last || other == null || !other.isAlive()) {
                    if (other != null && other.isAlive() && animal.distanceTo(other) < 3.4F) flee(other);
                    else turn(Mode.STILL, 40);
                }
            }
            case JET -> jet(level);
            case PAIR -> pair(level);
        }
    }

    private ItemStack food = new ItemStack(Items.COD);

    /** Whoever is large enough to eat it, and too near; not somebody who feeds it, or who keeps low. */
    protected LivingEntity foe(double r) {
        return animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(r), e -> e != animal && e.isAlive() && animal.distanceTo(e) < r && threat(e)).stream().min(Comparator.comparingDouble(animal::distanceToSqr)).orElse(null);
    }

    private boolean threat(LivingEntity e) {
        if (e instanceof Player p) return !p.isCreative() && !p.isSpectator() && !p.isShiftKeyDown() && animal.level().getGameTime() >= animal.trustUntil && !animal.isFood(p.getMainHandItem()) && !animal.isFood(p.getOffhandItem());
        return e instanceof Monster || e instanceof BaseDinoEntity d && d.temperament().hunts() || e instanceof net.minecraft.world.entity.animal.Dolphin;
    }

    /** Love and food go before everything else. */
    private boolean busy() {
        if (animal.clutch != null) return false;
        if (animal.isInLove()) {
            for (GeneAnimalEntity g : animal.level().getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(12.0D), g -> g != animal && animal.canMate(g))) {
                other = g;
                together = 0;
                turn(Mode.PAIR, 400);
                return true;
            }
        }
        for (ItemEntity i : animal.level().getEntitiesOfClass(ItemEntity.class, animal.getBoundingBox().inflate(7.0D, 3.0D, 7.0D), i -> i.isInWater() && animal.isFood(i.getItem()))) {
            if (animal.distanceTo(i) < 1.2F) {
                food = i.getItem().copyWithCount(1);
                i.getItem().shrink(1);
                if (i.getItem().isEmpty()) i.discard();
                animal.fedUntil = animal.level().getGameTime() + 6000L;
                turn(Mode.MEAL, 80);
            } else {
                aim = i.position();
                if (mode != Mode.CREEP) turn(Mode.CREEP, 160);
            }
            return true;
        }
        Player p = animal.level().getNearestPlayer(animal, 8.0D);
        if (p != null && !p.isSpectator() && p.isInWater() && (animal.isFood(p.getMainHandItem()) || animal.isFood(p.getOffhandItem()))) {
            if (animal.distanceTo(p) < 1.8F) {
                if (mode != Mode.STILL) turn(Mode.STILL, 20);
                face(p.position().subtract(animal.position()), 12.0F);
            } else {
                aim = p.position();
                if (mode != Mode.CREEP) turn(Mode.CREEP, 160);
            }
            return true;
        }
        if (!animal.isBaby() && how.prey != null && animal.level().getGameTime() >= animal.fedUntil) {
            LivingEntity fish = animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(9.0D, 5.0D, 9.0D), e -> e.isInWater() && !e.hasCustomName() && how.prey.test(e) && animal.hasLineOfSight(e)).stream()
                    .min(Comparator.comparingDouble(animal::distanceToSqr)).orElse(null);
            if (fish != null) {
                other = fish;
                turn(Mode.STALK, 260);
                return true;
            }
        }
        return false;
    }

    /** What now: by day home, by night a little farther. */
    private void next(ServerLevel level) {
        boolean home = level.isDay() || animal.clutch != null;
        if (home) {
            if (animal.home != null && (animal.home.distSqr(animal.blockPosition()) > 1600.0D || !nook(animal.home))) animal.home = null;
            if (animal.home == null && --lookDen <= 0) {
                lookDen = 6;
                animal.home = findDen();
            }
            if (animal.home != null) {
                aim = Vec3.atBottomCenterOf(animal.home);
                if (animal.position().distanceToSqr(aim) < 0.5D) turn(Mode.DEN, animal.clutch != null ? 200 : 900 + animal.getRandom().nextInt(900));
                else turn(Mode.CREEP, 300);
                return;
            }
        }
        if (animal.clutch != null || home && animal.getRandom().nextInt(3) != 0) {
            turn(Mode.STILL, 200 + animal.getRandom().nextInt(300));
            return;
        }
        if (mode == Mode.STILL && animal.getRandom().nextInt(4) == 0) {
            turn(Mode.STILL, 80);
            animal.setDinoAction(animal.getRandom().nextBoolean() ? DinoAnimations.ACT_SNIFF : DinoAnimations.ACT_ALERT);
            return;
        }
        Vec3 here = animal.position();
        for (int i = 0; i < 16; i++) {
            double a = animal.getRandom().nextDouble() * Math.PI * 2.0D, r = 3.0D + animal.getRandom().nextDouble() * 6.0D;
            BlockPos p = bottom(BlockPos.containing(here.x + Math.cos(a) * r, here.y + 1.2D, here.z + Math.sin(a) * r));
            if (p == null) continue;
            aim = Vec3.atBottomCenterOf(p);
            turn(Mode.CREEP, 260);
            return;
        }
        turn(Mode.STILL, 100);
    }

    /** The lowest water block at this place, not much deeper; null if there is none. */
    protected BlockPos bottom(BlockPos p) {
        if (!water(p)) p = p.above();
        if (!water(p)) return null;
        for (int i = 0; i < 6 && water(p.below()); i++) p = p.below();
        return water(p.below()) ? null : p;
    }

    /** Ground below, walls or a roof on two sides at least: nobody comes at it from behind. */
    protected boolean nook(BlockPos p) {
        if (!water(p) || !solid(p.below())) return false;
        int n = solid(p.above()) ? 1 : 0, open = 0;
        for (Direction d : Direction.Plane.HORIZONTAL) {
            if (solid(p.relative(d))) n++;
            else if (water(p.relative(d))) open++;
        }
        return n >= 2 && open > 0;
    }

    protected BlockPos findDen() {
        BlockPos best = null;
        BlockPos at = animal.blockPosition();
        for (BlockPos p : BlockPos.betweenClosed(at.offset(-9, -3, -9), at.offset(9, 3, 9))) {
            if (nook(p) && (best == null || p.distSqr(at) < best.distSqr(at))) best = p.immutable();
        }
        return best;
    }

    /** Down on the ground, and still. */
    protected void settle() {
        Vec3 v = animal.getDeltaMovement();
        animal.setDeltaMovement(v.x * 0.7D, animal.onGround() ? -0.02D : Math.max(-0.07D, v.y - 0.02D), v.z * 0.7D);
    }

    private void den(ServerLevel level) {
        settle();
        if (animal.home != null) { // pulls itself right into the corner
            Vec3 c = Vec3.atBottomCenterOf(animal.home).subtract(animal.position());
            if (c.horizontalDistanceSqr() > 0.01D) animal.setDeltaMovement(animal.getDeltaMovement().add(c.x * 0.02D, 0.0D, c.z * 0.02D));
            if (ticks == 1) for (Direction d : Direction.Plane.HORIZONTAL) if (water(animal.home.relative(d))) animal.setYRot(d.toYRot());
            animal.yBodyRot = Mth.approachDegrees(animal.yBodyRot, animal.getYRot(), 6.0F);
        }
        if (animal.clutch == null) {
            int t = ticks % 1000;
            if (t == 300) animal.setDinoSleeping(true);
            else if (t == 800) animal.setDinoSleeping(false);
            if (ticks % 40 == 0 && (animal.isInLove() || !level.isDay()) || !animal.isDinoSleeping() && ticks % 20 == 0 && animal.level().getGameTime() >= animal.fedUntil && busy()) {
                if (mode == Mode.DEN) turn(Mode.STILL, 20);
                return;
            }
        } else if (ticks % 30 == 0) level.sendParticles(ParticleTypes.BUBBLE, animal.getX(), animal.getY() + 0.3D, animal.getZ(), 3, 0.15D, 0.05D, 0.15D, 0.01D); // blows fresh water over her eggs
        if (ticks > last) turn(Mode.STILL, 20);
    }

    /** Over the ground towards a place, up and down whatever is in the way. */
    protected void walk(Vec3 to, double speed) {
        Vec3 way = to.subtract(animal.position()), flat = way.multiply(1.0D, 0.0D, 1.0D), v = animal.getDeltaMovement();
        double near = flat.length();
        if (near > 0.05D) face(flat, 7.0F);
        Vec3 go = (near < 1.0D && near > 0.02D ? flat.normalize() : Vec3.directionFromRotation(0.0F, animal.yBodyRot)).scale(speed * (animal.isBaby() ? 0.5D : 1.0D) * Math.min(1.0D, near * 4.0D));
        double y = animal.horizontalCollision ? 0.09D : animal.onGround() ? -0.03D : Math.max(-0.08D, v.y - 0.02D);
        animal.setDeltaMovement(Mth.lerp(0.25D, v.x, go.x), y, Mth.lerp(0.25D, v.z, go.z));
    }

    private void creep(ServerLevel level) {
        if (ticks % 10 == 0 && busy() && mode != Mode.CREEP) return;
        if (aim == null || ticks > last || animal.position().subtract(aim).horizontalDistanceSqr() < 0.12D && Math.abs(animal.getY() - aim.y) < 0.8D) {
            turn(Mode.STILL, animal.home != null && aim != null && aim.distanceToSqr(Vec3.atBottomCenterOf(animal.home)) < 0.1D ? 5 : 80 + animal.getRandom().nextInt(200));
            return;
        }
        walk(aim, how.cruise);
    }

    private void stalk() {
        if (other == null || !other.isAlive() || !other.isInWater() || ticks > last || animal.distanceToSqr(other) > 170.0D) {
            animal.fedUntil = Math.max(animal.fedUntil, animal.level().getGameTime() + 400L); // it got away
            turn(Mode.STILL, 60);
            return;
        }
        if (animal.distanceTo(other) < 3.0F) {
            turn(Mode.POUNCE, 24);
            animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
            return;
        }
        walk(other.position(), how.cruise * 0.9D);
    }

    /** Three ticks to gather itself, then all eight arms at once. */
    private void pounce(ServerLevel level) {
        if (other != null && other.isAlive() && ticks <= 10) {
            Vec3 way = other.position().add(0.0D, other.getBbHeight() * 0.5D - 0.1D, 0.0D).subtract(animal.position());
            face(way, 40.0F);
            if (ticks > 3) animal.setDeltaMovement(way.normalize().scale(Math.min(how.burst, way.length() * 0.5D)));
            if (ticks > 5 && way.length() < 0.9D) {
                food = new ItemStack(other instanceof net.minecraft.world.entity.animal.Salmon ? Items.SALMON : Items.COD);
                other.discard();
                other = null;
                crumbs(level, food);
                animal.playSound(SoundEvents.GENERIC_EAT, 0.5F, 0.8F);
                animal.fedUntil = level.getGameTime() + 6000L + animal.getRandom().nextInt(4000);
            }
        } else settle();
        if (ticks > last) {
            if (other == null) turn(Mode.MEAL, 100);
            else turn(Mode.STALK, 100);
        }
    }

    protected void crumbs(ServerLevel level, ItemStack of) {
        level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, of), animal.getX(), animal.getY() + 0.12D, animal.getZ(), 5, 0.15D, 0.05D, 0.15D, 0.02D);
    }

    // ---- away
    private void flee(LivingEntity from) {
        Vec3 here = animal.position(), away = from == null ? Vec3.directionFromRotation(0.0F, animal.yBodyRot).reverse() : here.subtract(from.position()).multiply(1.0D, 0.0D, 1.0D).normalize();
        aim = null;
        double far = 0.0D;
        for (int i = 0; i < 24; i++) {
            Vec3 way = away.yRot((animal.getRandom().nextFloat() - 0.5F) * (i < 12 ? 1.8F : 5.0F)).scale(7.0D + animal.getRandom().nextDouble() * 6.0D).add(0.0D, animal.getRandom().nextDouble() * 3.0D, 0.0D);
            Vec3 p = here.add(0.0D, 0.4D, 0.0D).add(way);
            HitResult hit = animal.level().clip(new ClipContext(here.add(0.0D, 0.4D, 0.0D), p, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, animal));
            if (hit.getType() != HitResult.Type.MISS) p = hit.getLocation().subtract(way.normalize().scale(0.8D));
            while (p.y > here.y + 0.3D && !water(BlockPos.containing(p))) p = p.add(0.0D, -0.5D, 0.0D);
            double d = p.distanceToSqr(here);
            if (water(BlockPos.containing(p)) && d > far) {
                far = d;
                aim = p;
            }
        }
        if (aim == null) aim = here.add(away.scale(3.0D));
        turn(Mode.JET, 40 + (int) Math.min(60.0D, Math.sqrt(far) * 5.0D));
        calmUntil = animal.tickCount + last + 60;
    }

    /** One thrust a clip, mantle first; between them it glides. */
    private void jet(ServerLevel level) {
        Vec3 way = aim.subtract(animal.position()), v = animal.getDeltaMovement();
        if (ticks % PULSE == 1) {
            v = v.scale(0.4D).add(way.normalize().scale(how.burst));
            animal.playSound(SoundEvents.SQUID_SQUIRT, 0.25F, 1.5F);
            level.sendParticles(ParticleTypes.BUBBLE, animal.getX(), animal.getY() + 0.2D, animal.getZ(), 12, 0.15D, 0.1D, 0.15D, 0.05D);
        } else v = v.scale(0.93D);
        double top = animal.getY() + animal.getBbHeight() + 0.2D;
        if (v.y > 0.0D && !water(BlockPos.containing(animal.getX(), top, animal.getZ()))) v = new Vec3(v.x, -0.02D, v.z);
        animal.setDeltaMovement(v);
        face(v, 25.0F);
        if (ticks > last || way.lengthSqr() < 1.0D || animal.horizontalCollision && ticks > 10) {
            animal.setYRot(animal.getYRot() + 180.0F); // the clip had it backwards: now it looks where it came from
            animal.yBodyRot = animal.yHeadRot = animal.getYRot();
            turn(Mode.STILL, 200);
        }
    }

    private void pair(ServerLevel level) {
        if (!(other instanceof GeneAnimalEntity g) || !g.isAlive() || !animal.isInLove() || !g.isInLove() || ticks > last) {
            turn(Mode.STILL, 60);
            return;
        }
        if (animal.distanceTo(g) > 1.1F) walk(g.position(), how.cruise);
        else {
            settle();
            face(g.position().subtract(animal.position()), 10.0F);
            if (animal.isMale() && ++together > 60) animal.spawnChildFromBreeding(level, g);
        }
    }

    protected void face(Vec3 way, float turn) {
        if (way.horizontalDistanceSqr() < 1.0E-4D) return;
        float yaw = (float) (Mth.atan2(way.z, way.x) * Mth.RAD_TO_DEG) - 90.0F;
        animal.setYRot(Mth.approachDegrees(animal.getYRot(), yaw, turn));
        animal.yBodyRot = animal.yHeadRot = animal.getYRot();
    }
}
