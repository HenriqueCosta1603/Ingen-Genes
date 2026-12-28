package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.FallingTree;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Fells a young tree for its leaves (Zuniceratops, NewDinos.fells). The hungry one calls, up to three grown ones stand round the trunk,
 * one behind it and one on each side of the lane it will fall along, and gnaw in turns ("gnaw") until it cracks and comes down (FallingTree).
 * More beaks are faster. Then they eat the leaves, the young first come first served; the trunk is left lying for whoever wants the wood,
 * and a sapling stands where the tree was. Only small wild trees with one straight trunk; never one with something built near it, nor
 * one with a torch, a lantern or a campfire close by, and none while enough wood of earlier trees still lies about.
 * Its describer thinks that the shearing teeth went through wood as thick as an arm (D. G. Wolfe, in Discover); felling trees together is a guess.
 */
public class DinoFellGoal extends Goal {
    private static final int RANGE = 14;
    private static final int LOGS = 12;
    private static final int LONGEST = 2400;
    /** Ticks between two trees of one herd. */
    private static final int REST = 9000;
    /** Lying logs in the neighbourhood that make them leave the trees alone. */
    private static final int LITTER = 14;
    private static final int LOOP = 48;
    /** Ticks into the loop at which the beak closes, and at which it tears. */
    private static final int[] BITES = {5, 10, 15, 29, 34, 39};
    private static final int[] TEARS = {20, 44};
    /** After the crack they stand and watch it fall, and a moment longer. */
    private static final int WATCH = FallingTree.FALL + 14;

    /** A tree that can be felled and the side it will fall to. */
    public record Tree(BlockPos foot, int height, List<BlockPos> blocks, Direction way) {}

    /** The work of one group; every member holds the same object. */
    public static final class Felling {
        private final Tree tree;
        private final BaseDinoEntity[] at = new BaseDinoEntity[3];
        private final long began;
        private final int need;
        private int bites;
        private int shown = -1;
        private long fell = -1L;

        private Felling(Tree tree, long now) {
            this.tree = tree;
            this.began = now;
            this.need = 22 * tree.height;
        }

        /** 0 stands behind the tree, 1 and 2 on the sides. */
        private Direction side(int i) {
            return i == 0 ? tree.way.getOpposite() : i == 1 ? tree.way.getClockWise() : tree.way.getCounterClockWise();
        }

        private int size() {
            int n = 0;
            for (BaseDinoEntity d : at) if (d != null) n++;
            return n;
        }
    }

    private final BaseDinoEntity dino;
    private int nextLook;
    private int place;
    private int walking;
    private int gnawing;

    public DinoFellGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.nextLook = 200 + dino.getRandom().nextInt(400);
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private static boolean fit(BaseDinoEntity d) {
        return d.isAlive() && d.growth() >= 0.8F && d.getTarget() == null && d.alarmTicks() <= 0 && d.expelledTicks() <= 0 && !d.isDinoSleeping() && !d.isHeld()
                && !d.isInWater() && !d.isPassenger() && !d.isVehicle() && !d.isLeashed() && !d.isInLove() && d.hurtTime == 0;
    }

    // ------------------------------------------------------------------ the tree
    private static boolean wildLeaf(BlockState s) {
        return s.is(BlockTags.LEAVES) && s.hasProperty(LeavesBlock.PERSISTENT) && !s.getValue(LeavesBlock.PERSISTENT) && s.hasProperty(LeavesBlock.DISTANCE);
    }

    /** Nothing here that somebody put: air, leaves, plants, snow, the natural ground. */
    private static boolean wild(Level level, BlockPos p, BlockState s) {
        return s.isAir() || wildLeaf(s) || s.canBeReplaced() && s.getFluidState().isEmpty() || s.is(BlockTags.SAPLINGS) || s.is(BlockTags.FLOWERS) || s.is(BlockTags.DIRT) || s.is(BlockTags.SAND)
                || s.is(BlockTags.BASE_STONE_OVERWORLD) || s.is(BlockTags.OVERWORLD_NATURAL_LOGS);
    }

