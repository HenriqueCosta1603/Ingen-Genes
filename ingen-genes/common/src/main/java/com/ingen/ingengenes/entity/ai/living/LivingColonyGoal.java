package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;

/**
 * 2.0.77: life of a colony of mole-rats (LivingHabits.colony). One female is the queen, larger than the rest, and only she has young. The workers dig in a chain: the first bites into the earth,
 * those behind kick it on, and the last one throws it out like a small volcano; now and then they find a tuber and all eat. The queen shoves those who lie about. At night all of them sleep in one heap.
 */
public class LivingColonyGoal extends Goal {
    private enum Work { CHAIN, SHOVE, HEAP }

    /** What several of them do together; all of them hold the same one. The first member leads and keeps the time. */
    public static final class Gang {
        final Work work;
        final List<GeneAnimalEntity> members;
        final Vec3 at;
        final float yaw;
        final int length;
        int waits, time = -1, ready;
        boolean found;
        public boolean over;

        Gang(Work work, List<GeneAnimalEntity> members, Vec3 at, float yaw, int length) {
            this.work = work;
            this.members = members;
            this.at = at;
            this.yaw = yaw;
            this.length = length;
            for (GeneAnimalEntity m : members) m.gang = this;
        }

        public boolean heap() { return work == Work.HEAP; }
    }

    private static final double NEAR = 10.0D;
    private static final int CHAIN_MOST = 5, HEAP_MOST = 9;
    /** Lengths and widths in blocks for an animal of scale 1. */
    private static final double LONG = 0.25D, WIDE = 0.078D, NOSE = 0.205D;
    private static final Item[] TUBERS = {Items.POTATO, Items.POTATO, Items.CARROT, Items.BEETROOT};
    private final GeneAnimalEntity animal;
    private final double pace;
    private int time, wait = 40;
    private boolean counted;

    public LivingColonyGoal(GeneAnimalEntity animal, double pace) {
        this.animal = animal;
        this.pace = pace;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    private static boolean calm(GeneAnimalEntity a) {
        return a.isAlive() && !a.isInWater() && !a.isPassenger() && !a.isLeashed() && !a.isInLove() && a.hurtTime == 0 && !a.frightened() && a.getTarget() == null;
    }

    private static boolean free(GeneAnimalEntity a) {
        int act = a.dinoAction();
        return calm(a) && a.gang == null && a.onGround() && act != DinoAnimations.ACT_HIDE && act != DinoAnimations.ACT_BURROW && act != DinoAnimations.ACT_LURK;
    }

    private boolean night() {
        long t = animal.level().getDayTime() % 24000L;
        return t > 13000L && t < 22800L;
    }

    /** Free ones of its own kind and race close by, the nearest first, without itself. */
    private List<GeneAnimalEntity> others(double range, boolean young) {
        List<GeneAnimalEntity> all = new ArrayList<>(animal.level().getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(range, 3.0D, range), o -> o != animal && o.kind() == animal.kind() && o.getVariant() == animal.getVariant() && (young || !o.isBaby()) && free(o)));
        all.sort(Comparator.comparingDouble(animal::distanceToSqr));
        return all;
    }

    @Override
    public boolean canUse() {
        if (animal.gang != null) {
            if (!animal.gang.over && calm(animal)) return true;
            animal.gang = null;
        }
        if (--wait > 0) return false;
        wait = 20;
        if (animal.isBaby() || !free(animal)) return false;
        if (animal.isDinoSleeping()) return false;
        if (night() || animal.level().isRainingAt(animal.blockPosition())) return heap();
        if (animal.queen) return shove();
        return animal.getRandom().nextInt(6) == 0 && chain();
    }

    // ------------------------------------------------------------------ who comes together

    private boolean chain() {
        List<GeneAnimalEntity> with = others(NEAR, false);
        with.removeIf(o -> o.queen || o.isDinoSleeping());
        if (with.size() < 2) return false;
        if (with.size() > CHAIN_MOST - 1) with = with.subList(0, CHAIN_MOST - 1);
        double gap = LONG * animal.getScale();
        for (int i = 0; i < 12; i++) {
            float yaw = animal.getRandom().nextFloat() * 360.0F;
            Vec3 way = Vec3.directionFromRotation(0.0F, yaw), at = animal.position();
            boolean good = true;
            for (int n = -2; n <= with.size() + 1 && good; n++) good = floor(at.subtract(way.scale(gap * n)));
            if (!good) continue;
            List<GeneAnimalEntity> all = new ArrayList<>(List.of(animal));
            all.addAll(with);
            new Gang(Work.CHAIN, all, at, yaw, 260 + animal.getRandom().nextInt(160));
            return true;
        }
        return false;
    }

