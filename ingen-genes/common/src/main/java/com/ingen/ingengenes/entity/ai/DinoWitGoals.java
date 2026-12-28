package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/** 2.0.77: the wits of a crow (ExtraGene.CROW_WIT): opens doors and fence gates, and brings things that lie about. The tricks are in ExtraTraits.tricks. */
public final class DinoWitGoals {
    private DinoWitGoals() {}

    private static boolean calm(BaseDinoEntity d) {
        return d.getTarget() == null && d.alarmTicks() <= 0 && !d.isDinoSleeping() && !d.isHeld() && !d.isLeashed() && !d.isPassenger() && !d.isVehicle() && !d.isInLove() && d.hurtTime == 0 && d.growth() >= 0.3F;
    }

    /** Opens what stands in its way while it goes somewhere, and now and then looks for a closed gate to try. A door of iron it cannot open. */
    public static class Gate extends Goal {
        private final BaseDinoEntity dino;
        private BlockPos gate;
        private Vec3 beyond;
        private int wait, ticks;
        private boolean open;

        public Gate(BaseDinoEntity dino) {
            this.dino = dino;
            this.wait = 400 + dino.getRandom().nextInt(800);
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        private static boolean shut(BlockState s) {
            return s.getBlock() instanceof FenceGateBlock && !s.getValue(FenceGateBlock.OPEN) || s.getBlock() instanceof DoorBlock d && !s.getValue(DoorBlock.OPEN) && d.type().canOpenByHand();
        }

        private void unlock(BlockPos p) {
            BlockState s = dino.level().getBlockState(p);
            if (s.getBlock() instanceof DoorBlock d) d.setOpen(dino, dino.level(), s, p, true);
            else if (s.getBlock() instanceof FenceGateBlock) {
                dino.level().setBlock(p, s.setValue(FenceGateBlock.OPEN, true), 10);
                dino.level().playSound(null, p, SoundEvents.FENCE_GATE_OPEN, SoundSource.BLOCKS, 1.0F, 1.0F);
            }
        }

        /** Whatever stands before its nose. */
        private void clear() {
            double r = dino.getBbWidth() * 0.5D + 0.9D;
            Vec3 f = Vec3.directionFromRotation(0.0F, dino.yBodyRot).scale(r);
            BlockPos at = BlockPos.containing(dino.position().add(f).add(0.0D, 0.2D, 0.0D));
            for (BlockPos p : BlockPos.betweenClosed(at.offset(-1, 0, -1), at.offset(1, 1, 1))) if (shut(dino.level().getBlockState(p))) unlock(p.immutable());
        }

        private boolean may() { return dino.level().getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING); }

        @Override
        public boolean canUse() {
            if (!may()) return false;
            if (dino.tickCount % 5 < 2 && dino.growth() >= 0.3F && !dino.isHeld() && !dino.isDinoSleeping() && (dino.getNavigation().isInProgress() || dino.getTarget() != null)) clear();
            if (--wait > 0) return false;
            wait = 200;
            if (!calm(dino)) return false;
            double best = Double.MAX_VALUE;
            gate = null;
            for (BlockPos p : BlockPos.betweenClosed(dino.blockPosition().offset(-10, -1, -10), dino.blockPosition().offset(10, 2, 10))) {
                double d = p.distToCenterSqr(dino.position());
                if (d < best && shut(dino.level().getBlockState(p))) {
                    best = d;
                    gate = p.immutable();
                }
            }
            return gate != null;
        }

        @Override
        public void start() {
            ticks = 0;
            open = false;
            BlockState s = dino.level().getBlockState(gate);
            Direction.Axis along = s.getValue(net.minecraft.world.level.block.HorizontalDirectionalBlock.FACING).getAxis();
            Vec3 mid = Vec3.atBottomCenterOf(gate), way = along == Direction.Axis.X ? new Vec3(1.0D, 0.0D, 0.0D) : new Vec3(0.0D, 0.0D, 1.0D);
            if (way.dot(mid.subtract(dino.position())) < 0.0D) way = way.scale(-1.0D);
            beyond = mid.add(way.scale(4.0D + dino.getBbWidth()));
        }

        @Override
        public boolean canContinueToUse() { return ticks < 400 && calm(dino) && !(open && dino.position().distanceToSqr(beyond) < 6.0D); }

