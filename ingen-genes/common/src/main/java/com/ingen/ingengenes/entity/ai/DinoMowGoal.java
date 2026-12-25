package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoublePlantBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * Grazes like a lawn mower (Nigersaurus, NewDinos.mows): walks slowly in a straight lane with the wide mouth at the ground and swings it from side
 * to side, cutting every low plant in a strip; at the end of the lane it turns round and takes the next one. Others of its herd take the lanes beside
 * it. The mouth, wide and straight, and the teeth, over 500 and worn by low plants, are fact (Sereno et al. 2007); the lanes are a guess after geese
 * and cattle. High plants are cut down to low ones first. What it has eaten feeds the ground behind it: there grass and flowers come up, so that a
 * herd moves over a meadow without ending it. What counts as food is the block tag ground_cover.
 */
public class DinoMowGoal extends Goal {
    /** Low plants it cuts; new ferns and horsetails only have to be added to the tag. */
    public static final TagKey<Block> GROUND_COVER = TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "ground_cover"));
    private static final int SIGHT = 12;
    private static final int LANE = 14;
    private static final double SPEED = DinoSpecies.STROLL_MULT * 0.95D;
    private static final int LONGEST = 2400;
    private static final float MEAL = 1.5F;
    /** Plants eaten before the ground behind it is manured once. */
    private static final int DUNG = 7;

    /** A straight line over the meadow; dir is a unit vector. */
    public record Lane(Vec3 from, Vec3 dir) {
        /** Distance along the lane and to the left of it. */
        double along(Vec3 p) { return (p.x - from.x) * dir.x + (p.z - from.z) * dir.z; }

        double beside(Vec3 p) { return (p.x - from.x) * dir.z - (p.z - from.z) * dir.x; }

        Vec3 at(double along, double beside) { return new Vec3(from.x + dir.x * along + dir.z * beside, from.y, from.z + dir.z * along - dir.x * beside); }
    }

    private final BaseDinoEntity dino;
    @Nullable
    private Lane lane;
    private boolean onLane;
    private int ticks, walking, stuck, empty, eaten, readyAt;

    public DinoMowGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld()
                && !dino.isPassenger() && !dino.isLeashed() && dino.hurtTime == 0 && !dino.isInWater();
    }

    /** Width of the strip it cuts. */
    private double width() {
        return Math.max(1.0D, 2.6D * dino.getAgeScale() * dino.getScale());
    }

    private double mouth() {
        return NewDinos.mouthAhead(dino.speciesId()) * dino.getAgeScale() * dino.getScale();
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < readyAt || !calm()) return false;
        Lane beside = laneOfHerd();
        if (dino.hunger() < (beside != null ? 15.0F : 30.0F) || dino.getRandom().nextInt(reducedTickDelay(beside != null ? 15 : 40)) != 0) return false;
        lane = beside != null ? neighbour(beside) : null;
        if (lane == null) lane = firstLane();
        if (lane == null) readyAt = dino.tickCount + 100;
        return lane != null;
    }

    @Nullable
    private Lane laneOfHerd() {
        for (BaseDinoEntity m : DinoSenses.mates(dino, 24.0D)) if (m.lane() != null) return m.lane();
        return null;
    }

    /** The free lane closest to this animal among those beside the one already taken, heading the same way and level with its owner. */
    @Nullable
    private Lane neighbour(Lane other) {
        Lane best = null;
        double bestDist = Double.MAX_VALUE;
        double gap = Math.max(width(), dino.getBbWidth() + 1.6D);
        for (int k = -4; k <= 4; k++) {
            if (k == 0) continue;
            Vec3 start = other.at(Math.max(0.0D, Math.min(LANE, other.along(dino.position()))), k * gap);
            Lane l = new Lane(ground(start), other.dir());
            double d = dino.position().distanceToSqr(l.from());
            if (d < bestDist && free(l) && plants(l) >= 3) {
                best = l;
                bestDist = d;
            }
        }
        return best;
    }

    private boolean free(Lane l) {
        for (BaseDinoEntity m : DinoSenses.mates(dino, 32.0D)) {
            Lane o = m.lane();
            if (o != null && Math.abs(l.beside(o.from())) < Math.max(2.0D, dino.getBbWidth() + 1.0D) && Math.abs(l.along(o.from())) < LANE * 1.5D) return false;
        }
        return true;
    }

    /** From the nearest plant, the direction with the most plants. */
    @Nullable
    private Lane firstLane() {
        BlockPos plant = DinoSenses.findBlock(dino, SIGHT, 2, 2, (pos, state) -> state.is(GROUND_COVER));
        if (plant == null) return null;
        Vec3 to = Vec3.atBottomCenterOf(plant).subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        Vec3 start = to.length() <= mouth() ? dino.position() : dino.position().add(to.scale(1.0D - mouth() / to.length()));
        return bestFrom(ground(start), null);
    }

    /** At the end of a lane: back along the strip next to it, on the side that has more left. */
    @Nullable
    private Lane nextLane(Lane old) {
        Lane best = null;
        int most = 2;
        double end = old.along(dino.position());
        for (int side = -1; side <= 1; side += 2) {
            Lane l = new Lane(ground(old.at(end, side * width())), old.dir().scale(-1.0D));
            int n = plants(l);
            if (n > most && free(l)) {
                most = n;
                best = l;
            }
        }
        return best != null ? best : bestFrom(dino.position(), old);
    }

    @Nullable
    private Lane bestFrom(Vec3 start, @Nullable Lane old) {
        Lane best = null;
        int most = 2;
        for (int i = 0; i < 16; i++) {
            Lane l = new Lane(start, Vec3.directionFromRotation(0.0F, i * 22.5F));
            int n = plants(l);
            if (n > most && free(l)) {
                most = n;
                best = l;
            }
        }
        return best;
    }

    private Vec3 ground(Vec3 at) {
        BlockPos p = BlockPos.containing(at);
        for (int dy = 3; dy >= -3; dy--) if (DinoSenses.firm(dino.level(), p.above(dy))) return new Vec3(at.x, p.getY() + dy, at.z);
        return at;
    }

    /** Plants in the strip the mouth will pass over. */
    private int plants(Lane l) {
        int n = 0;
        int half = Mth.floor(width() * 0.5D);
        for (int a = 0; a < LANE; a++) for (int b = -half; b <= half; b++) if (plantAt(l.at(mouth() + a, b)) != null) n++;
        return n;
    }

    /** The lower end of a plant standing at that spot, on ground up to two blocks higher or lower. */
    @Nullable
    private BlockPos plantAt(Vec3 at) {
        BlockPos p = BlockPos.containing(at);
        for (int dy = 2; dy >= -2; dy--) {
            BlockState s = dino.level().getBlockState(p.above(dy));
            if (!s.is(GROUND_COVER)) continue;
            return s.hasProperty(DoublePlantBlock.HALF) && s.getValue(DoublePlantBlock.HALF) == DoubleBlockHalf.UPPER ? p.above(dy - 1) : p.above(dy);
        }
        return null;
    }

    @Override
    public void start() {
        ticks = 0;
        eaten = 0;
        take(lane);
    }

    private void take(@Nullable Lane l) {
        lane = l;
        dino.setLane(l);
        onLane = false;
        walking = stuck = empty = 0;
    }

    @Override
    public boolean canContinueToUse() {
        return lane != null && calm() && ticks < LONGEST && dino.hunger() > 2.0F;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (lane == null) return;
        ticks++;
        Vec3 here = dino.position();
        if (!onLane) { // to the start of the lane, head up
            if (dino.dinoAction() == DinoAnimations.ACT_STALK) dino.setDinoAction(DinoAnimations.ACT_NONE);
            if (here.subtract(lane.from()).horizontalDistanceSqr() < 1.6D || ++walking > 160) {
                if (walking > 160) lane = new Lane(here, lane.dir());
                onLane = true;
            } else if (walking % 10 == 1) dino.getNavigation().moveTo(lane.from().x, lane.from().y, lane.from().z, DinoSpecies.STROLL_MULT);
            return;
        }
        double along = lane.along(here);
        Vec3 ahead = lane.at(along + 3.0D, 0.0D);
        dino.getLookControl().setLookAt(here.x + lane.dir().x * 8.0D, dino.getEyeY(), here.z + lane.dir().z * 8.0D);
        if (ticks % 10 == 0 || dino.getNavigation().isDone()) {
            Vec3 g = ground(new Vec3(ahead.x, here.y, ahead.z));
            if (!DinoSenses.firm(dino.level(), BlockPos.containing(g)) || !dino.getNavigation().moveTo(g.x, g.y, g.z, SPEED)) stuck += 10;
        }
        if (dino.horizontalCollision) stuck++;
        double facing = Math.cos(Math.toRadians(dino.getYRot())) * lane.dir().z - Math.sin(Math.toRadians(dino.getYRot())) * lane.dir().x;
        if (facing > 0.8D) {
            dino.setDinoAction(DinoAnimations.ACT_STALK); // for this animal that pose is the mowing walk
            if (dino.level() instanceof ServerLevel server) mow(server, here);
        }
        if (along > LANE * 1.5D || stuck > 30 || empty > 160) take(nextLane(lane));
    }

    /** The mouth swings once from side to side in 40 ticks; what it passes over is cut. */
    private void mow(ServerLevel server, Vec3 here) {
        if (ticks % 4 != 0) return;
        double swing = Math.sin(ticks * Math.PI / 20.0D) * width() * 0.5D;
        Vec3 mouth = here.add(lane.dir().scale(mouth())).add(lane.dir().z * swing, 0.0D, -lane.dir().x * swing);
        BlockPos plant = plantAt(mouth);
        if (plant == null) plant = plantAt(mouth.subtract(lane.dir().scale(0.8D)));
        if (plant == null) {
            empty += 4;
            return;
        }
        empty = 0;
        BlockState s = server.getBlockState(plant);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s), plant.getX() + 0.5D, plant.getY() + 0.4D, plant.getZ() + 0.5D, 10, 0.3D, 0.2D, 0.3D, 0.05D);
        dino.playSound(s.getSoundType().getBreakSound(), 0.35F, 0.8F + dino.getRandom().nextFloat() * 0.3F);
        if (eaten % 4 == 0) dino.playEatSound();
        dino.feed(MEAL);
        eaten++;
        if (!server.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return;
        if (s.hasProperty(DoublePlantBlock.HALF)) { // a high plant is cut down to a low one
            server.setBlock(plant.above(), Blocks.AIR.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
            server.setBlock(plant, (s.is(Blocks.LARGE_FERN) ? Blocks.FERN : s.is(Blocks.TALL_GRASS) ? Blocks.SHORT_GRASS : Blocks.AIR).defaultBlockState(), Block.UPDATE_ALL);
        } else server.setBlock(plant, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
        dino.gameEvent(GameEvent.EAT);
        if (eaten % DUNG == 0) manure(server, here);
    }

    /** Behind the animal, on bare grass: low grass, now and then a flower. */
    private void manure(ServerLevel server, Vec3 here) {
        Vec3 back = here.subtract(lane.dir().scale(mouth() * 0.8D));
        List<Block> flowers = List.of(Blocks.DANDELION, Blocks.POPPY, Blocks.OXEYE_DAISY, Blocks.CORNFLOWER, Blocks.AZURE_BLUET);
        int grown = 0;
        for (int i = 0; i < 24 && grown < 5; i++) {
            BlockPos p = BlockPos.containing(back).offset(dino.getRandom().nextInt(5) - 2, 1, dino.getRandom().nextInt(5) - 2);
            for (int dy = 0; dy < 3; dy++, p = p.below()) {
                if (!server.getBlockState(p).isAir() || !server.getBlockState(p.below()).is(Blocks.GRASS_BLOCK)) continue;
                BlockState plant = (dino.getRandom().nextInt(8) == 0 ? flowers.get(dino.getRandom().nextInt(flowers.size())) : Blocks.SHORT_GRASS).defaultBlockState();
                if (!plant.canSurvive(server, p)) break;
                server.setBlock(p, plant, Block.UPDATE_ALL);
                server.sendParticles(ParticleTypes.HAPPY_VILLAGER, p.getX() + 0.5D, p.getY() + 0.4D, p.getZ() + 0.5D, 3, 0.3D, 0.2D, 0.3D, 0.0D);
                grown++;
                break;
            }
        }
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_STALK) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        take(null);
        readyAt = dino.tickCount + (eaten > 0 ? 300 : 100);
    }
}
