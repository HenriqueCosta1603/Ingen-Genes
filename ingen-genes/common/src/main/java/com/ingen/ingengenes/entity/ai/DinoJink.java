package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;

/**
 * The ringed tail draws the bite away from the body (NewDinos.jinks). A runner with a hunter at its heels throws itself to one side
 * while the tail swings out to the other; a blow from behind mostly catches the tail, does a third of the harm and leaves the attacker
 * with a mouthful of down. A blow from the front, an arrow, or one that finds it asleep, held or in the water does full harm.
 * Fact: dark and pale rings on a very long tail, a mask and a pale belly (Smithwick et al. 2017). Guess: that the rings worked like this.
 */
public final class DinoJink {
    /** Ticks until it can throw itself aside again. */
    private static final int BREATH = 34;
    /** Part of the blows from behind that catch the tail. */
    private static final float DECOY = 0.65F;
    private static final float HARM = 0.35F;
    /** Ticks an animal needs to get rid of the down. */
    private static final int MOUTHFUL = 30;
    private static final ItemParticleOption DOWN = new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.FEATHER));

    private final BaseDinoEntity dino;
    private int readyAt;

    public DinoJink(BaseDinoEntity dino) {
        this.dino = dino;
    }

    private boolean free() {
        return dino.onGround() && !dino.isInWater() && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isPassenger() && !dino.isLeashed();
    }

    /** Called while it runs: true if the hunter was close enough and it jumped, so that the way has to be planned anew. */
    public boolean from(LivingEntity hunter) {
        double reach = 1.6D + (hunter.getBbWidth() + dino.getBbWidth()) * 0.5D;
        if (dino.tickCount < readyAt || !free() || dino.distanceToSqr(hunter) > reach * reach) return false;
        leap(hunter.position());
        return true;
    }

    private void leap(Vec3 danger) {
        readyAt = dino.tickCount + BREATH;
        Vec3 away = dino.position().subtract(danger).multiply(1.0D, 0.0D, 1.0D);
        away = away.lengthSqr() < 0.01D ? Vec3.directionFromRotation(0.0F, dino.getYRot()) : away.normalize();
        Vec3 to = away.yRot(dino.getRandom().nextBoolean() ? 1.05F : -1.05F).scale(0.62D);
        if (!dino.level().noCollision(dino, dino.getBoundingBox().move(to.scale(2.0D)).move(0.0D, 0.3D, 0.0D))) { // a wall there: the other side
            to = away.scale(2.0D * to.dot(away)).subtract(to);
        }
        dino.getNavigation().stop();
        dino.setDeltaMovement(to.x, 0.28D, to.z);
        dino.hasImpulse = true;
        dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.JINK);
        dino.playSound(SoundEvents.PLAYER_ATTACK_NODAMAGE, 0.5F, 1.7F);
    }

    /** What is left of a blow: a third if it caught the tail. */
    public float take(DamageSource source, float amount) {
        if (!(source.getEntity() instanceof LivingEntity who) || source.getDirectEntity() != who || who == dino || amount <= 0.0F
                || source.is(DamageTypeTags.BYPASSES_ARMOR) || source.is(DamageTypeTags.IS_EXPLOSION) || dino.invulnerableTime > 10
                || !free() || dino.inFront(who.position(), 100.0F) || dino.getRandom().nextFloat() >= DECOY) return amount;
        if (dino.level() instanceof ServerLevel level) {
            Vec3 tail = dino.position().add(Vec3.directionFromRotation(0.0F, dino.yBodyRot).scale(-0.45D * dino.growth()));
            level.sendParticles(DOWN, tail.x, dino.getY() + dino.getBbHeight() * 0.6D, tail.z, 10, 0.12D, 0.06D, 0.12D, 0.05D);
        }
        if (dino.getRandom().nextInt(4) == 0) dino.spawnAtLocation(Items.FEATHER);
        if (who instanceof BaseDinoEntity hunter) hunter.gag(MOUTHFUL);
        leap(who.position());
        return amount * HARM;
    }
}
