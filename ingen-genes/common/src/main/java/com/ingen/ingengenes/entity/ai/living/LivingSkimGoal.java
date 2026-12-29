package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.ai.WaterRun;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

import org.jetbrains.annotations.Nullable;
import java.util.EnumSet;

/**
 * 2.0.77: a basilisk that somebody startles rushes to the bank and on over the water, upright on its hind legs. The young get far, a heavy adult only a few
 * blocks: then it sinks, and if it is still afraid it lies on the bottom until the danger is gone. Now and then it crosses a stream without any reason.
 */
public class LivingSkimGoal extends Goal {
    private enum Step { BANK, RUN, UNDER, DONE }

    private static final double PACE = 0.13D;
    private final GeneAnimalEntity animal;
    private final double flee, far;
    private Step step = Step.DONE;
    private Vec3 bank, way;
    private double limit, run;
    private int time, wait = 200;
    private boolean scared, down;

    public LivingSkimGoal(GeneAnimalEntity animal, LivingHabits habits) {
        this.animal = animal;
        this.flee = habits.flee;
        this.far = habits.skims;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    /** Whoever comes too near: somebody who does not sneak and has nothing good in the hand, a hunter, a monster. */
    @Nullable
    private LivingEntity threat() {
        LivingEntity best = animal.getLastHurtByMob() != null && animal.tickCount - animal.getLastHurtByMobTimestamp() < 60 ? animal.getLastHurtByMob() : null;
        if (best != null) return best;
        for (LivingEntity e : animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(5.0D, 3.0D, 5.0D))) {
            if (!e.isAlive() || e == animal || best != null && best.distanceToSqr(animal) < e.distanceToSqr(animal)) continue;
            if (e instanceof Player p ? !p.isSpectator() && !p.isCreative() && !p.isShiftKeyDown() && !animal.isFood(p.getMainHandItem()) && !animal.isFood(p.getOffhandItem())
                    : e instanceof Enemy || e instanceof BaseDinoEntity d && d.getBbHeight() > 0.6F && d.getDeltaMovement().horizontalDistanceSqr() > 0.0004D) best = e;
        }
        return best;
    }

    @Override
    public boolean canUse() {
        if (!animal.onGround() || animal.isInWater() || animal.isLeashed() || animal.isPassenger() || animal.isNoGravity()) return false;
        wait--;
        LivingEntity e = (animal.tickCount + animal.getId()) % 4 < 2 ? threat() : null;
        if (e != null) {
            if (animal.isDinoSleeping() && animal.hurtTime == 0) return false;
            animal.frighten(100);
        } else if (wait > 0 || animal.isDinoSleeping() || animal.isInLove() || animal.getTarget() != null || animal.dinoAction() != DinoAnimations.ACT_NONE) return false;
        if (wait < 0) wait = 120;
        scared = e != null;
        limit = animal.isBaby() ? far * 2.6D : far * (0.8D + 0.4D * animal.getRandom().nextDouble());
        return find(e == null ? null : animal.position().subtract(e.position()).multiply(1.0D, 0.0D, 1.0D).normalize());
    }

    /** The direction in which open water begins soon and goes on for long; away from what comes. */
    private boolean find(@Nullable Vec3 away) {
        double best = -99.0D, turn = animal.getRandom().nextDouble() * Math.PI;
        for (int i = 0; i < 24; i++) {
            double a = turn + i * Math.PI / 12.0D, dx = Math.cos(a), dz = Math.sin(a), side = away == null ? 0.0D : dx * away.x + dz * away.z;
            if (away != null && side < -0.35D) continue;
            double y = animal.getY();
            int first = -1, wide = 0;
            for (int d = 1; d <= (scared ? 12 : 9) + (first < 0 ? 0 : 14); d++) {
                double x = animal.getX() + dx * d, z = animal.getZ() + dz * d, top = Double.NaN;
                for (int h = 1; h >= -2 && Double.isNaN(top); h--) if (first < 0 || Math.abs(y - animal.getY() - h) < 1.2D) top = WaterRun.surface(animal.level(), x, animal.getY() + h, z);
                if (Double.isNaN(top)) {
                    if (first >= 0) break;
                    continue;
                }
                if (first < 0) {
                    first = d;
                    y = top;
                }
                wide++;
            }
            if (first < 0 || wide < 3) continue;
            double worth = Math.min(wide, scared ? 9 : limit) - first * 0.8D + side * 3.0D - (!scared && wide > limit ? 20.0D : 0.0D); // for fun only where it gets across
            if (worth <= best) continue;
            best = worth;
            way = new Vec3(dx, 0.0D, dz);
            bank = new Vec3(animal.getX() + dx * (first - 0.6D), y, animal.getZ() + dz * (first - 0.6D));
        }
        return best > (scared ? -9.0D : 0.0D);
    }

