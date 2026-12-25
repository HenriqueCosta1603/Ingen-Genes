package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Digs a well (Einiosaurus, NewDinos.delves): a thirsty grown animal that finds no water near walks to a flat piece of loose ground, drives the horn of its nose in and
 * drags the soil back (the "delve" animation) until water seeps in. The herd comes to drink, and so does any other thirsty dinosaur (DinoDrinkGoal); the well dries up later (DinoWells).
 * The bent horn of a male needs six pulls, the short one of a female nine.
 * Fact: two bonebeds of Einiosaurus are read as herds that died of drought at the last pools (Rogers 1990). Guess: the digging, which elephants do with tusks, trunk and feet.
 */
public class DinoDelveGoal extends Goal {
    /** Ticks from one pull to the next in the clip, and when in it the horn drags through the ground. */
    private static final int PULL = 28;
    private static final int BITE = 9;
    private static final int THROW = 20;
    private static final int WALK = 300;
    private static final int RANGE = 7;
    private static final double CALL = 24.0D;

    private final BaseDinoEntity dino;
    @Nullable
    private BlockPos spot;
    private int walking;
    private int ticks;
    private int readyAt;

    public DinoDelveGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isInWater()
                && !dino.isPassenger() && !dino.isLeashed() && !dino.isInLove() && dino.hurtTime == 0;
    }

    @Override
    public boolean canUse() {
        if (dino.thirst() < 55.0F || dino.growth() < 0.7F || dino.tickCount < readyAt || !calm() || dino.getRandom().nextInt(reducedTickDelay(40)) != 0) return false;
        if (!dino.level().getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING) || dino.level().dimensionType().ultraWarm() || dino.level().isRainingAt(dino.blockPosition().above(2))) return false;
        readyAt = dino.tickCount + 100;
        for (BaseDinoEntity other : dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(16.0D, 6.0D, 16.0D), d -> d != dino)) {
            if (other.dinoAction() == DinoAnimations.ACT_DELVE) return false; // one is at it already
        }
        if (DinoSenses.findBlock(dino, 14, 3, 1, (pos, state) -> state.getFluidState().is(FluidTags.WATER) && state.getFluidState().isSource() && dino.level().getBlockState(pos.above()).isAir()) != null) return false;
        spot = DinoSenses.findBlock(dino, RANGE, 2, 0, (pos, state) -> loose(state) && flat(pos) && !dino.getBoundingBox().inflate(0.4D, 1.0D, 0.4D).intersects(new AABB(pos)));
        return spot != null;
    }

    private static boolean loose(BlockState state) {
        return state.is(Blocks.SAND) || state.is(Blocks.RED_SAND) || state.is(Blocks.GRAVEL) || state.is(Blocks.DIRT) || state.is(Blocks.COARSE_DIRT) || state.is(Blocks.ROOTED_DIRT)
                || state.is(Blocks.GRASS_BLOCK) || state.is(Blocks.CLAY) || state.is(Blocks.MUD);
    }

    /** Open ground all round, so that the water stays in and a big animal can stand there. */
    private boolean flat(BlockPos pos) {
        if (!dino.level().canSeeSky(pos.above()) || !solid(pos.below())) return false;
        for (Direction d : Direction.Plane.HORIZONTAL) {
            if (!solid(pos.relative(d)) || !dino.level().getBlockState(pos.relative(d).above()).getCollisionShape(dino.level(), pos.relative(d).above()).isEmpty()) return false;
        }
        return dino.level().getBlockState(pos.above()).isAir();
    }

    private boolean solid(BlockPos pos) {
        return dino.level().getBlockState(pos).isCollisionShapeFullBlock(dino.level(), pos);
    }

    private int needed() {
        return (dino.isMale() ? 6 : 9) * PULL;
    }

    @Override
    public void start() {
        walking = 0;
        ticks = 0;
    }

    @Override
    public boolean canContinueToUse() {
        return spot != null && calm() && walking < WALK && ticks < needed() && loose(dino.level().getBlockState(spot));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (spot == null || ticks >= needed() || !loose(dino.level().getBlockState(spot)) || !(dino.level() instanceof ServerLevel server)) return;
        Vec3 at = Vec3.atCenterOf(spot);
        Vec3 to = at.subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        double off = to.length() - NewDinos.get(dino.speciesId()).delveAhead * dino.getAgeScale() * dino.getScale();
        if (ticks == 0) {
            walking++;
            if (off > 0.3D) {
                if (off < 1.5D) {
                    dino.getNavigation().stop();
                    dino.getMoveControl().setWantedPosition(at.x, at.y, at.z, DinoSpecies.STROLL_MULT);
                } else if (walking % 20 == 1 && !dino.getNavigation().moveTo(at.x, spot.getY() + 1.0D, at.z, DinoSpecies.STROLL_MULT)) {
                    walking = WALK;
                }
                return;
            }
            dino.getNavigation().stop();
            float yaw = (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F;
            dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 4.0F));
            dino.yBodyRot = dino.yHeadRot = dino.getYRot();
            dino.setXRot(0.0F);
            if (off < -0.3D) { // too close: a step back
                Vec3 back = Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(-0.06D);
                dino.setDeltaMovement(back.x, dino.getDeltaMovement().y, back.z);
                return;
            }
            if (Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) > 5.0F) return;
        }
        dino.getNavigation().stop();
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        dino.setDinoAction(DinoAnimations.ACT_DELVE);
        ticks++;
        int beat = (ticks - DinoAnimations.BLEND) % PULL;
        if (ticks > DinoAnimations.BLEND) dig(server, beat);
        if (ticks >= needed()) strike(server);
    }

    private void dig(ServerLevel server, int beat) {
        BlockState ground = server.getBlockState(spot);
        BlockParticleOption soil = new BlockParticleOption(ParticleTypes.BLOCK, ground);
        double x = spot.getX() + 0.5D, y = spot.getY() + 1.05D, z = spot.getZ() + 0.5D;
        if (beat == BITE) {
            dino.playSound(ground.getSoundType().getBreakSound(), 1.0F, 0.6F + dino.getRandom().nextFloat() * 0.15F);
            server.sendParticles(soil, x, y, z, 14, 0.25D, 0.05D, 0.25D, 0.05D);
            server.destroyBlockProgress(dino.getId(), spot, Math.min(9, 10 * ticks / needed()));
        } else if (beat > BITE && beat < THROW && beat % 3 == 0) {
            server.sendParticles(soil, x, y, z, 6, 0.3D, 0.05D, 0.3D, 0.05D);
        } else if (beat == THROW) {
            dino.playSound(ground.getSoundType().getHitSound(), 0.9F, 0.7F);
            server.sendParticles(soil, x, y + 0.4D, z, 30, 0.5D, 0.3D, 0.5D, 0.15D);
            if (ticks > needed() * 2 / 3) server.sendParticles(ParticleTypes.SPLASH, x, y, z, 8, 0.25D, 0.02D, 0.25D, 0.0D); // it turns wet
        }
    }

    private void strike(ServerLevel server) {
        server.destroyBlockProgress(dino.getId(), spot, -1);
        dino.wells().dig(server, spot);
        dino.playSound(SoundEvents.BUCKET_EMPTY, 0.8F, 0.7F);
        server.sendParticles(ParticleTypes.SPLASH, spot.getX() + 0.5D, spot.getY() + 1.0D, spot.getZ() + 0.5D, 30, 0.3D, 0.05D, 0.3D, 0.1D);
        for (BaseDinoEntity d : server.getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(CALL, 8.0D, CALL), d -> d.speciesId().equals(dino.speciesId()))) d.callToWater();
    }

    @Override
    public void stop() {
        if (spot != null && dino.level() instanceof ServerLevel server) server.destroyBlockProgress(dino.getId(), spot, -1);
        if (dino.dinoAction() == DinoAnimations.ACT_DELVE) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        spot = null;
        readyAt = dino.tickCount + 200;
    }
}
