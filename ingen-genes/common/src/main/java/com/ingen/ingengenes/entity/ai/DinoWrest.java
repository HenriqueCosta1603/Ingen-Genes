package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.track.MireBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

/**
 * Hauls out what is stuck in a pit of mud (Monolophosaurus, NewDinos.mires; MireBlock): leans over it, bites, heaves twice against the suction,
 * shakes it and lays it on firm ground. Its own young it only sets down. The victim rides on it meanwhile, so both sides place it by the
 * same clock (BaseDinoEntity.positionRider).
 */
public final class DinoWrest {
    /** Moments of the "wrest" clip in ticks. */
    private static final int BITE = 15;
    private static final int[] HEAVES = {22, 38, 50};
    private static final int[] SHAKES = {61, 66, 72};
    private static final int LAY = 84;
    private static final int END = 91;
    private static final int PAUSE = 100;
    /** Middle of the jaws in the clip, every 3 ticks: blocks ahead of the feet, above them and to the left (measured on the model). */
    private static final float[][] JAWS = {
            {1.82F, 1.51F, 0.00F}, {1.83F, 1.24F, 0.00F}, {1.71F, 0.73F, 0.00F}, {1.56F, 0.47F, 0.00F}, {1.53F, 0.37F, 0.00F}, {1.49F, 0.27F, 0.00F}, {1.57F, 0.38F, 0.00F},
            {1.68F, 0.57F, -0.01F}, {1.73F, 0.73F, 0.00F}, {1.69F, 0.62F, 0.01F}, {1.62F, 0.49F, 0.00F}, {1.66F, 0.55F, 0.00F}, {1.74F, 0.74F, 0.00F}, {1.77F, 0.86F, 0.01F},
            {1.77F, 0.85F, 0.00F}, {1.74F, 0.74F, 0.00F}, {1.77F, 0.85F, 0.00F}, {1.82F, 1.34F, 0.00F}, {1.76F, 1.75F, 0.00F}, {1.74F, 1.80F, -0.09F}, {1.65F, 1.81F, -0.34F},
            {1.74F, 1.80F, -0.10F}, {1.64F, 1.81F, 0.35F}, {1.74F, 1.80F, 0.01F}, {1.66F, 1.81F, -0.33F}, {1.74F, 1.80F, -0.07F}, {1.78F, 1.67F, 0.00F}, {1.78F, 0.99F, 0.00F},
            {1.59F, 0.49F, 0.00F}, {1.70F, 0.71F, 0.00F}, {1.83F, 1.32F, 0.00F}};

    private final BaseDinoEntity dino;
    /** Ticks since the pose began, on both sides; the clip starts after the blend. */
    private int age;
    private int readyAt;
    private boolean running;
    /** Where it turns to with its load. */
    private float aside;
    @Nullable
    private LivingEntity prey;

    public DinoWrest(BaseDinoEntity dino) {
        this.dino = dino;
    }

    public static boolean posed(BaseDinoEntity dino) {
        return dino.dinoAction() == DinoAnimations.ACT_WREST;
    }

    public boolean active() {
        return running;
    }

    private double size() {
        return dino.getAgeScale() * dino.getScale();
    }

    /** How far before its feet the jaws come down. */
    public double reach() {
        return JAWS[BITE / 3][0] * size();
    }

    public boolean ready() {
        return !running && dino.tickCount >= readyAt && NewDinos.mires(dino.speciesId()) && dino.growth() >= 0.6F && dino.isAlive() && dino.onGround() && !dino.isInWater() && !dino.isHeld()
                && !dino.isPassenger() && !dino.isVehicle();
    }

    /** True if it can take this one out from where it stands. */
    public boolean begin(LivingEntity target) {
        if (!ready() || !MireBlock.holds(target) || !target.onGround() && target.getY() > Math.floor(target.getY()) + 0.5D || !target.isAlive() || target.isVehicle()) return false; // it waits until the mud has pulled it down
        double far = target.position().subtract(dino.position()).horizontalDistance();
        if (Math.abs(far - reach()) > 0.7D || !dino.inFront(target.position(), 50.0F)) return false;
        prey = target;
        running = true;
        age = 0;
        dino.getNavigation().stop();
        dino.setAggressive(false);
        dino.setDinoAction(DinoAnimations.ACT_WREST);
        return true;
    }

