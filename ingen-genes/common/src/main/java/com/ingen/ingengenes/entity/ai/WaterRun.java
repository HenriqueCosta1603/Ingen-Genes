package com.ingen.ingengenes.entity.ai;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** 2.0.77: running over water like a basilisk: every slap of a foot leaves an air pocket, and the foot is out again before it closes. Used by the lizard and by ExtraGene.WATER_RUN. */
public final class WaterRun {
    private WaterRun() {}

    /** Open water with air over it. */
    public static boolean open(Level level, BlockPos p) {
        return level.isLoaded(p) && level.getFluidState(p).is(FluidTags.WATER) && level.getBlockState(p).getCollisionShape(level, p).isEmpty() && level.getBlockState(p.above()).isAir();
    }

    /** Height of the surface right under (or just over) the feet at that place; NaN = none there. */
    public static double surface(Level level, double x, double y, double z) {
        for (int d = 0; d <= 1; d++) {
            BlockPos p = BlockPos.containing(x, y + 0.3D - d, z);
            if (open(level, p)) return p.getY() + level.getFluidState(p).getHeight(level, p);
        }
        return Double.NaN;
    }

    /** One tick upon the water at this speed (blocks a tick). The body stays a finger deep in it, so that it still counts as being in the water. */
    public static void stride(LivingEntity mob, double surface, double vx, double vz) {
        mob.setDeltaMovement(vx, Mth.clamp((surface - 0.04D - mob.getY()) * 0.6D, -0.2D, 0.3D), vz);
        mob.resetFallDistance();
        mob.hasImpulse = true;
        if (!(mob.level() instanceof ServerLevel level) || mob.tickCount % 2 != 0) return;
        double side = (mob.tickCount % 4 == 0 ? 0.45D : -0.45D) * mob.getBbWidth(), v = Math.max(0.01D, Math.sqrt(vx * vx + vz * vz));
        Vec3 foot = new Vec3(mob.getX() - vz / v * side, surface + 0.02D, mob.getZ() + vx / v * side);
        int drops = Mth.clamp(Math.round(mob.getBbWidth() * 7.0F), 2, 8);
        level.sendParticles(ParticleTypes.SPLASH, foot.x, foot.y, foot.z, drops, 0.03D, 0.02D, 0.03D, 0.05D);
        level.sendParticles(ParticleTypes.FISHING, foot.x, foot.y, foot.z, 1, 0.02D, 0.0D, 0.02D, 0.01D);
        if (mob.tickCount % 4 == 0) mob.playSound(SoundEvents.PLAYER_SWIM, 0.12F, 1.9F);
    }
}
