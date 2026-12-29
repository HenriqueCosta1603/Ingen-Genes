package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/** 2.0.78: the male picks up a pebble where there is gravel or rock, carries it to a female and lays it before her feet (LivingHabits.pebbles); sometimes a pair comes of it. */
public class LivingPebbleGoal extends Goal {
    private final GeneAnimalEntity bird;
    private final double pace;
    private BlockPos stones;
    private GeneAnimalEntity mate;
    private int wait = 300, time, pick, bow;

    public LivingPebbleGoal(GeneAnimalEntity bird, double pace) {
        this.bird = bird;
        this.pace = pace;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    private boolean calm() { return bird.getTarget() == null && !bird.isInLove() && bird.hurtTime == 0 && !bird.isInWater() && !bird.isLeashed() && !bird.isDinoSleeping() && !bird.frightened(); }

    private static boolean stony(BlockState s) { return s.is(Blocks.GRAVEL) || s.is(BlockTags.BASE_STONE_OVERWORLD) || s.is(Blocks.COBBLESTONE) || s.is(Blocks.MOSSY_COBBLESTONE); }

    @Override
    public boolean canUse() {
        if (--wait > 0) return false;
        wait = 200;
        if (!bird.isMale() || bird.isBaby() || !calm() || !bird.onGround() || !bird.getMainHandItem().isEmpty() || bird.dinoAction() != DinoAnimations.ACT_NONE) return false;
        mate = bird.level().getEntitiesOfClass(GeneAnimalEntity.class, bird.getBoundingBox().inflate(12.0D, 4.0D, 12.0D), o -> o.kind() == bird.kind() && !o.isMale() && !o.isBaby() && !o.isInWater() && !o.isDinoSleeping()).stream()
                .min(java.util.Comparator.comparingDouble(bird::distanceToSqr)).orElse(null);
        if (mate == null) return false;
        stones = null;
        for (int i = 0; i < 120; i++) {
            BlockPos p = bird.blockPosition().offset(bird.getRandom().nextInt(19) - 9, bird.getRandom().nextInt(5) - 3, bird.getRandom().nextInt(19) - 9);
            if (stony(bird.level().getBlockState(p)) && bird.level().getBlockState(p.above()).getCollisionShape(bird.level(), p.above()).isEmpty() && bird.level().getFluidState(p.above()).isEmpty()
                    && (stones == null || p.distSqr(bird.blockPosition()) < stones.distSqr(bird.blockPosition()))) stones = p;
        }
        return stones != null;
    }

    @Override
    public void start() { time = pick = bow = 0; }

    @Override
    public boolean canContinueToUse() { return calm() && time < 900 && stones != null && mate != null && mate.isAlive() && !mate.isInWater(); }

    private double flat(Vec3 p) { return p.subtract(bird.position()).horizontalDistance(); }

    @Override
    public void tick() {
        time++;
        if (stones == null || mate == null) return;
        if (pick < 12) {
            Vec3 at = Vec3.atCenterOf(stones);
            if (pick == 0 && flat(at) > 0.8D) {
                if (time > 5 && bird.getNavigation().isDone() && flat(at) < 2.5D) bird.getMoveControl().setWantedPosition(at.x, at.y + 0.5D, at.z, pace);
                else if (time % 20 == 1) bird.getNavigation().moveTo(at.x, stones.getY() + 1, at.z, pace);
                return;
            }
            bird.getNavigation().stop();
            if (pick++ == 0) bird.setDinoAction(DinoAnimations.ACT_EAT);
            if (pick == 10) {
                bird.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.STONE_BUTTON)); // the nearest thing to a pebble
                bird.playSound(SoundEvents.GRAVEL_HIT, 0.6F, 1.4F);
            }
            if (pick == 12) bird.setDinoAction(DinoAnimations.ACT_NONE);
            return;
        }
        bird.getLookControl().setLookAt(mate, 30.0F, 30.0F);
        if (bird.distanceToSqr(mate) < 49.0D) mate.getNavigation().stop(); // she has seen it and waits
        if (bow == 0 && flat(mate.position()) > bird.getBbWidth() + 0.45D) {
            if (time % 10 == 1) bird.getNavigation().moveTo(mate, pace);
            if (bird.getNavigation().isDone()) bird.getMoveControl().setWantedPosition(mate.getX(), mate.getY(), mate.getZ(), pace);
            return;
        }
        bird.getNavigation().stop();
        mate.getNavigation().stop();
        mate.faceSlowly(bird, 12.0F);
        mate.setYHeadRot(mate.getYRot());
        bird.faceSlowly(mate, 12.0F);
        if (bow++ == 0) bird.setDinoAction(DinoAnimations.ACT_EAT); // bows down to her feet
        if (bow == 10) {
            bird.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
            bird.playSound(SoundEvents.GRAVEL_PLACE, 0.5F, 1.5F);
        }
        if (bow == 14) {
            bird.setDinoAction(DinoAnimations.ACT_DISPLAY);
            bird.callOut();
            if (bird.level() instanceof ServerLevel level) level.sendParticles(ParticleTypes.HEART, (bird.getX() + mate.getX()) * 0.5D, mate.getY() + 0.9D, (bird.getZ() + mate.getZ()) * 0.5D, 3, 0.2D, 0.1D, 0.2D, 0.0D);
        }
        if (bow < 78) return;
        if (bird.getAge() == 0 && mate.getAge() == 0 && bird.getRandom().nextInt(3) == 0 && bird.level().getEntitiesOfClass(GeneAnimalEntity.class, bird.getBoundingBox().inflate(24.0D), o -> o.kind() == bird.kind()).size() < 8) {
            bird.setInLove(null);
            mate.setInLove(null);
        }
        stones = null;
    }

    @Override
    public void stop() {
        if (bird.dinoAction() == DinoAnimations.ACT_EAT || bird.dinoAction() == DinoAnimations.ACT_DISPLAY) bird.setDinoAction(DinoAnimations.ACT_NONE);
        if (bird.getMainHandItem().is(Items.STONE_BUTTON)) bird.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
        bird.getNavigation().stop();
        wait = 2400 + bird.getRandom().nextInt(3000);
    }
}
