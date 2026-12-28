package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.tags.EntityTypeTags;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.74: threatens before it fights. Whoever comes too close is faced and threatened ("call", then the "display" pose); whoever leaves in time is left alone,
 * whoever stays is attacked (an animal that sees badly loses sight of whoever does not move). Somebody it remembers is met from much further away.
 */
public class LivingWarnGoal extends Goal {
    private final GeneAnimalEntity animal;
    private final LivingHabits habits;
    private LivingEntity intruder;
    private double range;
    private int time;
    private int calm;
    private int length;
    /** Ticks the intruder has not moved (LivingHabits.dimSighted). */
    private int frozen;

    public LivingWarnGoal(GeneAnimalEntity animal, LivingHabits habits) {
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
        if (calm > 0) calm--;
        if (animal.isBaby() || animal.getTarget() != null || (animal.tickCount + animal.getId()) % 10 != 0) return false;
        boolean young = !animal.level().getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(12.0D, 4.0D, 12.0D),
                o -> o.isBaby() && o.kind() == animal.kind()).isEmpty();
        double near = (young ? habits.warnRangeYoung : habits.warnRange) + animal.getBbWidth() * 0.5D;
        if (!young && habits.warnRange <= 0.0D && !habits.remembers) return false;
        LivingEntity best = null;
        double bestD = Double.MAX_VALUE;
        for (LivingEntity e : animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(16.0D, 4.0D, 16.0D))) {
            boolean grazer = habits.rattles && grazer(e);
            if (!(e instanceof Player || e instanceof Monster || grazer) || !e.isAlive() || !EntitySelector.NO_CREATIVE_OR_SPECTATOR.test(e)) continue;
            boolean foe = animal.remembers(e);
            if (e instanceof Player p && !foe && (animal.isFood(p.getMainHandItem()) || animal.isFood(p.getOffhandItem()) || p.isShiftKeyDown() && !habits.feelsHeat)) continue;
            if (habits.feelsHeat ? e.getType().is(EntityTypeTags.UNDEAD) : e.isInvisible() && !foe) continue;
            if (habits.sprays > 0.0D && e.getType().is(EntityTypeTags.UNDEAD)) continue; // they have no nose
            double d = animal.distanceTo(e);
            double r = foe ? 14.0D : grazer ? 3.0D : near;
            if (habits.dimSighted && !foe && d > animal.getBbWidth() * 0.5D + 1.5D && still(e)) continue;
            if (d > r || calm > 0 && !foe || d >= bestD || !animal.hasLineOfSight(e)) continue;
            best = e;
            bestD = d;
            range = r;
        }
        intruder = best;
        return best != null;
    }

    /** Something heavy that could tread on it. */
    private static boolean grazer(LivingEntity e) {
        return e instanceof Animal a && a.getBbWidth() >= 0.9F;
    }

    private static boolean still(LivingEntity e) {
        return e instanceof Player && e.getKnownMovement().horizontalDistanceSqr() < 1.0E-4D;
    }

    @Override
    public void start() {
        time = 0;
        frozen = 0;
        length = habits.hotRace != null && habits.hotRace == animal.getVariant() ? habits.warnTicks / 2 : habits.warnTicks;
        animal.getNavigation().stop();
        animal.callOut();
    }

    @Override
    public boolean canContinueToUse() {
        return intruder != null && intruder.isAlive() && time < (habits.rattles ? 1200 : length) && !(habits.dimSighted && frozen > 30) && animal.getTarget() == null && EntitySelector.NO_CREATIVE_OR_SPECTATOR.test(intruder)
                && animal.distanceTo(intruder) < range + 3.0D;
    }

    @Override
    public void tick() {
        time++;
        frozen = still(intruder) ? frozen + 1 : 0;
        if (habits.quills <= 0.0D) animal.getLookControl().setLookAt(intruder, 30.0F, 30.0F);
        if (habits.quills > 0.0D) animal.turnTo(animal.away(intruder), 9.0F); // the rear is the armed end
        else animal.faceSlowly(intruder, 6.0F);
        if (time == 2) animal.setDinoAction(DinoAnimations.ACT_DISPLAY);
        if (habits.rattles) {
            if (time % 19 == 0) animal.rattle();
            boolean grazer = grazer(intruder);
            if (grazer && time % 20 == 10 && intruder instanceof Animal a && !a.isLeashed() && !a.isVehicle()) { // horses and cattle know the sound and go round
                Vec3 away = DefaultRandomPos.getPosAway(a, 10, 4, animal.position());
                if (away != null) a.getNavigation().moveTo(away.x, away.y, away.z, 1.2D);
            }
            if (!grazer && time > 15 && animal.distanceTo(intruder) < 1.9D) animal.setTarget(intruder);
            return;
        }
        if (time >= length && animal.distanceTo(intruder) < range * 0.67D) {
            animal.setTarget(intruder);
        }
    }

    @Override
    public void stop() {
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        calm = habits.rattles ? 40 : 100;
        intruder = null;
    }
}
