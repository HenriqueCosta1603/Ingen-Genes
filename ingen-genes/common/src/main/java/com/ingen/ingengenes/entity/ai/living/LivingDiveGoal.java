package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.animal.Salmon;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.78: swims about under water, up and down as well (LivingHabits.dive), hunts there and comes up to breathe; one that leaps does so in a row of arcs over the surface.
 * On the surface LivingSwimGoal is in charge, which also brings it back ashore.
 */
public class LivingDiveGoal extends Goal {
    private final GeneAnimalEntity animal;
    private final LivingHabits.Dive how;
    private Vec3 aim;
    private LivingEntity fish;
    private int wait = 20, time, length, breath, stage, leaps, look, grub;
    private boolean airborne, up;

    public LivingDiveGoal(GeneAnimalEntity animal, LivingHabits.Dive how) {
        this.animal = animal;
        this.how = how;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    private boolean water(BlockPos p) { return animal.level().getFluidState(p).is(FluidTags.WATER); }

    /** Two blocks of water at least, and room to all sides. */
    private boolean deep() {
        BlockPos p = animal.blockPosition();
        if (!water(p.below()) && !water(p.above())) return false;
        int n = 0;
        for (BlockPos q : BlockPos.betweenClosed(p.offset(-1, -1, -1), p.offset(1, 0, 1))) if (water(q)) n++;
        return n >= 12;
    }

    private boolean free() { return animal.isAlive() && !animal.isLeashed() && !animal.isPassenger() && !animal.isInLove(); }

    @Override
    public boolean canUse() {
        if (!animal.isInWater()) {
            wait = Math.min(wait, 20);
            return false;
        }
        if (!free() || --wait > 0 && !animal.frightened()) return false;
        wait = 20;
        return deep();
    }

    @Override
    public boolean canContinueToUse() { return free() && time < length && (airborne || animal.isInWater()); }

    @Override
    public void start() {
        time = breath = stage = grub = 0;
        length = how.stay + animal.getRandom().nextInt(how.stay);
        airborne = up = false;
        fish = null;
        aim = null;
        animal.getNavigation().stop();
        animal.diving = true;
        animal.setDinoAction(DinoAnimations.ACT_DIVE);
    }

    @Override
    public void stop() {
        animal.diving = false;
        if (animal.dinoAction() == DinoAnimations.ACT_DIVE || animal.dinoAction() == DinoAnimations.ACT_DABBLE) animal.setDinoAction(DinoAnimations.ACT_NONE);
        wait = 200 + animal.getRandom().nextInt(300);
        fish = null;
    }

    @Override
    public void tick() {
        time++;
        Vec3 v = animal.getDeltaMovement();
        boolean wet = animal.isInWater() && water(BlockPos.containing(animal.getX(), animal.getY() + animal.getBbHeight() * 0.35D, animal.getZ()));
        if (airborne) {
            if (wet && v.y < 0.0D) land(v);
            else {
                animal.setDeltaMovement(v.x, v.y - 0.055D, v.z);
                if (animal.onGround() && !wet) time = length;
                return;
            }
        }
        if (!wet) { // too high up
            animal.setDeltaMovement(v.x * 0.9D, Math.max(-0.3D, v.y - 0.05D), v.z * 0.9D);
            face(v);
            return;
        }
        breath++;
        boolean hurry = animal.frightened();
        if (!up && (breath > how.air || time > length - 60)) {
            up = true;
            leaps = how.leaps && animal.getRandom().nextInt(4) != 0 || hurry ? 2 + animal.getRandom().nextInt(4) : 0;
            fish = null;
            aim = null;
        }
        if (fish != null && (!fish.isAlive() || !fish.isInWater() || animal.distanceToSqr(fish) > 400.0D)) fish = null;
        if (!up && fish == null && ++look % 20 == 0 && how.prey != null && animal.level().getGameTime() >= animal.fedUntil && !animal.isBaby())
            fish = animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(12.0D, 8.0D, 12.0D), e -> e.isInWater() && !e.hasCustomName() && how.prey.test(e) && animal.hasLineOfSight(e)).stream()
                    .min(java.util.Comparator.comparingDouble(animal::distanceToSqr)).orElse(null);
        Vec3 here = animal.position();
        if (grub > 0) {
            grub(here, v, hurry);
            return;
        }
        if (fish != null) {
            aim = fish.position().add(fish.getDeltaMovement().scale(3.0D));
            if (animal.distanceToSqr(fish) < 0.9D + how.bite) {
                eat();
                return;
            }
        } else if (how.grubs && !up && !hurry && aim != null && here.distanceToSqr(aim) < 1.0D && !water(BlockPos.containing(here.x, here.y - 0.7D, here.z))) {
            grub = 80 + animal.getRandom().nextInt(120);
            aim = null;
            return;
        } else if (aim == null || here.distanceToSqr(aim) < 1.0D || ++stage > 120 || animal.horizontalCollision && stage > 10) next(here);
        double speed = (fish != null || hurry || up && leaps > 0 ? how.burst : how.cruise) * (animal.isBaby() ? 0.6D : 1.0D);
        Vec3 to = aim.subtract(here);
        if (to.lengthSqr() < 1.0E-4D) to = Vec3.directionFromRotation(0.0F, animal.getYRot());
        Vec3 want = to.normalize().scale(speed);
        v = v.lerp(want, how.turn);
        double top = surface(here);
        if (up && top - here.y < animal.getBbHeight() * 0.55D + 0.15D) {
            breath = 0;
            if (leaps > 0 && v.horizontalDistance() > how.cruise * 0.6D && clearAhead(v)) {
                leaps--;
                leap(v);
                return;
            }
            if (leaps > 0) leaps--;
            if (leaps <= 0) up = false;
            aim = null;
        } else if (!up && top - here.y < animal.getBbHeight() * 0.6D && v.y > -0.02D) v = new Vec3(v.x, -0.03D, v.z); // stays under
        animal.setDeltaMovement(v);
        face(v);
        if (time % 6 == 0 && animal.level() instanceof ServerLevel level) level.sendParticles(ParticleTypes.BUBBLE, here.x, here.y + animal.getBbHeight() * 0.35D, here.z, speed > how.cruise ? 4 : 1, 0.1D, 0.05D, 0.1D, 0.0D);
    }

