package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

/**
 * The weight of a giant (Argentinosaurus, Patagotitan, NewDinos.treads): every footfall is heard and raises dust, leaves come down from the
 * trees it passes, small animals step out of its way, and when it stamps at a hunter the ground throws the others off their
 * feet too. How strongly the ground shook is a guess; that small animals keep clear of the feet is taken from elephants.
 */
public final class DinoTread {
    /** Metres a grown one walks between two footfalls: a quarter of the stride of the walk clip. */
    private static final double PACE = 0.9D;
    /** Younger ones are not heavy enough. */
    private static final float HEAVY = 0.5F;
    /** Animals below this part of its mass make way. */
    private static final double SMALL = 0.03D;
    /** The threat clip: its length and the moment the raised foot comes down, in ticks. */
    private static final int THREAT = 110;
    private static final int THREAT_STAMP = 28;
    private static final double SHOCK = 5.0D;

    private final BaseDinoEntity dino;
    private double walked;
    private int foot;
    private int threatening;
    @Nullable
    private Vec3 last;

    public DinoTread(BaseDinoEntity dino) {
        this.dino = dino;
    }

    /** Every tick, server side. */
    public void tick() {
        Vec3 now = dino.position();
        double step = last == null ? 0.0D : now.subtract(last).horizontalDistance();
        last = now;
        if (!(dino.level() instanceof ServerLevel level) || dino.growth() < HEAVY) return;
        threatening = dino.dinoAction() == DinoAnimations.ACT_DISPLAY ? threatening + 1 : 0;
        if (threatening % THREAT == THREAT_STAMP) {
            thud(level, foot(true, 1.0D), 1.0F, 20);
        }
        if (!dino.onGround() || dino.isInWater() || step > 1.0D) return; // teleported or falling
        walked += step;
        if (step > 0.01D && dino.tickCount % 10 == 0) clearTheWay();
        float size = dino.getAgeScale() * dino.getScale();
        if (walked < PACE * size) return;
        walked = 0.0D;
        foot = (foot + 1) % 4; // hind left, fore left, hind right, fore right
        Vec3 print = foot(foot % 2 == 1, foot < 2 ? 1.0D : -1.0D);
        thud(level, print, 0.35F, 8);
        if (NewDinos.trails(dino.speciesId())) dino.trail().wear(level, print);
        shakeLeaves(level);
    }

