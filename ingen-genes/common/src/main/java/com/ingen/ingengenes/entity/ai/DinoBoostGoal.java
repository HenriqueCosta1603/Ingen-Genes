package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Lifts others on the hump of its nose (Gryposaurus, NewDinos.boosts). A player who touches it with an empty hand is put on top of the nearest
 * wall of two to four blocks; without a wall it just lifts them for a look around and sets them down again. It does the same for its young, so
 * that they reach the leaves. It lowers the nose, waits for whoever it is to step on, rears up on its hind legs and holds still at the top.
 * Fact: a hump of thick bone on the snout, rough on top, and it browsed up to about 4 m high; pushing rivals with the hump is an idea of those
 * who studied it. Guess: that it pushed up its young, as elephants help theirs with the head.
 */
public class DinoBoostGoal extends Goal {
    /** Ticks from the start of the "boost" clip: whoever wants to get off at the top does so, the leaves are eaten, the clip is over. */
    private static final int TOP = DinoAnimations.BLEND + 70, MEAL = DinoAnimations.BLEND + 48, END = DinoAnimations.BLEND + 118;
    /** Length of the clip in ticks and the place of the hump in it, 24 steps: blocks ahead of the feet, above them and to the left (measured on the model). */
    private static final float CLIP = 120.0F;
    private static final float[][] HUMP = {
            {2.90F, 0.77F, 0.00F}, {2.91F, 0.76F, 0.00F}, {2.93F, 0.76F, 0.00F}, {3.13F, 1.30F, 0.00F}, {3.35F, 2.37F, 0.00F}, {3.29F, 2.81F, 0.00F}, {3.20F, 3.22F, 0.00F}, {2.95F, 3.82F, 0.00F},
            {2.74F, 4.16F, 0.00F}, {2.75F, 4.16F, 0.00F}, {2.75F, 4.15F, 0.00F}, {2.74F, 4.16F, 0.02F}, {2.73F, 4.17F, 0.03F}, {2.73F, 4.17F, 0.01F}, {2.73F, 4.17F, -0.02F}, {2.73F, 4.17F, -0.03F},
            {2.73F, 4.17F, 0.00F}, {2.86F, 3.99F, 0.00F}, {3.16F, 3.34F, 0.00F}, {3.29F, 2.82F, 0.00F}, {3.35F, 2.39F, 0.00F}, {3.14F, 1.41F, 0.00F}, {2.90F, 0.78F, 0.00F}, {2.90F, 0.77F, 0.00F}, {2.90F, 0.77F, 0.00F}};
    /** Blocks from its feet to a wall that the bill just clears on the way up. */
    private static final double CLEAR = 3.65D;
    private static final int REACH = 6, WALK = 400, WAIT = 300;

    private enum Phase { GO, STOOP, LIFT, DONE }

    private final BaseDinoEntity dino;
    @Nullable
    private LivingEntity guest;
    @Nullable
    private Vec3 stand;
    /** Where the guest gets off at the top; null = it comes down with them. */
    @Nullable
    private Vec3 ledge;
    @Nullable
    private BlockPos leaves;
    private float yaw;
    private Phase phase = Phase.DONE;
    private int ticks;
    private int nextLook;

    public DinoBoostGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.nextLook = 200 + dino.getRandom().nextInt(400);
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    // ------------------------------------------------------------------ the nose as a step, on both sides
    public static boolean posed(BaseDinoEntity d) {
        return d.dinoAction() == DinoAnimations.ACT_STOOP || d.dinoAction() == DinoAnimations.ACT_BOOST;
    }

    /** Top of the hump; age = ticks since the pose began. */
    public static Vec3 hump(BaseDinoEntity d, int age) {
        float t = d.dinoAction() == DinoAnimations.ACT_BOOST ? Mth.clamp((age - DinoAnimations.BLEND) / CLIP, 0.0F, 1.0F) * 24.0F : 0.0F;
        int i = Math.min((int) t, 23);
        float f = t - i;
        float[] p = HUMP[i], q = HUMP[i + 1];
        double k = d.getAgeScale() * d.getScale();
        Vec3 ahead = Vec3.directionFromRotation(0.0F, d.yBodyRot), left = Vec3.directionFromRotation(0.0F, d.yBodyRot - 90.0F);
        return d.position().add(ahead.scale(Mth.lerp(f, p[0], q[0]) * k)).add(left.scale(Mth.lerp(f, p[2], q[2]) * k)).add(0.0D, Mth.lerp(f, p[1], q[1]) * k, 0.0D);
    }

