package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.toy.HangingLogBlock;
import com.ingen.ingengenes.toy.ScratchingLogBlock;
import com.ingen.ingengenes.toy.ToyBallEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

/**
 * 2.0.23: play and enrichment. A bored dinosaur (boredom grows over time, twice as fast in hatchlings) finds
 * something to do:
 * <ul>
 *   <li>Toy Ball: noses and kicks it around and runs after it (predators creep up and pounce first);</li>
 *   <li>Hanging Log: butts it and watches it swing;</li>
 *   <li>Scratching Log: rubs and scratches its flank against it;</li>
 *   <li>mud (vanilla block): a mud bath on hot days, like elephants and rhinos;</li>
 *   <li>another bored animal of its species: chase-and-tag or a mock fight (no damage), swapping roles.</li>
 * </ul>
 */
public class DinoPlayGoal extends Goal {
    private enum Mode { BALL, HANGING_LOG, SCRATCH, MUD, CHASE }

    private final BaseDinoEntity dino;
    @Nullable
    private Mode mode;
    @Nullable
    private ToyBallEntity ball;
    @Nullable
    private BlockPos spot;
    private int ticks;
    private int actions;
    private int cooldown;
    private int repath;

    public DinoPlayGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean free() {
        return !dino.isDinoSleeping() && dino.getTarget() == null && dino.alarmTicks() <= 0 && !dino.hungry()
                && dino.thirst() < 70.0F;
    }

    @Override
    public boolean canUse() {
        if (!free()) return false;
        // invited by a playmate
        if (dino.socialKind() == BaseDinoEntity.SOCIAL_PLAY && dino.socialPartner() != null) {
            mode = Mode.CHASE;
            return true;
        }
        if (dino.socialPartner() != null) return false;
        float bored = dino.growth() < 0.5F ? 25.0F : 45.0F;
        if (dino.boredom() < bored || dino.temperament().playfulness() < 10) return false;
        if (cooldown > 0) {
            cooldown--;
            return false;
        }
        if (dino.getRandom().nextInt(reducedTickDelay(100)) != 0) return false;
        cooldown = 5;
        return pick();
    }

    private boolean pick() {
        List<Mode> options = new ArrayList<>();
        List<ToyBallEntity> balls = dino.level().getEntitiesOfClass(ToyBallEntity.class, dino.getBoundingBox().inflate(16.0D, 4.0D, 16.0D));
        ball = balls.isEmpty() ? null : balls.get(dino.getRandom().nextInt(balls.size()));
        if (ball != null) options.add(Mode.BALL);
        int head = (int) Math.ceil(dino.getBbHeight()) + 1;
        BlockPos hanging = DinoSenses.findBlock(dino, 10, 1, head, (p, s) -> s.getBlock() instanceof HangingLogBlock);
        BlockPos scratch = DinoSenses.findBlock(dino, 10, 2, 2, (p, s) -> s.getBlock() instanceof ScratchingLogBlock);
        BlockPos mud = null;
        if (dino.getBbHeight() >= 1.0F && (DinoTemperament.midday(dino.level())
                || dino.level().getBiome(dino.blockPosition()).value().getBaseTemperature() >= 1.0F)) {
            mud = DinoSenses.findBlock(dino, 12, 2, 1, (p, s) -> s.is(Blocks.MUD) && dino.level().getBlockState(p.above()).isAir());
        }
        if (hanging != null) options.add(Mode.HANGING_LOG);
        if (scratch != null) options.add(Mode.SCRATCH);
        if (mud != null) options.add(Mode.MUD);
        BaseDinoEntity mate = findPlaymate();
        if (mate != null) options.add(Mode.CHASE);
        if (options.isEmpty()) return false;
        mode = options.get(dino.getRandom().nextInt(options.size()));
        switch (mode) {
            case HANGING_LOG -> spot = hanging;
            case SCRATCH -> spot = scratch;
            case MUD -> spot = mud;
            case CHASE -> {
                dino.setSocial(mate, BaseDinoEntity.SOCIAL_PLAY, true);
                mate.setSocial(dino, BaseDinoEntity.SOCIAL_PLAY, false);
            }
            default -> { }
        }
        return true;
    }

