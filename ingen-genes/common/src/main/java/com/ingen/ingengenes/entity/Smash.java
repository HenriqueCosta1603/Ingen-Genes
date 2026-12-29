package com.ingen.ingengenes.entity;

import com.ingen.ingengenes.InGenGenes;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;

/** 2.0.78: the blow of a mantis shrimp, also of a dinosaur with its gene (ExtraGene.CLUB_STRIKE): so fast that the water boils behind it, and the bubble hits a second time. It stuns, and it breaks glass and ice. */
public final class Smash {
    public static final TagKey<Block> BRITTLE = TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "club_breaks"));

    private Smash() {}

    /** @return whether it did any harm */
    public static boolean blow(LivingEntity from, LivingEntity target, float damage, int stun) {
        if (!(from.level() instanceof ServerLevel level)) return false;
        boolean hit = damage <= 0.0F;
        if (damage > 0.0F) {
            target.invulnerableTime = 0;
            hit = target.hurt(from.damageSources().mobAttack(from), damage);
        }
        burst(level, target.position().add(0.0D, target.getBbHeight() * 0.5D, 0.0D), target.isInWater(), Math.max(0.15D, target.getBbWidth() * 0.35D));
        if (hit && stun > 0) stun(from, target, stun);
        return hit;
    }

    /** It reels: hardly moves, sees double, strikes weakly. */
    public static void stun(LivingEntity from, LivingEntity target, int ticks) {
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, ticks, 5, false, false), from);
        target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, ticks, 1, false, false), from);
        if (target instanceof Player) target.addEffect(new MobEffectInstance(MobEffects.CONFUSION, ticks + 40, 0, false, false), from);
        if (target instanceof net.minecraft.world.entity.Mob m) m.getNavigation().stop();
        if (target.level() instanceof ServerLevel level) level.sendParticles(ParticleTypes.CRIT, target.getX(), target.getY() + target.getBbHeight() + 0.1D, target.getZ(), 10, target.getBbWidth() * 0.4D, 0.05D, target.getBbWidth() * 0.4D, 0.05D);
    }

    /** The bubble behind the club falls in with a crack and a spark of light. */
    public static void burst(ServerLevel level, Vec3 at, boolean wet, double wide) {
        level.sendParticles(ParticleTypes.ELECTRIC_SPARK, at.x, at.y, at.z, 3, 0.02D, 0.02D, 0.02D, 0.02D);
        if (wet) level.sendParticles(ParticleTypes.BUBBLE, at.x, at.y, at.z, 26, wide, wide, wide, 0.12D);
        else level.sendParticles(ParticleTypes.CLOUD, at.x, at.y, at.z, 6, wide, wide, wide, 0.03D);
        level.playSound(null, at.x, at.y, at.z, SoundEvents.TRIDENT_HIT, SoundSource.NEUTRAL, 0.7F, 1.9F);
    }

    /** Goes to pieces and gives nothing; ice turns to water. */
    public static void shatter(ServerLevel level, BlockPos p, LivingEntity from) {
        boolean ice = level.getBlockState(p).is(Blocks.ICE);
        level.destroyBlock(p, false, from);
        if (ice && !level.dimensionType().ultraWarm()) level.setBlockAndUpdate(p, Blocks.WATER.defaultBlockState());
    }
}
