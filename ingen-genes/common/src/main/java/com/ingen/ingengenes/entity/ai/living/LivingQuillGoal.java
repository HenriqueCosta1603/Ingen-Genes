package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.Quills;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.targeting.TargetingConditions;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.77: the porcupine (LivingHabits.quills). It never runs far: rear to the enemy, every quill on end, and whoever stays within reach gets the rump,
 * backwards and fast. The quills stay in the flesh; an animal that has got them has had enough.
 */
public class LivingQuillGoal extends Goal {
    /** Ticks between two thrusts, and how long one of them lasts. */
    private static final int REST = 30;
    private static final int THRUST = 9;
    private final GeneAnimalEntity animal;
    private final LivingHabits habits;
    private LivingEntity target;
    private int time;
    private int thrust;
    private boolean hit;
    private int bored;

    public LivingQuillGoal(GeneAnimalEntity animal, LivingHabits habits) {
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
        if (animal.isBaby() || animal.isInWater() || !animal.onGround()) return false;
        target = animal.getTarget();
        if (!(target != null && target.isAlive() && gap() < 6.0D)) {
            target = (animal.tickCount + animal.getId()) % 5 != 0 ? null : animal.level().getNearestEntity(
                    animal.level().getEntitiesOfClass(Mob.class, animal.getBoundingBox().inflate(6.0D, 2.0D, 6.0D), m -> m.getTarget() == animal),
                    TargetingConditions.forNonCombat().ignoreInvisibilityTesting(), animal, animal.getX(), animal.getY(), animal.getZ());
        }
        return target != null;
    }

    /** From skin to skin. */
    private double gap() {
        return animal.distanceTo(target) - (animal.getBbWidth() + target.getBbWidth()) * 0.5D;
    }

    @Override
    public void start() {
        time = 0;
        thrust = -12;
        bored = 0;
        animal.setDinoSleeping(false);
        animal.getNavigation().stop();
        animal.setDinoAction(DinoAnimations.ACT_DISPLAY);
    }

    @Override
    public boolean canContinueToUse() {
        return target != null && target.isAlive() && EntitySelector.NO_CREATIVE_OR_SPECTATOR.test(target) && gap() < 8.0D && bored < 60 && time < 600;
    }

    @Override
    public void tick() {
        time++;
        animal.getNavigation().stop();
        boolean hunted = target instanceof Mob m && m.getTarget() == animal;
        bored = hunted || gap() < habits.quills * 1.5D ? 0 : bored + 1;
        animal.turnTo(animal.away(target), thrust > 0 ? 8.0F : 20.0F);
        animal.setYHeadRot(animal.getYRot());
        thrust++;
        if (thrust > THRUST) thrust = -REST;
        if (thrust == 0) {
            boolean turned = Math.abs(net.minecraft.util.Mth.wrapDegrees(animal.away(target) - animal.getYRot())) < 25.0F;
            if (!turned || gap() > habits.quills || !animal.hasLineOfSight(target)) {
                thrust = -4;
                return;
            }
            hit = false;
            animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        }
        if (thrust < 2 || hit) return;
        Vec3 way = target.position().subtract(animal.position()).multiply(1.0D, 0.0D, 1.0D);
        if (gap() > 0.15D) {
            way = way.normalize().scale(0.34D);
            animal.setDeltaMovement(way.x, animal.getDeltaMovement().y, way.z);
        }
        if (gap() < 0.45D && Math.abs(target.getY() - animal.getY()) < 1.5D) {
            hit = true;
            animal.setDeltaMovement(0.0D, animal.getDeltaMovement().y, 0.0D);
            Quills.prick(animal, target, (float) animal.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE));
            target.knockback(0.5D, animal.getX() - target.getX(), animal.getZ() - target.getZ());
            if (target instanceof Mob m && !m.getType().is(net.minecraft.tags.EntityTypeTags.UNDEAD)) animal.stench().repel(m);
            animal.setTarget(null);
            animal.setLastHurtByMob(null);
        }
    }

    @Override
    public void stop() {
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        if (target != null && animal.getTarget() == target) animal.setTarget(null);
        target = null;
    }
}
