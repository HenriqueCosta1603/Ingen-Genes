package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.nest.DinoNestBlockEntity;
import com.ingen.ingengenes.nest.DinoNesting;
import com.ingen.ingengenes.nest.NestRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Sits on its eggs like a bird (NewDinos.broods): the female rakes out a nest and lays two pairs of eggs while she turns on the spot, so that
 * they lie in a ring; other females lay theirs into the same ring. Then a male (a female if there is none) sits in the empty middle with the
 * wings over the eggs and turns them, gets up to eat and comes back. The eggs grow only while somebody sits there and for two minutes more.
 * Whoever walks up to it on the nest is attacked; sneaking or with food in the hand it lets a player come near. At night and in the rain the
 * young creep under the wings, with or without a nest.
 * Fact: rings of giant eggs in pairs, up to three metres across, with an empty middle that is wider in bigger animals; smaller relatives
 * died sitting on such nests, arms spread. Hypothesis: that the father sat there, that several females shared a nest, and feathers at this
 * size. Guess: the young under the wings.
 */
public class DinoBroodGoal extends Goal {
    private static final int SEARCH = 32;
    /** Younger than this they shelter under the wings. */
    private static final float YOUNG = 0.3F;
    /** The trunk lies that far ahead of the point the animal stands on, in blocks. */
    private static final double AHEAD = 0.6D;
    private static final int RAKE_TICKS = 60;
    /** Room under the wings: to the side and ahead of the parent, in blocks. */
    private static final double[][] WARM = {{1.15, 1.1}, {-1.15, 1.1}, {1.45, 0.45}, {-1.45, 0.45}, {0.95, 1.75}, {-0.95, 1.75}, {1.0, -0.3}, {-1.0, -0.3}};

    private enum Step { BUILD, LAY, SIT, COVER, SHELTER, ASIDE }

    private final BaseDinoEntity dino;
    private Step step = Step.SIT;
    @Nullable
    private BlockPos nest;
    @Nullable
    private BaseDinoEntity parent;
    private Vec3 middle = Vec3.ZERO;
    private float yaw;
    private int ticks, walked, work, bothered, readyAt;
    private boolean done;

