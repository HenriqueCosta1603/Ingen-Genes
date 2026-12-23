package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DoublePlantBlock;
import net.minecraft.world.level.block.SweetBerryBushBlock;
import net.minecraft.world.level.block.TallGrassBlock;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * Trusts its colours (Psittacosaurus, NewDinos.hides): when it sees a hunter that is not too close, it slips under the trees or into tall
 * grass, crouches and keeps dead still. Hunters lose sight of it there (BaseDinoEntity#concealedFrom); one in five has the better eyes. When one
 * all but steps on it, or with no cover near, it runs like the others (DinoFleeGoal). The dark back and pale belly of a skin with its
 * colours preserved hide a body best in the soft light under trees (Vinther et al. 2016); the freezing is a guess after fawns and hares.
 */
public class DinoHideGoal extends Goal {
    private static final double SEES = 24.0D;
    /** Closer than this it bolts. */
    private static final double NERVE = 3.5D;
    private static final int SETTLES = 20;

    private final BaseDinoEntity dino;
    @Nullable
    private BaseDinoEntity hunter;
    @Nullable
    private BlockPos spot;
    private int ticks;
    private int still;
    /** Ticks since a hunter was last about. */
    private int calm;
    private int noCoverUntil;

    public DinoHideGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean able() {
        return !dino.isDinoSleeping() && !dino.isInWater() && !dino.isPassenger() && !dino.isHeld() && !dino.isLeashed() && dino.hurtTime == 0;
    }

    @Nullable
    private BaseDinoEntity nearest(boolean mustSee) {
        BaseDinoEntity best = null;
        for (BaseDinoEntity o : DinoSenses.predators(dino, SEES)) {
            if (best != null && dino.distanceToSqr(o) >= dino.distanceToSqr(best)) continue;
            if (mustSee) {
                // a crouched stalker goes unnoticed most of the time, as in DinoFleeGoal
                if (o.dinoAction() == DinoAnimations.ACT_STALK && dino.distanceToSqr(o) > 64.0D && dino.getRandom().nextInt(4) != 0) continue;
                if (!dino.getSensing().hasLineOfSight(o)) continue;
            }
            if (o.getTarget() == null && !o.hungry() && dino.distanceToSqr(o) > 144.0D) continue; // full and far off: no reason to stop feeding
            best = o;
        }
        return best;
    }

    /** Leaves overhead, or plants as high as itself all round. */
    private static boolean cover(Level level, BlockPos pos) {
        if (!DinoSenses.firm(level, pos)) return false;
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int up = 1; up <= 9; up++) {
            if (level.getBlockState(p.set(pos.getX(), pos.getY() + up, pos.getZ())).is(BlockTags.LEAVES)) return true;
        }
        int plants = 0;
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                Block b = level.getBlockState(p.set(pos.getX() + dx, pos.getY(), pos.getZ() + dz)).getBlock();
                if (b instanceof TallGrassBlock || b instanceof DoublePlantBlock || b instanceof SweetBerryBushBlock) plants++;
            }
        }
        return plants >= 8;
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < noCoverUntil || !able() || !dino.onGround()) return false;
        if (dino.getRandom().nextInt(reducedTickDelay(6)) != 0) return false;
        hunter = nearest(true);
        if (hunter == null || dino.distanceToSqr(hunter) < 36.0D) return false;
        Level level = dino.level();
        BlockPos here = dino.blockPosition();
        if (cover(level, here)) {
            spot = here;
            return true;
        }
        Vec3 danger = hunter.position();
        double gap = Math.sqrt(dino.distanceToSqr(hunter));
        // each of the herd looks at other places, so that they do not all crowd into the nearest one
        int salt = dino.getId() + dino.tickCount / 100;
        List<BaseDinoEntity> mates = DinoSenses.mates(dino, 12.0D);
        spot = DinoSenses.findBlock(dino, 10, 2, 2, (pos, state) -> {
            double far = Math.sqrt(pos.distToCenterSqr(danger));
            if (far <= 7.0D || far <= gap - 2.0D || Math.floorMod(pos.getX() * 7 + pos.getZ() * 13 + salt, 4) != 0 || !cover(level, pos)) return false;
            for (BaseDinoEntity m : mates) if (m.distanceToSqr(Vec3.atBottomCenterOf(pos)) < 1.0D) return false; // taken
            return true;
        });
        if (spot == null) noCoverUntil = dino.tickCount + 60;
        return spot != null;
    }

    @Override
    public void start() {
        ticks = 0;
        still = 0;
        calm = 0;
        dino.setEatingFrom(null);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
    }

    @Override
    public boolean canContinueToUse() {
        return spot != null && able() && ticks < 1800 && calm < 80 && (still > 0 || ticks < 140 && !(ticks > 25 && dino.getNavigation().isDone()));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        ticks++;
        if (ticks % 5 == 0 || hunter != null && !hunter.isAlive()) hunter = nearest(false);
        calm = hunter == null || ticks > 900 && hunter.getTarget() == null && dino.distanceToSqr(hunter) > 100.0D ? calm + 1 : 0; // it must eat some time
        if (hunter != null && dino.distanceToSqr(hunter) < (NERVE + hunter.getBbWidth()) * (NERVE + hunter.getBbWidth()) * (still > 0 ? 1.0D : 1.6D)) {
            dino.alarm(hunter.position(), 80); // too close: off it goes
            spot = null;
            return;
        }
        if (still == 0 && dino.position().distanceToSqr(Vec3.atBottomCenterOf(spot)) > 1.2D
                && !(ticks > 15 && dino.getNavigation().isDone() && cover(dino.level(), dino.blockPosition()))) { // the place may be taken: the next best will do
            if (ticks % 10 == 1) {
                boolean hurry = hunter != null && hunter.getTarget() != null;
                dino.getNavigation().moveTo(spot.getX() + 0.5D, spot.getY(), spot.getZ() + 0.5D, hurry ? DinoSpecies.RUN_MULT : DinoSpecies.STROLL_MULT * 1.6D);
            }
            return;
        }
        dino.getNavigation().stop();
        dino.setXRot(0.0F);
        dino.setDinoAction(DinoAnimations.ACT_HIDE);
        if (++still > SETTLES) dino.conceal(5);
    }

    @Override
    public void stop() {
        if (ticks > 900) noCoverUntil = dino.tickCount + 400;
        if (dino.dinoAction() == DinoAnimations.ACT_HIDE) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        hunter = null;
        spot = null;
    }
}
