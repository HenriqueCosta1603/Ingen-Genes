package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.BaseFireBlock;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.FarmBlock;
import net.minecraft.world.level.block.LayeredCauldronBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;
import org.joml.Vector3f;

import java.util.EnumSet;

/**
 * Water from the air (Wuerhosaurus, NewDinos.dews). At dawn, and in any rain, it stands under the open sky with the rump up and lets the water run together on its plates: up to three loads.
 * It shakes one load off, like a wet dog, over whoever burns, over a wild fire, over a blaze that attacks, or over a field that is dry. Bottles and buckets are filled at its flank.
 * Fact: bony plates in two rows, full of furrows for blood vessels, under a sheath of horn; it lived in a dry basin with lakes. That dew was caught on them is made up, after
 * the darkling beetles of the Namib and the thorny devil, which do drink the water that settles on their backs.
 */
public class DinoDewGoal extends Goal {
    /** Most loads it carries; ticks until one has run together. */
    public static final int MOST = 3;
    private static final int LOAD = 160;
    /** Length of the clip drench in ticks, and between which of them the water flies. */
    private static final int CLIP = DinoAnimations.BLEND + 48, FIRST = DinoAnimations.BLEND + 12, LAST = DinoAnimations.BLEND + 34;
    /** Blocks: where it looks for work, how far the water flies, how near it goes. */
    private static final int SEE = 12;
    private static final double FLY = 7.0D, NEAR = 4.5D;

    private static final DustParticleOptions DROP = new DustParticleOptions(new Vector3f(0.60F, 0.82F, 0.96F), 1.1F);

    private enum Part { GATHER, GO, DRENCH }

    private final BaseDinoEntity dino;
    private Part part = Part.GATHER;
    @Nullable
    private LivingEntity who;
    @Nullable
    private Vec3 spot;
    private int ticks, nextField, nextShake;
    private boolean over;

