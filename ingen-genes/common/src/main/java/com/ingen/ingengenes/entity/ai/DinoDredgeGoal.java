package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Feeds like a giant duck: wades into shallow water, rakes the bottom with one hand after the other and sifts what comes loose
 * with the bill (the "dredge" animation), then raises the head and swallows. Seagrass in front of it is eaten.
 * Something from the bottom often comes up as well and is left floating: clay, plants, a fish, now and then something better.
 */
public class DinoDredgeGoal extends Goal {
    /** How far the bill is in front of the hips in the animation, in widths of the body. */
    private static final double BILL = 2.1D;
    private static final int WALK = 700;
    /** Length of the animation in ticks, the ticks at which a hand has raked, when the head comes up and when it swallows. */
    private static final int ROUND = 120;
    private static final int[] RAKES = {12, 30, 48, 64};
    private static final int UP = 82;
    private static final int SWALLOW = 94;
    private static final float MEAL = 14.0F;
    private static final int ROUNDS = 9;

    private final BaseDinoEntity dino;
    @Nullable
    private Vec3 stand;
    private float yaw;
    private int walking;
    private int raking;
    private int readyAt;

    public DinoDredgeGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld()
                && !dino.isPassenger() && !dino.isLeashed() && dino.hurtTime == 0;
    }

    @Override
    public boolean canUse() {
        if (dino.hunger() < 35.0F || dino.tickCount < readyAt || !calm()) return false;
        if (dino.getRandom().nextInt(reducedTickDelay(40)) != 0) return false;
        return findPlace();
    }

    /** The nearest of the places tried where it can stand in the water with more water in front of the bill. */
    private boolean findPlace() {
        stand = null;
        double best = Double.MAX_VALUE;
        for (int i = 0; i < 80; i++) {
            BlockPos at = dino.blockPosition().offset(dino.getRandom().nextInt(37) - 18, 0, dino.getRandom().nextInt(37) - 18);
            for (int dy = 2; dy >= -4; dy--) {
                BlockPos top = at.above(dy);
                if (!isWater(top) || !dino.level().getBlockState(top.above()).isAir()) continue;
                BlockPos floor = top;
                while (isWater(floor.below()) && top.getY() - floor.getY() < 3) floor = floor.below();
                Vec3 s = Vec3.atBottomCenterOf(floor);
                double d = dino.position().distanceToSqr(s);
                if (d < best && DinoWadeGoal.stands(dino, top.getY() - floor.getY() + 0.9D) && footing(floor)) {
                    int first = dino.getRandom().nextInt(8);
                    for (int k = 0; k < 8; k++) {
                        float turn = (first + k) * 45.0F;
                        Vec3 bill = s.add(Vec3.directionFromRotation(0.0F, turn).scale(dino.getBbWidth() * BILL));
                        if (!isWater(BlockPos.containing(bill)) || !isWater(BlockPos.containing(s.lerp(bill, 0.6D)))) continue;
                        best = d;
                        stand = s;
                        yaw = turn;
                        break;
                    }
                }
                break;
            }
        }
        return stand != null;
    }

    private boolean isWater(BlockPos pos) {
        return dino.level().getFluidState(pos).is(FluidTags.WATER) && dino.level().getBlockState(pos).getCollisionShape(dino.level(), pos).isEmpty();
    }

    /** Level firm bottom under the whole body. */
    private boolean footing(BlockPos floor) {
        int r = Mth.ceil(dino.getBbWidth() * 0.5D - 0.5D);
        for (BlockPos p : BlockPos.betweenClosed(floor.offset(-r, 0, -r), floor.offset(r, 0, r))) if (!isWater(p)) return false;
        return dino.level().getBlockState(floor.below()).isFaceSturdy(dino.level(), floor.below(), Direction.UP);
    }

    @Override
    public void start() {
        walking = 0;
        raking = 0;
    }

    @Override
    public boolean canContinueToUse() {
        if (stand == null || !calm() || walking > WALK || raking >= ROUND * ROUNDS) return false;
        return raking % ROUND != 0 || dino.hunger() >= 10.0F && isWater(BlockPos.containing(stand)); // ends only between two rounds
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (stand == null) return;
        if (raking == 0) {
            walking++;
            double off = dino.position().subtract(stand).horizontalDistanceSqr();
            if (off > 0.3D) {
                if (off < 6.0D) { // the path ends some way short of the place: the last steps go straight
                    dino.getNavigation().stop();
                    dino.getMoveControl().setWantedPosition(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT * 1.2D);
                } else if (walking % 20 == 1 && !dino.getNavigation().moveTo(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT * 1.2D)) walking = WALK + 1;
                return;
            }
        }
        dino.getNavigation().stop();
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 3.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        if (raking == 0 && Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) > 4.0F) return;
        dino.setDinoAction(DinoAnimations.ACT_DREDGE);
        if (dino.level() instanceof ServerLevel server) stir(server, raking % ROUND);
        raking++;
    }

    private void stir(ServerLevel server, int t) {
        Vec3 bill = dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(dino.getBbWidth() * BILL));
        BlockPos at = BlockPos.containing(bill);
        double surface = at.getY();
        while (server.getFluidState(BlockPos.containing(bill.x, surface, bill.z)).is(FluidTags.WATER) && surface < at.getY() + 4) surface++;
        surface -= 0.1D;
        for (int k = 0; k < RAKES.length; k++) {
            if (t != RAKES[k]) continue;
            BlockState bottom = server.getBlockState(at.below());
            Vec3 hand = dino.position().lerp(bill, 0.75D).add(Vec3.directionFromRotation(0.0F, dino.getYRot() + 90.0F).scale(dino.getBbWidth() * (k % 2 == 0 ? -0.25D : 0.25D)));
            if (!bottom.isAir()) {
                server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, bottom), hand.x, at.getY() + 0.3D, hand.z, 24, 0.5D, 0.2D, 0.5D, 0.05D);
                server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, bottom), hand.x, surface, hand.z, 8, 0.4D, 0.1D, 0.4D, 0.05D);
            }
            server.sendParticles(ParticleTypes.SPLASH, hand.x, surface, hand.z, 24, 0.6D, 0.05D, 0.6D, 0.1D);
            server.sendParticles(ParticleTypes.BUBBLE, bill.x, at.getY() + 0.4D, bill.z, 10, 0.5D, 0.2D, 0.5D, 0.05D);
            dino.playSound(k % 2 == 0 ? SoundEvents.GENERIC_SPLASH : SoundEvents.GRAVEL_HIT, 0.35F, 0.6F + dino.getRandom().nextFloat() * 0.2F);
        }
        if (t == UP) {
            graze(server, at);
            server.sendParticles(ParticleTypes.FALLING_WATER, bill.x, surface + 1.2D, bill.z, 16, 0.4D, 0.5D, 0.4D, 0.0D);
            if (dino.getRandom().nextFloat() < 0.4F && server.getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT)) {
                Vec3 out = dino.position().subtract(bill).normalize().scale(0.08D);
                ItemEntity item = new ItemEntity(server, bill.x, surface + 0.3D, bill.z, new ItemStack(find()), out.x, 0.2D, out.z);
                item.setDefaultPickUpDelay();
                server.addFreshEntity(item);
            }
        } else if (t == SWALLOW) {
            Vec3 mouth = dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(dino.getBbWidth() * 1.8D)).add(0.0D, dino.getBbHeight() * 0.95D, 0.0D);
            server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.SEAGRASS)), mouth.x, mouth.y, mouth.z, 8, 0.2D, 0.2D, 0.2D, 0.03D);
            dino.playSound(SoundEvents.GENERIC_EAT, 0.8F, 0.6F);
            dino.feed(MEAL);
        }
    }

    /** Pulls up the water plant in front of the bill. */
    private void graze(ServerLevel server, BlockPos at) {
        if (!server.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return;
        for (BlockPos p : BlockPos.betweenClosed(at.offset(-1, 0, -1), at.offset(1, 0, 1))) {
            BlockState s = server.getBlockState(p);
            if (s.is(Blocks.SEAGRASS) || s.is(Blocks.TALL_SEAGRASS)) {
                server.destroyBlock(p.immutable(), false, dino);
                dino.feed(MEAL * 0.5F);
                return;
            }
        }
    }

    /** What the bottom gives up. */
    private Item find() {
        int r = dino.getRandom().nextInt(100);
        if (r < 34) return Items.CLAY_BALL;
        if (r < 54) return Items.SEAGRASS;
        if (r < 70) return Items.COD;
        if (r < 82) return Items.FLINT;
        if (r < 91) return Items.STICK;
        if (r < 97) return Items.BONE;
        return Items.NAUTILUS_SHELL;
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_DREDGE) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        readyAt = dino.tickCount + (raking > 0 ? 500 : 100);
        stand = null;
    }
}
