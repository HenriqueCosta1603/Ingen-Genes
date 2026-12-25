package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

/**
 * Lives on termites (Mononykus, NewDinos.termites): leans its breast on a trunk with the head turned aside, hooks it open with the one claw
 * of each hand, jumps back a step, listens and laps up what swarms out (the "termites" animation). The trunk of a wild tree loses its bark
 * at that place, so it is not opened twice; wood that somebody has built with stays whole. Where no trees grow it tears up dead bushes or
 * opens a bank of earth. Its mate and its young come to the open nest and eat as well. The short strong arms fit the opening of wood with
 * termites (Senter 2005; Leedham et al. 2026), and wood with their borings is known from its rocks; that it did so is likely, not proven.
 */
public class DinoTermiteGoal extends Goal {
    private static final int RANGE = 14;
    private static final int WALK = 400;
    /** Ticks into the animation: the six strokes, the step back, first and last lap of the tongue, end. */
    private static final int FIRST = 14;
    private static final int LAST = 54;
    private static final int STROKE = 8;
    private static final int BACK = 64;
    private static final int LAP = 77;
    private static final int LAPPED = 109;
    private static final int LENGTH = 120;
    private static final int NESTS = 3;
    /** The claws strike this high, in blocks for a grown one 0.58 high. */
    private static final double STRIKE = 0.5D;
    private static final DustParticleOptions TERMITE = new DustParticleOptions(new org.joml.Vector3f(0.93F, 0.84F, 0.66F), 0.3F);

    private enum Kind { LOG, BUSH, BANK }

    private final BaseDinoEntity dino;
    @Nullable
    private BlockPos nest;
    @Nullable
    private BlockPos last;
    private Kind kind = Kind.LOG;
    private Vec3 stand = Vec3.ZERO;
    private boolean open;
    /** Its mate and young ones that have come to eat as well. */
    private final List<BaseDinoEntity> guests = new ArrayList<>();
    private int walking;
    private int working;
    private int eaten;
    private int readyAt;

    public DinoTermiteGoal(BaseDinoEntity dino) {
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
        return findNest();
    }

    /** What the block at the height of its feet is to it, or null. */
    @Nullable
    private Kind kindOf(BlockState s) {
        if (s.is(BlockTags.LOGS_THAT_BURN)) return BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath().startsWith("stripped_") ? null : Kind.LOG;
        if (s.is(Blocks.DEAD_BUSH)) return griefing() ? Kind.BUSH : null;
        return s.is(BlockTags.DIRT) || s.is(BlockTags.TERRACOTTA) ? Kind.BANK : null;
    }

    private boolean free(BlockPos p) {
        BlockState s = dino.level().getBlockState(p);
        return s.getCollisionShape(dino.level(), p).isEmpty() && s.getFluidState().isEmpty() && !s.is(BlockTags.FIRE) && !s.is(Blocks.SWEET_BERRY_BUSH);
    }

    /** The nearest trunk or dead bush it can walk to; else a bank of earth. */
    private boolean findNest() {
        BlockPos home = dino.blockPosition();
        List<BlockPos> wood = new ArrayList<>(), banks = new ArrayList<>();
        for (BlockPos p : BlockPos.betweenClosed(home.offset(-RANGE, -3, -RANGE), home.offset(RANGE, 3, RANGE))) {
            BlockState s = dino.level().getBlockState(p);
            if (s.isAir()) continue;
            Kind k = kindOf(s);
            if (k == null || p.equals(last)) continue;
            if (k != Kind.BANK) wood.add(p.immutable());
            else if (p.closerThan(home, 9.0D) && (free(p.north()) || free(p.south()) || free(p.west()) || free(p.east()))) banks.add(p.immutable());
        }
        for (List<BlockPos> places : List.of(wood, banks)) {
            places.sort((a, b) -> Double.compare(a.distSqr(home), b.distSqr(home)));
            int tries = 0;
            for (BlockPos p : places) {
                kind = kindOf(dino.level().getBlockState(p));
                if (!place(p)) continue;
                if (reachable()) {
                    nest = p;
                    return true;
                }
                if (++tries >= 5) break;
            }
        }
        return false;
    }

    private boolean reachable() {
        if (dino.position().distanceToSqr(stand) < 1.0D) return true;
        Path path = dino.getNavigation().createPath(BlockPos.containing(stand), 0);
        return path != null && path.canReach();
    }

