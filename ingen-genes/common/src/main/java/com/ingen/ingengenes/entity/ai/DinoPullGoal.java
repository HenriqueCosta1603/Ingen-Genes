package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Eats from a tree with its hands: rears up, hooks a branch with the thumb claws and tugs three times (the "pull" animation).
 * Part of the leaves falls to the ground, where its young, which do not reach that high, and other plant eaters pick it up.
 * An adult does it for hungry young of its kind too, when it is not hungry itself. The tree keeps its leaves.
 */
public class DinoPullGoal extends Goal {
    private static final int WALK = 500;
    private static final int CLIP = 100;
    /** Ticks into the clip at which the branch is jerked down. */
    private static final int[] TUGS = {24, 36, 48};
    private static final int RISE = 6;

    private final BaseDinoEntity dino;
    /** Place of the snout or the hands in the animation, in blocks for an animal of the usual size. */
    private final double reach, height;
    @Nullable
    private BlockPos leaves;
    @Nullable
    private Vec3 stand;
    private int walking;
    private int pulling;
    private int readyAt;

    public DinoPullGoal(BaseDinoEntity dino) {
        this.dino = dino;
        NewDinos.NewDino d = NewDinos.get(dino.speciesId());
        this.reach = d == null ? 2.0D : d.pullAhead;
        this.height = d == null ? 4.0D : d.pullHigh;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isInWater()
                && !dino.isPassenger() && !dino.isLeashed() && dino.hurtTime == 0;
    }

    @Override
    public boolean canUse() {
        if (dino.growth() < 0.6F || dino.tickCount < readyAt || !calm()) return false; // the young eat from the ground
        if (dino.getRandom().nextInt(reducedTickDelay(40)) != 0) return false;
        if (dino.hunger() < 35.0F && !youngHungry()) return false;
        if (!dino.level().getEntitiesOfClass(ItemEntity.class, dino.getBoundingBox().inflate(8.0D, 3.0D, 8.0D), e -> dino.isFood(e.getItem())).isEmpty()) return false; // there is still some on the ground
        return findPlace();
    }

    private boolean youngHungry() {
        return !dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(14.0D, 5.0D, 14.0D),
                e -> e.getType() == dino.getType() && e.growth() < 0.6F && e.hunger() >= 35.0F && !e.isDinoSleeping()).isEmpty();
    }

    /** Leaves at the height of the raised head, with room for it to stand in front of them; the nearest of those found. */
    private boolean findPlace() {
        leaves = null;
        stand = null;
        double size = dino.getAgeScale() * dino.getScale(), ahead = reach * size, best = Double.MAX_VALUE;
        int high = Mth.floor(height * size);
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        BlockPos o = dino.blockPosition();
        for (int dx = -14; dx <= 14; dx++) {
            for (int dz = -14; dz <= 14; dz++) {
                for (int dy = high - 2; dy <= high + 2; dy++) {
                    if (!dino.level().getBlockState(at.set(o.getX() + dx, o.getY() + dy, o.getZ() + dz)).is(BlockTags.LEAVES)) continue;
                    for (int k = 0; k < 8; k++) {
                        double a = k * Math.PI / 4.0D, x = at.getX() + 0.5D + Math.cos(a) * ahead, z = at.getZ() + 0.5D + Math.sin(a) * ahead;
                        double d = dino.distanceToSqr(x, dino.getY(), z);
                        if (d >= best) continue;
                        for (int up = high; up >= high - 1; up--) { // the ground there may be a step higher or lower
                            BlockPos feet = BlockPos.containing(x, at.getY() - up, z);
                            if (!DinoSenses.firm(dino.level(), feet) || dino.level().getBlockState(feet.above(2)).isSuffocating(dino.level(), feet.above(2))) continue;
                            best = d;
                            leaves = at.immutable();
                            stand = new Vec3(x, feet.getY(), z);
                            break;
                        }
                    }
                }
            }
        }
        return stand != null;
    }

    @Override
    public void start() {
        walking = 0;
        pulling = 0;
    }

    @Override
    public boolean canContinueToUse() {
        return leaves != null && stand != null && calm() && walking <= WALK && pulling < RISE + CLIP && dino.level().getBlockState(leaves).is(BlockTags.LEAVES);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (leaves == null || stand == null) return;
        if (pulling == 0) {
            walking++;
            double off = dino.position().subtract(stand).horizontalDistanceSqr();
            if (off > 0.2D) {
                if (off < 4.0D) { // the path ends some way short of the place: the last steps go straight
                    dino.getNavigation().stop();
                    dino.getMoveControl().setWantedPosition(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT);
                } else if (walking % 20 == 1 && !dino.getNavigation().moveTo(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT * 1.3D)) {
                    walking = WALK + 1;
                }
                return;
            }
        }
        dino.getNavigation().stop();
        float yaw = (float) (Mth.atan2(leaves.getZ() + 0.5D - dino.getZ(), leaves.getX() + 0.5D - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 4.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        if (pulling == 0 && Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) > 6.0F) {
            walking++;
            return;
        }
        dino.setDinoAction(DinoAnimations.ACT_PULL);
        pulling++;
        int t = pulling - RISE;
        BlockState state = dino.level().getBlockState(leaves);
        for (int tug : TUGS) if (t == tug) tug(state, tug == TUGS[2]);
        if (t > 64 && t % 10 == 0) dino.playEatSound();
        if (t == CLIP - 1) dino.feed(25.0F);
    }

    private void tug(BlockState state, boolean last) {
        if (!(dino.level() instanceof ServerLevel server) || leaves == null) return;
        Vec3 at = Vec3.atCenterOf(leaves);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), at.x, at.y - 0.4D, at.z, 24, 0.7D, 0.3D, 0.7D, 0.05D);
        dino.playSound(SoundEvents.AZALEA_LEAVES_BREAK, 1.0F, 0.7F + dino.getRandom().nextFloat() * 0.2F);
        if (!server.getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT)) return;
        drop(server, at, new ItemStack(state.getBlock()));
        if (last && state.is(Blocks.OAK_LEAVES) && dino.getRandom().nextInt(6) == 0) drop(server, at, new ItemStack(Items.APPLE));
    }

    private void drop(ServerLevel server, Vec3 at, ItemStack stack) {
        ItemEntity item = new ItemEntity(server, at.x, stand == null ? at.y : Math.min(at.y - 0.8D, stand.y + 1.5D), at.z, stack,
                (dino.getRandom().nextDouble() - 0.5D) * 0.2D, 0.0D, (dino.getRandom().nextDouble() - 0.5D) * 0.2D);
        item.setDefaultPickUpDelay();
        server.addFreshEntity(item);
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_PULL) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        readyAt = dino.tickCount + (pulling > RISE + TUGS[2] ? 600 : 100);
        leaves = null;
        stand = null;
    }
}