    // ------------------------------------------------------------------ who asks
    private boolean calm() {
        return dino.isAlive() && dino.growth() >= 0.9F && dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld()
                && !dino.isPassenger() && !dino.isLeashed() && !dino.isInLove() && !dino.isInWater() && dino.hurtTime == 0;
    }

    /** An empty hand on its side. The second touch, while it waits, is the step onto the nose. */
    public boolean ask(Player player) {
        if (!calm()) return false;
        if (phase != Phase.DONE) {
            if (phase == Phase.STOOP && guest == player && ticks > DinoAnimations.BLEND + 8 && player.distanceToSqr(hump(dino, 0)) < 16.0D) mount();
            return guest == player;
        }
        if (dino.isVehicle() || player.isPassenger()) return false;
        guest = player;
        leaves = null;
        if (!findWall(player)) { // nothing to climb here: up and down on the spot
            ledge = null;
            stand = null;
            yaw = yawTo(player.position());
        }
        return true;
    }

    @Override
    public boolean canUse() {
        if (guest instanceof Player) { // asked
            if (calm()) return true;
            guest = null;
        }
        if (dino.tickCount < nextLook || !calm() || dino.isVehicle()) return false;
        nextLook = dino.tickCount + 200 + dino.getRandom().nextInt(200);
        for (BaseDinoEntity y : DinoSenses.mates(dino, 14.0D)) {
            if (y.growth() >= 0.4F || y.hunger() < 35.0F || y.isPassenger() || y.isLeashed() || y.isDinoSleeping() || y.isInWater() || y.getTarget() != null) continue;
            if (!findLeaves(y)) return false;
            guest = y;
            return true;
        }
        return false;
    }

    @Override
    public void start() {
        phase = Phase.GO;
        ticks = 0;
        dino.getNavigation().stop();
    }

