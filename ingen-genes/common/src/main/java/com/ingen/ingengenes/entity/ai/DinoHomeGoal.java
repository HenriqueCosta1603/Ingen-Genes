package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.LodestoneTracker;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.level.pathfinder.PathType;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Leads a player home (Massospondylus, NewDinos.homes). Shown a compass it rises, looks for the way and walks ahead to the bed of that player (without a bed to the place where the world began), shown a lodestone
 * compass to its lodestone, shown a recovery compass to where the player last died. It goes in legs of about twenty blocks over the surface, round water and cliffs, and calls when the player falls behind.
 * Fact: ten clutches in four layers of one lake shore, so these animals came back to the same place to breed, year after year (Reisz et al. 2012). That it finds the way for somebody else is made up.
 */
public class DinoHomeGoal extends Goal {
    /** Blocks between the two at which it stops and waits, and at which it goes on. */
    private static final double BEHIND = 14.0D, CLOSE = 8.0D;
    /** Blocks: one leg of the way; so near to the goal it has arrived. */
    private static final int LEG = 20;
    private static final double THERE = 5.0D;
    /** Ticks: length of the clips scout and recall with the blend. */
    private static final int SCOUT = DinoAnimations.BLEND + 68, BECKON = DinoAnimations.BLEND + 40;
    /** Directions that it tries for the next leg, in degrees off the straight one; the first side is the one it took last. */
    private static final int[] ASIDE = {0, 30, -30, 60, -60, 90, -90, 125, -125, 160};

    public enum Kind { BED, SPAWN, LODESTONE, DEATH }

    private enum Part { SCOUT, GO, WAIT, HAIL }

    private final BaseDinoEntity dino;
    @Nullable
    private Player player;
    @Nullable
    private BlockPos goal, leg;
    private Kind kind = Kind.BED;
    private Part part = Part.SCOUT;
    private int ticks, idle, waited, tries, side = 1, hails, pledge;
    private double best, closest;
    private boolean begun;

    public DinoHomeGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    public static boolean compass(ItemStack stack) {
        return stack.is(Items.COMPASS) || stack.is(Items.RECOVERY_COMPASS);
    }