    /** Where that foot stands; left is positive. */
    private Vec3 foot(boolean fore, double side) {
        Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.yBodyRot);
        double s = dino.getAgeScale() * dino.getScale();
        return dino.position().add(ahead.scale((fore ? 3.8D : -0.4D) * s)).add(new Vec3(ahead.z, 0.0D, -ahead.x).scale(side * 1.2D * s));
    }

    /** The left fore foot comes down hard (DinoBulwarkGoal); hurts nobody. */
    public void stamp() {
        if (dino.level() instanceof ServerLevel level) thud(level, foot(true, 1.0D), 1.4F, 40);
    }

    private void thud(ServerLevel level, Vec3 at, float volume, int dust) {
        float size = dino.getAgeScale() * dino.getScale();
        level.playSound(null, at.x, at.y, at.z, SoundEvents.WARDEN_STEP, dino.getSoundSource(), volume * (1.0F + size), 0.55F + 0.3F * (1.0F - Math.min(1.0F, size)));
        BlockPos ground = BlockPos.containing(at.x, at.y - 0.2D, at.z);
        BlockState floor = level.getBlockState(ground);
        if (floor.getRenderShape() == RenderShape.INVISIBLE) return;
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, floor), at.x, at.y + 0.1D, at.z, dust, 0.5D * size, 0.05D, 0.5D * size, 0.1D);
    }

    /** A few leaves come down wherever a branch hangs over it or close by. */
    private void shakeLeaves(ServerLevel level) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        int shown = 0;
        for (int i = 0; i < 24 && shown < 4; i++) {
            p.set(dino.getX() + dino.getRandom().nextInt(17) - 8, dino.getY() + 3 + dino.getRandom().nextInt(9), dino.getZ() + dino.getRandom().nextInt(17) - 8);
            BlockState s = level.getBlockState(p);
            if (!s.is(DinoCraneGoal.TREETOP) || !level.isEmptyBlock(p.below())) continue;
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s), p.getX() + 0.5D, p.getY() - 0.1D, p.getZ() + 0.5D, 5, 0.35D, 0.05D, 0.35D, 0.0D);
            shown++;
        }
    }

    /** Small animals ahead of it step aside, each to the side it stands on. */
    private void clearTheWay() {
        Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.yBodyRot);
        Vec3 left = new Vec3(ahead.z, 0.0D, -ahead.x);
        double half = dino.getBbWidth() * 0.5D + 1.0D;
        double far = half + 5.0D;
        AABB box = dino.getBoundingBox().inflate(far, 0.0D, far);
        for (PathfinderMob m : dino.level().getEntitiesOfClass(PathfinderMob.class, box, e -> e != dino && e.isAlive() && !e.isPassenger() && !e.isLeashed())) {
            Vec3 to = m.position().subtract(dino.position());
            double front = to.dot(ahead);
            double side = to.dot(left);
            if (front < -half || front > far || Math.abs(side) > half + m.getBbWidth() * 0.5D) continue;
            if (m.getTarget() != null || DinoClampGoal.mass(m) > dino.bodyMass() * SMALL) continue;
            if (m instanceof BaseDinoEntity o && (o.isDinoSleeping() || o.isHeld())) continue;
            if (m instanceof net.minecraft.world.entity.TamableAnimal pet && pet.isOrderedToSit()) continue;
            Vec3 out = dino.position().add(ahead.scale(front + 1.0D)).add(left.scale((side >= 0.0D ? 1.0D : -1.0D) * (half + 2.5D + m.getBbWidth())));
            m.getNavigation().moveTo(out.x, m.getY(), out.z, 1.3D);
        }
    }

    /**
     * Both weight and foot come down in front of it. The enemy under the foot is hit by DinoHuntGoal; here the ground throws
     * up everybody who is after it or its herd, less the farther away. Hunters that light leave.
     */
    public void stomp(LivingEntity enemy) {
        if (!(dino.level() instanceof ServerLevel level)) return;
        float size = dino.getAgeScale() * dino.getScale();
        Vec3 at = foot(true, 0.0D);
        if (dino.growth() < HEAVY) return;
        thud(level, at, 1.6F, 50);
        level.playSound(null, at.x, at.y, at.z, SoundEvents.GENERIC_EXPLODE.value(), dino.getSoundSource(), 0.5F, 0.5F);
        double r = dino.getBbWidth() * 0.5D + SHOCK * size;
        for (int i = 0; i < 16; i++) {
            double a = i * Math.PI / 8.0D;
            Vec3 p = at.add(Math.cos(a) * 2.5D * size, 0.0D, Math.sin(a) * 2.5D * size);
            BlockState floor = level.getBlockState(BlockPos.containing(p.x, p.y - 0.2D, p.z));
            if (floor.getRenderShape() != RenderShape.INVISIBLE) {
                level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, floor), p.x, p.y + 0.1D, p.z, 4, 0.3D, 0.05D, 0.3D, 0.15D);
            }
        }
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(r, 1.0D, r), e -> e != dino && e.isAlive() && e.getType() != dino.getType())) {
            if (e != enemy && !(e instanceof Mob m && m.getTarget() != null && m.getTarget().getType() == dino.getType()) || !e.onGround()) continue;
            double far = Math.max(0.0D, e.position().subtract(at).horizontalDistance() - e.getBbWidth() * 0.5D);
            double force = 1.0D - far / (r + 2.0D);
            if (force <= 0.0D) continue;
            if (e != enemy) e.hurt(dino.damageSources().mobAttack(dino), (float) (dino.getAttributeValue(Attributes.ATTACK_DAMAGE) * 0.35D * force));
            double weight = Mth.clamp(dino.bodyMass() * 0.1D / Math.max(1.0D, DinoClampGoal.mass(e)), 0.0D, 1.0D) * (1.0D - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE) * 0.5D);
            Vec3 out = e.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D).normalize().scale(0.9D * force * weight);
            e.push(out.x, 0.45D * force * weight, out.z);
            e.hurtMarked = true;
            e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 1), dino);
            if (e instanceof BaseDinoEntity hunter && hunter.isAlive() && hunter.bodyMass() < dino.bodyMass() * 0.15D) hunter.expel(dino.position(), 200);
        }
    }
}