    /** Reads the tree whose lowest log is here: one straight trunk, 3 to 9 blocks high, with its own leaves. Null if it is none, or not theirs to take. */
    @Nullable
    public static Tree read(Level level, BlockPos foot, @Nullable Direction first) {
        BlockState bark = level.getBlockState(foot);
        if (!bark.is(BlockTags.OVERWORLD_NATURAL_LOGS) || !bark.hasProperty(RotatedPillarBlock.AXIS) || bark.getValue(RotatedPillarBlock.AXIS) != Direction.Axis.Y
                || !level.getBlockState(foot.below()).is(BlockTags.DIRT)) return null;
        Set<BlockPos> logs = new HashSet<>();
        Deque<BlockPos> open = new ArrayDeque<>();
        logs.add(foot);
        open.add(foot);
        while (!open.isEmpty()) {
            BlockPos p = open.poll();
            for (BlockPos q : BlockPos.betweenClosed(p.offset(-1, 0, -1), p.offset(1, 1, 1))) {
                if (logs.contains(q) || !level.getBlockState(q).is(BlockTags.LOGS)) continue;
                if (q.getY() == foot.getY() || logs.size() >= LOGS) return null; // two trunks, or a big one
                logs.add(q.immutable());
                open.add(q.immutable());
            }
        }
        int height = 0;
        while (logs.contains(foot.above(height))) height++;
        if (height < 3 || height > 9) return null;
        // the leaves that hang on this trunk and on no other: their own count of the distance to the nearest log fits
        Map<BlockPos, Integer> leaves = new HashMap<>();
        for (BlockPos p : logs) {
            for (Direction d : Direction.values()) {
                BlockPos q = p.relative(d);
                BlockState s = level.getBlockState(q);
                if (logs.contains(q)) continue;
                if (!wild(level, q, s)) return null; // a nest, a lamp, a wall
                if (wildLeaf(s) && s.getValue(LeavesBlock.DISTANCE) == 1 && leaves.putIfAbsent(q, 1) == null) open.add(q);
            }
        }
        while (!open.isEmpty()) {
            BlockPos p = open.poll();
            int n = leaves.get(p) + 1;
            if (n > 6 || leaves.size() > 160) continue;
            for (Direction d : Direction.values()) {
                BlockPos q = p.relative(d);
                BlockState s = level.getBlockState(q);
                if (s.is(BlockTags.LEAVES) && !wildLeaf(s)) return null; // cut or planted by hand
                if (wildLeaf(s) && s.getValue(LeavesBlock.DISTANCE) == n && leaves.putIfAbsent(q, n) == null) open.add(q);
            }
        }
        if (leaves.size() < 8 || FallingTree.sapling(level.getBlockState(leaves.keySet().iterator().next())) == null) return null;
        for (BlockPos q : BlockPos.betweenClosed(foot.offset(-5, -2, -5), foot.offset(5, 4, 5))) {
            BlockState s = level.getBlockState(q);
            if (s.getLightEmission() >= 7) return null; // a torch, a lantern or a fire guards it
        }
        List<BlockPos> blocks = new ArrayList<>(logs);
        blocks.addAll(leaves.keySet());
        for (int i = 0; i < 4; i++) {
            Direction way = first == null ? Direction.from2DDataValue(i) : i == 0 ? first : i == 1 ? first.getClockWise() : i == 2 ? first.getCounterClockWise() : first.getOpposite();
            if (clear(level, foot, height, way)) return new Tree(foot, height, blocks, way);
        }
        return null;
    }

    /** Is there room for it to come down on this side, and nothing that somebody built? */
    private static boolean clear(Level level, BlockPos foot, int height, Direction way) {
        for (int i = 1; i <= height + 1; i++) {
            for (int side = -1; side <= 1; side++) {
                for (int dy = 0; dy <= 2; dy++) {
                    BlockPos p = foot.relative(way, i).relative(way.getClockWise(), side).above(dy);
                    BlockState s = level.getBlockState(p);
                    if (!wild(level, p, s) || !s.getFluidState().isEmpty()) return false;
                    if (side == 0 && dy >= 1 && !s.is(BlockTags.LEAVES) && !s.getCollisionShape(level, p).isEmpty()) return false; // a slope or another trunk
                }
            }
        }
        return true;
    }

    /** The middle of the animal that gnaws from this side, its beak at the trunk. */
    private static Vec3 stand(BaseDinoEntity d, BlockPos foot, Direction side) {
        return stand(foot, side, far(d));
    }

    private static double far(BaseDinoEntity d) {
        return NewDinos.fells(d.speciesId()) * d.getAgeScale() * d.getScale() + 0.40D;
    }

    static Vec3 stand(BlockPos foot, Direction side, double far) {
        return new Vec3(foot.getX() + 0.5D + side.getStepX() * far, foot.getY(), foot.getZ() + 0.5D + side.getStepZ() * far);
    }

    private static boolean room(BaseDinoEntity d, BlockPos foot, Direction side) {
        return room(d, foot, side, far(d));
    }

    private static boolean room(LivingEntity d, BlockPos foot, Direction side, double far) {
        Vec3 s = stand(foot, side, far);
        return DinoSenses.firm(d.level(), BlockPos.containing(s)) && d.level().noCollision(d, d.getBoundingBox().move(s.x - d.getX(), s.y + 0.1D - d.getY(), s.z - d.getZ()));
    }

