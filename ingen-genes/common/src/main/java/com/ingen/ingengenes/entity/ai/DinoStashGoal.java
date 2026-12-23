package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * The smaller hunter in the land of bigger ones (Ceratosaurus beside Allosaurus and Torvosaurus). Before it eats, it takes the
 * body in its jaws and walks backwards with it to a hidden place, under trees or away from the bigger hunters, as leopards
 * do. A hidden body is only found by those who come across it (BaseDinoEntity#hiddenFrom); it comes back to it when hungry.
 * That it did so is a guess: fossils only tell that it was rarer and lighter than its neighbours.
 */
public class DinoStashGoal extends Goal {
    /** Blocks per tick: the walk of an adult, backwards. */
    private static final double PACE = 0.075D;
    private static final double RIVALS = 40.0D;
    /** Heaviest body it can move, in parts of its own mass. */
    private static final double LOAD = 1.5D;
    private static final int LONGEST = 500;

    private final BaseDinoEntity dino;
    @Nullable
    private BaseDinoEntity body;
    @Nullable
    private Vec3 den;
    private boolean gripped;
    private boolean ended;
    private int ticks;
    private int stuck;
    private Vec3 last = Vec3.ZERO;

    public DinoStashGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean free() {
        return dino.isAlive() && !dino.isDinoSleeping() && dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0
                && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isLeashed();
    }

    @Override
    public boolean canUse() {
        if (dino.growth() < 0.8F || !free()) return false;
        body = dino.freshKill();
        if (body == null && dino.hunger() >= 35.0F && dino.getRandom().nextInt(reducedTickDelay(10)) == 0) {
            BaseDinoEntity found = DinoSenses.findCarcass(dino, 10.0D); // somebody else's leftovers will do
            if (found != null && dino.level().getEntitiesOfClass(BaseDinoEntity.class, found.getBoundingBox().inflate(6.0D), o -> o != dino && o.eatingFrom() == found).isEmpty()) body = found;
        }
        if (body == null || body.isStashed() || body.isInWater() || body.bodyMass() > dino.bodyMass() * LOAD || dino.distanceToSqr(body) > 400.0D) return false;
        den = findDen();
        return den != null;
    }

    /** Out of sight and far from the bigger hunters, on a straight way it can walk backwards. Null: this place is as good as any. */
    @Nullable
    private Vec3 findDen() {
        List<BaseDinoEntity> rivals = dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(RIVALS, 12.0D, RIVALS),
                o -> o.isAlive() && o.getType() != dino.getType() && o.temperament().hunts() && o.dominance() > dino.dominance());
        Vec3 from = body.position();
        double here = worth(from, from, rivals) + 1.5D;
        Vec3 best = null;
        double score = here;
        for (int i = 0; i < 40; i++) {
            double a = dino.getRandom().nextDouble() * Math.PI * 2.0D, r = 7.0D + dino.getRandom().nextDouble() * 13.0D;
            BlockPos top = dino.level().getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, BlockPos.containing(from.x + Math.cos(a) * r, from.y, from.z + Math.sin(a) * r));
            if (Math.abs(top.getY() - from.y) > 3.0D || !dino.level().getFluidState(top.below()).isEmpty() || !dino.level().getFluidState(top).isEmpty()) continue;
            Vec3 to = Vec3.atBottomCenterOf(top);
            double w = worth(to, from, rivals);
            if (w <= score || !clear(from, to)) continue;
            score = w;
            best = to;
        }
        return best;
    }

    private double worth(Vec3 at, Vec3 from, List<BaseDinoEntity> rivals) {
        double cover = 0.0D;
        BlockPos p = BlockPos.containing(at);
        for (BlockPos q : BlockPos.betweenClosed(p.offset(-3, 0, -3), p.offset(3, 3, 3))) {
            BlockState s = dino.level().getBlockState(q);
            if (s.is(BlockTags.LOGS) || s.is(BlockTags.LEAVES)) cover += 0.25D;
        }
        double near = RIVALS;
        for (BaseDinoEntity o : rivals) near = Math.min(near, Math.sqrt(o.distanceToSqr(at)));
        return Math.min(5.0D, cover) + (dino.level().canSeeSky(p.above()) ? 0.0D : 3.0D) + near * 0.25D - at.distanceTo(from) * 0.1D;
    }

    private boolean clear(Vec3 from, Vec3 to) {
        Vec3 up = new Vec3(0.0D, 1.4D, 0.0D);
        return dino.level().clip(new ClipContext(from.add(up), to.add(up), ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, dino)).getType() == HitResult.Type.MISS;
    }

    @Override
    public void start() {
        ticks = 0;
        stuck = 0;
        gripped = false;
        ended = false;
        dino.setEatingFrom(null);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
    }

    @Override
    public boolean canContinueToUse() {
        return !ended && body != null && den != null && !body.isRemoved() && body.meat() > 0.0F && free() && dino.hurtTime == 0 && ticks < LONGEST;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    /** From the middle of the hunter to the middle of the body when it hangs from the jaws. */
    private double arm() {
        return dino.getBbWidth() * 1.45D + body.getBbWidth() * 0.35D;
    }

    @Override
    public void tick() {
        if (body == null || den == null) return;
        ticks++;
        if (!gripped) {
            approach();
            return;
        }
        Vec3 way = den.subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        if (way.lengthSqr() < 1.0D) {
            ended = true;
            return;
        }
        way = way.normalize();
        // the tail leads: turned away from where it goes
        float yaw = (float) (Mth.atan2(-way.z, -way.x) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 3.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        Vec3 facing = Vec3.directionFromRotation(0.0F, dino.getYRot());
        dino.getNavigation().stop();
        if (Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) < 30.0F) {
            double pace = PACE * dino.growth() * (0.75D + 0.25D * Math.sin(ticks * 0.6D)); // a tug with every step
            dino.setDeltaMovement(-facing.x * pace, dino.getDeltaMovement().y, -facing.z * pace);
            dino.setDinoAction(DinoAnimations.ACT_DRAG);
            if (ticks % 20 == 0) {
                if (dino.position().distanceToSqr(last) < 0.25D && ++stuck >= 2) ended = true; // a trunk in the way: far enough
                last = dino.position();
            }
        }
        Vec3 to = dino.position().add(facing.scale(arm())).subtract(body.position());
        Vec3 pull = new Vec3(to.x, 0.0D, to.z);
        if (pull.lengthSqr() > 9.0D) {
            ended = true; // it slipped out of the jaws
            return;
        }
        body.move(MoverType.SELF, pull.lengthSqr() > 0.04D ? pull.normalize().scale(Math.min(0.2D, pull.length())) : pull);
        if (ticks % 6 == 0 && dino.level() instanceof ServerLevel level) {
            BlockState ground = level.getBlockState(body.getOnPos());
            if (!ground.isAir()) {
                double r = body.getBbWidth() * 0.4D;
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), body.getX(), body.getY() + 0.1D, body.getZ(), 5, r, 0.05D, r, 0.05D);
                if (ticks % 18 == 0) body.playSound(ground.getSoundType().getStepSound(), 0.6F, 0.6F);
            }
        }
    }

    /** Walks up to the body, on the side from which it can pull it straight to the hiding place. */
    private void approach() {
        double reach = arm() + 0.8D;
        double dx = body.getX() - dino.getX(), dz = body.getZ() - dino.getZ();
        dino.getLookControl().setLookAt(body, 30.0F, 30.0F);
        if (dx * dx + dz * dz <= reach * reach) {
            gripped = true;
            last = dino.position();
            dino.getNavigation().stop();
            dino.playSound(SoundEvents.GENERIC_EAT, 0.8F, 0.6F);
        } else if (ticks > 200) {
            ended = true;
        } else if (ticks % 10 == 1) {
            Vec3 side = den.subtract(body.position()).multiply(1.0D, 0.0D, 1.0D).normalize().scale(arm());
            dino.getNavigation().moveTo(body.getX() + side.x, body.getY(), body.getZ() + side.z, com.ingen.ingengenes.entity.DinoSpecies.STROLL_MULT * 1.5D);
            if (dino.getNavigation().isDone()) dino.getNavigation().moveTo(body, com.ingen.ingengenes.entity.DinoSpecies.STROLL_MULT * 1.5D);
        }
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_DRAG) dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (body != null && ended) {
            body.stash(dino.speciesId()); // also when it gave up on the way: not twice the same body
            if (dino.hunger() > 2.0F) dino.setKill(body); // and now it eats (DinoCarcassGoal)
        }
        body = null;
        den = null;
    }
}
