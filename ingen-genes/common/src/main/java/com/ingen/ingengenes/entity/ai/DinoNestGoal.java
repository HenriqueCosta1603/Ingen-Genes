package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.nest.DinoNestBlockEntity;
import com.ingen.ingengenes.nest.DinoNesting;
import com.ingen.ingengenes.nest.NestRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * The good mother (NewDinos.nests): scoops a nest out of the earth beside the nests of the others, a body length apart, lays the eggs,
 * brings plants whose rotting keeps them warm, stays near, and carries food to the hatchlings, which do not leave the nest at first.
 * Every adult of the colony helps with plants and food.
 * Fact: earth nests some 7 m apart, plants over the eggs, hatchlings with worn teeth that stayed in the nest. Guess: how the food was
 * given, and that others helped.
 * The Saltasaurus (NewDinos.bakes) looks for ground that something hot warms (tag warm_ground: magma, a campfire, lava), digs there with
 * its hind feet, its back to the hollow, and leaves the eggs to the heat; without such a place it covers them with plants as well. Its young
 * leave the nest at once and nobody feeds them. Fact: nests in the hot spring field of Sanagasta, used again and again, and holes scraped with
 * the hind feet at Auca Mahuevo. Guess: that a campfire would do.
 */
public class DinoNestGoal extends Goal {
    /** Nests of a colony lie this far apart. */
    private static final double APART = 7.0D;
    /** Round a hot spot they crowd together. */
    private static final double WARM_APART = 4.0D;
    private static final int SEARCH = 24;
    /** Younger than this they stay in the nest and are fed. */
    private static final float NESTLING = 0.12F;
    private static final float FED = 0.4F;
    private static final float WANTS_FOOD = 35.0F;
    private static final int NEST_TICKS = 60, GIVE_TICKS = 52;

    private enum Step { BUILD, LAY, PLANTS, COVER, STAY, FEED, NESTLING }

    private final BaseDinoEntity dino;
    private final boolean bakes;
    private Step step = Step.STAY;
    @Nullable
    private BlockPos nest;
    @Nullable
    private BlockPos plant;
    @Nullable
    private BaseDinoEntity young;
    private int ticks, walked, work;
    private int readyAt;
    private boolean done;

    public DinoNestGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.bakes = NewDinos.bakes(dino.speciesId());
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean free() {
        return dino.getTarget() == null && !dino.isDinoSleeping() && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isHeld()
                && !dino.isPassenger() && !dino.isLeashed() && !dino.isInLove();
    }

