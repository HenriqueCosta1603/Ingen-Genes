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
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.monster.Endermite;
import net.minecraft.world.entity.monster.Silverfish;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;
import org.jetbrains.annotations.Nullable;

import java.util.Comparator;
import java.util.EnumSet;

/**
 * Hunts insects by startling them (Caudipteryx, NewDinos.flushes): walks up to a tuft of grass, snaps wings and tail fan open and shut
 * (the "flush" animation), and whatever sits in the grass leaps. Then it runs after the insect, from hop to hop, and snaps it up.
 * The larger the feathers, the more often one leaps, so the young with their short ones mostly get theirs from the grown ones.
 * Silverfish and endermites that run about are caught the same way, without the show.
 * After Park et al. 2024, who scared grasshoppers with a robot of this animal; that it really hunted so is their hypothesis.
 */
public class DinoFlushGoal extends Goal {
    private static final int RANGE = 12;
    private static final int WALK = 300;
    /** Length of the clip in ticks and the ticks at which wings and tail are open. */
    private static final int LENGTH = 48;
    private static final int OPEN_ONE = DinoAnimations.BLEND + 8;
    private static final int OPEN_TWO = DinoAnimations.BLEND + 32;
    private static final int ROUNDS = 3;
    private static final int CHASE = 160;
    /** Where the tuft is and where the beak shuts, in blocks from the middle of a grown one. */
    private static final double TUFT = 1.0D;
    private static final double BEAK = 0.48D;
    private static final int HOPS = 5;
    private static final float INSECT = 9.0F;
    private static final DustParticleOptions GREEN = new DustParticleOptions(new Vector3f(0.42F, 0.62F, 0.16F), 0.7F);
    private static final DustParticleOptions BROWN = new DustParticleOptions(new Vector3f(0.45F, 0.33F, 0.16F), 0.5F);

    private enum Step { WALK, FLUSH, CHASE, SNAP, DONE }

    private final BaseDinoEntity dino;
    private Step step = Step.DONE;
    @Nullable
    private BlockPos tuft;
    /** The insect in the air or in the grass: there is no creature for it, only what one sees of it. */
    @Nullable
    private Vec3 insect;
    private Vec3 leap = Vec3.ZERO;
    private int sits;
    private int hops;
    @Nullable
    private LivingEntity vermin;
    private int ticks;
    private int readyAt;

