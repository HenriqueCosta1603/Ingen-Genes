package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.LandRandomPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/** 2.0.78: drops on its belly and slides over snow and ice, pushed by the feet (LivingHabits.slides); the others come after it in a line. */
public class LivingSlideGoal extends Goal {
    private final GeneAnimalEntity animal;
    private final double pace;
    private int wait = 60, time, off;
    private Vec3 to;

    public LivingSlideGoal(GeneAnimalEntity animal, double pace) {
        this.animal = animal;
        this.pace = pace;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    private static boolean slick(BlockState s) {
        return s.is(BlockTags.ICE) || s.is(BlockTags.SNOW);
    }

    /** Snow or ice under it, also a thin layer. */
    public static boolean slick(Entity e) {
        BlockPos p = BlockPos.containing(e.getX(), e.getY() + 0.05D, e.getZ());
        return slick(e.level().getBlockState(p)) || slick(e.level().getBlockState(p.below()));
    }

    private boolean calm() {
        return animal.getTarget() == null && !animal.isInLove() && !animal.isLeashed() && !animal.isPassenger() && !animal.isInWater() && !animal.isDinoSleeping();
    }

    @Override
    public boolean canUse() {
        if (animal.slideTo != null) {
            if (animal.tickCount < animal.slideAt) return false;
            to = animal.slideTo;
            animal.slideTo = null;
            return calm() && animal.onGround() && slick(animal) && to.distanceToSqr(animal.position()) > 9.0D;
        }
        if (--wait > 0) return false;
        wait = 60;
        if (!calm() || !animal.onGround() || !slick(animal) || animal.dinoAction() != DinoAnimations.ACT_NONE || animal.getRandom().nextInt(4) != 0) return false;
        for (int i = 0; i < 8; i++) {
            Vec3 p = LandRandomPos.getPos(animal, 18, 5);
            if (p == null || p.distanceToSqr(animal.position()) < 49.0D) continue;
            BlockPos b = BlockPos.containing(p);
            if (!slick(animal.level().getBlockState(b)) && !slick(animal.level().getBlockState(b.below()))) continue;
            to = p;
            int n = 0;
            for (GeneAnimalEntity o : animal.level().getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(9.0D, 3.0D, 9.0D), o -> o != animal && o.kind() == animal.kind() && o.slideTo == null && o.dinoAction() == DinoAnimations.ACT_NONE)) {
                o.slideTo = p;
                o.slideAt = o.tickCount + 14 + 12 * n++;
            }
            return true;
        }
        return false;
    }

    @Override
    public void start() {
        time = off = 0;
        animal.setDinoAction(DinoAnimations.ACT_SLIDE);
        animal.getNavigation().moveTo(to.x, to.y, to.z, pace);
        animal.playSound(SoundEvents.SNOW_PLACE, 0.7F, 0.8F);
    }

    @Override
    public boolean canContinueToUse() { return calm() && time < 260 && off < 6 && animal.getNavigation().isInProgress(); }

    @Override
    public void tick() {
        time++;
        off = slick(animal) || !animal.onGround() ? 0 : off + 1;
        if (time % 4 != 0 || !(animal.level() instanceof ServerLevel level) || animal.getDeltaMovement().horizontalDistanceSqr() < 0.002D) return;
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SNOW_BLOCK.defaultBlockState()), animal.getX(), animal.getY() + 0.05D, animal.getZ(), 3, 0.15D, 0.02D, 0.15D, 0.02D);
        if (time % 12 == 0) animal.playSound(SoundEvents.SNOW_STEP, 0.4F, 0.7F);
    }

    @Override
    public void stop() {
        if (animal.dinoAction() == DinoAnimations.ACT_SLIDE) animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.getNavigation().stop();
        wait = 300 + animal.getRandom().nextInt(500);
    }
}
