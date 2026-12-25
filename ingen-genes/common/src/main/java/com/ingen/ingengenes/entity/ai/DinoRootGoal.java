package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.lab.SourceType;
import com.ingen.ingengenes.registry.LabRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

/**
 * Digs for roots (Heterodontosaurus, NewDinos.roots): the hands rake the earth away under the belly (ACT_DIG), then the tusks take hold
 * of the root and pull it out (the "pluck" animation). Ripe carrots, potatoes and beetroots draw it from further away than wild ground,
 * so a garden without a fence is raided while nobody stands by; it eats one root of the plant and leaves the others lying about. In wild
 * ground it looks for a spot where something grows. A hungry young one gets its share. The big hooked claws and the strong arms of
 * Heterodontosaurus have been read as tools for digging (Santa Luca 1980); what it dug for is a guess.
 */
public class DinoRootGoal extends Goal {
    /** Hands and tusks work this far in front of the hips, in blocks for a grown one. */
    private static final double REACH = 0.55D;
    private static final int GARDEN = 16;
    private static final int WALK = 400;
    /** A farmer this close keeps it away from the garden. */
    private static final double FARMER = 4.0D;
    private static final int DIG = 60;
    /** Ticks into the pluck animation: tusks set, root out, first and last chew, end. */
    private static final int BITE = 11;
    private static final int OUT = 26;
    private static final int CHEW = 34;
    private static final int LENGTH = 44;
    private static final int ROOTS = 3;

    private final BaseDinoEntity dino;
    /** The soil it digs in; a crop or a wild plant may stand on it. */
    @Nullable
    private BlockPos soil;
    @Nullable
    private BlockPos last;
    private boolean garden;
    private Vec3 stand = Vec3.ZERO;
    /** What it has pulled out; empty while there is nothing. */
    private ItemStack root = ItemStack.EMPTY;
    private int walking;
    private int digging;
    private int plucking;
    private int eaten;
    private int readyAt;

