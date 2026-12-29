package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.monster.Endermite;
import net.minecraft.world.entity.monster.Silverfish;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;

import java.util.EnumSet;

/**
 * 2.0.74: the tongue of a chameleon (LivingHabits.tongue): creeps up, aims with both eyes, shoots. Silverfish and endermites are pulled in and eaten whole;
 * food held out by a player is taken from the hand, which feeds it like any animal (love, or growth of a young one).
 */
public class LivingTongueGoal extends Goal {
    /** Ticks of the "lash" clip, and the one at which the tongue is out. */
    private static final int CLIP = 40;
    private static final int HITS = 11;
    private final GeneAnimalEntity animal;
    private final LivingHabits habits;
    private LivingEntity prey;
    private int wait = 20;
    private int creep;
    private int time;

    public LivingTongueGoal(GeneAnimalEntity animal, LivingHabits habits) {
        this.animal = animal;
        this.habits = habits;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private boolean wants(LivingEntity e) {
        if (!e.isAlive()) return false;
        if (e instanceof Silverfish || e instanceof Endermite) return true;
        return e instanceof Player p && !p.isSpectator() && hand(p) != null && (animal.isBaby() || animal.getAge() == 0 && animal.canFallInLove());
    }

    private InteractionHand hand(Player p) {
        for (InteractionHand h : InteractionHand.values()) if (animal.isFood(p.getItemInHand(h))) return h;
        return null;
    }

    private double gap() {
        return Math.sqrt(Math.pow(prey.getX() - animal.getX(), 2) + Math.pow(prey.getZ() - animal.getZ(), 2)) - prey.getBbWidth() * 0.5D;
    }

    private double reach() {
        return habits.tongue * animal.getScale() * animal.getAgeScale();
    }

    @Override
    public boolean canUse() {
        if (--wait > 0) return false;
        wait = 10;
        if (animal.hurtTime > 0 || animal.isInLove() || animal.isInWater() || !animal.onGround()) return false;
        prey = null;
        for (LivingEntity e : animal.level().getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(6.0D, 2.0D, 6.0D), this::wants)) {
            if ((prey == null || animal.distanceToSqr(e) < animal.distanceToSqr(prey)) && animal.hasLineOfSight(e)) prey = e;
        }
        return prey != null;
    }

    @Override
    public void start() {
        creep = 600;
        time = 0;
    }

    @Override
    public boolean canContinueToUse() {
        return prey != null && animal.hurtTime == 0 && (time > 0 ? time < CLIP : creep > 0 && wants(prey) && animal.distanceTo(prey) < 9.0F);
    }

    @Override
    public void tick() {
        if (time == 0) {
            creep--;
            animal.getLookControl().setLookAt(prey, 30.0F, 30.0F);
            if (gap() > reach()) {
                if (gap() < 1.5D) {
                    animal.getNavigation().stop();
                    animal.getMoveControl().setWantedPosition(prey.getX(), prey.getY(), prey.getZ(), habits.pace);
                } else if (animal.getNavigation().isDone() || creep % 40 == 0) animal.getNavigation().moveTo(prey, habits.pace * 1.2D);
                return;
            }
            animal.getNavigation().stop();
            animal.faceSlowly(prey, 15.0F);
            float want = (float) (net.minecraft.util.Mth.atan2(prey.getZ() - animal.getZ(), prey.getX() - animal.getX()) * net.minecraft.util.Mth.RAD_TO_DEG) - 90.0F;
            if (Math.abs(net.minecraft.util.Mth.wrapDegrees(want - animal.getYRot())) > 5.0F) return;
            animal.setDinoAction(DinoAnimations.ACT_LASH);
        }
        time++;
        if (time < HITS && prey.isAlive()) animal.faceSlowly(prey, 6.0F);
        if (time == HITS) catchIt();
        if (time == 24 || time == 30) animal.playSound(SoundEvents.FROG_EAT, 0.3F, 1.7F);
    }

    private void catchIt() {
        animal.playSound(SoundEvents.FROG_TONGUE, 0.6F, 1.5F);
        if (!(animal.level() instanceof ServerLevel level) || !wants(prey) || gap() > reach() + 0.35D) return; // too late, it is gone
        if (prey instanceof Player p) {
            ItemStack food = p.getItemInHand(hand(p));
            level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, food.copyWithCount(1)), animal.getX(), animal.getY() + 0.15D, animal.getZ(), 6, 0.08D, 0.05D, 0.08D, 0.02D);
            food.consume(1, p);
            if (animal.isBaby()) animal.ageUp(net.minecraft.world.entity.AgeableMob.getSpeedUpSecondsWhenFeeding(-animal.getAge()), true);
            else animal.setInLove(p);
        } else {
            level.sendParticles(ParticleTypes.SMOKE, prey.getX(), prey.getY() + 0.1D, prey.getZ(), 3, 0.05D, 0.05D, 0.05D, 0.0D);
            prey.discard();
            animal.toxic = true; // wild insects bring the poison back (dart frogs)
        }
        animal.heal(3.0F);
    }

    @Override
    public void stop() {
        if (animal.dinoAction() == DinoAnimations.ACT_LASH) animal.setDinoAction(DinoAnimations.ACT_NONE);
        animal.getNavigation().stop();
        prey = null;
        wait = 60;
    }
}
