package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.registry.ModRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.levelgen.Heightmap;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.EnumSet;

/**
 * Finds fossils (Eoraptor, NewDinos.unearths). A player shows a grown one a brush: it takes the scent of the old bones, walks ahead with its nose over the
 * ground, waits for the player on the way, scrapes the ground open where a fossil, amber or suspicious sand lies below, and tells how deep. What lies no more
 * than two blocks under its feet it digs out itself. It remembers the last places and leads to another one the next time.
 * Fact: its hands had three long clawed fingers. That it dug, and that it smelled its own ancestors, is made up: the oldest dinosaur of the park looks for the older ones.
 */
public class DinoUnearthGoal extends Goal {
    /** Blocks: how far to the side it smells, and how deep. */
    private static final int FAR = 32, DOWN = 80, UP = 12;
    /** Chunks around its own that reach that far. */
    private static final int RING = FAR / 16 + 1;
    private static final int CHUNKS_PER_TICK = 2;
    /** Ticks: the sniffing, one round of digging, one hail (length of the clip). */
    private static final int SMELL = 40, DIG = 60, HAIL = 44;
    /** Rounds of digging and hailing before it goes back to its own business. */
    private static final int ROUNDS = 4;
    /** What lies this deep or less under the surface it digs out itself. */
    private static final int REACH = 2;
    private static final int MEMORY = 8;
    /** Blocks between the two at which it stops and waits, and at which it goes on. */
    private static final double BEHIND = 12.0D, CLOSE = 6.0D;

    private enum Part { SMELL, GO, WAIT, DIG, HAIL }

    private final BaseDinoEntity dino;
    private final Deque<BlockPos> shown = new ArrayDeque<>();
    @Nullable
    private Player player;
    /** The find and the ground above it. */
    @Nullable
    private BlockPos at, top;
    private double best;
    private int chunk;
    private Part part = Part.SMELL;
    private int ticks, total, waited, stuck, rounds;
    private double closest;
    private boolean over;

    public DinoUnearthGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private static boolean find(BlockState s) {
        return s.is(ModRegistries.FOSSIL_ORE.get()) || s.is(ModRegistries.AMBER_ORE.get()) || brushed(s);
    }

    /** Only a brush gets something out of these; it never touches them. */
    private static boolean brushed(BlockState s) {
        return s.is(Blocks.SUSPICIOUS_SAND) || s.is(Blocks.SUSPICIOUS_GRAVEL);
    }

