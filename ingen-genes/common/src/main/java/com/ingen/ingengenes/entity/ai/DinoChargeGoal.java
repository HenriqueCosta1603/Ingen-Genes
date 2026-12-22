package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.HashSet;
import java.util.Set;

/**
 * The run-up of a horned animal (Styracosaurus; a hypothesis taken from the rhino, whose build it had). It rakes the
 * ground while it takes aim, then gallops with the horn forward and hardly turns any more, so whoever steps aside in
 * time is missed. What it meets is thrown up and away. A wall ends the run and leaves it dizzy for a moment.
 * Close fights stay with DinoHuntGoal.
 */
public class DinoChargeGoal extends Goal {
    private enum Phase { AIM, RUN, DIZZY }

    private static final int AIM_TICKS = 32;
    private static final int DIZZY_TICKS = 50;
    /** Degrees per tick it can still turn at full gallop. */
    private static final float TURN = 1.6F;
    private static final double SPEED = DinoSpecies.RUN_MULT * 1.12D;

    private final BaseDinoEntity dino;
    private final Set<Integer> struck = new HashSet<>();
    private Phase phase = Phase.AIM;
    @Nullable
    private LivingEntity target;
    private float heading;
    private int ticks;
    private int runTicks;
    private int stuck;
    private long nextAt;
    private boolean done;

    public DinoChargeGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private double nearest() {
        return 3.5D + dino.getBbWidth();
    }

    @Override
    public boolean canUse() {
        LivingEntity t = dino.getTarget();
        if (t == null || !t.isAlive() || dino.level().getGameTime() < nextAt || dino.growth() < 0.8F || dino.isDinoSleeping()
                || dino.isInWater() || !dino.onGround() || dino.isLeashed() || dino.isPassenger()) return false;
        if (t instanceof Player p && (p.isCreative() || p.isSpectator())) return false;
        double d = dino.distanceToSqr(t);
        if (d < nearest() * nearest() || d > 400.0D || Math.abs(t.getY() - dino.getY()) > 2.5D) return false;
        if (t instanceof BaseDinoEntity o && o.expelledTicks() > 0) return false; // it is leaving already
        return dino.getSensing().hasLineOfSight(t);
    }

    @Override
    public boolean canContinueToUse() {
        return !done && !dino.isDinoSleeping() && (phase != Phase.AIM || target != null && target.isAlive() && dino.getTarget() == target);
    }

