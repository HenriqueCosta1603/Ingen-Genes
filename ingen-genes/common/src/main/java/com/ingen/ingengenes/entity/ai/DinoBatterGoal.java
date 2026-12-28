package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Breaks a tunnel with the club of its tail (Zuul, NewDinos.batters). A player shows it a pickaxe and looks at a wall: it turns its rump to the wall, thumps the ground twice and then knocks out three columns
 * of three blocks a round, backing in as it goes, sixteen blocks deep at most. What falls is what that pickaxe would have got, with its enchantments; the pickaxe does not wear, the dinosaur gets hungry.
 * It stops at water and lava, at anything the pickaxe could not mine, where the wall ends, and when it is shown the pickaxe again.
 * Fact: a handle and knob of 2.1 m; the blow of a big ankylosaur club could break bone (Arbour 2009), and healed breaks on the flanks of this very animal speak of duels with it (Arbour et al. 2022).
 * That it would break rock for anybody is made up.
 */
public class DinoBatterGoal extends Goal {
    private static final double POINT = 12.0D, LEASH = 48.0D;
    /** Blocks deep; ticks: the thumps, one round of blows, the three hits in it, waiting for a wall. */
    private static final int DEEP = 16, HEFT = DinoAnimations.BLEND + 48, ROUND = 44, PATIENCE = 800;
    private static final int[] HIT = {10, 24, 38};
    /** Hunger for one layer, and the hunger at which it will not work. */
    private static final float TOIL = 1.5F, HUNGRY = 80.0F;

    private enum Part { WAIT, GO, BACK, HEFT, BATTER }

    private final BaseDinoEntity dino;
    private Part part = Part.WAIT;
    @Nullable
    private Player asker;
    private ItemStack tool = ItemStack.EMPTY;
    @Nullable
    private BlockPos seen, foot;
    private Direction in = Direction.NORTH;
    private int looked, ticks, layer, until;
    private boolean ready;

    public DinoBatterGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    /** The pickaxe is shown: it waits for a wall, or stops working. */
    public void offer(Player player, ItemStack pickaxe) {
        if (asker != null) {
            end("done");
            return;
        }
        if (dino.hunger() >= HUNGRY) {
            player.displayClientMessage(Component.translatable("message.ingen_genes.batter.hungry", dino.getDisplayName()), true);
            return;
        }
        asker = player;
        tool = pickaxe.copyWithCount(1);
        until = dino.tickCount + PATIENCE;
        foot = seen = null;
        layer = 0;
        ready = false;
        tell("start");
    }

    private void end(String why) {
        tell(why);
        asker = null;
        foot = null;
    }

    // ------------------------------------------------------------------ when
    private boolean fit() {
        return asker != null && dino.isAlive() && dino.growth() >= 0.8F && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isDinoSleeping() && dino.getTarget() == null
                && dino.alarmTicks() <= 0 && asker.isAlive() && asker.level() == dino.level() && asker.distanceTo(dino) < LEASH;
    }

    @Override
    public boolean canUse() {
        if (asker != null && (asker.isRemoved() || foot == null && dino.tickCount > until)) asker = null;
        return fit();
    }

    @Override
    public boolean canContinueToUse() {
        return fit() && (foot != null || dino.tickCount <= until);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        next(foot == null ? Part.WAIT : Part.GO); // disturbed at its work it goes on where it was
    }

