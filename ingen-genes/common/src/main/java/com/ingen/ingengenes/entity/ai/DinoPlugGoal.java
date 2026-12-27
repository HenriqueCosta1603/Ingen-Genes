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
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * A living door (Polacanthus, NewDinos.plugs). When it gets dark it looks for the open way into a shelter where a player, a villager or an animal is, stands in it
 * with the lid of bone over its hips to the outside and stays until morning. Nothing gets past it; what bites or shoots at the lid does it no harm, and what presses
 * against it is thrown out by a blow of the hips, harder still if there is a roof to be crushed against. A click with an empty hand and it steps aside.
 * Fact: one solid shield over the hips (Hulke 1887, Blows 1987). Guess: the behaviour, after wombats, which shut their burrow with an armoured rump and crush what pushes in.
 */
public class DinoPlugGoal extends Goal {
    /** Length of the slam clip in ticks and the tick of the blow. The clip starts after a short blend. */
    private static final int LENGTH = DinoAnimations.BLEND + 22, HIT = DinoAnimations.BLEND + 7;
    private static final int RANGE = 14;
    private static final double RUN_UP = 3.6D;

    private enum Phase { GO, BACK_IN, SHUT, LEAVE }

    private final BaseDinoEntity dino;
    @Nullable
    private Vec3 spot;
    private Direction in = Direction.NORTH;
    private Phase phase = Phase.GO;
    private int ticks, slam, nextSlam, empty, nextLook;
    private boolean over;

    public DinoPlugGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    /** True while it fills a gap: then it is as solid as a wall. */
    public static boolean shut(BaseDinoEntity dino) {
        return dino.dinoAction() == DinoAnimations.ACT_PLUG || dino.dinoAction() == DinoAnimations.ACT_SLAM;
    }

