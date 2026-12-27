package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

/**
 * Plants torches where it is dark (Dicraeosaurus, NewDinos.lights). A player gives a grown one up to eight torches: it carries them between its front teeth,
 * turns its crown to the sky, feels for the nearest spot within 24 blocks where a monster could spawn, walks there and sets a torch down, then looks for the
 * next one. When nothing is dark any more it gives back what is left.
 * Fact: the hole in the roof of its skull is the largest of all sauropods; Janensch (1935) read it as the seat of an organ that feels light, the third eye of
 * some lizards of today. That it handled torches is made up.
 */
public class DinoLightGoal extends Goal {
    /** Most torches it takes at once. */
    public static final int MOST = 8;
    /** Blocks around the place where it was given the torches, and up and down from there. */
    private static final int FAR = 24, UP = 5;
    /** Length of the clips in ticks, and when the torch stands. */
    private static final int SENSE = 56, PLANT = 44, SET = 24;

    /** Blocks it walks further for each dark place around a spot. */
    private static final double WORTH = 3.0D;
    private static final int[][] AROUND = {{12, 0}, {-12, 0}, {0, 12}, {0, -12}, {6, 6}, {6, -6}, {-6, 6}, {-6, -6}, {6, 0}, {-6, 0}, {0, 6}, {0, -6}};

    private enum Part { SENSE, GO, PLANT }

    private final BaseDinoEntity dino;
    @Nullable
    private Player player;
    @Nullable
    private BlockPos home, at, found;
    private double best;
    private int column;
    private final List<BlockPos> given = new ArrayList<>(), shut = new ArrayList<>();
    private Part part = Part.SENSE;
    private int ticks, planted, stuck, wait;
    private double closest;
    private boolean over, asked;

    public DinoLightGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    public static boolean torch(ItemStack stack) {
        return stack.is(Items.TORCH) || stack.is(Items.SOUL_TORCH);
    }