    /** Every tick on both sides. */
    public void tick() {
        age = posed(dino) ? age + 1 : 0;
        if (!(dino.level() instanceof ServerLevel level)) return;
        if (!running) {
            if (posed(dino)) { // the world was closed in the middle of it
                dino.ejectPassengers();
                dino.setDinoAction(DinoAnimations.ACT_NONE);
            }
            return;
        }
        if (!dino.isAlive() || dino.isHeld() || dino.isInWater() || !posed(dino) || prey == null || prey.isRemoved() || prey instanceof Player p && (p.isCreative() || p.isSpectator())) {
            finish();
            return;
        }
        dino.getNavigation().stop();
        dino.setDeltaMovement(0.0D, Math.min(0.0D, dino.getDeltaMovement().y), 0.0D);
        boolean young = young(dino, prey);
        int t = age - DinoAnimations.BLEND;
        if (t < BITE) {
            Vec3 to = prey.position();
            dino.setYRot(Mth.approachDegrees(dino.getYRot(), (float) (Mth.atan2(to.z - dino.getZ(), to.x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F, 6.0F));
        } else if (t == BITE) {
            if (!prey.isAlive() || !MireBlock.holds(prey) || !prey.startRiding(dino, true)) {
                finish(); // it got out in time
                return;
            }
            dino.playSound(young ? SoundEvents.SNIFFER_SNIFFING : SoundEvents.EVOKER_FANGS_ATTACK, 0.8F, 0.7F);
            if (!young) wound(0.25F);
            aside = aside(level);
        } else if (t < LAY && prey.getVehicle() != dino) {
            finish(); // it slipped out
            return;
        }
        if (t > HEAVES[2] && t < LAY) dino.setYRot(Mth.approachDegrees(dino.getYRot(), aside, 3.5F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        for (int h : HEAVES) if (h == t) suck(level, h == HEAVES[2]);
        for (int s : SHAKES) if (s == t && !young) {
            dino.playSound(SoundEvents.FOX_BITE, 1.0F, 0.6F);
            Vec3 at = jaws();
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.MUD.defaultBlockState()), at.x, at.y, at.z, 14, 0.4D, 0.3D, 0.4D, 0.12D); // the mud flies off
            wound(0.25F);
        }
        if (prey != null && t < LAY && t > BITE && !prey.isAlive()) {
            eaten();
            finish();
            return;
        }
        if (t == LAY && prey != null) {
            LivingEntity down = prey;
            Vec3 at = down.position();
            down.stopRiding();
            down.teleportTo(at.x, Math.max(at.y, dino.getY()), at.z);
            if (!young) {
                wound(down instanceof Player ? 0.4F : 1.0F);
                if (!down.isAlive()) eaten();
                else if (dino.getTarget() == null && !(down instanceof Player q && q.isCreative())) dino.setTarget(down); // not dead yet
            }
        }
        if (t >= END) finish();
    }

    /** The smallest turn that brings its load over firm ground. */
    private float aside(ServerLevel level) {
        for (int turn = 25; turn <= 110; turn += 15) {
            for (int side = -1; side <= 1; side += 2) {
                float yaw = dino.getYRot() + turn * side;
                Vec3 at = dino.position().add(Vec3.directionFromRotation(0.0F, yaw).scale(reach() + 0.4D));
                BlockPos floor = BlockPos.containing(at.x, dino.getY() - 0.5D, at.z);
                if (level.getBlockState(floor).isFaceSturdy(level, floor, Direction.UP) && !(level.getBlockState(floor).getBlock() instanceof MireBlock) && level.getBlockState(floor.above()).getCollisionShape(level, floor.above()).isEmpty()) return yaw;
            }
        }
        return dino.getYRot();
    }

    public static boolean young(BaseDinoEntity dino, LivingEntity e) {
        return e instanceof BaseDinoEntity o && o.getType() == dino.getType();
    }

    /** The hunt counts its kills itself (DinoHuntGoal). */
    private void eaten() {
        if (dino.getTarget() != prey) dino.onKill(prey);
    }

    private void suck(ServerLevel level, boolean free) {
        Vec3 at = jaws();
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.MUD.defaultBlockState()), at.x, dino.getY() + 0.1D, at.z, free ? 40 : 16, 0.4D, 0.1D, 0.4D, 0.1D);
        dino.playSound(free ? SoundEvents.SLIME_BLOCK_BREAK : SoundType.MUD.getStepSound(), 1.2F, free ? 0.6F : 0.5F);
    }

    private void wound(float part) {
        if (prey instanceof BaseDinoEntity down) down.hold(8);
        prey.hurt(dino.damageSources().mobAttack(dino), (float) dino.getAttributeValue(Attributes.ATTACK_DAMAGE) * part);
    }

    private void finish() {
        running = false;
        readyAt = dino.tickCount + PAUSE;
        if (dino.isVehicle()) {
            LivingEntity e = prey;
            Vec3 at = e == null ? null : e.position();
            dino.ejectPassengers();
            if (at != null && !e.isRemoved()) e.teleportTo(at.x, Math.max(at.y, dino.getY()), at.z);
        }
        if (posed(dino)) dino.setDinoAction(DinoAnimations.ACT_NONE);
        prey = null;
    }

    /** Where the jaws are now. */
    public Vec3 jaws() {
        float t = Mth.clamp(age - DinoAnimations.BLEND, 0, 89) / 3.0F;
        int i = (int) t;
        float f = t - i;
        float[] a = JAWS[i], b = JAWS[i + 1];
        double k = size();
        Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.yBodyRot), left = Vec3.directionFromRotation(0.0F, dino.yBodyRot - 90.0F);
        return dino.position().add(ahead.scale(Mth.lerp(f, a[0], b[0]) * k)).add(left.scale(Mth.lerp(f, a[2], b[2]) * k)).add(0.0D, Mth.lerp(f, a[1], b[1]) * k, 0.0D);
    }
}