    /** The nearest tree with a place to stand behind it. */
    @Nullable
    public static Tree look(BaseDinoEntity dino) {
        return look(dino, far(dino));
    }

    /** The same for any animal that gnaws from this far (blocks from its middle to that of the trunk). */
    @Nullable
    public static Tree look(LivingEntity dino, double far) {
        Level level = dino.level();
        BlockPos o = dino.blockPosition();
        List<BlockPos> feet = new ArrayList<>();
        int litter = 0;
        for (BlockPos p : BlockPos.betweenClosed(o.offset(-RANGE, -3, -RANGE), o.offset(RANGE, 3, RANGE))) {
            BlockState s = level.getBlockState(p);
            if (!s.is(BlockTags.OVERWORLD_NATURAL_LOGS) || !s.hasProperty(RotatedPillarBlock.AXIS)) continue;
            if (s.getValue(RotatedPillarBlock.AXIS) != Direction.Axis.Y) {
                if (++litter >= LITTER) return null;
            } else if (level.getBlockState(p.below()).is(BlockTags.DIRT)) feet.add(p.immutable());
        }
        feet.sort((a, b) -> Double.compare(a.distSqr(o), b.distSqr(o)));
        int tried = 0;
        for (BlockPos foot : feet) {
            if (++tried > 12) break;
            Direction away = Direction.getNearest(foot.getX() - dino.getX(), 0.0D, foot.getZ() - dino.getZ());
            Tree tree = read(level, foot, away.getAxis().isVertical() ? Direction.NORTH : away);
            if (tree != null && room(dino, foot, tree.way.getOpposite(), far)) return tree;
        }
        return null;
    }

    public static void begin(BaseDinoEntity first, Tree tree) {
        Felling f = new Felling(tree, first.level().getGameTime());
        f.at[0] = first;
        first.fell(f);
        List<BaseDinoEntity> herd = new ArrayList<>(DinoSenses.mates(first, 20.0D));
        herd.removeIf(d -> d.felling() != null || !fit(d));
        herd.sort((a, b) -> Double.compare(a.distanceToSqr(first), b.distanceToSqr(first)));
        for (BaseDinoEntity d : herd) {
            int free = f.at[1] == null && room(d, tree.foot, f.side(1)) ? 1 : f.at[2] == null && room(d, tree.foot, f.side(2)) ? 2 : 0;
            if (free == 0) continue;
            f.at[free] = d;
            d.fell(f);
        }
        first.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
        first.callSound();
    }

