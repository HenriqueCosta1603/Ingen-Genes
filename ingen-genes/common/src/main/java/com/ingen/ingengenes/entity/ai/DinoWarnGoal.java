package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * An armed plant eater warns before it hurts anybody: when a player walks up to it, it stops, turns and shows its
 * weapon (the "display" animation; for Therizinosaurus open arms and spread claws, the use its claws were best at).
 * It never attacks from here. Sneaking up, or offering food, does not bother it.
 */
public class DinoWarnGoal extends Goal {
    private static final int SHOW_TICKS = 70;

    private final BaseDinoEntity dino;
    @Nullable
    private Player visitor;
    private int ticks;
    private long nextAt;

    public DinoWarnGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private double range() {
        double trunk = dino.getBbWidth() * 0.5D + 4.0D;
        // a long neck: count from the nose, not from the trunk
        return NewDinos.bristles(dino.speciesId()) ? trunk + 2.5D : trunk;
    }

    private boolean bothers(@Nullable Player p, double range) {
        return p != null && p.isAlive() && !p.isSpectator() && !p.isCreative() && !p.isShiftKeyDown()
                && !dino.isFood(p.getMainHandItem()) && !dino.isFood(p.getOffhandItem())
                && dino.distanceToSqr(p) < range * range;
    }

    @Override
    public boolean canUse() {
        if (dino.level().getGameTime() < nextAt || dino.growth() < 0.8F || dino.isDinoSleeping() || dino.getTarget() != null
                || dino.isLeashed() || dino.hasCustomName() || dino.getRandom().nextInt(reducedTickDelay(10)) != 0) return false;
        visitor = dino.level().getNearestPlayer(dino, range());
        return bothers(visitor, range()) && dino.getSensing().hasLineOfSight(visitor);
    }

    @Override
    public boolean canContinueToUse() {
        return ticks < SHOW_TICKS && dino.getTarget() == null && !dino.isDinoSleeping() && bothers(visitor, range() + 4.0D);
    }

    @Override
    public void start() {
        ticks = 0;
        dino.getNavigation().stop();
        dino.callSound();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        ticks++;
        if (visitor == null) return;
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
        if (NewDinos.sweeps(dino.speciesId())) { // its weapon is at the other end
            DinoSweepGoal.turnBack(dino, visitor.position(), 6.0F);
            return;
        }
        dino.getLookControl().setLookAt(visitor, 30.0F, 30.0F);
        Vec3 to = visitor.position().subtract(dino.position());
        float yaw = (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 6.0F));
        dino.yBodyRot = dino.getYRot();
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_DISPLAY) dino.setDinoAction(DinoAnimations.ACT_NONE);
        nextAt = dino.level().getGameTime() + 200 + dino.getRandom().nextInt(200);
        visitor = null;
    }
}
