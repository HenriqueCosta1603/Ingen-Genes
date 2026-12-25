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
import net.minecraft.tags.ItemTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * The strongest bite of the long-necked ones: takes a branch between its jaws, crushes it and twists it off (the "crunch" animation).
 * It chews the wood; the soft leaves fall to the ground and are left to its young, for which an adult does this even when it is not
 * hungry itself. The small Saltasaurus rises on its hind legs for it, propped on its tail (NewDinos.rears). Hungry and near a cactus or another tough low plant, it eats that instead ("crop"). The tree keeps its leaves.
 */
public class DinoPruneGoal extends Goal {
    private static final int WALK = 600;
    /** Ticks into the clips at which the jaws close, press again, and the branch gives way. */
    private static final int[] PRESSES = {21, 27, 35};
    /** The same for one that first rises on its hind legs (NewDinos.rears). */
    private static final int[] REAR_PRESSES = {46, 52, 60};
    private static final int RISE = 6;
    private static final int RANGE = 18;

    private final BaseDinoEntity dino;
    private final NewDinos.NewDino species;
    private final int[] presses;
    private final int clip, snap, chew;
    @Nullable
    private BlockPos plant;
    @Nullable
    private Vec3 stand;
    private boolean low;
    private int walking;
    private int biting;
    private int readyAt;

