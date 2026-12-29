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
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.animal.AbstractFish;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.Comparator;
import java.util.EnumSet;

/**
 * 2.0.77: stands at the edge of the water with the nose over it and waits (LivingHabits.fishes); a fish that swims by is caught with the whole head under water and
 * swallowed. In water without any it still gets one now and then.
 */
public class LivingFishGoal extends Goal {
    private static final int PATIENCE = 900;
    /** Ticks into the catch clip: jaws shut, fish swallowed, end. */
    private static final int SHUT = 13, SWALLOW = 38, END = 50;
    private final GeneAnimalEntity animal;
    private final LivingHabits habits;
    private final double pace;
    private BlockPos water;
    private Vec3 stand;
    private ItemStack food = ItemStack.EMPTY;
    private int wait = 200, walk, waiting, strike, next;

    public LivingFishGoal(GeneAnimalEntity animal, LivingHabits habits, double pace) {
        this.animal = animal;
        this.habits = habits;
        this.pace = pace;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private boolean calm() {
        return animal.getTarget() == null && animal.hurtTime == 0 && !animal.isInLove() && !animal.isLeashed() && !animal.isPassenger();
    }

    private double reach() {
        return habits.fishes * animal.getScale();
    }

    @Override
    public boolean canUse() {
        if (--wait > 0) return false;
        wait = 60;
        if (animal.isBaby() || !calm() || animal.level().getGameTime() < animal.fedUntil || animal.dinoAction() != DinoAnimations.ACT_NONE) return false;
        stand = null;
        double best = Double.MAX_VALUE;
        for (int i = 0; i < 80; i++) {
            BlockPos w = animal.blockPosition().offset(animal.getRandom().nextInt(25) - 12, animal.getRandom().nextInt(4) - 3, animal.getRandom().nextInt(25) - 12);
            if (!open(w) || !pond(w)) continue;
            for (int k = 0; k < 8; k++) {
                double a = k * Math.PI / 4.0D;
                Vec3 s = new Vec3(w.getX() + 0.5D + Math.cos(a) * reach(), w.getY() + 1.0D, w.getZ() + 0.5D + Math.sin(a) * reach());
                double d = animal.position().distanceToSqr(s);
                if (d < best && firm(BlockPos.containing(s))) {
                    best = d;
                    water = w;
                    stand = s;
                }
            }
        }
        return stand != null;
    }

    private boolean open(BlockPos p) {
        return animal.level().getFluidState(p).is(FluidTags.WATER) && animal.level().getBlockState(p.above()).isAir();
    }

    private boolean firm(BlockPos p) {
        return animal.level().getBlockState(p).getCollisionShape(animal.level(), p).isEmpty() && animal.level().getFluidState(p).isEmpty()
                && animal.level().getBlockState(p.below()).isFaceSturdy(animal.level(), p.below(), net.minecraft.core.Direction.UP);
    }

    /** Not a puddle: at least half of the 5x5 around it is water. */
    private boolean pond(BlockPos pos) {
        int n = 0;
        for (BlockPos p : BlockPos.betweenClosed(pos.offset(-2, 0, -2), pos.offset(2, 0, 2))) if (animal.level().getFluidState(p).is(FluidTags.WATER)) n++;
        return n >= 10;
    }

    @Override
    public void start() {
        walk = 500;
        waiting = strike = 0;
        next = 240 + animal.getRandom().nextInt(400);
    }

    @Override
    public boolean canContinueToUse() {
        return stand != null && calm() && walk > 0 && open(water) && (strike > 0 || waiting < PATIENCE && animal.level().getGameTime() >= animal.fedUntil);
    }

    @Override
    public void tick() {
        Vec3 off = stand.subtract(animal.position()).multiply(1.0D, 0.0D, 1.0D);
        if (waiting == 0 && off.lengthSqr() > 0.06D) {
            walk--;
            if (off.lengthSqr() < 3.0D) { // the path ends short of the place
                animal.getNavigation().stop();
                animal.getMoveControl().setWantedPosition(stand.x, stand.y, stand.z, pace);
            } else if (walk % 20 == 0 && !animal.getNavigation().moveTo(stand.x, stand.y, stand.z, pace)) walk = 0;
            return;
        }
        animal.getNavigation().stop();
        float want = (float) (Mth.atan2(water.getZ() + 0.5D - animal.getZ(), water.getX() + 0.5D - animal.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        animal.turnTo(want, 5.0F);
        animal.setYHeadRot(animal.getYRot());
        if (waiting == 0 && Math.abs(Mth.wrapDegrees(want - animal.getYRot())) > 5.0F) {
            walk--;
            return;
        }
        if (waiting++ == 0) animal.setDinoAction(DinoAnimations.ACT_ANGLE);
        if (strike > 0) strikeOn();
        else if (waiting > 30 && (fish(1.7D) != null || waiting > next)) {
            strike = 1;
            animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CATCH);
        }
    }

    private Vec3 nose() {
        return new Vec3(water.getX() + 0.5D, water.getY() + 0.6D, water.getZ() + 0.5D);
    }

    @Nullable
    private AbstractFish fish(double r) {
        Vec3 at = nose();
        return animal.level().getEntitiesOfClass(AbstractFish.class, new AABB(at, at).inflate(r, 1.6D, r), e -> e.isAlive() && !e.hasCustomName()).stream().min(Comparator.comparingDouble(e -> e.distanceToSqr(at))).orElse(null);
    }

    private void strikeOn() {
        if (!(animal.level() instanceof ServerLevel level)) return;
        Vec3 at = nose();
        if (strike == SHUT) {
            AbstractFish fish = fish(2.3D);
            food = fish instanceof net.minecraft.world.entity.animal.Salmon ? new ItemStack(Items.SALMON) : fish != null ? new ItemStack(Items.COD) : animal.getRandom().nextFloat() < 0.6F ? new ItemStack(Items.SALMON) : ItemStack.EMPTY;
            if (fish != null) fish.discard();
            level.sendParticles(ParticleTypes.SPLASH, at.x, water.getY() + 1.0D, at.z, 50, 0.4D, 0.1D, 0.4D, 0.2D);
            animal.playSound(SoundEvents.FISHING_BOBBER_SPLASH, 0.7F, 0.7F);
        } else if (strike >= SHUT + 8 && strike <= SWALLOW && strike % 6 == 0 && !food.isEmpty()) {
            Vec3 m = animal.position().add(Vec3.directionFromRotation(0.0F, animal.yBodyRot).scale(reach())).add(0.0D, animal.getBbHeight() * 0.8D, 0.0D);
            level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, food), m.x, m.y, m.z, 6, 0.1D, 0.1D, 0.1D, 0.05D);
            level.sendParticles(ParticleTypes.FALLING_WATER, m.x, m.y, m.z, 6, 0.25D, 0.1D, 0.25D, 0.0D);
            animal.playSound(SoundEvents.GENERIC_EAT, 0.6F, 0.7F);
        }
        if (++strike > END) {
            strike = 0;
            next = waiting + 200 + animal.getRandom().nextInt(300);
            if (food.isEmpty()) return;
            food = ItemStack.EMPTY;
            animal.heal(4.0F);
            animal.fedUntil = level.getGameTime() + 4000L + animal.getRandom().nextInt(4000);
        }
    }

    @Override
    public void stop() {
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.getNavigation().stop();
        stand = null;
        strike = 0;
        wait = 400;
    }
}