    @Nullable
    private BaseDinoEntity findPlaymate() {
        boolean young = dino.growth() < 0.5F;
        if (!young && dino.temperament().playfulness() < 45) return null;
        for (BaseDinoEntity m : DinoSenses.mates(dino, 12.0D)) {
            if (m.socialPartner() == null && !m.isDinoSleeping() && m.getTarget() == null && (m.growth() < 0.5F) == young
                    && m.boredom() >= 20.0F) {
                return m;
            }
        }
        return null;
    }

    @Override
    public void start() {
        ticks = 0;
        actions = 0;
        repath = 0;
    }

    @Override
    public boolean canContinueToUse() {
        if (mode == null || !free() || ticks > 500) return false;
        return switch (mode) {
            case BALL -> ball != null && ball.isAlive() && actions < 5 && dino.distanceToSqr(ball) < 576.0D;
            case HANGING_LOG -> spot != null && dino.level().getBlockState(spot).getBlock() instanceof HangingLogBlock && actions < 4;
            case SCRATCH -> spot != null && dino.level().getBlockState(spot).getBlock() instanceof ScratchingLogBlock && actions < 140;
            case MUD -> spot != null && actions < 240;
            case CHASE -> {
                BaseDinoEntity p = dino.socialPartner();
                yield p != null && p.isAlive() && p.socialPartner() == dino && ticks < 360;
            }
        };
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (mode == null) return;
        ticks++;
        switch (mode) {
            case BALL -> tickBall();
            case HANGING_LOG -> tickHangingLog();
            case SCRATCH -> tickScratch();
            case MUD -> tickMud();
            case CHASE -> tickChase();
        }
    }

    private boolean moveNear(Vec3 target, double extra, double speed) {
        double r = dino.getBbWidth() * 0.5D + 1.0D + extra;
        double dx = target.x - dino.getX(), dz = target.z - dino.getZ();
        if (dx * dx + dz * dz <= r * r) {
            dino.getNavigation().stop();
            return true;
        }
        if (--repath <= 0) {
            repath = 10;
            dino.getNavigation().moveTo(target.x, target.y, target.z, speed);
        }
        return false;
    }

    private void tickBall() {
        if (ball == null) return;
        dino.getLookControl().setLookAt(ball, 30.0F, 30.0F);
        boolean predator = dino.temperament().hunts();
        double dist = dino.distanceToSqr(ball);
        if (predator && dist > 25.0D && actions == 0) {
            dino.setDinoAction(DinoAnimations.ACT_STALK); // creep up on the ball like on prey
            moveNear(ball.position(), 0.0D, DinoSpecies.STROLL_MULT * 0.8D);
            return;
        }
        if (dino.dinoAction() == DinoAnimations.ACT_STALK) dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (moveNear(ball.position(), 0.0D, DinoSpecies.STROLL_MULT * 2.2D) && ticks % 10 == 0) {
            Vec3 dir = ball.position().subtract(dino.position()).add((dino.getRandom().nextDouble() - 0.5D) * 0.8D, 0.0D,
                    (dino.getRandom().nextDouble() - 0.5D) * 0.8D);
            double strength = Math.min(1.4D, 0.35D + dino.getBbHeight() * 0.15D);
            ball.kick(dir, strength);
            dino.triggerAnim(DinoAnimations.ACTION, dino.temperament().headButter(dino.speciesId())
                    ? DinoAnimations.HEADBUTT : DinoAnimations.PLAY);
            dino.amuse(10.0F);
            actions++;
        }
    }