    private boolean griefing() {
        return dino.level().getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING);
    }

    @Nullable
    private DinoNestBlockEntity nestEntity() {
        return nest != null && dino.level().getBlockEntity(nest) instanceof DinoNestBlockEntity be ? be : null;
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < readyAt || dino.getRandom().nextInt(reducedTickDelay(20)) != 0 || !free()) return false;
        nest = null;
        plant = null;
        young = null;
        if (dino.growth() < NESTLING) return !bakes && nestling();
        if (dino.growth() < 0.8F) return false;
        if (!dino.nesting().clutch.isEmpty()) return placeForClutch();
        return !bakes && hungryYoung() || coldNest() || strayed();
    }

    private boolean nestling() {
        if (dino.hunger() >= 80.0F) return false; // nobody feeds it: it goes and looks for itself
        for (DinoNestBlockEntity be : DinoNesting.around(dino.level(), dino.blockPosition(), 12)) {
            nest = be.getBlockPos();
            step = Step.NESTLING;
            return true;
        }
        return false;
    }

    private boolean placeForClutch() {
        for (DinoNestBlockEntity be : DinoNesting.around(dino.level(), dino.blockPosition(), SEARCH)) {
            if (be.count() > 0 && !be.getBlockPos().equals(dino.nesting().nest) || be.room() < dino.nesting().clutch.size() || !be.freeFor(dino) || !bakes && nestlingsIn(be.getBlockPos())) continue;
            be.keep(dino, 1200);
            nest = be.getBlockPos();
            step = Step.LAY;
            return true;
        }
        nest = griefing() ? bakes ? warmSite() : site() : null;
        step = Step.BUILD;
        if (nest == null) readyAt = dino.tickCount + 40;
        return nest != null;
    }

    private boolean hungryYoung() {
        if (dino.hunger() >= 85.0F) return false;
        for (BaseDinoEntity m : DinoSenses.mates(dino, 16.0D)) {
            if (m.growth() >= FED || m.hunger() < WANTS_FOOD || m.isDinoSleeping() || m.alarmTicks() > 0 || !m.nesting().servedBy(dino)) continue;
            if (young == null || m.hunger() > young.hunger()) young = m;
        }
        if (young == null) return false;
        young.nesting().serve(dino, 200);
        step = Step.FEED;
        return true;
    }

    private boolean coldNest() {
        for (DinoNestBlockEntity be : DinoNesting.around(dino.level(), dino.blockPosition(), SEARCH)) {
            if (!be.wantsPlants() || !be.species().equals(dino.speciesId()) || !be.freeFor(dino)) continue;
            be.keep(dino, 600);
            nest = be.getBlockPos();
            plant = griefing() ? DinoSenses.findBlock(dino, 10, 2, 2, (pos, state) -> leafy(state) && !pos.closerThan(nest, 2.0D)) : null;
            step = plant != null ? Step.PLANTS : Step.COVER;
            return true;
        }
        return false;
    }

    /** With eggs or nestlings in its nest it does not wander off. */
    private boolean strayed() {
        DinoNestBlockEntity own = dino.nesting().nestEntity();
        if (own == null || own.getBlockPos().closerToCenterThan(dino.position(), 13.0D)) return false;
        nest = own.getBlockPos();
        step = Step.STAY;
        if (own.count() > 0) return true;
        return !bakes && nestlingsIn(nest);
    }

    private boolean nestlingsIn(BlockPos pos) {
        for (BaseDinoEntity m : DinoSenses.mates(dino, SEARCH * 2.0D)) {
            if (m.growth() < NESTLING && pos.closerToCenterThan(m.position(), 4.0D)) return true;
        }
        return false;
    }

    private static boolean leafy(BlockState s) {
        return s.is(Blocks.SHORT_GRASS) || s.is(Blocks.FERN) || s.is(Blocks.TALL_GRASS) || s.is(Blocks.LARGE_FERN) || s.is(Blocks.DEAD_BUSH);
    }

    private static boolean soil(BlockState s) {
        return s.is(BlockTags.DIRT) || s.is(BlockTags.SAND) || s.is(BlockTags.TERRACOTTA) || s.is(Blocks.GRAVEL);
    }

    /** Level bare earth: beside the nearest nest of the colony, otherwise not far from where it stands. */
    @Nullable
    private BlockPos site() {
        Level level = dino.level();
        var nests = DinoNesting.around(level, dino.blockPosition(), SEARCH + 10);
        BlockPos centre = nests.isEmpty() ? dino.blockPosition() : nests.get(0).getBlockPos();
        BlockPos best = null;
        for (int i = 0; i < 40; i++) {
            double angle = dino.getRandom().nextDouble() * Math.PI * 2.0D;
            double r = nests.isEmpty() ? 4.0D + dino.getRandom().nextDouble() * 5.0D : APART + 0.8D + dino.getRandom().nextDouble() * 2.0D;
            BlockPos at = centre.offset(Mth.floor(Math.cos(angle) * r + 0.5D), 0, Mth.floor(Math.sin(angle) * r + 0.5D));
            for (int dy = 2; dy >= -3; dy--) {
                BlockPos p = at.above(dy);
                if (!roomy(level, p)) continue;
                if (nests.stream().anyMatch(n -> n.getBlockPos().closerThan(p, APART))) break;
                if (best == null || p.distSqr(dino.blockPosition()) < best.distSqr(dino.blockPosition())) best = p;
                break;
            }
        }
        return best;
    }

    /** Beside the nearest hot spot: close enough for its heat, not on it, a little way from the other nests. If there is none, a place like any other. */
    @Nullable
    private BlockPos warmSite() {
        Level level = dino.level();
        BlockPos o = dino.blockPosition(), best = null;
        double least = Double.MAX_VALUE;
        var nests = DinoNesting.around(level, o, SEARCH + 10);
        for (BlockPos hot : BlockPos.betweenClosed(o.offset(-SEARCH, -5, -SEARCH), o.offset(SEARCH, 4, SEARCH))) {
            if (!DinoNesting.hot(level.getBlockState(hot))) continue;
            for (BlockPos p : BlockPos.betweenClosed(hot.offset(-3, -1, -3), hot.offset(3, 2, 3))) {
                double far = Math.max(Math.abs(p.getX() - hot.getX()), Math.abs(p.getZ() - hot.getZ()));
                double d = p.distSqr(o) + (far < 3.0D ? 30.0D : 0.0D); // rather three blocks away than two
                if (far < 2.0D || d >= least || !roomy(level, p) || !DinoNesting.heated(level, p) || nests.stream().anyMatch(n -> n.getBlockPos().closerThan(p, WARM_APART))) continue;
                least = d;
                best = p.immutable();
            }
        }
        return best != null ? best : site();
    }

    private static boolean roomy(Level level, BlockPos pos) {
        for (BlockPos p : BlockPos.betweenClosed(pos.offset(-1, 0, -1), pos.offset(1, 0, 1))) {
            BlockState here = level.getBlockState(p);
            if (!here.isAir() && !(here.canBeReplaced() && here.getFluidState().isEmpty()) || !soil(level.getBlockState(p.below()))
                    || !level.getBlockState(p.above()).getCollisionShape(level, p.above()).isEmpty()) return false;
        }
        return true;
    }

    @Override
    public boolean canContinueToUse() {
        if (done || !free()) return false;
        return switch (step) {
            case NESTLING -> dino.growth() < NESTLING && dino.hunger() < 80.0F && nestEntity() != null;
            case FEED -> young != null && young.isAlive() && ticks < 500;
            case BUILD -> ticks < 900;
            default -> ticks < 900 && nestEntity() != null;
        };
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        ticks = walked = work = 0;
        done = false;
    }

    @Override
    public void stop() {
        readyAt = dino.tickCount + (step == Step.NESTLING ? 20 : 60);
        dino.getNavigation().stop();
    }

    @Override
    public void tick() {
        ticks++;
        switch (step) {
            case NESTLING -> {
                Vec3 middle = Vec3.atBottomCenterOf(nest);
                if (dino.position().distanceToSqr(middle) > 0.9D) {
                    if (ticks % 20 == 1) dino.getNavigation().moveTo(middle.x, middle.y, middle.z, DinoSpecies.STROLL_MULT);
                } else if (!dino.getNavigation().isDone()) dino.getNavigation().stop();
            }
            case STAY -> {
                if (nest.closerToCenterThan(dino.position(), 7.0D)) done = true;
                else if (ticks % 20 == 1) dino.getNavigation().moveTo(nest.getX() + 0.5D, nest.getY(), nest.getZ() + 0.5D, DinoSpecies.STROLL_MULT * 1.3D);
            }
            case FEED -> feed();
            case PLANTS -> gather();
            case BUILD -> build();
            case LAY -> lay();
            case COVER -> cover();
        }
    }

    /** Goes to where head and hands reach the spot and turns to it. */
    private boolean at(Vec3 spot, double blocks) {
        return at(spot, blocks, false);
    }

    /** back: it turns its tail to the spot. */
    private boolean at(Vec3 spot, double blocks, boolean back) {
        double reach = blocks * dino.getScale();
        Vec3 away = dino.position().subtract(spot).multiply(1.0D, 0.0D, 1.0D);
        double d = away.length();
        if (!back) dino.getLookControl().setLookAt(spot.x, spot.y + 0.3D, spot.z, 30.0F, 30.0F);
        Vec3 turned = back ? away.scale(-1.0D) : away;
        boolean near = d < reach + 0.7D && d > reach - 0.8D;
        if (work > 0 || near || walked > 160 && d < reach + 2.5D) {
            dino.getNavigation().stop();
            face(turned);
            return Math.abs(Mth.wrapDegrees(yaw(turned) - dino.getYRot())) < 8.0F;
        }
        if (++walked > 300) done = true;
        if (d < reach) { // too close: a few steps back
            dino.getNavigation().stop();
            if (d > 0.4D) face(turned);
            dino.getMoveControl().strafe(back ? 0.6F : -0.6F, 0.0F);
        } else if (walked % 10 == 1) {
            Vec3 to = spot.add(away.scale(reach / d));
            if (!dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 1.5D) || dino.getNavigation().isDone()) {
                dino.getMoveControl().setWantedPosition(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 1.5D); // the last step is too short for a path
            }
        }
        return false;
    }

    private static float yaw(Vec3 away) {
        return (float) (Math.atan2(-away.z, -away.x) * 180.0D / Math.PI) - 90.0F;
    }

    private void face(Vec3 away) {
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw(away), 6.0F));
        dino.yBodyRot = dino.getYRot();
    }

    private void build() {
        if (!at(Vec3.atBottomCenterOf(nest), bakes ? 1.5D : 3.2D, bakes)) return;
        ServerLevel level = (ServerLevel) dino.level();
        if (work % NEST_TICKS == 0) dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.NEST);
        work++;
        int beat = work % NEST_TICKS;
        if (beat > 8 && beat < 50 && beat % 6 == 0) {
            BlockState ground = level.getBlockState(nest.below());
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), nest.getX() + 0.5D, nest.getY() + 0.15D, nest.getZ() + 0.5D, 14, 0.6D, 0.1D, 0.6D, 0.05D);
            level.playSound(null, nest, ground.getSoundType().getHitSound(), SoundSource.NEUTRAL, 0.8F, 0.8F);
        }
        if (work < NEST_TICKS * 2) return;
        if (!roomy(level, nest) || !griefing()) { // somebody built there meanwhile
            done = true;
            return;
        }
        for (BlockPos p : BlockPos.betweenClosed(nest.offset(-1, 0, -1), nest.offset(1, 0, 1))) {
            if (!level.getBlockState(p).isAir()) level.destroyBlock(p, false, dino);
        }
        level.setBlockAndUpdate(nest, NestRegistries.DINO_NEST.get().defaultBlockState());
        level.playSound(null, nest, SoundEvents.ROOTED_DIRT_PLACE, SoundSource.NEUTRAL, 1.0F, 0.8F);
        dino.nesting().nest = nest;
        next(Step.LAY);
        DinoNestBlockEntity be = nestEntity();
        if (be != null) be.keep(dino, 1200);
    }

    /** One egg after the other, then the first plants. */
    private void lay() {
        DinoNestBlockEntity be = nestEntity();
        if (be == null || !at(Vec3.atBottomCenterOf(nest), bakes ? 1.7D : 1.2D, bakes)) return;
        if (++work % 25 != 0) return;
        var clutch = dino.nesting().clutch;
        dino.nesting().nest = nest;
        if (!clutch.isEmpty() && be.add(clutch.get(0))) {
            clutch.remove(0);
            return;
        }
        next(Step.COVER);
    }

    private void next(Step to) {
        step = to;
        ticks = walked = work = 0;
    }

    private void gather() {
        BlockState state = dino.level().getBlockState(plant);
        if (!leafy(state)) {
            next(Step.COVER);
            return;
        }
        if (!at(Vec3.atBottomCenterOf(plant), 3.9D)) {
            if (walked > 200) next(Step.COVER);
            return;
        }
        if (work++ == 0) dino.setDinoAction(DinoAnimations.ACT_EAT);
        if (work < 30) return;
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.level().destroyBlock(plant, false, dino);
        next(Step.COVER);
    }

    private void cover() {
        DinoNestBlockEntity be = nestEntity();
        if (be == null || !at(Vec3.atBottomCenterOf(nest), bakes ? 1.5D : 3.6D, bakes)) return;
        if (work++ == 0) dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.NEST);
        if (work == 30) be.cover();
        if (work >= NEST_TICKS) done = true;
    }

    private void feed() {
        if (young == null || !at(young.position(), 3.9D)) return;
        if (work++ == 0) {
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.GIVE);
            young.nesting().serve(dino, 200);
        }
        young.getLookControl().setLookAt(dino, 30.0F, 30.0F);
        if (work == 22 || work == 32 || work == 42) {
            young.feed(18.0F);
            young.playEatSound();
            dino.share(3.0F);
            ((ServerLevel) dino.level()).sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.FERN)),
                    young.getX(), young.getY() + young.getBbHeight() + 0.2D, young.getZ(), 6, 0.12D, 0.1D, 0.12D, 0.02D);
        }
        if (work >= GIVE_TICKS) done = true;
    }
}
