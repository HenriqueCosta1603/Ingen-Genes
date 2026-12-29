package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.77: glass frogs (LivingHabits.hangs) leap up to the underside of a leaf and hold on there, upside down: asleep from morning to dusk, and by night the males now and then, to call.
 * A father with eggs stays with them until they hatch.
 */
public class LivingLeafGoal extends Goal {
    private enum Step { WALK, LEAP, HANG, DONE }

    private static final int FLIES = 12, HIGH = 5;
    private final GeneAnimalEntity animal;
    private final LivingHabits habits;
    private int wait = 40;
    private Step step = Step.DONE;
    private int time;
    private boolean calls;
    /** The leaf, and the free block on the ground below it. */
    private BlockPos leaf;
    private BlockPos foot;
    private Vec3 from = Vec3.ZERO;

    public LivingLeafGoal(GeneAnimalEntity animal, LivingHabits habits) {
        this.animal = animal;
        this.habits = habits;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private boolean calm() {
        return animal.hurtTime == 0 && !animal.isInLove() && !animal.isLeashed() && !animal.isInWater() && animal.rival == null && !animal.isPassenger();
    }

    private boolean day() {
        long t = animal.level().getDayTime() % 24000L;
        return t > 1000L && t < 11800L;
    }

    @Override
    public boolean canUse() {
        if (--wait > 0) return false;
        wait = 50;
        calls = !day() && animal.clutch == null;
        if (calls && (!animal.isMale() || animal.isBaby() || animal.getRandom().nextInt(12) != 0)) return false;
        if (!calm() || !animal.onGround() || animal.dinoAction() != DinoAnimations.ACT_NONE) return false;
        BlockPos at = animal.blockPosition();
        leaf = null;
        double best = Double.MAX_VALUE;
        for (int i = 0; i < 400; i++) {
            BlockPos p = at.offset(animal.getRandom().nextInt(17) - 8, animal.getRandom().nextInt(HIGH + 2), animal.getRandom().nextInt(17) - 8);
            if (!leaf(p) || !free(p.below())) continue;
            BlockPos f = p.below();
            while (p.getY() - f.getY() < HIGH && free(f.below())) f = f.below();
            if (free(f.below()) || !animal.level().getFluidState(f.below()).isEmpty()) continue;
            double d = f.distSqr(at) + (p.getY() - f.getY());
            if (d >= best) continue;
            best = d;
            leaf = p;
            foot = f;
        }
        return leaf != null;
    }

    private boolean leaf(BlockPos p) {
        return animal.level().getBlockState(p).is(BlockTags.LEAVES);
    }

    private boolean free(BlockPos p) {
        Level level = animal.level();
        return level.getBlockState(p).getCollisionShape(level, p).isEmpty() && level.getFluidState(p).isEmpty();
    }

    private Vec3 hold() {
        return new Vec3(leaf.getX() + 0.5D, leaf.getY() - animal.getBbHeight() - 0.004D, leaf.getZ() + 0.5D);
    }

    @Override
    public void start() {
        time = 0;
        Path path = animal.getNavigation().createPath(foot, 0);
        step = path != null && path.canReach() ? Step.WALK : Step.DONE;
        if (step == Step.WALK) animal.getNavigation().moveTo(path, habits.hops);
        else wait = 200;
    }

    @Override
    public boolean canContinueToUse() {
        return step != Step.DONE && calm() && leaf(leaf);
    }

    @Override
    public void tick() {
        time++;
        if (step == Step.WALK) {
            double dx = foot.getX() + 0.5D - animal.getX(), dz = foot.getZ() + 0.5D - animal.getZ();
            if (time > 900) step = Step.DONE;
            else if (dx * dx + dz * dz < 0.2D && animal.onGround()) {
                animal.getNavigation().stop();
                from = animal.position();
                animal.setNoGravity(true);
                animal.playSound(SoundEvents.FROG_LONG_JUMP, 0.35F, 1.7F);
                step = Step.LEAP;
                time = 0;
            } else if (animal.getNavigation().isDone()) {
                if (dx * dx + dz * dz > 4.0D) step = Step.DONE;
                else animal.getMoveControl().setWantedPosition(foot.getX() + 0.5D, foot.getY(), foot.getZ() + 0.5D, habits.hops);
            }
            return;
        }
        Vec3 h = hold();
        animal.setDeltaMovement(Vec3.ZERO);
        if (step == Step.LEAP) {
            double k = time / (double) FLIES, up = 1.0D - (1.0D - k) * (1.0D - k);
            animal.setPos(from.x + (h.x - from.x) * k, from.y + (h.y - from.y) * up, from.z + (h.z - from.z) * k);
            if (time < FLIES) return;
            animal.playSound(SoundEvents.AZALEA_LEAVES_STEP, 0.5F, 1.4F);
            step = Step.HANG;
            time = 0;
            animal.setDinoAction(DinoAnimations.ACT_HANG);
        }
        animal.setPos(h.x, h.y, h.z);
        animal.setXRot(0.0F);
        animal.yBodyRot = animal.yHeadRot = animal.getYRot();
        boolean eggs = animal.clutch != null;
        if (day()) {
            calls = false;
            if (time > 100 && !animal.isDinoSleeping()) animal.setDinoSleeping(true);
        } else {
            if (animal.isDinoSleeping()) {
                animal.setDinoSleeping(false);
                time = 0;
            }
            if (!eggs && time > (calls ? 1600 : 100 + animal.getId() % 300)) step = Step.DONE;
        }
    }

    @Override
    public void stop() {
        if (step == Step.HANG || animal.dinoAction() == DinoAnimations.ACT_HANG) wait = 300;
        step = Step.DONE;
        animal.setNoGravity(false);
        animal.setDinoSleeping(false);
        if (animal.dinoAction() == DinoAnimations.ACT_HANG) animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.getNavigation().stop();
    }
}
