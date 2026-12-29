package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.monster.Endermite;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.monster.Silverfish;
import net.minecraft.world.entity.player.Player;

import java.util.EnumSet;

/**
 * 2.0.74: rolls into a ball of scales (LivingHabits.rollsUp) when it is hurt or something dangerous comes near, instead of running away. Whoever hunts it
 * finds no hold and gives up; it opens again once nobody dangerous has been around for a while. GeneAnimalEntity.hurt turns the blows away.
 */
public class LivingCurlGoal extends Goal {
    private static final double NEAR = 5.0D;
    private final GeneAnimalEntity animal;
    private int wait;
    private int time;
    private int calm;

    public LivingCurlGoal(GeneAnimalEntity animal) {
        this.animal = animal;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private boolean hurtNow() {
        return animal.getLastHurtByMob() != null && animal.tickCount - animal.getLastHurtByMobTimestamp() < 40;
    }

    /** Something it is afraid of: whoever hunts it, monsters, meat eaters large enough, and a player who comes running. */
    private boolean dangerous(LivingEntity e) {
        if (e == animal || !e.isAlive()) return false;
        if (e instanceof Player p) return !p.isCreative() && !p.isSpectator() && p.isSprinting();
        if (e instanceof Mob m && m.getTarget() == animal) return true;
        if (e instanceof Enemy) return !(e instanceof Silverfish || e instanceof Endermite) && !(e instanceof Mob m && m.isNoAi());
        if (e instanceof BaseDinoEntity d) return !d.isBaby() && !d.isDinoSleeping() && d.carnivore() && d.getBbWidth() > animal.getBbWidth();
        return e instanceof GeneAnimalEntity g && !g.isBaby() && !g.isDinoSleeping() && g.kind().damage >= 5.0D && "carnivore_food".equals(g.kind().foodTag);
    }

    private boolean danger() {
        return hurtNow() || !animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(NEAR, 3.0D, NEAR), e -> dangerous(e) && animal.hasLineOfSight(e)).isEmpty();
    }

    @Override
    public boolean canUse() {
        if (!animal.onGround() || animal.isInWater() || animal.isNoGravity() || animal.isPassenger()) return false;
        if (hurtNow()) return true;
        if (--wait > 0) return false;
        wait = 5;
        return danger();
    }

    @Override
    public void start() {
        time = 0;
        calm = 100;
        animal.setDinoSleeping(false);
        animal.getNavigation().stop();
        animal.setDinoAction(DinoAnimations.ACT_CURL);
        animal.playSound(SoundEvents.ARMADILLO_ROLL, 1.0F, animal.isBaby() ? 1.4F : 1.0F);
    }

    @Override
    public boolean canContinueToUse() {
        return calm > 0 && !animal.isInWater() && !animal.isPassenger();
    }

    @Override
    public void tick() {
        time++;
        calm--;
        animal.getNavigation().stop();
        animal.frighten(60);
        if (time % 10 == 0 && danger()) calm = 100;
        if (time == 12) animal.hiss();
        if (time >= 40 && time % 20 == 0) {
            for (Mob m : animal.level().getEntitiesOfClass(Mob.class, animal.getBoundingBox().inflate(16.0D, 6.0D, 16.0D), o -> o.getTarget() == animal)) {
                animal.loseInterest(m);
            }
        }
    }

    @Override
    public void stop() {
        if (animal.dinoAction() == DinoAnimations.ACT_CURL) animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.playSound(SoundEvents.ARMADILLO_UNROLL_FINISH, 0.8F, animal.isBaby() ? 1.4F : 1.0F);
        wait = 20;
    }
}