    @Override
    public boolean isInterruptable() {
        return phase == Phase.AIM;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        target = dino.getTarget();
        phase = Phase.AIM;
        ticks = 0;
        runTicks = 0;
        stuck = 0;
        done = false;
        struck.clear();
        dino.getNavigation().stop();
        dino.setAggressive(true);
        dino.callSound();
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_STALK || dino.dinoAction() == DinoAnimations.ACT_DISPLAY) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setAggressive(false);
        dino.getNavigation().stop();
        nextAt = dino.level().getGameTime() + 80 + dino.getRandom().nextInt(60);
        target = null;
    }

    @Override
    public void tick() {
        ticks++;
        switch (phase) {
            case AIM -> aim();
            case RUN -> run();
            case DIZZY -> {
                dino.getNavigation().stop();
                if (ticks >= DIZZY_TICKS) done = true;
            }
        }
    }

    private float yawTo(LivingEntity t) {
        Vec3 to = t.position().subtract(dino.position());
        return (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F;
    }

    private void face(float yaw) {
        dino.setYRot(yaw);
        dino.yBodyRot = yaw;
        dino.yHeadRot = yaw;
    }

    private void aim() {
        if (target == null) return;
        dino.getNavigation().stop();
        dino.getLookControl().setLookAt(target, 30.0F, 30.0F);
        heading = Mth.approachDegrees(dino.getYRot(), yawTo(target), 7.0F);
        face(heading);
        dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
        if (ticks % 10 == 5) dust(6);
        if (dino.distanceToSqr(target) < 6.0D + dino.getBbWidth() * dino.getBbWidth()) {
            done = true; // it is here already: DinoHuntGoal strikes from where it stands
        } else if (ticks >= AIM_TICKS && Math.abs(Mth.wrapDegrees(yawTo(target) - heading)) < 8.0F) {
            phase = Phase.RUN;
            ticks = 0;
            // through the place where the target stands now, and a little further
            runTicks = (int) (20.0D * (dino.distanceTo(target) + 5.0D) / 7.5D) + 6;
            dino.playSound(SoundEvents.RAVAGER_ROAR, 0.7F, 1.35F);
        }
    }

    private void run() {
        dino.setDinoAction(DinoAnimations.ACT_STALK); // for a plant eater with a horn this pose is the gallop with the head down
        if (target != null && target.isAlive() && !struck.contains(target.getId())) {
            float yaw = yawTo(target);
            // once it has gone by, it does not turn round
            if (Math.abs(Mth.wrapDegrees(yaw - heading)) < 70.0F) heading = Mth.approachDegrees(heading, yaw, TURN);
        }
        double x = -Mth.sin(heading * Mth.DEG_TO_RAD), z = Mth.cos(heading * Mth.DEG_TO_RAD);
        if (ticks > runTicks || cliff(x, z)) {
            done = true;
            return;
        }
        face(heading);
        dino.getMoveControl().setWantedPosition(dino.getX() + x * 4.0D, dino.getY(), dino.getZ() + z * 4.0D, SPEED);
        if (ticks % 4 == 0) dust(4);
        hit(x, z);
        // against a wall: the animal stops dead
        stuck = ticks > 8 && dino.horizontalCollision && dino.onGround() ? stuck + 1 : 0;
        if (stuck > 4) {
            phase = Phase.DIZZY;
            ticks = 0;
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.getMoveControl().setWantedPosition(dino.getX(), dino.getY(), dino.getZ(), 0.0D);
            dino.playSound(SoundEvents.GOAT_RAM_IMPACT, 1.4F, 0.6F);
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.HEADBUTT);
        }
    }

    /** More than three blocks down, or lava: not even an angry animal goes there. */
    private boolean cliff(double x, double z) {
        if (!dino.onGround()) return false;
        BlockPos p = BlockPos.containing(dino.getX() + x * (dino.getBbWidth() * 0.5D + 1.5D), dino.getY() + 0.5D, dino.getZ() + z * (dino.getBbWidth() * 0.5D + 1.5D));
        for (int i = 0; i <= 4; i++) {
            BlockState s = dino.level().getBlockState(p.below(i));
            if (s.getFluidState().is(net.minecraft.tags.FluidTags.LAVA)) return true;
            if (s.blocksMotion() || !s.getFluidState().isEmpty()) return false;
        }
        return true;
    }

    private void hit(double x, double z) {
        double ahead = dino.getBbWidth() * 0.5D + 0.4D;
        for (LivingEntity e : dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(0.35D, 0.2D, 0.35D).move(x * ahead, 0.0D, z * ahead))) {
            if (e == dino || e.getType() == dino.getType() || !e.isAlive() || struck.contains(e.getId())) continue;
            if (e != target && (!e.isPushable() || e instanceof Player p && (p.isCreative() || p.isSpectator()))) continue;
            struck.add(e.getId());
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.LEAP); // throws the horn up without breaking step
            // others are only shoved out of the way
            float harm = (float) dino.getAttributeValue(Attributes.ATTACK_DAMAGE) * (e == target ? 1.4F : 0.3F);
            dino.playSound(SoundEvents.GOAT_RAM_IMPACT, 1.2F, 0.75F);
            if (!e.hurt(dino.damageSources().mobAttack(dino), harm)) {
                if (e == target) runTicks = Math.min(runTicks, ticks + 3); // caught by a shield
                continue;
            }
            double weight = e instanceof BaseDinoEntity o ? Mth.clamp(dino.bodyMass() / Math.max(1.0D, o.bodyMass()), 0.0D, 1.0D) : 1.0D;
            double push = weight * (1.0D - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE));
            double up = e instanceof BaseDinoEntity ? 0.08D : 0.34D; // hurt() has lifted it a little already
            e.push(x * 1.2D * push, up * push, z * 1.2D * push);
            e.hurtMarked = true;
            if (e == target) runTicks = Math.min(runTicks, ticks + (weight < 0.6D ? 2 : 12)); // a heavy one stops the run
        }
    }

    private void dust(int n) {
        BlockState ground = dino.getBlockStateOn();
        if (ground.isAir() || !(dino.level() instanceof ServerLevel server)) return;
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), dino.getX(), dino.getY() + 0.1D, dino.getZ(), n, dino.getBbWidth() * 0.4D, 0.05D, dino.getBbWidth() * 0.4D, 0.1D);
    }
}