    public DinoFlushGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld()
                && !dino.isPassenger() && !dino.isLeashed() && !dino.isInLove() && dino.hurtTime == 0 && !dino.isInWater();
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < readyAt || dino.growth() < 0.2F || !calm() || dino.getRandom().nextInt(reducedTickDelay(20)) != 0) return false;
        if (dino.hunger() < 25.0F && hungryYoung() == null) return false;
        vermin = dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(10.0D, 2.0D, 10.0D),
                        e -> (e instanceof Silverfish || e instanceof Endermite) && e.isAlive() && e.onGround() && !e.hasCustomName() && dino.getSensing().hasLineOfSight(e)).stream()
                .min(Comparator.comparingDouble(dino::distanceToSqr)).orElse(null);
        return vermin != null || findTuft(null);
    }

    private static boolean grass(BlockState s) {
        return s.is(Blocks.SHORT_GRASS) || s.is(Blocks.TALL_GRASS) || s.is(Blocks.FERN) || s.is(Blocks.LARGE_FERN) || s.is(Blocks.DEAD_BUSH);
    }

    /** One of the nearer tufts of grass, but not the last one. */
    private boolean findTuft(@Nullable BlockPos last) {
        BlockPos best = null;
        double nearest = Double.MAX_VALUE;
        BlockPos home = dino.blockPosition();
        for (BlockPos p : BlockPos.betweenClosed(home.offset(-RANGE, -2, -RANGE), home.offset(RANGE, 2, RANGE))) {
            if (!grass(dino.level().getBlockState(p)) || !dino.level().getBlockState(p.below()).isFaceSturdy(dino.level(), p.below(), Direction.UP)) continue;
            if (last != null && p.distSqr(last) < 6.0D) continue;
            double d = p.distSqr(home) * (0.5D + dino.getRandom().nextDouble());
            if (d < nearest) {
                nearest = d;
                best = p.immutable();
            }
        }
        tuft = best;
        return best != null;
    }

    /** A young one of its kind close by that wants to be fed. */
    @Nullable
    private BaseDinoEntity hungryYoung() {
        if (dino.growth() < 0.9F) return null;
        return dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(12.0D, 4.0D, 12.0D),
                        o -> o != dino && o.getType() == dino.getType() && o.isAlive() && o.growth() < 0.6F && o.hunger() >= 30.0F && !o.isDinoSleeping()).stream()
                .max(Comparator.comparingDouble(BaseDinoEntity::hunger)).orElse(null);
    }

    @Override
    public void start() {
        insect = null;
        go(vermin != null ? Step.CHASE : Step.WALK);
    }

    private void go(Step next) {
        step = next;
        ticks = 0;
        dino.getNavigation().stop();
        dino.setAggressive(next == Step.CHASE); // the run cycle
        dino.setDinoAction(next == Step.FLUSH ? DinoAnimations.ACT_FLUSH : DinoAnimations.ACT_NONE);
    }

    @Override
    public boolean canContinueToUse() {
        return step != Step.DONE && calm();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private double size() {
        return dino.getAgeScale() * dino.getScale();
    }

    private float face(Vec3 at, float turn) {
        Vec3 to = at.subtract(dino.position());
        float yaw = (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, turn));
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        return Math.abs(Mth.degreesDifference(dino.getYRot(), yaw));
    }

    @Override
    public void tick() {
        ticks++;
        if (!(dino.level() instanceof ServerLevel server)) return;
        if (insect != null) hop(server);
        switch (step) {
            case WALK -> walk();
            case FLUSH -> flush(server);
            case CHASE -> chase();
            case SNAP -> snap(server);
            default -> { }
        }
    }

    private void walk() {
        if (tuft == null || ticks > WALK || !grass(dino.level().getBlockState(tuft))) {
            step = Step.DONE;
            return;
        }
        Vec3 at = Vec3.atBottomCenterOf(tuft);
        double off = at.subtract(dino.position()).horizontalDistance();
        if (off > TUFT * size() + 0.25D) {
            if (ticks % 20 == 1 && !dino.getNavigation().moveTo(at.x, at.y, at.z, DinoSpecies.STROLL_MULT)) step = Step.DONE;
            return;
        }
        dino.getNavigation().stop();
        if (face(at, 8.0F) < 6.0F) go(Step.FLUSH);
    }

    private void flush(ServerLevel server) {
        if (tuft == null) {
            step = Step.DONE;
            return;
        }
        dino.getNavigation().stop();
        face(Vec3.atBottomCenterOf(tuft), 8.0F);
        int t = (ticks - DinoAnimations.BLEND) % LENGTH + DinoAnimations.BLEND;
        if (ticks > DinoAnimations.BLEND && (t == OPEN_ONE || t == OPEN_TWO)) {
            dino.playSound(SoundEvents.PARROT_FLY, 0.6F, 1.3F);
            Vec3 at = Vec3.atBottomCenterOf(tuft);
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, server.getBlockState(tuft)), at.x, at.y + 0.3D, at.z, 5, 0.25D, 0.15D, 0.25D, 0.02D);
            if (dino.getRandom().nextFloat() < 0.10F + 0.35F * dino.growth()) {
                insect = at.add(0.0D, 0.3D, 0.0D);
                hops = 0;
                spring();
                server.playSound(null, insect.x, insect.y, insect.z, SoundEvents.GRASS_BREAK, dino.getSoundSource(), 0.4F, 1.7F);
                vermin = null;
                go(Step.CHASE);
                return;
            }
        }
        if (ticks >= LENGTH * ROUNDS) { // nothing sits here: on to the next tuft, or it gives up
            if (dino.getRandom().nextInt(3) != 0 && findTuft(tuft)) go(Step.WALK);
            else step = Step.DONE;
        }
    }

    /** The insect leaps, away from the hunter and a little to one side. */
    private void spring() {
        if (insect == null) return;
        Vec3 away = insect.subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        away = away.lengthSqr() < 0.01D ? Vec3.directionFromRotation(0.0F, dino.getYRot()) : away.normalize();
        float turn = (dino.getRandom().nextFloat() - 0.5F) * 1.8F;
        leap = away.yRot(turn).scale(0.17D + 0.08D * dino.getRandom().nextDouble()).add(0.0D, 0.26D + 0.08D * dino.getRandom().nextDouble(), 0.0D);
        sits = 0;
        hops++;
    }

    private void hop(ServerLevel server) {
        if (insect == null) return;
        if (sits > 0) {
            if (dino.tickCount % 3 == 0) server.sendParticles(GREEN, insect.x, insect.y + 0.05D, insect.z, 1, 0.02D, 0.0D, 0.02D, 0.0D);
            if (--sits == 0) spring();
            return;
        }
        Vec3 to = insect.add(leap);
        BlockPos p = BlockPos.containing(to);
        if (!server.getBlockState(p).getCollisionShape(server, p).isEmpty()) {
            if (leap.y <= 0.0D && server.getBlockState(p.above()).getCollisionShape(server, p.above()).isEmpty()) {
                insect = new Vec3(to.x, p.getY() + server.getBlockState(p).getCollisionShape(server, p).max(Direction.Axis.Y), to.z);
                sits = 8 + dino.getRandom().nextInt(14);
            } else {
                leap = new Vec3(-leap.x * 0.3D, Math.min(0.0D, leap.y), -leap.z * 0.3D); // against a wall
            }
            return;
        }
        insect = to;
        leap = leap.add(0.0D, -0.045D, 0.0D);
        server.sendParticles(GREEN, insect.x, insect.y, insect.z, 2, 0.02D, 0.02D, 0.02D, 0.0D);
        server.sendParticles(BROWN, insect.x, insect.y + 0.05D, insect.z, 1, 0.05D, 0.02D, 0.05D, 0.0D);
    }

    @Nullable
    private Vec3 prey() {
        return vermin != null ? vermin.isAlive() ? vermin.position() : null : insect;
    }

    private void chase() {
        Vec3 at = prey();
        if (at == null || ticks > CHASE || vermin == null && hops > HOPS || at.distanceToSqr(dino.position()) > 256.0D) { // it got away
            step = Step.DONE;
            return;
        }
        double off = at.subtract(dino.position()).horizontalDistance();
        if (off < BEAK * size() + 0.35D && Math.abs(at.y - dino.getY()) < 1.2D && face(at, 30.0F) < 25.0F) {
            go(Step.SNAP);
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
            return;
        }
        if (off > 1.5D && ticks % 5 == 1) dino.getNavigation().moveTo(at.x, at.y, at.z, DinoSpecies.RUN_MULT * 0.7D);
        else if (off <= 1.5D) {
            dino.getNavigation().stop();
            dino.getMoveControl().setWantedPosition(at.x, at.y, at.z, DinoSpecies.RUN_MULT * 0.45D);
        }
    }

    private void snap(ServerLevel server) {
        Vec3 at = prey();
        if (at != null && ticks <= NewDinos.get(dino.speciesId()).strikeTick) face(at, 30.0F);
        if (ticks == NewDinos.get(dino.speciesId()).strikeTick) {
            boolean near = at != null && at.subtract(dino.position()).horizontalDistance() < BEAK * size() + 0.6D && at.y - dino.getY() < 1.3D;
            if (near && dino.getRandom().nextFloat() < 0.8F) {
                if (vermin != null) vermin.discard();
                insect = null;
                vermin = null;
                eat(server);
            } else {
                dino.playSound(SoundEvents.PARROT_STEP, 0.4F, 1.6F);
                if (insect != null) spring();
            }
        }
        if (ticks < 14) return;
        if (prey() != null) go(Step.CHASE);
        else step = Step.DONE;
    }

    private void eat(ServerLevel server) {
        BaseDinoEntity young = hungryYoung();
        dino.playEatSound();
        if (young == null) {
            dino.feed(INSECT);
            return;
        }
        Vec3 from = dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(BEAK * size())).add(0.0D, 0.5D, 0.0D);
        Vec3 to = young.getEyePosition(); // tossed over to the young one
        for (int i = 0; i <= 10; i++) {
            Vec3 p = from.lerp(to, i / 10.0D).add(0.0D, Math.sin(Math.PI * i / 10.0D) * 0.5D, 0.0D);
            server.sendParticles(GREEN, p.x, p.y, p.z, 1, 0.0D, 0.0D, 0.0D, 0.0D);
        }
        young.feed(INSECT * 1.5F);
        young.playEatSound();
        dino.feed(INSECT * 0.3F);
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_FLUSH) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setAggressive(false);
        dino.getNavigation().stop();
        readyAt = dino.tickCount + (dino.hunger() >= 50.0F ? 100 : 300) + dino.getRandom().nextInt(200);
        insect = null;
        vermin = null;
        tuft = null;
        step = Step.DONE;
    }
}
