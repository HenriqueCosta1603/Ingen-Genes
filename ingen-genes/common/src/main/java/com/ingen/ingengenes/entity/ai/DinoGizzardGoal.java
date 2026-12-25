package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Swallows stones (Shunosaurus, NewDinos.grinds): walks to gravel or bare rock, picks up a pebble, lifts its head as high as it goes and
 * gulps it down (the "gulp" animation). Up to three of them lie in its belly and grind its food, so it gets hungry later; one after the other
 * wears away, and what is left lies beside the dead animal as flint. Gravel or flint that somebody throws down comes first.
 * Fact: polished stones were found with skeletons of this animal. Disputed: that the stones in sauropods ground food (Wings & Sander 2007).
 */
public class DinoGizzardGoal extends Goal {
    private static final int CLIP = 100;
    private static final int GRAB = DinoAnimations.BLEND + 22;
    private static final int GULP_ONE = DinoAnimations.BLEND + 57;
    private static final int GULP_TWO = DinoAnimations.BLEND + 70;
    private static final int WALK = 400;
    private static final int RANGE = 12;
    /** Blocks from the middle of a grown one to its lips on the ground (measured on the model). */
    private static final double AHEAD = 3.9D;

    private final BaseDinoEntity dino;
    @Nullable
    private Vec3 pebble;
    @Nullable
    private ItemEntity thrown;
    private ItemStack mouth = ItemStack.EMPTY;
    private int walking;
    private int ticks;
    private int readyAt;

    public DinoGizzardGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isInWater()
                && !dino.isPassenger() && !dino.isLeashed() && !dino.isInLove() && dino.hurtTime == 0;
    }

    @Override
    public boolean canUse() {
        if (dino.growth() < 0.3F || dino.grit() >= BaseDinoEntity.MOST_GRIT || !calm() || dino.getRandom().nextInt(reducedTickDelay(20)) != 0) return false;
        thrown = null;
        pebble = null;
        for (ItemEntity item : dino.level().getEntitiesOfClass(ItemEntity.class, dino.getBoundingBox().inflate(10.0D, 3.0D, 10.0D), i -> i.onGround() && stone(i.getItem()))) {
            if (thrown == null || dino.distanceToSqr(item) < dino.distanceToSqr(thrown)) thrown = item;
        }
        if (thrown != null) pebble = thrown.position();
        else if (dino.tickCount >= readyAt) search();
        return pebble != null;
    }

    private static boolean stone(ItemStack stack) {
        return stack.is(Items.GRAVEL) || stack.is(Items.FLINT);
    }

    private static boolean stony(BlockState state) {
        return state.is(Blocks.GRAVEL) || state.is(Blocks.STONE) || state.is(Blocks.COBBLESTONE) || state.is(Blocks.MOSSY_COBBLESTONE) || state.is(Blocks.ANDESITE)
                || state.is(Blocks.DIORITE) || state.is(Blocks.GRANITE) || state.is(Blocks.TUFF);
    }

    /** The nearest of a few places looked at: stones that lie open to the sky, not the floor of a cave or of a house. */
    private void search() {
        readyAt = dino.tickCount + 100;
        double best = Double.MAX_VALUE;
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        BlockPos o = dino.blockPosition();
        for (int dx = -RANGE; dx <= RANGE; dx++) {
            for (int dz = -RANGE; dz <= RANGE; dz++) {
                double d = dx * dx + dz * dz;
                if (d >= best) continue;
                for (int dy = 1; dy >= -3; dy--) {
                    at.set(o.getX() + dx, o.getY() + dy, o.getZ() + dz);
                    if (!stony(dino.level().getBlockState(at)) || !dino.level().getBlockState(at.above()).isAir() || !dino.level().canSeeSky(at.above())) continue;
                    best = d;
                    pebble = new Vec3(at.getX() + 0.5D, at.getY() + 1.0D, at.getZ() + 0.5D);
                    break;
                }
            }
        }
    }

    @Override
    public void start() {
        walking = 0;
        ticks = 0;
        mouth = ItemStack.EMPTY;
    }

    @Override
    public boolean canContinueToUse() {
        return pebble != null && calm() && walking < WALK && ticks < CLIP && (thrown == null || ticks >= GRAB || thrown.isAlive());
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private double ahead() {
        return AHEAD * dino.getAgeScale() * dino.getScale();
    }

    @Override
    public void tick() {
        if (pebble == null) return;
        Vec3 to = pebble.subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        double off = to.length() - ahead();
        if (ticks == 0) {
            walking++;
            if (off > 0.3D) {
                if (off < 1.5D) {
                    dino.getNavigation().stop();
                    dino.getMoveControl().setWantedPosition(pebble.x, pebble.y, pebble.z, DinoSpecies.STROLL_MULT);
                } else if (walking % 20 == 1 && !dino.getNavigation().moveTo(pebble.x, pebble.y, pebble.z, DinoSpecies.STROLL_MULT)) {
                    walking = WALK;
                }
                return;
            }
            dino.getNavigation().stop();
            float yaw = (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F;
            dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 4.0F));
            dino.yBodyRot = dino.yHeadRot = dino.getYRot();
            dino.setXRot(0.0F);
            if (off < -0.3D) { // it stands on it: a step back
                Vec3 back = Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(-0.06D);
                dino.setDeltaMovement(back.x, dino.getDeltaMovement().y, back.z);
                return;
            }
            if (Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) > 5.0F) return;
        }
        dino.getNavigation().stop();
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        dino.setDinoAction(DinoAnimations.ACT_GULP);
        ticks++;
        if (ticks == GRAB) grab();
        if (ticks == GULP_ONE) dino.playSound(SoundEvents.GENERIC_DRINK, 0.8F, 0.5F);
        if (ticks == GULP_TWO) {
            dino.playSound(SoundEvents.GENERIC_DRINK, 1.0F, 0.4F);
            dino.playSound(SoundEvents.STONE_HIT, 0.5F, 0.5F);
            if (!mouth.isEmpty()) dino.setGrit(dino.grit() + 1);
        }
    }

    private void grab() {
        if (!(dino.level() instanceof ServerLevel server) || pebble == null) return;
        dino.playSound(SoundEvents.GRAVEL_HIT, 1.0F, 0.8F);
        if (thrown != null) {
            if (!thrown.isAlive()) return;
            mouth = thrown.getItem().copyWithCount(1);
            thrown.getItem().shrink(1);
            if (thrown.getItem().isEmpty()) thrown.discard();
            else thrown.setItem(thrown.getItem().copy());
            server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, mouth), pebble.x, pebble.y + 0.2D, pebble.z, 6, 0.1D, 0.1D, 0.1D, 0.03D);
            return;
        }
        mouth = new ItemStack(Items.FLINT); // a pebble: the block stays
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, server.getBlockState(BlockPos.containing(pebble).below())), pebble.x, pebble.y + 0.1D, pebble.z, 12, 0.2D, 0.05D, 0.2D, 0.05D);
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_GULP) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        readyAt = dino.tickCount + (ticks >= GULP_TWO ? 600 + dino.getRandom().nextInt(1200) : 200);
        thrown = null;
        pebble = null;
    }
}
