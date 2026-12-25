package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * Opens wooden doors and fence gates at night (NewDinos.outwits): it hears prey that it cannot get at, looks for the way in, walks up,
 * tilts its head at the latch, feels along it with both hands and pushes; then it hunts, and its mates come in behind it. Now and then
 * it opens a door only to look what is inside. Iron doors keep it out, and so does the rule mobGriefing.
 * Fact: hands that could take hold of things, large eyes that look partly forward, a large brain. Guess: the rest.
 */
public class DinoOutwitGoal extends Goal {
    private static final double HEARS = 18.0D;
    private static final float HUNGRY = 40.0F;
    /** Tick of the "fiddle" animation at which the door gives way, and its length. */
    private static final int PUSH = 33;
    private static final int DONE = 40;
    private static final int LOOKS = 90;

    private enum Step { WALK, FIDDLE, LOOK }

    private final BaseDinoEntity dino;
    @Nullable
    private LivingEntity prey;
    @Nullable
    private BlockPos door;
    @Nullable
    private BlockPos stand;
    private Step step = Step.WALK;
    private int ticks;
    private int readyAt;

    public DinoOutwitGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean free() {
        LivingEntity target = dino.getTarget();
        if (target != null && (target == dino.getLastHurtByMob() || !DinoSenses.isPrey(dino, target))) return false; // a fight comes first
        return !dino.isDinoSleeping() && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isHeld()
                && !dino.isPassenger() && !dino.isLeashed();
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < readyAt || dino.growth() < 0.75F || !dino.level().isNight() || !free()) return false;
        if (dino.getRandom().nextInt(reducedTickDelay(dino.getTarget() == null ? 40 : 10)) != 0 || !dino.level().getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return false;
        prey = null;
        door = null;
        if (dino.hunger() >= HUNGRY && dino.huntCooldown() <= 0) {
            List<LivingEntity> near = dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(HEARS, 5.0D, HEARS), e -> DinoSenses.isPrey(dino, e));
            near.sort((a, b) -> Double.compare(dino.distanceToSqr(a), dino.distanceToSqr(b)));
            for (int i = 0; i < Math.min(3, near.size()) && door == null; i++) {
                LivingEntity e = near.get(i);
                Path way = dino.getNavigation().createPath(e, 1);
                if (way != null && way.canReach()) return false; // nothing in the way: an ordinary hunt
                if (findDoor(e.blockPosition(), 8)) prey = e;
            }
        }
        if (door == null && dino.getTarget() == null && dino.getRandom().nextInt(30) == 0) findDoor(dino.blockPosition(), 10); // only curious
        if (door == null) readyAt = dino.tickCount + 60;
        return door != null;
    }

    private static boolean shut(BlockState s) {
        if (s.getBlock() instanceof FenceGateBlock) return !s.getValue(FenceGateBlock.OPEN);
        return s.getBlock() instanceof DoorBlock d && s.is(BlockTags.WOODEN_DOORS) && d.type().canOpenByHand()
                && s.getValue(DoorBlock.HALF) == DoubleBlockHalf.LOWER && !s.getValue(DoorBlock.OPEN);
    }

    /** The nearest shut door around that place with a free spot in front of it that the animal can walk to. */
    private boolean findDoor(BlockPos around, int radius) {
        BlockPos best = null;
        BlockPos bestStand = null;
        for (BlockPos p : BlockPos.betweenClosed(around.offset(-radius, -2, -radius), around.offset(radius, 2, radius))) {
            BlockState s = dino.level().getBlockState(p);
            if (!shut(s) || best != null && best.distSqr(dino.blockPosition()) <= p.distSqr(dino.blockPosition())) continue;
            Direction f = s.getValue(s.getBlock() instanceof DoorBlock ? DoorBlock.FACING : FenceGateBlock.FACING);
            BlockPos a = p.relative(f);
            BlockPos b = p.relative(f.getOpposite());
            BlockPos spot = a.distSqr(dino.blockPosition()) <= b.distSqr(dino.blockPosition()) ? a : b;
            if (DinoSenses.mates(dino, 16.0D).stream().anyMatch(m -> m.distanceToSqr(Vec3.atBottomCenterOf(spot)) < 2.5D && m.distanceToSqr(Vec3.atBottomCenterOf(spot)) < dino.distanceToSqr(Vec3.atBottomCenterOf(spot)))) continue; // a mate is already at it
            Path way = dino.getNavigation().createPath(spot, 0);
            if (way == null || !way.canReach()) continue;
            best = p.immutable();
            bestStand = spot.immutable();
        }
        door = best;
        stand = bestStand;
        return best != null;
    }

    @Override
    public boolean canContinueToUse() {
        if (door == null || stand == null || !free()) return false;
        return step == Step.LOOK ? ticks < LOOKS : step == Step.FIDDLE ? ticks < DONE : ticks < 300 && shut(dino.level().getBlockState(door));
    }

    @Override
    public void start() {
        enter(Step.WALK);
    }

    private void enter(Step next) {
        step = next;
        ticks = 0;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (door == null || stand == null) return;
        ticks++;
        Vec3 latch = Vec3.atCenterOf(door);
        dino.getLookControl().setLookAt(latch.x, latch.y + 0.4D, latch.z, 30.0F, 30.0F);
        switch (step) {
            case WALK -> {
                Vec3 to = Vec3.atBottomCenterOf(stand);
                double off = dino.position().subtract(to).horizontalDistanceSqr();
                if (off < 0.36D || off < 1.7D && ticks > 80) { // somebody else may stand on the very spot
                    dino.getNavigation().stop();
                    if (turn(latch) < 12.0F) {
                        enter(Step.FIDDLE);
                        dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.FIDDLE);
                    }
                } else if (ticks % 10 == 1) {
                    dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 1.2D);
                    if (dino.getNavigation().isDone()) dino.getMoveControl().setWantedPosition(to.x, to.y, to.z, DinoSpecies.STROLL_MULT); // the last half block
                }
            }
            case FIDDLE -> {
                dino.getNavigation().stop();
                turn(latch);
                if (ticks > 10 && ticks < PUSH && ticks % 6 == 0) dino.playSound(SoundEvents.WOOD_HIT, 0.4F, 1.6F);
                if (ticks == PUSH) open();
                if (ticks >= DONE - 1) {
                    if (prey != null && prey.isAlive()) inside();
                    else enter(Step.LOOK);
                }
            }
            case LOOK -> {
                Vec3 in = latch.add(latch.subtract(Vec3.atCenterOf(stand)).scale(1.0D));
                if (ticks == 1) dino.getNavigation().moveTo(in.x, door.getY(), in.z, DinoSpecies.STROLL_MULT);
                if (dino.getNavigation().isDone()) dino.setDinoAction(DinoAnimations.ACT_ALERT);
            }
        }
    }

    /** Turns to the door and says how far off it still is. */
    private float turn(Vec3 to) {
        Vec3 d = to.subtract(dino.position());
        float yaw = (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 12.0F));
        dino.yBodyRot = dino.getYRot();
        return Math.abs(Mth.wrapDegrees(yaw - dino.getYRot()));
    }

    private void open() {
        BlockState s = dino.level().getBlockState(door);
        if (!shut(s)) return;
        if (s.getBlock() instanceof DoorBlock d) {
            d.setOpen(dino, dino.level(), s, door, true); // with its sound
            return;
        }
        // like a player, it swings the gate away from itself
        Direction away = Direction.getNearest(door.getX() - stand.getX(), 0, door.getZ() - stand.getZ());
        dino.level().setBlock(door, s.setValue(FenceGateBlock.OPEN, true).setValue(FenceGateBlock.FACING, away), 10);
        dino.level().playSound(null, door, SoundEvents.FENCE_GATE_OPEN, SoundSource.BLOCKS, 1.0F, 0.9F + dino.getRandom().nextFloat() * 0.1F);
        dino.level().gameEvent(dino, GameEvent.BLOCK_OPEN, door);
    }

    /** The way is free: it goes in, and its mates after it. */
    private void inside() {
        LivingEntity target = prey;
        for (BaseDinoEntity mate : DinoSenses.mates(dino, 16.0D)) {
            if (mate.getTarget() == null && mate.growth() >= 0.5F && !mate.isDinoSleeping() && mate.hunger() >= HUNGRY * 0.5F) mate.setTarget(target);
        }
        dino.setTarget(target);
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_ALERT) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        readyAt = dino.tickCount + (step == Step.WALK ? 200 : 600);
        prey = null;
        door = null;
        stand = null;
    }
}