    public DinoRootGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld()
                && !dino.isPassenger() && !dino.isLeashed() && dino.hurtTime == 0 && !dino.isInWater();
    }

    private boolean griefing() {
        return dino.level().getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING);
    }

    @Override
    public boolean canUse() {
        if (dino.hunger() < 30.0F || dino.tickCount < readyAt || dino.growth() < 0.4F || !calm()) return false;
        if (dino.getRandom().nextInt(reducedTickDelay(40)) != 0) return false;
        return findPlace();
    }

    /** A ripe crop whose root is worth digging for. */
    private boolean ripe(BlockState crop) {
        return (crop.is(Blocks.CARROTS) || crop.is(Blocks.POTATOES) || crop.is(Blocks.BEETROOTS)) && crop.getBlock() instanceof CropBlock c && c.isMaxAge(crop);
    }

    private boolean diggable(BlockPos p) {
        BlockState s = dino.level().getBlockState(p);
        if (garden) return s.is(Blocks.FARMLAND) && ripe(dino.level().getBlockState(p.above()));
        return (s.is(BlockTags.DIRT) || s.is(BlockTags.SAND) || s.is(Blocks.CLAY)) && open(p.above()) && !(dino.level().getBlockState(p.above()).getBlock() instanceof CropBlock);
    }

    private boolean open(BlockPos p) {
        BlockState s = dino.level().getBlockState(p);
        return s.getCollisionShape(dino.level(), p).isEmpty() && s.getFluidState().isEmpty() && !s.is(BlockTags.FIRE) && !s.is(Blocks.SWEET_BERRY_BUSH);
    }

    private boolean watched(BlockPos p) {
        Player near = dino.level().getNearestPlayer(p.getX() + 0.5D, p.getY() + 1.0D, p.getZ() + 0.5D, FARMER, true); // creative and spectators do not count
        return near != null && !near.isCrouching();
    }

    private boolean findPlace() {
        garden = true;
        if (griefing()) {
            List<BlockPos> found = new ArrayList<>();
            BlockPos home = dino.blockPosition();
            for (BlockPos p : BlockPos.betweenClosed(home.offset(-GARDEN, -3, -GARDEN), home.offset(GARDEN, 2, GARDEN))) if (diggable(p)) found.add(p.immutable());
            found.sort((a, b) -> Double.compare(a.distSqr(home), b.distSqr(home)));
            int tries = 0;
            BlockPos fenced = null;
            for (BlockPos p : found) {
                if (fenced != null && fenced.closerThan(p, 5.0D)) continue; // the same bed behind the same fence
                if (watched(p) || !place(p)) continue;
                if (reachable()) return take(p);
                fenced = p;
                if (++tries >= 6) break;
            }
        }
        garden = false;
        BlockPos bare = null;
        for (int i = 0; i < 30; i++) {
            BlockPos p = dino.blockPosition().offset(dino.getRandom().nextInt(13) - 6, 1, dino.getRandom().nextInt(13) - 6);
            for (int k = 0; k < 4 && open(p); k++) p = p.below();
            if (p.equals(last) || !diggable(p) || !place(p)) continue;
            if (!dino.level().getBlockState(p.above()).isAir()) {
                if (reachable()) return take(p);
            } else if (bare == null) bare = p;
        }
        return bare != null && place(bare) && reachable() && take(bare);
    }

    private boolean take(BlockPos p) {
        soil = p;
        return true;
    }

    /** A fence round the garden keeps it out. */
    private boolean reachable() {
        if (dino.position().distanceToSqr(stand) < 1.0D) return true;
        Path path = dino.getNavigation().createPath(BlockPos.containing(stand), 0);
        return path != null && path.canReach();
    }

    /** Finds a spot beside the block, on top of the ground, from where the hands reach its middle. */
    private boolean place(BlockPos p) {
        Vec3 middle = Vec3.atBottomCenterOf(p.above());
        double turn = Math.atan2(dino.getZ() - middle.z, dino.getX() - middle.x);
        for (int k = 0; k < 8; k++) {
            double a = turn + (k % 2 == 0 ? k / 2 : -(k + 1) / 2) * Math.PI / 4.0D;
            Vec3 s = middle.add(Math.cos(a) * REACH, 0.0D, Math.sin(a) * REACH);
            BlockPos at = BlockPos.containing(s);
            double top = dino.level().getBlockState(at.below()).getCollisionShape(dino.level(), at.below()).max(net.minecraft.core.Direction.Axis.Y);
            if (!open(at) || !open(at.above()) || !(top > 0.9D)) continue;
            stand = new Vec3(s.x, at.getY() - 1.0D + Math.min(1.0D, top), s.z);
            if (dino.level().noCollision(dino, dino.getDimensions(dino.getPose()).makeBoundingBox(stand).deflate(0.02D))) return true;
        }
        return false;
    }

    @Override
    public void start() {
        walking = 0;
        digging = 0;
        plucking = 0;
        eaten = 0;
        root = ItemStack.EMPTY;
    }

    @Override
    public boolean canContinueToUse() {
        if (soil == null || walking > WALK || !calm()) return false;
        return plucking > 0 || diggable(soil) && !(garden && watched(soil));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (soil == null) return;
        if (digging == 0 && !arrived()) return;
        dino.getNavigation().stop();
        float yaw = (float) (Mth.atan2(soil.getZ() + 0.5D - dino.getZ(), soil.getX() + 0.5D - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 12.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        if (digging == 0 && Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) > 4.0F) return;
        if (!(dino.level() instanceof ServerLevel server)) return;
        if (digging < DIG) {
            digging++;
            dino.setDinoAction(DinoAnimations.ACT_DIG);
            if (digging % 5 == 0) rake(server);
            return;
        }
        if (plucking++ == 0) {
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.PLUCK);
        }
        if (plucking == BITE) dino.playSound(SoundEvents.ROOTS_HIT, 0.7F, 1.0F);
        if (plucking == OUT) pull(server);
        if (!root.isEmpty() && plucking >= CHEW && plucking % 4 == 0) {
            Vec3 mouth = dino.position().add(ahead().scale(dino.getBbWidth() * 0.9D)).add(0.0D, dino.getBbHeight() * 0.85D, 0.0D);
            server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, root), mouth.x, mouth.y, mouth.z, 4, 0.04D, 0.04D, 0.04D, 0.03D);
            dino.playSound(SoundEvents.GENERIC_EAT, 0.6F, 1.4F);
        }
        if (plucking >= LENGTH) swallow(server);
    }

    private Vec3 ahead() {
        return Vec3.directionFromRotation(0.0F, dino.getYRot());
    }

    /** Walks to the stand; the path ends some way short of it, so the last steps go straight. */
    private boolean arrived() {
        walking++;
        double off = dino.position().subtract(stand).horizontalDistanceSqr();
        if (off <= 0.015D) return true;
        boolean near = off < 2.5D || off < 9.0D && walking > 10 && dino.getNavigation().isDone();
        if (near && Math.abs(dino.getY() - stand.y) < 0.6D) {
            dino.getNavigation().stop();
            dino.getMoveControl().setWantedPosition(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT);
        } else if (walking % 20 == 1 && !dino.getNavigation().moveTo(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT * 1.3D)) walking = WALK + 1;
        return off <= 0.12D && walking % 40 == 0;
    }

    /** One stroke of a hand: earth flies out backwards between the legs. */
    private void rake(ServerLevel server) {
        BlockState s = server.getBlockState(soil);
        Vec3 dir = ahead(), hands = dino.position().add(dir.scale(REACH * 0.6D));
        double side = digging % 10 == 0 ? 0.07D : -0.07D;
        for (int i = 0; i < 2; i++) {
            double speed = 0.10D + dino.getRandom().nextDouble() * 0.1D;
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s), hands.x - dir.z * side, hands.y + 0.06D, hands.z + dir.x * side, 0, -dir.x * speed, 0.05D, -dir.z * speed, 1.0D);
        }
        if (digging % 10 == 0) dino.playSound(s.getSoundType().getHitSound(), 0.45F, 1.1F + dino.getRandom().nextFloat() * 0.2F);
    }

    private void pull(ServerLevel server) {
        if (!diggable(soil)) return; // somebody else was quicker
        BlockPos above = soil.above();
        BlockState plant = server.getBlockState(above), ground = server.getBlockState(soil);
        dino.playSound(SoundEvents.ROOTS_BREAK, 0.9F, 0.9F);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), above.getX() + 0.5D, above.getY() + 0.05D, above.getZ() + 0.5D, 5, 0.12D, 0.05D, 0.12D, 0.06D);
        root = new ItemStack(Items.HANGING_ROOTS);
        if (garden) {
            root = new ItemStack(plant.is(Blocks.CARROTS) ? Items.CARROT : plant.is(Blocks.POTATOES) ? Items.POTATO : Items.BEETROOT);
            List<ItemStack> left = Block.getDrops(plant, server, above, null);
            server.destroyBlock(above, false, dino);
            for (ItemStack stack : left) {
                if (stack.is(root.getItem())) {
                    stack.shrink(1);
                    break;
                }
            }
            for (ItemStack stack : left) if (!stack.isEmpty()) toss(server, stack);
            return;
        }
        if (!plant.isAir() && griefing()) server.destroyBlock(above, false, dino);
        if (dino.getRandom().nextFloat() < 0.25F) toss(server, find(server, ground));
    }

    /** Lies beside the hole afterwards. */
    private void toss(ServerLevel server, ItemStack stack) {
        if (!server.getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT)) return;
        Vec3 dir = ahead();
        double side = dino.getRandom().nextBoolean() ? 0.1D : -0.1D;
        ItemEntity item = new ItemEntity(server, soil.getX() + 0.5D, soil.getY() + 1.1D, soil.getZ() + 0.5D, stack, -dir.z * side, 0.2D, dir.x * side);
        item.setDefaultPickUpDelay();
        server.addFreshEntity(item);
    }

    /** What else comes up with the earth: now and then a fossil tooth or bone of the region. */
    private ItemStack find(ServerLevel server, BlockState ground) {
        int r = dino.getRandom().nextInt(100);
        if (r < 6) {
            boolean tooth = r < 3;
            ItemStack fossil = new ItemStack((tooth ? LabRegistries.FOSSIL_TOOTH : LabRegistries.FOSSIL_BONE).get());
            LabSampling.set(fossil, LabSampling.found(server, soil, tooth ? SourceType.TOOTH : SourceType.BONE, dino.getRandom()));
            return fossil;
        }
        if (ground.is(Blocks.CLAY)) return new ItemStack(Items.CLAY_BALL);
        if (ground.is(BlockTags.SAND)) return new ItemStack(r < 60 ? Items.STICK : Items.BONE_MEAL);
        return new ItemStack(r < 45 ? Items.HANGING_ROOTS : r < 70 ? Items.BONE_MEAL : r < 85 ? Items.BEETROOT_SEEDS : Items.FLINT);
    }

    private void swallow(ServerLevel server) {
        if (!root.isEmpty()) {
            float meal = garden ? 22.0F : 14.0F;
            dino.feed(meal);
            for (BaseDinoEntity young : server.getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(5.0D),
                    e -> e != dino && e.isAlive() && e.isBaby() && e.hunger() > 25.0F && e.speciesId().equals(dino.speciesId()))) {
                young.feed(meal);
                break;
            }
            eaten++;
        }
        last = soil;
        soil = null;
        digging = 0;
        plucking = 0;
        walking = 0;
        root = ItemStack.EMPTY;
        if (eaten > 0 && eaten < ROOTS && dino.hunger() > 12.0F && calm()) findPlace();
    }

    @Override
    public void stop() {
        dino.getNavigation().stop();
        if (dino.dinoAction() == DinoAnimations.ACT_DIG) dino.setDinoAction(DinoAnimations.ACT_NONE);
        readyAt = dino.tickCount + (eaten > 0 ? 500 : 100);
        soil = null;
        digging = 0;
        plucking = 0;
        root = ItemStack.EMPTY;
    }
}