    /** A player shows a compass; to show it once more to a guide on its way sets it free. */
    public void offer(Player p, ItemStack stack) {
        if (player == p) {
            tell("done");
            player = null;
            return;
        }
        if (player != null || !fit() || !(p instanceof ServerPlayer sp)) return;
        GlobalPos to;
        LodestoneTracker stone = stack.get(DataComponents.LODESTONE_TRACKER);
        if (stack.is(Items.RECOVERY_COMPASS)) {
            kind = Kind.DEATH;
            to = sp.getLastDeathLocation().orElse(null);
        } else if (stone != null) {
            kind = Kind.LODESTONE;
            to = stone.target().orElse(null);
        } else if (sp.getRespawnPosition() != null) {
            kind = Kind.BED;
            to = GlobalPos.of(sp.getRespawnDimension(), sp.getRespawnPosition());
        } else {
            kind = Kind.SPAWN;
            to = GlobalPos.of(net.minecraft.world.level.Level.OVERWORLD, sp.server.overworld().getSharedSpawnPos());
        }
        player = p;
        if (to == null || to.dimension() != dino.level().dimension()) {
            tell(to == null ? "nowhere" : "elsewhere");
            player = null;
            return;
        }
        goal = to.pos();
        begun = false;
        pledge = dino.tickCount + 1200;
    }

    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.6F && dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping()
                && !dino.isHeld() && !dino.isPassenger() && !dino.isVehicle() && !dino.isLeashed() && !dino.isInLove() && dino.hurtTime == 0;
    }

    @Override
    public boolean canUse() {
        if (player == null) return false;
        if (dino.tickCount > pledge || !with()) player = null; // frightened off for too long, or the player is gone
        return player != null && fit();
    }

    private boolean with() {
        return player.isAlive() && !player.isRemoved() && !player.isSpectator() && player.level() == dino.level() && player.distanceToSqr(dino) < 64.0D * 64.0D;
    }

    @Override
    public boolean canContinueToUse() {
        return player != null && with() && fit();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        dino.leading(true);
        leg = null;
        waited = 0;
        next(begun ? Part.GO : Part.SCOUT);
        if (!begun) {
            tries = 0;
            hails = 0;
            closest = Double.MAX_VALUE;
        }
    }

    @Override
    public void stop() {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        dino.leading(false);
        pledge = dino.tickCount + 1200;
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(p == Part.SCOUT ? DinoAnimations.ACT_SCOUT : p == Part.HAIL || p == Part.WAIT ? DinoAnimations.ACT_RECALL : DinoAnimations.ACT_NONE);
        if (p != Part.GO) dino.getNavigation().stop();
    }

    @Override
    public void tick() {
        ticks++;
        if (player == null || goal == null || !(dino.level() instanceof ServerLevel level)) return;
        double back = dino.distanceTo(player), left = flat(goal);
        switch (part) {
            case SCOUT -> {
                if (ticks == 24 || ticks == 48) dino.playSound(SoundEvents.SNIFFER_SNIFFING, 0.7F, 1.3F);
                if (ticks < SCOUT) return;
                tell(begun ? "again" : "start." + kind.name().toLowerCase(java.util.Locale.ROOT));
                begun = true;
                next(Part.GO);
            }
            case GO -> {
                if (left < THERE) {
                    arrive();
                    return;
                }
                if (back > BEHIND && player.distanceToSqr(goal.getCenter()) > dino.distanceToSqr(goal.getCenter())) {
                    next(Part.WAIT);
                    return;
                }
                walk(level, back, left);
            }
            case WAIT -> {
                face(player.getX(), player.getZ(), 6.0F);
                if (ticks % 80 == 6) dino.callSound();
                if (ticks % 80 == BECKON) dino.setDinoAction(DinoAnimations.ACT_NONE);
                if (ticks % 80 == 0) dino.setDinoAction(DinoAnimations.ACT_RECALL);
                if (back < CLOSE) next(Part.GO);
                else if (++waited > 1200) {
                    tell("done");
                    player = null;
                }
            }
            case HAIL -> {
                face(player.getX(), player.getZ(), 6.0F);
                if (ticks == 8) dino.callSound();
                if (ticks % 6 == 0) level.sendParticles(ParticleTypes.WAX_ON, goal.getX() + 0.5D, goal.getY() + 1.2D, goal.getZ() + 0.5D, 4, 0.4D, 0.4D, 0.4D, 0.0D);
                if (ticks < BECKON) return;
                if (++hails > 1) player = null;
                else next(Part.HAIL);
            }
        }
    }

    private void arrive() {
        tell("there." + kind.name().toLowerCase(java.util.Locale.ROOT));
        hails = 0;
        next(Part.HAIL);
    }

    // ------------------------------------------------------------------ the way: one leg after the other, each of them a path that it knows it can walk
    private void walk(ServerLevel level, double back, double left) {
        if (left < closest - 3.0D) {
            closest = left;
            tries = 0;
        }
        double speed = mult(back < CLOSE ? 3.8D : 2.6D);
        if (leg != null) {
            double d = flat(leg);
            if (d < best - 0.5D) {
                best = d;
                idle = 0;
            } else idle++;
            if (d < 3.0D || idle > 60 || dino.getNavigation().isDone()) leg = null;
            else if (ticks % 10 == 0) dino.getNavigation().setSpeedModifier(speed);
            return;
        }
        if (ticks % 5 != 0) return;
        Path way = choose(level, left);
        if (way == null || ++tries > 24) {
            if (left < 16.0D) arrive(); // within a wall, under the ground or on a tower: this is as near as it gets
            else {
                tell("lost");
                player = null;
            }
            return;
        }
        leg = way.getTarget();
        best = Double.MAX_VALUE;
        idle = 0;
        dino.getNavigation().moveTo(way, speed);
    }

    @Nullable
    private Path choose(ServerLevel level, double left) {
        double course = Math.atan2(goal.getZ() + 0.5D - dino.getZ(), goal.getX() + 0.5D - dino.getX());
        Path second = null;
        // each leg that brought it no nearer lets it turn off further, always to the same side, so that it walks round a lake instead of to and fro
        for (int i = Math.min(tries / 2, 5); i < ASIDE.length; i++) {
            double a = course + side * ASIDE[i] * Mth.DEG_TO_RAD, far = ASIDE[i] == 0 ? Math.min(LEG, left) : LEG;
            BlockPos p = far == left ? goal : BlockPos.containing(dino.getX() + far * Math.cos(a), dino.getY(), dino.getZ() + far * Math.sin(a));
            if (!level.hasChunkAt(p)) continue;
            BlockPos top = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, p);
            if (level.getFluidState(top.below()).is(FluidTags.WATER) || level.getFluidState(top.below()).is(FluidTags.LAVA)) continue;
            Path way = dino.getNavigation().createPath(far == left && Math.abs(goal.getY() - dino.getY()) < 8.0D ? goal : top, 2);
            if (way == null || way.getEndNode() == null) continue;
            double done = Math.sqrt(way.getEndNode().distanceToSqr(dino.blockPosition()));
            if (tries < 12 && !dino.isInWater() && wet(way)) { // swims only when there is no way round
                if (second == null) second = way;
                continue;
            }
            if (way.canReach() || done > 0.6D * far) {
                if (ASIDE[i] != 0) side = ASIDE[i] * side > 0 ? 1 : -1;
                return way;
            }
            if (second == null && done > 4.0D) second = way;
        }
        return second;
    }

    private static boolean wet(Path way) {
        for (int i = 0; i < way.getNodeCount(); i++) if (way.getNode(i).type == PathType.WATER) return true;
        return false;
    }

    private double flat(BlockPos p) {
        return Math.hypot(p.getX() + 0.5D - dino.getX(), p.getZ() + 0.5D - dino.getZ());
    }

    private void face(double x, double z, float turn) {
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), (float) (Mth.atan2(z - dino.getZ(), x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F, turn));
        dino.yBodyRot = dino.getYRot();
    }

    private double mult(double speed) {
        return Math.sqrt(speed / 43.17D) / Math.max(0.01D, dino.getAttributeValue(Attributes.MOVEMENT_SPEED)); // see DinoSpecies.SPEED_FACTOR
    }

    private void tell(String what) {
        if (player != null) player.displayClientMessage(Component.translatable("message.ingen_genes.homing." + what, dino.getDisplayName(), goal == null ? 0 : (int) flat(goal)), true);
    }
}
