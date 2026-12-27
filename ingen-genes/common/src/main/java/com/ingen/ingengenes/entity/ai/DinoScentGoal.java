package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.SectionPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.BambooStalkBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.BushBlock;
import net.minecraft.world.level.block.CactusBlock;
import net.minecraft.world.level.block.CocoaBlock;
import net.minecraft.world.level.block.SugarCaneBlock;
import net.minecraft.world.level.block.VineBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Follows the scent of a plant (Muttaburrasaurus, NewDinos.scents). A player gives a grown one a flower, a sapling, a log, a crop or another plant: it takes
 * the scent, then walks with its nose over the ground to another one of that kind, 10 to 48 blocks away, waits for the player on the way and stops with its
 * nose at the plant. A sapling leads to a tree of its kind. If there is nothing of the kind around, it lets the item fall.
 * Fact: its smell bulbs were the largest in proportion of any dinosaur measured so far, and the narrow beak could pick single plants (Herne et al. 2026).
 * That it followed a scent for somebody is made up.
 */
public class DinoScentGoal extends Goal {
    /** Blocks: how far it smells, and what is so near that anybody sees it. */
    private static final int FAR = 48, NEAR = 10;
    private static final int UP = 24, DOWN = 16;
    /** Chunks around its own that reach that far. */
    private static final int RING = FAR / 16 + 1;
    private static final int CHUNKS_PER_TICK = 2;
    /** Length of the savor clip in ticks. */
    private static final int SAVOR = 56;
    private static final int SHOW = 200;
    /** Blocks between the two at which it stops and waits, and at which it goes on. */
    private static final double BEHIND = 14.0D, CLOSE = 7.0D;

    private enum Part { SAVOR, GO, WAIT, SHOW }

    private final BaseDinoEntity dino;
    @Nullable
    private Player player;
    @Nullable
    private Block plant;
    private ItemStack gift = ItemStack.EMPTY;
    @Nullable
    private BlockPos at, near;
    private double best, bestNear;
    private int chunk;
    private Part part = Part.SAVOR;
    private int ticks, total, waited, stuck;
    private double closest;
    private boolean over;

    public DinoScentGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    // ------------------------------------------------------------------ what it can follow
    /** The block whose scent this item has; null = no plant. */
    @Nullable
    public static Block plant(ItemStack stack) {
        if (stack.is(Items.WHEAT)) return Blocks.WHEAT;
        if (stack.is(Items.BEETROOT)) return Blocks.BEETROOTS;
        if (stack.is(Items.MELON_SLICE)) return Blocks.MELON;
        if (stack.is(Items.APPLE)) return Blocks.OAK_LEAVES;
        if (!(stack.getItem() instanceof BlockItem item)) return null;
        Block b = item.getBlock();
        BlockState s = b.defaultBlockState();
        if (s.is(BlockTags.SAPLINGS)) { // a tree smells further than a seedling
            ResourceLocation id = BuiltInRegistries.BLOCK.getKey(b);
            Block leaves = b == Blocks.MANGROVE_PROPAGULE ? Blocks.MANGROVE_LEAVES : BuiltInRegistries.BLOCK.get(id.withPath(id.getPath().replace("_sapling", "_leaves")));
            return leaves.defaultBlockState().is(BlockTags.LEAVES) ? leaves : b;
        }
        boolean smells = b instanceof BushBlock || b instanceof SugarCaneBlock || b instanceof CactusBlock || b instanceof BambooStalkBlock || b instanceof VineBlock || b instanceof CocoaBlock
                || b == Blocks.PUMPKIN || b == Blocks.MELON || s.is(BlockTags.LOGS) || s.is(BlockTags.LEAVES);
        return smells ? b : null;
    }

    public boolean busy() {
        return player != null;
    }

