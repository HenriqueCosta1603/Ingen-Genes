package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.animal.Fox;
import net.minecraft.world.entity.animal.Ocelot;
import net.minecraft.world.entity.animal.Wolf;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.state.BlockState;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * 2.0.74: life with a burrow (LivingHabits.burrows). Whoever sees danger barks (the guard on its mound sees twice as far) and the whole pack digs itself in,
 * waits, puts the head out and comes up again when the coast is clear. The nights are spent under the ground too.
 * On ground too hard to dig they run.
 */
public class LivingBurrowGoal extends Goal {
    private enum Step { STARTLED, RUN, DIG, UNDER, PEEK, DONE }

    private static final int DIG_TICKS = 24;
    private static final double SIGHT = 10.0D;
    private static final double GUARD_SIGHT = 24.0D;
    private final GeneAnimalEntity animal;
    private final LivingHabits habits;
    private Step step = Step.DONE;
    private int time;
    private int delay;
    @Nullable
    private LivingEntity danger;

    public LivingBurrowGoal(GeneAnimalEntity animal, LivingHabits habits) {
        this.animal = animal;
        this.habits = habits;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private boolean night() {
        long t = animal.level().getDayTime() % 24000L;
        return habits.nocturnal ? t > 500L && t < 11500L : t > 13000L && t < 23200L;
    }

    /** Somebody who would eat it, or an armed enemy: seen, not merely near. */
    private boolean frightening(LivingEntity e) {
        if (e == animal || !e.isAlive() || habits.mobs != null && habits.mobs.test(e)) return false;
        if (e instanceof Player p) return p == animal.getLastHurtByMob() && EntitySelector.NO_CREATIVE_OR_SPECTATOR.test(p) && animal.tickCount - animal.getLastHurtByMobTimestamp() < 600;
        if (e instanceof Monster || e instanceof Fox || e instanceof Ocelot) return true;
        if (e instanceof Wolf w) return !w.isTame();
        if (e instanceof GeneAnimalEntity g) return !g.isBaby() && LivingHabits.of(g.kind()).prey != null || g.kind().foodTag.equals("carnivore_food") && g.kind().damage >= 4.0D;
        return e instanceof BaseDinoEntity d && d.getBbWidth() > 0.5F && com.ingen.ingengenes.entity.ai.DinoTemperament.of(d.speciesId()).diet() != com.ingen.ingengenes.entity.ai.DinoTemperament.Diet.HERBIVORE;
    }

    @Nullable
    private LivingEntity look(double range) {
        List<LivingEntity> all = animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(range, 8.0D, range), this::frightening);
        LivingEntity best = null;
        for (LivingEntity e : all) {
            if (animal.distanceToSqr(e) < range * range && (best == null || animal.distanceToSqr(e) < animal.distanceToSqr(best)) && animal.hasLineOfSight(e)) best = e;
        }
        return best;
    }

    private boolean soft() {
        return soft(animal);
    }

    /** It stands on ground it can dig itself into. */
    static boolean soft(GeneAnimalEntity animal) {
        BlockPos below = BlockPos.containing(animal.getX(), animal.getY() - 0.2D, animal.getZ());
        return soft(animal.level().getBlockState(below));
    }

    static boolean soft(BlockState s) {
        return s.is(BlockTags.DIRT) || s.is(BlockTags.SAND) || s.is(net.minecraft.world.level.block.Blocks.GRAVEL);
    }

    @Override
    public boolean canUse() {
        if (animal.tickCount < animal.digAgain) return false;
        if (animal.isInWater() || animal.isLeashed() || animal.isPassenger()) return false;
        long now = animal.level().getGameTime();
        if ((animal.tickCount + animal.getId()) % 10 == 0 && now >= animal.alarmUntil) {
            boolean guard = animal.dinoAction() == DinoAnimations.ACT_WATCH;
            danger = look(guard ? GUARD_SIGHT : SIGHT);
            if (danger != null) {
                animal.callOut();
                for (GeneAnimalEntity e : animal.level().getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(24.0D, 8.0D, 24.0D), o -> o.kind() == animal.kind())) {
                    e.alarmUntil = now + 200L;
                }
            }
        }
        return now < animal.alarmUntil || night() && soft() && animal.getTarget() == null && animal.onGround() && !animal.isInLove() && animal.getRandom().nextInt(100) == 0;
    }

    private void go(Step s) {
        step = s;
        time = 0;
        if (s != Step.RUN) animal.getNavigation().stop();
        animal.setDinoAction(switch (s) {
            case DIG -> DinoAnimations.ACT_HIDE;
            case UNDER -> DinoAnimations.ACT_BURROW;
            case PEEK -> DinoAnimations.ACT_LURK;
            default -> DinoAnimations.ACT_NONE;
        });
    }

    @Override
    public void start() {
        animal.setTarget(null);
        delay = animal.getRandom().nextInt(8) + (animal.tickCount % 10 == 0 ? 0 : 2);
        go(Step.STARTLED);
    }

    @Override
    public boolean canContinueToUse() {
        return step != Step.DONE;
    }

    private boolean threatened() {
        return animal.level().getGameTime() < animal.alarmUntil;
    }

    @Override
    public void tick() {
        time++;
        if (animal.dugOut) {
            animal.dugOut = false;
            animal.digAgain = animal.tickCount + 80;
            if (animal.level() instanceof ServerLevel level) LivingPastimeGoal.kickUp(animal, level, 12);
            go(Step.DONE);
            return;
        }
        if ((step == Step.DIG || step == Step.UNDER || step == Step.PEEK) && (!soft() || animal.isInWater())) { // somebody took the ground away
            go(Step.DONE);
            return;
        }
        switch (step) {
            case STARTLED -> {
                if (time > delay) go(soft() && animal.onGround() ? Step.DIG : Step.RUN);
            }
            case RUN -> {
                if (time % 10 == 1) {
                    LivingEntity from = look(GUARD_SIGHT);
                    if (from != null) animal.runFrom(from);
                    else if (!threatened()) go(Step.DONE);
                }
                if (step == Step.RUN && time > 20 && soft() && animal.onGround()) go(Step.DIG);
                else if (time > 200) go(Step.DONE);
            }
            case DIG -> {
                if (animal.level() instanceof ServerLevel level && time % 2 == 0) LivingPastimeGoal.kickUp(animal, level, 6);
                if (time >= DIG_TICKS) go(Step.UNDER);
            }
            case UNDER -> {
                if (time % 40 == 0 && animal.getHealth() < animal.getMaxHealth()) animal.heal(1.0F);
                if (time > 80 && !threatened() && !(night() && animal.getRandom().nextInt(400) != 0) && animal.getRandom().nextInt(20) == 0) go(Step.PEEK);
            }
            case PEEK -> {
                if (time == 1 && animal.level() instanceof ServerLevel level) LivingPastimeGoal.kickUp(animal, level, 8);
                if (time % 10 == 5 && look(SIGHT) != null) go(Step.UNDER);
                else if (time >= 60) {
                    if (night()) go(Step.UNDER);
                    else {
                        if (animal.level() instanceof ServerLevel level) LivingPastimeGoal.kickUp(animal, level, 12);
                        go(Step.DONE);
                    }
                }
            }
            default -> { }
        }
    }

    @Override
    public void stop() {
        step = Step.DONE;
        animal.alarmUntil = 0L;
        danger = null;
        animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.playSound(SoundEvents.FOX_SNIFF, 0.4F, Mth.nextFloat(animal.getRandom(), 1.5F, 1.8F));
    }
}
