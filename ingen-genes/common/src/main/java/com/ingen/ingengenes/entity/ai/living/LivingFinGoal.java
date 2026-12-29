package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.animal.Salmon;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;
import java.util.EnumSet;

/**
 * 2.0.78: the whole life of a fish (GeneAnimal.aquatic without LivingHabits.Dive.seabed). It always goes where its nose points and turns only so many degrees a tick (Dive.yaw), keeps off walls,
 * bottom and surface, hunts, flees, comes to food, finds a partner, keeps to its school. Large hunters (Dive.blood) smell a wounded animal from afar, come from below and break through the surface.
 * On land it beats about until it falls back into the water.
 */
public class LivingFinGoal extends Goal {
    private enum Mode { CRUISE, PAUSE, HUNT, STRIKE, MEAL, THREAT, LEAVE, FLEE, FOOD, PAIR, LIMP }

    private final GeneAnimalEntity animal;
    private final LivingHabits.Dive how;
    private Mode mode = Mode.CRUISE;
    private int ticks, last = 100, together, threatAgain, blocked, veer;
    private double pace;
    private boolean airborne;
    private Vec3 aim;
    private LivingEntity other;
    private ItemStack food = new ItemStack(Items.COD);

    public LivingFinGoal(GeneAnimalEntity animal, LivingHabits.Dive how) {
        this.animal = animal;
        this.how = how;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    @Override
    public boolean canUse() { return animal.isAlive() && !animal.isPassenger(); }

    @Override
    public boolean canContinueToUse() { return canUse(); }

    @Override
    public void start() { turn(Mode.CRUISE, 0); }

    @Override
    public void stop() {
        animal.diving = false;
        animal.setDinoAction(DinoAnimations.ACT_NONE);
    }

    private void turn(Mode to, int time) {
        mode = to;
        ticks = 0;
        last = time;
        animal.setDinoAction(switch (to) {
            case STRIKE, FLEE -> DinoAnimations.ACT_RUSH;
            case MEAL -> DinoAnimations.ACT_EAT;
            case THREAT -> DinoAnimations.ACT_DISPLAY;
            case LIMP -> DinoAnimations.ACT_TONIC;
            case PAUSE -> DinoAnimations.ACT_NONE;
            default -> DinoAnimations.ACT_DIVE;
        });
    }

    private boolean water(BlockPos p) { return animal.level().getFluidState(p).is(FluidTags.WATER); }

    private Vec3 middle() { return animal.position().add(0.0D, animal.getBbHeight() * 0.5D, 0.0D); }

    private Vec3 ahead() { return Vec3.directionFromRotation(0.0F, animal.getYRot()); }

    /** Where its mouth is. */
    private Vec3 mouth() { return middle().add(ahead().scale(animal.getBbWidth() * how.nose)); }

    @Override
    public void tick() {
        ticks++;
        if (!(animal.level() instanceof ServerLevel level)) return;
        if (airborne) {
            fall(level);
            return;
        }
        if (!animal.isInWater()) {
            strand();
            return;
        }
        animal.diving = true;
        if (animal.dinoAction() == DinoAnimations.ACT_FLOP) turn(Mode.CRUISE, 0);
        if (animal.limp()) {
            if (mode != Mode.LIMP) turn(Mode.LIMP, 0);
        } else if (mode == Mode.LIMP) turn(Mode.CRUISE, 0);
        else mind(level);
        switch (mode) {
            case CRUISE, LEAVE -> {
                if (aim == null || ticks > last || reached(aim)) {
                    if (mode == Mode.LEAVE && ticks > last) turn(Mode.CRUISE, 0);
                    if (mode == Mode.CRUISE && !how.ram && aim != null && animal.getRandom().nextInt(2) == 0) {
                        turn(Mode.PAUSE, 30 + animal.getRandom().nextInt(90));
                        aim = null;
                        break;
                    }
                    wander(mode == Mode.LEAVE ? other : null);
                }
                steer(aim, how.cruise, 1.0F);
            }
            case PAUSE -> {
                drift();
                if (ticks > last) turn(Mode.CRUISE, 0);
            }
            case HUNT -> hunt(level);
            case STRIKE -> strike(level);
            case MEAL -> {
                steer(middle().add(ahead().scale(3.0D)), how.cruise * 0.4D, 1.0F);
                if (ticks % 8 == 0) crumbs(level);
                if (ticks > last) {
                    animal.heal(6.0F);
                    turn(Mode.CRUISE, 0);
                }
            }
            case THREAT -> threaten();
            case FLEE -> {
                if (aim == null || reached(aim)) wander(other);
                steer(aim, how.burst * 0.8D, 2.0F);
                if (ticks > last && !animal.frightened()) turn(Mode.CRUISE, 0);
            }
            case FOOD -> {
                if (aim == null || ticks > last) turn(Mode.CRUISE, 0);
                else if (reached(aim)) circle(aim, 2.0D + animal.getBbWidth());
                else steer(aim, how.cruise, 1.5F);
            }
            case PAIR -> pair(level);
            case LIMP -> animal.setDeltaMovement(animal.getDeltaMovement().multiply(0.85D, 0.0D, 0.85D).add(0.0D, animal.onGround() ? 0.0D : -0.004D, 0.0D));
        }
    }

    // ---- what to do
    private void mind(ServerLevel level) {
        if (mode != Mode.FLEE && (animal.frightened() || animal.getHealth() < animal.getMaxHealth() * 0.3F && animal.getLastHurtByMob() != null && animal.tickCount - animal.getLastHurtByMobTimestamp() < 100)) {
            other = animal.getLastHurtByMob();
            aim = null;
            turn(Mode.FLEE, 80);
            return;
        }
        if (mode == Mode.FLEE || mode == Mode.STRIKE || mode == Mode.MEAL || (ticks + animal.getId()) % 10 != 0) return;
        long now = level.getGameTime();
        LivingEntity by = animal.getLastHurtByMob();
        if (by != null && by.isAlive() && how.blood && !animal.isBaby() && animal.tickCount - animal.getLastHurtByMobTimestamp() < 100 && by.isInWater() && worth(by)) {
            if (mode != Mode.HUNT || other != by) {
                other = by;
                turn(Mode.HUNT, 300);
            }
            return;
        }
        if (mode == Mode.HUNT || mode == Mode.LEAVE) return;
        if (animal.isInLove() && mode != Mode.PAIR) {
            other = level.getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(24.0D, 12.0D, 24.0D), g -> g != animal && animal.canMate(g)).stream().min(Comparator.comparingDouble(animal::distanceToSqr)).orElse(null);
            if (other != null) {
                together = 0;
                turn(Mode.PAIR, 600);
            }
        }
        if (mode == Mode.PAIR || food(level, now)) return;
        if (!animal.isBaby() && how.blood) { // the smell of blood counts more than hunger
            LivingEntity hurt = level.getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(28.0D, 16.0D, 28.0D), e -> e.isInWater() && worth(e) && bleeds(e)).stream().min(Comparator.comparingDouble(animal::distanceToSqr)).orElse(null);
            if (hurt != null) {
                other = hurt;
                turn(Mode.HUNT, 400);
                return;
            }
        }
        if (!animal.isBaby() && how.prey != null && now >= animal.fedUntil) {
            LivingEntity prey = level.getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(how.sight, 10.0D, how.sight), e -> e.isInWater() && !e.hasCustomName() && how.prey.test(e) && animal.hasLineOfSight(e)).stream()
                    .min(Comparator.comparingDouble(animal::distanceToSqr)).orElse(null);
            if (prey != null) {
                other = prey;
                turn(Mode.HUNT, 400);
                return;
            }
        }
        if (how.blood && mode == Mode.CRUISE && animal.tickCount > threatAgain && now >= animal.trustUntil && !animal.isBaby()) { // somebody swims about right in front of it
            Player p = level.getNearestPlayer(animal, animal.getBbWidth() + 2.5D);
            if (p != null && p.isInWater() && worth(p) && !p.isShiftKeyDown()) {
                other = p;
                turn(Mode.THREAT, 70);
                return;
            }
        }
        if (mode == Mode.CRUISE && how.school > 0.0D) school(level);
    }

    /** Not its own kind, nobody who cannot be hurt, nobody in armour of peace. */
    private boolean worth(LivingEntity e) {
        if (e == animal || !e.isAlive() || e instanceof GeneAnimalEntity g && g.kind() == animal.kind()) return false;
        return !(e instanceof Player p) || !p.isCreative() && !p.isSpectator() && animal.level().getDifficulty() != net.minecraft.world.Difficulty.PEACEFUL;
    }

    /** Has just been wounded, or is so badly hurt that it leaves a trail. */
    private static boolean bleeds(LivingEntity e) {
        if (e instanceof net.minecraft.world.entity.monster.Monster && e.isInvertedHealAndHarm()) return false; // nothing flows out of the dead
        return e.getHealth() < e.getMaxHealth() && (e.getLastDamageSource() != null && !e.getLastDamageSource().is(net.minecraft.tags.DamageTypeTags.IS_DROWNING) || e.getHealth() < e.getMaxHealth() * 0.5F);
    }

    private boolean food(ServerLevel level, long now) {
        ItemEntity i = level.getEntitiesOfClass(ItemEntity.class, animal.getBoundingBox().inflate(10.0D, 6.0D, 10.0D), e -> e.isInWater() && animal.isFood(e.getItem())).stream().min(Comparator.comparingDouble(animal::distanceToSqr)).orElse(null);
        if (i != null) {
            if (mouth().distanceTo(i.position()) < 0.6D + animal.getBbWidth() * 0.5D) {
                food = i.getItem().copyWithCount(1);
                i.getItem().shrink(1);
                if (i.getItem().isEmpty()) i.discard();
                animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
                animal.fedUntil = now + 4000L;
                turn(Mode.MEAL, 30);
            } else {
                aim = i.position();
                if (mode != Mode.FOOD) turn(Mode.FOOD, 200);
            }
            return true;
        }
        Player p = level.getNearestPlayer(animal, 12.0D);
        if (p != null && !p.isSpectator() && p.isInWater() && (animal.isFood(p.getMainHandItem()) || animal.isFood(p.getOffhandItem()))) {
            Vec3 at = p.position().add(0.0D, 0.6D, 0.0D);
            aim = animal.distanceTo(p) < animal.getBbWidth() + 2.0D && how.ram ? round(at, animal.getBbWidth() + 1.6D) : at.subtract(at.subtract(middle()).normalize().scale(animal.getBbWidth() * how.nose + 0.6D));
            if (mode != Mode.FOOD) turn(Mode.FOOD, 200);
            else ticks = 0;
            return true;
        }
        return false;
    }

    private void hunt(ServerLevel level) {
        if (other == null || !other.isAlive() || !other.isInWater() || ticks > last || animal.distanceToSqr(other) > 1600.0D || other instanceof Player && !worth(other)) {
            if (other != null && other.isAlive()) animal.fedUntil = Math.max(animal.fedUntil, level.getGameTime() + 400L); // it got away
            turn(Mode.CRUISE, 0);
            return;
        }
        Vec3 at = other.position().add(0.0D, other.getBbHeight() * 0.5D, 0.0D);
        double under = depth(at);
        if (how.blood && other.getBbWidth() > 0.55F && under > 4.0D && ticks < 160) { // gets below it first
            Vec3 below = new Vec3(at.x, at.y - Math.min(9.0D, under - 1.0D), at.z);
            if (middle().subtract(below).horizontalDistance() > 3.0D || animal.getY() > at.y - 3.0D) {
                steer(below, how.cruise * 1.5D, 1.5F);
                return;
            }
            turn(Mode.STRIKE, 80);
        } else if (animal.distanceTo(other) < 4.0D + 30.0D * how.burst) turn(Mode.STRIKE, 70);
        else steer(at, how.cruise * 1.5D, 1.5F);
    }

    private boolean snapped;

    private void strike(ServerLevel level) {
        if (ticks == 1) snapped = false;
        if (other == null || !other.isAlive() || !other.isInWater() && middle().distanceTo(other.position()) > 5.0D || ticks > last) {
            turn(Mode.HUNT, 200);
            if (other == null || !other.isAlive()) turn(Mode.CRUISE, 0);
            return;
        }
        Vec3 at = other.position().add(0.0D, other.getBbHeight() * 0.5D, 0.0D);
        double d = mouth().distanceTo(at), reach = 0.75D + other.getBbWidth() * 0.5D + animal.getBbWidth() * 0.25D;
        if (!snapped && d < reach + how.burst * animalHit()) {
            snapped = true;
            animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        }
        if (d < reach) {
            bite(level);
            return;
        }
        steer(at.add(other.getDeltaMovement().scale(2.0D)), how.burst * (animal.isBaby() ? 0.6D : 1.0D), 2.5F);
        double up = animal.getDeltaMovement().y;
        if (how.leaps && !animal.isBaby() && up > how.burst * 0.55D && surface(middle()) - middle().y < animal.getBbHeight() * 0.7D && sky()) breach(level);
    }

    private int animalHit() { return LivingHabits.of(animal.kind()).hitTicks; }

    private void bite(ServerLevel level) {
        if (!snapped) animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        LivingEntity e = other;
        if (how.prey != null && how.prey.test(e) && e.getBbWidth() < animal.getBbWidth() * 0.8F && !(e instanceof Player) && !e.hasCustomName()) { // in one piece
            food = new ItemStack(e instanceof Salmon ? Items.SALMON : e instanceof net.minecraft.world.entity.animal.Squid ? Items.INK_SAC : Items.COD);
            e.discard();
            crumbs(level);
            animal.playSound(SoundEvents.GENERIC_EAT, 0.8F, how.blood ? 0.6F : 1.5F);
            animal.fedUntil = level.getGameTime() + 5000L + animal.getRandom().nextInt(5000);
            other = null;
            turn(Mode.MEAL, 50);
            return;
        }
        animal.playSound(SoundEvents.PHANTOM_BITE, 1.0F, 0.6F);
        boolean hit = animal.doHurtTarget(e);
        if (hit) level.sendParticles(ParticleTypes.DAMAGE_INDICATOR, e.getX(), e.getY() + e.getBbHeight() * 0.5D, e.getZ(), 6, 0.3D, 0.3D, 0.3D, 0.1D);
        if (!e.isAlive()) {
            animal.fedUntil = level.getGameTime() + 12000L;
            turn(Mode.MEAL, 100);
            return;
        }
        aim = null;
        turn(Mode.LEAVE, 100 + animal.getRandom().nextInt(100)); // one bite, then it waits what becomes of it
    }

    /** Back hunched, breast fins down, in a tight circle: once more, and it bites. */
    private void threaten() {
        if (other == null || !other.isAlive() || !other.isInWater() || animal.distanceTo(other) > animal.getBbWidth() + 6.0D) {
            threatAgain = animal.tickCount + 300;
            turn(Mode.CRUISE, 0);
            return;
        }
        steer(round(other.position().add(0.0D, 0.5D, 0.0D), animal.getBbWidth() + 2.4D), how.cruise * 0.9D, 2.0F);
        if (ticks <= last) return;
        threatAgain = animal.tickCount + 600;
        if (animal.distanceTo(other) < animal.getBbWidth() + 2.6D && worth(other) && !other.isShiftKeyDown()) turn(Mode.STRIKE, 60);
        else turn(Mode.CRUISE, 0);
    }

    private void pair(ServerLevel level) {
        if (!(other instanceof GeneAnimalEntity g) || !g.isAlive() || !animal.isInLove() || !g.isInLove() || ticks > last) {
            turn(Mode.CRUISE, 0);
            return;
        }
        double near = animal.getBbWidth() + 1.6D;
        Vec3 at = g.position().add(0.0D, g.getBbHeight() * 0.5D, 0.0D);
        steer(animal.distanceTo(g) < near + 1.0D ? round(at, near) : at, how.cruise * (animal.isMale() ? 1.15D : 0.7D), 2.0F);
        if (animal.isMale() && animal.distanceTo(g) < near + 1.5D && ++together > 80) animal.spawnChildFromBreeding(level, g);
    }

    /** Somewhere near the middle of the others, a little apart from each, and in their direction. */
    private void school(ServerLevel level) {
        GeneAnimalEntity lead = animal;
        for (GeneAnimalEntity g : level.getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(how.school), g -> g.kind() == animal.kind() && g.isInWater())) if (g.getId() < lead.getId()) lead = g;
        if (lead == animal) return;
        java.util.Random own = new java.util.Random(animal.getId() * 77L + ticks / 200);
        double r = animal.getBbWidth() * 2.5D + 0.5D;
        aim = lead.position().add(Vec3.directionFromRotation(0.0F, lead.getYRot()).scale(2.0D)).add((own.nextDouble() - 0.5D) * 2.0D * r, (own.nextDouble() - 0.5D) * r, (own.nextDouble() - 0.5D) * 2.0D * r);
        if (!water(BlockPos.containing(aim))) aim = lead.position();
        ticks = 0;
        last = 60;
    }

    // ---- how it moves
    private boolean reached(Vec3 p) { return (mode == Mode.CRUISE || mode == Mode.LEAVE ? middle().subtract(p).horizontalDistance() : middle().distanceTo(p)) < animal.getBbWidth() * 0.6D + 0.5D + how.cruise * 10.0D; }

    private Vec3 round(Vec3 c, double r) {
        Vec3 out = middle().subtract(c).multiply(1.0D, 0.0D, 1.0D);
        double a = out.lengthSqr() < 0.01D ? 0.0D : Math.atan2(out.z, out.x);
        a += (animal.getId() % 2 == 0 ? 1.0D : -1.0D) * 0.9D;
        return new Vec3(c.x + Math.cos(a) * r, c.y, c.z + Math.sin(a) * r);
    }

    private void circle(Vec3 c, double r) { steer(round(c, r), how.cruise, 1.5F); }

    private void drift() {
        Vec3 v = animal.getDeltaMovement();
        animal.setDeltaMovement(v.x * 0.9D, v.y * 0.8D + Math.sin(animal.tickCount * 0.12D) * 0.0012D, v.z * 0.9D);
        pace *= 0.9D;
    }

    /** Along its nose, which turns towards the place; out of the way of whatever stands there. */
    private void steer(Vec3 to, double speed, float quick) {
        if (to == null) return;
        Vec3 from = middle(), way = to.subtract(from), v = animal.getDeltaMovement();
        if (animal.isBaby()) speed *= 0.75D;
        float yaw = way.horizontalDistanceSqr() < 1.0E-3D ? animal.getYRot() : (float) (Mth.atan2(way.z, way.x) * Mth.RAD_TO_DEG) - 90.0F;
        if (ticks % 3 == 0) look(from, speed);
        if (veer != 0) yaw = animal.getYRot() + veer;
        float most = how.yaw * quick * (animal.isBaby() ? 1.6F : 1.0F), before = animal.getYRot();
        animal.setYRot(Mth.approachDegrees(before, yaw, most));
        animal.yBodyRot = animal.yHeadRot = animal.getYRot();
        double off = Math.abs(Mth.wrapDegrees(yaw - animal.getYRot()));
        if (off > 45.0D && (mode == Mode.STRIKE || mode == Mode.FOOD) && flat(way) < 9.0D) speed = how.cruise * 0.5D; // would only swim circles round it
        else if (off > 60.0D) speed *= 0.6D; // slower round a sharp bend
        pace += Mth.clamp(speed - pace, mode == Mode.STRIKE ? -0.08D : -0.02D, how.burst * 0.12D);
        double flat = way.horizontalDistance(), steep = mode == Mode.CRUISE || mode == Mode.LEAVE || mode == Mode.THREAT || mode == Mode.PAIR ? 0.4D : 1.2D, climb = Mth.clamp(Math.atan2(way.y, Math.max(0.4D, flat)), -steep, steep);
        double vy = Math.sin(climb) * pace, vx = Math.cos(climb) * pace;
        double top = surface(from) - 0.04D;
        if (animal.getY() + animal.getBbHeight() + vy > top) vy = Mth.clamp(top - animal.getY() - animal.getBbHeight(), -0.08D, mode == Mode.STRIKE && how.leaps ? how.burst : 0.05D);
        Vec3 nose = ahead();
        animal.setDeltaMovement(nose.x * vx, Mth.lerp(mode == Mode.STRIKE ? 0.4D : 0.15D, v.y, vy), nose.z * vx);
        if (animal.horizontalCollision && ++blocked > 10) { // stuck: turns round on the spot
            blocked = 0;
            aim = null;
            animal.setYRot(animal.getYRot() + 60.0F);
        }
        if (animal.level() instanceof ServerLevel level && pace > how.cruise * 1.6D && ticks % 3 == 0) level.sendParticles(ParticleTypes.BUBBLE, from.x, from.y, from.z, 3, animal.getBbWidth() * 0.4D, 0.1D, animal.getBbWidth() * 0.4D, 0.0D);
    }

    private static double flat(Vec3 v) { return v.horizontalDistance(); }

    /** Feels ahead: when there is no open water, to the side where there is more of it. */
    private void look(Vec3 from, double speed) {
        double far = animal.getBbWidth() * how.nose + 0.6D + speed * 10.0D;
        veer = 0;
        if (open(from, 0.0F, far) >= far) return;
        double left = open(from, -50.0F, far), right = open(from, 50.0F, far);
        veer = Math.max(left, right) < far * 0.35D ? (animal.getId() % 2 == 0 ? 120 : -120) : left > right ? -50 : 50;
        if (mode == Mode.CRUISE) aim = null;
        if (aim == null && mode == Mode.CRUISE) wander(null);
    }

    private double open(Vec3 from, float side, double far) {
        Vec3 way = Vec3.directionFromRotation(0.0F, animal.getYRot() + side);
        HitResult hit = animal.level().clip(new ClipContext(from, from.add(way.scale(far)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, animal));
        double d = hit.getType() == HitResult.Type.MISS ? far : hit.getLocation().distanceTo(from);
        for (double s = 1.0D; s < d; s += 1.0D) if (!water(BlockPos.containing(from.add(way.scale(s))))) return s - 1.0D;
        return d;
    }

    private void wander(LivingEntity from) {
        ticks = Math.min(ticks, last);
        aim = null;
        Vec3 here = middle(), nose = ahead();
        double r0 = Math.max(3.0D, how.cruise * 60.0D), best = -1.0D;
        for (int i = 0; i < 14; i++) {
            double a = Math.atan2(nose.z, nose.x) + (animal.getRandom().nextDouble() - 0.5D) * (i < 8 ? 2.4D : 6.2D), r = r0 * (0.6D + animal.getRandom().nextDouble());
            double x = here.x + Math.cos(a) * r, z = here.z + Math.sin(a) * r, top = surface(here), deep = Math.min(how.deep, depth(here) + top - here.y);
            boolean high = how.patrols && animal.getRandom().nextInt(4) == 0; // back fin out of the water
            double y = high ? top - animal.getBbHeight() * 0.5D : top - animal.getBbHeight() * 0.5D - animal.getRandom().nextDouble() * Math.max(0.0D, deep - animal.getBbHeight());
            Vec3 p = new Vec3(x, y, z);
            if (!water(BlockPos.containing(p)) || animal.level().clip(new ClipContext(here, p, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, animal)).getType() != HitResult.Type.MISS) continue;
            if (from == null) {
                aim = p;
                break;
            }
            double d = p.distanceToSqr(from.position());
            if (d > best) {
                best = d;
                aim = p;
            }
        }
        if (aim == null) aim = here.add(nose.yRot((animal.getRandom().nextFloat() - 0.5F) * 4.0F).scale(r0 * 0.4D));
        if (mode == Mode.CRUISE) {
            ticks = 0;
            last = 60 + (int) (r0 * 2.0D / how.cruise);
        }
    }

    /** Height of the surface over this spot. */
    private double surface(Vec3 at) {
        BlockPos.MutableBlockPos p = BlockPos.containing(at).mutable();
        int n = 0;
        while (water(p.above()) && n++ < 32) p.move(0, 1, 0);
        return p.getY() + animal.level().getFluidState(p).getHeight(animal.level(), p);
    }

    /** Blocks of water under this spot. */
    private double depth(Vec3 at) {
        BlockPos.MutableBlockPos p = BlockPos.containing(at).mutable();
        int n = 0;
        while (water(p.below()) && n++ < 32) p.move(0, -1, 0);
        return at.y - p.getY();
    }

    private boolean sky() {
        BlockPos p = BlockPos.containing(animal.getX(), surface(middle()) + 0.5D, animal.getZ());
        for (int i = 0; i < 4; i++) if (!animal.level().getBlockState(p.above(i)).isAir()) return false;
        return true;
    }

    // ---- out of the water
    private void breach(ServerLevel level) {
        airborne = true;
        animal.diving = true;
        Vec3 nose = ahead();
        animal.setDeltaMovement(nose.x * 0.22D, 0.62D, nose.z * 0.22D);
        animal.hasImpulse = true;
        splash(level, 60);
    }

    private void fall(ServerLevel level) {
        Vec3 v = animal.getDeltaMovement();
        animal.setDeltaMovement(v.x, v.y - 0.045D, v.z);
        if (animal.dinoAction() != DinoAnimations.ACT_RUSH) animal.setDinoAction(DinoAnimations.ACT_RUSH);
        if (other != null && other.isAlive() && middle().distanceTo(other.position().add(0.0D, other.getBbHeight() * 0.5D, 0.0D)) < animal.getBbWidth() * how.nose + 1.0D && mode == Mode.STRIKE) bite(level);
        if (v.y < 0.0D && animal.isInWater() || animal.onGround()) {
            airborne = false;
            pace = 0.1D;
            animal.setDinoAction(mode == Mode.MEAL ? DinoAnimations.ACT_EAT : mode == Mode.STRIKE ? DinoAnimations.ACT_RUSH : DinoAnimations.ACT_DIVE);
            animal.resetFallDistance();
            splash(level, 90);
        }
    }

    private void splash(ServerLevel level, int n) {
        double w = animal.getBbWidth();
        level.sendParticles(ParticleTypes.SPLASH, animal.getX(), surface(middle()) + 0.1D, animal.getZ(), n, w * 0.6D, 0.2D, w * 0.6D, 0.2D);
        animal.playSound(w > 1.0D ? SoundEvents.GENERIC_SPLASH : SoundEvents.FISH_SWIM, w > 1.0D ? 1.2F : 0.4F, w > 1.0D ? 0.6F : 1.4F);
    }

    private void strand() {
        animal.diving = false;
        if (animal.dinoAction() != DinoAnimations.ACT_FLOP) animal.setDinoAction(DinoAnimations.ACT_FLOP);
        if (!animal.onGround() || animal.tickCount % 12 != 0) return;
        BlockPos w = LivingSwimGoal.water(animal, 8, true);
        Vec3 way = w == null ? new Vec3(animal.getRandom().nextDouble() - 0.5D, 0.0D, animal.getRandom().nextDouble() - 0.5D) : Vec3.atCenterOf(w).subtract(animal.position()).multiply(1.0D, 0.0D, 1.0D);
        way = way.normalize().scale(animal.getBbWidth() > 1.0F ? 0.16D : 0.12D);
        animal.setDeltaMovement(way.x, animal.getBbWidth() > 1.0F ? 0.24D : 0.36D, way.z);
        animal.hasImpulse = true;
        animal.setYRot(animal.getYRot() + animal.getRandom().nextInt(61) - 30);
        animal.playSound(SoundEvents.COD_FLOP, 0.6F, animal.getBbWidth() > 1.0F ? 0.5F : 1.2F);
    }

    private void crumbs(ServerLevel level) {
        Vec3 m = mouth();
        level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, food), m.x, m.y, m.z, 6, 0.15D, 0.1D, 0.15D, 0.03D);
    }
}
