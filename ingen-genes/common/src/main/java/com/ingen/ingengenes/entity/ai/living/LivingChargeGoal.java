package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;
import java.util.HashSet;
import java.util.Set;

/**
 * 2.0.74: charge of an animal that sees badly (LivingHabits.rams). It picks its line once, runs past the spot where the target stood and tosses whoever is on the line;
 * a step aside is enough to be safe. Then it needs a moment before it turns round. Next to the target LivingStrikeGoal takes over.
 */
public class LivingChargeGoal extends Goal {
    private static final int MAX = 70;
    private final GeneAnimalEntity animal;
    private final double speed;
    private final Set<LivingEntity> tossed = new HashSet<>();
    private Vec3 goal;
    private Vec3 way;
    private int time;
    private int rest;
    private long next;

    public LivingChargeGoal(GeneAnimalEntity animal, double speed) {
        this.animal = animal;
        this.speed = speed;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public boolean canUse() {
        LivingEntity t = animal.getTarget();
        if (t == null || !t.isAlive() || animal.isBaby() || !animal.onGround() || animal.isInWater() || animal.level().getGameTime() < next) return false;
        double d = animal.distanceTo(t);
        return d > 4.0D && d < 16.0D && Math.abs(t.getY() - animal.getY()) < 2.0D && animal.hasLineOfSight(t);
    }

    @Override
    public void start() {
        LivingEntity t = animal.getTarget();
        way = new Vec3(t.getX() - animal.getX(), 0.0D, t.getZ() - animal.getZ()).normalize();
        goal = t.position().add(way.scale(5.0D));
        time = 0;
        rest = 0;
        tossed.clear();
        animal.getNavigation().stop();
        animal.setAggressive(true);
    }

    @Override
    public boolean canContinueToUse() {
        return rest < 24 && animal.getTarget() != null;
    }

    /** Ground within three blocks below the place it will be in a moment, and no lava. */
    private boolean safe() {
        BlockPos p = BlockPos.containing(animal.position().add(way.scale(2.5D)));
        for (int i = 0; i <= 3; i++) {
            BlockPos q = p.below(i);
            if (animal.level().getFluidState(q).is(net.minecraft.tags.FluidTags.LAVA)) return false;
            if (!animal.level().getBlockState(q).getCollisionShape(animal.level(), q).isEmpty()) return true;
        }
        return false;
    }

    @Override
    public void tick() {
        time++;
        float want = (float) (Mth.atan2(way.z, way.x) * Mth.RAD_TO_DEG) - 90.0F;
        if (rest > 0) {
            rest++;
            return;
        }
        animal.turnTo(want, 14.0F);
        if (Math.abs(Mth.wrapDegrees(want - animal.getYRot())) > 12.0F) return;
        double left = goal.subtract(animal.position()).dot(way);
        if (left < 0.6D || time > MAX || time > 14 && animal.horizontalCollision || !safe()) {
            rest = 1;
            animal.setAggressive(false);
            animal.getMoveControl().setWantedPosition(animal.getX(), animal.getY(), animal.getZ(), 0.0D);
            return;
        }
        Vec3 ahead = animal.position().add(way.scale(4.0D));
        animal.getMoveControl().setWantedPosition(ahead.x, animal.getY(), ahead.z, speed);
        if (time % 6 == 0 && animal.level() instanceof ServerLevel level) {
            BlockState ground = level.getBlockState(animal.getOnPos());
            if (!ground.isAir()) level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), animal.getX(), animal.getY() + 0.1D, animal.getZ(), 10, 0.6D, 0.05D, 0.6D, 0.1D);
            animal.playSound(SoundEvents.RAVAGER_STEP, 0.9F, 0.8F);
        }
        double s = animal.getScale();
        for (LivingEntity e : animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().expandTowards(way.scale(2.2D * s)), o -> o != animal && o.isAlive())) {
            if (e instanceof GeneAnimalEntity g && g.kind() == animal.kind() || !tossed.add(e) || !animal.canAttack(e)) continue;
            if (animal.doHurtTarget(e)) {
                e.push(way.x * 0.5D, 0.45D, way.z * 0.5D);
                e.hurtMarked = true;
                animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
            }
        }
    }

    @Override
    public void stop() {
        animal.setAggressive(false);
        next = animal.level().getGameTime() + 50;
        animal.getNavigation().stop();
    }
}
