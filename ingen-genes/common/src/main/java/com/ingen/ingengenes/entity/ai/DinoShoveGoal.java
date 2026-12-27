package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.vehicle.AbstractMinecart;
import net.minecraft.world.level.block.BaseRailBlock;
import net.minecraft.world.level.block.PoweredRailBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.RailShape;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;

/**
 * Pushes with the flat of its skull (Homalocephale, NewDinos.shoves). A cart that stands on rails with a player in it is something to measure its
 * strength on: it walks round behind it, on the side the player looks away from, sets its head against it, runs for eight seconds and lets go with a
 * butt that keeps the cart rolling for about a hundred blocks. It stops at a powered rail without power, as every cart does, and at anything in the way.
 * Fact: the roof of the skull was flat and thick. Hypothesis: two of them pushed head against head as marine iguanas do (DinoLockGoal). The cart is made up.
 */
public class DinoShoveGoal extends Goal {
    private static final double SEE = 12.0D;
    /** Blocks from the middle of a cart to its end. */
    private static final double CART = 0.62D;
    private static final int WALK = 240, PUSH = 160;
    /** Ticks from the start of the attack clip to the blow. */
    private static final int BLOW = 6;
    private static final double PACE = 0.25D;
    /** What the butt leaves in the cart. It rolls at its own top speed until this is used up. */
    private static final double SWING = 1.0D;
    private static final int REST = 600;

    private enum Part { WALK, PUSH, BUTT, ASIDE }

    private final BaseDinoEntity dino;
    @Nullable
    private AbstractMinecart cart;
    private Part part = Part.WALK;
    private Vec3 way = Vec3.ZERO;
    private Vec3 last = Vec3.ZERO;
    private int ticks, stuck, readyAt;