        @Override
        public void tick() {
            ticks++;
            Vec3 mid = Vec3.atBottomCenterOf(gate);
            if (!open) {
                dino.getLookControl().setLookAt(mid.x, mid.y + 0.7D, mid.z);
                double near = dino.getBbWidth() * 0.5D + 1.6D;
                if (dino.position().subtract(mid).horizontalDistance() > near) {
                    if (ticks % 10 < 2) dino.getNavigation().moveTo(mid.x, mid.y, mid.z, DinoSpecies.STROLL_MULT * 1.3D);
                    return;
                }
                unlock(gate);
                dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
                open = true;
                ticks = 280;
            } else if (ticks % 10 < 2) dino.getNavigation().moveTo(beyond.x, beyond.y, beyond.z, DinoSpecies.STROLL_MULT * 1.3D);
        }

        @Override
        public void stop() {
            dino.getNavigation().stop();
            wait = 2400 + dino.getRandom().nextInt(2400);
        }
    }

    /** Takes a thing that lies on the ground in its mouth and lays it down before a player: the one who fed it, or the nearest. */
    public static class Fetch extends Goal {
        private static final double FAR = 14.0D;
        private final BaseDinoEntity dino;
        private ItemEntity thing;
        private Player to;
        private int wait = 60, ticks, bite;

        public Fetch(BaseDinoEntity dino) {
            this.dino = dino;
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        private Player receiver() {
            Player f = dino.traits() == null ? null : dino.traits().friend();
            return f != null ? f : dino.level().getNearestPlayer(dino.getX(), dino.getY(), dino.getZ(), 24.0D, EntitySelector.NO_SPECTATORS);
        }

        @Override
        public boolean requiresUpdateEveryTick() { return true; }

        @Override
        public boolean canUse() {
            if (--wait > 0) return false;
            wait = 20;
            if (!calm(dino)) return false;
            to = receiver();
            if (to == null) return false;
            if (!dino.gift().isEmpty()) return true;
            thing = null;
            double best = FAR * FAR;
            for (ItemEntity e : dino.level().getEntitiesOfClass(ItemEntity.class, dino.getBoundingBox().inflate(FAR, 3.0D, FAR), e -> e.isAlive() && e.onGround() && !e.isInWater() && !e.hasPickUpDelay() && !e.getTags().contains("InGenGiven") && !dino.isFood(e.getItem()))) {
                double d = dino.distanceToSqr(e);
                if (d < best) {
                    best = d;
                    thing = e;
                }
            }
            return thing != null;
        }

        @Override
        public boolean canContinueToUse() { return ticks < 500 && calm(dino) && to != null && to.isAlive() && (!dino.gift().isEmpty() || thing != null && thing.isAlive()); }

        @Override
        public void start() { ticks = bite = 0; }

        @Override
        public void tick() {
            ticks++;
            double half = dino.getBbWidth() * 0.5D;
            if (dino.gift().isEmpty()) {
                if (thing == null) return; // just given, the goal ends on the next check
                dino.getLookControl().setLookAt(thing, 30.0F, 40.0F);
                double far = dino.position().subtract(thing.position()).horizontalDistance();
                if (bite == 0 && far > half + 0.8D && !(ticks > 5 && far < half + 2.4D && dino.getNavigation().isDone())) { // it stops as soon as its body is near enough
                    if (ticks % 10 == 1) dino.getNavigation().moveTo(thing.getX(), thing.getY(), thing.getZ(), DinoSpecies.STROLL_MULT * 1.6D);
                    return;
                }
                dino.getNavigation().stop();
                if (bite++ == 0) dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
                if (bite < 9) return;
                dino.setGift(thing.getItem().copy());
                thing.discard();
                thing = null;
                ticks = 0;
                dino.playSound(SoundEvents.ITEM_PICKUP, 0.6F, 0.8F);
                return;
            }
            dino.getLookControl().setLookAt(to, 20.0F, 20.0F);
            if (dino.distanceTo(to) > half + 2.2D) {
                if (ticks % 10 == 1) dino.getNavigation().moveTo(to, DinoSpecies.STROLL_MULT * 1.8D);
                return;
            }
            ItemEntity e = dino.spawnAtLocation(dino.gift(), dino.getBbHeight() * 0.5F);
            dino.setGift(net.minecraft.world.item.ItemStack.EMPTY);
            if (e != null) {
                e.addTag("InGenGiven"); // not fetched again
                e.setDeltaMovement(to.position().subtract(dino.position()).normalize().scale(0.2D).add(0.0D, 0.15D, 0.0D));
            }
        }

        @Override
        public void stop() {
            dino.getNavigation().stop();
            if (!dino.gift().isEmpty() && ticks >= 500) dino.dropGift();
            thing = null;
            wait = 100;
        }
    }
}
