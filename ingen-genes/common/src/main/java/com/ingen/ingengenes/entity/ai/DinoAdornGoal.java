package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Horns full of plants (Nasutoceratops, NewDinos.adorns). A grown male with bare horns goes to a thicket, a flower bed or a low bush, rakes his horns
 * through it from side to side, tears them out upwards and shakes the load straight (the "thrash" animation), then shows himself to the herd; the
 * females nearby look at him. A male with clearly more on his horns wins a dispute without a fight (DinoLockGoal). Those who described the animal
 * took its bull-like horns for signals and weapons among its own kind. Moose, red deer and bulls carry off plants in this way; that it did so too is a guess.
 */
public class DinoAdornGoal extends Goal {
    private static final int CLIP = DinoAnimations.BLEND + 80;
    /** Rakes to one side, to the other, and back; then the tear upwards. */
    private static final int[] TEARS = {DinoAnimations.BLEND + 22, DinoAnimations.BLEND + 36, DinoAnimations.BLEND + 50, DinoAnimations.BLEND + 55};
    private static final int PARADE = 64; // one round of the "display" clip
    private static final int WALK = 400;
    private static final int RANGE = 10;
    private static final int ENOUGH = 3;

    private final BaseDinoEntity dino;
    @Nullable
    private BlockPos bush;
    @Nullable
    private Vec3 stand;
    private int walking;
    private int ticks;
    private int gained;
    private int readyAt;

