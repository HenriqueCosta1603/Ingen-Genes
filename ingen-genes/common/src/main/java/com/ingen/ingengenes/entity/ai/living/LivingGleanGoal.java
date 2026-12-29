package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import dev.architectury.event.EventResult;
import dev.architectury.event.events.common.BlockEvent;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.animal.Pig;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.77: worms for nothing (LivingHabits.gleans): the robin comes to fresh earth that a player has just dug up, and keeps close to a pig, as it does with a wild boar that roots about.
 * It picks the worm up almost between the feet, and is not shy of the one who dug for five minutes.
 */
public class LivingGleanGoal extends Goal {
    private static final double FAR = 14.0D;
    private static final int BITE = 5, END = 16;
    private final GeneAnimalEntity bird;
    private final double pace;
    private Vec3 spot;
    private Pig pig;
    private boolean fresh;
    private int wait = 40, ticks, peck;

    public LivingGleanGoal(GeneAnimalEntity bird, double pace) {
        this.bird = bird;
        this.pace = pace;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    public static void init() {
        BlockEvent.BREAK.register((level, pos, state, player, xp) -> {
            if (level instanceof ServerLevel server && state.is(BlockTags.DIRT) && !player.isSpectator())
                for (GeneAnimalEntity b : server.getEntitiesOfClass(GeneAnimalEntity.class, new AABB(pos).inflate(FAR, 6.0D, FAR), b -> LivingHabits.of(b.kind()).gleans && !b.isBaby())) {
                    b.dug = pos.immutable();
                    b.dugUntil = b.tickCount + 200;
                    b.digger = player;
                    b.trustUntil = Math.max(b.trustUntil, server.getGameTime() + 400L);
                }
            return EventResult.pass();
        });
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    private boolean calm() {
        return bird.flight() == BaseDinoEntity.FLIGHT_NONE && bird.onGround() && bird.hurtTime == 0 && !bird.isDinoSleeping() && !bird.isInLove() && !bird.isLeashed() && !bird.isPassenger();
    }

    @Override
    public boolean canUse() {
        if (wait > 0) wait--;
        if (bird.dug != null && bird.tickCount > bird.dugUntil) bird.dug = null;
        if (!calm()) return false;
        pig = null;
        if (bird.dug != null) {
            spot = Vec3.atBottomCenterOf(bird.dug);
            bird.dug = null;
            return fresh = true;
        }
        fresh = false;
        if (wait > 0) return false;
        wait = 100;
        if (bird.isBaby() || !bird.level().isDay()) return false;
        for (Pig p : bird.level().getEntitiesOfClass(Pig.class, bird.getBoundingBox().inflate(FAR, 3.0D, FAR), p -> p.isAlive() && p.onGround()))
            if (pig == null || bird.distanceToSqr(p) < bird.distanceToSqr(pig)) pig = p;
        if (pig == null) return false;
        spot = beside(pig);
        return true;
    }

    /** Earth close to the pig, on the side where the bird is. */
    private Vec3 beside(Pig p) {
        Vec3 way = bird.position().subtract(p.position()).multiply(1.0D, 0.0D, 1.0D);
        return p.position().add((way.lengthSqr() < 0.01D ? new Vec3(1.0D, 0.0D, 0.0D) : way.normalize()).yRot((bird.getRandom().nextFloat() - 0.5F) * 1.6F).scale(1.1D));
    }

    @Override
    public boolean canContinueToUse() { return calm() && ticks < 260 && peck < END; }

    @Override
    public void start() {
        ticks = peck = 0;
        bird.setDinoAction(DinoAnimations.ACT_NONE);
    }

    @Override
    public void stop() {
        bird.getNavigation().stop();
        wait = pig != null ? 200 + bird.getRandom().nextInt(400) : 20;
        pig = null;
    }

    @Override
    public void tick() {
        ticks++;
        bird.getLookControl().setLookAt(spot.x, spot.y, spot.z, 30.0F, 50.0F);
        if (peck > 0) {
            bird.getNavigation().stop();
            if (++peck == BITE) worm();
            return;
        }
        double d = bird.position().subtract(spot).horizontalDistance();
        if (d > (fresh ? 0.85D : 0.4D)) { // at the edge of the hole
            if (ticks > 5 && bird.getNavigation().isDone() && d < 2.5D && ticks < 200) bird.getMoveControl().setWantedPosition(spot.x, spot.y, spot.z, pace);
            else if (ticks % 10 == 1) bird.getNavigation().moveTo(spot.x, spot.y, spot.z, d > 2.0D ? pace * 1.9D : pace);
            return;
        }
        bird.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        peck = 1;
    }

    private void worm() {
        if (!(bird.level() instanceof ServerLevel level)) return;
        Vec3 bill = bird.position().add(Vec3.directionFromRotation(0.0F, bird.yBodyRot).scale(0.12D));
        BlockState earth = level.getBlockState(BlockPos.containing(bird.getX(), bird.getY() - 0.2D, bird.getZ()));
        if (!earth.isAir()) level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, earth), bill.x, bill.y + 0.05D, bill.z, 5, 0.05D, 0.02D, 0.05D, 0.0D);
        bird.playSound(SoundEvents.PARROT_EAT, 0.4F, 1.4F);
        bird.heal(1.0F);
        if (!fresh) return;
        bird.trustUntil = Math.max(bird.trustUntil, level.getGameTime() + 6000L);
        if (bird.digger != null && bird.getRandom().nextInt(3) == 0) bird.callOut(); // thanks
    }
}
