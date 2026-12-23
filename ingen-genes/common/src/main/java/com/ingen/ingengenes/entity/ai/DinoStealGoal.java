package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Steals from the kill of a bigger hunter, as jackals do from lions. It waits a few steps away with its head up, runs in from
 * the flank while the owner eats, tears a piece off (the "catch" animation), runs off with it and swallows it at a distance;
 * then it comes back for more. The owner growls, and now and then its teeth are quicker than the thief.
 * That it did so is a guess: known are only its light build, its speed and that it lived beside much bigger meat eaters.
 */
public class DinoStealGoal extends Goal {
    private static final double SIGHT = 32.0D;
    private static final float HUNGRY = 25.0F;
    /** Hunger points in one mouthful. */
    private static final float PIECE = 14.0F;
    /** Tick of the "catch" animation at which the jaws close, and its length. */
    private static final int GRAB = 5;
    private static final int TORN = 17;
    private static final int SWALLOW = 36;
    /** One theft in so many ends with a bite from the owner, worth this part of its usual one. */
    private static final int CAUGHT = 14;
    private static final float NIP = 0.25F;

    private enum Step { WAIT, DASH, TEAR, RUN, SWALLOW }

    private final BaseDinoEntity dino;
    @Nullable
    private BaseDinoEntity owner;
    @Nullable
    private BaseDinoEntity body;
    private Step step = Step.WAIT;
    private int ticks;
    private int patience;
    private int total;
    private int readyAt;
    private float loot;

    public DinoStealGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean free() {
        return !dino.isDinoSleeping() && dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isHeld()
                && !dino.isPassenger() && !dino.isLeashed();
    }