    public DinoPruneGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.species = NewDinos.get(dino.speciesId());
        boolean rears = species != null && species.rearer;
        this.presses = rears ? REAR_PRESSES : PRESSES;
        this.clip = rears ? 140 : 100;
        this.snap = rears ? 72 : 47;
        this.chew = rears ? 80 : 60;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isInWater()
                && !dino.isPassenger() && !dino.isLeashed() && dino.hurtTime == 0;
    }

    @Override
    public boolean canUse() {
        if (species == null || dino.growth() < 0.6F || dino.tickCount < readyAt || !calm()) return false; // the young have not the jaws for it
        if (dino.getRandom().nextInt(reducedTickDelay(40)) != 0) return false;
        boolean young = youngHungry() && !leavesLeft(), hungry = dino.hunger() >= 35.0F;
        if (!young && !hungry) return false;
        plant = null;
        stand = null;
        double best = find(false, Double.MAX_VALUE);
        if (hungry && !young) find(true, best); // the nearer of the two
        return stand != null;
    }

    private boolean youngHungry() {
        return !dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(14.0D, 5.0D, 14.0D),
                e -> e.getType() == dino.getType() && e.growth() < 0.6F && e.hunger() >= 35.0F && !e.isDinoSleeping()).isEmpty();
    }

    /** What it broke off last time still lies there. */
    private boolean leavesLeft() {
        return !dino.level().getEntitiesOfClass(ItemEntity.class, dino.getBoundingBox().inflate(10.0D, 3.0D, 10.0D), e -> e.getItem().is(ItemTags.LEAVES)).isEmpty();
    }

    private static boolean tough(BlockState state) {
        return state.is(Blocks.CACTUS) || state.is(Blocks.DEAD_BUSH) || state.is(Blocks.BAMBOO) || state.is(Blocks.SUGAR_CANE);
    }

    private static boolean food(BlockState state, boolean low) {
        return low ? tough(state) : state.is(BlockTags.LEAVES);
    }

    /** The nearest plant at the height its mouth has in the clip, with room for the whole animal in front of it. Returns the distance it has to walk, squared. */
    private double find(boolean ground, double best) {
        double size = dino.getAgeScale() * dino.getScale(), ahead = (ground ? species.cropAhead : species.pruneAhead) * size;
        int high = Mth.floor((ground ? species.cropHigh : species.pruneHigh) * size);
        BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
        BlockPos o = dino.blockPosition();
        for (int dx = -RANGE; dx <= RANGE; dx++) {
            for (int dz = -RANGE; dz <= RANGE; dz++) {
                for (int dy = high - 2; dy <= high + 2; dy++) {
                    if (!food(dino.level().getBlockState(at.set(o.getX() + dx, o.getY() + dy, o.getZ() + dz)), ground)) continue;
                    for (int k = 0; k < 8; k++) {
                        double a = k * Math.PI / 4.0D, x = at.getX() + 0.5D + Math.cos(a) * ahead, z = at.getZ() + 0.5D + Math.sin(a) * ahead;
                        double d = dino.distanceToSqr(x, dino.getY(), z);
                        if (d >= best) continue;
                        for (int up = high; up >= high - 1; up--) { // the ground there may be a step higher or lower
                            BlockPos feet = BlockPos.containing(x, at.getY() - up, z);
                            if (!DinoSenses.firm(dino.level(), feet)
                                    || !dino.level().noCollision(dino, dino.getBoundingBox().move(x - dino.getX(), feet.getY() + 0.1D - dino.getY(), z - dino.getZ()))) continue;
                            best = d;
                            low = ground;
                            plant = at.immutable();
                            stand = new Vec3(x, feet.getY(), z);
                            break;
                        }
                    }
                }
            }
        }
        return best;
    }

    @Override
    public void start() {
        walking = 0;
        biting = 0;
    }

    @Override
    public boolean canContinueToUse() {
        if (plant == null || stand == null || !calm() || walking > WALK || biting >= RISE + clip) return false;
        return biting >= RISE + snap || food(dino.level().getBlockState(plant), low); // once it is off, it goes on chewing
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (plant == null || stand == null) return;
        if (biting == 0) {
            walking++;
            double off = dino.position().subtract(stand).horizontalDistanceSqr();
            if (off > 0.2D) {
                if (off < 4.0D || off < 30.0D && walking > 20 && dino.getNavigation().isDone()) { // so wide an animal ends its path some way short of the place: the last steps go straight
                    dino.getNavigation().stop();
                    dino.getMoveControl().setWantedPosition(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT);
                } else if (walking % 20 == 1 && !dino.getNavigation().moveTo(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT * 1.3D)) {
                    walking = WALK + 1;
                }
                return;
            }
        }
        dino.getNavigation().stop();
        float yaw = (float) (Mth.atan2(plant.getZ() + 0.5D - dino.getZ(), plant.getX() + 0.5D - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 4.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        if (biting == 0 && Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) > 6.0F) {
            walking++;
            return;
        }
        dino.setDinoAction(low ? DinoAnimations.ACT_CROP : DinoAnimations.ACT_CRUNCH);
        biting++;
        int t = biting - RISE;
        for (int press : presses) if (t == press) press();
        if (t == snap) snap();
        if (species.rearer && !low && t == 127) land();
        if (t > chew && t % 10 == 0) dino.playEatSound();
        if (t == clip - 1) dino.feed(low ? 30.0F : 25.0F);
    }

    /** The jaws close a little further: it cracks. */
    private void press() {
        if (!(dino.level() instanceof ServerLevel server) || plant == null) return;
        BlockState state = server.getBlockState(plant);
        Vec3 at = Vec3.atCenterOf(plant);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), at.x, at.y, at.z, 8, 0.3D, 0.2D, 0.3D, 0.05D);
        dino.playSound(low ? SoundEvents.WOOL_HIT : SoundEvents.WOOD_HIT, 1.0F, 0.6F + dino.getRandom().nextFloat() * 0.2F);
    }

    private void snap() {
        if (!(dino.level() instanceof ServerLevel server) || plant == null) return;
        BlockState state = server.getBlockState(plant);
        Vec3 at = Vec3.atCenterOf(plant);
        dino.playSound(low ? SoundEvents.WOOL_BREAK : SoundEvents.WOOD_BREAK, 1.6F, 0.55F);
        dino.gameEvent(GameEvent.EAT);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), at.x, at.y, at.z, 30, 0.6D, 0.4D, 0.6D, 0.08D);
        if (low) { // eaten, not dropped; what stood on it falls
            if (server.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) server.destroyBlock(plant, false, dino);
            return;
        }
        dino.playSound(SoundEvents.AZALEA_LEAVES_BREAK, 1.0F, 0.6F);
        if (!server.getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT)) return;
        for (int i = 0; i < 4; i++) drop(server, at, new ItemStack(state.getBlock()));
        drop(server, at, new ItemStack(Items.STICK, 1 + dino.getRandom().nextInt(3)));
        if (dino.getRandom().nextInt(4) != 0) return;
        for (ItemStack fruit : Block.getDrops(state, server, plant, null)) if (!fruit.is(ItemTags.LEAVES)) drop(server, at, fruit); // now and then a sapling or an apple comes down with it
    }

    /** The fore feet come down again. */
    private void land() {
        if (!(dino.level() instanceof ServerLevel server)) return;
        Vec3 feet = dino.position().add(dino.getForward().multiply(1.0D, 0.0D, 1.0D).normalize().scale(1.75D * dino.getAgeScale() * dino.getScale()));
        BlockState ground = server.getBlockState(BlockPos.containing(feet.x, feet.y - 0.2D, feet.z));
        if (ground.isAir()) return;
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), feet.x, feet.y + 0.1D, feet.z, 24, 0.5D, 0.05D, 0.5D, 0.08D);
        server.playSound(null, BlockPos.containing(feet), ground.getSoundType().getFallSound(), dino.getSoundSource(), 1.4F, 0.6F);
    }

    private void drop(ServerLevel server, Vec3 at, ItemStack stack) {
        ItemEntity item = new ItemEntity(server, at.x + dino.getRandom().nextDouble() - 0.5D, stand == null ? at.y : Math.min(at.y - 0.8D, stand.y + 2.0D), at.z + dino.getRandom().nextDouble() - 0.5D, stack,
                (dino.getRandom().nextDouble() - 0.5D) * 0.25D, 0.0D, (dino.getRandom().nextDouble() - 0.5D) * 0.25D);
        item.setDefaultPickUpDelay();
        server.addFreshEntity(item);
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_CRUNCH || dino.dinoAction() == DinoAnimations.ACT_CROP) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        readyAt = dino.tickCount + (biting >= RISE + snap ? 500 : 100);
        plant = null;
        stand = null;
    }
}
