package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/** 2.0.74: grazing, drinking, dust baths and looking round, each with its own clip (LivingHabits.pastimes). Stops at once when something happens. */
public class LivingPastimeGoal extends Goal {
    private final GeneAnimalEntity animal;
    private final LivingHabits habits;
    private LivingHabits.Pastime pastime;
    private int left;
    private int wait = 100;

    public LivingPastimeGoal(GeneAnimalEntity animal, LivingHabits habits) {
        this.animal = animal;
        this.habits = habits;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private boolean calm() {
        return animal.getTarget() == null && !animal.isInLove() && animal.onGround() && !animal.isInWater() && animal.hurtTime == 0
                && animal.dinoAction() != DinoAnimations.ACT_DISPLAY;
    }

    @Override
    public boolean canUse() {
        if (--wait > 0) return false;
        wait = 40;
        if (!calm() || animal.getNavigation().isInProgress()) return false;
        int sum = 0;
        for (LivingHabits.Pastime p : habits.pastimes) if (fits(p)) sum += p.weight();
        if (sum == 0) return false;
        int pick = animal.getRandom().nextInt(sum);
        for (LivingHabits.Pastime p : habits.pastimes) {
            if (!fits(p) || (pick -= p.weight()) >= 0) continue;
            pastime = p;
            return true;
        }
        return false;
    }

    /** The block in front of the feet: that is where mouth or trunk go down. */
    private BlockPos front() {
        Vec3 f = Vec3.directionFromRotation(0.0F, animal.yBodyRot).scale(animal.getBbWidth() * 0.5D + 0.8D * animal.getScale());
        return BlockPos.containing(animal.getX() + f.x, animal.getY() - 0.5D, animal.getZ() + f.z);
    }

    private boolean fits(LivingHabits.Pastime p) {
        BlockPos pos = front();
        BlockState ground = animal.level().getBlockState(pos);
        return switch (p.place()) {
            case ANY -> true;
            case GRASS -> ground.is(net.minecraft.world.level.block.Blocks.GRASS_BLOCK) || ground.is(net.minecraft.world.level.block.Blocks.PODZOL);
            case EARTH -> ground.is(BlockTags.DIRT) || ground.is(BlockTags.SAND);
            case WATER -> animal.level().getFluidState(pos).is(FluidTags.WATER);
        };
    }

    @Override
    public void start() {
        left = pastime.ticks();
        animal.getNavigation().stop();
        animal.setDinoAction(pastime.act());
    }

    @Override
    public boolean canContinueToUse() {
        return left > 0 && calm();
    }

    @Override
    public void tick() {
        left--;
        int t = pastime.ticks() - left;
        if (pastime.act() == DinoAnimations.ACT_DUSTBATH) dust((t - DinoAnimations.BLEND) % 100);
        if (pastime.act() == DinoAnimations.ACT_EAT && (t - DinoAnimations.BLEND) % 112 == 20) animal.playSound(SoundEvents.GRASS_BREAK, 0.8F, 0.7F);
        if (pastime.act() == DinoAnimations.ACT_DRINK && t % 100 == 60) animal.playSound(SoundEvents.GENERIC_DRINK, 0.7F, 0.6F);
    }

    /** scoops at tick 20, lets go at 52 to 62: the earth it stands on rains down on its back */
    private void dust(int t) {
        if (!(animal.level() instanceof ServerLevel level)) return;
        BlockState ground = level.getBlockState(front());
        if (ground.isAir()) return;
        BlockParticleOption grains = new BlockParticleOption(ParticleTypes.BLOCK, ground);
        Vec3 f = Vec3.directionFromRotation(0.0F, animal.yBodyRot);
        double s = animal.getScale() * animal.getAgeScale();
        if (t == 12 || t == 26) {
            level.sendParticles(grains, animal.getX() + f.x * 2.9D * s, animal.getY() + 0.1D, animal.getZ() + f.z * 2.9D * s, 12, 0.2D, 0.05D, 0.2D, 0.05D);
            animal.playSound(SoundEvents.SAND_HIT, 0.8F, 0.6F);
        } else if (t >= 52 && t <= 62 && t % 2 == 0) {
            float k = (t - 52) / 10.0F;
            double ahead = Mth.lerp(k, 2.2D, 0.2D) * s;
            level.sendParticles(grains, animal.getX() + f.x * ahead, animal.getY() + 3.3D * s, animal.getZ() + f.z * ahead, 22, 0.5D * s, 0.15D, 0.5D * s, 0.02D);
            if (t == 54) animal.playSound(SoundEvents.SAND_FALL, 1.0F, 0.7F);
        }
    }

    @Override
    public void stop() {
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        wait = 160 + animal.getRandom().nextInt(300);
        pastime = null;
    }
}
