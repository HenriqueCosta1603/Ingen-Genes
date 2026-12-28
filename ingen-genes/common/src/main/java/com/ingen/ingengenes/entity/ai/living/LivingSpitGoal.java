package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.EnumSet;

/**
 * 2.0.74: the spitting cobra (LivingHabits.spits). Raised, hood open, it spits at the eyes of its enemy and slips away while that one sees nothing.
 * A raised shield or a carved pumpkin on the head keeps the venom off; milk washes it out, as it does every effect.
 */
public class LivingSpitGoal extends Goal {
    /** Ticks of the "spit" clip, and the one at which the venom leaves. */
    private static final int CLIP = 24;
    private static final int LEAVES = 9;
    private static final int AIM = 12;
    private static final double NEAR = 1.5D;
    private static final DustParticleOptions VENOM = new DustParticleOptions(new Vector3f(0.93F, 0.90F, 0.62F), 0.5F);
    private final GeneAnimalEntity animal;
    private final double range;
    private LivingEntity target;
    private int time;
    private long again;

    public LivingSpitGoal(GeneAnimalEntity animal, LivingHabits habits) {
        this.animal = animal;
        this.range = habits.spits;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public boolean canUse() {
        target = animal.getTarget();
        if (target == null || !target.isAlive() || animal.isBaby() || animal.isInWater() || animal.level().getGameTime() < again || target.hasEffect(MobEffects.BLINDNESS)) return false;
        double d = animal.distanceTo(target);
        return d > NEAR && d < range && animal.hasLineOfSight(target);
    }

    @Override
    public void start() {
        time = 0;
        animal.getNavigation().stop();
        animal.setDinoAction(DinoAnimations.ACT_DISPLAY);
    }

    @Override
    public boolean canContinueToUse() {
        return target != null && target.isAlive() && time < AIM + CLIP;
    }

    @Override
    public void tick() {
        time++;
        animal.getLookControl().setLookAt(target, 40.0F, 40.0F);
        if (time < AIM + LEAVES) animal.faceSlowly(target, 14.0F);
        if (time == AIM) animal.setDinoAction(DinoAnimations.ACT_SPIT);
        if (time == AIM + LEAVES) spit();
    }

    private void spit() {
        if (!(animal.level() instanceof ServerLevel level)) return;
        double s = animal.getScale();
        Vec3 mouth = animal.position().add(Vec3.directionFromRotation(0.0F, animal.yBodyRot).scale(0.32D * s)).add(0.0D, 0.42D * s, 0.0D);
        Vec3 way = target.getEyePosition().subtract(mouth);
        for (int i = 1; i <= 26; i++) {
            double k = i / 26.0D, wide = 0.02D + 0.12D * k; // spreads until it is as wide as a face
            Vec3 p = mouth.add(way.scale(k)).add(0.0D, 0.10D * Math.sin(Math.PI * k), 0.0D);
            level.sendParticles(VENOM, p.x, p.y, p.z, 2, wide, wide, wide, 0.0D);
        }
        animal.playSound(SoundEvents.LLAMA_SPIT, 0.7F, 1.6F);
        again = level.getGameTime() + 160L;
        if (way.length() > range + 1.5D || !animal.hasLineOfSight(target)) return;
        if (target.isBlocking() && target.getLookAngle().dot(way.normalize()) < -0.2D) {
            level.playSound(null, target.blockPosition(), SoundEvents.SHIELD_BLOCK, target.getSoundSource(), 0.8F, 1.4F);
            return;
        }
        if (target.getItemBySlot(EquipmentSlot.HEAD).is(Items.CARVED_PUMPKIN)) return;
        target.hurt(animal.damageSources().mobAttack(animal), 1.0F);
        target.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 160, 0), animal);
        if (target instanceof Mob m) { // it no longer sees whom it was after
            m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 160, 2), animal);
            m.setTarget(null);
            m.setLastHurtByMob(null);
            m.getNavigation().stop();
        }
    }

    @Override
    public void stop() {
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        if (target != null && time >= AIM + LEAVES) {
            animal.setTarget(null);
            animal.setLastHurtByMob(null);
            animal.runFrom(target);
        }
        target = null;
    }
}
