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
import net.minecraft.world.entity.animal.Dolphin;
import net.minecraft.world.entity.animal.WaterAnimal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.Comparator;
import java.util.EnumSet;

/**
 * Fishes the way egrets do (Austroraptor, NewDinos.stirs): wades slowly into shallow water, stops with the head low over it and shakes
 * a foot in the mud (ACT_STIR). Whatever hides there bolts, past the waiting jaws, and the neck shoots down ("catch" animation).
 * After two or three tries it moves a few steps on. With hungry young of its kind on the bank the fish is theirs.
 */
public class DinoStirGoal extends Goal {
    /** How far the snout enters the water in front of the hips, and the stirring foot, in widths of the body. */
    private static final double SNOUT = 2.0D;
    private static final double FOOT = 0.55D;
    private static final int WALK = 600;
    /** Length of the "stir" animation in ticks: one foot in the first half, the other in the second. */
    private static final int ROUND = 120;
    /** Ticks into the "catch" animation: jaws shut, fish swallowed, end. */
    private static final int SHUT = 8;
    private static final int SWALLOW = 22;
    private static final int END = 32;
    private static final float MEAL = 24.0F;
    private static final int PATIENCE = 2400;

    private final BaseDinoEntity dino;
    @Nullable
    private Vec3 stand;
    private float yaw;
    private int walking;
    private int stirring;
    private int tries;
    private int nextTry;
    private int strike;
    private int total;
    private boolean caught;
    private int readyAt;

