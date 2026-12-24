package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CaveVines;
import net.minecraft.world.level.block.InfestedBlock;
import net.minecraft.world.level.block.SweetBerryBushBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Feeds with front teeth that point forward, like a pair of tweezers: listens with a tilted head, pushes the teeth into the ground or a crack,
 * works them left and right and pulls the catch out (the "pluck" animation). Three kinds of places: stone with silverfish in it, which is
 * clean stone afterwards; ripe berries, picked without a scratch; and loose ground with grubs, where something else may come up as well.
 * A hungry young one that stands by gets its share.
 */
public class DinoPluckGoal extends Goal {
    /** How far the teeth are in front of the hips when they go in, in widths of the body. */
    private static final double REACH = 1.55D;
    private static final int RANGE = 12;
    private static final int WALK = 300;
    /** Length of the animation in ticks and the ticks at which the teeth go in, twist, come out and the catch is swallowed. */
    private static final int LENGTH = 44;
    private static final int IN = 15;
    private static final int[] TWISTS = {18, 20, 22};
    private static final int OUT = 26;
    private static final int SWALLOW = 36;
    private static final int MOUTHFULS = 4;

    private enum Kind { STONE, BERRIES, GROUND }

    private final BaseDinoEntity dino;
    @Nullable
    private BlockPos target;
    @Nullable
    private BlockPos last;
    private Vec3 stand = Vec3.ZERO;
    private Kind kind = Kind.GROUND;
    private boolean caught;
    private int walking;
    private int plucking;
    private int eaten;
    private int readyAt;