    @Override
    public boolean canContinueToUse() {
        return phase != Phase.DONE && guest != null && guest.isAlive() && calm() && guest.level() == dino.level() && guest.distanceToSqr(dino) < 400.0D;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void stop() {
        if (guest != null && guest.getVehicle() == dino) down(null);
        if (posed(dino)) dino.setDinoAction(DinoAnimations.ACT_NONE);
        nextLook = dino.tickCount + (guest instanceof Player ? 400 : 2400);
        dino.getNavigation().stop();
        phase = Phase.DONE;
        guest = null;
        stand = null;
        ledge = null;
        leaves = null;
    }

    // ------------------------------------------------------------------ where
    private double size() {
        return dino.getAgeScale() * dino.getScale();
    }

    private boolean free(BlockPos p) {
        return dino.level().getBlockState(p).getCollisionShape(dino.level(), p).isEmpty() && dino.level().getFluidState(p).isEmpty();
    }

    private boolean fits(Vec3 at) {
        BlockPos feet = BlockPos.containing(at);
        return DinoSenses.firm(dino.level(), feet) && dino.level().noCollision(dino, dino.getDimensions(dino.getPose()).makeBoundingBox(at.x, at.y + 0.05D, at.z));
    }

    /** The nearest wall of two to four blocks with a place to stand on it and room for the animal in front of it. */
    private boolean findWall(Player player) {
        double size = size(), best = Double.MAX_VALUE;
        int highest = Mth.floor(4.15D * size);
        BlockPos o = player.blockPosition();
        for (BlockPos p : BlockPos.betweenClosed(o.offset(-REACH, -1, -REACH), o.offset(REACH, 1, REACH))) {
            double far = p.distToCenterSqr(player.position());
            if (far >= best || !DinoSenses.firm(dino.level(), p)) continue;
            for (Direction d : Direction.Plane.HORIZONTAL) {
                BlockPos wall = p.relative(d);
                if (free(wall) || free(wall.above())) continue; // one block it can jump itself
                int h = 2;
                while (h <= highest && !free(wall.above(h))) h++;
                if (h > highest || !free(wall.above(h + 1)) || !DinoSenses.firm(dino.level(), wall.above(h))) continue;
                boolean open = true;
                for (int i = 0; i <= h + 1 && open; i++) open = free(p.above(i));
                if (!open) continue;
                Vec3 face = Vec3.atBottomCenterOf(p).add(d.getStepX() * 0.5D, 0.0D, d.getStepZ() * 0.5D), at = face.subtract(d.getStepX() * CLEAR * size, 0.0D, d.getStepZ() * CLEAR * size);
                if (!fits(at)) continue;
                best = far;
                stand = at;
                yaw = d.toYRot();
                ledge = Vec3.atBottomCenterOf(wall.above(h));
            }
        }
        return best < Double.MAX_VALUE;
    }

    /** Leaves just above the head of the young one when it stands on the raised nose. */
    private boolean findLeaves(BaseDinoEntity young) {
        double size = size(), top = HUMP[12][1] * size, best = Double.MAX_VALUE;
        int low = Mth.floor(top + 0.3D), high = Mth.floor(top + young.getBbHeight() + 0.9D);
        BlockPos o = dino.blockPosition();
        for (BlockPos l : BlockPos.betweenClosed(o.offset(-12, low, -12), o.offset(12, high, 12))) {
            if (!dino.level().getBlockState(l).is(BlockTags.LEAVES)) continue;
            for (int k = 0; k < 8; k++) {
                double a = k * Math.PI / 4.0D;
                Vec3 to = new Vec3(Math.cos(a), 0.0D, Math.sin(a)), at = new Vec3(l.getX() + 0.5D, dino.getBlockY(), l.getZ() + 0.5D).subtract(to.scale((HUMP[12][0] + 0.5D) * size));
                double far = dino.distanceToSqr(at);
                if (far >= best || !fits(at)) continue;
                boolean open = true;
                for (int i = 0; i < 4 && open; i++) open = free(BlockPos.containing(at.add(to.scale(3.2D * size)).add(0.0D, i, 0.0D)));
                if (!open) continue; // the trunk is in the way
                best = far;
                stand = at;
                yaw = (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F;
                leaves = l.immutable();
            }
        }
        ledge = null;
        return best < Double.MAX_VALUE;
    }

    private float yawTo(Vec3 at) {
        return (float) (Mth.atan2(at.z - dino.getZ(), at.x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
    }

    // ------------------------------------------------------------------ what it does
    @Override
    public void tick() {
        if (guest == null) return;
        ticks++;
        switch (phase) {
            case GO -> go();
            case STOOP -> await();
            case LIFT -> lift();
            default -> { }
        }
    }

    private void next(Phase p, int action) {
        phase = p;
        ticks = 0;
        dino.setDinoAction(action);
    }

    private void still() {
        dino.getNavigation().stop();
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 5.0F));
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
    }

    /** The young one comes along to the foot of the nose. */
    private void call() {
        if (!(guest instanceof BaseDinoEntity y)) return;
        Vec3 to = stand == null ? hump(dino, 0) : stand.add(Vec3.directionFromRotation(0.0F, yaw).scale(HUMP[0][0] * size()));
        if (y.distanceToSqr(to.x, y.getY(), to.z) < 0.6D) y.getNavigation().stop();
        else if (y.distanceToSqr(to.x, y.getY(), to.z) < 9.0D) y.getMoveControl().setWantedPosition(to.x, y.getY(), to.z, DinoSpecies.STROLL_MULT * 1.6D);
        else if (ticks % 10 == 1) y.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 1.8D);
    }

    private void go() {
        if (phase == Phase.GO && ticks > WALK) {
            phase = Phase.DONE;
            return;
        }
        if (stand != null) {
            double off = dino.position().subtract(stand).horizontalDistanceSqr();
            if (off > 0.03D) {
                Vec3 way = stand.subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
                if (off < 1.0D && Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) < 100.0F) { // the last steps, already turning
                    still();
                    way = way.normalize().scale(Math.min(Math.sqrt(off), 0.07D));
                    dino.setDeltaMovement(way.x, dino.getDeltaMovement().y, way.z);
                } else if (off < 25.0D) { // the path ends some way short of the place
                    dino.getNavigation().stop();
                    dino.getMoveControl().setWantedPosition(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT * 1.3D);
                } else if (ticks % 20 == 1 && !dino.getNavigation().moveTo(stand.x, stand.y, stand.z, DinoSpecies.STROLL_MULT * 1.5D)) {
                    phase = Phase.DONE;
                }
                return;
            }
        }
        still();
        dino.setDeltaMovement(0.0D, Math.min(0.0D, dino.getDeltaMovement().y), 0.0D);
        if (Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) > 3.0F) return;
        next(Phase.STOOP, DinoAnimations.ACT_STOOP);
        if (guest instanceof Player p) p.displayClientMessage(Component.translatable("message.ingen_genes.boost.step", dino.getName()), true);
    }

    private void await() {
        still();
        dino.setDinoAction(DinoAnimations.ACT_STOOP);
        call();
        if (ticks < DinoAnimations.BLEND + 12) return;
        if (ticks == DinoAnimations.BLEND + 14) dino.playSound(SoundEvents.FOX_SNIFF, 0.9F, 0.5F);
        Vec3 nose = hump(dino, 0);
        double near = guest instanceof Player ? 1.15D : 1.3D;
        if (guest.distanceToSqr(nose.x, guest.getY(), nose.z) < near * near && Math.abs(guest.getY() - dino.getY()) < 1.5D && !guest.isShiftKeyDown()) mount();
        else if (ticks > WAIT) phase = Phase.DONE;
    }

    private void mount() {
        if (guest == null || !guest.startRiding(dino, true)) {
            phase = Phase.DONE;
            return;
        }
        next(Phase.LIFT, DinoAnimations.ACT_BOOST);
        dino.playSound(SoundEvents.CAMEL_STAND, 1.0F, 0.6F);
    }

    private void lift() {
        still();
        dino.setDeltaMovement(0.0D, Math.min(0.0D, dino.getDeltaMovement().y), 0.0D);
        dino.setDinoAction(DinoAnimations.ACT_BOOST);
        boolean up = guest.getVehicle() == dino;
        if (guest instanceof BaseDinoEntity y) y.hold(5);
        if (up && ticks == TOP && ledge != null) down(ledge);
        if (up && leaves != null && ticks >= MEAL && ticks < MEAL + 32 && ticks % 8 == 0) meal();
        if (ticks >= END) phase = Phase.DONE; // stop() sets down whoever is still on it
    }

    private void meal() {
        BlockState state = dino.level().getBlockState(leaves);
        if (!(dino.level() instanceof ServerLevel level) || !(guest instanceof BaseDinoEntity y) || !state.is(BlockTags.LEAVES)) return;
        Vec3 at = guest.position().add(0.0D, guest.getBbHeight(), 0.0D);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), at.x, at.y, at.z, 8, 0.2D, 0.15D, 0.2D, 0.05D);
        y.playSound(SoundEvents.GENERIC_EAT, 0.6F, 1.3F);
        y.feed(12.0F);
        if (ticks == MEAL || ticks < MEAL + 8) level.sendParticles(ParticleTypes.HEART, at.x, at.y + 0.4D, at.z, 1, 0.1D, 0.1D, 0.1D, 0.0D);
    }

    /** Off the nose: onto the wall, or onto the ground in front of it. */
    private void down(@Nullable Vec3 to) {
        LivingEntity g = guest;
        if (g == null) return;
        Vec3 at = to != null ? to : hump(dino, ticks);
        g.stopRiding();
        double y = to != null ? to.y : at.y < dino.getY() + 1.2D ? dino.getY() : at.y; // the nose is down: straight onto the ground
        if (!g.level().noCollision(g, g.getDimensions(g.getPose()).makeBoundingBox(at.x, y + 0.01D, at.z))) at = dino.position(); // something in the way: between its feet
        g.teleportTo(at.x, y, at.z);
        g.setDeltaMovement(Vec3.ZERO);
        g.fallDistance = 0.0F;
        if (to != null) dino.playSound(SoundEvents.FOX_SNIFF, 0.9F, 0.6F);
    }
}