    public DinoAdornGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isInWater()
                && !dino.isPassenger() && !dino.isLeashed() && !dino.isInLove() && dino.hurtTime == 0 && dino.socialPartner() == null;
    }

    private double reach() { return NewDinos.adornReach(dino.speciesId()) * dino.getAgeScale() * dino.getScale(); }

    /** Leaves that somebody placed stay where they are. */
    private boolean takes(BlockPos at) {
        BlockState s = dino.level().getBlockState(at);
        return DinoTrims.fits(s) && !(s.hasProperty(LeavesBlock.PERSISTENT) && s.getValue(LeavesBlock.PERSISTENT));
    }

    @Override
    public boolean canUse() {
        if (!dino.isMale() || dino.growth() < 0.8F || dino.trims().count() >= ENOUGH || dino.tickCount < readyAt || dino.hunger() > 80.0F || dino.thirst() > 80.0F
                || !dino.onGround() || !calm() || dino.getRandom().nextInt(reducedTickDelay(120)) != 0) return false;
        bush = null;
        double best = Double.MAX_VALUE;
        BlockPos feet = dino.blockPosition();
        for (BlockPos p0 : BlockPos.betweenClosed(feet.offset(-RANGE, -1, -RANGE), feet.offset(RANGE, 1, RANGE))) {
            if (!takes(p0)) continue;
            BlockPos at = p0.immutable();
            int thick = 0;
            for (BlockPos p : BlockPos.betweenClosed(at.offset(-1, 0, -1), at.offset(1, 0, 1))) if (takes(p)) thick++;
            double cost = Math.sqrt(at.distSqr(feet)) - 3.0D * Math.min(thick, 5) + 3.0D * dino.getRandom().nextDouble() - (dino.level().getBlockState(at).is(net.minecraft.tags.BlockTags.FLOWERS) ? 5.0D : 0.0D);
            if (cost >= best) continue;
            Vec3 spot = spot(at);
            if (spot == null) continue;
            best = cost;
            bush = at;
            stand = spot;
        }
        if (bush == null) readyAt = dino.tickCount + 200;
        return bush != null;
    }

    /** Where it has to stand so that the horns come down on the plant: on the near side, or a little round it. */
    @Nullable
    private Vec3 spot(BlockPos at) {
        Vec3 middle = Vec3.atBottomCenterOf(at), from = dino.position().subtract(middle).multiply(1.0D, 0.0D, 1.0D);
        from = from.lengthSqr() < 0.01D ? new Vec3(1.0D, 0.0D, 0.0D) : from.normalize();
        for (float turn : new float[]{0.0F, 0.8F, -0.8F, 1.6F, -1.6F}) {
            Vec3 p = DinoPairGoal.floor(dino, middle.add(from.yRot(turn).scale(reach())));
            if (p != null && Math.abs(p.y - at.getY()) <= 0.6D) return p;
        }
        return null;
    }

    @Override
    public void start() {
        walking = 0;
        ticks = 0;
        gained = 0;
    }

    @Override
    public boolean canContinueToUse() {
        return bush != null && calm() && walking < WALK && ticks < CLIP + (gained > 0 ? PARADE : 0);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (bush == null || stand == null) return;
        if (ticks == 0) {
            if (!takes(bush)) {
                walking = WALK; // eaten or picked in the meantime
                return;
            }
            walking++;
            Vec3 ahead = Vec3.atBottomCenterOf(bush).subtract(stand).multiply(1.0D, 0.0D, 1.0D).normalize();
            if (!DinoGroomGoal.settle(dino, stand, ahead, walking, DinoAnimations.ACT_THRASH)) return;
        }
        dino.getNavigation().stop();
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        ticks++;
        if (ticks > CLIP) {
            parade();
            return;
        }
        dino.setDinoAction(DinoAnimations.ACT_THRASH);
        if (!(dino.level() instanceof ServerLevel server)) return;
        if (ticks > TEARS[0] - 8 && ticks < TEARS[3] && ticks % 4 == 0) rustle(server);
        for (int i = 0; i < TEARS.length; i++) if (ticks == TEARS[i]) tear(server, i);
        if (ticks == CLIP - 16) dino.playSound(SoundEvents.AZALEA_LEAVES_HIT, 1.4F, 0.7F);
    }

    /** The horns sweep to the left, to the right and to the left again; what grows there goes with them. */
    private void tear(ServerLevel server, int n) {
        Vec3 f = Vec3.directionFromRotation(0.0F, dino.yBodyRot), l = new Vec3(f.z, 0.0D, -f.x);
        double s = dino.getAgeScale() * dino.getScale();
        Vec3 horns = dino.position().add(f.scale(reach())).add(l.scale((n == 3 ? 0.0D : n == 1 ? -0.6D : 0.6D) * s));
        BlockPos take = null;
        double near = 1.7D * 1.7D;
        for (BlockPos p : BlockPos.betweenClosed(BlockPos.containing(horns).offset(-2, -1, -2), BlockPos.containing(horns).offset(2, 1, 2))) {
            double d = Vec3.atBottomCenterOf(p).distanceToSqr(horns);
            if (d < near && takes(p)) {
                near = d;
                take = p.immutable();
            }
        }
        if (take == null) return;
        BlockState plant = server.getBlockState(take);
        if (!dino.trims().hang(plant.getBlock())) return;
        gained++;
        dino.playSound(plant.getSoundType().getBreakSound(), 1.3F, 0.8F);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, plant), take.getX() + 0.5D, take.getY() + 0.5D, take.getZ() + 0.5D, 20, 0.3D, 0.3D, 0.3D, 0.1D);
        if (server.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) server.destroyBlock(take, false, dino);
    }

    private void rustle(ServerLevel server) {
        Vec3 at = dino.position().add(Vec3.directionFromRotation(0.0F, dino.yBodyRot).scale(reach())).add(0.0D, 0.3D, 0.0D);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, shed()), at.x, at.y, at.z, 5, 0.5D, 0.2D, 0.5D, 0.05D);
        if (ticks % 8 == 0) dino.playSound(SoundEvents.AZALEA_LEAVES_STEP, 1.2F, 0.7F + dino.getRandom().nextFloat() * 0.3F);
    }

    /** What the leaves in the air look like: the plant itself, or the last one torn out. */
    private BlockState shed() {
        BlockState s = dino.level().getBlockState(bush);
        if (!s.isAir()) return s;
        for (int i = DinoTrims.PLACES - 1; i >= 0; i--) {
            Block b = dino.trims().worn(i);
            if (b != null) return b.defaultBlockState();
        }
        return dino.level().getBlockState(bush.below());
    }

    private void parade() {
        dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
        if (ticks == CLIP + 6) dino.callSound();
        for (BaseDinoEntity o : DinoSenses.mates(dino, 14.0D)) {
            if (!o.isMale() && o.growth() >= 0.8F && !o.isDinoSleeping() && o.getTarget() == null) o.getLookControl().setLookAt(dino, 20.0F, 20.0F);
        }
    }

    @Override
    public void stop() {
        int a = dino.dinoAction();
        if (a == DinoAnimations.ACT_THRASH || a == DinoAnimations.ACT_DISPLAY && ticks > CLIP) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        readyAt = dino.tickCount + (gained > 0 ? 900 : 300);
        bush = null;
        stand = null;
    }
}