    @Override
    public boolean canUse() {
        if (dino.growth() < 0.5F || dino.hunger() < HUNGRY || dino.tickCount < readyAt || !free()) return false;
        if (dino.getRandom().nextInt(reducedTickDelay(20)) != 0) return false;
        owner = null;
        for (BaseDinoEntity o : dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(SIGHT, 8.0D, SIGHT), this::feeds)) {
            if (owner == null || dino.distanceToSqr(o) < dino.distanceToSqr(owner)) owner = o;
        }
        body = owner == null ? null : owner.eatingFrom();
        return owner != null;
    }

    /** A bigger animal of another kind with its head in a body. */
    private boolean feeds(BaseDinoEntity o) {
        return o != dino && o.isAlive() && o.getType() != dino.getType() && o.getTarget() == null && o.dominance() > dino.dominance()
                && o.eatingFrom() != null && o.eatingFrom().meat() > 0.0F;
    }

    @Override
    public boolean canContinueToUse() {
        if (owner == null || body == null || !free() || total > 1200) return false;
        if (step == Step.RUN || step == Step.SWALLOW) return loot > 0.0F;
        return owner.isAlive() && owner.getTarget() == null && !body.isRemoved() && body.meat() > 0.0F
                && (step == Step.TEAR || dino.hunger() >= HUNGRY * 0.6F && owner.eatingFrom() == body);
    }

    @Override
    public void start() {
        total = 0;
        loot = 0.0F;
        dino.setEatingFrom(null);
        enter(Step.WAIT);
    }

    private void enter(Step next) {
        step = next;
        ticks = 0;
        patience = 40 + dino.getRandom().nextInt(60);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    /** Its own place beside the body: the head of the owner hangs over the middle, so the flock comes from both flanks. */
    private Vec3 place(double beyond) {
        Vec3 out = body.position().subtract(owner.position()).multiply(1.0D, 0.0D, 1.0D);
        out = out.lengthSqr() < 0.01D ? Vec3.directionFromRotation(0.0F, owner.getYRot()) : out.normalize();
        int own = Math.floorMod(dino.getId() * 37, 41); // always the same for one animal
        float turn = (dino.getId() % 2 == 0 ? 1.0F : -1.0F) * (65 + own) * Mth.DEG_TO_RAD;
        return body.position().add(out.yRot(turn).scale((body.getBbWidth() + dino.getBbWidth()) * 0.5D + beyond));
    }

    private boolean near(Vec3 to, double r) {
        return dino.position().subtract(to).horizontalDistanceSqr() < r * r;
    }

    @Override
    public void tick() {
        if (owner == null || body == null) return;
        ticks++;
        total++;
        switch (step) {
            case WAIT -> waitForIt();
            case DASH -> dash();
            case TEAR -> tear();
            case RUN -> runOff();
            case SWALLOW -> swallow();
        }
    }

    private void waitForIt() {
        dino.getLookControl().setLookAt(owner, 30.0F, 30.0F);
        Vec3 post = place(5.0D);
        if (near(post, 2.0D)) {
            dino.getNavigation().stop();
            dino.setDinoAction(DinoAnimations.ACT_ALERT);
            if (--patience <= 0) enter(Step.DASH);
        } else {
            if (dino.dinoAction() == DinoAnimations.ACT_ALERT) dino.setDinoAction(DinoAnimations.ACT_NONE);
            if (ticks % 10 == 1) dino.getNavigation().moveTo(post.x, post.y, post.z, DinoSpecies.STROLL_MULT * 1.8D);
            if (ticks > 200) enter(Step.DASH); // no way to that place
        }
    }

    private void dash() {
        dino.getLookControl().setLookAt(body, 30.0F, 30.0F);
        double reach = (body.getBbWidth() + dino.getBbWidth()) * 0.5D + 0.9D;
        if (near(body.position(), reach)) {
            dino.getNavigation().stop();
            enter(Step.TEAR);
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CATCH);
        } else if (ticks > 80) {
            enter(Step.WAIT);
        } else if (ticks % 5 == 1) {
            Vec3 to = place(0.3D);
            dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.RUN_MULT * 0.8D);
        }
    }

    private void tear() {
        dino.getNavigation().stop();
        Vec3 d = body.position().subtract(dino.position());
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90.0F, 20.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        if (ticks == GRAB) {
            loot = body.eatMeat(dino, PIECE);
            dino.playSound(SoundEvents.GENERIC_EAT, 0.7F, 1.5F);
            crumbs(8);
        } else if (ticks == GRAB + 5) {
            answer();
        } else if (ticks >= TORN) {
            enter(loot > 0.0F ? Step.RUN : Step.WAIT);
        }
    }

    /** The owner has noticed. */
    private void answer() {
        if (!owner.isAlive() || owner.eatingFrom() != body) return;
        owner.getLookControl().setLookAt(dino, 30.0F, 30.0F);
        double reach = (owner.getBbWidth() + dino.getBbWidth()) * 0.5D + owner.getBbWidth() * 1.5D;
        if (dino.getRandom().nextInt(CAUGHT) == 0 && owner.distanceToSqr(dino) < reach * reach) {
            owner.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
            float bite = (float) owner.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE) * NIP;
            dino.hurt(dino.damageSources().mobAttack(owner), bite);
        } else if (dino.getRandom().nextInt(3) == 0) {
            owner.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            owner.callSound();
        }
    }

    private void runOff() {
        if (ticks % 6 == 0) crumbs(2);
        boolean far = dino.distanceToSqr(owner) > 196.0D;
        if (far || ticks > 90) {
            dino.getNavigation().stop();
            enter(Step.SWALLOW);
        } else if (dino.getNavigation().isDone() || ticks == 1) {
            Vec3 away = DefaultRandomPos.getPosAway(dino, 14, 5, owner.position());
            if (away != null) dino.getNavigation().moveTo(away.x, away.y, away.z, DinoSpecies.RUN_MULT);
        }
    }

    private void swallow() {
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_EAT);
        if (ticks % 12 == 0) {
            dino.playEatSound();
            crumbs(3);
        }
        if (ticks < SWALLOW) return;
        dino.feed(loot);
        loot = 0.0F;
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        readyAt = dino.tickCount + 40 + dino.getRandom().nextInt(60);
    }

    /** Bits of meat at its snout. */
    private void crumbs(int n) {
        if (!(dino.level() instanceof ServerLevel server)) return;
        Vec3 snout = dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(dino.getBbWidth() * 1.6D));
        server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.BEEF)), snout.x, dino.getY() + dino.getBbHeight() * 0.5D, snout.z, n, 0.08D, 0.08D, 0.08D, 0.04D);
    }

    @Override
    public void stop() {
        if (loot > 0.0F) dino.feed(loot); // swallowed in a hurry
        loot = 0.0F;
        int a = dino.dinoAction();
        if (a == DinoAnimations.ACT_EAT || a == DinoAnimations.ACT_ALERT) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        owner = null;
        body = null;
    }
}