    /** Head down over the bottom, the bill swinging from side to side; now and then there is something in the mud. */
    private void grub(Vec3 here, Vec3 v, boolean hurry) {
        BlockPos floor = BlockPos.containing(here.x, here.y - 0.5D, here.z);
        if (--grub <= 0 || up || hurry || water(floor)) {
            grub = 0;
            animal.setDinoAction(DinoAnimations.ACT_DIVE);
            return;
        }
        animal.setDinoAction(DinoAnimations.ACT_DABBLE);
        if (grub % 40 == 0) animal.setYRot(animal.getYRot() + animal.getRandom().nextInt(91) - 45);
        animal.yBodyRot = Mth.approachDegrees(animal.yBodyRot, animal.getYRot(), 4.0F);
        animal.yHeadRot = animal.yBodyRot;
        Vec3 ahead = Vec3.directionFromRotation(0.0F, animal.yBodyRot);
        animal.setDeltaMovement(v.lerp(new Vec3(ahead.x * 0.02D, Mth.clamp(floor.getY() + 1.03D - here.y, -0.06D, 0.06D), ahead.z * 0.02D), 0.2D));
        if (!(animal.level() instanceof ServerLevel level)) return;
        double r = animal.getBbWidth() * 0.6D;
        if (grub % 5 == 0) level.sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK, level.getBlockState(floor)), here.x + ahead.x * r, here.y + 0.1D, here.z + ahead.z * r, 4, 0.12D, 0.02D, 0.12D, 0.02D);
        if (grub % 45 == 0) {
            level.sendParticles(ParticleTypes.ELECTRIC_SPARK, here.x + ahead.x * r, here.y + 0.08D, here.z + ahead.z * r, 5, 0.12D, 0.02D, 0.12D, 0.02D); // the muscles of a shrimp give it away
            animal.playSound(SoundEvents.GENERIC_EAT, 0.25F, 1.7F);
            animal.heal(1.0F);
        }
    }

    /** Height of the surface over this spot. */
    private double surface(Vec3 at) {
        BlockPos.MutableBlockPos p = BlockPos.containing(at).mutable();
        int n = 0;
        while (water(p.above()) && n++ < 24) p.move(0, 1, 0);
        return p.getY() + animal.level().getFluidState(p).getHeight(animal.level(), p);
    }

    private void next(Vec3 here) {
        stage = 0;
        aim = null;
        double top = surface(here);
        Vec3 ahead = Vec3.directionFromRotation(0.0F, animal.getYRot());
        for (int i = 0; i < 24 && aim == null; i++) {
            double a = animal.getRandom().nextDouble() * Math.PI * 2.0D, r = 4.0D + animal.getRandom().nextDouble() * 9.0D;
            Vec3 p = new Vec3(here.x + Math.cos(a) * r, up ? top - 0.2D : top - 0.9D - animal.getRandom().nextDouble() * how.deep, here.z + Math.sin(a) * r);
            if (i < 12 && p.subtract(here).multiply(1.0D, 0.0D, 1.0D).normalize().dot(ahead) < 0.2D) continue; // rather on than back
            BlockPos b = BlockPos.containing(p);
            if (how.grubs && !up) { // down to the bottom
                int n = 0;
                while (water(b) && water(b.below()) && n++ < how.deep) b = b.below();
                p = new Vec3(p.x, b.getY() + 0.1D, p.z);
            }
            if (!water(b) || !how.grubs && !water(b.below()) && !up || animal.level().clip(new ClipContext(here.add(0.0D, 0.3D, 0.0D), p.add(0.0D, up ? -0.3D : 0.3D, 0.0D), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, animal)).getType() != HitResult.Type.MISS) continue;
            aim = p;
        }
        if (aim == null) aim = new Vec3(here.x + animal.getRandom().nextDouble() - 0.5D, up ? top : here.y + animal.getRandom().nextDouble() - 0.5D, here.z + animal.getRandom().nextDouble() - 0.5D);
    }

    /** Water to come down in, and nothing over it. */
    private boolean clearAhead(Vec3 v) {
        Vec3 way = v.multiply(1.0D, 0.0D, 1.0D).normalize();
        double top = surface(animal.position());
        for (int i = 1; i <= 4; i++) {
            BlockPos p = BlockPos.containing(animal.getX() + way.x * i, top - 0.5D, animal.getZ() + way.z * i);
            if (!water(p) || !animal.level().getBlockState(p.above()).isAir() || !animal.level().getBlockState(p.above(2)).isAir()) return false;
        }
        return true;
    }

    private void leap(Vec3 v) {
        Vec3 way = v.multiply(1.0D, 0.0D, 1.0D).normalize().scale(how.burst * 0.85D);
        animal.setDeltaMovement(way.x, 0.36D, way.z);
        animal.hasImpulse = true;
        airborne = true;
        splash();
    }

    private void land(Vec3 v) {
        airborne = false;
        splash();
        animal.resetFallDistance();
        if (leaps <= 0) up = false;
        aim = animal.position().add(v.multiply(1.0D, 0.0D, 1.0D).normalize().scale(5.0D)).add(0.0D, up ? 0.3D : -1.2D, 0.0D);
        stage = up ? 90 : 0;
    }

    private void splash() {
        if (animal.level() instanceof ServerLevel level) level.sendParticles(ParticleTypes.SPLASH, animal.getX(), surface(animal.position()) + 0.05D, animal.getZ(), 16, 0.2D, 0.05D, 0.2D, 0.1D);
        animal.playSound(SoundEvents.GENERIC_SPLASH, 0.25F, 1.5F);
    }

    /** Nose along the way. */
    private void face(Vec3 v) {
        if (v.horizontalDistanceSqr() < 4.0E-4D) return;
        float yaw = (float) (Mth.atan2(v.z, v.x) * Mth.RAD_TO_DEG) - 90.0F;
        animal.setYRot(Mth.approachDegrees(animal.getYRot(), yaw, 14.0F));
        animal.yBodyRot = animal.yHeadRot = animal.getYRot();
    }

    private void eat() {
        ItemStack food = new ItemStack(fish instanceof Salmon ? Items.SALMON : Items.COD);
        animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        if (animal.level() instanceof ServerLevel level) level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, food), fish.getX(), fish.getY() + 0.1D, fish.getZ(), 8, 0.1D, 0.1D, 0.1D, 0.03D);
        fish.discard();
        fish = null;
        aim = null;
        animal.playSound(SoundEvents.GENERIC_EAT, 0.5F, 1.4F);
        animal.heal(4.0F);
        animal.fedUntil = animal.level().getGameTime() + 3000L + animal.getRandom().nextInt(3000);
    }
}
