package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.BeehiveBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BeehiveBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.74: the honey badger and the bees' nest (LivingHabits.raidsHives). It smells a full nest or hive, stands up against it, tears it open with its claws and eats the honey;
 * a comb falls down for whoever is quick. The nest itself stays, only empty, the bees come out furious and cannot do it any harm.
 */
public class LivingRaidGoal extends Goal {
    private static final int RANGE = 12;
    private static final int UP = 4;
    private static final int TEAR = 120;
    private static final int EAT = 160;
    private final GeneAnimalEntity animal;
    private BlockPos hive;
    private int wait = 100;
    private int walk;
    private int time;

    public LivingRaidGoal(GeneAnimalEntity animal) {
        this.animal = animal;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private boolean calm() {
        return animal.getTarget() == null && !animal.isInWater() && !animal.isInLove() && !animal.isLeashed();
    }

    private boolean full(BlockPos p) {
        if (p == null) return false; // gone, and the goal ends only with the next look
        BlockState s = animal.level().getBlockState(p);
        return s.getBlock() instanceof BeehiveBlock && s.getValue(BeehiveBlock.HONEY_LEVEL) >= BeehiveBlock.MAX_HONEY_LEVELS;
    }

    @Override
    public boolean canUse() {
        if (--wait > 0) return false;
        wait = 60;
        if (animal.isBaby() || !calm() || animal.level().getGameTime() < animal.fedUntil || !(animal.level() instanceof ServerLevel level) || !level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return false;
        hive = null;
        double best = Double.MAX_VALUE;
        for (BlockPos p : BlockPos.betweenClosed(animal.blockPosition().offset(-RANGE, -2, -RANGE), animal.blockPosition().offset(RANGE, UP, RANGE))) {
            double d = p.distSqr(animal.blockPosition());
            if (d < best && full(p)) {
                best = d;
                hive = p.immutable();
            }
        }
        return hive != null;
    }

    @Override
    public void start() {
        walk = 300;
        time = -1;
    }

    @Override
    public boolean canContinueToUse() {
        return hive != null && calm() && time < TEAR + EAT && walk > 0;
    }

    private double flat() {
        double dx = hive.getX() + 0.5D - animal.getX(), dz = hive.getZ() + 0.5D - animal.getZ();
        return Math.sqrt(dx * dx + dz * dz);
    }

    /** Free ground beside the trunk, the nearest side. */
    private BlockPos foot() {
        BlockPos best = null;
        for (Direction d : Direction.Plane.HORIZONTAL) {
            BlockPos p = hive.relative(d);
            for (int i = 0; i <= UP + 1 && animal.level().getBlockState(p.below()).getCollisionShape(animal.level(), p.below()).isEmpty(); i++) p = p.below();
            if (!animal.level().getBlockState(p).getCollisionShape(animal.level(), p).isEmpty()) continue;
            if (best == null || p.distSqr(animal.blockPosition()) < best.distSqr(animal.blockPosition())) best = p;
        }
        return best;
    }

    @Override
    public void tick() {
        if (time < 0) {
            walk--;
            if (!full(hive)) {
                hive = null;
                return;
            }
            if (flat() < animal.getBbWidth() * 0.5D + 1.17D && animal.onGround()) {
                animal.getNavigation().stop();
                float want = (float) (Mth.atan2(hive.getZ() + 0.5D - animal.getZ(), hive.getX() + 0.5D - animal.getX()) * Mth.RAD_TO_DEG) - 90.0F;
                animal.turnTo(want, 8.0F);
                if (Math.abs(Mth.wrapDegrees(want - animal.getYRot())) < 6.0F) {
                    time = 0;
                    animal.setDinoAction(DinoAnimations.ACT_RIP);
                }
            } else if (walk % 20 == 0) {
                BlockPos p = foot();
                if (p == null) walk = 0;
                else if (p.distToCenterSqr(animal.position()) < 4.0D) animal.getMoveControl().setWantedPosition(p.getX() + 0.5D, p.getY(), p.getZ() + 0.5D, 1.0D);
                else if (!animal.getNavigation().moveTo(animal.getNavigation().createPath(p, 0), 1.0D)) walk = 0;
            }
            return;
        }
        time++;
        if (!(animal.level() instanceof ServerLevel level)) return;
        if (time < TEAR) {
            if (time % 10 != 0) return;
            BlockState s = level.getBlockState(hive);
            if (!(s.getBlock() instanceof BeehiveBlock)) {
                hive = null;
                return;
            }
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s), hive.getX() + 0.5D, hive.getY() + 0.2D, hive.getZ() + 0.5D, 10, 0.4D, 0.1D, 0.4D, 0.05D);
            level.playSound(null, hive, SoundEvents.BEEHIVE_SHEAR, animal.getSoundSource(), 0.8F, 0.7F);
            if (time == 40 && level.getBlockEntity(hive) instanceof BeehiveBlockEntity nest) nest.emptyAllLivingFromHive(null, s, BeehiveBlockEntity.BeeReleaseStatus.EMERGENCY);
        } else if (time == TEAR) {
            BlockState s = level.getBlockState(hive);
            if (!full(hive)) {
                hive = null;
                return;
            }
            level.setBlockAndUpdate(hive, s.setValue(BeehiveBlock.HONEY_LEVEL, 0));
            Vec3 f = Vec3.directionFromRotation(0.0F, animal.yBodyRot).scale(-1.0D);
            Block.popResource(level, BlockPos.containing(animal.getX() + f.x, animal.getY() + 0.2D, animal.getZ() + f.z), new ItemStack(Items.HONEYCOMB, 1 + animal.getRandom().nextInt(2)));
            level.playSound(null, hive, SoundEvents.HONEY_BLOCK_BREAK, animal.getSoundSource(), 1.0F, 0.8F);
            animal.setDinoAction(DinoAnimations.ACT_EAT);
        } else if (time % 16 == 0) {
            Vec3 f = Vec3.directionFromRotation(0.0F, animal.yBodyRot).scale(0.55D * animal.getScale());
            level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.HONEYCOMB)), animal.getX() + f.x, animal.getY() + 0.12D, animal.getZ() + f.z, 5, 0.08D, 0.03D, 0.08D, 0.03D);
            animal.playSound(SoundEvents.HONEY_DRINK, 0.5F, 1.1F);
            animal.heal(1.0F);
        }
        if (time == TEAR + EAT - 1) animal.fedUntil = level.getGameTime() + 6000L;
    }

    @Override
    public void stop() {
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.getNavigation().stop();
        hive = null;
        wait = 200;
    }
}
