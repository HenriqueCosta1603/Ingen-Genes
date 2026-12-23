package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

/**
 * Hunts as a family (Yutyrannus, NewDinos.drives): the lightest one goes round the prey in a wide circle, the others creep closer and lie in
 * wait. From the far side the first one roars, and the prey runs from it straight to the others. Then DinoHuntGoal takes over. Three animals of
 * different ages were found together (Xu et al. 2012); that they hunted together, and how, is a guess after lions and Harris's hawks.
 */
public class DinoDriveGoal extends Goal {
    /** The hunt that all the members share. */
    public static final class Plan {
        private final LivingEntity prey;
        private final BaseDinoEntity driver;
        private final List<BaseDinoEntity> waiting;
        private final long began;
        private long roared = -1L;

        private Plan(LivingEntity prey, BaseDinoEntity driver, List<BaseDinoEntity> waiting) {
            this.prey = prey;
            this.driver = driver;
            this.waiting = waiting;
            this.began = prey.level().getGameTime();
        }

        public boolean secret() {
            return roared < 0L && prey.isAlive() && prey.level().getGameTime() - began < LASTS;
        }

        public boolean against(@Nullable LivingEntity target) {
            return target == prey;
        }
    }

    private static final int LASTS = 600;
    /** Outside the distance at which a crouched hunter may be noticed (DinoFleeGoal). */
    private static final double RING = 13.5D;

    private final BaseDinoEntity dino;
    @Nullable
    private Plan released;
    private int ticks;

    public DinoDriveGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private static boolean fit(BaseDinoEntity d) {
        return d.isAlive() && d.growth() >= 0.5F && !d.isDinoSleeping() && d.huntCooldown() <= 0 && d.expelledTicks() <= 0 && !d.isLeashed() && !d.isHeld() && !d.isInWater();
    }

    @Override
    public boolean canUse() {
        LivingEntity prey = dino.getTarget();
        if (prey == null || !prey.isAlive() || prey instanceof Player || prey == dino.getLastHurtByMob() || !fit(dino)) return false;
        Plan plan = dino.drive();
        if (plan != null && plan.against(prey)) return plan != released;
        double gap = dino.distanceToSqr(prey);
        if (gap < 64.0D || gap > 1024.0D) return false;
        List<BaseDinoEntity> group = new ArrayList<>();
        for (BaseDinoEntity m : DinoSenses.mates(dino, 28.0D)) {
            if (fit(m) && (m.getTarget() == null || m.getTarget() == prey) && (m.drive() == null || !m.drive().secret())) group.add(m);
        }
        if (group.isEmpty()) return false;
        group.add(dino);
        BaseDinoEntity driver = dino;
        for (BaseDinoEntity m : group) if (m.bodyMass() < driver.bodyMass()) driver = m;
        group.remove(driver);
        plan = new Plan(prey, driver, group);
        driver.setDrive(plan);
        driver.setTarget(prey);
        for (BaseDinoEntity m : group) {
            m.setDrive(plan);
            m.setTarget(prey);
        }
        return true;
    }

    @Override
    public void start() {
        ticks = 0;
        dino.setEatingFrom(null);
        dino.setAggressive(false);
    }

    @Override
    public boolean canContinueToUse() {
        Plan plan = dino.drive();
        return plan != null && plan != released && plan.prey.isAlive() && dino.getTarget() == plan.prey && fit(dino);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        Plan plan = dino.drive();
        if (plan == null) return;
        ticks++;
        LivingEntity prey = plan.prey;
        long now = prey.level().getGameTime();
        dino.getLookControl().setLookAt(prey, 30.0F, 30.0F);
        double burst = 5.0D + dino.getBbWidth() * 1.5D;
        double dist = dino.distanceToSqr(prey);
        boolean spoiled = dino.hurtTime > 0 || prey.getLastHurtByMob() instanceof BaseDinoEntity o && o.drive() == plan;
        if (spoiled || now - plan.began > LASTS) {
            released = plan;
            return;
        }
        if (dino == plan.driver) drive(plan, now, dist);
        else lurk(plan, now, dist, burst);
    }

    private void lurk(Plan plan, long now, double dist, double burst) {
        // it comes: up and at it; or it went another way
        if (dist < burst * burst || plan.roared >= 0L && now - plan.roared > 70L || !plan.driver.isAlive()) {
            released = plan;
            return;
        }
        if (plan.roared < 0L && dist > (RING + 2.0D) * (RING + 2.0D)) {
            dino.setDinoAction(DinoAnimations.ACT_STALK);
            if (ticks % 10 == 1) dino.getNavigation().moveTo(plan.prey, DinoSpecies.STROLL_MULT * 1.3D);
            return;
        }
        dino.getNavigation().stop();
        dino.yBodyRot = dino.yHeadRot;
        dino.setDinoAction(DinoAnimations.ACT_LURK);
    }

    private void drive(Plan plan, long now, double dist) {
        LivingEntity prey = plan.prey;
        if (plan.roared >= 0L) {
            long since = now - plan.roared;
            if (since == 12L) scare(prey);
            if (since > 30L) released = plan;
            return;
        }
        Vec3 others = Vec3.ZERO;
        int n = 0;
        boolean ready = true;
        for (BaseDinoEntity m : plan.waiting) {
            if (!m.isAlive() || m.drive() != plan) continue;
            others = others.add(m.position());
            n++;
            if (m.dinoAction() != DinoAnimations.ACT_LURK) ready = false;
        }
        if (n == 0) {
            released = plan;
            return;
        }
        others = others.scale(1.0D / n);
        double goal = Math.atan2(prey.getZ() - others.z, prey.getX() - others.x);
        double here = Math.atan2(dino.getZ() - prey.getZ(), dino.getX() - prey.getX());
        double turn = Math.IEEEremainder(goal - here, Math.PI * 2.0D);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (Math.abs(turn) < 0.6D && dist < (RING + 4.0D) * (RING + 4.0D)) {
            dino.getNavigation().stop();
            if (!ready && now - plan.began < LASTS - 200) { // the others are not in place yet
                dino.setDinoAction(DinoAnimations.ACT_LURK);
                return;
            }
            plan.roared = now;
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            dino.callSound();
            return;
        }
        if (ticks % 8 == 1) {
            double next = here + Math.max(-0.7D, Math.min(0.7D, turn));
            dino.getNavigation().moveTo(prey.getX() + Math.cos(next) * RING, prey.getY(), prey.getZ() + Math.sin(next) * RING, DinoSpecies.RUN_MULT * 0.9D);
        }
    }

    private void scare(LivingEntity prey) {
        if (prey instanceof BaseDinoEntity d) {
            d.alarm(dino.position(), 100);
            for (BaseDinoEntity m : DinoSenses.mates(d, 10.0D)) m.alarm(dino.position(), 100);
            return;
        }
        for (PathfinderMob m : prey.level().getEntitiesOfClass(PathfinderMob.class, prey.getBoundingBox().inflate(6.0D), e -> e.getType() == prey.getType())) {
            Vec3 to = m.position().add(m.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D).normalize().scale(14.0D));
            m.getNavigation().moveTo(to.x, to.y, to.z, 1.7D);
        }
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_STALK || dino.dinoAction() == DinoAnimations.ACT_LURK) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }
}