    /** The player holds out a plant; true = it takes it. */
    public boolean offer(Player p, ItemStack stack) {
        Block b = plant(stack);
        if (b == null || busy() || !fit()) return false;
        player = p;
        plant = b;
        gift = p.hasInfiniteMaterials() ? ItemStack.EMPTY : stack.copyWithCount(1);
        return true;
    }

    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.8F && dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping()
                && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isVehicle() && !dino.isLeashed() && !dino.isInLove() && dino.hurtTime == 0;
    }

    @Override
    public boolean canUse() {
        if (player == null) return false;
        if (fit()) return true;
        drop();
        return false;
    }

    @Override
    public boolean canContinueToUse() {
        return !over && player != null && plant != null && fit() && player.isAlive() && !player.isRemoved() && !player.isSpectator() && player.level() == dino.level() && total < 3600
                && player.distanceToSqr(dino) < 48.0D * 48.0D;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        at = null;
        near = null;
        best = Double.MAX_VALUE;
        bestNear = Double.MAX_VALUE;
        chunk = 0;
        total = 0;
        waited = 0;
        stuck = 0;
        closest = Double.MAX_VALUE;
        over = false;
        dino.leading(true);
        next(Part.SAVOR);
    }

    @Override
    public void stop() {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        dino.leading(false);
        drop();
    }

    /** Forgets the scent; what it has not used falls out of its beak. */
    private void drop() {
        if (!gift.isEmpty()) dino.spawnAtLocation(gift, 1.0F);
        gift = ItemStack.EMPTY;
        player = null;
        plant = null;
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(p == Part.SAVOR ? DinoAnimations.ACT_SAVOR : p == Part.GO ? DinoAnimations.ACT_TRACK : p == Part.SHOW ? DinoAnimations.ACT_SNIFF : DinoAnimations.ACT_NONE);
        if (p != Part.GO) dino.getNavigation().stop();
        if (p == Part.WAIT) dino.callSound();
    }

    // ------------------------------------------------------------------ the search, a few chunks in every tick of the first clip
    private void smell(ServerLevel level) {
        int side = 2 * RING + 1;
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (int k = 0; k < CHUNKS_PER_TICK && chunk < side * side; k++, chunk++) {
            int cx = SectionPos.blockToSectionCoord(dino.getBlockX()) + chunk % side - RING, cz = SectionPos.blockToSectionCoord(dino.getBlockZ()) + chunk / side - RING;
            LevelChunk c = level.getChunkSource().getChunkNow(cx, cz);
            if (c == null) continue;
            int lo = Math.max(level.getMinBuildHeight(), dino.getBlockY() - DOWN), hi = Math.min(level.getMaxBuildHeight() - 1, dino.getBlockY() + UP);
            for (int sy = level.getSectionIndex(lo); sy <= level.getSectionIndex(hi); sy++) {
                LevelChunkSection s = c.getSection(sy);
                if (s.hasOnlyAir() || !s.maybeHas(b -> b.is(plant))) continue;
                int y0 = SectionPos.sectionToBlockCoord(level.getSectionYFromSectionIndex(sy));
                for (int i = 0; i < 4096; i++) {
                    int x = i & 15, z = i >> 4 & 15, y = i >> 8;
                    if (y0 + y < lo || y0 + y > hi) continue;
                    BlockState b = s.getBlockState(x, y, z);
                    if (!b.is(plant) || !b.getFluidState().isEmpty()) continue;
                    judge(level, pos.set(SectionPos.sectionToBlockCoord(cx, x), y0 + y, SectionPos.sectionToBlockCoord(cz, z)));
                }
            }
        }
    }

    private void judge(ServerLevel level, BlockPos p) {
        double dx = p.getX() + 0.5D - dino.getX(), dz = p.getZ() + 0.5D - dino.getZ(), flat = Math.sqrt(dx * dx + dz * dz);
        if (flat > FAR) return;
        double score = flat + 1.5D * Math.abs(p.getY() - dino.getBlockY());
        boolean close = flat < NEAR;
        if (score >= (close ? bestNear : best) || !open(level, p)) return;
        if (close) {
            bestNear = score;
            near = p.immutable();
        } else {
            best = score;
            at = p.immutable();
        }
    }

    /** Under the sky or at the edge of it: not in a cave. */
    private static boolean open(ServerLevel level, BlockPos p) {
        if (level.getBrightness(LightLayer.SKY, p) >= 8) return true;
        for (Direction d : Direction.Plane.HORIZONTAL) if (level.getBrightness(LightLayer.SKY, p.relative(d)) >= 8) return true;
        return false;
    }

    // ------------------------------------------------------------------ the way there
    @Override
    public void tick() {
        ticks++;
        total++;
        if (player == null || plant == null || !(dino.level() instanceof ServerLevel level)) return;
        double back = dino.distanceTo(player);
        switch (part) {
            case SAVOR -> {
                face(player.getX(), player.getZ());
                if (ticks % 9 == 5 && ticks < 32) sniff(0.8F);
                smell(level);
                if (ticks < SAVOR) return;
                if (at == null) at = near;
                if (at == null) {
                    tell("none");
                    over = true;
                    return;
                }
                gift = ItemStack.EMPTY; // eaten
                dino.feed(10.0F);
                dino.playSound(SoundEvents.GENERIC_EAT, 1.0F, 0.8F);
                tell("start");
                next(Part.GO);
            }
            case GO -> {
                if (!level.getBlockState(at).is(plant)) {
                    tell("lost");
                    over = true;
                    return;
                }
                double left = flat(at), reach = NewDinos.scents(dino.speciesId()) + 0.5D;
                if (left < reach) {
                    next(Part.SHOW);
                    return;
                }
                if (back > BEHIND && player.distanceToSqr(at.getCenter()) > dino.distanceToSqr(at.getCenter())) {
                    next(Part.WAIT);
                    return;
                }
                if (left < closest - 0.5D) {
                    closest = left;
                    stuck = 0;
                } else if (++stuck > 200) { // no way there
                    if (left < reach + 5.0D) next(Part.SHOW);
                    else {
                        tell("lost");
                        over = true;
                    }
                    return;
                }
                dino.setDinoAction(DinoAnimations.ACT_TRACK); // being hit or fed resets it
                if (ticks % 40 == 20) sniff(0.6F);
                double speed = mult(back < CLOSE ? 3.0D : 2.3D);
                if (left < 7.0D && dino.getNavigation().isDone()) dino.getMoveControl().setWantedPosition(at.getX() + 0.5D, dino.getY(), at.getZ() + 0.5D, speed); // so broad an animal finds no path right up to it
                else if (ticks % 20 == 1 || dino.getNavigation().isDone() && ticks % 5 == 0) dino.getNavigation().moveTo(at.getX() + 0.5D, at.getY(), at.getZ() + 0.5D, speed);
            }
            case WAIT -> {
                face(player.getX(), player.getZ());
                waited++;
                if (ticks % 80 == 79) dino.callSound();
                if (back < CLOSE) next(Part.GO);
                else if (waited > 500) over = true;
            }
            case SHOW -> {
                face(at.getX() + 0.5D, at.getZ() + 0.5D);
                if (ticks == 1) tell("found");
                if (ticks % 14 == 4) sniff(0.8F);
                if (ticks % 10 == 2) {
                    level.sendParticles(ParticleTypes.HAPPY_VILLAGER, at.getX() + 0.5D, at.getY() + 0.6D, at.getZ() + 0.5D, 3, 0.35D, 0.35D, 0.35D, 0.0D);
                    level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, plant.defaultBlockState()), at.getX() + 0.5D, at.getY() + 0.5D, at.getZ() + 0.5D, 2, 0.2D, 0.2D, 0.2D, 0.0D);
                }
                if (ticks > SHOW || ticks > 40 && !level.getBlockState(at).is(plant)) over = true;
            }
        }
    }

    private double flat(BlockPos p) {
        double dx = p.getX() + 0.5D - dino.getX(), dz = p.getZ() + 0.5D - dino.getZ();
        return Math.sqrt(dx * dx + dz * dz);
    }

    private void face(double x, double z) {
        float yaw = (float) (Mth.atan2(z - dino.getZ(), x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 6.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
    }

    private void sniff(float volume) {
        dino.playSound(SoundEvents.SNIFFER_SNIFFING, volume, 0.75F + dino.getRandom().nextFloat() * 0.1F);
    }

    private double mult(double speed) {
        return Math.sqrt(speed / 43.17D) / Math.max(0.01D, dino.getAttributeValue(Attributes.MOVEMENT_SPEED)); // see DinoSpecies.SPEED_FACTOR
    }

    private void tell(String what) {
        if (player != null && plant != null) player.displayClientMessage(Component.translatable("message.ingen_genes.scent." + what, dino.getDisplayName(), plant.getName()), true);
    }
}
