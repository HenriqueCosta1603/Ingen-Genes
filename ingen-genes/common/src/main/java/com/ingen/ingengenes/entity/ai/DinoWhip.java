package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Whip and hammer of the great sauropods (NewDinos.smashes). The tail ends in a thin lash that may have cracked like a
 * whip (Myhrvold and Currie 1997; doubted since), here a warning that makes hunters hesitate. The neck, broad and
 * armed with bony bosses, may have been a weapon among rivals (Taylor et al. 2015); that it was also used against hunters is a guess.
 */
public final class DinoWhip {
    /** Length of the clip display, and the ticks in it where the tip reaches the end of its swing, to the left and to the right. */
    private static final int CLIP = 48, LEFT = 22, RIGHT = 46;
    /** Where the tip is then on a grown Apatosaurus, in blocks from the middle. */
    private static final double BEHIND = 9.9D, ASIDE = 5.0D, UP = 1.7D;
    private static final double HEARD = 20.0D;

    private DinoWhip() {}

    /** Call every tick of the clip display with the ticks it has been shown so far; returns the new count. */
    static int crack(BaseDinoEntity dino, int shown) {
        int at = ++shown % CLIP;
        if (at != LEFT && at != RIGHT || dino.growth() < 0.8F || !(dino.level() instanceof ServerLevel level)) return shown;
        double size = dino.getAgeScale() * dino.getScale();
        Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.yBodyRot), left = new Vec3(ahead.z, 0.0D, -ahead.x);
        Vec3 tip = dino.position().add(ahead.scale(-BEHIND * size)).add(left.scale((at == LEFT ? ASIDE : -ASIDE) * size)).add(0.0D, UP * size, 0.0D);
        level.playSound(null, tip.x, tip.y, tip.z, SoundEvents.FIREWORK_ROCKET_BLAST, dino.getSoundSource(), 2.0F, 1.5F + dino.getRandom().nextFloat() * 0.2F);
        level.sendParticles(ParticleTypes.CLOUD, tip.x, tip.y, tip.z, 6, 0.1D, 0.1D, 0.1D, 0.06D);
        level.sendParticles(ParticleTypes.CRIT, tip.x, tip.y, tip.z, 8, 0.1D, 0.1D, 0.1D, 0.4D);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, new AABB(tip, tip).inflate(1.2D), e -> e.getType() != dino.getType())) {
            e.hurt(level.damageSources().mobAttack(dino), 4.0F);
        }
        for (BaseDinoEntity hunter : DinoSenses.predators(dino, HEARD)) {
            if (hunter.bodyMass() > dino.bodyMass() * 0.5D) continue;
            hunter.awe(16); // flinches at each crack
            if (dino.getRandom().nextInt(6) == 0) hunter.expel(dino.position(), 160);
        }
        return shown;
    }

    /** The neck came down on it: whoever weighs less than a quarter goes to the ground for a moment. */
    static void floor(BaseDinoEntity dino, LivingEntity target) {
        if (dino.growth() < 0.8F) return;
        dino.playSound(SoundEvents.MACE_SMASH_GROUND, 1.2F, 0.7F);
        if (dino.level() instanceof ServerLevel level) {
            level.sendParticles(ParticleTypes.POOF, target.getX(), target.getY() + 0.2D, target.getZ(), 14, target.getBbWidth() * 0.6D, 0.1D, target.getBbWidth() * 0.6D, 0.05D);
        }
        if (target instanceof BaseDinoEntity other) {
            if (other.bodyMass() < dino.bodyMass() * 0.25D) other.hold(50);
        } else if (target.getBbWidth() < dino.getBbWidth() * 0.5F) {
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 3), dino);
        }
    }
}
