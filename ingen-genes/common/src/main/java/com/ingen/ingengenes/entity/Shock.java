package com.ingen.ingengenes.entity;

import com.ingen.ingengenes.InGenGenes;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.LightningRodBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.function.Predicate;

/** 2.0.78: the discharge of an electric eel, also of a dinosaur with its gene (ExtraGene.ELECTRIC_SHOCK). Water carries it to everybody around; on land it takes a touch. Lightning rods close by give a signal. */
public final class Shock {
    private static final ResourceKey<DamageType> TYPE = ResourceKey.create(Registries.DAMAGE_TYPE, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "shock"));

    private Shock() {}

    public static boolean is(DamageSource source) { return source.is(TYPE); }

    /** aim = who gets the full strength, even out of the water when it is touched (may be null); spared = its own kind and friends. */
    public static void discharge(LivingEntity from, @Nullable LivingEntity aim, double radius, float damage, int stun, Predicate<LivingEntity> spared) {
        if (!(from.level() instanceof ServerLevel level)) return;
        boolean wet = from.isInWater();
        Vec3 at = from.position().add(0.0D, from.getBbHeight() * 0.5D, 0.0D);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, from.getBoundingBox().inflate(radius), e -> e != from && e.isAlive() && (e == aim || !spared.test(e)))) {
            if (e instanceof Player p && (p.isCreative() || p.isSpectator())) continue;
            double gap = Math.max(0.0D, from.distanceTo(e) - (from.getBbWidth() + e.getBbWidth()) * 0.5D);
            if (e != aim && (wet && e.isInWater() ? gap > radius : gap > 0.6D)) continue;
            strike(level, from, e, e == aim ? damage : damage * (float) (1.0D - 0.75D * gap / Math.max(0.1D, radius)), stun);
        }
        double w = from.getBbWidth(), h = from.getBbHeight();
        level.sendParticles(ParticleTypes.ELECTRIC_SPARK, at.x, at.y, at.z, 14 + (int) (w * 12.0D), w * 0.6D, h * 0.35D, w * 0.6D, 0.3D);
        from.playSound(SoundEvents.LIGHTNING_BOLT_IMPACT, 0.35F, 1.8F);
        rods(level, BlockPos.containing(at), 4);
    }

    /** The muscles of whoever is hit cramp: it cannot move. damage 0 = only that. */
    public static void strike(ServerLevel level, LivingEntity from, LivingEntity e, float damage, int stun) {
        if (damage > 0.0F) {
            e.invulnerableTime = 0;
            if (!e.hurt(source(level, from), damage)) return;
        }
        if (stun > 0) {
            e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, stun, 6, false, false), from);
            e.addEffect(new MobEffectInstance(MobEffects.DIG_SLOWDOWN, stun, 3, false, false), from);
        }
        e.setDeltaMovement(0.0D, Math.min(0.0D, e.getDeltaMovement().y), 0.0D);
        e.hurtMarked = true;
        level.sendParticles(ParticleTypes.ELECTRIC_SPARK, e.getX(), e.getY() + e.getBbHeight() * 0.5D, e.getZ(), 10, e.getBbWidth() * 0.4D, e.getBbHeight() * 0.3D, e.getBbWidth() * 0.4D, 0.15D);
    }

    /** A pulse on every lightning rod within reach, as the eel of an aquarium lights the lamps of its tank. */
    public static void rods(ServerLevel level, BlockPos at, int reach) {
        for (BlockPos p : BlockPos.betweenClosed(at.offset(-reach, -reach, -reach), at.offset(reach, reach, reach))) {
            BlockState s = level.getBlockState(p);
            if (s.getBlock() instanceof LightningRodBlock rod && !s.getValue(LightningRodBlock.POWERED)) rod.onLightningStrike(s, level, p.immutable());
        }
    }

    private static DamageSource source(ServerLevel level, LivingEntity from) {
        return new DamageSource(level.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(TYPE), from);
    }
}
