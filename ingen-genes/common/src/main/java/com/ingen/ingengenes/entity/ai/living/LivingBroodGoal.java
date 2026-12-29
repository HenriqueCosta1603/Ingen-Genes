package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;

import java.util.EnumSet;

/** 2.0.77: a python mother (LivingHabits.broods) lies coiled round her eggs and shivers to warm them. She does not eat, does not flee, and bites whoever comes within reach. */
public class LivingBroodGoal extends Goal {
    /** Ticks until they hatch: five minutes for the three months of the real ones. */
    public static final int WARMS = 6000;
    private static final double NEAR = 2.3D;
    private final GeneAnimalEntity animal;
    private final LivingHabits habits;
    private int time;
    private int strike;
    private LivingEntity foe;

    public LivingBroodGoal(GeneAnimalEntity animal, LivingHabits habits) {
        this.animal = animal;
        this.habits = habits;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public boolean canUse() {
        return animal.clutch != null && animal.onGround() && !animal.isInWater();
    }

    @Override
    public boolean canContinueToUse() {
        return animal.clutch != null && !animal.isInWater();
    }

    @Override
    public void start() {
        time = strike = 0;
        animal.setDinoSleeping(false);
        animal.getNavigation().stop();
        animal.setDinoAction(DinoAnimations.ACT_CURL);
    }

    private boolean unwelcome(LivingEntity e) {
        if (e == animal || !e.isAlive() || !EntitySelector.NO_CREATIVE_OR_SPECTATOR.test(e)) return false;
        return e instanceof Player p && !p.isShiftKeyDown() || e instanceof Monster || e == animal.getLastHurtByMob();
    }

    @Override
    public void tick() {
        time++;
        animal.getNavigation().stop();
        animal.setTarget(null);
        if (strike > 0) {
            strike--;
            if (foe != null && strike > 20) animal.faceSlowly(foe, 25.0F);
            if (strike == 40 - habits.hitTicks && foe != null && foe.isAlive() && animal.distanceTo(foe) < NEAR + 0.6D) animal.doHurtTarget(foe);
            if (strike == 22) animal.setDinoAction(DinoAnimations.ACT_CURL);
        } else if (time % 5 == 0) {
            foe = null;
            for (LivingEntity e : animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(NEAR, 1.5D, NEAR), this::unwelcome)) if (animal.distanceTo(e) < NEAR && (foe == null || animal.distanceToSqr(e) < animal.distanceToSqr(foe))) foe = e;
            if (foe != null) {
                strike = 40;
                animal.setDinoAction(DinoAnimations.ACT_NONE);
                animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
            } else if (time % 100 == 0) {
                for (LivingEntity e : animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(5.0D, 2.0D, 5.0D), this::unwelcome)) {
                    animal.playSound(net.minecraft.sounds.SoundEvents.CAT_HISS, 0.9F, 0.5F);
                    break;
                }
            }
        }
        if (animal.level() instanceof ServerLevel level && level.getGameTime() >= animal.hatchAt && strike == 0) animal.hatch(level);
    }

    @Override
    public void stop() {
        foe = null;
        if (animal.dinoAction() == DinoAnimations.ACT_CURL) animal.setDinoAction(DinoAnimations.ACT_NONE);
    }
}
