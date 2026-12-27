package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.track.MireBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Lets the mud do the hunting (Monolophosaurus, NewDinos.mires): it hears what struggles in a pit (MireBlock), walks up to the edge and hauls it
 * out (DinoWrest); when it is getting hungry it waits beside a pit without moving ("watch" clip). Its own young it pulls out as well, unhurt.
 * That it lived like this is a guess: it comes from the same rocks as the pits full of small dinosaurs, but was not found in one.
 */
public class DinoMireGoal extends Goal {
    /** How far it hears the struggle, and how far it goes to a pit to wait, in blocks. */
    private static final double HEARS = 28.0D;
    private static final int PIT = 18;
    private static final int WALK = 500;
    private static final int PATIENCE = 1800;

    private enum Phase { WALK, WATCH, GO, WREST }

    private final BaseDinoEntity dino;
    private Phase phase = Phase.WALK;
    @Nullable
    private BlockPos pit;
    @Nullable
    private LivingEntity stuck;
    private int ticks;
    private int nextLook;
    private int nextPit;
    private boolean over;

    public DinoMireGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.growth() >= 0.6F && dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld()
                && !dino.isPassenger() && !dino.isLeashed() && !dino.isInWater();
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < nextLook || !calm() || !dino.wrest().ready()) return false;
        nextLook = dino.tickCount + 20;
        stuck = victim();
        if (stuck != null) return true;
        if (dino.hunger() < 35.0F || dino.tickCount < nextPit) return false;
        nextPit = dino.tickCount + 200;
        pit = nearest();
        return pit != null;
    }

    /** The nearest one that is stuck: young of its own kind first, others when it could eat. */
    @Nullable
    private LivingEntity victim() {
        LivingEntity best = null;
        double least = Double.MAX_VALUE;
        for (LivingEntity e : dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(HEARS, 8.0D, HEARS), MireBlock::holds)) {
            if (e == dino || !e.isAlive() || e instanceof Player p && (p.isCreative() || p.isSpectator())) continue;
            boolean young = DinoWrest.young(dino, e);
            if (!young && (dino.hunger() < 20.0F || e.hasCustomName() && !(e instanceof Player))) continue;
            double d = dino.distanceToSqr(e) * (young ? 0.1D : 1.0D);
            if (d < least) {
                least = d;
                best = e;
            }
        }
        return best;
    }

    @Nullable
    private BlockPos nearest() {
        BlockPos o = dino.blockPosition(), best = null;
        for (BlockPos p : BlockPos.betweenClosed(o.offset(-PIT, -4, -PIT), o.offset(PIT, 2, PIT))) {
            if (dino.level().getBlockState(p).getBlock() instanceof MireBlock && dino.level().getBlockState(p.above()).isAir() && (best == null || p.distSqr(o) < best.distSqr(o))) best = p.immutable();
        }
        return best;
    }

    @Override
    public void start() {
        over = false;
        enter(stuck != null ? Phase.GO : Phase.WALK);
    }

    private void enter(Phase next) {
        phase = next;
        ticks = 0;
        if (next != Phase.WREST) dino.setDinoAction(next == Phase.WATCH ? DinoAnimations.ACT_WATCH : DinoAnimations.ACT_NONE);
    }

    @Override
    public boolean canContinueToUse() {
        return !over && (phase == Phase.WREST ? dino.wrest().active() : calm() && dino.hurtTime == 0);
    }

    @Override
    public boolean isInterruptable() {
        return phase != Phase.WREST;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        ticks++;
        if (phase == Phase.WREST) return;
        if (phase == Phase.GO) {
            if (stuck == null || !stuck.isAlive() || !MireBlock.holds(stuck) || ticks > WALK) over = true;
            else if (at(stuck.position(), dino.wrest().reach(), 1.6D)) {
                if (dino.wrest().begin(stuck)) enter(Phase.WREST);
                else dino.setDinoAction(DinoAnimations.ACT_WATCH); // still sinking
            }
            return;
        }
        if (ticks % 10 == 0 && (stuck = victim()) != null) {
            enter(Phase.GO);
            return;
        }
        if (pit == null || ticks % 20 == 0 && !(dino.level().getBlockState(pit).getBlock() instanceof MireBlock)) {
            over = true;
            return;
        }
        if (phase == Phase.WALK) {
            if (ticks > WALK) over = true;
            else if (at(Vec3.atBottomCenterOf(pit.above()), dino.wrest().reach() * 1.1D, 1.0D)) enter(Phase.WATCH);
        } else {
            still();
            if (ticks % 160 == 80) dino.playSound(SoundEvents.SNIFFER_SNIFFING, 0.5F, 0.8F);
            Player near = dino.level().getNearestPlayer(dino, 6.0D);
            if (ticks > PATIENCE || near != null && !near.isSpectator() && near.isSprinting()) over = true;
        }
    }

    /** Walks until its feet are that far from the spot, then turns to it; true when both fit. */
    private boolean at(Vec3 spot, double blocks, double pace) {
        Vec3 away = dino.position().subtract(spot).multiply(1.0D, 0.0D, 1.0D);
        double d = away.length();
        if (d > blocks + 2.0D) {
            if (ticks % 10 == 1) {
                Vec3 to = spot.add(away.scale(blocks / d));
                if (!dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * pace)) dino.getNavigation().moveTo(spot.x, spot.y + 1.0D, spot.z, DinoSpecies.STROLL_MULT * pace);
            }
            return false;
        }
        dino.getNavigation().stop();
        if (Math.abs(d - blocks) > 0.5D && dino.dinoAction() == DinoAnimations.ACT_WATCH) dino.setDinoAction(DinoAnimations.ACT_NONE);
        float yaw = (float) (Mth.atan2(-away.z, -away.x) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 7.0F));
        still();
        if (Math.abs(d - blocks) > 0.3D) {
            dino.getMoveControl().strafe(d > blocks ? 0.6F : -0.6F, 0.0F);
            return false;
        }
        return Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) < 8.0F;
    }

    private void still() {
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_WATCH) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        nextLook = dino.tickCount + 40;
        nextPit = dino.tickCount + 1200;
        stuck = null;
        pit = null;
    }
}
