package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.pathfinder.PathType;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Hunted, it runs on its long legs to the nearest thorny thicket (three berry bushes or more side by side), slips in and presses itself to the ground with its
 * armoured back to the enemy. Hunters up to 1.5 t prick themselves and give up; a heavier one tramples bush after bush until it has to run again. That the
 * long legs of Minmi took it quickly under cover is an idea from its describer; the thorns are a guess after small forest wallabies and the like.
 */
public class DinoThicketGoal extends Goal {
    private static final int RANGE = 20;
    /** Quiet for so long, and it comes out. */
    private static final int CALM = 120;

    private final BaseDinoEntity dino;
    @Nullable
    private LivingEntity enemy;
    private Vec3 danger = Vec3.ZERO;
    @Nullable
    private BlockPos spot;
    private int ticks;
    private int calm;
    private int notBefore;
    private boolean in;

    public DinoThicketGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean able() {
        return !dino.isInWater() && !dino.isPassenger() && !dino.isHeld() && !dino.isLeashed();
    }

    /** Whoever is after it: a hunter that has picked it or one of its kind, or the one who hurt it a moment ago. */
    @Nullable
    private LivingEntity pursuer() {
        LivingEntity best = null;
        for (BaseDinoEntity o : DinoSenses.predators(dino, 24.0D)) {
            if (o.getTarget() == null || o.getTarget() != dino && o.getTarget().getType() != dino.getType()) continue;
            if (o.getTarget() != dino && (o.sneaks() || !dino.getSensing().hasLineOfSight(o))) continue;
            if (best == null || dino.distanceToSqr(o) < dino.distanceToSqr(best)) best = o;
        }
        LivingEntity by = dino.getLastHurtByMob();
        if (best == null && by != null && by.isAlive() && dino.tickCount - dino.getLastHurtByMobTimestamp() < 200 && dino.distanceToSqr(by) < 576.0D) best = by;
        return best;
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < notBefore || !able()) return false;
        boolean alarmed = dino.alarmTicks() > 0 && dino.alarmFrom() != null;
        if (!alarmed && dino.getRandom().nextInt(reducedTickDelay(8)) != 0) return false;
        enemy = pursuer();
        if (enemy == null && !alarmed) return false;
        danger = enemy != null ? enemy.position() : dino.alarmFrom();
        spot = thicket();
        if (spot == null) notBefore = dino.tickCount + 40;
        return spot != null;
    }

    /** The nearest one that it reaches before its enemy does. */
    @Nullable
    private BlockPos thicket() {
        BlockPos edge = DinoSenses.findBlock(dino, RANGE, 3, 3, (pos, state) -> {
            if (!state.is(Blocks.SWEET_BERRY_BUSH) || DinoOrchard.thorns(dino.level(), pos) < DinoOrchard.THICK) return false;
            double mine = Math.sqrt(pos.distToCenterSqr(dino.position())), his = Math.sqrt(pos.distToCenterSqr(danger));
            if (mine > 2.0D && mine > his) return false;
            for (BaseDinoEntity m : DinoSenses.mates(dino, RANGE)) if (m != dino && m.inThicket() && m.distanceToSqr(Vec3.atBottomCenterOf(pos)) < 1.6D) return false; // taken
            return true;
        });
        BlockPos best = edge;
        if (edge != null) for (BlockPos p : BlockPos.betweenClosed(edge.offset(-2, 0, -2), edge.offset(2, 0, 2))) { // further in, where it is thickest
            if (dino.level().getBlockState(p).is(Blocks.SWEET_BERRY_BUSH) && DinoOrchard.thorns(dino.level(), p) > DinoOrchard.thorns(dino.level(), best)) best = p.immutable();
        }
        return best;
    }

    @Override
    public void start() {
        ticks = 0;
        calm = 0;
        in = false;
        dino.setDinoSleeping(false);
        dino.setEatingFrom(null);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setPathfindingMalus(PathType.DAMAGE_OTHER, 0.0F);
        dino.setPathfindingMalus(PathType.DANGER_OTHER, 0.0F);
    }

    @Override
    public boolean canContinueToUse() {
        return spot != null && able() && (in ? calm < CALM : ticks < 200);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        ticks++;
        if (spot == null || !(dino.level() instanceof ServerLevel level)) return;
        if (ticks % 5 == 0 || enemy != null && !enemy.isAlive()) enemy = pursuer();
        if (enemy != null) danger = enemy.position();
        if (!in) {
            double left = dino.position().distanceToSqr(Vec3.atBottomCenterOf(spot));
            if (left > 0.5D && !(left < 3.0D && ticks > 5 && dino.getNavigation().isDone())) {
                if (ticks % 10 == 1) dino.getNavigation().moveTo(spot.getX() + 0.5D, spot.getY(), spot.getZ() + 0.5D, DinoSpecies.RUN_MULT);
                if (ticks > 30 && dino.getNavigation().isDone()) leave(100);
                return;
            }
            in = true;
            dino.playSound(SoundEvents.SWEET_BERRY_BUSH_BREAK, 1.0F, 0.8F);
        }
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_THICKET);
        float away = (float) (Mth.atan2(dino.getZ() - danger.z, dino.getX() - danger.x) * Mth.RAD_TO_DEG) - 90.0F;
        float yaw = Mth.approachDegrees(dino.getYRot(), away, 6.0F);
        dino.setYRot(yaw);
        dino.setYHeadRot(yaw);
        calm = enemy == null || dino.distanceToSqr(enemy) > 256.0D ? calm + 1 : 0;
        if (ticks % 10 == 0 && DinoOrchard.thorns(level, spot) < DinoOrchard.THICK) { // no cover left
            dino.alarm(danger, 100);
            leave(60);
            return;
        }
        if (enemy instanceof BaseDinoEntity hunter) held(level, hunter);
    }

    private void held(ServerLevel level, BaseDinoEntity hunter) {
        double near = hunter.getBbWidth() * 0.5D + dino.getBbWidth() * 0.5D + 1.6D;
        if (dino.distanceToSqr(hunter) > near * near) return;
        if (hunter.bodyMass() <= DinoOrchard.THORNS_STOP) {
            hunter.hurt(level.damageSources().sweetBerryBush(), 2.0F);
            dino.orchard().sting(hunter);
            hunter.setTarget(null);
            hunter.expel(dino.position(), 240);
            dino.playSound(SoundEvents.PLAYER_HURT_SWEET_BERRY_BUSH, 1.0F, 0.7F);
        } else if (ticks % 12 == 0 && level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) {
            BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
            for (int i = 0; i < 9; i++) if (level.getBlockState(p.set(spot.getX() + i % 3 - 1, spot.getY(), spot.getZ() + i / 3 - 1)).is(Blocks.SWEET_BERRY_BUSH)) {
                level.destroyBlock(p, false);
                return;
            }
        }
    }

    private void leave(int ticks) {
        notBefore = dino.tickCount + ticks;
        spot = null;
    }

    @Override
    public void stop() {
        spot = null;
        enemy = null;
        in = false;
        if (dino.dinoAction() == DinoAnimations.ACT_THICKET) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setPathfindingMalus(PathType.DAMAGE_OTHER, PathType.DAMAGE_OTHER.getMalus());
        dino.setPathfindingMalus(PathType.DANGER_OTHER, PathType.DANGER_OTHER.getMalus());
    }
}
