package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;

/**
 * 2.0.78: the life of a leaf slug (LivingHabits.Dive.leaf). It sucks algae and keeps what is green in them: as long as that lasts (GeneAnimalEntity.fedUntil) it needs no meal, it creeps to a bright place, opens its
 * wings and lives on light, which also closes its wounds. By night it folds them and sleeps. Touched, it draws together; hurt, it lifts off and flaps away. Each one is male and female.
 */
public class LivingLeafSlugGoal extends LivingSeabedGoal {
    /** How long the stolen green lasts: E. crispata about 40 days, E. chlorotica nine months; here four days and twelve. */
    public static final long LASTS = 96000L, LONG = 288000L;

    private enum Mode { CREEP, STILL, BASK, SLEEP, FEED, LUMP, FLAP, PAIR }

    private Mode mode = Mode.STILL;
    private int ticks, last = 60, lumpAgain, circled;
    private boolean toFood, hurt;
    private Vec3 aim;
    private GeneAnimalEntity other;
    private ItemStack food = new ItemStack(Items.SEAGRASS);

    public LivingLeafSlugGoal(GeneAnimalEntity animal, LivingHabits.Dive how) {
        super(animal, how);
    }

    @Override
    public void start() {
        animal.getNavigation().stop();
        animal.diving = true;
        turn(Mode.STILL, 20 + animal.getRandom().nextInt(40));
    }

    private void turn(Mode to, int time) {
        mode = to;
        ticks = 0;
        last = time;
        animal.setDinoSleeping(to == Mode.SLEEP);
        animal.setDinoAction(switch (to) {
            case BASK -> DinoAnimations.ACT_BASK;
            case FEED -> DinoAnimations.ACT_EAT;
            case LUMP -> DinoAnimations.ACT_COWER;
            case FLAP -> DinoAnimations.ACT_DIVE;
            default -> DinoAnimations.ACT_NONE;
        });
    }

    @Override
    public void tick() {
        ticks++;
        if (!(animal.level() instanceof ServerLevel level)) return;
        if ((animal.frightened() || animal.hurtTime > 0) && mode != Mode.LUMP && mode != Mode.FLAP) {
            hurt = true;
            turn(Mode.LUMP, 30);
            animal.playSound(SoundEvents.SLIME_SQUISH_SMALL, 0.4F, 1.4F);
        } else if (ticks % 5 == 0 && animal.tickCount > lumpAgain && mode != Mode.LUMP && mode != Mode.FLAP && mode != Mode.PAIR && foe(0.9D) != null) {
            hurt = false;
            turn(Mode.LUMP, 70);
            lumpAgain = animal.tickCount + 400;
        }
        switch (mode) {
            case CREEP -> creep(level);
            case STILL -> {
                settle();
                if (ticks % 10 == 0 && (wants(level) || ticks > last)) if (mode == Mode.STILL) next(level);
            }
            case BASK -> bask(level);
            case SLEEP -> {
                settle();
                if (ticks % 40 == 0 && (level.isDay() || animal.isInLove())) turn(Mode.STILL, 40);
            }
            case FEED -> {
                settle();
                if (ticks % 16 == 0) crumbs(level, food);
                if (ticks > last) {
                    animal.fedUntil = level.getGameTime() + (animal.longGreen() ? LONG : LASTS);
                    animal.heal(2.0F);
                    turn(Mode.STILL, 60);
                }
            }
            case LUMP -> {
                settle();
                if (ticks <= last) return;
                if (hurt) lift();
                else turn(Mode.STILL, 40);
            }
            case FLAP -> flap();
            case PAIR -> pair(level);
        }
    }

    private boolean hungry() { return animal.level().getGameTime() >= animal.fedUntil; }