    public DinoShoveGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.8F && dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld()
                && !dino.isInWater() && !dino.isPassenger() && !dino.isVehicle() && !dino.isLeashed() && !dino.isInLove() && dino.hurtTime == 0 && dino.socialPartner() == null;
    }

    @Nullable
    private static Player rider(AbstractMinecart c) {
        return c.getFirstPassenger() instanceof Player p && p.isAlive() ? p : null;
    }

    // ------------------------------------------------------------------ rails
    @Nullable
    private static BlockState rail(AbstractMinecart c) {
        BlockPos at = c.blockPosition();
        BlockState s = c.level().getBlockState(at.below());
        if (s.getBlock() instanceof BaseRailBlock) return s;
        s = c.level().getBlockState(at);
        return s.getBlock() instanceof BaseRailBlock ? s : null;
    }

    /** A golden rail without power holds a cart: that is a station. */
    private static boolean brake(BlockState rail) {
        return rail.getBlock() instanceof PoweredRailBlock && rail.is(net.minecraft.world.level.block.Blocks.POWERED_RAIL) && !rail.getValue(PoweredRailBlock.POWERED);
    }

    /** The one of the two ends of this piece of rail that lies more in the direction the player looks. */
    private static Vec3 ahead(BlockState rail, Player p) {
        RailShape shape = rail.getValue(((BaseRailBlock) rail.getBlock()).getShapeProperty());
        Vec3 north = new Vec3(0, 0, -1), south = new Vec3(0, 0, 1), east = new Vec3(1, 0, 0), west = new Vec3(-1, 0, 0);
        Vec3 a, b;
        switch (shape) {
            case EAST_WEST, ASCENDING_EAST, ASCENDING_WEST -> { a = east; b = west; }
            case SOUTH_EAST -> { a = south; b = east; }
            case SOUTH_WEST -> { a = south; b = west; }
            case NORTH_WEST -> { a = north; b = west; }
            case NORTH_EAST -> { a = north; b = east; }
            default -> { a = north; b = south; }
        }
        Vec3 look = Vec3.directionFromRotation(0.0F, p.getYRot());
        return look.dot(a) >= look.dot(b) ? a : b;
    }

    // ------------------------------------------------------------------ goal
    @Override
    public boolean canUse() {
        if (dino.tickCount < readyAt || dino.hunger() >= 85.0F || !fit() || dino.getRandom().nextInt(reducedTickDelay(10)) != 0) return false;
        List<AbstractMinecart> all = dino.level().getEntitiesOfClass(AbstractMinecart.class, dino.getBoundingBox().inflate(SEE, 4.0D, SEE), this::waits);
        cart = all.stream().min(Comparator.comparingDouble(dino::distanceToSqr)).orElse(null);
        return cart != null;
    }

    private boolean waits(AbstractMinecart c) {
        Player p = rider(c);
        BlockState r = rail(c);
        if (p == null || r == null || p == dino.getLastHurtByMob() || c.getDeltaMovement().horizontalDistanceSqr() > 0.0025D) return false;
        for (BaseDinoEntity m : DinoSenses.mates(dino, SEE * 2.0D)) if (m.dinoAction() == DinoAnimations.ACT_SHOVE && m.distanceToSqr(c) < SEE * SEE) return false; // one at a time
        return dino.getSensing().hasLineOfSight(c);
    }

    @Override
    public boolean canContinueToUse() {
        if (cart == null || cart.isRemoved() || !fit()) return false;
        if (part == Part.BUTT) return true;
        if (part == Part.ASIDE) return ticks < 30;
        if (part == Part.WALK && cart.getDeltaMovement().horizontalDistanceSqr() > 0.01D) return false; // another one was faster, or it rolls by itself
        return rider(cart) != null && rail(cart) != null && ticks < (part == Part.WALK ? WALK : PUSH + 1);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        next(Part.WALK);
        stuck = 0;
        Player p = rider(cart);
        dino.setEatingFrom(null);
        dino.callSound();
        if (p != null) p.displayClientMessage(Component.translatable("message.ingen_genes.shove.start", dino.getDisplayName()), true);
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_SHOVE) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        cart = null;
        readyAt = dino.tickCount + REST;
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
    }

    private double gap() {
        return NewDinos.shoves(dino.speciesId()) * dino.getAgeScale() * dino.getScale() + CART;
    }

    @Override
    public void tick() {
        ticks++;
        if (cart == null) return;
        switch (part) {
            case WALK -> walk();
            case PUSH -> push();
            case BUTT -> butt();
            case ASIDE -> aside();
        }
    }

    /** Round to the back of the cart; the player still chooses the way with a look. */
    private void walk() {
        Player p = rider(cart);
        BlockState r = rail(cart);
        if (p == null || r == null) return;
        way = ahead(r, p);
        Vec3 side = new Vec3(-way.z, 0.0D, way.x), off = dino.position().subtract(cart.position()).multiply(1.0D, 0.0D, 1.0D);
        double along = off.dot(way), across = off.dot(side);
        Vec3 behind = cart.position().subtract(way.scale(gap() + 0.35D));
        dino.getLookControl().setLookAt(cart, 30.0F, 30.0F);
        if (along < -gap() * 0.7D && Math.abs(across) < 0.3D && off.length() < gap() + 0.9D) {
            face(12.0F);
            if (Math.abs(Mth.wrapDegrees(dino.getYRot() - yaw())) > 10.0F) return;
            dino.getNavigation().stop();
            dino.setDinoAction(DinoAnimations.ACT_SHOVE);
            dino.playSound(SoundEvents.WOOD_HIT, 1.0F, 0.7F);
            last = cart.position();
            next(Part.PUSH);
            return;
        }
        Vec3 to = along > -gap() * 0.7D ? cart.position().subtract(way.scale(gap() + 0.6D)).add(side.scale(across >= 0.0D ? 1.5D : -1.5D)) : behind; // round it, not through it
        if (dino.position().distanceToSqr(to) < 9.0D) {
            dino.getNavigation().stop();
            dino.getMoveControl().setWantedPosition(to.x, dino.getY(), to.z, DinoSpecies.STROLL_MULT * 1.3D);
        } else if (ticks % 10 == 1) {
            dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 1.6D);
        }
    }

    private float yaw() {
        return (float) (Mth.atan2(way.z, way.x) * Mth.RAD_TO_DEG) - 90.0F;
    }

    private void face(float step) {
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw(), step));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
    }

    /** The way the cart takes by itself round the bends; false when it came back at it. */
    private boolean follow() {
        Vec3 v = cart.getDeltaMovement().multiply(1.0D, 0.0D, 1.0D);
        if (v.lengthSqr() < 1.0E-4D) return true;
        v = v.normalize();
        if (v.dot(way) < -0.3D) return false;
        way = v;
        return true;
    }

    /** Keeps the flat of the skull on the end of the cart. */
    private void close(double factor) {
        Vec3 v = cart.position().subtract(way.scale(gap())).subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D).scale(factor);
        if (v.lengthSqr() > 0.2D) v = v.normalize().scale(0.45D);
        dino.setDeltaMovement(v.x, dino.getDeltaMovement().y, v.z);
        dino.hasImpulse = true;
        face(14.0F);
    }

    private void push() {
        BlockState r = rail(cart);
        double moved = cart.position().subtract(last).horizontalDistance();
        last = cart.position();
        stuck = ticks > 12 && moved < 0.03D ? stuck + 1 : 0;
        double off = cart.position().subtract(dino.position()).horizontalDistance();
        if (!follow() || stuck > 10 || off > gap() + 2.5D || r == null || brake(r)) { // a wall, the end of the line, a station, or it has lost it
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            next(Part.ASIDE);
            return;
        }
        double speed = Math.min(PACE, 0.05D + ticks * 0.008D);
        cart.setDeltaMovement(way.x * speed, cart.getDeltaMovement().y, way.z * speed);
        cart.hasImpulse = true;
        close(0.6D);
        if (ticks % 8 == 0) dust(4);
        if (ticks >= PUSH) {
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
            next(Part.BUTT);
        }
    }

    private void butt() {
        if (ticks > 18) {
            next(Part.ASIDE);
            return;
        }
        if (ticks > BLOW) {
            dino.setDeltaMovement(dino.getDeltaMovement().multiply(0.6D, 1.0D, 0.6D));
            return;
        }
        follow();
        close(0.6D);
        if (ticks < BLOW) return;
        cart.setDeltaMovement(way.x * SWING, cart.getDeltaMovement().y, way.z * SWING);
        cart.hasImpulse = true;
        dino.playSound(SoundEvents.GOAT_RAM_IMPACT, 1.2F, 1.0F);
        dust(16);
    }

    /** Off the rails: the line may be a ring, and the cart comes back. */
    private void aside() {
        if (ticks > 1) return;
        Vec3 side = new Vec3(-way.z, 0.0D, way.x);
        for (int s = -1; s <= 1; s += 2) {
            Vec3 to = dino.position().add(side.scale(2.2D * s)).subtract(way.scale(0.4D));
            BlockPos at = BlockPos.containing(to.x, dino.getY() + 0.2D, to.z);
            if (!DinoSenses.firm(dino.level(), at) || dino.level().getBlockState(at).getBlock() instanceof BaseRailBlock) continue;
            dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 1.6D);
            return;
        }
    }

    private void dust(int n) {
        BlockState ground = dino.level().getBlockState(dino.blockPosition().below());
        if (dino.level() instanceof ServerLevel server && !ground.isAir()) server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), dino.getX(), dino.getY() + 0.1D, dino.getZ(), n, 0.2D, 0.02D, 0.2D, 0.05D);
    }
}
