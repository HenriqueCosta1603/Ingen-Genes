package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.23: replaces the vanilla melee goal. How the dinosaur closes in depends on its hunting style:
 * <ul>
 *   <li>AMBUSH (T. rex, allosaurus, dilophosaurus, microraptor): creeps up crouched and slow, then a short burst;
 *       gives up quickly if the burst misses (heavy ambush predators cannot chase for long).</li>
 *   <li>PURSUIT (carnotaurus): straight, long chase.</li>
 *   <li>PACK (raptors, compys): calls the pack onto the same prey and each one comes in from a side.</li>
 *   <li>FISHER (spinosaurids, dimorphodon): short dashes at fish.</li>
 *   <li>none (herbivores that stand their ground): a short defensive charge.</li>
 * </ul>
 */
public class DinoHuntGoal extends Goal {
    private enum Phase { STALK, CHASE }

    private final BaseDinoEntity dino;
    private Phase phase = Phase.CHASE;
    private int chaseTicks;
    private int burstTicks;
    private int attackCooldown;
    private int repath;
    private boolean gaveUp;

    public DinoHuntGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private DinoTemperament.Hunt style() {
        return dino.temperament().hunt();
    }

    @Override
    public boolean canUse() {
        LivingEntity target = dino.getTarget();
        return target != null && target.isAlive() && !dino.isDinoSleeping() && dino.huntCooldown() <= 0
                && !(target instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    @Override
    public boolean canContinueToUse() {
        LivingEntity target = dino.getTarget();
        if (gaveUp || target == null || !target.isAlive() || dino.isDinoSleeping()) return false;
        if (target instanceof Player p && (p.isCreative() || p.isSpectator())) return false;
        double follow = dino.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.FOLLOW_RANGE) * 1.5D;
        return dino.distanceToSqr(target) < follow * follow;
    }

    @Override
    public void start() {
        chaseTicks = 0;
        burstTicks = 0;
        repath = 0;
        gaveUp = false;
        LivingEntity target = dino.getTarget();
        double burst = burstDistance();
        phase = style() == DinoTemperament.Hunt.AMBUSH && target != null && dino.distanceToSqr(target) > burst * burst
                && !(dino.getLastHurtByMob() == target) ? Phase.STALK : Phase.CHASE;
        dino.setAggressive(phase == Phase.CHASE);
        if (style() == DinoTemperament.Hunt.PACK && target != null) {
            // the one who found the prey calls the pack
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            dino.callSound();
            for (BaseDinoEntity mate : DinoSenses.mates(dino, 16.0D)) {
                if (mate.getTarget() == null && !mate.isDinoSleeping() && mate.growth() >= 0.35F) {
                    mate.setTarget(target);
                }
            }
        }
    }

    private double burstDistance() {
        return 5.0D + dino.getBbWidth() * 1.5D;
    }

    @Override
    public void stop() {
        LivingEntity target = dino.getTarget();
        if (target != null && !target.isAlive()) {
            dino.onKill(target);
        }
        if (gaveUp) {
            dino.setTarget(null);
            dino.setHuntCooldown(400 + dino.getRandom().nextInt(400));
        }
        dino.setAggressive(false);
        if (dino.dinoAction() == DinoAnimations.ACT_STALK) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        LivingEntity target = dino.getTarget();
        if (target == null) return;
        dino.getLookControl().setLookAt(target, 30.0F, 30.0F);
        double dist = dino.distanceToSqr(target);
        chaseTicks++;
        if (attackCooldown > 0) attackCooldown--;

        double speed = DinoSpecies.RUN_MULT;
        Vec3 goal = target.position();
        boolean flank = false;
        switch (style()) {
            case AMBUSH -> {
                if (phase == Phase.STALK) {
                    dino.setDinoAction(DinoAnimations.ACT_STALK);
                    speed = DinoSpecies.STROLL_MULT * 0.8D;
                    double burst = burstDistance();
                    if (dist < burst * burst || chaseTicks > 500 || dino.hurtTime > 0) {
                        phase = Phase.CHASE;
                        dino.setDinoAction(DinoAnimations.ACT_NONE);
                        dino.setAggressive(true);
                        repath = 0;
                    }
                } else {
                    speed = DinoSpecies.RUN_MULT * 1.15D;
                    burstTicks++;
                    if (burstTicks > 100 && !dino.isWithinMeleeAttackRange(target)) gaveUp = true;
                }
            }
            case PURSUIT -> {
                if (chaseTicks > 600) gaveUp = true;
            }
            case PACK -> {
                speed = DinoSpecies.RUN_MULT * 0.95D;
                if (dist > 36.0D) {
                    // come in from a side: each pack member keeps its own flank (by entity id)
                    Vec3 toTarget = target.position().subtract(dino.position());
                    Vec3 side = new Vec3(-toTarget.z, 0.0D, toTarget.x).normalize().scale((dino.getId() % 2 == 0 ? 1 : -1) * 4.0D);
                    goal = target.position().add(side);
                    flank = true;
                }
                if (chaseTicks > 500) gaveUp = true;
            }
            case FISHER -> {
                speed = DinoSpecies.RUN_MULT * 0.9D;
                if (chaseTicks > 260) gaveUp = true;
            }
            default -> {
                // defensive charge of a herbivore: short, then back to the herd
                if (chaseTicks > 300 || dist > 400.0D) gaveUp = true;
            }
        }
        if (--repath <= 0) {
            repath = phase == Phase.STALK ? 10 : 6;
            if (!flank) {
                dino.getNavigation().moveTo(target, speed);
            } else {
                dino.getNavigation().moveTo(goal.x, goal.y, goal.z, speed);
            }
        }
        if (attackCooldown <= 0 && dino.isWithinMeleeAttackRange(target) && dino.getSensing().hasLineOfSight(target)) {
            attackCooldown = 20;
            if (phase == Phase.STALK) {
                phase = Phase.CHASE;
                dino.setDinoAction(DinoAnimations.ACT_NONE);
            }
            dino.swing(InteractionHand.MAIN_HAND);
            dino.doHurtTarget(target);
        }
    }
}
