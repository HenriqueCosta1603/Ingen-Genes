package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.BoneMealItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.ComposterBlock;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Tidies up (Beipiaosaurus, NewDinos.composts). It rakes up saplings, seeds, leaves and flowers that nobody has picked up, hangs them on the claws of the right hand and takes them to a composter.
 * With none about it digs them in beside a crop, or where it stands, and that makes things grow. Now and then it rakes under a tree for what the leaves have dropped.
 * Fact: long arms, three long curved claws, plant eater's teeth; nests of its family lay on the ground. That it heaped up litter is made up, after the malleefowl, which rakes leaves from all sides into the mound that warms its eggs.
 */
public class DinoCompostGoal extends Goal {
    /** Blocks: where it looks for litter and for a composter or crop, how far the claws reach. */
    private static final int LITTER = 12, HEAP = 20;
    private static final double REACH = 1.7D;
    /** Ticks something has to lie there first, so that whoever dropped it has time to pick it up again. */
    private static final int LEFT = 200;
    private static final int MOST = 16, RAKE = DinoAnimations.BLEND + 45, DROP = DinoAnimations.BLEND + 10, CLIP = DinoAnimations.BLEND + 44, SCRATCH = 2400;

    private enum Part { GO, RAKE, CARRY, HEAP }

    private final BaseDinoEntity dino;
    private Part part = Part.GO;
    @Nullable
    private ItemEntity litter;
    /** Block it walks to: the ground under a tree, the composter, the crop. */
    @Nullable
    private BlockPos spot;
    private int ticks, nextScratch, nextTry;
    /** Share of a full dose of bone meal that has been dug in so far. */
    private float mulch;
    private boolean over;