    public DinoDewGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    // ------------------------------------------------------------------ when
    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.8F && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isVehicle() && !dino.isLeashed() && dino.expelledTicks() <= 0;
    }

    /** Dew falls from the end of the night until the sun is up; rain is as good. */
    private boolean wet() {
        BlockPos head = dino.blockPosition().above(2);
        if (!dino.level().dimensionType().natural() || !dino.level().canSeeSky(head)) return false;
        long hour = dino.level().getDayTime() % 24000L;
        return hour >= 22600L || hour < 1200L || dino.level().isRainingAt(head);
    }

    private boolean thirstyWork() {
        return dino.dew() < MOST && wet() && dino.getTarget() == null && !dino.isInLove() && dino.hurtTime == 0;
    }

    @Override
    public boolean canUse() {
        if ((dino.tickCount + dino.getId()) % 5 != 0 || !fit()) return false;
        if (dino.dew() > 0 && dino.tickCount >= nextShake && work()) {
            part = Part.GO;
            return true;
        }
        part = Part.GATHER;
        return (dino.tickCount + dino.getId()) % 20 == 0 && thirstyWork();
    }

    @Override
    public boolean canContinueToUse() {
        return !over && fit() && (part != Part.GATHER || thirstyWork());
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        over = false;
        if (dino.isDinoSleeping()) dino.setDinoSleeping(false);
        next(part);
    }

    @Override
    public void stop() {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        if (part != Part.GATHER) nextShake = dino.tickCount + 40;
        who = null;
        spot = null;
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(p == Part.GATHER ? DinoAnimations.ACT_GATHER : p == Part.DRENCH ? DinoAnimations.ACT_DRENCH : DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }

    // ------------------------------------------------------------------ what needs water
    private boolean needy(LivingEntity e) {
        if (!e.isAlive() || e.isSpectator()) return false;
        if (e.isOnFire() && !e.fireImmune()) return !(e instanceof Player p && p.isCreative()) && (e instanceof Player || e instanceof AbstractVillager || e.getType() == dino.getType() || e instanceof net.minecraft.world.entity.animal.Animal);
        return e.isSensitiveToWater() && e instanceof Mob m && (m.getTarget() instanceof Player || m.getTarget() instanceof AbstractVillager || m.getTarget() != null && m.getTarget().getType() == dino.getType());
    }

    /** Whoever burns comes first, then blazes, then fire, then fields. */
    private boolean work() {
        who = null;
        spot = null;
        double least = Double.MAX_VALUE;
        for (LivingEntity e : dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(SEE, 5.0D, SEE), this::needy)) {
            double d = e.distanceToSqr(dino) + (e.isOnFire() ? 0.0D : 1000.0D);
            if (d < least && (e == dino || dino.getSensing().hasLineOfSight(e))) {
                least = d;
                who = e;
            }
        }
        if (who != null) {
            spot = who.position();
            return true;
        }
        if (dino.getTarget() != null || (dino.tickCount + dino.getId()) % 20 != 0) return false;
        BlockPos fire = null;
        double near = Double.MAX_VALUE;
        for (BlockPos p : around(SEE, 3)) {
            if (!wild(dino.level().getBlockState(p), p)) continue;
            double d = p.distToCenterSqr(dino.position());
            if (d < near) {
                near = d;
                fire = p.immutable();
            }
        }
        if (fire != null) {
            spot = Vec3.atBottomCenterOf(fire);
            return true;
        }
        if (dino.tickCount < nextField || dino.isDinoSleeping()) return false;
        nextField = dino.tickCount + 100;
        int n = 0;
        Vec3 sum = Vec3.ZERO;
        for (BlockPos p : around(SEE, 2)) {
            if (!dry(dino.level().getBlockState(p)) || !(dino.level().getBlockState(p.above()).getBlock() instanceof CropBlock)) continue;
            n++;
            sum = sum.add(Vec3.atBottomCenterOf(p.above()));
        }
        if (n < 3) return false;
        spot = sum.scale(1.0D / n);
        return true;
    }

    private Iterable<BlockPos> around(int wide, int high) {
        BlockPos b = dino.blockPosition();
        return BlockPos.betweenClosed(b.offset(-wide, -high, -wide), b.offset(wide, high, wide));
    }

    /** A fire that nobody laid on purpose: not one on netherrack, soul sand or the like. */
    private boolean wild(BlockState state, BlockPos p) {
        return state.getBlock() instanceof BaseFireBlock && !dino.level().getBlockState(p.below()).is(BlockTags.INFINIBURN_OVERWORLD) && !state.is(Blocks.SOUL_FIRE);
    }

    private static boolean dry(BlockState state) {
        return state.getBlock() instanceof FarmBlock && state.getValue(FarmBlock.MOISTURE) == 0;
    }

    // ------------------------------------------------------------------ what it does
    @Override
    public void tick() {
        ticks++;
        if (!(dino.level() instanceof ServerLevel level)) return;
        switch (part) {
            case GATHER -> {
                if (dino.dew() > 0 && (dino.tickCount + dino.getId()) % 5 == 0 && work()) {
                    next(Part.GO);
                    return;
                }
                if (ticks % 4 == 0) dino.drip(ParticleTypes.SPLASH, 2);
                if (ticks % 40 == 0) dino.playSound(SoundEvents.POINTED_DRIPSTONE_DRIP_WATER, 1.5F, 0.8F + dino.getRandom().nextFloat() * 0.4F);
                if (ticks % LOAD == 0) {
                    dino.quench();
                    dino.setDew(dino.dew() + 1);
                    dino.playSound(SoundEvents.BOTTLE_FILL, 1.2F, 0.7F);
                    dino.sayDew("load");
                    if (dino.dew() >= MOST) over = true;
                }
            }
            case GO -> {
                if (who != null) {
                    if (!needy(who)) {
                        over = true;
                        return;
                    }
                    spot = who.position();
                }
                if (spot == null || ticks > 160) {
                    over = true;
                    return;
                }
                double d = Math.hypot(spot.x - dino.getX(), spot.z - dino.getZ());
                if (d <= NEAR || ticks > 30 && dino.getNavigation().isDone() && d < FLY - 1.0D) {
                    next(Part.DRENCH);
                    return;
                }
                if (ticks % 10 == 1) dino.getNavigation().moveTo(spot.x, spot.y, spot.z, who != null ? DinoSpecies.RUN_MULT : DinoSpecies.STROLL_MULT * 1.4D);
            }
            case DRENCH -> {
                if (ticks == FIRST) {
                    dino.setDew(dino.dew() - 1);
                    dino.playSound(SoundEvents.WOLF_SHAKE, 2.0F, 0.5F);
                }
                if (ticks >= FIRST && ticks <= LAST) {
                    spray(level);
                    if ((ticks - FIRST) % 7 == 0) splash(level);
                }
                if (ticks >= CLIP) over = true;
            }
        }
    }

    private void spray(ServerLevel level) {
        Vec3 c = dino.position();
        for (int i = 0; i < 14; i++) {
            double a = dino.getRandom().nextDouble() * Mth.TWO_PI, r = 1.0D + Math.sqrt(dino.getRandom().nextDouble()) * (FLY - 1.0D), up = 2.4D - 1.9D * r / FLY;
            level.sendParticles(i % 2 == 0 ? ParticleTypes.SPLASH : ParticleTypes.FALLING_WATER, c.x + Math.cos(a) * r, c.y + up, c.z + Math.sin(a) * r, 1, 0.2D, 0.2D, 0.2D, 0.0D);
        }
        for (int i = 0; i < 16; i++) { // drops big enough to be seen from afar
            double a = dino.getRandom().nextDouble() * Mth.TWO_PI, r = 0.8D + dino.getRandom().nextDouble() * (FLY - 2.0D), f = r / (FLY - 1.0D);
            level.sendParticles(DROP, c.x + Math.cos(a) * r, c.y + 2.0D + 1.4D * f - 3.0D * f * f, c.z + Math.sin(a) * r, 1, 0.05D, 0.05D, 0.05D, 0.0D);
        }
        dino.drip(ParticleTypes.SPLASH, 6);
        if (ticks % 5 == 0) dino.playSound(SoundEvents.GENERIC_SPLASH, 0.5F, 1.3F);
    }

    private void splash(ServerLevel level) {
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(FLY, 4.0D, FLY), e -> e.isAlive() && e.distanceToSqr(dino) < FLY * FLY)) {
            if (e.isOnFire()) {
                e.extinguishFire();
                level.sendParticles(ParticleTypes.CLOUD, e.getX(), e.getY() + e.getBbHeight() * 0.5D, e.getZ(), 6, 0.3D, 0.4D, 0.3D, 0.02D);
                level.playSound(null, e.blockPosition(), SoundEvents.FIRE_EXTINGUISH, e.getSoundSource(), 0.7F, 1.4F);
            }
            if (e.isSensitiveToWater() && e != dino) e.hurt(level.damageSources().indirectMagic(dino, dino), 5.0F);
            if (e instanceof BaseDinoEntity o && o != dino && o.speciesId().equals(dino.speciesId()) && o.growth() < 0.8F) o.quench();
        }
        boolean first = ticks == FIRST;
        for (BlockPos p : around((int) FLY, 3)) {
            if (p.distToCenterSqr(dino.position()) > FLY * FLY) continue;
            BlockState s = level.getBlockState(p);
            if (wild(s, p)) {
                level.removeBlock(p, false);
                level.levelEvent(1009, p, 0);
            } else if (s.getBlock() instanceof FarmBlock && s.getValue(FarmBlock.MOISTURE) < FarmBlock.MAX_MOISTURE) {
                level.setBlock(p, s.setValue(FarmBlock.MOISTURE, FarmBlock.MAX_MOISTURE), 2);
            } else if (first && s.is(Blocks.CAULDRON)) {
                level.setBlockAndUpdate(p, Blocks.WATER_CAULDRON.defaultBlockState());
            } else if (first && s.is(Blocks.WATER_CAULDRON) && s.getValue(LayeredCauldronBlock.LEVEL) < 3) {
                level.setBlockAndUpdate(p, s.setValue(LayeredCauldronBlock.LEVEL, s.getValue(LayeredCauldronBlock.LEVEL) + 1));
            }
        }
    }
}
