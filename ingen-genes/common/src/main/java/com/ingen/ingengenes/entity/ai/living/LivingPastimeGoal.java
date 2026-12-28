package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/** 2.0.74: grazing, drinking, dust baths and looking round, each with its own clip (LivingHabits.pastimes). Stops at once when something happens. */
public class LivingPastimeGoal extends Goal {
    private final GeneAnimalEntity animal;
    private final LivingHabits habits;
    private LivingHabits.Pastime pastime;
    private int left;
    private int wait = 100;
    /** Leaves it wants to eat (Place.LEAVES) or the wet spot it wants to lie on (Place.WALLOW), and how long it may still walk there. */
    private BlockPos leaves;
    private int walk;

    public LivingPastimeGoal(GeneAnimalEntity animal, LivingHabits habits) {
        this.animal = animal;
        this.habits = habits;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private boolean calm() {
        return animal.getTarget() == null && !animal.isInLove() && animal.onGround() && !animal.isInWater() && animal.hurtTime == 0 && !animal.frightened()
                && animal.dinoAction() != DinoAnimations.ACT_DISPLAY;
    }

    @Override
    public boolean canUse() {
        if (--wait > 0) return false;
        wait = 40;
        if (!calm() || animal.getNavigation().isInProgress()) return false;
        int sum = 0;
        for (LivingHabits.Pastime p : habits.pastimes) if (fits(p)) sum += p.weight();
        if (sum == 0) return false;
        int pick = animal.getRandom().nextInt(sum);
        for (LivingHabits.Pastime p : habits.pastimes) {
            if (!fits(p) || (pick -= p.weight()) >= 0) continue;
            pastime = p;
            return true;
        }
        return false;
    }

    /** The block in front of the feet: that is where mouth or trunk go down. */
    private BlockPos front() {
        Vec3 f = Vec3.directionFromRotation(0.0F, animal.yBodyRot).scale(animal.getBbWidth() * 0.5D + 0.8D * animal.getScale());
        return BlockPos.containing(animal.getX() + f.x, animal.getY() - 0.5D, animal.getZ() + f.z);
    }

    private boolean fits(LivingHabits.Pastime p) {
        BlockPos pos = front();
        BlockState ground = animal.level().getBlockState(pos);
        return switch (p.place()) {
            case ANY -> true;
            case GRASS -> ground.is(net.minecraft.world.level.block.Blocks.GRASS_BLOCK) || ground.is(net.minecraft.world.level.block.Blocks.PODZOL);
            case EARTH -> !(habits.burrows && sunny()) && ground.is(BlockTags.DIRT) || ground.is(BlockTags.SAND);
            case WATER -> animal.level().getFluidState(pos).is(FluidTags.WATER);
            case LEAVES -> (leaves = findLeaves()) != null;
            case HEIGHT -> !(habits.burrows && guarded()) && (leaves = findHeight()) != null;
            case SUN -> sunny();
            case HOT -> hot();
            case WALLOW -> (leaves = findWallow()) != null;
        };
    }

    /** The first hours of a clear day. */
    private boolean sunny() {
        long t = animal.level().getDayTime() % 24000L;
        return (t < 3000L || t > 23000L) && !animal.level().isRaining() && animal.level().canSeeSky(animal.blockPosition());
    }

    /** Out in the sun of a hot land. */
    private boolean hot() {
        long t = animal.level().getDayTime() % 24000L;
        return t > 2000L && t < 11000L && !animal.level().isRaining() && animal.level().canSeeSky(animal.blockPosition()) && animal.level().getBiome(animal.blockPosition()).value().getBaseTemperature() >= 1.0F;
    }

    /** One of the pack already stands guard. */
    private boolean guarded() {
        return !animal.level().getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(16.0D, 8.0D, 16.0D),
                o -> o != animal && o.kind() == animal.kind() && o.dinoAction() == DinoAnimations.ACT_WATCH).isEmpty();
    }

    private double size() {
        return animal.getScale() * animal.getAgeScale();
    }

    /** Leaves at the height of its mouth, the nearest of some tries. */
    private BlockPos findLeaves() {
        double s = size();
        BlockPos best = null;
        for (int i = 0; i < 90; i++) {
            BlockPos p = animal.blockPosition().offset(animal.getRandom().nextInt(21) - 10, Mth.floor(Mth.lerp(animal.getRandom().nextDouble(), 2.8D, 5.4D) * s), animal.getRandom().nextInt(21) - 10);
            if (animal.level().getBlockState(p).is(BlockTags.LEAVES) && (best == null || flat(p) < flat(best))) best = p;
        }
        return best;
    }

