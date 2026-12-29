package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;

/** 2.0.74: melee attack whose damage falls when the blow of the clip lands, not when it begins. */
public class LivingStrikeGoal extends MeleeAttackGoal {
    private final GeneAnimalEntity animal;
    private final int hitTicks;
    private int windup = -1;
    private int chase;

    public LivingStrikeGoal(GeneAnimalEntity animal, double speed, int hitTicks) {
        super(animal, speed, false);
        this.animal = animal;
        this.hitTicks = hitTicks;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    /** The vanilla goal ends as soon as the path does, so a blow begun next to the target would never land. */
    @Override
    public boolean canContinueToUse() {
        LivingEntity target = animal.getTarget();
        return target != null && target.isAlive() && EntitySelector.NO_CREATIVE_OR_SPECTATOR.test(target)
                && animal.isWithinRestriction(target.blockPosition());
    }

    @Override
    public void start() {
        super.start();
        windup = -1;
        chase = 0;
    }

    /** In reach of horn or trunk (LivingHabits.reach). */
    private boolean near(LivingEntity target) {
        double reach = LivingHabits.of(animal.kind()).reach;
        return reach > 0.0D && Math.abs(target.getY() - animal.getY()) < 2.0D && animal.distanceTo(target) < reach * animal.getScale() * animal.getAgeScale() + target.getBbWidth() * 0.5D;
    }

    @Override
    protected boolean canPerformAttack(LivingEntity target) {
        return super.canPerformAttack(target) || isTimeToAttack() && near(target) && animal.getSensing().hasLineOfSight(target);
    }

    @Override
    public void tick() {
        super.tick();
        if (animal.getTarget() != null && near(animal.getTarget())) {
            animal.getNavigation().stop();
            animal.faceSlowly(animal.getTarget(), 12.0F);
        }
        LivingEntity target = animal.getTarget();
        if (target == null) return;
        if (windup >= 0 && windup-- == 0 && animal.distanceTo(target) < animal.getBbWidth() * 0.5F + target.getBbWidth() * 0.5F + (float) Math.max(2.2D, LivingHabits.of(animal.kind()).reach - animal.getBbWidth() * 0.5D) * animal.getScale()) {
            animal.doHurtTarget(target);
            if (LivingHabits.of(animal.kind()).timid) {
                animal.setTarget(null); // one kick, then off it goes
                if (!LivingHabits.of(animal.kind()).rattles) animal.runFrom(target);
                return;
            }
        }
        // the path of a very wide body can end a step short of the target: it walks the last step straight on
        if (windup < 0 && animal.getNavigation().isDone() && !near(target) && !animal.isWithinMeleeAttackRange(target)) {
            animal.getMoveControl().setWantedPosition(target.getX(), target.getY(), target.getZ(), 1.0D);
        }
        if (LivingHabits.of(animal.kind()).venom > 0 && animal.distanceTo(target) > (LivingHabits.of(animal.kind()).rattles ? 2.6F : 6.5F)) { // a snake defends itself, it never gives chase
            animal.setTarget(null);
            return;
        }
        if (++chase > 300 && animal.distanceTo(target) > 8.0F) animal.setTarget(null); // gives up a chase that leads nowhere
    }

    @Override
    protected void checkAndPerformAttack(LivingEntity target) {
        if (windup < 0 && canPerformAttack(target)) {
            resetAttackCooldown();
            windup = hitTicks;
            animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        }
    }
}