    public DinoPluckGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld()
                && !dino.isPassenger() && !dino.isLeashed() && dino.hurtTime == 0 && !dino.isInWater();
    }

    @Override
    public boolean canUse() {
        if (dino.hunger() < 30.0F || dino.tickCount < readyAt || !calm()) return false;
        if (dino.getRandom().nextInt(reducedTickDelay(40)) != 0) return false;
        return findPlace();
    }

    /** What can be had at this block, or null. */
    @Nullable
    private Kind kindOf(BlockPos pos) {
        BlockState s = dino.level().getBlockState(pos);
        boolean griefing = dino.level().getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING);
        if (s.getBlock() instanceof InfestedBlock) return griefing ? Kind.STONE : null;
        if (s.is(Blocks.SWEET_BERRY_BUSH) && s.getValue(SweetBerryBushBlock.AGE) >= 2 || CaveVines.hasGlowBerries(s)) return griefing ? Kind.BERRIES : null;
        boolean loose = s.is(BlockTags.DIRT) || s.is(BlockTags.SAND) || s.is(Blocks.GRAVEL) || s.is(Blocks.CLAY);
        return loose && open(pos.above()) ? Kind.GROUND : null;
    }

    private boolean open(BlockPos pos) {
        BlockState s = dino.level().getBlockState(pos);
        return s.getCollisionShape(dino.level(), pos).isEmpty() && s.getFluidState().isEmpty() && !s.is(Blocks.SWEET_BERRY_BUSH) && !s.is(BlockTags.FIRE);
    }

    /** Silverfish and berries anywhere near come first; otherwise a patch of loose ground a few steps away. */
    private boolean findPlace() {
        BlockPos home = dino.blockPosition();
        BlockPos best = null;
        double nearest = Double.MAX_VALUE;
        for (BlockPos p : BlockPos.betweenClosed(home.offset(-RANGE, -2, -RANGE), home.offset(RANGE, 1, RANGE))) {
            BlockState s = dino.level().getBlockState(p);
            if (!(s.getBlock() instanceof InfestedBlock) && !s.is(Blocks.SWEET_BERRY_BUSH) && !CaveVines.hasGlowBerries(s)) continue;
            double d = p.distSqr(home);
            if (d < nearest && kindOf(p) != null && place(p)) {
                nearest = d;
                best = p.immutable();
            }
        }
        for (int i = 0; best == null && i < 24; i++) {
            BlockPos p = home.offset(dino.getRandom().nextInt(11) - 5, 1, dino.getRandom().nextInt(11) - 5);
            for (int k = 0; k < 4 && open(p); k++) p = p.below();
            if (kindOf(p) == Kind.GROUND && !p.equals(last) && place(p)) best = p;
        }
        if (best == null) return false;
        target = best;
        kind = kindOf(best);
        return place(best); // the stand belongs to this block again
    }

    /** Sets the stand: beside the block on its own level if it is open to the side, or on top of the ground next to it. */
    private boolean place(BlockPos p) {
        boolean top = open(p.above()) && kindOf(p) != Kind.BERRIES;
        for (int level = 0; level < 2; level++) {
            if (level == 1 && !top) return false;
            BlockPos floor = level == 0 ? p : p.above();
            double far = level == 0 ? 0.5D + dino.getBbWidth() * REACH * 1.05D : Math.max(0.5D, dino.getBbWidth() * REACH);
            Vec3 middle = Vec3.atBottomCenterOf(floor);
            double turn = Math.atan2(dino.getZ() - middle.z, dino.getX() - middle.x);
            for (int k = 0; k < 8; k++) {
                double a = turn + (k % 2 == 0 ? k / 2 : -(k + 1) / 2) * Math.PI / 4.0D;
                Vec3 s = middle.add(Math.cos(a) * far, 0.0D, Math.sin(a) * far);
                BlockPos at = BlockPos.containing(s);
                if (!at.equals(p) && open(at) && open(at.above()) && dino.level().getBlockState(at.below()).isFaceSturdy(dino.level(), at.below(), Direction.UP)
                        && dino.level().noCollision(dino, dino.getDimensions(dino.getPose()).makeBoundingBox(s).deflate(0.02D))) {
                    stand = s;
                    return true;
                }
            }
        }
        return false;
    }

    @Override
    public void start() {
        walking = 0;
        plucking = 0;
        eaten = 0;
    }

    @Override
    public boolean canContinueToUse() {
        return target != null && walking <= WALK && dino.getTarget() == null && !dino.isHeld() && !dino.isDinoSleeping()
                && (plucking > 0 ? dino.hurtTime == 0 && dino.alarmTicks() <= 0 : calm() && kindOf(target) != null);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (target == null) return;
        if (plucking == 0) {
            walking++;
            double off = dino.position().subtract(stand).horizontalDistanceSqr();
            if (off > 0.015D) {
                boolean near = off < 2.5D || off < 9.0D && walking > 10 && dino.getNavigation().isDone();
                if (near && Math.abs(dino.getY() - stand.y) < 0.6D) { // the path ends some way short of the place: the last steps go straight
                    dino.getNavigation().stop();
                    dino.getMoveControl().setWantedPosition(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT);
                } else if (walking % 20 == 1 && !dino.getNavigation().moveTo(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT)) walking = WALK + 1;
                if (off > 0.12D || walking % 40 != 0) return;
            }
        }
        dino.getNavigation().stop();
        float yaw = (float) (Mth.atan2(target.getZ() + 0.5D - dino.getZ(), target.getX() + 0.5D - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 12.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        if (plucking == 0) {
            if (Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) > 3.0F) return;
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.PLUCK);
            caught = false;
        }
        plucking++;
        if (dino.level() instanceof ServerLevel server) work(server, plucking);
        if (plucking >= LENGTH) next();
    }

    private void work(ServerLevel server, int t) {
        BlockState s = server.getBlockState(target);
        boolean below = stand.y > target.getY() + 0.5D;
        Vec3 side = stand.subtract(Vec3.atBottomCenterOf(target)).multiply(1.0D, 0.0D, 1.0D).normalize().scale(0.52D);
        Vec3 hole = below ? Vec3.atBottomCenterOf(target.above()).add(0.0D, 0.05D, 0.0D) : Vec3.atBottomCenterOf(target).add(side.x, 0.15D, side.z);
        if (t == IN) {
            dino.playSound(s.getSoundType().getHitSound(), 0.7F, 1.2F);
            dust(server, s, hole, 5);
        }
        for (int k : TWISTS) {
            if (t != k) continue;
            dino.playSound(s.getSoundType().getHitSound(), 0.4F, 1.4F + dino.getRandom().nextFloat() * 0.2F);
            dust(server, s, hole, 3);
        }
        if (t == OUT) {
            Kind now = kindOf(target);
            caught = now == kind;
            if (!caught) return; // somebody else was quicker
            dust(server, s, hole, 9);
            if (kind == Kind.STONE) {
                server.setBlock(target, ((InfestedBlock) s.getBlock()).hostStateByInfested(s), Block.UPDATE_ALL);
                dino.playSound(SoundEvents.SILVERFISH_HURT, 0.8F, 1.3F);
            } else if (kind == Kind.BERRIES) {
                server.setBlock(target, s.is(Blocks.SWEET_BERRY_BUSH) ? s.setValue(SweetBerryBushBlock.AGE, 1) : s.setValue(CaveVines.BERRIES, false), Block.UPDATE_CLIENTS);
                dino.playSound(SoundEvents.SWEET_BERRY_BUSH_PICK_BERRIES, 0.8F, 1.0F);
            } else {
                dino.playSound(s.getSoundType().getBreakSound(), 0.6F, 1.2F);
                if (dino.getRandom().nextFloat() < 0.2F && server.getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT)) {
                    ItemEntity item = new ItemEntity(server, hole.x, hole.y + 0.1D, hole.z, new ItemStack(find(s)), side.z * 0.15D, 0.22D, -side.x * 0.15D);
                    item.setDefaultPickUpDelay();
                    server.addFreshEntity(item);
                }
            }
        } else if (t == SWALLOW && caught) {
            Vec3 mouth = dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(dino.getBbWidth() * 1.4D)).add(0.0D, dino.getBbHeight() * 0.9D, 0.0D);
            Item bite = kind == Kind.BERRIES ? Items.SWEET_BERRIES : Items.COCOA_BEANS; // brown crumbs of a beetle's shell
            server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(bite)), mouth.x, mouth.y, mouth.z, 6, 0.05D, 0.05D, 0.05D, 0.03D);
            dino.playSound(SoundEvents.GENERIC_EAT, 0.6F, 1.5F);
            float meal = kind == Kind.STONE ? 16.0F : 9.0F;
            dino.feed(meal);
            for (BaseDinoEntity young : server.getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(5.0D),
                    e -> e != dino && e.isAlive() && e.isBaby() && e.hunger() > 25.0F && e.speciesId().equals(dino.speciesId()))) {
                young.feed(meal);
                break;
            }
        }
    }

    private void dust(ServerLevel server, BlockState s, Vec3 at, int n) {
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s), at.x, at.y, at.z, n, 0.1D, 0.04D, 0.1D, 0.05D);
    }

    /** What lies in the ground besides grubs. */
    private Item find(BlockState ground) {
        int r = dino.getRandom().nextInt(100);
        if (ground.is(BlockTags.SAND)) return r < 60 ? Items.BONE_MEAL : r < 92 ? Items.STICK : Items.GOLD_NUGGET;
        if (ground.is(Blocks.GRAVEL)) return r < 88 ? Items.FLINT : Items.IRON_NUGGET;
        if (ground.is(Blocks.CLAY)) return Items.CLAY_BALL;
        return r < 40 ? Items.BONE_MEAL : r < 70 ? Items.BEETROOT_SEEDS : r < 90 ? Items.PUMPKIN_SEEDS : Items.FLINT;
    }

    /** On to the next place while it is hungry. */
    private void next() {
        last = target;
        target = null;
        eaten++;
        plucking = 0;
        walking = 0;
        if (eaten < MOUTHFULS && dino.hunger() > 12.0F && calm()) findPlace();
    }

    @Override
    public void stop() {
        dino.getNavigation().stop();
        readyAt = dino.tickCount + (eaten > 0 ? 500 : 100);
        target = null;
        plucking = 0;
    }
}
