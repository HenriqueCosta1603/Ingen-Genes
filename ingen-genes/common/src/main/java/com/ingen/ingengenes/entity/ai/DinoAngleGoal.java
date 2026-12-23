package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.animal.WaterAnimal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.Comparator;
import java.util.EnumSet;

/**
 * Fishes like a heron: walks to the edge of the water, holds only the tip of the snout in it (the "angle" animation) and waits.
 * A fish that comes near is snapped up; in water without any it still gets one now and then, so a pond without fish feeds it too.
 * Somebody who runs close by scares the fish away and the dinosaur gives up for a while.
 */
public class DinoAngleGoal extends Goal {
    /** How far the snout is in front of the hips in the animation, in widths of the body. */
    private static final double SNOUT = 2.45D;
    private static final int WALK = 600;
    /** Ticks into the "catch" animation: jaws shut, fish swallowed, end. */
    private static final int SHUT = 9;
    private static final int SWALLOW = 24;
    private static final int END = 40;
    private static final float MEAL = 35.0F;
    private static final int PATIENCE = 1800;

    private final BaseDinoEntity dino;
    @Nullable
    private BlockPos water;
    @Nullable
    private Vec3 stand;
    private int walking;
    private int waiting;
    private int nextTry;
    private int strike;
    private boolean caught;
    private int readyAt;