    /** The player holds out torches; how many it takes. */
    public int offer(Player p, ItemStack stack) {
        if (!torch(stack) || !fit()) return 0;
        ItemStack has = dino.gift();
        if (!has.isEmpty() && !ItemStack.isSameItem(has, stack)) return 0;
        int n = Math.min(stack.getCount(), MOST - has.getCount());
        if (n <= 0) return 0;
        dino.setGift(stack.copyWithCount(has.getCount() + n));
        player = p;
        if (home == null || at == null) home = dino.blockPosition();
        asked = true;
        return n;
    }

    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.8F && dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping()
                && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isVehicle() && !dino.isLeashed() && !dino.isInLove() && dino.hurtTime == 0;
    }

    /** What it still has in its mouth it goes on with, after a fright or after the world was closed. */
    @Override
    public boolean canUse() {
        if (!torch(dino.gift())) return false;
        if (wait > 0 && !asked) {
            wait--;
            return false;
        }
        return fit();
    }

    @Override
    public boolean canContinueToUse() {
        return !over && fit() && torch(dino.gift());
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        if (home == null) home = dino.blockPosition();
        over = false;
        asked = false;
        given.clear();
        shut.clear();
        next(Part.SENSE);
    }

    @Override
    public void stop() {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        at = null;
        wait = 40;
        if (!over) return;
        if (!dino.gift().isEmpty()) giveBack();
        home = null;
        player = null;
        planted = 0;
    }

    private void giveBack() {
        Vec3 m = mouth();
        net.minecraft.world.entity.item.ItemEntity e = new net.minecraft.world.entity.item.ItemEntity(dino.level(), m.x, m.y, m.z, dino.gift().copy());
        if (player != null && player.isAlive() && player.level() == dino.level()) e.setDeltaMovement(player.position().subtract(m).multiply(1.0D, 0.0D, 1.0D).normalize().scale(0.25D).add(0.0D, 0.2D, 0.0D));
        e.setDefaultPickUpDelay();
        dino.level().addFreshEntity(e);
        dino.setGift(ItemStack.EMPTY);
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        stuck = 0;
        closest = Double.MAX_VALUE;
        dino.setDinoAction(p == Part.SENSE ? DinoAnimations.ACT_SENSE : p == Part.PLANT ? DinoAnimations.ACT_PLANT : DinoAnimations.ACT_NONE);
        if (p != Part.GO) dino.getNavigation().stop();
        if (p == Part.SENSE) {
            column = 0;
            found = null;
            best = Double.MAX_VALUE;
        }
    }

    // ------------------------------------------------------------------ the dark
    /** A few columns in every tick of the first clip, all of them before it ends. */
    private void feel(ServerLevel level) {
        int side = 2 * FAR + 1, all = side * side;
        boolean outside = level.getBrightness(LightLayer.SKY, dino.blockPosition().above()) >= 8;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int k = 0; k < 60 && column < all; k++, column++) {
            int dx = column % side - FAR, dz = column / side - FAR;
            if (dx * dx + dz * dz > FAR * FAR) continue;
            for (int dy = UP; dy >= -UP; dy--) {
                p.set(home.getX() + dx, home.getY() + dy, home.getZ() + dz);
                if (!level.isLoaded(p)) break;
                double score = flat(p) + 2.0D * Math.abs(p.getY() - dino.getBlockY());
                if (flat(p) < reach() + 0.4D) score += 6.0D; // right under it: another one if there is one
                if (score - WORTH * 12 >= best || !dark(level, p, outside)) continue;
                score -= WORTH * gain(level, p);
                if (score >= best) continue;
                best = score;
                found = p.immutable();
            }
        }
    }

    /** How much of the ground around it is still dark, 0 to 12: torches that stand too close together waste light. */
    private static int gain(ServerLevel level, BlockPos p) {
        int n = 0;
        BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos();
        for (int[] o : AROUND) {
            q.setWithOffset(p, o[0], 0, o[1]);
            if (level.isLoaded(q) && level.getBlockState(q).isAir() && level.getBrightness(LightLayer.BLOCK, q) == 0) n++;
        }
        return n;
    }

    /** A monster could spawn here at night, and a torch could stand here. */
    private boolean dark(ServerLevel level, BlockPos p, boolean outside) {
        BlockState s = level.getBlockState(p);
        if (!s.isAir() || level.getBrightness(LightLayer.BLOCK, p) > 0) return false;
        BlockPos below = p.below();
        if (!level.getBlockState(p.above()).isAir() || !level.getBlockState(below).isValidSpawn(level, below, EntityType.ZOMBIE) || !Blocks.TORCH.defaultBlockState().canSurvive(level, p)) return false;
        if (outside && level.getBrightness(LightLayer.SKY, p) < 8) return false; // the caves below are not its business
        for (BlockPos g : given) if (g.distManhattan(p) < 4) return false;
        for (BlockPos g : shut) if (g.distManhattan(p) < 9) return false;
        return true;
    }

    // ------------------------------------------------------------------ the work
    @Override
    public void tick() {
        ticks++;
        if (home == null || !(dino.level() instanceof ServerLevel level)) return;
        if (dino.tickCount % 6 == 0) glow(level);
        switch (part) {
            case SENSE -> {
                feel(level);
                if (ticks == 18) dino.playSound(SoundEvents.AMETHYST_BLOCK_CHIME, 0.7F, 0.6F);
                if (ticks < SENSE) return;
                if (found == null) {
                    if (planted > 0) tell("done", planted);
                    else tell("bright", 0);
                    dino.callSound();
                    over = true;
                    return;
                }
                at = found;
                if (planted == 0 && given.isEmpty()) tell("start", dino.gift().getCount());
                next(Part.GO);
            }
            case GO -> {
                if (at == null || !dark(level, at, false)) { // somebody else lit it
                    next(Part.SENSE);
                    return;
                }
                double left = flat(at), reach = reach();
                double x = at.getX() + 0.5D, z = at.getZ() + 0.5D;
                if (left < reach + 0.35D && left > reach - 1.0D) {
                    dino.getNavigation().stop();
                    if (turned(x, z)) {
                        if (Math.abs(at.getY() - dino.getY()) < 2.1D && sees(level)) next(Part.PLANT);
                        else skip();
                    }
                    return;
                }
                if (left < closest - 0.4D) {
                    closest = left;
                    stuck = 0;
                } else if (++stuck > 120) { // no way there
                    skip();
                    return;
                }
                if (left <= reach - 1.0D) { // too near: a few steps on, then it turns round
                    Vec3 on = dino.position().add(dino.position().subtract(x, dino.getY(), z).multiply(1.0D, 0.0D, 1.0D).normalize().scale(4.0D));
                    if (ticks % 10 == 1) dino.getNavigation().moveTo(on.x, on.y, on.z, mult(1.6D));
                    closest = Math.max(closest, left + 1.0D);
                    if (left > reach - 1.2D) stuck = 0;
                } else if (left < reach + 4.0D && dino.getNavigation().isDone()) dino.getMoveControl().setWantedPosition(x, dino.getY(), z, mult(1.6D)); // so broad an animal finds no path right up to it
                else if (ticks % 20 == 1 || dino.getNavigation().isDone() && ticks % 5 == 0) dino.getNavigation().moveTo(x, at.getY(), z, mult(1.9D));
            }
            case PLANT -> {
                turned(at.getX() + 0.5D, at.getZ() + 0.5D);
                if (ticks == SET) set(level);
                if (ticks < PLANT) return;
                if (dino.gift().isEmpty()) {
                    tell("used", planted);
                    over = true;
                } else next(Part.SENSE);
            }
        }
    }

    private void set(ServerLevel level) {
        given.add(at);
        ItemStack has = dino.gift();
        Block b = has.is(Items.SOUL_TORCH) ? Blocks.SOUL_TORCH : Blocks.TORCH;
        if (!level.getBlockState(at).isAir() || !b.defaultBlockState().canSurvive(level, at) || !level.getEntitiesOfClass(Player.class, new AABB(at).deflate(0.3D)).isEmpty()) return;
        level.setBlock(at, b.defaultBlockState(), Block.UPDATE_ALL);
        level.gameEvent(dino, GameEvent.BLOCK_PLACE, at);
        level.playSound(null, at, SoundEvents.WOOD_PLACE, SoundSource.NEUTRAL, 1.0F, 0.8F);
        level.sendParticles(ParticleTypes.LAVA, at.getX() + 0.5D, at.getY() + 0.6D, at.getZ() + 0.5D, 3, 0.05D, 0.05D, 0.05D, 0.0D);
        planted++;
        dino.setGift(has.getCount() > 1 ? has.copyWithCount(has.getCount() - 1) : ItemStack.EMPTY);
    }

    /** No way there: after three such spots it gives up. */
    private void skip() {
        shut.add(at);
        if (shut.size() < 3) {
            next(Part.SENSE);
            return;
        }
        tell(planted > 0 ? "done" : "bright", planted);
        over = true;
    }

    /** Nothing solid between its chest and the spot: it does not reach through a wall. */
    private boolean sees(ServerLevel level) {
        Vec3 from = dino.position().add(0.0D, dino.getBbHeight() * 0.7D, 0.0D), to = at.getCenter();
        return level.clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, dino)).getType() == HitResult.Type.MISS;
    }

    private void glow(ServerLevel level) {
        if (part != Part.GO || dino.gift().isEmpty()) return;
        Vec3 m = mouth();
        level.sendParticles(dino.gift().is(Items.SOUL_TORCH) ? ParticleTypes.SOUL_FIRE_FLAME : ParticleTypes.FLAME, m.x, m.y, m.z, 1, 0.05D, 0.03D, 0.05D, 0.0D);
    }

    private Vec3 mouth() {
        NewDinos.NewDino d = NewDinos.get(dino.speciesId());
        double g = dino.getAgeScale() * dino.getScale();
        return dino.position().add(Vec3.directionFromRotation(0.0F, dino.yBodyRot).scale(d.torchAhead * g)).add(0.0D, d.torchHigh * g, 0.0D);
    }

    private double reach() {
        return NewDinos.lights(dino.speciesId()) * dino.getAgeScale() * dino.getScale();
    }

    private double flat(BlockPos p) {
        double dx = p.getX() + 0.5D - dino.getX(), dz = p.getZ() + 0.5D - dino.getZ();
        return Math.sqrt(dx * dx + dz * dz);
    }

    /** Turns towards it on the spot; true = faces it. */
    private boolean turned(double x, double z) {
        float yaw = (float) (Mth.atan2(z - dino.getZ(), x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 5.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        return Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) < 2.0F;
    }

    private double mult(double speed) {
        return Math.sqrt(speed / 43.17D) / Math.max(0.01D, dino.getAttributeValue(Attributes.MOVEMENT_SPEED)); // see DinoSpecies.SPEED_FACTOR
    }

    private void tell(String what, int n) {
        if (player != null && player.isAlive() && player.level() == dino.level()) player.displayClientMessage(Component.translatable("message.ingen_genes.light." + what, dino.getDisplayName(), n), true);
    }
}