    public DinoBroodGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean free() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isHeld() && !dino.isPassenger()
                && !dino.isLeashed() && !dino.isInLove() && !dino.isInWater();
    }

    private boolean awake() {
        return !dino.isDinoSleeping() || step == Step.SHELTER;
    }

    private boolean griefing() {
        return dino.level().getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING);
    }

    /** Night, or rain on the back. */
    private static boolean harsh(BaseDinoEntity d) {
        return d.temperament().sleepTime(d.level()) || d.level().isRaining() && d.level().canSeeSky(d.blockPosition());
    }

    private static boolean brooding(BaseDinoEntity d) {
        return d.dinoAction() == DinoAnimations.ACT_BROOD;
    }

    @Nullable
    private DinoNestBlockEntity nestEntity() {
        return nest != null && dino.level().getBlockEntity(nest) instanceof DinoNestBlockEntity be && be.ring() ? be : null;
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < readyAt || dino.getRandom().nextInt(reducedTickDelay(20)) != 0 || !free()) return false;
        nest = null;
        parent = null;
        if (dino.growth() < YOUNG) return creepsUnder();
        if (dino.isDinoSleeping() || dino.growth() < 0.8F) return false;
        if (!dino.nesting().clutch.isEmpty()) return placeForClutch();
        return coldEggs() || coldYoung() || inTheWay();
    }

    private boolean creepsUnder() {
        if (dino.starving() || !harsh(dino)) return false;
        for (BaseDinoEntity m : DinoSenses.mates(dino, 24.0D)) {
            if (brooding(m) && (parent == null || m.distanceToSqr(dino) < parent.distanceToSqr(dino))) parent = m;
        }
        step = Step.SHELTER;
        return parent != null;
    }

    private boolean placeForClutch() {
        for (DinoNestBlockEntity be : DinoNesting.around(dino.level(), dino.blockPosition(), SEARCH, true)) {
            // only into a fresh clutch: they are to hatch together
            if (be.count() > 0 && (!be.species().equals(dino.speciesId()) || be.percent() > 15) || be.room() < dino.nesting().clutch.size()) continue;
            nest = be.getBlockPos();
            step = Step.LAY;
            return true;
        }
        nest = griefing() ? site() : null;
        step = Step.BUILD;
        if (nest == null) readyAt = dino.tickCount + 40;
        return nest != null;
    }

    private boolean coldEggs() {
        if (dino.hunger() > 55.0F || dino.thirst() > 60.0F) return false;
        for (DinoNestBlockEntity be : DinoNesting.around(dino.level(), dino.blockPosition(), SEARCH, true)) {
            if (be.count() == 0 || !be.species().equals(dino.speciesId()) || !be.freeFor(dino) || be.called(dino)) continue;
            if (!dino.isMale() && be.warm() && maleNear()) continue; // his turn, unless he is slow about it
            be.keep(dino, 400);
            nest = be.getBlockPos();
            step = Step.SIT;
            return true;
        }
        return false;
    }

    /** Nobody stands about on the eggs, or on the one that sits there. */
    private boolean inTheWay() {
        for (DinoNestBlockEntity be : DinoNesting.around(dino.level(), dino.blockPosition(), 5, true)) {
            if (be.count() == 0) continue;
            nest = be.getBlockPos();
            step = Step.ASIDE;
            return true;
        }
        return false;
    }

    private boolean maleNear() {
        for (BaseDinoEntity m : DinoSenses.mates(dino, SEARCH)) {
            if (m.isMale() && m.growth() >= 0.8F && !brooding(m)) return true;
        }
        return false;
    }

    private boolean coldYoung() {
        if (dino.hunger() > 70.0F || !harsh(dino)) return false;
        for (DinoNestBlockEntity be : DinoNesting.around(dino.level(), dino.blockPosition(), 24, true)) {
            if (be.count() > 0 && be.warm()) return false; // they go to the one on the eggs
        }
        boolean young = false;
        for (BaseDinoEntity m : DinoSenses.mates(dino, 16.0D)) {
            if (brooding(m)) return false;
            young |= m.growth() < YOUNG;
        }
        step = Step.COVER;
        return young;
    }

    private static boolean soil(BlockState s) {
        return s.is(BlockTags.DIRT) || s.is(BlockTags.SAND) || s.is(BlockTags.TERRACOTTA) || s.is(net.minecraft.world.level.block.Blocks.GRAVEL);
    }

    /** Level bare earth not far from where it stands. */
    @Nullable
    private BlockPos site() {
        for (int i = 0; i < 40; i++) {
            double angle = dino.getRandom().nextDouble() * Math.PI * 2.0D, r = 2.0D + dino.getRandom().nextDouble() * 9.0D;
            BlockPos at = dino.blockPosition().offset(Mth.floor(Math.cos(angle) * r + 0.5D), 0, Mth.floor(Math.sin(angle) * r + 0.5D));
            for (int dy = 2; dy >= -3; dy--) {
                if (roomy(dino.level(), at.above(dy))) return at.above(dy);
            }
        }
        return null;
    }

    /** Three by three blocks of soil for the ring, and air above for the one that sits there. */
    private static boolean roomy(Level level, BlockPos pos) {
        for (BlockPos p : BlockPos.betweenClosed(pos.offset(-2, 0, -2), pos.offset(2, 0, 2))) {
            BlockState here = level.getBlockState(p);
            boolean ring = Math.abs(p.getX() - pos.getX()) < 2 && Math.abs(p.getZ() - pos.getZ()) < 2;
            if (ring && (!here.isAir() && !(here.canBeReplaced() && here.getFluidState().isEmpty()) || !soil(level.getBlockState(p.below())))) return false;
            for (int y = 0; y < 3; y++) {
                if (!level.getBlockState(p.above(y)).getCollisionShape(level, p.above(y)).isEmpty()) return false;
            }
        }
        return true;
    }

    @Override
    public boolean canContinueToUse() {
        if (done || !free() || !awake()) return false;
        return switch (step) {
            case BUILD -> ticks < 900;
            case LAY -> ticks < 1200 && nestEntity() != null;
            case SIT -> {
                DinoNestBlockEntity be = nestEntity();
                yield be != null && be.count() > 0 && !be.called(dino) && dino.hunger() < 78.0F && dino.thirst() < 80.0F && (work > 0 || ticks < 500);
            }
            case ASIDE -> ticks < 120 && dino.distanceToSqr(middle) < 36.0D;
            case COVER -> harsh(dino) && dino.hunger() < 85.0F;
            case SHELTER -> parent != null && parent.isAlive() && brooding(parent) && parent.distanceToSqr(dino) < 1024.0D && !dino.starving();
        };
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        ticks = walked = work = bothered = 0;
        done = false;
        yaw = dino.getYRot();
        middle = nest != null ? Vec3.atBottomCenterOf(nest) : dino.position();
    }

    @Override
    public void stop() {
        DinoNestBlockEntity be = nestEntity();
        boolean called = be != null && be.called(dino);
        if (be != null && step != Step.ASIDE) be.release(dino);
        if (brooding(dino)) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        if (step == Step.SHELTER) {
            dino.sheltered = false;
            dino.setDinoSleeping(false);
        }
        readyAt = dino.tickCount + (called ? 160 : step == Step.SHELTER ? 20 : 60);
        if (called) stepAside(); // makes room for the one with the eggs
    }

    private void stepAside() {
        Vec3 out = dino.position().subtract(middle).multiply(1.0D, 0.0D, 1.0D);
        if (out.lengthSqr() < 1.0D) out = ahead(dino.getYRot());
        Vec3 to = middle.add(out.normalize().yRot((dino.getRandom().nextFloat() - 0.5F) * 1.2F).scale(9.0D));
        dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 1.5D);
    }

    @Override
    public void tick() {
        ticks++;
        switch (step) {
            case BUILD -> build();
            case LAY -> lay();
            case SIT -> sit();
            case COVER -> {
                dino.getNavigation().stop();
                dino.setDinoAction(DinoAnimations.ACT_BROOD);
                if (ticks % 40 != 0) return;
                var near = DinoSenses.mates(dino, 24.0D);
                if (near.stream().noneMatch(m -> m.growth() < YOUNG) || near.stream().anyMatch(m -> brooding(m) && m.getId() < dino.getId())) done = true;
            }
            case SHELTER -> shelter();
            case ASIDE -> {
                if (ticks % 40 == 1) stepAside();
            }
        }
    }

    private static Vec3 ahead(float yaw) {
        return Vec3.directionFromRotation(0.0F, yaw);
    }

    /** Walks to the middle of the ring and settles so that the trunk, not the feet, is over it. */
    private boolean settled() {
        Vec3 to = middle.subtract(ahead(yaw).scale(AHEAD * dino.getScale()));
        if (!creep(to, 1.6D)) return false;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 4.0F));
        dino.yBodyRot = dino.getYRot();
        dino.setYHeadRot(dino.getYRot());
        return to.subtract(dino.position()).horizontalDistanceSqr() < 0.04D;
    }

    /** By path until it is near, then in small steps to the very spot. */
    private boolean creep(Vec3 to, double near) {
        Vec3 way = to.subtract(dino.position());
        double d = way.horizontalDistance();
        if (d > near && work == 0) {
            if (++walked > 400) done = true;
            if (walked % 10 == 1 && (!dino.getNavigation().moveTo(to.x, to.y, to.z, 0, DinoSpecies.STROLL_MULT * 1.5D) || dino.getNavigation().isDone())) {
                dino.getMoveControl().setWantedPosition(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 1.5D);
            }
            yaw = dino.getYRot(); // it sits down the way it came
            return false;
        }
        dino.getNavigation().stop();
        if (d > 0.05D) {
            double pace = Math.min(0.06D, d * 0.3D) / d;
            dino.setDeltaMovement(way.x * pace, dino.getDeltaMovement().y, way.z * pace);
        }
        return true;
    }

    private void build() {
        if (!settled() && work == 0) return;
        ServerLevel level = (ServerLevel) dino.level();
        if (work % RAKE_TICKS == 0) {
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.NEST);
            yaw += 120.0F; // rakes all round
        }
        work++;
        int beat = work % RAKE_TICKS;
        if (beat > 12 && beat < 54 && beat % 6 == 0) {
            BlockState ground = level.getBlockState(nest.below());
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), middle.x, middle.y + 0.15D, middle.z, 18, 0.9D, 0.1D, 0.9D, 0.05D);
            level.playSound(null, nest, ground.getSoundType().getHitSound(), SoundSource.NEUTRAL, 0.8F, 0.7F);
        }
        if (work < RAKE_TICKS * 3) return;
        if (!roomy(level, nest) || !griefing()) { // somebody built there meanwhile
            done = true;
            return;
        }
        for (BlockPos p : BlockPos.betweenClosed(nest.offset(-1, 0, -1), nest.offset(1, 0, 1))) {
            if (!level.getBlockState(p).isAir()) level.destroyBlock(p, false, dino);
        }
        level.setBlockAndUpdate(nest, NestRegistries.RING_NEST.get().defaultBlockState());
        level.playSound(null, nest, SoundEvents.ROOTED_DIRT_PLACE, SoundSource.NEUTRAL, 1.0F, 0.7F);
        dino.setPos(dino.getX(), Math.max(dino.getY(), nest.getY() + 0.13D), dino.getZ());
        step = Step.LAY;
        ticks = walked = work = 0;
    }

    /** Two eggs at a time, then she turns an eighth of a circle. */
    private void lay() {
        DinoNestBlockEntity be = nestEntity();
        if (be == null) return;
        if (!be.freeFor(dino)) { // somebody sits there: waits beside the nest until it gets up
            be.call(dino);
            if (dino.distanceToSqr(middle) > 49.0D) {
                if (ticks % 20 == 1) dino.getNavigation().moveTo(middle.x, middle.y, middle.z, DinoSpecies.STROLL_MULT * 1.3D);
            } else {
                dino.getNavigation().stop();
                dino.getLookControl().setLookAt(middle.x, middle.y + 1.0D, middle.z, 30.0F, 30.0F);
            }
            return;
        }
        be.keep(dino, 100);
        be.call(dino);
        if (!settled() && work == 0) return;
        dino.setDinoAction(DinoAnimations.ACT_BROOD);
        if (++work < 40 || work % 30 != 0) return;
        var clutch = dino.nesting().clutch;
        dino.nesting().nest = nest;
        for (int i = 0; i < 2 && !clutch.isEmpty(); i++) {
            if (!be.add(clutch.get(0))) {
                done = true;
                return;
            }
            clutch.remove(0);
        }
        be.brood();
        yaw += 45.0F;
        if (clutch.isEmpty()) done = true;
    }

    private void sit() {
        DinoNestBlockEntity be = nestEntity();
        if (be == null) return;
        be.keep(dino, 60);
        if (!settled() && work == 0) return;
        work++;
        dino.setDinoAction(DinoAnimations.ACT_BROOD);
        if (work % 20 == 0) {
            be.brood();
            dino.nesting().nest = nest;
            guard();
        }
    }

    /** First DinoWarnGoal shows the wings; who still stands there is driven off. */
    private void guard() {
        Player p = dino.level().getNearestPlayer(dino, dino.getBbWidth() * 0.5D + 4.0D);
        boolean bothers = p != null && p.isAlive() && !p.isSpectator() && !p.isCreative() && !p.isShiftKeyDown() && !dino.hasCustomName()
                && !dino.isFood(p.getMainHandItem()) && !dino.isFood(p.getOffhandItem()) && dino.getSensing().hasLineOfSight(p);
        bothered = bothers ? bothered + 1 : 0;
        if (bothered < 3) return;
        dino.callSound();
        dino.setTarget(p);
    }

    private void shelter() {
        if (parent == null) return;
        int place = 0;
        for (BaseDinoEntity m : DinoSenses.mates(dino, 8.0D)) {
            if (m.growth() < YOUNG && m.sheltered && m.getId() < dino.getId()) place++;
        }
        double[] at = WARM[place % WARM.length];
        double size = parent.getScale();
        Vec3 fwd = ahead(parent.yBodyRot), side = new Vec3(fwd.z, 0.0D, -fwd.x);
        Vec3 to = parent.position().add(fwd.scale(at[1] * size)).add(side.scale(at[0] * size));
        Vec3 way = to.subtract(dino.position());
        boolean there = way.horizontalDistance() < 0.3D;
        dino.sheltered = way.horizontalDistance() < 3.5D;
        if (!there) {
            if (dino.isDinoSleeping()) dino.setDinoSleeping(false);
            if (!dino.sheltered) {
                if (ticks % 10 == 1) dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 2.0D);
                return;
            }
            dino.getNavigation().stop();
            dino.getMoveControl().setWantedPosition(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 1.5D);
            return;
        }
        // the head looks out between the feathers
        dino.getNavigation().stop();
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), parent.yBodyRot + (at[0] > 0 ? -50.0F : 50.0F), 8.0F));
        dino.yBodyRot = dino.getYRot();
        dino.setYHeadRot(dino.getYRot());
        if (ticks % 20 == 0 && !dino.isDinoSleeping()) dino.setDinoSleeping(true);
    }
}
