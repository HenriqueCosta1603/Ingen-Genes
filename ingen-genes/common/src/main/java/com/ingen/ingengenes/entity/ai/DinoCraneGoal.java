package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;

/**
 * Feeds without taking a step (Mamenchisaurus). Moving a light neck of nine metres costs less than moving sixteen tonnes, so
 * it plants its feet and swings the neck from branch to branch (Christian et al. 2013 think so of M. youngi). It eats from
 * trees: hungry, it looks for one, walks up to where the neck reaches the crown and stays there. From the ground it only eats
 * when it is starving and there is no tree far and wide. Twigs and fruit that fall are food for the small plant eaters below;
 * that part is a guess, taken from the deer that follow monkeys. What counts as a crown is the block tag treetop_food.
 */
public class DinoCraneGoal extends Goal {
    /** Every block the neck feeds on in a tree; new trees only have to be added to the tag (or to minecraft:leaves). */
    public static final TagKey<Block> TREETOP = TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "treetop_food"));
    private static final int FAR = 24;
    private static final float STARVING = 85.0F;
    private static final float SIDE = 62.0F;
    private static final float UP = -42.0F;
    private static final float DOWN = 34.0F;
    /** Degrees per tick. */
    private static final float SWING = 1.6F;
    private static final int BITE = 34;
    private static final int COURSES = 6;

    private record Spot(BlockPos pos, float yaw, float pitch) {}

    private final BaseDinoEntity dino;
    private List<Spot> meal = List.of();
    private int course;
    private int biting;
    private int ticks;
    private float yaw;
    /** The tree it walks to, while no crown is in reach. */
    @Nullable
    private BlockPos tree;
    private int nextSearch;
    private float pitch;

    public DinoCraneGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean free() {
        return dino.isAlive() && !dino.isDinoSleeping() && dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.hurtTime == 0
                && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isLeashed() && dino.onGround();
    }

    @Override
    public boolean canUse() {
        if (dino.growth() < 0.8F || dino.hunger() < 35.0F || !free() || dino.getRandom().nextInt(reducedTickDelay(30)) != 0) return false;
        tree = null;
        meal = menu(true);
        if (meal.size() >= 3) return true;
        if (dino.tickCount < nextSearch) return false;
        nextSearch = dino.tickCount + 100;
        tree = findTree();
        if (tree != null) return true;
        if (dino.hunger() < STARVING) return false;
        meal = menu(false);
        return meal.size() >= 3;
    }

    /** The nearest crown the neck could reach from the ground below it; one too close to stand off from comes last. */
    @Nullable
    private BlockPos findTree() {
        int low = Mth.ceil(dino.getBbHeight() * 0.5F), top = Mth.floor((NewDinos.get(dino.speciesId()).neckUp + NewDinos.get(dino.speciesId()).neckReach * 0.6D) * size());
        double off = standOff();
        BlockPos at = dino.blockPosition();
        BlockPos best = null;
        double score = Double.MAX_VALUE;
        for (BlockPos p : BlockPos.betweenClosed(at.offset(-FAR, low, -FAR), at.offset(FAR, top, FAR))) {
            double dx = p.getX() + 0.5D - dino.getX(), dz = p.getZ() + 0.5D - dino.getZ();
            double w = Math.abs(Math.sqrt(dx * dx + dz * dz) - off);
            if (w >= score) continue;
            BlockState s = dino.level().getBlockState(p);
            if (!s.is(TREETOP) || !edible(p, s, true)) continue;
            best = p.immutable();
            score = w;
        }
        return best;
    }

    /** From the middle of the body to a branch at the height of the shoulders. */
    private double standOff() {
        NewDinos.NewDino d = NewDinos.get(dino.speciesId());
        return (d.neckAhead + d.neckReach * 0.8D) * size();
    }

    private float size() {
        return dino.getAgeScale() * dino.getScale();
    }

    /** First joint of the neck. */
    private Vec3 joint() {
        NewDinos.NewDino d = NewDinos.get(dino.speciesId());
        float s = size();
        return dino.position().add(Vec3.directionFromRotation(0.0F, dino.yBodyRot).scale(d.neckAhead * s)).add(0.0D, d.neckUp * s, 0.0D);
    }

    /** Where the neck has to point for that block, or null if the mouth does not get there without a step. */
    @Nullable
    private Spot aim(BlockPos pos, Vec3 joint, double reach) {
        Vec3 to = Vec3.atCenterOf(pos).subtract(joint);
        double far = to.length();
        if (Math.abs(far - reach) > 0.9D) return null;
        float turn = Mth.wrapDegrees((float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F - dino.yBodyRot);
        float tilt = (float) (-Math.asin(to.y / far) * Mth.RAD_TO_DEG);
        return Math.abs(turn) <= SIDE && tilt >= UP && tilt <= DOWN ? new Spot(pos.immutable(), turn, tilt) : null;
    }

    /** Up to six plants spread from one side to the other, high and low as they come. */
    private List<Spot> menu(boolean trees) {
        Vec3 joint = joint();
        double reach = NewDinos.get(dino.speciesId()).neckReach * size();
        int r = Mth.ceil(reach + 1.0D);
        BlockPos mid = BlockPos.containing(joint);
        List<Spot> found = new ArrayList<>();
        for (BlockPos p : BlockPos.betweenClosed(mid.offset(-r, -Mth.ceil(reach * 0.6D), -r), mid.offset(r, Mth.ceil(reach * 0.7D), r))) {
            Spot s = aim(p, joint, reach);
            if (s != null && edible(p, dino.level().getBlockState(p), trees) && way(joint, p)) found.add(s);
        }
        List<Spot> out = new ArrayList<>();
        float width = 2.0F * SIDE / COURSES;
        boolean high = dino.getRandom().nextBoolean();
        for (int i = 0; i < COURSES; i++) {
            float from = -SIDE + i * width;
            boolean up = high;
            List<Spot> here = found.stream().filter(s -> s.yaw >= from && s.yaw < from + width).toList();
            if (here.isEmpty()) continue;
            List<Spot> level = here.stream().filter(s -> s.pitch < 5.0F == up).toList();
            List<Spot> pick = level.isEmpty() ? here : level;
            out.add(pick.get(dino.getRandom().nextInt(pick.size())));
            high = !high;
        }
        for (int i = 0; i < 24 && out.size() < 4 && out.size() < found.size(); i++) { // one tree alone: several branches of it
            Spot s = found.get(dino.getRandom().nextInt(found.size()));
            if (!out.contains(s)) out.add(s);
        }
        out.sort(Comparator.comparingDouble(Spot::yaw));
        if (dino.getRandom().nextBoolean()) java.util.Collections.reverse(out);
        return out;
    }

    private boolean edible(BlockPos pos, BlockState s, boolean trees) {
        if (!trees && (s.is(Blocks.SHORT_GRASS) || s.is(Blocks.TALL_GRASS) || s.is(Blocks.FERN) || s.is(Blocks.LARGE_FERN) || s.is(Blocks.SWEET_BERRY_BUSH)
                || s.is(Blocks.HAY_BLOCK))) return true;
        if (!s.is(TREETOP)) return false;
        for (Direction d : Direction.values()) if (dino.level().isEmptyBlock(pos.relative(d))) return true; // the outside of the crown
        return false;
    }

    /** No trunk, hill or wall between the shoulders and the plant; leaves give way. */
    private boolean way(Vec3 from, BlockPos to) {
        Vec3 end = Vec3.atCenterOf(to);
        for (int i = 2; i < 10; i++) {
            BlockPos p = BlockPos.containing(from.lerp(end, i / 10.0D));
            BlockState s = dino.level().getBlockState(p);
            if (!p.equals(to) && !s.is(TREETOP) && s.isCollisionShapeFullBlock(dino.level(), p)) return false;
        }
        return true;
    }

    @Override
    public void start() {
        course = 0;
        biting = 0;
        ticks = 0;
        yaw = Mth.clamp(Mth.wrapDegrees(dino.yHeadRot - dino.yBodyRot), -SIDE, SIDE);
        pitch = 0.0F;
        dino.getNavigation().stop();
        dino.setYRot(dino.yBodyRot);
        if (tree == null) dino.setDinoAction(DinoAnimations.ACT_CRANE);
        else approach();
    }

    /** To where the crown is just one neck away: up to the tree, or back from it. */
    private void approach() {
        double dx = dino.getX() - tree.getX() - 0.5D, dz = dino.getZ() - tree.getZ() - 0.5D, d = Math.max(0.1D, Math.sqrt(dx * dx + dz * dz)), off = standOff();
        BlockPos to = dino.level().getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, BlockPos.containing(tree.getX() + 0.5D + dx / d * off, dino.getY(), tree.getZ() + 0.5D + dz / d * off));
        dino.getNavigation().moveTo(to.getX() + 0.5D, to.getY(), to.getZ() + 0.5D, DinoSpecies.STROLL_MULT * 1.4D);
    }

    /** On the way: stops as soon as there is enough within reach; once there, turns to the tree. */
    private void walk() {
        boolean there = dino.getNavigation().isDone();
        if (!there) dino.getLookControl().setLookAt(tree.getX() + 0.5D, tree.getY() + 0.5D, tree.getZ() + 0.5D);
        float left = 0.0F;
        if (there) {
            float to = (float) (Mth.atan2(tree.getZ() + 0.5D - dino.getZ(), tree.getX() + 0.5D - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
            dino.setYRot(Mth.approachDegrees(dino.getYRot(), to, 2.0F));
            dino.yBodyRot = dino.getYRot();
            dino.yHeadRot = dino.getYRot();
            left = Math.abs(Mth.degreesDifference(dino.getYRot(), to));
        }
        if (ticks % 10 != 0 || there && left > 25.0F) return;
        meal = menu(true);
        if (meal.size() >= 4 || there && left < 1.0F && !meal.isEmpty()) {
            tree = null;
            ticks = 0;
            yaw = 0.0F;
            dino.getNavigation().stop();
            dino.setYRot(dino.yBodyRot);
            dino.setDinoAction(DinoAnimations.ACT_CRANE);
        } else if (there && left < 1.0F || ticks > 800) {
            ticks = 9999; // no luck with this one
        }
    }

    @Override
    public boolean canContinueToUse() {
        return (tree != null || course < meal.size()) && free() && ticks < 900;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        ticks++;
        if (tree != null) {
            walk();
            return;
        }
        if (course >= meal.size()) return;
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_CRANE);
        Spot to = meal.get(course);
        yaw = Mth.approach(yaw, to.yaw, SWING);
        pitch = Mth.approach(pitch, to.pitch, SWING * 0.7F);
        // the head angles carry the direction of the neck to the client (DinoGeoModel#aimNeck)
        Vec3 look = dino.getEyePosition().add(Vec3.directionFromRotation(pitch, dino.yBodyRot + yaw).scale(16.0D));
        dino.getLookControl().setLookAt(look.x, look.y, look.z, 90.0F, 90.0F);
        BlockState plant = dino.level().getBlockState(to.pos);
        if (!edible(to.pos, plant, false)) {
            next();
            return;
        }
        if (ticks < 14 || yaw != to.yaw || pitch != to.pitch) return;
        biting++;
        if (biting % 12 == 6) {
            dino.playEatSound();
            if (dino.level() instanceof ServerLevel server) {
                server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, plant), to.pos.getX() + 0.5D, to.pos.getY() + 0.4D, to.pos.getZ() + 0.5D, 6, 0.3D, 0.25D, 0.3D, 0.05D);
            }
        }
        if (biting >= BITE) {
            swallow(to.pos, plant);
            next();
        }
    }

    private void next() {
        course++;
        biting = 0;
    }

    private void swallow(BlockPos pos, BlockState plant) {
        dino.feed(plant.is(Blocks.HAY_BLOCK) ? 30.0F : 12.0F);
        if (!(dino.level() instanceof ServerLevel level)) return;
        boolean griefing = level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING);
        if (plant.is(TREETOP)) { // the crown is never stripped bare, but something always falls
            if (dino.getRandom().nextInt(5) >= 2) return;
            List<ItemStack> fall = Block.getDrops(plant, level, pos, null);
            ItemStack one = fall.isEmpty() || fall.get(0).isEmpty() ? new ItemStack(plant.getBlock()) : fall.get(0).copyWithCount(1);
            BlockPos free = pos;
            for (int i = 0; i < 6 && !level.getBlockState(free).getCollisionShape(level, free).isEmpty(); i++) free = free.below(); // not onto the crown: through it
            ItemEntity item = new ItemEntity(level, free.getX() + 0.5D, free.getY() + 0.5D, free.getZ() + 0.5D, one, 0.0D, 0.0D, 0.0D);
            item.setDefaultPickUpDelay();
            level.addFreshEntity(item);
        } else if (griefing && dino.getRandom().nextInt(plant.is(Blocks.HAY_BLOCK) ? 6 : 3) == 0) {
            level.destroyBlock(pos, false);
            dino.gameEvent(GameEvent.EAT);
        }
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_CRANE) dino.setDinoAction(DinoAnimations.ACT_NONE);
        meal = List.of();
        tree = null;
        dino.getNavigation().stop();
    }
}
