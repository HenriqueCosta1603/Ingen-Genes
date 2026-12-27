package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SweetBerryBushBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.level.pathfinder.PathType;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Picks ripe berries and flowers, and some time later drops the seeds again with its dung (DinoOrchard): it turns its back to a free spot, best of
 * all beside bushes that stand there already, squats, and rakes earth over it with its hind feet (the "sow" animation). So thorny thickets
 * grow where it lives, and it slips into them when it is hunted (DinoThicketGoal).
 */
public class DinoOrchardGoal extends Goal {
    /** Length of the animation in ticks and the ticks at which the dung drops, the feet rake and the seedlings show. */
    private static final int LENGTH = 84;
    private static final int DROPS = 26;
    private static final int[] RAKES = {46, 54, 63, 71};
    private static final int UP = 76;
    private static final int EATS = 50;
    private static final int WALK = 300;
    private static final int RANGE = 12;

    private final BaseDinoEntity dino;
    @Nullable
    private BlockPos spot;
    private boolean sowing;
    private int ticks;
    private int acting;
    private int nextLook;

    public DinoOrchardGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean free() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isPassenger() && !dino.isInWater();
    }

    /** Ripe berries, or a small flower of a kind that it sows. */
    private static boolean fruit(BlockState s) {
        return s.is(Blocks.SWEET_BERRY_BUSH) ? s.getValue(SweetBerryBushBlock.AGE) >= 2 : s.is(BlockTags.SMALL_FLOWERS) && s.getBlock().asItem().getDefaultInstance().is(DinoOrchard.SEEDS);
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < nextLook || !free() || !dino.onGround()) return false;
        nextLook = dino.tickCount + 30 + dino.getRandom().nextInt(20);
        if (!(dino.level() instanceof ServerLevel level) || !level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return false;
        DinoOrchard orchard = dino.orchard();
        if (orchard.ready() && orchard.next() != null) {
            spot = bed(level, orchard.next());
            sowing = spot != null;
            if (sowing) return true;
            orchard.wait(400);
        }
        if (dino.hunger() < 20.0F || !orchard.room()) return false;
        spot = DinoSenses.findBlock(dino, RANGE, 2, 2, (pos, state) -> fruit(state));
        sowing = false;
        return spot != null;
    }

    /** Beside a plant of the same kind if there is one, so that the thicket closes; else anywhere near. */
    @Nullable
    private BlockPos bed(ServerLevel level, Block plant) {
        if (DinoOrchard.crowded(level, dino.blockPosition(), plant)) return null;
        BlockPos old = DinoSenses.findBlock(dino, RANGE, 2, 2, (pos, state) -> state.is(plant) && freeBeside(level, pos, plant) != null);
        if (old != null) return freeBeside(level, old, plant);
        for (int i = 0; i < 24; i++) {
            BlockPos p = dino.blockPosition().offset(dino.getRandom().nextInt(9) - 4, 1, dino.getRandom().nextInt(9) - 4);
            for (int dy = 0; dy < 4; dy++, p = p.below()) if (DinoOrchard.grows(level, p, plant)) return p;
        }
        return null;
    }

    @Nullable
    private static BlockPos freeBeside(ServerLevel level, BlockPos pos, Block plant) {
        for (BlockPos p : BlockPos.betweenClosed(pos.offset(-1, -1, -1), pos.offset(1, 1, 1))) if (DinoOrchard.grows(level, p, plant)) return p.immutable();
        return null;
    }

    @Override
    public void start() {
        ticks = 0;
        acting = 0;
        dino.setPathfindingMalus(PathType.DAMAGE_OTHER, 0.0F); // the thorns are its home
        dino.setPathfindingMalus(PathType.DANGER_OTHER, 0.0F);
    }

    @Override
    public boolean canContinueToUse() {
        return spot != null && free() && (acting > 0 || ticks < WALK);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        ticks++;
        if (spot == null || !(dino.level() instanceof ServerLevel level)) return;
        double dx = spot.getX() + 0.5D - dino.getX(), dz = spot.getZ() + 0.5D - dino.getZ(), far = Math.sqrt(dx * dx + dz * dz);
        double reach = (sowing ? 1.1D : 1.5D) * Math.max(0.6D, dino.growth()) + 0.4D;
        if (acting == 0 && far > reach) {
            dino.getLookControl().setLookAt(spot.getX() + 0.5D, spot.getY() + 0.3D, spot.getZ() + 0.5D);
            if (ticks % 10 == 1) dino.getNavigation().moveTo(spot.getX() + 0.5D, spot.getY(), spot.getZ() + 0.5D, DinoSpecies.STROLL_MULT * 1.3D);
            return;
        }
        dino.getNavigation().stop();
        float to = (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90.0F + (sowing ? 180.0F : 0.0F); // the back to the bed, the beak to the fruit
        float yaw = Mth.approachDegrees(dino.getYRot(), to, 9.0F);
        if (far > 0.35D && acting < DROPS) {
            dino.setYRot(yaw);
            dino.setYHeadRot(yaw);
        }
        if (acting == 0 && far > 0.35D && Math.abs(Mth.degreesDifference(yaw, to)) > 12.0F) return;
        acting++;
        if (sowing) sow(level);
        else eat(level);
    }

    private void sow(ServerLevel level) {
        dino.setDinoAction(DinoAnimations.ACT_SOW);
        double x = spot.getX() + 0.5D, y = spot.getY() + 0.1D, z = spot.getZ() + 0.5D;
        if (acting == DROPS) {
            double rad = dino.getYRot() * Mth.DEG_TO_RAD, back = dino.getBbWidth() * 0.5D;
            for (int i = 0; i < 3; i++) DinoOrchard.clods(level, dino.getX() + Math.sin(rad) * back, dino.getY() + dino.getBbHeight() * (0.5D - 0.18D * i), dino.getZ() - Math.cos(rad) * back, 5);
            dino.playSound(SoundEvents.SLIME_SQUISH_SMALL, 0.6F, 0.7F);
        }
        for (int r : RAKES) {
            if (acting != r) continue;
            DinoOrchard.clods(level, x, y, z, 12);
            dino.playSound(SoundEvents.ROOTED_DIRT_BREAK, 0.6F, 0.9F);
        }
        if (acting == UP) {
            dino.orchard().sow(level, spot);
            dino.playSound(SoundEvents.SWEET_BERRY_BUSH_PLACE, 0.8F, 1.0F);
        }
        if (acting >= LENGTH) spot = null;
    }

    private void eat(ServerLevel level) {
        BlockState s = level.getBlockState(spot);
        if (!fruit(s)) { // somebody was quicker
            spot = null;
            return;
        }
        dino.setDinoAction(DinoAnimations.ACT_EAT);
        if (acting % 12 == 0) {
            dino.playEatSound();
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s), spot.getX() + 0.5D, spot.getY() + 0.5D, spot.getZ() + 0.5D, 4, 0.25D, 0.2D, 0.25D, 0.05D);
        }
        if (acting < EATS) return;
        dino.orchard().swallow(s.getBlock());
        if (s.is(Blocks.SWEET_BERRY_BUSH)) {
            level.setBlock(spot, s.setValue(SweetBerryBushBlock.AGE, 1), Block.UPDATE_CLIENTS);
            dino.playSound(SoundEvents.SWEET_BERRY_BUSH_PICK_BERRIES, 0.8F, 1.0F);
        } else {
            level.destroyBlock(spot, false);
        }
        dino.feed(30.0F);
        dino.gameEvent(GameEvent.EAT);
        spot = null;
    }

    @Override
    public void stop() {
        spot = null;
        if (dino.dinoAction() == DinoAnimations.ACT_SOW || dino.dinoAction() == DinoAnimations.ACT_EAT) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        dino.setPathfindingMalus(PathType.DAMAGE_OTHER, PathType.DAMAGE_OTHER.getMalus());
        dino.setPathfindingMalus(PathType.DANGER_OTHER, PathType.DANGER_OTHER.getMalus());
    }
}
