package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.LandRandomPos;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/** 2.0.77: goes into the water now and then, swims about on the surface and comes out again (LivingHabits.swims). Frightened, it stays in. */
public class LivingSwimGoal extends Goal {
    /** Ticks of the clip in which it tips over and comes up again. */
    private static final int LENGTH = 100;
    private final GeneAnimalEntity animal;
    private final double pace;
    private int wait = 100, legs, time, dabble;
    private final boolean dabbles;

    public LivingSwimGoal(GeneAnimalEntity animal, double pace) {
        this.animal = animal;
        this.pace = pace;
        this.dabbles = com.ingen.ingengenes.entity.LivingHabits.of(animal.kind()).dabbles;
        setFlags(EnumSet.of(Flag.MOVE, Flag.JUMP));
    }

    /** The surface of water at least two blocks wide, the nearest of some tries. */
    @Nullable
    public static BlockPos water(GeneAnimalEntity animal, int range, boolean nearest) {
        BlockPos at = animal.blockPosition(), best = null;
        for (int i = 0; i < 160; i++) {
            BlockPos p = at.offset(animal.getRandom().nextInt(2 * range + 1) - range, animal.getRandom().nextInt(5) - 3, animal.getRandom().nextInt(2 * range + 1) - range);
            if (!open(animal, p) || !open(animal, p.east()) && !open(animal, p.west()) || !open(animal, p.north()) && !open(animal, p.south())) continue;
            if (!nearest && p.distSqr(at) > 9.0D) return p;
            if (best == null || p.distSqr(at) < best.distSqr(at)) best = p;
        }
        return best;
    }

    private static boolean open(GeneAnimalEntity animal, BlockPos p) {
        return animal.level().isLoaded(p) && animal.level().getFluidState(p).is(FluidTags.WATER) && animal.level().getBlockState(p.above()).isAir();
    }

    private boolean calm() {
        return animal.getTarget() == null && !animal.isInLove() && !animal.isLeashed() && !animal.isDinoSleeping();
    }

    @Override
    public boolean canUse() {
        if (!calm()) return false;
        if (animal.isInWater()) {
            legs = dabbles ? 6 + animal.getRandom().nextInt(10) : animal.frightened() ? 3 : 1;
            return true;
        }
        if (--wait > 0) return false;
        wait = 200;
        if (!dabbles && animal.getRandom().nextInt(3) != 0 || animal.isDinoFlying()) return false;
        legs = 5 + animal.getRandom().nextInt(6);
        return water(animal, 16, true) != null;
    }

    @Override
    public void start() {
        time = 0;
        dabble = 0;
        next();
    }

    private void next() {
        time = 0;
        legs--;
        BlockPos p = legs > 0 || animal.frightened() ? water(animal, animal.isInWater() ? 9 : 16, !animal.isInWater()) : null;
        if (p != null) {
            animal.getNavigation().moveTo(p.getX() + 0.5D, p.getY(), p.getZ() + 0.5D, speed());
            return;
        }
        Vec3 land = LandRandomPos.getPos(animal, 14, 5);
        if (land != null) animal.getNavigation().moveTo(land.x, land.y, land.z, speed());
    }

    /** Clumsy ashore, quick in the water. */
    private double speed() {
        return pace * (animal.isInWater() ? 2.6D : 1.0D) * (animal.frightened() ? 1.6D : 1.0D);
    }

    @Override
    public boolean canContinueToUse() {
        return calm() && (legs > 0 || animal.isInWater() || animal.getNavigation().isInProgress() && time < 300);
    }

    @Override
    public void tick() {
        if (dabble > 0) {
            dabble();
            return;
        }
        if (dabbles && time > 10 && animal.getNavigation().isDone() && animal.isInWater() && !animal.isBaby() && !animal.frightened() && animal.getRandom().nextInt(3) != 0) {
            dabble = LENGTH * (1 + animal.getRandom().nextInt(2));
            animal.getNavigation().stop();
            return;
        }
        if (++time > 300 || animal.getNavigation().isDone() && time > 10) next();
    }

    /** Tail up; it grubs about on the bottom, and now and then something tasty comes of it. */
    private void dabble() {
        dabble--;
        if (animal.frightened() || !animal.isInWater() || dabble == 0) {
            dabble = 0;
            if (animal.dinoAction() == com.ingen.ingengenes.entity.anim.DinoAnimations.ACT_DABBLE) animal.setDinoAction(com.ingen.ingengenes.entity.anim.DinoAnimations.ACT_SWIM);
            next();
            return;
        }
        animal.setDinoAction(com.ingen.ingengenes.entity.anim.DinoAnimations.ACT_DABBLE);
        animal.setDeltaMovement(animal.getDeltaMovement().multiply(0.6D, 1.0D, 0.6D));
        int at = LENGTH - 1 - dabble % LENGTH;
        if (at > LENGTH / 5 && at < LENGTH * 4 / 5 && at % 8 == 0 && animal.level() instanceof net.minecraft.server.level.ServerLevel level) {
            Vec3 f = Vec3.directionFromRotation(0.0F, animal.yBodyRot).scale(0.12D);
            double top = animal.getY() + animal.getFluidHeight(FluidTags.WATER);
            level.sendParticles(net.minecraft.core.particles.ParticleTypes.SPLASH, animal.getX() + f.x, top, animal.getZ() + f.z, 5, 0.12D, 0.0D, 0.12D, 0.05D);
            level.sendParticles(net.minecraft.core.particles.ParticleTypes.BUBBLE, animal.getX() + f.x, top - 0.25D, animal.getZ() + f.z, 3, 0.1D, 0.05D, 0.1D, 0.02D);
        }
        if (at == LENGTH - 6) {
            animal.heal(1.0F);
            animal.playSound(net.minecraft.sounds.SoundEvents.GENERIC_SPLASH, 0.15F, 1.8F);
        }
    }

    @Override
    public boolean requiresUpdateEveryTick() { return dabbles; }

    @Override
    public void stop() {
        if (animal.dinoAction() == com.ingen.ingengenes.entity.anim.DinoAnimations.ACT_DABBLE) animal.setDinoAction(com.ingen.ingengenes.entity.anim.DinoAnimations.ACT_NONE);
        animal.getNavigation().stop();
        wait = dabbles ? 200 + animal.getRandom().nextInt(400) : 800 + animal.getRandom().nextInt(1200);
    }
}