    @Override
    public void start() {
        time = 0;
        run = 0.0D;
        down = false;
        step = Step.BANK;
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.getNavigation().moveTo(bank.x, bank.y, bank.z, flee);
    }

    @Override
    public boolean canContinueToUse() { return step != Step.DONE && !animal.isLeashed() && !animal.isPassenger(); }

    @Override
    public void tick() {
        time++;
        if (step == Step.BANK) {
            double d = Math.hypot(bank.x - animal.getX(), bank.z - animal.getZ());
            if (animal.isInWater() || !Double.isNaN(WaterRun.surface(animal.level(), animal.getX() + way.x * 0.5D, animal.getY(), animal.getZ() + way.z * 0.5D)) || d < 0.8D) {
                animal.getNavigation().stop();
                step = Step.RUN;
                time = 0;
                animal.skimming = true;
            } else if (time > 160) step = Step.DONE;
            else if (animal.getNavigation().isDone()) animal.getMoveControl().setWantedPosition(bank.x, bank.y, bank.z, flee);
            return;
        }
        if (step == Step.RUN) {
            float yaw = (float) Math.toDegrees(Math.atan2(-way.x, way.z));
            animal.turnTo(yaw, 40.0F);
            animal.setYHeadRot(animal.getYRot());
            double top = WaterRun.surface(animal.level(), animal.getX(), animal.getY(), animal.getZ());
            if (Double.isNaN(top)) { // still on the bank, or already across
                if (run > 0.6D || time > 24 || animal.horizontalCollision && time > 8) {
                    step = Step.DONE;
                    return;
                }
                animal.setDeltaMovement(way.x * PACE, animal.onGround() ? 0.0D : -0.1D, way.z * PACE);
                return;
            }
            run += PACE;
            if (animal.horizontalCollision && run > 0.6D) { // the other bank: up and on
                animal.setPos(animal.getX(), Math.floor(top) + 1.02D, animal.getZ());
                animal.setDeltaMovement(way.x * PACE, 0.05D, way.z * PACE);
                return;
            }
            WaterRun.stride(animal, top - 0.1D * Math.max(0.0D, run / limit - 0.6D), way.x * PACE, way.z * PACE); // deeper and deeper towards the end
            if (run < limit) return;
            if (animal.level() instanceof ServerLevel level) level.sendParticles(ParticleTypes.SPLASH, animal.getX(), top, animal.getZ(), 14, 0.12D, 0.02D, 0.12D, 0.08D);
            animal.playSound(SoundEvents.GENERIC_SPLASH, 0.3F, 1.6F);
            animal.skimming = false;
            time = 0;
            step = scared ? Step.UNDER : Step.DONE;
            return;
        }
        // on the bottom: still, eyes up; it needs no air for half an hour
        animal.under = true;
        Vec3 v = animal.getDeltaMovement();
        down |= animal.onGround();
        animal.setDeltaMovement(v.x * 0.8D, -0.07D, v.z * 0.8D);
        animal.setDinoAction(down ? DinoAnimations.ACT_REST : DinoAnimations.ACT_SWIM);
        if (time % 20 == 0 && threat() != null) time = Math.min(time, 100);
        if (time > 220 || !animal.isInWater()) step = Step.DONE;
    }

    @Override
    public void stop() {
        boolean crossed = step == Step.DONE && animal.skimming;
        step = Step.DONE;
        animal.skimming = false;
        animal.under = false;
        wait = 900 + animal.getRandom().nextInt(1500);
        if (animal.dinoAction() == DinoAnimations.ACT_REST) animal.setDinoAction(DinoAnimations.ACT_NONE);
        if (crossed) animal.getNavigation().moveTo(animal.getX() + way.x * 5.0D, animal.getY(), animal.getZ() + way.z * 5.0D, flee);
    }
}