    /** The player shows the brush; true = it goes to work. */
    public boolean offer(Player p) {
        if (player != null || !fit()) return false;
        player = p;
        return true;
    }

    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.6F && dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping()
                && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isVehicle() && !dino.isLeashed() && !dino.isInLove() && dino.hurtTime == 0;
    }

    @Override
    public boolean canUse() {
        if (player == null) return false;
        if (fit()) return true;
        player = null;
        return false;
    }

    @Override
    public boolean canContinueToUse() {
        return !over && player != null && fit() && player.isAlive() && !player.isRemoved() && !player.isSpectator() && player.level() == dino.level() && total < 3600
                && player.distanceToSqr(dino) < 48.0D * 48.0D;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        at = null;
        top = null;
        best = Double.MAX_VALUE;
        chunk = 0;
        total = 0;
        waited = 0;
        stuck = 0;
        rounds = 0;
        closest = Double.MAX_VALUE;
        over = false;
        dino.leading(true);
        next(Part.SMELL);
    }

    @Override
    public void stop() {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        dino.leading(false);
        player = null;
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(switch (p) {
            case SMELL -> DinoAnimations.ACT_SNIFF;
            case GO -> DinoAnimations.ACT_TRACK;
            case DIG -> DinoAnimations.ACT_DIG;
            case HAIL -> DinoAnimations.ACT_HAIL;
            case WAIT -> DinoAnimations.ACT_NONE;
        });
        if (p != Part.GO) dino.getNavigation().stop();
        if (p == Part.WAIT || p == Part.HAIL) dino.callSound();
    }

    // ------------------------------------------------------------------ the search, a few chunks in every tick of the sniffing
    private void smell(ServerLevel level) {
        int side = 2 * RING + 1;
        for (int k = 0; k < CHUNKS_PER_TICK && chunk < side * side; k++, chunk++) {
            int cx = SectionPos.blockToSectionCoord(dino.getBlockX()) + chunk % side - RING, cz = SectionPos.blockToSectionCoord(dino.getBlockZ()) + chunk / side - RING;
            LevelChunk c = level.getChunkSource().getChunkNow(cx, cz);
            if (c == null) continue;
            int lo = Math.max(level.getMinBuildHeight(), dino.getBlockY() - DOWN), hi = Math.min(level.getMaxBuildHeight() - 1, dino.getBlockY() + UP);
            for (int sy = level.getSectionIndex(lo); sy <= level.getSectionIndex(hi); sy++) {
                LevelChunkSection s = c.getSection(sy);
                if (s.hasOnlyAir() || !s.maybeHas(DinoUnearthGoal::find)) continue;
                int y0 = SectionPos.sectionToBlockCoord(level.getSectionYFromSectionIndex(sy));
                for (int i = 0; i < 4096; i++) {
                    int x = i & 15, z = i >> 4 & 15, y = y0 + (i >> 8);
                    if (y < lo || y > hi || !find(s.getBlockState(x, y - y0, z))) continue;
                    judge(level, new BlockPos(SectionPos.sectionToBlockCoord(cx, x), y, SectionPos.sectionToBlockCoord(cz, z)));
                }
            }
        }
    }

    private void judge(ServerLevel level, BlockPos p) {
        double flat = flat(p);
        if (flat > FAR) return;
        for (BlockPos q : shown) if (q.distSqr(p) < 36.0D) return; // the same vein
        BlockPos ground = level.getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, p).below();
        int depth = ground.getY() - p.getY();
        double score = flat + 0.8D * Math.max(0, depth);
        if (depth < 0 || score >= best || Math.abs(ground.getY() - dino.getBlockY()) > UP || level.getFluidState(ground).is(FluidTags.WATER) || level.getFluidState(ground).is(FluidTags.LAVA)) return;
        best = score;
        at = p;
        top = ground;
    }

    // ------------------------------------------------------------------ the way there
    @Override
    public void tick() {
        ticks++;
        total++;
        if (player == null || !(dino.level() instanceof ServerLevel level)) return;
        double back = dino.distanceTo(player);
        if (part != Part.SMELL && part != Part.HAIL && !find(level.getBlockState(at))) { // the player was faster
            if (part != Part.DIG) tell("lost", 0);
            over = true;
            return;
        }
        switch (part) {
            case SMELL -> {
                if (ticks % 9 == 5) sniff(0.7F);
                smell(level);
                if (ticks < SMELL) return;
                if (at == null) {
                    tell(level.canSeeSky(dino.blockPosition().above()) ? "none" : "roof", 0);
                    over = true;
                    return;
                }
                tell("start", 0);
                next(Part.GO);
            }
            case GO -> {
                double left = flat(top), reach = NewDinos.unearths(dino.speciesId()) + 0.5D;
                if (left < reach) {
                    next(Part.DIG);
                    return;
                }
                if (back > BEHIND && player.distanceToSqr(top.getCenter()) > dino.distanceToSqr(top.getCenter())) {
                    next(Part.WAIT);
                    return;
                }
                if (left < closest - 0.5D) {
                    closest = left;
                    stuck = 0;
                } else if (++stuck > 160) { // no way there
                    if (left < reach + 3.0D) next(Part.DIG);
                    else {
                        remember();
                        tell("lost", 0);
                        over = true;
                    }
                    return;
                }
                dino.setDinoAction(DinoAnimations.ACT_TRACK); // being fed resets it
                if (ticks % 30 == 15) sniff(0.5F);
                double speed = mult(back < CLOSE ? 2.6D : 1.8D);
                if (left < 2.5D && dino.getNavigation().isDone()) dino.getMoveControl().setWantedPosition(top.getX() + 0.5D, top.getY() + 1, top.getZ() + 0.5D, speed);
                else if (ticks % 20 == 1 || dino.getNavigation().isDone() && ticks % 5 == 0) dino.getNavigation().moveTo(top.getX() + 0.5D, top.getY() + 1, top.getZ() + 0.5D, speed);
            }
            case WAIT -> {
                face(player.getX(), player.getZ());
                waited++;
                if (ticks % 80 == 79) dino.callSound();
                if (back < CLOSE) next(Part.GO);
                else if (waited > 500) over = true;
            }
            case DIG -> {
                face(top.getX() + 0.5D, top.getZ() + 0.5D);
                dino.setDinoAction(DinoAnimations.ACT_DIG);
                BlockState ground = level.getBlockState(top);
                if (ticks % 5 == 0) {
                    level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), top.getX() + 0.5D, top.getY() + 1.05D, top.getZ() + 0.5D, 6, 0.2D, 0.05D, 0.2D, 0.05D);
                    if (!ground.isAir()) level.playSound(null, top, ground.getSoundType().getHitSound(), dino.getSoundSource(), 0.5F, 1.1F);
                }
                if (ticks < DIG) return;
                if (rounds++ == 0) {
                    remember();
                    int depth = top.getY() - at.getY();
                    boolean out = depth <= REACH && !brushed(level.getBlockState(at)) && level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING);
                    tell(out ? "dug" : depth == 0 ? "here" : "found", depth);
                    if (out) digOut(level);
                }
                next(Part.HAIL);
            }
            case HAIL -> {
                face(player.getX(), player.getZ());
                if (ticks % 8 == 2) level.sendParticles(ParticleTypes.WAX_ON, top.getX() + 0.5D, top.getY() + 1.2D, top.getZ() + 0.5D, 3, 0.25D, 0.2D, 0.25D, 0.0D);
                if (ticks < HAIL) return;
                if (rounds >= ROUNDS || !find(level.getBlockState(at))) over = true;
                else next(Part.DIG);
            }
        }
    }

    private void remember() {
        shown.addLast(at);
        if (shown.size() > MEMORY) shown.removeFirst();
    }

    /** Takes the find out from under the ground and lays it on top; the hole is filled with what it scraped loose. */
    private void digOut(ServerLevel level) {
        BlockState find = level.getBlockState(at);
        for (ItemStack stack : Block.getDrops(find, level, at, null, dino, ItemStack.EMPTY)) Block.popResource(level, top.above(), stack);
        level.levelEvent(2001, at, Block.getId(find));
        level.setBlockAndUpdate(at, at.equals(top) ? Blocks.AIR.defaultBlockState() : Blocks.COARSE_DIRT.defaultBlockState());
    }

    private double flat(BlockPos p) {
        double dx = p.getX() + 0.5D - dino.getX(), dz = p.getZ() + 0.5D - dino.getZ();
        return Math.sqrt(dx * dx + dz * dz);
    }

    private void face(double x, double z) {
        float yaw = (float) (Mth.atan2(z - dino.getZ(), x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 14.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
    }

    private void sniff(float volume) {
        dino.playSound(SoundEvents.SNIFFER_SNIFFING, volume, 1.5F + dino.getRandom().nextFloat() * 0.2F);
    }

    private double mult(double speed) {
        return Math.sqrt(speed / 43.17D) / Math.max(0.01D, dino.getAttributeValue(Attributes.MOVEMENT_SPEED)); // see DinoSpecies.SPEED_FACTOR
    }

    private void tell(String what, int depth) {
        if (player != null) player.displayClientMessage(Component.translatable("message.ingen_genes.unearth." + what, dino.getDisplayName(), at == null ? "" : dino.level().getBlockState(at).getBlock().getName(), depth), true);
    }
}