    // ------------------------------------------------------------------ goal
    @Override
    public boolean canUse() {
        if (dino.felling() != null) return fit(dino) || leave();
        if (dino.tickCount < nextLook || dino.hunger() < 35.0F || !fit(dino)) return false;
        nextLook = dino.tickCount + 160 + dino.getRandom().nextInt(120);
        Level level = dino.level();
        if (!level.isDay() || !level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING) || level.getGameTime() < dino.felledAt() + REST) return false;
        for (BaseDinoEntity d : DinoSenses.mates(dino, 24.0D)) if (d.felling() != null || level.getGameTime() < d.felledAt() + REST) return false;
        if (!level.getEntitiesOfClass(ItemEntity.class, dino.getBoundingBox().inflate(12.0D, 4.0D, 12.0D), e -> e.getItem().is(ItemTags.LEAVES)).isEmpty()) return false; // there is still some to eat
        Tree tree = look(dino);
        if (tree == null) return false;
        begin(dino, tree);
        return true;
    }

    /** Out of the group; always false. */
    private boolean leave() {
        Felling f = dino.felling();
        if (f != null) {
            for (int i = 0; i < 3; i++) if (f.at[i] == dino) f.at[i] = null;
            if (f.size() == 0) show(f, -1);
            dino.fell(null);
        }
        return false;
    }

    @Override
    public boolean canContinueToUse() {
        Felling f = dino.felling();
        if (f == null) return false;
        long now = dino.level().getGameTime();
        if (f.fell >= 0L) return now < f.fell + WATCH && dino.getTarget() == null && dino.hurtTime == 0;
        return fit(dino) && now - f.began < LONGEST && walking < 400 && dino.level().getBlockState(f.tree.foot).is(BlockTags.LOGS);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        walking = 0;
        gnawing = 0;
        Felling f = dino.felling();
        for (int i = 0; f != null && i < 3; i++) if (f.at[i] == dino) place = i;
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_GNAW) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        leave();
    }

    @Override
    public void tick() {
        Felling f = dino.felling();
        if (f == null) return;
        Vec3 trunk = Vec3.atBottomCenterOf(f.tree.foot);
        if (f.fell >= 0L) { // heads up, eyes on the tree
            if (dino.dinoAction() == DinoAnimations.ACT_GNAW) dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.getNavigation().stop();
            int gone = (int) (dino.level().getGameTime() - f.fell);
            double lean = Math.min(1.0D, gone / (double) FallingTree.FALL);
            dino.getLookControl().setLookAt(trunk.x + f.tree.way.getStepX() * f.tree.height * lean, trunk.y + f.tree.height * (1.0D - lean * lean), trunk.z + f.tree.way.getStepZ() * f.tree.height * lean);
            return;
        }
        Vec3 stand = stand(dino, f.tree.foot, f.side(place));
        if (gnawing == 0) {
            double off = dino.position().subtract(stand).horizontalDistanceSqr();
            if (off > 0.03D) {
                walking++;
                if (off < 2.5D && Math.abs(across(stand, f)) < 0.5D || off < 30.0D && walking > 20 && dino.getNavigation().isDone()) {
                    dino.getNavigation().stop();
                    dino.getMoveControl().setWantedPosition(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT);
                } else if (walking % 20 == 1) {
                    Vec3 wide = stand.add(Vec3.atLowerCornerOf(f.side(place).getNormal()).scale(1.0D)); // comes up to it from outside, not through the others
                    dino.getNavigation().moveTo(wide.x, wide.y, wide.z, DinoSpecies.STROLL_MULT * 1.4D);
                }
                return;
            }
        }
        dino.getNavigation().stop();
        dino.setDeltaMovement(dino.getDeltaMovement().multiply(0.3D, 1.0D, 0.3D));
        float yaw = (float) (Mth.atan2(trunk.z - dino.getZ(), trunk.x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 5.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        if (gnawing == 0 && Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) > 4.0F) {
            walking++;
            return;
        }
        if (dino.dinoAction() != DinoAnimations.ACT_GNAW) dino.setDinoAction(DinoAnimations.ACT_GNAW);
        int t = gnawing++ - DinoAnimations.BLEND;
        if (t < 0) return;
        for (int b : BITES) if (t % LOOP == b) bite(f, false);
        for (int b : TEARS) if (t % LOOP == b) bite(f, true);
        if (f.bites >= f.need && dino.level() instanceof ServerLevel server) timber(server, f);
    }

    /** How far off the line on which it walks up to the trunk. */
    private double across(Vec3 stand, Felling f) {
        Direction d = f.side(place).getClockWise();
        return (dino.getX() - stand.x) * d.getStepX() + (dino.getZ() - stand.z) * d.getStepZ();
    }

    private void bite(Felling f, boolean tear) {
        if (!(dino.level() instanceof ServerLevel server)) return;
        f.bites++;
        BlockState state = server.getBlockState(f.tree.foot);
        Direction side = f.side(place);
        Vec3 at = Vec3.atBottomCenterOf(f.tree.foot).add(side.getStepX() * 0.55D, 0.5D, side.getStepZ() * 0.55D);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), at.x, at.y, at.z, tear ? 9 : 4, 0.12D, 0.12D, 0.12D, 0.05D);
        dino.playSound(tear ? SoundEvents.WOOD_BREAK : SoundEvents.WOOD_HIT, tear ? 0.7F : 0.5F, 0.8F + dino.getRandom().nextFloat() * 0.3F);
        show(f, Math.min(9, f.bites * 10 / f.need));
        if (tear && f.bites > f.need * 2 / 3) { // it begins to sway: leaves come down
            BlockPos top = f.tree.foot.above(f.tree.height);
            BlockState leaf = server.getBlockState(top);
            if (leaf.is(BlockTags.LEAVES)) server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, leaf), top.getX() + 0.5D, top.getY() - 1.0D, top.getZ() + 0.5D, 14, 1.2D, 0.6D, 1.2D, 0.02D);
        }
    }

    /** The cracks of a block that is being broken. */
    private void show(Felling f, int stage) {
        if (stage == f.shown || !(dino.level() instanceof ServerLevel server)) return;
        f.shown = stage;
        server.destroyBlockProgress(-1 - Math.abs(f.tree.foot.hashCode() % 1000000), f.tree.foot, stage);
    }

    private void timber(ServerLevel server, Felling f) {
        show(f, -1);
        f.fell = server.getGameTime();
        Tree now = read(server, f.tree.foot, f.tree.way); // somebody may have built here meanwhile
        if (now == null || now.way != f.tree.way) {
            f.fell -= WATCH;
            return;
        }
        FallingTree.fell(server, now.foot, now.blocks, now.way);
        dino.callSound();
        for (BaseDinoEntity d : f.at) if (d != null) d.fell(f); // the rest begins now
    }
}
