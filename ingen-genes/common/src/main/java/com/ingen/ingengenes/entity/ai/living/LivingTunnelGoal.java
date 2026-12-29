package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.animal.Cat;
import net.minecraft.world.entity.animal.Fox;
import net.minecraft.world.entity.animal.Ocelot;
import net.minecraft.world.entity.animal.Wolf;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * 2.0.77: life of a mole (LivingHabits.tunnels). It digs itself in, travels under the turf, so that only a line of crumbling earth shows where it is, eats the worms it meets, looks out
 * of a fresh molehill and climbs out. Whoever frightens it sends it down at once, and it comes up somewhere else.
 */
public class LivingTunnelGoal extends Goal {
    private enum Step { DIG, UNDER, PEEK, DONE }

    private static final int DIG_TICKS = 24;
    /** What a molehill brings to light, now and then. */
    private static final Item[] FINDS = {Items.CLAY_BALL, Items.CLAY_BALL, Items.FLINT, Items.BEETROOT_SEEDS, Items.BONE_MEAL};
    private final GeneAnimalEntity animal;
    private final double pace;
    private Step step = Step.DONE;
    private int time, under, legs;
    private int wait;
    private boolean fear;

    public LivingTunnelGoal(GeneAnimalEntity animal, double pace) {
        this.animal = animal;
        this.pace = pace;
        this.wait = colony() ? 400 : 60;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    /** Those have work to do above as well (LivingColonyGoal). */
    private boolean colony() {
        return LivingHabits.of(animal.kind()).colony;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    /** A hunter, a dinosaur that eats meat, or a player who runs or comes too near. */
    static boolean frightening(GeneAnimalEntity animal, LivingEntity e) {
        if (e == animal || !e.isAlive() || e.isSpectator()) return false;
        double d = animal.distanceToSqr(e);
        if (e instanceof Player p) return EntitySelector.NO_CREATIVE_OR_SPECTATOR.test(p) && !p.isShiftKeyDown() && (p.isSprinting() ? d < 25.0D : d < 4.0D && !animal.isFood(p.getMainHandItem()) && !animal.isFood(p.getOffhandItem()));
        if (e instanceof TamableAnimal t && t.isTame() && !(e instanceof Cat)) return false;
        if (e instanceof Fox || e instanceof Ocelot || e instanceof Cat || e instanceof Wolf) return true;
        if (e instanceof GeneAnimalEntity g) {
            LivingHabits h = LivingHabits.of(g.kind());
            return !g.isBaby() && (h.prey != null || h.swallows != null || h.flight != null && h.flight.swoops != null) || g.kind() == com.ingen.ingengenes.lab.GeneAnimal.OWL;
        }
        return e instanceof BaseDinoEntity o && o.temperament().hunts();
    }

    private boolean danger() {
        for (LivingEntity e : animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(7.0D, 4.0D, 7.0D), e -> frightening(animal, e))) if (animal.hasLineOfSight(e) || step == Step.UNDER) return true;
        return false;
    }

    @Override
    public boolean canUse() {
        if (animal.tickCount < animal.digAgain) return false;
        if (animal.isInWater() || animal.isLeashed() || animal.isPassenger() || animal.isInLove() || !animal.onGround() || !LivingBurrowGoal.soft(animal)) return false;
        fear = animal.frightened() || (animal.tickCount + animal.getId()) % 6 < 2 && danger();
        if (fear) return true;
        if (animal.gang != null) return false; // busy with the others
        if (--wait > 0) return false;
        wait = 60;
        return !animal.isBaby();
    }

    @Override
    public void start() {
        animal.setTarget(null);
        under = 0;
        legs = 1 + animal.getRandom().nextInt(3);
        go(Step.DIG);
    }

    private void go(Step s) {
        step = s;
        time = 0;
        animal.getNavigation().stop();
        animal.setDinoAction(switch (s) {
            case DIG -> DinoAnimations.ACT_HIDE;
            case UNDER -> DinoAnimations.ACT_BURROW;
            case PEEK -> DinoAnimations.ACT_LURK;
            default -> DinoAnimations.ACT_NONE;
        });
    }

    @Override
    public boolean canContinueToUse() {
        return step != Step.DONE;
    }

    /** Soft ground some blocks away, on the way to which it need not leave the ground. */
    @Nullable
    private Vec3 next() {
        for (int i = 0; i < 24; i++) {
            float a = animal.getRandom().nextFloat() * Mth.TWO_PI, d = 4.0F + animal.getRandom().nextFloat() * 6.0F;
            Vec3 way = new Vec3(Mth.cos(a), 0.0D, Mth.sin(a));
            BlockPos p = null;
            int y = animal.blockPosition().getY();
            for (double k = 1.0D; k <= d; k += 0.5D) {
                BlockPos q = open(BlockPos.containing(animal.getX() + way.x * k, y, animal.getZ() + way.z * k));
                if (q == null) break;
                p = q;
                y = q.getY();
            }
            if (p != null && p.distToCenterSqr(animal.position()) > 9.0D) return Vec3.atBottomCenterOf(p);
        }
        return null;
    }

    /** The air above diggable ground here, one step up or down. */
    @Nullable
    private BlockPos open(BlockPos p) {
        for (int up = 1; up >= -1; up--) {
            BlockPos q = p.above(up);
            BlockState below = animal.level().getBlockState(q.below());
            if (LivingBurrowGoal.soft(below) && animal.level().getBlockState(q).getCollisionShape(animal.level(), q).isEmpty() && animal.level().getFluidState(q).isEmpty()) return q;
        }
        return null;
    }

    @Override
    public void tick() {
        time++;
        if (!(animal.level() instanceof ServerLevel level)) return;
        if (animal.dugOut) {
            animal.dugOut = false;
            animal.digAgain = animal.tickCount + 80;
            heap(level, 14);
            go(Step.DONE);
            return;
        }
        if (!LivingBurrowGoal.soft(animal) && animal.onGround() && (step != Step.UNDER || time > 6) || animal.isInWater()) { // the soil ends here, or somebody took it away
            if (step == Step.UNDER) heap(level, 14);
            go(Step.DONE);
            return;
        }
        switch (step) {
            case DIG -> {
                if (time % 2 == 0) LivingPastimeGoal.kickUp(animal, level, 3);
                if (time >= DIG_TICKS) go(Step.UNDER);
            }
            case UNDER -> {
                under++;
                if (animal.getNavigation().isDone() && time > 4) {
                    boolean chased = under < 400 && (animal.frightened() || danger());
                    if (legs-- > 0 || chased) {
                        Vec3 to = next();
                        if (to != null) animal.getNavigation().moveTo(to.x, to.y, to.z, pace * (fear ? 1.5D : 1.0D));
                        time = 0;
                    }
                    if (legs < 0 && !chased) go(Step.PEEK);
                } else if (time > 240) go(Step.PEEK);
                if (step != Step.UNDER) break;
                if (time % 4 == 0 && animal.getDeltaMovement().horizontalDistanceSqr() > 1.0E-4D) crumble(level, 2);
                if (under % 9 == 0) animal.playSound(SoundEvents.ROOTED_DIRT_BREAK, 0.18F, 0.8F + animal.getRandom().nextFloat() * 0.3F);
                if (under % 70 == 0) { // a worm
                    animal.heal(1.0F);
                    animal.playSound(SoundEvents.GENERIC_EAT, 0.12F, 1.9F);
                }
            }
            case PEEK -> {
                if (time == 1) heap(level, 10);
                if (time % 10 == 5 && danger()) {
                    fear = true;
                    legs = 2;
                    under = 0;
                    go(Step.UNDER);
                } else if (time >= 60) {
                    heap(level, 5);
                    go(Step.DONE);
                }
            }
            default -> { }
        }
    }

    /** The turf lifts where it passes. */
    private void crumble(ServerLevel level, int grains) {
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, level.getBlockState(animal.getBlockPosBelowThatAffectsMyMovement())), animal.getX(), animal.getY() + 0.04D, animal.getZ(), grains, 0.10D, 0.01D, 0.10D, 0.02D);
    }

    /** A molehill is thrown up. */
    private void heap(ServerLevel level, int grains) {
        crumble(level, grains);
        animal.playSound(SoundEvents.ROOTED_DIRT_BREAK, 0.4F, 1.1F);
        if (step == Step.PEEK && time == 1 && !fear && animal.getRandom().nextInt(6) == 0 && level.getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT)) {
            ItemEntity find = new ItemEntity(level, animal.getX(), animal.getY() + 0.2D, animal.getZ(), new ItemStack(FINDS[animal.getRandom().nextInt(FINDS.length)]));
            find.setDeltaMovement(Vec3.directionFromRotation(0.0F, animal.yBodyRot).scale(0.08D).add(0.0D, 0.18D, 0.0D));
            level.addFreshEntity(find);
        }
    }

    @Override
    public void stop() {
        step = Step.DONE;
        fear = false;
        animal.getNavigation().stop();
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        wait = (150 + animal.getRandom().nextInt(350)) * (colony() ? 3 : 1); // counts every other tick
    }
}
