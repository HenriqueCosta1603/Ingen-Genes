package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.ai.goal.Goal;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/** 2.0.23: a thirsty dinosaur walks to the nearest water with open sky-ish ground next to it and drinks. */
public class DinoDrinkGoal extends Goal {
    private static final int DRINK_TICKS = 100;

    private final BaseDinoEntity dino;
    @Nullable
    private BlockPos water;
    private int drinking;
    private int timeout;

    public DinoDrinkGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        if (dino.isDinoSleeping() || dino.getTarget() != null || dino.thirst() < 50.0F) return false;
        if (dino.isInWater()) {
            water = dino.blockPosition();
            return true;
        }
        if (dino.getRandom().nextInt(reducedTickDelay(60)) != 0) return false;
        water = DinoSenses.findBlock(dino, 14, 3, 1, (pos, state) -> state.getFluidState().is(FluidTags.WATER)
                && state.getFluidState().isSource() && dino.level().getBlockState(pos.above()).isAir());
        return water != null;
    }

    @Override
    public void start() {
        drinking = 0;
        timeout = 0;
    }

    @Override
    public boolean canContinueToUse() {
        return water != null && drinking < DRINK_TICKS && timeout < 400 && dino.getTarget() == null && !dino.isDinoSleeping();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (water == null) return;
        timeout++;
        dino.getLookControl().setLookAt(water.getX() + 0.5D, water.getY() + 0.5D, water.getZ() + 0.5D);
        double dx = water.getX() + 0.5D - dino.getX(), dz = water.getZ() + 0.5D - dino.getZ();
        double reach = dino.getBbWidth() * 0.5D + 1.4D;
        if (!dino.isInWater() && dx * dx + dz * dz > reach * reach) {
            if (timeout % 10 == 1) dino.getNavigation().moveTo(water.getX() + 0.5D, water.getY() + 1, water.getZ() + 0.5D,
                    DinoSpecies.STROLL_MULT * 1.4D);
            return;
        }
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_DRINK);
        drinking++;
        if (drinking % 20 == 5) {
            dino.playSound(SoundEvents.GENERIC_DRINK, 0.5F, 0.7F + dino.getRandom().nextFloat() * 0.2F);
            if (dino.level() instanceof ServerLevel server) {
                server.sendParticles(ParticleTypes.SPLASH, water.getX() + 0.5D, water.getY() + 1.0D, water.getZ() + 0.5D,
                        5, 0.3D, 0.05D, 0.3D, 0.0D);
            }
        }
        if (drinking >= DRINK_TICKS) dino.quench();
    }

    @Override
    public void stop() {
        water = null;
        if (dino.dinoAction() == DinoAnimations.ACT_DRINK) dino.setDinoAction(DinoAnimations.ACT_NONE);
    }
}