    /** Finds a spot square in front of one side of the block from where the claws just reach it. */
    private boolean place(BlockPos p) {
        double reach = NewDinos.termites(dino.speciesId()) * dino.getBbWidth(), far = kind == Kind.BUSH ? Math.max(0.56D, 0.25D + reach) : 0.5D + reach;
        Vec3 middle = Vec3.atBottomCenterOf(p);
        double nearest = Double.MAX_VALUE;
        for (Direction d : Direction.Plane.HORIZONTAL) {
            BlockPos at = p.relative(d);
            Vec3 s = middle.add(d.getStepX() * far, 0.0D, d.getStepZ() * far);
            double off = s.distanceToSqr(dino.position());
            if (off >= nearest || !free(at) || !dino.level().getBlockState(at.below()).isFaceSturdy(dino.level(), at.below(), Direction.UP)
                    || !dino.level().noCollision(dino, dino.getDimensions(dino.getPose()).makeBoundingBox(s).deflate(0.02D)) || taken(s)) continue;
            nearest = off;
            stand = s;
        }
        return nearest < Double.MAX_VALUE;
    }

    private boolean taken(Vec3 s) {
        return !dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getDimensions(dino.getPose()).makeBoundingBox(s).inflate(0.15D), e -> e != dino && e.isAlive()).isEmpty();
    }

    @Override
    public void start() {
        walking = 0;
        working = 0;
        eaten = 0;
        open = false;
    }

    @Override
    public boolean canContinueToUse() {
        if (nest == null || walking > WALK || !calm()) return false;
        BlockState s = dino.level().getBlockState(nest);
        return open || kindOf(s) == kind || working > 0 && !s.isAir(); // opened from the other side meanwhile: there is enough for two
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (nest == null || working == 0 && !arrived()) return;
        dino.getNavigation().stop();
        if (working < FIRST) { // it slides past the mark: back to where the claws just touch and the head stays out of the wood
            Vec3 off = stand.subtract(dino.position());
            dino.setDeltaMovement(off.x * 0.35D, dino.getDeltaMovement().y, off.z * 0.35D);
        }
        float yaw = (float) (Mth.atan2(nest.getZ() + 0.5D - dino.getZ(), nest.getX() + 0.5D - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 12.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        if (working == 0) {
            if (Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) > 3.0F) return;
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.TERMITES);
            open = false;
        }
        working++;
        if (dino.level() instanceof ServerLevel server) work(server, working);
        if (working >= LENGTH) next();
    }

    /** Walks to the stand; the path ends some way short of it, so the last steps go straight. */
    private boolean arrived() {
        walking++;
        double off = dino.position().subtract(stand).horizontalDistanceSqr();
        if (off <= 0.004D) return true;
        boolean near = off < 2.5D || off < 9.0D && walking > 10 && dino.getNavigation().isDone();
        if (near && Math.abs(dino.getY() - stand.y) < 0.6D) {
            dino.getNavigation().stop();
            dino.getMoveControl().setWantedPosition(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT);
        } else if (walking % 20 == 1 && !dino.getNavigation().moveTo(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT * 1.3D)) walking = WALK + 1;
        return off <= 0.03D && walking % 20 == 0;
    }

    private void work(ServerLevel server, int t) {
        BlockState s = server.getBlockState(nest);
        Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.getYRot()), side = new Vec3(-ahead.z, 0.0D, ahead.x);
        double high = dino.getBbHeight() * STRIKE;
        Vec3 face = Vec3.atBottomCenterOf(nest).subtract(ahead.scale(kind == Kind.BUSH ? 0.12D : 0.53D)).add(0.0D, high, 0.0D);
        if (t >= FIRST && t <= LAST && (t - FIRST) % STROKE == 0) {
            int stroke = (t - FIRST) / STROKE;
            Vec3 at = face.add(side.scale(stroke % 2 == 0 ? -0.05D : 0.05D));
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s), at.x, at.y, at.z, 6, 0.06D, 0.05D, 0.06D, 0.04D);
            dino.playSound(s.getSoundType().getHitSound(), 0.7F, 1.2F + dino.getRandom().nextFloat() * 0.2F);
            if (kind != Kind.BUSH) server.destroyBlockProgress(dino.getId(), nest, 1 + stroke);
            if (t == LAST) open(server, s, face);
        }
        if (!open) return;
        if (t < LENGTH - 6 && t % 2 == 0) { // pale crumbs that crawl all over the opened place
            double y = nest.getY() + 0.08D + dino.getRandom().nextDouble() * (high + 0.12D);
            Vec3 at = face.add(side.scale((dino.getRandom().nextDouble() - 0.5D) * 0.5D));
            server.sendParticles(TERMITE, at.x, y, at.z, 3, 0.05D, 0.03D, 0.03D, 0.0D);
            if (t % 12 == 0) dino.playSound(SoundEvents.SILVERFISH_STEP, 0.25F, 1.8F);
        }
        if (t == BACK) call(server);
        if (t >= LAP && t <= LAPPED && (t - LAP) % 8 == 0) {
            dino.feed(kind == Kind.BANK ? 3.0F : 5.0F);
            dino.playSound(SoundEvents.GENERIC_EAT, 0.3F, 1.8F);
            for (BaseDinoEntity o : guests) {
                if (!o.isAlive() || o.distanceToSqr(stand) > 2.6D || o.alarmTicks() > 0 || o.dinoAction() != DinoAnimations.ACT_NONE && o.dinoAction() != DinoAnimations.ACT_EAT) continue;
                o.getNavigation().stop();
                o.getLookControl().setLookAt(Vec3.atCenterOf(nest));
                o.setDinoAction(DinoAnimations.ACT_EAT);
                o.feed(o.isBaby() ? 5.0F : 3.0F);
            }
        }
    }

    /** The last stroke: bark falls from a wild trunk, a dead bush breaks off, a bank only crumbles. */
    private void open(ServerLevel server, BlockState s, Vec3 face) {
        server.destroyBlockProgress(dino.getId(), nest, -1);
        open = true;
        dino.playSound(s.getSoundType().getBreakSound(), 0.8F, 1.1F);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s), face.x, face.y, face.z, 14, 0.12D, 0.12D, 0.12D, 0.06D);
        if (kind == Kind.BUSH) {
            server.destroyBlock(nest, true, dino);
            return;
        }
        BlockState bare = kind == Kind.LOG && griefing() && wild(nest) ? stripped(s) : null;
        if (bare == null) return;
        server.setBlock(nest, bare, Block.UPDATE_ALL);
        if (dino.getRandom().nextFloat() < 0.35F && server.getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT))
            Block.popResource(server, BlockPos.containing(stand), new ItemStack(Items.STICK));
    }

    /** The same log without its bark, in any mod that names it as the game does; null if there is none. */
    @Nullable
    private static BlockState stripped(BlockState s) {
        ResourceLocation id = BuiltInRegistries.BLOCK.getKey(s.getBlock());
        BlockState bare = BuiltInRegistries.BLOCK.getOptional(id.withPrefix("stripped_")).map(Block::defaultBlockState).orElse(null);
        return bare != null && bare.hasProperty(RotatedPillarBlock.AXIS) && s.hasProperty(RotatedPillarBlock.AXIS) ? bare.setValue(RotatedPillarBlock.AXIS, s.getValue(RotatedPillarBlock.AXIS)) : null;
    }

    /** Part of a tree that grew: leaves that nobody has placed hang on the same trunk. */
    private boolean wild(BlockPos log) {
        BlockPos.MutableBlockPos p = log.mutable();
        for (int k = 0; k < 24 && dino.level().getBlockState(p).is(BlockTags.LOGS); k++) {
            for (BlockPos q : BlockPos.betweenClosed(p.offset(-2, 0, -2), p.offset(2, 1, 2))) {
                BlockState s = dino.level().getBlockState(q);
                if (s.getBlock() instanceof LeavesBlock && s.hasProperty(LeavesBlock.PERSISTENT) && !s.getValue(LeavesBlock.PERSISTENT)) return true;
            }
            p.move(Direction.UP);
        }
        return false;
    }

    /** Mate and young ones close by come and lick up what crawls about. */
    private void call(ServerLevel server) {
        guests.clear();
        for (BaseDinoEntity o : server.getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(6.0D),
                e -> e != dino && e.isAlive() && !e.isDinoSleeping() && e.hunger() > 20.0F && e.getTarget() == null && e.dinoAction() == DinoAnimations.ACT_NONE && e.speciesId().equals(dino.speciesId()))) {
            Vec3 side = new Vec3(stand.z - nest.getZ() - 0.5D, 0.0D, nest.getX() + 0.5D - stand.x).normalize().scale(guests.size() % 2 == 0 ? 0.55D : -0.55D);
            o.getNavigation().moveTo(stand.x + side.x, stand.y, stand.z + side.z, DinoSpecies.STROLL_MULT * 1.5D);
            guests.add(o);
            if (guests.size() >= 3) break;
        }
    }

    private void dismiss() {
        for (BaseDinoEntity o : guests) if (o.dinoAction() == DinoAnimations.ACT_EAT) o.setDinoAction(DinoAnimations.ACT_NONE);
        guests.clear();
    }

    /** On to the next nest while it is hungry. */
    private void next() {
        last = nest;
        dismiss();
        nest = null;
        open = false;
        working = 0;
        walking = 0;
        eaten++;
        if (eaten < NESTS && dino.hunger() > 12.0F && calm()) findNest();
    }

    @Override
    public void stop() {
        dismiss();
        dino.getNavigation().stop();
        if (nest != null && working > 0) dino.level().destroyBlockProgress(dino.getId(), nest, -1);
        readyAt = dino.tickCount + (eaten > 0 ? 500 : 100);
        nest = null;
        open = false;
        working = 0;
    }
}