    private void tickHangingLog() {
        if (spot == null) return;
        Vec3 at = Vec3.atCenterOf(spot);
        dino.getLookControl().setLookAt(at.x, at.y, at.z);
        if (moveNear(new Vec3(at.x, dino.getY(), at.z), 0.4D, DinoSpecies.STROLL_MULT * 1.5D) && ticks % 30 == 0) {
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.HEADBUTT);
            HangingLogBlock.hit(dino.level(), spot, at.subtract(dino.position()), 0.8F + dino.getBbHeight() * 0.3F);
            dino.amuse(12.0F);
            actions++;
        }
    }

    private void tickScratch() {
        if (spot == null) return;
        Vec3 at = Vec3.atCenterOf(spot);
        if (!moveNear(new Vec3(at.x, dino.getY(), at.z), 0.3D, DinoSpecies.STROLL_MULT * 1.5D)) return;
        dino.getLookControl().setLookAt(at.x, at.y, at.z);
        dino.setDinoAction(DinoAnimations.ACT_RUB);
        actions++;
        if (actions % 20 == 0) {
            dino.amuse(6.0F);
            BlockState state = dino.level().getBlockState(spot);
            dino.playSound(SoundEvents.WOOD_HIT, 0.4F, 0.7F);
            if (dino.level() instanceof ServerLevel server) {
                server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), at.x, at.y + 0.3D, at.z, 6,
                        0.4D, 0.2D, 0.4D, 0.05D);
            }
        }
    }

    private void tickMud() {
        if (spot == null) return;
        Vec3 at = Vec3.atBottomCenterOf(spot.above());
        if (!moveNear(at, -0.6D, DinoSpecies.STROLL_MULT * 1.3D) && ticks < 200) return;
        dino.setDinoAction(actions < 60 ? DinoAnimations.ACT_RUB : DinoAnimations.ACT_REST);
        actions++;
        if (actions % 30 == 0) {
            dino.amuse(5.0F);
            dino.playSound(SoundEvents.MUD_STEP, 0.6F, 0.8F);
            if (dino.level() instanceof ServerLevel server) {
                server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.MUD.defaultBlockState()),
                        dino.getX(), dino.getY() + 0.3D, dino.getZ(), 10, dino.getBbWidth() * 0.4D, 0.2D, dino.getBbWidth() * 0.4D, 0.1D);
            }
        }
    }

    private void tickChase() {
        BaseDinoEntity partner = dino.socialPartner();
        if (partner == null) return;
        dino.getLookControl().setLookAt(partner, 30.0F, 30.0F);
        double touch = (dino.getBbWidth() + partner.getBbWidth()) * 0.5D + 0.8D;
        if (dino.socialChaser()) {
            if (--repath <= 0) {
                repath = 8;
                dino.getNavigation().moveTo(partner, DinoSpecies.RUN_MULT * 0.75D);
            }
            if (dino.distanceToSqr(partner) < touch * touch) {
                // tag! mock bite / bump, then the roles swap
                dino.triggerAnim(DinoAnimations.ACTION, dino.temperament().headButter(dino.speciesId())
                        ? DinoAnimations.HEADBUTT : DinoAnimations.PLAY);
                partner.triggerAnim(DinoAnimations.ACTION, DinoAnimations.PLAY);
                dino.amuse(15.0F);
                partner.amuse(15.0F);
                dino.setSocial(partner, BaseDinoEntity.SOCIAL_PLAY, false);
                partner.setSocial(dino, BaseDinoEntity.SOCIAL_PLAY, true);
                repath = 20; // give the new runner a head start
            }
        } else if (--repath <= 0 || dino.getNavigation().isDone()) {
            repath = 15;
            Vec3 away = DefaultRandomPos.getPosAway(dino, 8, 4, partner.position());
            if (away != null) dino.getNavigation().moveTo(away.x, away.y, away.z, DinoSpecies.RUN_MULT * 0.75D);
        }
    }

    @Override
    public void stop() {
        if (mode == Mode.CHASE) {
            BaseDinoEntity partner = dino.socialPartner();
            if (partner != null && partner.socialPartner() == dino) partner.clearSocial();
            dino.clearSocial();
        }
        if (dino.dinoAction() == DinoAnimations.ACT_RUB || dino.dinoAction() == DinoAnimations.ACT_REST
                || dino.dinoAction() == DinoAnimations.ACT_STALK) {
            dino.setDinoAction(DinoAnimations.ACT_NONE);
        }
        mode = null;
        ball = null;
        spot = null;
        cooldown = 20;
    }
}