    /** Diggable ground at the same height, with nothing on it. */
    private boolean floor(Vec3 p) {
        BlockPos q = BlockPos.containing(p.x, animal.getY() + 0.2D, p.z);
        BlockState here = animal.level().getBlockState(q);
        return LivingBurrowGoal.soft(animal.level().getBlockState(q.below())) && here.getCollisionShape(animal.level(), q).isEmpty() && here.getFluidState().isEmpty();
    }

    /** She looks for one that lies about, walks up to it and pushes it, nose to nose. */
    private boolean shove() {
        for (GeneAnimalEntity o : others(NEAR, false)) {
            if (o.dinoAction() != DinoAnimations.ACT_REST) continue;
            new Gang(Work.SHOVE, new ArrayList<>(List.of(animal, o)), o.position(), o.yBodyRot, 60);
            return true;
        }
        return false;
    }

    private boolean heap() {
        List<GeneAnimalEntity> with = others(NEAR * 1.6D, true);
        for (GeneAnimalEntity o : animal.level().getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(NEAR * 1.6D, 3.0D, NEAR * 1.6D), o -> o.kind() == animal.kind() && o.getVariant() == animal.getVariant() && o.gang != null && o.gang.heap() && !o.gang.over && o.gang.members.size() < HEAP_MOST)) {
            o.gang.members.add(animal); // there is a heap already
            animal.gang = o.gang;
            return true;
        }
        if (with.isEmpty()) return false;
        with = new ArrayList<>(with.subList(0, Math.min(with.size(), HEAP_MOST - 1)));
        with.add(0, animal);
        with.sort(Comparator.comparing(o -> !o.queen)); // she lies in the middle
        GeneAnimalEntity middle = with.get(0);
        new Gang(Work.HEAP, with, middle.position(), middle.yBodyRot, 1200 + animal.getRandom().nextInt(1200));
        return animal.gang != null;
    }

    // ------------------------------------------------------------------ the work

    @Override
    public boolean canContinueToUse() {
        return animal.gang != null && !animal.gang.over && calm(animal);
    }

    @Override
    public void start() {
        time = 0;
        counted = false;
        animal.getNavigation().stop();
        animal.setDinoAction(DinoAnimations.ACT_NONE);
    }

    @Override
    public void tick() {
        time++;
        Gang g = animal.gang;
        if (g == null || g.over || !(animal.level() instanceof ServerLevel level)) return;
        int place = g.members.indexOf(animal);
        if (place < 0) {
            animal.gang = null;
            return;
        }
        if (place == 0) lead(g);
        if (g.over) return;
        switch (g.work) {
            case CHAIN -> dig(g, place, level);
            case SHOVE -> push(g, place);
            case HEAP -> sleep(g, place);
        }
    }

    /** The first one looks after the others: whoever has left is struck off, and when all are there the work begins. */
    private void lead(Gang g) {
        g.members.removeIf(m -> m != animal && (!m.isAlive() || m.gang != g || m.distanceToSqr(animal) > 900.0D));
        if (g.members.size() < (g.work == Work.CHAIN ? 3 : 2)) {
            g.over = true;
            return;
        }
        if (g.time >= 0) {
            if (++g.time > g.length && !(g.heap() && night())) g.over = true;
        } else if (g.ready >= g.members.size() || ++g.waits > 200 && g.ready >= 2) g.time = 0;
        else if (g.waits > 400) g.over = true;
    }

    private boolean arrive(Vec3 at, float yaw, Gang g) {
        boolean there = LivingPairGoal.settle(animal, at, yaw, pace, time);
        if (there && !counted) {
            counted = true;
            g.ready++;
        }
        return there;
    }

    private void act(int act) {
        if (animal.dinoAction() != act) animal.setDinoAction(act);
    }

    private void dig(Gang g, int place, ServerLevel level) {
        Vec3 way = Vec3.directionFromRotation(0.0F, g.yaw);
        double size = animal.getScale(), gap = LONG * size;
        boolean last = place == g.members.size() - 1;
        boolean there = arrive(g.at.subtract(way.scale(gap * place)), g.yaw, g);
        if (g.time < 0 || !there && !counted) return;
        int meal = g.length - 90;
        if (g.time == meal && place == 0 && animal.getRandom().nextInt(3) == 0) find(g, level, way);
        if (g.time >= meal && g.found) { // each of them gnaws at it
            act(DinoAnimations.ACT_EAT);
            if (g.time % 9 == place) animal.playSound(SoundEvents.GENERIC_EAT, 0.10F, 1.8F);
            if (g.time == g.length - 1) animal.heal(2.0F);
            return;
        }
        act(place == 0 ? DinoAnimations.ACT_DIG : last ? DinoAnimations.ACT_TOSS : DinoAnimations.ACT_SCUFF);
        BlockState earth = level.getBlockState(BlockPos.containing(animal.getX(), animal.getY() - 0.2D, animal.getZ()));
        if (earth.isAir()) return;
        BlockParticleOption crumbs = new BlockParticleOption(ParticleTypes.BLOCK, LivingBurrowGoal.soft(earth) && earth.is(net.minecraft.world.level.block.Blocks.GRASS_BLOCK) ? net.minecraft.world.level.block.Blocks.DIRT.defaultBlockState() : earth);
        Vec3 p = animal.position();
        if (place == 0 && g.time % 5 == 0) {
            Vec3 nose = p.add(way.scale(0.15D * size));
            level.sendParticles(crumbs, nose.x, nose.y + 0.03D, nose.z, 1, 0.02D, 0.01D, 0.02D, 0.0D);
            if (g.time % 15 == 0) animal.playSound(SoundEvents.ROOTED_DIRT_BREAK, 0.18F, 1.3F);
        } else if (g.time % 10 == place % 2 * 5) { // both feet at once, and the earth flies on
            Vec3 heels = p.subtract(way.scale(0.10D * size));
            for (int i = 0; i < (last ? 3 : 1); i++) level.sendParticles(crumbs, heels.x, heels.y + 0.05D, heels.z, 0, -way.x + animal.getRandom().nextGaussian() * 0.35D, last ? 2.6D : 0.4D, -way.z + animal.getRandom().nextGaussian() * 0.35D, last ? 0.5D : 0.4D);
            if (last) animal.playSound(SoundEvents.ROOTED_DIRT_BREAK, 0.25F, 1.0F);
        }
    }

    /** They have come upon a tuber. */
    private void find(Gang g, ServerLevel level, Vec3 way) {
        g.found = true;
        animal.callOut();
        if (!level.getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT)) return;
        ItemEntity tuber = new ItemEntity(level, animal.getX() + way.x * 0.3D, animal.getY() + 0.1D, animal.getZ() + way.z * 0.3D, new ItemStack(TUBERS[animal.getRandom().nextInt(TUBERS.length)]), 0.0D, 0.12D, 0.0D);
        tuber.setPickUpDelay(20);
        level.addFreshEntity(tuber);
    }

    private void push(Gang g, int place) {
        GeneAnimalEntity other = g.members.get(1 - place);
        Vec3 way = Vec3.directionFromRotation(0.0F, g.yaw);
        if (place == 1) { // it wakes up when she is there, and slides backwards at each push
            if (!counted) {
                counted = true;
                g.ready++;
            }
            act(g.time < 0 ? DinoAnimations.ACT_REST : DinoAnimations.ACT_NONE);
            if (g.time > 0 && g.time % 13 < 5) animal.setDeltaMovement(-way.x * 0.022D, animal.getDeltaMovement().y, -way.z * 0.022D);
            animal.setYRot(g.yaw);
            animal.yBodyRot = animal.yHeadRot = g.yaw;
            return;
        }
        if (g.time < 0) {
            arrive(other.position().add(way.scale(NOSE * (animal.getScale() + other.getScale()))), g.yaw + 180.0F, g);
            return;
        }
        act(DinoAnimations.ACT_SHOVE);
        if (g.time % 13 < 5) animal.setDeltaMovement(-way.x * 0.022D, animal.getDeltaMovement().y, -way.z * 0.022D);
        if (g.time == 2 || g.time == 30) animal.callOut();
    }

    /** Side by side, heads and tails in turn, in two rows. */
    private void sleep(Gang g, int place) {
        int row = place < 5 ? 0 : 1, n = row == 0 ? place : place - 5;
        double side = (n % 2 == 0 ? -n / 2.0D : (n + 1) / 2.0D) * WIDE * 1.2D * animal.getScale();
        Vec3 way = Vec3.directionFromRotation(0.0F, g.yaw), across = Vec3.directionFromRotation(0.0F, g.yaw + 90.0F);
        Vec3 at = g.at.add(across.scale(side + row * 0.04D)).add(way.scale(row * -LONG * 1.2D * animal.getScale() + (n % 3 - 1) * 0.02D));
        boolean there = arrive(at, g.yaw + (n % 2 == 0 ? 0.0F : 180.0F) + (place * 37 % 19 - 9), g);
        if (!there && !counted) return;
        act(DinoAnimations.ACT_REST);
        if (night() && time > 200 && g.time > 60 && !animal.isDinoSleeping()) animal.setDinoSleeping(true);
        if (time % 60 == 0) animal.heal(1.0F);
    }

    @Override
    public void stop() {
        Gang g = animal.gang;
        if (g != null) {
            boolean led = g.members.indexOf(animal) == 0;
            g.members.remove(animal);
            if (led) g.over = true; // nobody keeps the time any more
            animal.gang = null;
        }
        animal.setDinoSleeping(false);
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.getNavigation().stop();
        wait = 60 + animal.getRandom().nextInt(120); // counts every other tick
    }
}