    /** What is left of a blow from behind: half of it in the open, nothing at all while it fills a gap. */
    public static float behindLid(BaseDinoEntity dino, DamageSource source, float amount) {
        Vec3 from = source.getSourcePosition();
        if (from == null || dino.growth() < 0.6F || source.isCreativePlayer() || source.is(DamageTypeTags.BYPASSES_ARMOR)) return amount;
        Vec3 to = from.subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        float yaw = dino.yBodyRot * Mth.DEG_TO_RAD;
        if (to.lengthSqr() < 0.01D || to.normalize().dot(new Vec3(-Mth.sin(yaw), 0.0D, Mth.cos(yaw))) > -0.5D) return amount;
        if (!shut(dino)) return amount * 0.5F;
        if (!dino.level().isClientSide) {
            dino.playSound(SoundEvents.SHIELD_BLOCK, 0.8F, 0.6F + dino.getRandom().nextFloat() * 0.2F);
            if (source.getEntity() instanceof LivingEntity biter) dino.setLastHurtByMob(biter); // it knows who it was
        }
        return 0.0F;
    }

    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.9F && dino.expelledTicks() <= 0 && !dino.isHeld() && !dino.isPassenger() && !dino.isLeashed() && !dino.isInLove() && !dino.isInWater();
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < nextLook || dino.level().isDay() || !fit() || dino.getTarget() != null) return false;
        nextLook = dino.tickCount + 40 + dino.getRandom().nextInt(20);
        return find();
    }

    @Override
    public boolean canContinueToUse() {
        return !over && spot != null && fit();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        dino.setDinoSleeping(false);
        phase = Phase.GO;
        ticks = slam = nextSlam = empty = 0;
        over = false;
    }

    @Override
    public void stop() {
        if (shut(dino)) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        spot = null;
    }

    /** A hand on its side: it makes way. */
    public boolean ask() {
        if (spot == null || phase != Phase.SHUT) return false;
        leave(600);
        return true;
    }

    private void leave(int pause) {
        phase = Phase.LEAVE;
        ticks = 0;
        nextLook = dino.tickCount + pause;
        if (shut(dino)) dino.setDinoAction(DinoAnimations.ACT_NONE);
    }

    // ------------------------------------------------------------------ the gap
    private boolean free(BlockPos p) {
        return open(p) && open(p.above());
    }

    private boolean open(BlockPos p) {
        BlockState s = dino.level().getBlockState(p);
        return s.getCollisionShape(dino.level(), p).isEmpty() && s.getFluidState().isEmpty() || s.getBlock() instanceof DoorBlock && s.getValue(DoorBlock.OPEN);
    }

    private boolean wall(BlockPos p) {
        return dino.level().getBlockState(p).isCollisionShapeFullBlock(dino.level(), p) && dino.level().getBlockState(p.above()).isCollisionShapeFullBlock(dino.level(), p.above());
    }

    private boolean floor(BlockPos p) {
        return dino.level().getBlockState(p.below()).isFaceSturdy(dino.level(), p.below(), Direction.UP);
    }

    /** The nearest gap one or two blocks wide between open sky and a roof with somebody under it. Into a wide one it goes; before a narrow one it stands, with the head inside. */
    private boolean find() {
        BlockPos home = dino.blockPosition();
        double least = Double.MAX_VALUE;
        spot = null;
        for (BlockPos p : BlockPos.betweenClosed(home.offset(-RANGE, -2, -RANGE), home.offset(RANGE, 2, RANGE))) {
            double d = p.distSqr(home);
            if (d >= least || !dino.level().getBlockState(p).getCollisionShape(dino.level(), p).isEmpty() && !(dino.level().getBlockState(p).getBlock() instanceof DoorBlock)) continue;
            if (!floor(p) || !free(p) || dino.level().canSeeSky(p)) continue;
            for (Direction to : Direction.Plane.HORIZONTAL) {
                Direction side = to.getClockWise();
                if (!wall(p.relative(side, -1))) continue;
                boolean narrow = wall(p.relative(side));
                if (!narrow && !(free(p.relative(side)) && floor(p.relative(side)) && wall(p.relative(side, 2)))) continue;
                BlockPos out = p.relative(to, -2), inner = p.relative(to, 2);
                if (!free(p.relative(to, -1)) || !free(out) || !floor(out) || !dino.level().canSeeSky(out) || !free(p.relative(to)) || dino.level().canSeeSky(p.relative(to))) continue;
                Vec3 mid = Vec3.atBottomCenterOf(p).add(narrow ? 0.0D : side.getStepX() * 0.5D, 0.0D, narrow ? 0.0D : side.getStepZ() * 0.5D);
                if (narrow) mid = mid.subtract(new Vec3(to.getStepX(), 0.0D, to.getStepZ()).scale(0.53D + dino.getBbWidth() * 0.5D));
                if (!inhabited(inner, to) || taken(mid)) continue;
                least = d;
                spot = mid;
                in = to;
                break;
            }
        }
        return spot != null;
    }

    private boolean inhabited(BlockPos inner, Direction to) {
        Vec3 door = Vec3.atBottomCenterOf(inner.relative(to, -2));
        return !dino.level().getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(inner.relative(to, 3)).inflate(7.0D, 2.5D, 7.0D), e -> e != dino && e.isAlive()
                && (e instanceof Player p && !p.isSpectator() || e instanceof AbstractVillager || e instanceof Animal && !(e instanceof BaseDinoEntity o && o.temperament().hunts()))
                && (e.getX() - door.x) * to.getStepX() + (e.getZ() - door.z) * to.getStepZ() > 0.8D && !dino.level().canSeeSky(e.blockPosition())).isEmpty();
    }

    private boolean taken(Vec3 at) {
        return !dino.level().getEntitiesOfClass(BaseDinoEntity.class, new net.minecraft.world.phys.AABB(at, at).inflate(1.5D), e -> e != dino && NewDinos.plugs(e.speciesId()) && shut(e)).isEmpty();
    }

    // ------------------------------------------------------------------ the work
    private Vec3 inward() {
        return new Vec3(in.getStepX(), 0.0D, in.getStepZ());
    }

    @Override
    public void tick() {
        if (spot == null) return;
        ticks++;
        if (dino.getTarget() != null) dino.setTarget(null); // whoever wants something has to come to the lid
        switch (phase) {
            case GO -> go();
            case BACK_IN -> backIn();
            case SHUT -> stand();
            case LEAVE -> away();
        }
    }

    /** First to a place in the open, straight before the gap. */
    private void go() {
        Vec3 before = spot.subtract(inward().scale(RUN_UP));
        double d = dino.position().subtract(before).horizontalDistance();
        if (ticks > 500 || dino.level().isDay()) {
            over = true;
            nextLook = dino.tickCount + 300;
            return;
        }
        if (d < 0.6D) {
            phase = Phase.BACK_IN;
            ticks = 0;
        } else if (d < 4.0D && !dino.horizontalCollision && Math.abs(dino.getY() - spot.y) < 0.6D && dino.position().subtract(spot).dot(inward()) < -1.5D) {
            dino.getMoveControl().setWantedPosition(before.x, before.y, before.z, DinoSpecies.STROLL_MULT * 1.3D);
        } else if (ticks % 10 == 1) {
            dino.getNavigation().moveTo(before.x, before.y, before.z, DinoSpecies.STROLL_MULT * 1.6D);
        }
    }

    /** Then head first into it, and the lid is on the outside. */
    private void backIn() {
        Vec3 left = spot.subtract(dino.position());
        double ahead = left.dot(inward()), d = left.horizontalDistance();
        dino.getNavigation().stop();
        if (ahead < 0.1D && d < 0.45D || dino.horizontalCollision && d < 0.45D) {
            phase = Phase.SHUT;
            ticks = 0;
            return;
        }
        if (ticks > 160) {
            leave(130); // stuck: out and once more
            return;
        }
        // along the middle line of the gap, so that no shoulder catches on the wall; aiming past the end keeps it from turning on the last bit
        Vec3 aside = left.subtract(inward().scale(ahead)).multiply(1.0D, 0.0D, 1.0D);
        Vec3 aim = dino.position().add(aside).add(inward().scale(Math.min(1.2D, ahead + 0.6D)));
        dino.getMoveControl().setWantedPosition(aim.x, spot.y, aim.z, DinoSpecies.STROLL_MULT * 1.3D);
        double off = aside.length();
        if (off > 0.03D) dino.setDeltaMovement(dino.getDeltaMovement().add(aside.scale(Math.min(0.03D, off * 0.2D) / off)));
    }

    private void stand() {
        dino.getNavigation().stop();
        float yaw = Mth.approachDegrees(dino.getYRot(), in.toYRot(), 12.0F);
        dino.setYRot(yaw);
        dino.yBodyRot = dino.yHeadRot = yaw;
        Vec3 off = spot.subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        dino.setDeltaMovement(off.scale(0.2D).add(0.0D, dino.getDeltaMovement().y, 0.0D)); // no blow moves it
        if (slam > 0) {
            dino.setDinoAction(DinoAnimations.ACT_SLAM);
            if (slam == HIT) strike();
            if (++slam > LENGTH) {
                slam = 0;
                nextSlam = ticks + 8;
            }
            return;
        }
        dino.setDinoAction(DinoAnimations.ACT_PLUG);
        if (dino.level().isDay() || dino.getHealth() < dino.getMaxHealth() * 0.35F) {
            leave(200);
            return;
        }
        if (ticks % 20 == 0) {
            BlockPos inner = BlockPos.containing(spot.add(inward().scale(dino.getBbWidth() > 1.0F ? 3.0D : 2.0D)));
            empty = inhabited(inner, in) ? 0 : empty + 1;
            if (empty > 12) leave(200); // nobody left to look after
        }
        if (ticks >= nextSlam && ticks > 10) for (LivingEntity e : behind()) {
            if (!foe(e)) continue;
            slam = 1;
            dino.setDinoAction(DinoAnimations.ACT_SLAM);
            break;
        }
    }

    private Iterable<LivingEntity> behind() {
        double s = dino.getAgeScale() * dino.getScale();
        return dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(2.0D * s, 0.6D, 2.0D * s), e -> {
            if (e == dino || !e.isAlive()) return false;
            Vec3 to = e.position().subtract(dino.position());
            double back = -to.dot(inward()), across = Math.abs(to.x * in.getStepZ() - to.z * in.getStepX());
            return back > 0.2D && back < 2.1D * s + e.getBbWidth() * 0.5D && across < 1.3D * s + e.getBbWidth() * 0.5D;
        });
    }

    /** Monsters, hunters and whoever has just bitten into the lid. */
    private boolean foe(LivingEntity e) {
        if (e instanceof Player p && (p.isCreative() || p.isSpectator())) return false;
        if (e == dino.getLastHurtByMob() && dino.tickCount - dino.getLastHurtByMobTimestamp() < 100) return true;
        return e instanceof Enemy || e instanceof BaseDinoEntity o && o.temperament().hunts() && o.getTarget() != null;
    }

    private void strike() {
        if (!(dino.level() instanceof ServerLevel level)) return;
        dino.playSound(SoundEvents.PLAYER_ATTACK_KNOCKBACK, 1.2F, 0.5F);
        float power = (float) dino.getAttributeValue(Attributes.ATTACK_DAMAGE);
        for (LivingEntity e : behind()) {
            if (!foe(e)) continue;
            boolean roof = false;
            BlockPos head = BlockPos.containing(e.getX(), e.getY() + e.getBbHeight(), e.getZ());
            for (int i = 0; i < 2 && !roof; i++) roof = !level.getBlockState(head.above(i)).getCollisionShape(level, head.above(i)).isEmpty();
            e.invulnerableTime = 0;
            e.hurt(dino.damageSources().mobAttack(dino), roof ? power * 1.6F : power);
            if (roof) {
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.BONE_BLOCK.defaultBlockState()), e.getX(), e.getY() + e.getBbHeight(), e.getZ(), 14, 0.25D, 0.1D, 0.25D, 0.1D);
                dino.playSound(SoundEvents.ANVIL_LAND, 0.35F, 0.6F);
            }
            double hold = 1.0D - Math.min(0.9D, e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE)), weight = e instanceof BaseDinoEntity o ? Mth.clamp(dino.bodyMass() / Math.max(1.0D, o.bodyMass()), 0.1D, 1.0D) : 1.0D;
            Vec3 out = inward().scale(-1.05D * hold * weight);
            e.setDeltaMovement(out.x, 0.48D * hold * weight, out.z);
            e.hurtMarked = true;
            e.hasImpulse = true;
            if (e instanceof Creeper c) c.setSwellDir(-1);
            if (e instanceof Mob m) m.getNavigation().stop();
        }
    }

    /** Out of the gap again and to one side of it. */
    private void away() {
        Vec3 side = new Vec3(in.getClockWise().getStepX(), 0.0D, in.getClockWise().getStepZ());
        Vec3 to = spot.subtract(inward().scale(ticks < 50 ? 2.6D : 3.4D)).add(side.scale(ticks < 50 ? 0.0D : 2.8D));
        dino.getMoveControl().setWantedPosition(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 1.4D);
        if (ticks > 110) over = true;
    }
}
