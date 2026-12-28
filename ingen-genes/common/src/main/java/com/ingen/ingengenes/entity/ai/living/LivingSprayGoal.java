package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.Stench;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.77: the skunk (LivingHabits.sprays). Tail straight up it turns its rear to the enemy, looks back over the shoulder and sprays; then it walks off.
 * It does so to whoever did not heed the threat (LivingWarnGoal), bit it, or comes to eat it.
 */
public class LivingSprayGoal extends Goal {
    /** Ticks of the "spit" clip, and the one at which the musk leaves. */
    private static final int CLIP = 24;
    private static final int LEAVES = 10;
    private static final int TURN = 9;
    private final GeneAnimalEntity animal;
    private final LivingHabits habits;
    private LivingEntity target;
    private int time;

    public LivingSprayGoal(GeneAnimalEntity animal, LivingHabits habits) {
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
        if (animal.isBaby() || animal.isInWater() || !animal.onGround() || !animal.stench().ready()) return false;
        target = animal.getTarget();
        if (!worthIt(target)) {
            target = (animal.tickCount + animal.getId()) % 5 != 0 ? null : animal.level().getNearestEntity(
                    animal.level().getEntitiesOfClass(Mob.class, animal.getBoundingBox().inflate(habits.sprays, 2.0D, habits.sprays), m -> m.getTarget() == animal && worthIt(m)),
                    net.minecraft.world.entity.ai.targeting.TargetingConditions.forNonCombat().ignoreInvisibilityTesting(), animal, animal.getX(), animal.getY(), animal.getZ());
        }
        return target != null;
    }

    private boolean worthIt(LivingEntity e) {
        return e != null && e.isAlive() && Stench.smells(e) && (habits.mobs == null || !habits.mobs.test(e)) && gap(e) < habits.sprays - 0.5D && animal.hasLineOfSight(e);
    }

    /** From skin to skin: the middle of a big one is far away. */
    private double gap(LivingEntity e) {
        return animal.distanceTo(e) - e.getBbWidth() * 0.5D;
    }

    @Override
    public void start() {
        time = 0;
        animal.setDinoSleeping(false);
        animal.getNavigation().stop();
        animal.setDinoAction(DinoAnimations.ACT_DISPLAY);
    }

    @Override
    public boolean canContinueToUse() {
        return target != null && target.isAlive() && time < TURN + CLIP && EntitySelector.NO_CREATIVE_OR_SPECTATOR.test(target);
    }

    @Override
    public void tick() {
        time++;
        animal.getNavigation().stop();
        if (time < TURN + LEAVES) { // the rear towards it
            float want = (float) (Mth.atan2(target.getZ() - animal.getZ(), target.getX() - animal.getX()) * Mth.RAD_TO_DEG) + 90.0F;
            float yaw = Mth.approachDegrees(animal.yBodyRot, want, 22.0F);
            animal.setYRot(yaw);
            animal.yBodyRot = animal.yHeadRot = yaw;
        }
        if (time == TURN) animal.setDinoAction(DinoAnimations.ACT_SPIT);
        if (time == TURN + LEAVES) {
            double s = animal.getScale();
            Vec3 from = animal.position().subtract(Vec3.directionFromRotation(0.0F, animal.yBodyRot).scale(0.15D * s)).add(0.0D, 0.2D * s, 0.0D);
            Vec3 way = target.getEyePosition().subtract(from);
            double level = Math.max(0.3D, way.horizontalDistance());
            way = new Vec3(way.x, Mth.clamp(way.y, -0.4D * level, 0.6D * level), way.z).normalize();
            animal.stench().spray(from, way, habits.sprays);
        }
    }

    @Override
    public void stop() {
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        if (target != null && time >= TURN + LEAVES) {
            animal.setTarget(null);
            animal.setLastHurtByMob(null);
            animal.runFrom(target);
        }
        target = null;
    }
}