    /** A block to sit on that rises above its surroundings (termite hill, rock, edge of a slope): the highest of some tries. */
    private BlockPos findHeight() {
        BlockPos best = null;
        for (int i = 0; i < 80; i++) {
            BlockPos p = animal.blockPosition().offset(animal.getRandom().nextInt(25) - 12, 0, animal.getRandom().nextInt(25) - 12);
            p = animal.level().getHeightmapPos(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, p).below();
            int up = p.getY() + 1 - animal.blockPosition().getY();
            if (up < 1 || up > 6 || best != null && p.getY() <= best.getY() || !animal.level().getBlockState(p).isFaceSturdy(animal.level(), p, net.minecraft.core.Direction.UP)) continue;
            int lower = 0;
            for (net.minecraft.core.Direction d : net.minecraft.core.Direction.Plane.HORIZONTAL) if (animal.level().getBlockState(p.relative(d, 2)).getCollisionShape(animal.level(), p.relative(d, 2)).isEmpty()) lower++;
            if (lower >= 2) best = p;
        }
        return best;
    }

    private boolean walksThere() {
        return pastime.place() == LivingHabits.Place.WALLOW || pastime.place() == LivingHabits.Place.HEIGHT;
    }

    /** Mud, or earth right beside water, with room to lie down: the nearest of some tries. */
    private BlockPos findWallow() {
        BlockPos best = null;
        for (int i = 0; i < 60; i++) {
            BlockPos p = animal.blockPosition().offset(animal.getRandom().nextInt(21) - 10, animal.getRandom().nextInt(3) - 2, animal.getRandom().nextInt(21) - 10);
            BlockState s = animal.level().getBlockState(p);
            if (!s.is(BlockTags.DIRT) || !animal.level().getBlockState(p.above()).getCollisionShape(animal.level(), p.above()).isEmpty()) continue;
            boolean wet = s.is(net.minecraft.world.level.block.Blocks.MUD) || animal.level().isRainingAt(p.above());
            for (net.minecraft.core.Direction d : net.minecraft.core.Direction.Plane.HORIZONTAL) wet |= animal.level().getFluidState(p.relative(d)).is(FluidTags.WATER) || animal.level().getFluidState(p.relative(d, 2)).is(FluidTags.WATER);
            if (wet && !animal.level().getFluidState(p.above()).is(FluidTags.WATER) && (best == null || flat(p) < flat(best))) best = p;
        }
        return best;
    }

    /** true once it stands on the wet spot, or on the height */
    private boolean atWallow() {
        if (flat(leaves) < (pastime.place() == LivingHabits.Place.HEIGHT ? 0.6D : 1.0D) && animal.getY() > leaves.getY() + 0.5D) {
            animal.getNavigation().stop();
            return true;
        }
        if (walk % 20 == 0 && animal.onGround() && !animal.getNavigation().moveTo(leaves.getX() + 0.5D, leaves.getY() + 1.0D, leaves.getZ() + 0.5D, 1.0D)) walk = 0;
        return false;
    }