    public DinoCompostGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.nextScratch = 400 + dino.getRandom().nextInt(SCRATCH);
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    // ------------------------------------------------------------------ when
    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.5F && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isLeashed() && !dino.isDinoSleeping()
                && dino.getTarget() == null && dino.hurtTime == 0 && !dino.isInLove() && dino.hunger() < 85.0F;
    }

    @Override
    public boolean canUse() {
        if ((dino.tickCount + dino.getId()) % 20 != 0 || !fit() || !dino.level().getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return false;
        litter = null;
        spot = null;
        if (!dino.gift().isEmpty()) {
            part = Part.CARRY;
            spot = heap();
            return true;
        }
        part = Part.GO;
        litter = dino.tickCount >= nextTry ? nearest() : null;
        if (litter != null) return true;
        if (dino.tickCount < nextScratch || !dino.level().isDay()) return false;
        nextScratch = dino.tickCount + 200;
        spot = underTree();
        return spot != null;
    }

    @Override
    public boolean canContinueToUse() {
        return !over && fit();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        over = false;
        next(part);
    }

    @Override
    public void stop() {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        litter = null;
        spot = null;
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(p == Part.RAKE ? DinoAnimations.ACT_RAKE : p == Part.HEAP ? DinoAnimations.ACT_HEAP : DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }

    // ------------------------------------------------------------------ litter and heaps
    /** Plant scraps of little worth: no food, nothing a farm is there for. */
    private static boolean scrap(ItemStack stack) {
        float chance = ComposterBlock.COMPOSTABLES.getFloat(stack.getItem());
        return chance > 0.0F && chance <= 0.5F && !stack.has(DataComponents.FOOD) && !stack.has(DataComponents.CUSTOM_NAME) && !stack.is(Items.SUGAR_CANE) && !stack.is(Items.CACTUS);
    }

    private static boolean left(ItemEntity e) {
        return e.isAlive() && e.tickCount >= LEFT && !e.hasPickUpDelay() && e.onGround() && scrap(e.getItem());
    }

    @Nullable
    private ItemEntity nearest() {
        ItemEntity best = null;
        double least = Double.MAX_VALUE;
        for (ItemEntity e : dino.level().getEntitiesOfClass(ItemEntity.class, dino.getBoundingBox().inflate(LITTER, 3.0D, LITTER), DinoCompostGoal::left)) {
            double d = e.distanceToSqr(dino);
            if (d < least) {
                least = d;
                best = e;
            }
        }
        return best;
    }

    private static boolean hungry(BlockState s) {
        return s.is(Blocks.COMPOSTER) && s.getValue(ComposterBlock.LEVEL) < 7;
    }

    /** The nearest composter with room, else the nearest crop that is not ripe. */
    @Nullable
    private BlockPos heap() {
        BlockPos b = dino.blockPosition(), box = null, crop = null;
        double boxFar = Double.MAX_VALUE, cropFar = Double.MAX_VALUE;
        for (BlockPos p : BlockPos.betweenClosed(b.offset(-HEAP, -3, -HEAP), b.offset(HEAP, 3, HEAP))) {
            BlockState s = dino.level().getBlockState(p);
            double d = p.distToCenterSqr(dino.position());
            if (d < boxFar && hungry(s)) {
                boxFar = d;
                box = p.immutable();
            } else if (d < cropFar && s.getBlock() instanceof CropBlock c && !c.isMaxAge(s)) {
                cropFar = d;
                crop = p.immutable();
            }
        }
        return box != null ? box : crop;
    }

    /** Bare ground under the crown of a living tree. */
    @Nullable
    private BlockPos underTree() {
        for (int i = 0; i < 12; i++) {
            BlockPos p = dino.blockPosition().offset(dino.getRandom().nextInt(17) - 8, 0, dino.getRandom().nextInt(17) - 8);
            p = dino.level().getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, p);
            if (Math.abs(p.getY() - dino.getY()) <= 3.0D && dino.level().getBlockState(p).canBeReplaced() && crown(p) != null) return p;
        }
        return null;
    }

    @Nullable
    private BlockState crown(BlockPos p) {
        for (int y = 2; y <= 12; y++) {
            BlockState s = dino.level().getBlockState(p.above(y));
            if (s.getBlock() instanceof LeavesBlock && !s.getValue(LeavesBlock.PERSISTENT)) return s;
        }
        return null;
    }

    // ------------------------------------------------------------------ what it does
    @Override
    public void tick() {
        ticks++;
        if (!(dino.level() instanceof ServerLevel level)) return;
        switch (part) {
            case GO -> {
                if (litter != null && !litter.isAlive()) {
                    over = true;
                    return;
                }
                Vec3 to = litter != null ? litter.position() : Vec3.atBottomCenterOf(spot);
                if (reached(to, REACH) || ticks > 30 && dino.getNavigation().isDone() && to.distanceToSqr(dino.position()) < 9.0D) { // as near as it gets
                    if (litter == null) nextScratch = dino.tickCount + SCRATCH;
                    else spot = litter.blockPosition();
                    next(Part.RAKE);
                } else if (ticks > 200) {
                    nextTry = dino.tickCount + 600; // no way there
                    over = true;
                }
            }
            case RAKE -> {
                face(Vec3.atBottomCenterOf(spot));
                rake(level);
                if (ticks < RAKE) return;
                collect(level);
                if (dino.gift().isEmpty()) {
                    over = true;
                    return;
                }
                spot = heap();
                next(Part.CARRY);
            }
            case CARRY -> {
                if (spot == null) {
                    spot = BlockPos.containing(dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(1.2D)));
                    if (!level.getBlockState(spot).canBeReplaced()) spot = dino.blockPosition();
                    next(Part.HEAP);
                } else if (reached(Vec3.atBottomCenterOf(spot), 1.45D) || ticks > 60 && dino.getNavigation().isDone() && spot.distToCenterSqr(dino.position()) < 7.0D) {
                    next(Part.HEAP);
                } else if (ticks > 300) { // no way there: here will do
                    spot = null;
                }
            }
            case HEAP -> {
                face(Vec3.atBottomCenterOf(spot));
                if (ticks == DROP) drop(level);
                if (ticks == DROP + 9 || ticks == DROP + 17) dino.playSound(SoundEvents.COMPOSTER_FILL, 0.6F, 0.8F);
                if (ticks >= CLIP) over = true;
            }
        }
    }

    private boolean reached(Vec3 to, double near) {
        dino.getLookControl().setLookAt(to.x, to.y + 0.3D, to.z);
        if (Math.hypot(to.x - dino.getX(), to.z - dino.getZ()) <= near && Math.abs(to.y - dino.getY()) < 2.0D) return true;
        if (ticks % 10 == 1) dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 1.2D);
        return false;
    }

    private void face(Vec3 to) {
        double x = to.x - dino.getX(), z = to.z - dino.getZ();
        if (x * x + z * z < 0.04D) return;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), (float) (Mth.atan2(z, x) * Mth.RAD_TO_DEG) - 90.0F, 8.0F));
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
    }

    /** Draws everything loose in front of it a little nearer. */
    private void rake(ServerLevel level) {
        if (ticks < DinoAnimations.BLEND || ticks % 5 != 0) return;
        Vec3 f = dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(0.9D));
        BlockState ground = level.getBlockState(dino.blockPosition().below()), crown = litter == null ? crown(spot) : null;
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, crown != null ? crown : ground), f.x, f.y + 0.1D, f.z, 8, 0.35D, 0.05D, 0.35D, 0.05D);
        if (ticks % 15 == 0) dino.playSound(SoundEvents.AZALEA_LEAVES_HIT, 0.8F, 0.8F + dino.getRandom().nextFloat() * 0.3F);
        for (ItemEntity e : level.getEntitiesOfClass(ItemEntity.class, dino.getBoundingBox().inflate(2.5D, 1.0D, 2.5D), DinoCompostGoal::left)) {
            Vec3 way = f.subtract(e.position());
            if (way.horizontalDistanceSqr() > 0.05D) e.setDeltaMovement(way.x * 0.12D, 0.06D, way.z * 0.12D);
        }
    }

    /** One kind at a time, as much as fits on three claws; under a tree whatever its leaves may drop. */
    private void collect(ServerLevel level) {
        if (litter == null) {
            BlockState crown = crown(spot);
            for (int i = 0; crown != null && i < 20; i++) {
                for (ItemStack s : Block.getDrops(crown, level, spot, null)) {
                    if (dino.gift().isEmpty() && scrap(s)) dino.setGift(s.copy());
                    else Block.popResource(level, spot, s);
                    return;
                }
            }
            return;
        }
        ItemStack held = ItemStack.EMPTY;
        for (ItemEntity e : level.getEntitiesOfClass(ItemEntity.class, dino.getBoundingBox().inflate(2.5D, 1.0D, 2.5D), e -> e.isAlive() && e.tickCount >= LEFT && scrap(e.getItem()))) {
            ItemStack s = e.getItem();
            if (!held.isEmpty() && !ItemStack.isSameItemSameComponents(held, s)) continue;
            int n = Math.min(s.getCount(), MOST - held.getCount());
            if (n <= 0) break;
            if (held.isEmpty()) held = s.copyWithCount(n);
            else held.grow(n);
            dino.take(e, n);
            ItemStack rest = s.copyWithCount(s.getCount() - n);
            if (rest.isEmpty()) e.discard();
            else e.setItem(rest);
        }
        dino.setGift(held);
    }

    /** Into the composter piece by piece until it is full; anywhere else into the ground. */
    private void drop(ServerLevel level) {
        ItemStack stack = dino.gift().copy();
        if (stack.isEmpty()) return;
        level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, stack.copyWithCount(1)), spot.getX() + 0.5D, spot.getY() + 1.0D, spot.getZ() + 0.5D, 12, 0.2D, 0.1D, 0.2D, 0.04D);
        BlockState state = level.getBlockState(spot);
        if (hungry(state)) {
            int before = state.getValue(ComposterBlock.LEVEL);
            while (!stack.isEmpty() && hungry(state)) state = ComposterBlock.insertItem(dino, state, level, stack, spot);
            level.levelEvent(1500, spot, state.getValue(ComposterBlock.LEVEL) > before ? 1 : 0);
            dino.setGift(stack.isEmpty() ? ItemStack.EMPTY : stack);
            return;
        }
        mulch += ComposterBlock.COMPOSTABLES.getFloat(stack.getItem()) * stack.getCount() / 2.0F;
        dino.setGift(ItemStack.EMPTY);
        level.playSound(null, spot, SoundEvents.ROOTED_DIRT_PLACE, dino.getSoundSource(), 1.0F, 0.8F);
        BlockPos at = state.getBlock() instanceof CropBlock ? spot : spot.below();
        for (; mulch >= 1.0F; mulch -= 1.0F) if (BoneMealItem.growCrop(new ItemStack(Items.BONE_MEAL), level, at)) level.levelEvent(1505, at, 15);
    }
}
