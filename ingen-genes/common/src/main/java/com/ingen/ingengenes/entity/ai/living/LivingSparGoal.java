package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.74: two adult males of a kind measure their strength, without wounds. One walks up to the other, both take their places (LivingHabits.spar) and play the clip "spar"
 * at the same time; then the weaker one walks off. Ends at once when either is hurt, falls in love or gets a real enemy.
 */
public class LivingSparGoal extends Goal {
    private static final int CLIP = 100;
    private static final int ROUNDS = 4;
    private final GeneAnimalEntity animal;
    private final LivingHabits habits;
    private boolean leader;
    private int walk;
    private int time;
    private int wait = 200;

    public LivingSparGoal(GeneAnimalEntity animal, LivingHabits habits) {
        this.animal = animal;
        this.habits = habits;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private static boolean ready(GeneAnimalEntity a) {
        return a.isAlive() && a.isMale() && !a.isBaby() && a.getTarget() == null && a.hurtTime == 0 && !a.isInLove() && a.onGround() && !a.isInWater() && !a.isDinoSleeping()
                && !a.isLeashed();
    }

    @Override
    public boolean canUse() {
        if (animal.rival != null) {
            if (animal.rival.rival == animal && ready(animal) && ready(animal.rival)) {
                leader = false;
                return true;
            }
            animal.rival = null;
        }
        if (--wait > 0) return false;
        wait = 40;
        if (!ready(animal) || animal.dinoAction() != DinoAnimations.ACT_NONE || animal.getRandom().nextInt(12) != 0) return false;
        for (GeneAnimalEntity o : animal.level().getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(10.0D, 2.0D, 10.0D),
                o -> o != animal && o.kind() == animal.kind() && o.rival == null && ready(o) && o.dinoAction() == DinoAnimations.ACT_NONE)) {
            animal.rival = o;
            o.rival = animal;
            leader = true;
            return true;
        }
        return false;
    }

    @Override
    public void start() {
        time = 0;
        walk = habits.pace < 0.5D ? 900 : 240;
        animal.getNavigation().stop();
    }

    @Override
    public boolean canContinueToUse() {
        GeneAnimalEntity r = animal.rival;
        return r != null && r.rival == animal && ready(animal) && ready(r) && time < CLIP * ROUNDS && walk > 0 && animal.distanceTo(r) < 14.0F;
    }

    private double speed() {
        return habits.pace < 0.5D ? habits.pace * 1.5D : 1.0D;
    }

    /** Where the leader stands: on the straight line between the two, so that it never pushes the other one about. */
    private Vec3 place(GeneAnimalEntity other) {
        double gap = habits.sparGap * (animal.getScale() + other.getScale()) * 0.5D;
        return other.position().add(new Vec3(animal.getX() - other.getX(), 0.0D, animal.getZ() - other.getZ()).normalize().scale(gap));
    }

    /** The way somebody has to look so that the rival is at its right hand, or before it. */
    private float stance(GeneAnimalEntity a, GeneAnimalEntity rival) {
        float to = (float) (net.minecraft.util.Mth.atan2(rival.getZ() - a.getZ(), rival.getX() - a.getX()) * net.minecraft.util.Mth.RAD_TO_DEG) - 90.0F;
        return habits.spar == LivingHabits.Spar.SIDE ? to - 90.0F : to;
    }

    private static boolean turned(GeneAnimalEntity a, float want) {
        return Math.abs(net.minecraft.util.Mth.wrapDegrees(want - a.getYRot())) < 6.0F;
    }

    @Override
    public void tick() {
        GeneAnimalEntity r = animal.rival;
        if (r == null) return;
        if (time > 0) { // both fight; each counts for itself
            time++;
            for (int hit : habits.sparHits) {
                if (leader && time % CLIP == hit) animal.playSound(SoundEvents.PLAYER_ATTACK_KNOCKBACK, 0.7F, 0.6F + animal.getRandom().nextFloat() * 0.1F);
            }
            return;
        }
        walk--;
        if (!leader) { // stands and turns, begin() starts it
            if (animal.distanceTo(r) < Math.max(5.0D, habits.sparGap + 2.0D)) animal.turnTo(stance(animal, r), 5.0F);
            return;
        }
        Vec3 to = place(r);
        double dx = to.x - animal.getX(), dz = to.z - animal.getZ(), d = Math.sqrt(dx * dx + dz * dz);
        if (d > 1.0D) {
            if (d > 3.0D) {
                if (walk % 10 == 0) animal.getNavigation().moveTo(to.x, to.y, to.z, speed());
            } else { // a path of such a wide body ends too early
                animal.getNavigation().stop();
                animal.getMoveControl().setWantedPosition(to.x, to.y, to.z, speed());
            }
            return;
        }
        animal.getNavigation().stop();
        float want = stance(animal, r);
        animal.turnTo(want, 5.0F);
        if (d > 0.08D) { // the last steps sideways, slowly
            double k = Math.min(0.05D, d) / d;
            animal.move(net.minecraft.world.entity.MoverType.SELF, new Vec3(dx * k, 0.0D, dz * k));
        }
        if (d < 0.25D && turned(animal, want) && turned(r, stance(r, animal))) {
            begin();
            r.beginSpar();
        }
    }

    /** Both clips begin in the same tick. */
    public void begin() {
        time = 1;
        animal.setDinoAction(DinoAnimations.ACT_SPAR);
    }

    @Override
    public void stop() {
        GeneAnimalEntity r = animal.rival;
        boolean fought = time > 0;
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.rival = null;
        wait = 2400 + animal.getRandom().nextInt(2400);
        if (fought && !leader && r != null) { // concedes
            animal.runFrom(r);
            animal.sulk(400);
        }
        time = 0;
    }
}
