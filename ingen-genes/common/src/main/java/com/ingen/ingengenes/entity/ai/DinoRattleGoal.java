package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.effect.BleedingEffect;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.registry.ModRegistries;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * The last resort of a small runner with bristles and tusks (Heterodontosaurus, NewDinos.rattles). It runs first; when the hunter has
 * all but caught up, or when it has a young one with it, it whirls round, raises every bristle and opens its mouth. A hunter up to
 * six times its weight hesitates; whoever bites anyway is pricked (BaseDinoEntity#hurt), and whoever stays close gets a slash of the
 * tusks that bleeds. Then the hunter gives up, or the animal uses the pause to run. The bristles are known from its relative Tianyulong;
 * tusks as a weapon and a threat are a comparison with small deer and pigs of today.
 */
public class DinoRattleGoal extends Goal {
    private static final double CLOSE = 3.5D;
    private static final double YOUNG = 7.0D;
    private static final double BOLDNESS = 6.0D;
    private static final int SHOW = 60;
    private static final int COOLDOWN = 400;

    private final BaseDinoEntity dino;
    @Nullable
    private LivingEntity rival;
    private int ticks;
    private int hitIn;
    private int slashAt;
    private int restUntil;

    public DinoRattleGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean able() {
        return dino.growth() >= 0.7F && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger();
    }

    private boolean impressed(LivingEntity e) {
        return e instanceof BaseDinoEntity o && o.bodyMass() <= dino.bodyMass() * BOLDNESS && o.expelledTicks() <= 0;
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < restUntil || !able() || !dino.onGround()) return false;
        rival = null;
        boolean young = false;
        for (BaseDinoEntity m : DinoSenses.mates(dino, YOUNG)) young |= m.isBaby();
        double range = young ? YOUNG : CLOSE;
        for (BaseDinoEntity o : dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(range),
                o -> o.isAlive() && o.getType() != dino.getType() && o.temperament().hunts() && o.getTarget() != null
                        && (o.getTarget() == dino || o.getTarget().getType() == dino.getType()))) {
            if (!impressed(o)) return false; // too big for a bluff: run
            if (!o.sneaks() && dino.getSensing().hasLineOfSight(o) && (rival == null || dino.distanceToSqr(o) < dino.distanceToSqr(rival))) rival = o;
        }
        // somebody who has just hit it and is still after it, with a wall behind
        if (rival == null && dino.getLastHurtByMob() instanceof Player p && !p.isCreative() && !p.isSpectator() && dino.tickCount - dino.getLastHurtByMobTimestamp() < 100
                && dino.distanceToSqr(p) < CLOSE * CLOSE && dino.horizontalCollision) rival = p;
        return rival != null;
    }

    @Override
    public boolean canContinueToUse() {
        return rival != null && rival.isAlive() && ticks <= SHOW && able() && dino.distanceToSqr(rival) < 100.0D
                && !(rival instanceof BaseDinoEntity o && (o.expelledTicks() > 0 || o.getTarget() == null));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        ticks = 0;
        hitIn = 0;
        slashAt = 14;
        dino.setEatingFrom(null);
        dino.getNavigation().stop();
        dino.callSound();
        dino.playSound(net.minecraft.sounds.SoundEvents.CHERRY_LEAVES_BREAK, 1.0F, 1.7F);
    }

    @Override
    public void tick() {
        if (rival == null) return;
        ticks++;
        dino.getNavigation().stop();
        Vec3 to = rival.position().subtract(dino.position());
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F, 25.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        if (ticks % 12 == 0) dino.playSound(net.minecraft.sounds.SoundEvents.CHERRY_LEAVES_HIT, 0.8F, 1.9F); // the quills rattle
        for (BaseDinoEntity o : dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(CLOSE + 1.5D),
                o -> o.getTarget() != null && o.getTarget().getType() == dino.getType() && impressed(o))) o.awe(5);
        dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
        NewDinos.NewDino d = NewDinos.get(dino.speciesId());
        if (hitIn > 0) {
            if (--hitIn == 0) slash();
        } else if (ticks >= slashAt && inReach()) {
            hitIn = d == null ? 4 : d.strikeTick;
            slashAt = ticks + (d == null ? 14 : d.strikePause) + hitIn;
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        }
        if (ticks == SHOW && rival instanceof BaseDinoEntity o && dino.getRandom().nextFloat() < (o.starving() ? 0.4F : 0.7F)) {
            o.expel(dino.position(), 200);
            o.setHuntCooldown(1200);
        }
    }

    private boolean inReach() {
        return rival != null && dino.getBoundingBox().inflate(0.6D, 0.3D, 0.6D).intersects(rival.getBoundingBox());
    }

    private void slash() {
        if (rival == null || !inReach() || !dino.inFront(rival.position(), 70.0F)) return;
        dino.swing(InteractionHand.MAIN_HAND);
        if (dino.doHurtTarget(rival) && BleedingEffect.canBleed(rival)) {
            rival.addEffect(new MobEffectInstance(BuiltInRegistries.MOB_EFFECT.wrapAsHolder(ModRegistries.BLEEDING.get()), 80, 0), dino);
        }
    }

    @Override
    public void stop() {
        restUntil = dino.tickCount + COOLDOWN;
        if (dino.dinoAction() == DinoAnimations.ACT_DISPLAY) dino.setDinoAction(DinoAnimations.ACT_NONE);
        rival = null;
    }
}
