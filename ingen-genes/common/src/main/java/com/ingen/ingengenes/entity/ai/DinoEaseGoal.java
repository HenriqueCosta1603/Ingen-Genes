package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.TurtleEggBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Lifts brittle blocks out whole (Neovenator, NewDinos.eases). A player shows it a feather and, with the feather still in the hand, looks at glass, ice, coral, amethyst and the like (tag lifts_whole): it noses
 * along the block, takes it between the lips, rocks it loose and brings it, whole, as a tool with Silk Touch would. It serves until the feather is put away or shown again.
 * Fact: canals for nerves and vessels fill the front of its face, more than 150 openings on one side, and two of its teeth bear scratches but hardly any pits, as in cats that keep off the bone. That the face
 * was so fine an instrument is the reading of Barker et al. (2017); Bouabdellah et al. (2022) find it ordinary for a land theropod. Lifting glass is made up.
 */
public class DinoEaseGoal extends Goal {
    public static final TagKey<Block> WHOLE = TagKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "lifts_whole"));
    /** Blocks: how far the player may point and may walk away. */
    private static final double POINT = 16.0D, LEASH = 28.0D;
    private static final int FEEL = DinoAnimations.BLEND + 44, OUT = DinoAnimations.BLEND + 34, CLIP = DinoAnimations.BLEND + 50, PATIENCE = 2400;

    private enum Part { WAIT, GO, FEEL, EASE, BRING }

    private final BaseDinoEntity dino;
    private Part part = Part.WAIT;
    @Nullable
    private Player asker;
    /** The block that the player looks at, for how long, and the one that it has taken on. */
    @Nullable
    private BlockPos seen, block;
    private int looked, ticks, away, until;

    public DinoEaseGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    /** The feather is shown: it serves this player, or stops doing so. */
    public void offer(Player player) {
        if (asker == player) {
            tell("done");
            asker = null;
            return;
        }
        asker = player;
        until = dino.tickCount + PATIENCE;
        away = 0;
        tell("start");
        dino.playSound(SoundEvents.SNIFFER_SNIFFING, 1.2F, 1.1F);
    }

    // ------------------------------------------------------------------ when
    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.8F && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isDinoSleeping() && dino.getTarget() == null && dino.alarmTicks() <= 0
                && asker != null && asker.isAlive() && !asker.isSpectator() && asker.level() == dino.level() && asker.distanceTo(dino) < LEASH;
    }

    private static boolean feather(Player p) {
        return p.getMainHandItem().is(Items.FEATHER) || p.getOffhandItem().is(Items.FEATHER);
    }

    @Override
    public boolean canUse() {
        if (asker != null && (dino.tickCount > until || asker.isRemoved())) asker = null;
        return fit() && feather(asker);
    }

    @Override
    public boolean canContinueToUse() {
        return fit() && dino.tickCount <= until && away < 60;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        away = 0;
        block = seen = null;
        next(dino.gift().isEmpty() ? Part.WAIT : Part.BRING);
    }

    @Override
    public void stop() {
        if (!dino.gift().isEmpty()) hand(null);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        block = seen = null;
        if (dino.tickCount > until || away >= 60) asker = null;
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(p == Part.FEEL ? DinoAnimations.ACT_FEEL : p == Part.EASE ? DinoAnimations.ACT_EASE : DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }

    // ------------------------------------------------------------------ what it does
    /** What the block gives when it comes out whole; empty = it does not touch it. */
    private ItemStack whole(BlockPos p) {
        BlockState s = dino.level().getBlockState(p);
        if (asker == null || !s.is(WHOLE) || !asker.mayBuild() || !dino.level().mayInteract(asker, p)) return ItemStack.EMPTY;
        ItemStack stack = s.getBlock().getCloneItemStack(dino.level(), p, s);
        return s.hasProperty(TurtleEggBlock.EGGS) ? stack.copyWithCount(s.getValue(TurtleEggBlock.EGGS)) : stack;
    }

    @Override
    public void tick() {
        ticks++;
        if (!(dino.level() instanceof ServerLevel level) || asker == null) return;
        away = feather(asker) || part == Part.EASE || part == Part.BRING ? 0 : away + 1;
        if (block != null && part != Part.BRING && whole(block).isEmpty()) {
            block = null;
            next(Part.WAIT);
        }
        switch (part) {
            case WAIT -> {
                dino.getLookControl().setLookAt(asker);
                double far = dino.distanceTo(asker);
                if (far > 7.0D && ticks % 10 == 1) dino.getNavigation().moveTo(asker, far > 14.0D ? 1.0D : DinoSpecies.STROLL_MULT * 1.3D);
                else if (far < 5.0D) dino.getNavigation().stop();
                if (feather(asker)) point(level);
            }
            case GO -> {
                Vec3 to = Vec3.atCenterOf(block);
                dino.getLookControl().setLookAt(to.x, to.y, to.z);
                double x = dino.getX() - to.x, z = dino.getZ() - to.z, far = Math.hypot(x, z), reach = snout() + 0.25D;
                if (Math.abs(far - reach) < 0.45D && Math.abs(dino.getY() - to.y) < 4.5D) {
                    next(Part.FEEL);
                    return;
                }
                if (ticks > 240) {
                    tell("far");
                    block = null;
                    next(Part.WAIT);
                    return;
                }
                double k = far < 0.1D ? 0.0D : reach / far, tx = far < 0.1D ? to.x + reach : to.x + x * k, tz = to.z + z * k;
                if (Math.abs(far - reach) < 1.6D && (ticks > 100 || dino.getNavigation().isDone())) dino.getMoveControl().setWantedPosition(tx, dino.getY(), tz, DinoSpecies.STROLL_MULT);
                else if (ticks % 10 == 1) dino.getNavigation().moveTo(tx, dino.getY(), tz, 0, DinoSpecies.STROLL_MULT * 1.3D);
            }
            case FEEL -> {
                face(Vec3.atCenterOf(block));
                if (ticks % 14 == 8) dino.playSound(SoundEvents.SNIFFER_SNIFFING, 0.8F, 1.3F);
                if (ticks >= FEEL) next(Part.EASE);
            }
            case EASE -> {
                BlockState s = block == null ? null : level.getBlockState(block);
                if (block != null) face(Vec3.atCenterOf(block));
                if (s != null && ticks > DinoAnimations.BLEND + 14 && ticks % 4 == 0) {
                    level.playSound(null, block, s.getSoundType().getHitSound(), SoundSource.BLOCKS, 0.5F, 1.5F);
                    level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s), block.getX() + 0.5D, block.getY() + 0.5D, block.getZ() + 0.5D, 3, 0.3D, 0.3D, 0.3D, 0.0D);
                }
                if (s != null && ticks == OUT) {
                    dino.setGift(whole(block));
                    level.setBlockAndUpdate(block, s.getFluidState().createLegacyBlock());
                    level.gameEvent(GameEvent.BLOCK_DESTROY, block, GameEvent.Context.of(dino, s));
                    level.playSound(null, block, s.getSoundType().getPlaceSound(), SoundSource.BLOCKS, 1.0F, 1.2F);
                    block = null;
                    part = Part.EASE;
                }
                if (ticks >= CLIP) next(Part.BRING);
            }
            case BRING -> {
                dino.getLookControl().setLookAt(asker);
                if (dino.distanceTo(asker) < snout() + 2.0D || ticks > 300) {
                    face(asker.position());
                    if (ticks > 10) {
                        hand(asker);
                        until = dino.tickCount + PATIENCE;
                        next(Part.WAIT);
                    }
                } else if (ticks % 10 == 1) dino.getNavigation().moveTo(asker, DinoSpecies.STROLL_MULT * 1.3D);
            }
        }
    }

    /** Follows the eyes of the player: half a second on one block is an order. */
    private void point(ServerLevel level) {
        if (ticks % 2 != 0 || asker == null) return;
        Vec3 eye = asker.getEyePosition();
        BlockHitResult hit = level.clip(new ClipContext(eye, eye.add(asker.getViewVector(1.0F).scale(POINT)), ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, asker));
        BlockPos p = hit.getType() == HitResult.Type.BLOCK ? hit.getBlockPos() : null;
        if (p == null || !p.equals(seen)) {
            seen = p;
            looked = 0;
            return;
        }
        if (++looked != 6 || whole(p).isEmpty()) return;
        level.sendParticles(ParticleTypes.WAX_ON, p.getX() + 0.5D, p.getY() + 0.5D, p.getZ() + 0.5D, 12, 0.4D, 0.4D, 0.4D, 0.0D);
        block = p;
        next(Part.GO);
    }

    private void hand(@Nullable Player to) {
        Vec3 m = dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(snout())).add(0.0D, 0.6D * dino.getBbHeight(), 0.0D);
        Vec3 way = to == null ? Vec3.ZERO : to.position().subtract(m).multiply(1.0D, 0.0D, 1.0D).normalize().scale(0.16D);
        ItemEntity e = new ItemEntity(dino.level(), m.x, m.y, m.z, dino.gift(), way.x, 0.05D, way.z);
        e.setDefaultPickUpDelay();
        dino.setGift(ItemStack.EMPTY);
        dino.level().addFreshEntity(e);
        dino.playSound(SoundEvents.ITEM_FRAME_REMOVE_ITEM, 0.8F, 0.8F);
    }

    private void tell(String what) {
        if (asker != null) asker.displayClientMessage(Component.translatable("message.ingen_genes.easing." + what, dino.getDisplayName()), true);
    }

    /** From its middle to the lips, grown up 2.6 m. */
    private double snout() {
        return 2.6D * dino.getScale() * dino.getAgeScale();
    }

    private void face(Vec3 to) {
        dino.getLookControl().setLookAt(to.x, to.y, to.z);
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), (float) (Mth.atan2(to.z - dino.getZ(), to.x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F, 8.0F));
        dino.yBodyRot = dino.getYRot();
    }
}
