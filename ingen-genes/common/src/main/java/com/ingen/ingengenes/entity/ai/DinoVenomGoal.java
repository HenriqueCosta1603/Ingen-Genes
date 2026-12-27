package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.effect.DrowseEffect;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.PotionContents;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;
import java.util.Optional;

/**
 * Bites, lets go and waits (Sinornithosaurus, NewDinos.envenoms). It runs in, sinks the long teeth, chews three times to work the venom in, hops back and then only watches from a few
 * blocks away, crouched, until the bitten one falls asleep (DrowseEffect). Prey is eaten then; a living monster near it or near a player is left lying there. A player can hold out a
 * glass bottle or up to eight arrows: it bites them and they come back full of venom. After every dose it needs a minute for more.
 * Disputed: Gong and others (2009) read its long grooved teeth and a hollow in the snout as a venom bite like that of snakes with fangs at the back, which stuns small prey;
 * Gianechini and others (2010) see nothing there that other dinosaurs do not have. Guess: sleep instead of death, and giving venom to people.
 */
public class DinoVenomGoal extends Goal {
    private static final int B = DinoAnimations.BLEND;
    /** Ticks of the clip envenom: the teeth meet, chew three times, let go, the hop starts, the end. */
    private static final int STRIKE = B + 6, LOOSE = B + 26, HOP = B + 28, LENGTH = B + 44;
    private static final int[] CHEWS = {B + 12, B + 18, B + 24};
    /** From the middle of a grown one to its teeth when it strikes, measured on the model. */
    private static final double REACH = 0.55D;
    private static final double RANGE = 12.0D;
    /** Ticks until the glands are full again; most arrows for one dose. */
    private static final int REFILL = 1200, ARROWS = 8;

    private enum Part { GO, BITE, BIDE }

    private final BaseDinoEntity dino;
    private Part part = Part.GO;
    @Nullable
    private LivingEntity prey;
    @Nullable
    private Player giver;
    private boolean meal, over;
    private int ticks, nextLook, slept;

    public DinoVenomGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    // ------------------------------------------------------------------ the player's side
    public static boolean takes(ItemStack stack) {
        return stack.is(Items.GLASS_BOTTLE) || stack.is(Items.ARROW);
    }

    public void offer(Player player, ItemStack stack) {
        if (giver != null || part == Part.BITE && prey != null) return;
        if (dino.venomIn() > 0) {
            player.displayClientMessage(Component.translatable("message.ingen_genes.venom.empty", dino.getDisplayName(), (dino.venomIn() + 19) / 20), true);
            return;
        }
        if (dino.getTarget() != null || !fit()) return;
        giver = player;
        player.displayClientMessage(Component.translatable("message.ingen_genes.venom.start", dino.getDisplayName()), true);
    }

    @Nullable
    private InteractionHand hand() {
        if (giver == null) return null;
        for (InteractionHand h : InteractionHand.values()) if (takes(giver.getItemInHand(h))) return h;
        return null;
    }

    private void fill() {
        InteractionHand h = hand();
        if (giver == null || h == null) return;
        ItemStack held = giver.getItemInHand(h), full;
        PotionContents venom = new PotionContents(Optional.empty(), Optional.of(0xD6B646), List.of(new MobEffectInstance(DrowseEffect.holder(), DrowseEffect.DOSE)));
        if (held.is(Items.GLASS_BOTTLE)) {
            full = new ItemStack(Items.SPLASH_POTION);
            full.set(DataComponents.ITEM_NAME, Component.translatable("item.ingen_genes.venom_flask"));
        } else {
            full = new ItemStack(Items.TIPPED_ARROW, Math.min(ARROWS, held.getCount()));
            full.set(DataComponents.ITEM_NAME, Component.translatable("item.ingen_genes.venom_arrow"));
        }
        full.set(DataComponents.POTION_CONTENTS, venom);
        held.consume(full.getCount(), giver);
        if (!giver.getInventory().add(full)) giver.drop(full, false);
        dino.spendVenom(REFILL);
        dino.playSound(SoundEvents.BOTTLE_FILL, 0.8F, 1.3F);
    }