    public DinoAngleGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld()
                && !dino.isPassenger() && !dino.isLeashed() && dino.hurtTime == 0;
    }

    @Override
    public boolean canUse() {
        if (dino.hunger() < 40.0F || dino.tickCount < readyAt || !calm()) return false;
        if (dino.getRandom().nextInt(reducedTickDelay(40)) != 0) return false;
        return findPlace();
    }

    /** Some block of open water with firm ground at the right distance from it, the nearest of those tried. */
    private boolean findPlace() {
        water = null;
        stand = null;
        double reach = dino.getBbWidth() * SNOUT, best = Double.MAX_VALUE;
        for (int i = 0; i < 90; i++) {
            BlockPos at = dino.blockPosition().offset(dino.getRandom().nextInt(33) - 16, 0, dino.getRandom().nextInt(33) - 16);
            for (int dy = 1; dy >= -4; dy--) {
                BlockPos w = at.above(dy);
                if (!open(w)) continue;
                for (int k = 0; k < 8; k++) {
                    double a = k * Math.PI / 4.0D;
                    Vec3 s = new Vec3(w.getX() + 0.5D + Math.cos(a) * reach, w.getY() + 1.0D, w.getZ() + 0.5D + Math.sin(a) * reach);
                    double d = dino.position().distanceToSqr(s);
                    if (d < best && firm(BlockPos.containing(s)) && pond(w)) {
                        best = d;
                        water = w;
                        stand = s;
                    }
                }
                break;
            }
        }
        return stand != null;
    }

    private boolean open(BlockPos pos) {
        return dino.level().getFluidState(pos).is(FluidTags.WATER) && dino.level().getFluidState(pos).isSource() && dino.level().getBlockState(pos.above()).isAir();
    }

    private boolean firm(BlockPos pos) {
        Level level = dino.level();
        return level.getBlockState(pos.below()).isFaceSturdy(level, pos.below(), Direction.UP) && level.getFluidState(pos).isEmpty()
                && level.getBlockState(pos).getCollisionShape(level, pos).isEmpty() && level.getBlockState(pos.above()).getCollisionShape(level, pos.above()).isEmpty();
    }

    /** Not a puddle or the ditch of a field: at least half of the 5x5 around it is water. */
    private boolean pond(BlockPos pos) {
        int n = 0;
        for (BlockPos p : BlockPos.betweenClosed(pos.offset(-2, 0, -2), pos.offset(2, 0, 2))) if (dino.level().getFluidState(p).is(FluidTags.WATER)) n++;
        return n >= 13;
    }

    @Override
    public void start() {
        walking = 0;
        waiting = 0;
        strike = 0;
        nextTry = pause();
    }

    private int pause() {
        return 100 + dino.getRandom().nextInt(180);
    }

    private boolean disturbed() {
        Player near = dino.level().getNearestPlayer(dino, 9.0D);
        return near != null && !near.isSpectator() && near.isSprinting();
    }

    @Override
    public boolean canContinueToUse() {
        if (water == null || stand == null || !calm() || walking > WALK || waiting > PATIENCE) return false;
        if (strike > 0) return true;
        return dino.hunger() >= 12.0F && open(water) && !(waiting > 0 && disturbed());
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (water == null || stand == null) return;
        if (waiting == 0) {
            walking++;
            double off = dino.position().subtract(stand).horizontalDistanceSqr();
            if (off > 0.2D) {
                if (off < 5.0D) { // the path ends some way short of the place: the last steps go straight
                    dino.getNavigation().stop();
                    dino.getMoveControl().setWantedPosition(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT * 1.3D);
                } else if (walking % 20 == 1 && !dino.getNavigation().moveTo(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT * 1.3D)) walking = WALK + 1;
                return;
            }
        }
        dino.getNavigation().stop();
        float yaw = (float) (Mth.atan2(water.getZ() + 0.5D - dino.getZ(), water.getX() + 0.5D - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 3.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        if (waiting == 0 && Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) > 6.0F) {
            walking++;
            return;
        }
        waiting++;
        dino.setDinoAction(DinoAnimations.ACT_ANGLE);
        if (strike > 0) {
            strikeOn();
        } else if (waiting > 30) {
            WaterAnimal fish = fish(1.6D);
            if (fish != null || waiting >= nextTry) {
                strike = 1;
                dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CATCH);
            }
        }
    }

    private Vec3 snout() {
        return dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(dino.getBbWidth() * SNOUT)).add(0.0D, -0.3D, 0.0D);
    }

    @Nullable
    private WaterAnimal fish(double r) {
        Vec3 at = snout();
        return dino.level().getEntitiesOfClass(WaterAnimal.class, new AABB(at, at).inflate(r, 1.5D, r), e -> DinoSenses.isPrey(dino, e)).stream()
                .min(Comparator.comparingDouble(e -> e.distanceToSqr(at))).orElse(null);
    }

    private void strikeOn() {
        if (!(dino.level() instanceof ServerLevel server)) return;
        Vec3 at = snout();
        if (strike == SHUT) {
            WaterAnimal fish = fish(2.2D);
            caught = fish != null || dino.getRandom().nextFloat() < 0.6F;
            if (fish != null) fish.discard(); // swallowed whole
            server.sendParticles(ParticleTypes.SPLASH, at.x, water.getY() + 1.0D, at.z, 30, 0.4D, 0.1D, 0.4D, 0.1D);
            server.sendParticles(ParticleTypes.BUBBLE, at.x, water.getY() + 0.6D, at.z, 10, 0.3D, 0.2D, 0.3D, 0.05D);
            dino.playSound(SoundEvents.FISHING_BOBBER_SPLASH, 0.6F, 0.8F + dino.getRandom().nextFloat() * 0.3F);
        } else if (strike == SWALLOW && caught) {
            Vec3 mouth = dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(dino.getBbWidth() * 1.9D)).add(0.0D, dino.getBbHeight() * 1.15D, 0.0D);
            server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.COD)), mouth.x, mouth.y, mouth.z, 10, 0.2D, 0.2D, 0.2D, 0.05D);
            dino.playSound(SoundEvents.GENERIC_EAT, 0.8F, 0.6F);
            dino.feed(MEAL);
            if (dino.getRandom().nextInt(5) == 0 && server.getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT)) { // one slips out of the jaws onto the bank
                Vec3 back = dino.position().subtract(at).multiply(0.06D, 0.0D, 0.06D);
                ItemEntity item = new ItemEntity(server, mouth.x, mouth.y, mouth.z, new ItemStack(Items.COD), back.x, 0.15D, back.z);
                item.setDefaultPickUpDelay();
                server.addFreshEntity(item);
            }
        }
        if (++strike > END) {
            strike = 0;
            caught = false;
            nextTry = waiting + pause();
        }
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_ANGLE) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        readyAt = dino.tickCount + (waiting > 0 ? 400 : 100);
        water = null;
        stand = null;
        strike = 0;
    }
}