    @Override
    public void stop() {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(p == Part.HEFT ? DinoAnimations.ACT_HEFT : p == Part.BATTER ? DinoAnimations.ACT_BATTER : DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }

    // ------------------------------------------------------------------ the wall
    /** 0 = nothing to break there, 1 = it breaks, 2 = it does not. */
    private int kind(BlockPos p) {
        BlockState s = dino.level().getBlockState(p);
        if (s.isAir() || s.canBeReplaced() && s.getFluidState().isEmpty()) return 0;
        float hard = s.getDestroySpeed(dino.level(), p);
        if (hard < 0.0F || hard > 5.0F || s.hasBlockEntity() || s.requiresCorrectToolForDrops() && !tool.isCorrectToolForDrops(s)) return 2;
        return asker != null && asker.mayBuild() && dino.level().mayInteract(asker, p) ? 1 : 2;
    }

    private BlockPos at(int deep, int across, int up) {
        return foot.relative(in, deep).relative(in.getClockWise(), across).above(up);
    }

    /** Whether it may go on with this layer; says so if not. */
    private boolean open(int deep) {
        int solid = 0;
        for (int a = -1; a <= 1; a++) {
            for (int u = 0; u <= 2; u++) {
                int k = kind(at(deep, a, u));
                if (k == 2) {
                    end("hard");
                    return false;
                }
                solid += k;
            }
        }
        for (int d = 0; d <= 1; d++) for (int a = -2; a <= 2; a++) for (int u = -1; u <= 3; u++) if (!dino.level().getFluidState(at(deep + d, a, u)).isEmpty()) {
            end("wet");
            return false;
        }
        if (solid == 0 || deep > 0 && !dino.level().getBlockState(at(deep, 0, -1)).isSolid()) {
            end("through");
            return false;
        }
        return true;
    }

    private void column(ServerLevel level, int across) {
        for (int u = 0; u <= 2; u++) {
            BlockPos p = at(layer, across, u);
            BlockState s = level.getBlockState(p);
            if (kind(p) != 1) continue;
            Block.dropResources(s, level, p, null, asker, tool);
            level.destroyBlock(p, false, dino);
        }
        BlockPos mid = at(layer, across, 1);
        level.sendParticles(ParticleTypes.CLOUD, mid.getX() + 0.5D, mid.getY() + 0.5D, mid.getZ() + 0.5D, 6, 0.3D, 0.6D, 0.3D, 0.02D);
        level.playSound(null, mid, SoundEvents.MACE_SMASH_GROUND, dino.getSoundSource(), 1.0F, 0.8F);
    }

    // ------------------------------------------------------------------ what it does
    @Override
    public void tick() {
        ticks++;
        if (!(dino.level() instanceof ServerLevel level) || asker == null) return;
        switch (part) {
            case WAIT -> {
                dino.getLookControl().setLookAt(asker);
                if (dino.distanceTo(asker) > 8.0D && ticks % 10 == 1) dino.getNavigation().moveTo(asker, DinoSpecies.STROLL_MULT * 1.4D);
                else if (dino.distanceTo(asker) < 5.0D) dino.getNavigation().stop();
                if (asker.getMainHandItem().is(ItemTags.PICKAXES)) point(level);
            }
            case GO -> {
                Vec3 to = stand();
                double off = dino.position().subtract(to).horizontalDistance();
                if (off < 1.2D) next(Part.BACK);
                else if (ticks > 300) end("far");
                else if (off < 3.0D && (ticks > 120 || dino.getNavigation().isDone())) dino.getMoveControl().setWantedPosition(to.x, to.y, to.z, DinoSpecies.STROLL_MULT);
                else if (ticks % 10 == 1) dino.getNavigation().moveTo(to.x, to.y, to.z, 0, DinoSpecies.STROLL_MULT * 1.4D);
            }
            case BACK -> {
                double off = hold(0.055D);
                if (off < 0.2D && Math.abs(Mth.wrapDegrees(dino.getYRot() - in.getOpposite().toYRot())) < 4.0F) {
                    if (ready) next(Part.BATTER);
                    else next(Part.HEFT);
                } else if (ticks > 200) end("far");
            }
            case HEFT -> {
                hold(0.03D);
                if (ticks == DinoAnimations.BLEND + 18 || ticks == DinoAnimations.BLEND + 34) {
                    Vec3 club = dino.position().add(new Vec3(in.getStepX(), 0.0D, in.getStepZ()).scale(tail()));
                    level.playSound(null, BlockPos.containing(club), SoundEvents.MACE_SMASH_GROUND, dino.getSoundSource(), 1.0F, 0.6F);
                    level.sendParticles(ParticleTypes.CLOUD, club.x, dino.getY() + 0.1D, club.z, 8, 0.4D, 0.05D, 0.4D, 0.02D);
                }
                if (ticks >= HEFT) {
                    ready = true;
                    if (open(layer)) next(Part.BATTER);
                }
            }
            case BATTER -> {
                hold(0.03D);
                int t = ticks - DinoAnimations.BLEND;
                for (int i = 0; i < 3; i++) if (t == HIT[i]) column(level, i == 0 ? -1 : i == 1 ? 1 : 0);
                if (t < ROUND) return;
                dino.share(TOIL);
                layer++;
                if (layer >= DEEP) end("deep");
                else if (dino.hunger() >= HUNGRY) end("hungry");
                else if (open(layer)) next(Part.BACK);
            }
        }
    }

    /** Where its middle has to be for this layer: the club just reaches into the wall. */
    private Vec3 stand() {
        return Vec3.atBottomCenterOf(foot.relative(in, layer)).subtract(new Vec3(in.getStepX(), 0.0D, in.getStepZ()).scale(tail() + 0.35D));
    }

    /** From its middle to the club, grown up 3.1 m. */
    private double tail() {
        return 3.1D * dino.getScale() * dino.getAgeScale();
    }

    /** Rump to the wall; walks backwards to its place and stays there. Returns how far it still is. */
    private double hold(double speed) {
        float yaw = Mth.approachDegrees(dino.getYRot(), in.getOpposite().toYRot(), 6.0F);
        dino.setYRot(yaw);
        dino.yBodyRot = dino.yHeadRot = yaw;
        Vec3 off = stand().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        double d = off.length();
        Vec3 step = d < 1.0E-3D ? Vec3.ZERO : off.scale(Math.min(speed, d * 0.3D) / d);
        dino.setDeltaMovement(step.x, dino.getDeltaMovement().y, step.z);
        return d;
    }

    private void point(ServerLevel level) {
        if (ticks % 2 != 0 || asker == null) return;
        Vec3 eye = asker.getEyePosition();
        BlockHitResult hit = level.clip(new ClipContext(eye, eye.add(asker.getViewVector(1.0F).scale(POINT)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, asker));
        BlockPos p = hit.getType() == HitResult.Type.BLOCK && hit.getDirection().getAxis().isHorizontal() && level.getBlockState(hit.getBlockPos()).is(BlockTags.MINEABLE_WITH_PICKAXE) ? hit.getBlockPos() : null;
        if (p == null || !p.equals(seen)) {
            seen = p;
            looked = 0;
            return;
        }
        if (++looked != 6) return;
        in = hit.getDirection().getOpposite();
        BlockPos f = p;
        for (int i = 0; i < 4 && !level.getBlockState(f.relative(in.getOpposite()).below()).isSolid(); i++) f = f.below(); // down to the floor before the wall
        foot = f;
        if (p.getY() - f.getY() > 3) {
            end("far");
            return;
        }
        if (!open(0)) return;
        level.sendParticles(ParticleTypes.WAX_ON, p.getX() + 0.5D - in.getStepX() * 0.6D, p.getY() + 0.5D, p.getZ() + 0.5D - in.getStepZ() * 0.6D, 14, 0.6D, 0.6D, 0.6D, 0.0D);
        next(Part.GO);
    }

    private void tell(String what) {
        if (asker != null) asker.displayClientMessage(Component.translatable("message.ingen_genes.batter." + what, dino.getDisplayName(), layer), true);
    }
}