    public DinoStirGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld()
                && !dino.isPassenger() && !dino.isLeashed() && dino.hurtTime == 0;
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < readyAt || !calm()) return false;
        if (dino.getRandom().nextInt(reducedTickDelay(40)) != 0) return false;
        return (dino.hunger() >= 35.0F || hungryYoung() != null) && findPlace(18, 80);
    }

    /** The nearest of the places tried where it can stand in the water with open water under its snout. */
    private boolean findPlace(int range, int tried) {
        Vec3 from = dino.position(), found = null;
        double best = Double.MAX_VALUE;
        for (int i = 0; i < tried; i++) {
            BlockPos at = dino.blockPosition().offset(dino.getRandom().nextInt(range * 2 + 1) - range, 0, dino.getRandom().nextInt(range * 2 + 1) - range);
            for (int dy = 2; dy >= -4; dy--) {
                BlockPos top = at.above(dy);
                if (!isWater(top) || !dino.level().getBlockState(top.above()).isAir()) continue;
                BlockPos floor = top;
                while (isWater(floor.below()) && top.getY() - floor.getY() < 2) floor = floor.below();
                Vec3 s = Vec3.atBottomCenterOf(floor);
                double d = from.distanceToSqr(s);
                if (d < best && d > 2.0D && DinoWadeGoal.stands(dino, top.getY() - floor.getY() + 0.9D)
                        && footing(floor)) {
                    int first = dino.getRandom().nextInt(8);
                    for (int k = 0; k < 8; k++) {
                        float turn = (first + k) * 45.0F;
                        Vec3 snout = s.add(Vec3.directionFromRotation(0.0F, turn).scale(dino.getBbWidth() * SNOUT));
                        if (!isWater(BlockPos.containing(snout.x, top.getY() + 0.5D, snout.z)) || !isWater(BlockPos.containing(s.lerp(snout, 0.5D)).atY(top.getY()))) continue;
                        best = d;
                        found = s;
                        yaw = turn;
                        break;
                    }
                }
                break;
            }
        }
        if (found == null) return false;
        stand = found;
        return true;
    }

    /** Firm bottom, and water all round it, or it would come to rest on the edge of the bank. */
    private boolean footing(BlockPos floor) {
        int r = Mth.ceil(dino.getBbWidth() * 0.5D - 0.5D);
        for (BlockPos p : BlockPos.betweenClosed(floor.offset(-r, 0, -r), floor.offset(r, 0, r))) if (!isWater(p)) return false;
        return dino.level().getBlockState(floor.below()).isFaceSturdy(dino.level(), floor.below(), Direction.UP);
    }

    private boolean isWater(BlockPos pos) {
        return dino.level().getFluidState(pos).is(FluidTags.WATER) && dino.level().getBlockState(pos).getCollisionShape(dino.level(), pos).isEmpty();
    }

    private Vec3 ahead(double widths) {
        return dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(dino.getBbWidth() * widths));
    }

    /** A young one of its kind close by that wants to be fed. */
    @Nullable
    private BaseDinoEntity hungryYoung() {
        if (dino.growth() < 0.9F) return null;
        return dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(14.0D, 5.0D, 14.0D),
                        o -> o != dino && o.getType() == dino.getType() && o.isAlive() && o.growth() < 0.6F && o.hunger() >= 30.0F && !o.isDinoSleeping()).stream()
                .min(Comparator.comparingDouble(o -> -o.hunger())).orElse(null);
    }

    @Override
    public void start() {
        walking = 0;
        total = 0;
        settle();
    }

    private void settle() {
        stirring = 0;
        strike = 0;
        tries = 0;
        caught = false;
        nextTry = pause();
    }

    private int pause() {
        return 70 + dino.getRandom().nextInt(110);
    }

    @Override
    public boolean canContinueToUse() {
        if (stand == null || !calm() || walking > WALK || total > PATIENCE) return false;
        if (strike > 0 || stirring == 0) return true;
        Player near = dino.level().getNearestPlayer(dino, 7.0D);
        if (near != null && !near.isSpectator() && near.isSprinting()) return false;
        return (dino.hunger() >= 10.0F || hungryYoung() != null) && dino.isInWater();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (stand == null) return;
        total++;
        if (stirring == 0) {
            walking++;
            double off = dino.position().subtract(stand).horizontalDistanceSqr();
            if (off > 0.15D) {
                boolean wet = dino.isInWater(); // slow high steps, so that the fish do not hear it coming
                if (dino.dinoAction() == (wet ? DinoAnimations.ACT_NONE : DinoAnimations.ACT_STALK)) dino.setDinoAction(wet ? DinoAnimations.ACT_STALK : DinoAnimations.ACT_NONE);
                double pace = DinoSpecies.STROLL_MULT * (wet ? 0.9D : 1.3D);
                if (off < 6.0D) { // the path ends some way short of the place: the last steps go straight
                    dino.getNavigation().stop();
                    dino.getMoveControl().setWantedPosition(stand.x, stand.y, stand.z, pace);
                } else if (walking % 20 == 1 && !dino.getNavigation().moveTo(stand.x, stand.y, stand.z, pace)) walking = WALK + 1;
                else dino.getNavigation().setSpeedModifier(pace);
                return;
            }
        }
        dino.getNavigation().stop();
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 4.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        if (stirring == 0 && Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) > 5.0F) return;
        if (dino.dinoAction() == DinoAnimations.ACT_STALK) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setDinoAction(DinoAnimations.ACT_STIR);
        if (!(dino.level() instanceof ServerLevel server)) return;
        if (strike > 0) {
            strikeOn(server);
            return;
        }
        if (tries >= 3) { // nothing more here: a few steps on
            walking = 0;
            if (findPlace(6, 40)) settle();
            else tries = 0;
            return;
        }
        shake(server, stirring % ROUND);
        stirring++;
        if (stirring > 30 && (fish(1.5D) != null || stirring >= nextTry)) {
            strike = 1;
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CATCH);
        }
    }

    /** Mud and bubbles rise from the foot; the fish near by bolt, most of them forward, where the snout waits. */
    private void shake(ServerLevel server, int t) {
        int half = t % (ROUND / 2);
        if (half < 8 || half > 50 || half % 6 != 0) return;
        Vec3 side = Vec3.directionFromRotation(0.0F, dino.getYRot() + (t < ROUND / 2 ? -90.0F : 90.0F)).scale(dino.getBbWidth() * 0.17D);
        Vec3 foot = ahead(FOOT + 0.3D).add(side);
        BlockState bottom = server.getBlockState(BlockPos.containing(foot).below());
        if (!bottom.isAir() && bottom.getFluidState().isEmpty()) server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, bottom), foot.x, foot.y + 0.2D, foot.z, 10, 0.3D, 0.1D, 0.3D, 0.05D);
        server.sendParticles(ParticleTypes.BUBBLE, foot.x, foot.y + 0.3D, foot.z, 6, 0.25D, 0.15D, 0.25D, 0.04D);
        server.sendParticles(ParticleTypes.SPLASH, foot.x, surface(foot) + 0.05D, foot.z, 5, 0.2D, 0.02D, 0.2D, 0.05D);
        if (half % 12 == 0) dino.playSound(SoundEvents.GENERIC_SWIM, 0.25F, 1.2F + dino.getRandom().nextFloat() * 0.3F);
        Vec3 snout = ahead(SNOUT);
        for (WaterAnimal f : server.getEntitiesOfClass(WaterAnimal.class, new AABB(foot, foot).inflate(5.0D, 2.0D, 5.0D), this::edible)) {
            Vec3 way = snout.add((dino.getRandom().nextDouble() - 0.5D) * 2.0D, 0.3D, (dino.getRandom().nextDouble() - 0.5D) * 2.0D).subtract(f.position());
            f.setDeltaMovement(f.getDeltaMovement().scale(0.5D).add(way.normalize().scale(0.14D)));
            f.hasImpulse = true;
        }
    }

    private double surface(Vec3 at) {
        BlockPos p = BlockPos.containing(at);
        for (int i = 0; i < 3 && isWater(p.above()); i++) p = p.above();
        return p.getY() + 0.9D;
    }

    private boolean edible(WaterAnimal e) {
        return e.isAlive() && e.isInWater() && !e.hasCustomName() && !(e instanceof Dolphin) && e.getBbWidth() * e.getBbWidth() * e.getBbHeight() < 0.6D;
    }

    @Nullable
    private WaterAnimal fish(double r) {
        Vec3 at = ahead(SNOUT);
        return dino.level().getEntitiesOfClass(WaterAnimal.class, new AABB(at, at).inflate(r, 1.5D, r), this::edible).stream()
                .min(Comparator.comparingDouble(e -> e.distanceToSqr(at))).orElse(null);
    }

    private void strikeOn(ServerLevel server) {
        Vec3 at = ahead(SNOUT);
        if (strike == SHUT) {
            WaterAnimal fish = fish(1.9D);
            caught = fish != null || dino.getRandom().nextFloat() < 0.5F;
            if (fish != null) fish.discard(); // held by the small teeth, then swallowed whole
            double top = surface(at);
            server.sendParticles(ParticleTypes.SPLASH, at.x, top + 0.1D, at.z, 30, 0.3D, 0.1D, 0.3D, 0.1D);
            server.sendParticles(ParticleTypes.BUBBLE, at.x, top - 0.4D, at.z, 10, 0.3D, 0.2D, 0.3D, 0.05D);
            dino.playSound(SoundEvents.FISHING_BOBBER_SPLASH, 0.5F, 1.0F + dino.getRandom().nextFloat() * 0.3F);
        } else if (strike == SWALLOW && caught) {
            Vec3 mouth = ahead(1.7D).add(0.0D, dino.getBbHeight() * 1.1D, 0.0D);
            BaseDinoEntity young = hungryYoung();
            if (young != null) {
                toss(server, mouth, young);
            } else {
                server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.COD)), mouth.x, mouth.y, mouth.z, 8, 0.15D, 0.15D, 0.15D, 0.04D);
                dino.playSound(SoundEvents.GENERIC_EAT, 0.7F, 0.8F);
                dino.feed(MEAL);
            }
        }
        if (++strike > END) {
            strike = 0;
            caught = false;
            tries++;
            nextTry = stirring + pause();
        }
    }

    /** Throws the fish over to the young one, which eats it on the spot. */
    private void toss(ServerLevel server, Vec3 mouth, BaseDinoEntity young) {
        Vec3 to = young.position().add(0.0D, young.getBbHeight() * 0.6D, 0.0D);
        for (int i = 0; i <= 14; i++) {
            double f = i / 14.0D;
            Vec3 p = mouth.lerp(to, f).add(0.0D, Math.sin(Math.PI * f) * 1.2D, 0.0D);
            server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.COD)), p.x, p.y, p.z, 2, 0.04D, 0.04D, 0.04D, 0.0D);
        }
        young.getLookControl().setLookAt(dino);
        young.playSound(SoundEvents.GENERIC_EAT, 0.7F, 1.4F);
        young.feed(MEAL * 2.0F);
        dino.feed(MEAL * 0.2F);
        if (dino.getRandom().nextInt(6) == 0 && server.getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT)) { // now and then one falls beside it
            ItemEntity item = new ItemEntity(server, to.x, to.y, to.z, new ItemStack(Items.COD), 0.0D, 0.1D, 0.0D);
            item.setDefaultPickUpDelay();
            server.addFreshEntity(item);
        }
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_STIR || dino.dinoAction() == DinoAnimations.ACT_STALK) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        readyAt = dino.tickCount + (stirring > 0 ? 400 : 100);
        stand = null;
        strike = 0;
    }
}
