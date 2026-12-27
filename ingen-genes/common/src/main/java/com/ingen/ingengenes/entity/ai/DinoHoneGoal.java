package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

/**
 * Scrapes the spikes of its tail on the trunk of a tree (Tuojiangosaurus, NewDinos.splinters): it backs up beside the tree, bends the tail against it and rubs
 * up and down, looking round at what it does. A broken point is sharp again afterwards (DinoSplinter). The tree takes no harm.
 * A guess after deer, rhinos and elephants, which rub antlers, horns and tusks on trees.
 */
public class DinoHoneGoal extends Goal {
    private static final int RANGE = 14;
    /** Length of the clip "hone" in ticks, and of its four strokes. */
    private static final int CLIP = 100, STROKE = CLIP / 4;
    private static final int LENGTH = CLIP * 2;
    private static final int REST = 6000, REST_BROKEN = 1200;

    /** Where it stands, which way it looks, and the trunk. */
    private record Place(Vec3 stand, float yaw, BlockPos trunk) {}

    private final BaseDinoEntity dino;
    private int nextLook;
    @Nullable
    private Place place;
    private int walking;
    private int scraping;

    public DinoHoneGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.nextLook = 200 + dino.getRandom().nextInt(REST / 2);
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private static boolean trunk(Level level, BlockPos p) {
        for (int y = 0; y < 3; y++) if (!level.getBlockState(p.above(y)).is(BlockTags.OVERWORLD_NATURAL_LOGS)) return false;
        return level.getBlockState(p.below()).is(BlockTags.DIRT);
    }

    /** The nearest trunk with room beside it: the side of the trunk that the tail touches is one of its four faces. */
    @Nullable
    private Place look() {
        Level level = dino.level();
        BlockPos o = dino.blockPosition();
        List<BlockPos> feet = new ArrayList<>();
        for (BlockPos p : BlockPos.betweenClosed(o.offset(-RANGE, -2, -RANGE), o.offset(RANGE, 2, RANGE))) if (trunk(level, p)) feet.add(p.immutable());
        feet.sort((a, b) -> Double.compare(a.distSqr(o), b.distSqr(o)));
        double size = dino.getAgeScale() * dino.getScale(), right = NewDinos.honeAside(dino.speciesId()) * size + 0.5D, back = NewDinos.honeBack(dino.speciesId()) * size;
        int tried = 0;
        for (BlockPos foot : feet) {
            if (++tried > 8) break;
            Place best = null;
            for (Direction d : Direction.Plane.HORIZONTAL) {
                Vec3 ahead = Vec3.atLowerCornerOf(d.getNormal()), side = Vec3.atLowerCornerOf(d.getClockWise().getNormal());
                Vec3 at = Vec3.atBottomCenterOf(foot).subtract(side.scale(right)).add(ahead.scale(back));
                if (!DinoSenses.firm(level, BlockPos.containing(at)) || !level.noCollision(dino, dino.getBoundingBox().move(at.x - dino.getX(), at.y + 0.1D - dino.getY(), at.z - dino.getZ()))) continue;
                if (best == null || at.distanceToSqr(dino.position()) < best.stand.distanceToSqr(dino.position())) best = new Place(at, d.toYRot(), foot);
            }
            if (best == null) continue;
            Path path = dino.getNavigation().createPath(best.stand.x, best.stand.y, best.stand.z, 1);
            if (path != null && path.canReach()) return best;
        }
        return null;
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < nextLook || dino.growth() < 0.9F || !DinoGroomGoal.calm(dino) || dino.hunger() > 70.0F || dino.thirst() > 70.0F || !dino.level().isDay()) return false;
        nextLook = dino.tickCount + 300 + dino.getRandom().nextInt(200);
        place = look();
        return place != null;
    }

    @Override
    public boolean canContinueToUse() {
        return place != null && DinoGroomGoal.calm(dino) && walking < 500 && scraping < LENGTH && trunk(dino.level(), place.trunk);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        walking = 0;
        scraping = 0;
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_HONE) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        if (scraping >= LENGTH) dino.splinter().mend();
        nextLook = dino.tickCount + (scraping < LENGTH ? 400 : dino.splinter().broken() > 0 ? REST_BROKEN : REST + dino.getRandom().nextInt(REST));
        place = null;
    }

    @Override
    public void tick() {
        if (place == null) return;
        Vec3 off = place.stand.subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        if (scraping == 0) {
            if (off.lengthSqr() > 0.05D) {
                walking++;
                if (off.lengthSqr() < 4.0D || off.lengthSqr() < 36.0D && walking > 20 && dino.getNavigation().isDone()) { // the path of so broad an animal ends early
                    dino.getNavigation().stop();
                    dino.getMoveControl().setWantedPosition(place.stand.x, place.stand.y, place.stand.z, DinoSpecies.STROLL_MULT);
                } else if (walking % 20 == 1) dino.getNavigation().moveTo(place.stand.x, place.stand.y, place.stand.z, DinoSpecies.STROLL_MULT * 1.3D);
                return;
            }
        }
        dino.getNavigation().stop();
        dino.setDeltaMovement(dino.getDeltaMovement().multiply(0.3D, 1.0D, 0.3D));
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), place.yaw, 3.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        if (scraping == 0 && Math.abs(Mth.degreesDifference(dino.getYRot(), place.yaw)) > 2.0F) {
            walking++;
            return;
        }
        if (dino.dinoAction() != DinoAnimations.ACT_HONE) dino.setDinoAction(DinoAnimations.ACT_HONE);
        if (++scraping > DinoAnimations.BLEND && scraping % STROKE == STROKE / 2) scrape(place);
    }

    private void scrape(Place p) {
        dino.playSound(SoundEvents.AXE_SCRAPE, 0.6F, 0.6F + dino.getRandom().nextFloat() * 0.2F);
        if (!(dino.level() instanceof ServerLevel server)) return;
        BlockState bark = server.getBlockState(p.trunk);
        Vec3 side = Vec3.directionFromRotation(0.0F, p.yaw - 90.0F).scale(0.55D);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, bark), p.trunk.getX() + 0.5D + side.x, p.trunk.getY() + 1.5D * dino.getScale(), p.trunk.getZ() + 0.5D + side.z, 8, 0.1D, 0.3D, 0.1D, 0.03D);
    }
}
