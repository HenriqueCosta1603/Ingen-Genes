package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;

/** 2.0.23: a hungry, awake predator picks prey it can handle (DinoSenses#isPrey). Fed dinosaurs do not hunt,
 * unless their hatchlings are hungry (2.0.57). */
public class DinoPreyTargetGoal extends NearestAttackableTargetGoal<LivingEntity> {
    private final BaseDinoEntity dino;

    public DinoPreyTargetGoal(BaseDinoEntity dino) {
        super(dino, LivingEntity.class, 20, true, false, e -> DinoSenses.isPrey(dino, e) && !DinoSingGoal.deters(dino, e));
        this.dino = dino;
    }

    @Override
    public boolean canUse() {
        return (NewDinos.angles(dino.speciesId()) || NewDinos.stirs(dino.speciesId()) || NewDinos.scoops(dino.speciesId()) ? dino.hunger() >= 85.0F : dino.hungry() || dino.huntsForYoung()) // one that fishes dashes only when that failed
                && !dino.isDinoSleeping() && dino.growth() >= 0.35F && dino.huntCooldown() <= 0
                && super.canUse() && DinoSenses.findCarcass(dino, 24.0D) == null; // a free meal first
    }

    @Override
    public boolean canContinueToUse() {
        return !dino.isDinoSleeping() && super.canContinueToUse();
    }
}