    /** Love, then food that somebody offers, then the next alga when it has turned brown. True: it has begun something. */
    private boolean wants(ServerLevel level) {
        if (animal.isInLove()) {
            GeneAnimalEntity g = level.getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(10.0D), o -> o != animal && animal.canMate(o)).stream().min(Comparator.comparingDouble(animal::distanceToSqr)).orElse(null);
            if (g != null) {
                other = g;
                circled = 0;
                turn(Mode.PAIR, 700);
                return true;
            }
        }
        for (ItemEntity i : level.getEntitiesOfClass(ItemEntity.class, animal.getBoundingBox().inflate(6.0D, 3.0D, 6.0D), i -> i.isInWater() && animal.isFood(i.getItem()))) {
            if (animal.distanceTo(i) < 0.8F) {
                food = i.getItem().copyWithCount(1);
                i.getItem().shrink(1);
                if (i.getItem().isEmpty()) i.discard();
                turn(Mode.FEED, 120);
            } else go(i.position(), true);
            return true;
        }
        Player p = level.getNearestPlayer(animal, 6.0D);
        if (p != null && !p.isSpectator() && p.isInWater() && (animal.isFood(p.getMainHandItem()) || animal.isFood(p.getOffhandItem())) && animal.distanceTo(p) > 1.4F) {
            go(p.position(), false);
            return true;
        }
        if (!hungry() || !level.isDay()) return false;
        BlockPos at = animal.blockPosition(), best = null;
        for (BlockPos q : BlockPos.betweenClosed(at.offset(-9, -3, -9), at.offset(9, 3, 9))) if (alga(level.getBlockState(q)) && (best == null || q.distSqr(at) < best.distSqr(at))) best = q.immutable();
        if (best == null) return false;
        Vec3 to = Vec3.atBottomCenterOf(best);
        if (animal.position().subtract(to).horizontalDistanceSqr() < 0.45D && Math.abs(animal.getY() - to.y) < 1.5D) {
            food = new ItemStack(level.getBlockState(best).is(Blocks.KELP) || level.getBlockState(best).is(Blocks.KELP_PLANT) ? Items.KELP : Items.SEAGRASS); // it only sucks the cells empty: the plant stands
            face(to.subtract(animal.position()), 90.0F);
            turn(Mode.FEED, 200);
        } else go(to, true);
        return true;
    }

    private static boolean alga(BlockState s) {
        return s.is(Blocks.SEAGRASS) || s.is(Blocks.TALL_SEAGRASS) || s.is(Blocks.KELP) || s.is(Blocks.KELP_PLANT);
    }

    private void go(Vec3 to, boolean eats) {
        aim = to;
        toFood = eats;
        if (mode != Mode.CREEP) turn(Mode.CREEP, 900);
    }

    /** How much light falls here: that of the sun, or of a lamp. */
    private int light(ServerLevel level, BlockPos p) {
        int sun = level.isDay() && !level.isRaining() && level.canSeeSkyFromBelowWater(p) ? level.getBrightness(LightLayer.SKY, p) : 0;
        return Math.max(sun, level.getBrightness(LightLayer.BLOCK, p));
    }

    private void next(ServerLevel level) {
        if (!level.isDay()) {
            turn(Mode.SLEEP, 0);
            return;
        }
        BlockPos at = animal.blockPosition();
        int here = light(level, at);
        if (here >= 8 && !hungry() && animal.getRandom().nextInt(6) != 0) { // is it brighter near by?
            BlockPos best = null;
            int most = here + 1;
            for (int i = 0; i < 10; i++) {
                BlockPos p = bottom(at.offset(animal.getRandom().nextInt(9) - 4, 1, animal.getRandom().nextInt(9) - 4));
                if (p != null && light(level, p) > most) {
                    most = light(level, p);
                    best = p;
                }
            }
            if (best == null) turn(Mode.BASK, 700 + animal.getRandom().nextInt(900));
            else go(Vec3.atBottomCenterOf(best), false);
            return;
        }
        if (animal.getRandom().nextInt(4) == 0) {
            turn(Mode.STILL, 90);
            animal.setDinoAction(animal.getRandom().nextBoolean() ? DinoAnimations.ACT_SNIFF : DinoAnimations.ACT_ALERT);
            return;
        }
        BlockPos best = null;
        for (int i = 0; i < 14; i++) {
            double a = animal.getRandom().nextDouble() * Math.PI * 2.0D, r = 2.0D + animal.getRandom().nextDouble() * 5.0D;
            BlockPos p = bottom(BlockPos.containing(animal.getX() + Math.cos(a) * r, animal.getY() + 1.2D, animal.getZ() + Math.sin(a) * r));
            if (p != null && (best == null || light(level, p) > light(level, best))) best = p;
        }
        if (best == null) turn(Mode.STILL, 200);
        else go(Vec3.atBottomCenterOf(best), false);
    }

    /** Wings open: wounds close, and now and then a bubble of oxygen comes up. */
    private void bask(ServerLevel level) {
        settle();
        if (ticks % 50 == 0) level.sendParticles(ParticleTypes.BUBBLE, animal.getX(), animal.getY() + 0.12D, animal.getZ(), 1, 0.12D, 0.0D, 0.12D, 0.0D);
        if (ticks % 100 == 0) animal.heal(0.5F);
        if (ticks % 20 == 0 && (wants(level) || ticks > last || light(level, animal.blockPosition()) < 7) && mode == Mode.BASK) turn(Mode.STILL, 60);
    }

    /** So slow that the game would take it for standing still (it drops every speed below 0.003): the way is made by hand. */
    private void glide(Vec3 step) {
        settle();
        animal.setDeltaMovement(0.0D, animal.horizontalCollision ? 0.05D : animal.getDeltaMovement().y, 0.0D);
        animal.move(MoverType.SELF, new Vec3(step.x, 0.0D, step.z));
    }

    @Override
    protected void walk(Vec3 to, double speed) {
        Vec3 flat = to.subtract(animal.position()).multiply(1.0D, 0.0D, 1.0D);
        double near = flat.length();
        if (near < 0.02D) return;
        face(flat, 3.0F);
        Vec3 go = near < 0.4D ? flat.normalize() : Vec3.directionFromRotation(0.0F, animal.yBodyRot);
        glide(go.scale(Math.min(near, speed * (animal.isBaby() ? 0.6D : 1.0D))));
    }

    private void creep(ServerLevel level) {
        if (ticks % 20 == 0 && wants(level) && mode != Mode.CREEP) return;
        double near = aim == null ? 0.0D : animal.position().subtract(aim).horizontalDistanceSqr();
        if (aim == null || ticks > last || near < (toFood ? 0.3D : 0.05D)) {
            turn(Mode.STILL, toFood ? 5 : 30);
            return;
        }
        walk(aim, how.cruise);
    }

    /** Off the ground, away from whoever did it. */
    private void lift() {
        Vec3 away = animal.getLastHurtByMob() == null ? Vec3.directionFromRotation(0.0F, animal.yBodyRot) : animal.position().subtract(animal.getLastHurtByMob().position()).multiply(1.0D, 0.0D, 1.0D);
        aim = (away.lengthSqr() < 1.0E-4D ? new Vec3(1.0D, 0.0D, 0.0D) : away.normalize()).yRot((animal.getRandom().nextFloat() - 0.5F) * 1.2F);
        turn(Mode.FLAP, 110);
    }

    private void flap() {
        Vec3 v = animal.getDeltaMovement();
        boolean room = water(BlockPos.containing(animal.getX(), animal.getY() + 0.6D, animal.getZ()));
        double up = ticks < 45 && room ? 0.035D : ticks > 80 || !room ? -0.03D : 0.0D;
        if (animal.horizontalCollision && ticks % 10 == 0) aim = aim.yRot(1.3F);
        animal.setDeltaMovement(Mth.lerp(0.12D, v.x, aim.x * how.burst), Mth.lerp(0.2D, v.y, up + 0.012D * Mth.sin(ticks * 0.17F)), Mth.lerp(0.12D, v.z, aim.z * how.burst));
        face(aim, 8.0F);
        if (ticks > last) turn(Mode.STILL, 160);
    }

    /** Head to tail they turn round each other; then both have been father and mother. */
    private void pair(ServerLevel level) {
        if (other == null || !other.isAlive() || !animal.isInLove() || !other.isInLove() || ticks > last) {
            turn(Mode.STILL, 60);
            return;
        }
        Vec3 gap = animal.position().subtract(other.position()).multiply(1.0D, 0.0D, 1.0D);
        if (gap.length() > 0.62D && circled == 0) {
            walk(other.position(), how.cruise);
            return;
        }
        circled++;
        if (animal.dinoAction() != DinoAnimations.ACT_NUZZLE) animal.setDinoAction(DinoAnimations.ACT_NUZZLE);
        if (gap.lengthSqr() < 1.0E-3D) gap = new Vec3(animal.getId() > other.getId() ? 0.1D : -0.1D, 0.0D, 0.0D);
        Vec3 middle = animal.position().add(other.position()).scale(0.5D), to = middle.add(gap.normalize().scale(0.17D).yRot(-0.035F)), go = to.subtract(animal.position());
        glide(go.length() > 0.012D ? go.normalize().scale(0.012D) : go);
        face(gap.yRot(-Mth.HALF_PI), 6.0F);
        if (circled > 160 && animal.getId() < other.getId()) animal.spawnChildFromBreeding(level, other);
    }
}
