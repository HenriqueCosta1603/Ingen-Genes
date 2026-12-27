package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * 2.0.58: adult predators keep a territory around their home point (BaseDinoEntity#home); bigger animals, bigger area.
 * A smaller predator of another species inside it is threatened and then chased out, without a bite: the hungry hunt
 * is another goal. The one driven out runs, and settles where it stops. Rivals of the same species use the ritual
 * contest (DinoDisputeGoal). With nobody to chase, the owner walks back when it strayed out of its area.
 */
public class DinoTerritoryGoal extends Goal {
    private enum Mode { THREAT, CHASE, EXPELLED, RETURN }

    private final BaseDinoEntity dino;
    private Mode mode = Mode.RETURN;
    @Nullable
    private BaseDinoEntity intruder;
    private int ticks;

    public DinoTerritoryGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    /** Can be pushed around by the owner: an awake adult predator of another species, clearly smaller but not tiny. */
    private boolean intrudes(BaseDinoEntity o) {
        return o != dino && o.isAlive() && o.getType() != dino.getType() && o.temperament().hunts() && o.growth() >= 0.5F
                && !o.isLeashed() && !o.isDinoSleeping() && o.expelledTicks() <= 0
                && !o.guides() && !(dino.hunger() >= DinoLeadGoal.FOLLOWS && com.ingen.ingengenes.entity.NewDinos.leads(o.speciesId()) && DinoLeadGoal.hopes(o)) // it may show the way to something better
                && o.dominance() < dino.dominance() * 0.9D && o.dominance() > dino.dominance() * 0.005D
                && dino.inTerritory(o.position()) && dino.getSensing().hasLineOfSight(o);
    }

    @Override
    public boolean canUse() {
        if (dino.isDinoSleeping()) return false;
        if (dino.expelledTicks() > 0) {
            mode = Mode.EXPELLED;
            return true;
        }
        if (dino.growth() < 1.0F || dino.getTarget() != null || dino.isLeashed() || dino.eatingFrom() != null || dino.isAwed()) return false;
        if (dino.territoryCooldown() <= 0 && dino.getRandom().nextInt(reducedTickDelay(60)) == 0) {
            BaseDinoEntity best = null;
            for (BaseDinoEntity o : dino.level().getEntitiesOfClass(BaseDinoEntity.class,
                    dino.getBoundingBox().inflate(20.0D + dino.getBbWidth() * 2.0D, 8.0D, 20.0D + dino.getBbWidth() * 2.0D), this::intrudes)) {
                if (best == null || dino.distanceToSqr(o) < dino.distanceToSqr(best)) best = o;
            }
            if (best != null) {
                intruder = best;
                mode = Mode.THREAT;
                return true;
            }
        }
        if (!dino.inTerritory(dino.position()) && dino.getRandom().nextInt(reducedTickDelay(100)) == 0) {
            mode = Mode.RETURN;
            return true;
        }
        return false;
    }

    @Override
    public void start() {
        ticks = 0;
        if (mode == Mode.THREAT) {
            dino.setTerritoryCooldown(3600);
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            dino.callSound();
        } else if (mode == Mode.RETURN) {
            goHome();
        }
    }

    private void goHome() {
        BlockPos home = dino.home();
        Vec3 to = DefaultRandomPos.getPosTowards(dino, 14, 6, Vec3.atBottomCenterOf(home), Math.PI / 2.0D);
        if (to != null) dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT);
    }

    @Override
    public boolean canContinueToUse() {
        if (dino.isDinoSleeping() || dino.getTarget() != null) return false;
        return switch (mode) {
            case EXPELLED -> dino.expelledTicks() > 0;
            case RETURN -> !dino.getNavigation().isDone() && ticks < 400;
            default -> intruder != null && intruder.isAlive() && ticks < 260
                    && !dino.isAwed() && (mode == Mode.THREAT || intruder.expelledTicks() > 0);
        };
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        ticks++;
        switch (mode) {
            case EXPELLED -> {
                if (ticks % 15 == 1 || dino.getNavigation().isDone()) {
                    Vec3 from = dino.expelledFrom();
                    Vec3 away = from == null ? null : DefaultRandomPos.getPosAway(dino, 16, 6, from);
                    if (away != null) dino.getNavigation().moveTo(away.x, away.y, away.z,
                            DinoSpecies.RUN_MULT * (dino.tickCount - dino.getLastHurtByMobTimestamp() < 200 ? 1.0D : 0.85D)); // wounded: flat out
                }
            }
            case THREAT -> {
                dino.getNavigation().stop();
                dino.getLookControl().setLookAt(intruder, 30.0F, 30.0F);
                dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
                if (ticks >= 50) {
                    dino.setDinoAction(DinoAnimations.ACT_NONE);
                    intruder.expel(dino.position(), 160);
                    mode = Mode.CHASE;
                }
            }
            case CHASE -> {
                // a bluff charge: never closer than a body length
                dino.getLookControl().setLookAt(intruder, 30.0F, 30.0F);
                double gap = (dino.getBbWidth() + intruder.getBbWidth()) * 0.5D + 3.0D;
                if (dino.distanceToSqr(intruder) < gap * gap || !dino.inTerritory(dino.position())) {
                    dino.getNavigation().stop();
                } else if (ticks % 8 == 0) {
                    dino.getNavigation().moveTo(intruder, DinoSpecies.RUN_MULT * 0.75D);
                }
            }
            default -> { }
        }
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_DISPLAY) dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (mode == Mode.EXPELLED && dino.expelledTicks() <= 0) dino.settle();
        dino.getNavigation().stop();
        intruder = null;
    }
}