    /** rolls over at ticks 22 to 48 and 90 to 115 of the clip: mud splashes to that side; it cools, puts out flames and keeps insects off */
    private void wallow(int t) {
        if (!(animal.level() instanceof ServerLevel level)) return;
        if (t == 150) animal.heal(4.0F);
        if (t == 40) animal.clearFire();
        boolean left = t >= 22 && t <= 48, right = t >= 90 && t <= 115;
        if (!left && !right || t % 3 != 0) return;
        Vec3 side = Vec3.directionFromRotation(0.0F, animal.yBodyRot + (left ? 90.0F : -90.0F)).scale(0.9D * size());
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, net.minecraft.world.level.block.Blocks.MUD.defaultBlockState()), animal.getX() + side.x, animal.getY() + 0.2D, animal.getZ() + side.z,
                12, 0.8D * size(), 0.1D, 0.8D * size(), 0.1D);
        if (t % 12 == 0) animal.playSound(SoundEvents.MUD_STEP, 1.2F, 0.6F);
    }

    private double flat(BlockPos p) {
        double dx = p.getX() + 0.5D - animal.getX(), dz = p.getZ() + 0.5D - animal.getZ();
        return Math.sqrt(dx * dx + dz * dz);
    }

    /** true once it stands before the leaves and looks at them */
    private boolean atLeaves() {
        double reach = 2.8D * size(), d = flat(leaves);
        if (d > reach + 0.6D && walk % 20 == 0 && animal.onGround()) {
            Vec3 to = Vec3.atBottomCenterOf(leaves), from = new Vec3(animal.getX() - to.x, 0.0D, animal.getZ() - to.z).normalize().scale(reach);
            if (!animal.getNavigation().moveTo(to.x + from.x, animal.getY(), to.z + from.z, 1.0D)) walk = 0;
        }
        if (d > reach + 0.6D) return false;
        animal.getNavigation().stop();
        float want = (float) (Mth.atan2(leaves.getZ() + 0.5D - animal.getZ(), leaves.getX() + 0.5D - animal.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        animal.turnTo(want, 5.0F);
        return Math.abs(Mth.wrapDegrees(want - animal.getYRot())) < 4.0F;
    }

    @Override
    public void start() {
        left = pastime.ticks();
        animal.getNavigation().stop();
        walk = pastime.place() == LivingHabits.Place.LEAVES || walksThere() ? 300 : -1;
        if (walk < 0) animal.setDinoAction(pastime.act());
    }

    @Override
    public boolean canContinueToUse() {
        return left > 0 && calm();
    }

    @Override
    public void tick() {
        if (walk >= 0) {
            if (walksThere() ? atWallow() : atLeaves()) {
                walk = -1;
                animal.setDinoAction(pastime.act());
            } else if (--walk <= 0) {
                left = 0;
            }
            return;
        }
        left--;
        int t = pastime.ticks() - left;
        if (pastime.act() == DinoAnimations.ACT_BASK) animal.turnTo(-90.0F, 4.0F); // belly to the rising sun
        if (pastime.act() == DinoAnimations.ACT_DIG) dig((t - DinoAnimations.BLEND) % 160);
        if (pastime.place() == LivingHabits.Place.WALLOW) wallow(t);
        else if (pastime.act() == DinoAnimations.ACT_DUSTBATH) dust((t - DinoAnimations.BLEND) % 100);
        if (pastime.place() == LivingHabits.Place.LEAVES) strip((t - DinoAnimations.BLEND) % 112);
        else if (pastime.act() == DinoAnimations.ACT_EAT && (t - DinoAnimations.BLEND) % 112 == 20) animal.playSound(SoundEvents.GRASS_BREAK, 0.8F, 0.7F);
        if (pastime.act() == DinoAnimations.ACT_DRINK && t % 100 == 60) animal.playSound(SoundEvents.GENERIC_DRINK, 0.7F, 0.6F);
    }

    /** the twig slips through the lips at tick 26 to 34 */
    private void strip(int t) {
        if (t != 28 || !(animal.level() instanceof ServerLevel level)) return;
        BlockState leaf = level.getBlockState(leaves);
        if (!leaf.is(BlockTags.LEAVES)) {
            left = 0;
            return;
        }
        Vec3 f = Vec3.directionFromRotation(0.0F, animal.yBodyRot).scale(2.3D * size());
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, leaf), animal.getX() + f.x, animal.getY() + 4.1D * size(), animal.getZ() + f.z, 14, 0.15D, 0.15D, 0.15D, 0.03D);
        animal.playSound(SoundEvents.AZALEA_LEAVES_HIT, 0.9F, 0.8F);
    }

    /** scratches until tick 90 of the clip, then eats what it found */
    private void dig(int t) {
        if (t < 0 || !(animal.level() instanceof ServerLevel level)) return;
        if (t < 90 && t % 4 == 0) kickUp(animal, level, 3);
        if (t > 100 && t < 146 && t % 12 == 0) animal.playSound(SoundEvents.FOX_EAT, 0.35F, 1.7F);
        if (t == 146) animal.heal(1.0F);
    }

    /** Earth thrown back between the hind legs. */
    static void kickUp(GeneAnimalEntity animal, ServerLevel level, int grains) {
        BlockState ground = level.getBlockState(animal.getBlockPosBelowThatAffectsMyMovement());
        if (ground.isAir()) return;
        Vec3 f = Vec3.directionFromRotation(0.0F, animal.yBodyRot).scale(0.12D);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), animal.getX() + f.x, animal.getY() + 0.05D, animal.getZ() + f.z, grains, 0.08D, 0.02D, 0.08D, 0.04D);
        if (animal.tickCount % 2 == 0) animal.playSound(ground.getSoundType().getHitSound(), 0.35F, 1.4F);
    }

    /** scoops at tick 20, lets go at 52 to 62: the earth it stands on rains down on its back */
    private void dust(int t) {
        if (!(animal.level() instanceof ServerLevel level)) return;
        BlockState ground = level.getBlockState(front());
        if (ground.isAir()) return;
        BlockParticleOption grains = new BlockParticleOption(ParticleTypes.BLOCK, ground);
        Vec3 f = Vec3.directionFromRotation(0.0F, animal.yBodyRot);
        double s = animal.getScale() * animal.getAgeScale();
        if (t == 12 || t == 26) {
            level.sendParticles(grains, animal.getX() + f.x * 2.9D * s, animal.getY() + 0.1D, animal.getZ() + f.z * 2.9D * s, 12, 0.2D, 0.05D, 0.2D, 0.05D);
            animal.playSound(SoundEvents.SAND_HIT, 0.8F, 0.6F);
        } else if (t >= 52 && t <= 62 && t % 2 == 0) {
            float k = (t - 52) / 10.0F;
            double ahead = Mth.lerp(k, 2.2D, 0.2D) * s;
            level.sendParticles(grains, animal.getX() + f.x * ahead, animal.getY() + 3.3D * s, animal.getZ() + f.z * ahead, 22, 0.5D * s, 0.15D, 0.5D * s, 0.02D);
            if (t == 54) animal.playSound(SoundEvents.SAND_FALL, 1.0F, 0.7F);
        }
    }

    @Override
    public void stop() {
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        wait = 160 + animal.getRandom().nextInt(300);
        pastime = null;
        leaves = null;
    }
}
