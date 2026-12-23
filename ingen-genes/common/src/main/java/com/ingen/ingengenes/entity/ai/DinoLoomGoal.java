package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * A bluff with the sail (Ouranosaurus, NewDinos.looms): when a hunter comes for it or for a young one of its herd, a grown one stops, turns its left side to it
 * and makes itself look as big as it can. The hunters stand and hesitate (BaseDinoEntity#awe). After some seconds they either
 * leave or see through it, and then it runs like the others of its kind (DinoFleeGoal). Hunters over twice its weight are never
 * fooled, and a blow ends the show at once. Showing off is one of the ideas for what the tall spines were for; that it
 * worked on hunters is a guess.
 */
public class DinoLoomGoal extends Goal {
    private static final double SEES = 12.0D;
    private static final int COOLDOWN = 600;

    private final BaseDinoEntity dino;
    @Nullable
    private LivingEntity rival;
    private int ticks;
    private int needed;
    /** Tick of the entity's life before which it does not try again. */
    private int restUntil;

    public DinoLoomGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean able() {
        return dino.growth() >= 0.8F && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && dino.hurtTime == 0 && !dino.cornered();
    }

    /** Does the sail make an impression on this one? */
    private boolean fooled(BaseDinoEntity hunter) {
        return hunter.bodyMass() <= dino.bodyMass() * 2.0D && hunter.expelledTicks() <= 0 && hunter.getLastHurtByMob() != dino;
    }

    /** Hunters close by that are after it or one of its herd; for a young one it steps in even where it would be safe itself. */
    private List<BaseDinoEntity> hunters(double radius) {
        return dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(radius, 8.0D, radius), o -> {
            LivingEntity t = o.getTarget();
            return t != null && o.isAlive() && o.getType() != dino.getType() && o.temperament().hunts()
                    && (t == dino || o == rival || t.getType() == dino.getType() && t.distanceToSqr(dino) < 144.0D);
        });
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < restUntil || !able() || !dino.onGround()) return false;
        if (dino.getRandom().nextInt(reducedTickDelay(6)) != 0) return false;
        rival = null;
        for (BaseDinoEntity o : hunters(SEES)) {
            if (!fooled(o)) return false; // a giant: no time for shows
            // a crouched stalker goes unnoticed most of the time, as in DinoFleeGoal
            if (o.dinoAction() == DinoAnimations.ACT_STALK && dino.distanceToSqr(o) > 64.0D && dino.getRandom().nextInt(5) != 0) continue;
            if (dino.getSensing().hasLineOfSight(o) && (rival == null || dino.distanceToSqr(o) < dino.distanceToSqr(rival))) rival = o;
        }
        if (rival == null && dino.alarmTicks() <= 0) {
            Player p = dino.level().getNearestPlayer(dino, 7.0D);
            if (p != null && p.isSprinting() && !p.isCreative() && !p.isSpectator() && dino.getSensing().hasLineOfSight(p)) rival = p; // only a warning
        }
        return rival != null;
    }

    @Override
    public void start() {
        ticks = 0;
        needed = rival instanceof Player ? 80 : 60 + 30 * (hunters(SEES).size() - 1);
        dino.setEatingFrom(null);
        dino.getNavigation().stop();
        dino.callSound();
    }

    @Override
    public boolean canContinueToUse() {
        return rival != null && rival.isAlive() && ticks <= needed && able() && dino.distanceToSqr(rival) < 576.0D;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (rival == null) return;
        ticks++;
        dino.getNavigation().stop();
        Vec3 to = rival.position().subtract(dino.position());
        float yaw = (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F + 90.0F; // the rival at its left
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 9.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
        if (rival instanceof Player) return;
        List<BaseDinoEntity> all = hunters(SEES + 4.0D);
        for (BaseDinoEntity o : all) if (fooled(o)) o.awe(5);
        if (ticks < needed) return;
        ticks++;
        // a herd of sails, or a single hunter: easier; a pack or an empty stomach: harder
        double chance = 0.7D - 0.12D * (all.size() - 1);
        for (BaseDinoEntity m : DinoSenses.mates(dino, 12.0D)) if (m.growth() >= 0.8F) chance += 0.1D;
        if (rival instanceof BaseDinoEntity o && o.starving()) chance -= 0.2D;
        if (dino.getRandom().nextDouble() >= Mth.clamp(chance, 0.1D, 0.95D)) return;
        for (BaseDinoEntity o : all) {
            if (!fooled(o)) continue;
            o.expel(dino.position(), 200);
            o.setHuntCooldown(1200);
        }
    }

    @Override
    public void stop() {
        restUntil = dino.tickCount + COOLDOWN;
        if (dino.dinoAction() == DinoAnimations.ACT_DISPLAY) dino.setDinoAction(DinoAnimations.ACT_NONE);
        rival = null;
    }
}