    // ------------------------------------------------------------------ when
    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.8F && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isDinoSleeping() && dino.expelledTicks() <= 0;
    }

    private boolean fair(LivingEntity e) {
        return e.isAlive() && e != dino && DrowseEffect.affects(e) && !e.hasEffect(DrowseEffect.holder()) && !(e instanceof Player) && !e.isInvulnerable() && !e.isPassenger() && !e.isInWater();
    }

    private boolean monster(LivingEntity e) {
        return e instanceof Enemy && e instanceof Mob m && !e.hasCustomName() && fair(e) && (m.getTarget() != null || e.distanceToSqr(dino) < 64.0D);
    }

    @Override
    public boolean canUse() {
        if (!fit()) {
            giver = null;
            return false;
        }
        if (giver != null) return true;
        if (dino.venomIn() > 0 || dino.tickCount < nextLook) return false;
        nextLook = dino.tickCount + 5;
        LivingEntity t = dino.getTarget();
        if (t != null && fair(t) && dino.distanceToSqr(t) < RANGE * RANGE) {
            prey = t;
            meal = true;
            return true;
        }
        if (t != null || dino.isInLove()) return false;
        double least = Double.MAX_VALUE;
        prey = null;
        meal = false;
        for (LivingEntity e : dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(RANGE, 4.0D, RANGE), this::monster)) {
            double d = dino.distanceToSqr(e) - (((Mob) e).getTarget() instanceof Player ? 200.0D : 0.0D);
            if (d < least && dino.getSensing().hasLineOfSight(e)) {
                least = d;
                prey = e;
            }
        }
        return prey != null;
    }

    @Override
    public boolean canContinueToUse() {
        if (over || !fit()) return false;
        if (giver != null) return part == Part.BITE && ticks >= LOOSE || giver.isAlive() && giver.distanceToSqr(dino) < 256.0D && hand() != null;
        return prey != null && prey.isAlive() && (part == Part.BITE || prey.distanceToSqr(dino) < 900.0D);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        over = false;
        slept = 0;
        next(Part.GO);
    }

    @Override
    public void stop() {
        if (giver != null && !(part == Part.BITE && ticks >= LOOSE)) giver.displayClientMessage(Component.translatable("message.ingen_genes.venom.gone", dino.getDisplayName()), true);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setAggressive(false);
        dino.getNavigation().stop();
        if (meal && prey != null && prey.isAlive() && DrowseEffect.asleep(prey)) dino.setTarget(prey); // DinoHuntGoal does the rest
        giver = null;
        prey = null;
        nextLook = dino.tickCount + 40;
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(p == Part.BITE ? DinoAnimations.ACT_ENVENOM : DinoAnimations.ACT_NONE);
        dino.setAggressive(false);
        if (p != Part.GO) dino.getNavigation().stop();
    }

    // ------------------------------------------------------------------ what it does
    @Override
    public void tick() {
        ticks++;
        LivingEntity to = giver != null ? giver : prey;
        if (to == null || !(dino.level() instanceof ServerLevel level)) return;
        switch (part) {
            case GO -> go(to);
            case BITE -> bite(level, to);
            case BIDE -> bide(to);
        }
    }

    private double reach(LivingEntity to) {
        return REACH * dino.getAgeScale() * dino.getScale() + to.getBbWidth() * 0.5D;
    }

    private void go(LivingEntity to) {
        double dx = to.getX() - dino.getX(), dz = to.getZ() - dino.getZ(), d = Math.sqrt(dx * dx + dz * dz);
        if (ticks > 260) {
            over = true;
            nextLook = dino.tickCount + 200;
            return;
        }
        if (d < reach(to) + 0.12D && Math.abs(to.getY() - dino.getY()) < 1.5D) {
            turn(to, 40.0F);
            dino.getNavigation().stop();
            next(Part.BITE);
            return;
        }
        boolean dash = giver == null;
        dino.setAggressive(dash);
        double speed = dash ? 1.0D : DinoSpecies.STROLL_MULT * 1.6D;
        if (d < 2.5D && Math.abs(to.getY() - dino.getY()) < 1.0D && !dino.horizontalCollision) dino.getMoveControl().setWantedPosition(to.getX(), to.getY(), to.getZ(), speed);
        else if (ticks % 6 == 1) dino.getNavigation().moveTo(to, speed);
    }

    private void bite(ServerLevel level, LivingEntity to) {
        dino.setDinoAction(DinoAnimations.ACT_ENVENOM);
        if (ticks < HOP) {
            dino.getNavigation().stop();
            turn(to, 20.0F);
            if (giver == null && ticks < LOOSE) grip(to);
        }
        if (ticks == STRIKE) {
            dino.playSound(SoundEvents.FOX_BITE, 0.8F, 1.1F);
            wound(to);
        }
        for (int c : CHEWS) if (ticks == c) {
            dino.playSound(SoundEvents.GENERIC_EAT, 0.5F, 1.5F);
            Vec3 at = mouth(to);
            level.sendParticles(ParticleTypes.FALLING_HONEY, at.x, at.y, at.z, 3, 0.05D, 0.05D, 0.05D, 0.0D);
        }
        if (ticks == LOOSE) {
            if (giver != null) fill();
            else {
                to.addEffect(new MobEffectInstance(DrowseEffect.holder(), DrowseEffect.DOSE), dino);
                dino.spendVenom(REFILL);
            }
        }
        if (ticks == HOP) {
            Vec3 back = dino.position().subtract(to.position()).multiply(1.0D, 0.0D, 1.0D);
            back = back.lengthSqr() < 0.01D ? dino.getForward().scale(-1.0D) : back.normalize();
            dino.setDeltaMovement(back.x * 0.5D, 0.32D, back.z * 0.5D);
            dino.hasImpulse = true;
        }
        if (ticks < LENGTH) return;
        if (giver != null) over = true;
        else next(Part.BIDE);
    }

    private Vec3 mouth(LivingEntity to) {
        Vec3 way = to.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D).normalize();
        return dino.position().add(way.scale(REACH * dino.getScale())).add(0.0D, dino.getBbHeight() * 0.55D, 0.0D);
    }

    /** Hardly a scratch; what counts is the venom. */
    private void wound(LivingEntity to) {
        if (giver == null) to.hurt(dino.damageSources().mobAttack(dino), 1.0F);
    }

    /** While the teeth are in it, it stands still and has no time to bite back. */
    private void grip(LivingEntity to) {
        if (to instanceof Mob m) {
            m.getNavigation().stop();
            m.setTarget(null);
            m.setLastHurtByMob(null);
            if (m instanceof Creeper c) c.setSwellDir(-1);
        }
        to.setDeltaMovement(0.0D, Math.min(0.0D, to.getDeltaMovement().y), 0.0D);
    }

    /** Never near enough to be hit, never so far that it loses sight of it. */
    private void bide(LivingEntity to) {
        if (DrowseEffect.asleep(to) && ++slept > (meal ? 20 : 60) || ticks > 500 || !to.hasEffect(DrowseEffect.holder()) && ticks > 5) {
            over = true;
            return;
        }
        boolean harmless = DrowseEffect.asleep(to);
        double d = Math.sqrt(dino.distanceToSqr(to));
        if (!harmless && d < 3.2D) {
            if (ticks % 8 == 1 || dino.getNavigation().isDone()) {
                Vec3 away = net.minecraft.world.entity.ai.util.DefaultRandomPos.getPosAway(dino, 7, 3, to.position());
                if (away != null) dino.getNavigation().moveTo(away.x, away.y, away.z, 1.0D);
            }
            dino.setAggressive(true);
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            return;
        }
        if (!dino.getNavigation().isDone() && d < 5.0D && !harmless) return; // still on its way out
        dino.setAggressive(false);
        if (d > 7.0D) {
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            if (ticks % 10 == 1) dino.getNavigation().moveTo(to, DinoSpecies.STROLL_MULT * 1.6D);
            return;
        }
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_BIDE);
        turn(to, 12.0F);
    }

    private void turn(LivingEntity to, float step) {
        float yaw = (float) (Mth.atan2(to.getZ() - dino.getZ(), to.getX() - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, step));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
    }
}
