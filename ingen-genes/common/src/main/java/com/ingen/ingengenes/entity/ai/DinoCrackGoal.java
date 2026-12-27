package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.AbstractSkeleton;
import net.minecraft.world.entity.monster.WitherSkeleton;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Cracks bones for the marrow (Dromaeosaurus, NewDinos.cracks). It picks up a bone from the ground, or one that a player throws to it, wedges it into the
 * back teeth and bites three times; the third bite goes through. The marrow feeds and heals it, and what is left is bone meal, one more than a player gets
 * out of a bone. It also hunts skeletons (Hunt), which run from it as they do from wolves.
 * Fact: the bite was reckoned nearly three times as strong as that of Velociraptor (Therrien et al. 2005), and the teeth are much more worn than those of
 * its relatives. That it lived on marrow is a guess.
 */
public class DinoCrackGoal extends Goal {
    /** Length of the crack clip in ticks, the tick at which the jaws close on the bone, and the three bites. */
    private static final int LENGTH = 66, TAKE = 10;
    private static final int[] BITES = {24, 33, 42};
    private static final int MEAL = 4;
    /** How far it looks for bones; after a hunt, during which the skeletons ran, it goes back further. */
    private static final int RANGE = 12, KEEN_RANGE = 20;

    private final BaseDinoEntity dino;
    @Nullable
    private ItemEntity bone;
    /** Ticks for which it wants the bones around it even when it is not hungry: a player threw one, or it brought down a skeleton. */
    private int keenUntil;
    private int nextLook;
    private int ticks = -1, walked;
    private boolean over;

    public DinoCrackGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    /** A player holds out a bone: it is thrown in front of its feet. True = it takes it. */
    public boolean offer(Player player, ItemStack stack) {
        if (bone != null || !fit()) return false;
        Vec3 to = player.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        to = to.lengthSqr() < 0.01D ? dino.getForward() : to.normalize();
        double d = Math.min(reach(), player.distanceTo(dino) * 0.6D);
        ItemEntity e = new ItemEntity(dino.level(), dino.getX() + to.x * d, dino.getY() + 0.5D, dino.getZ() + to.z * d, stack.copyWithCount(1), 0.0D, 0.0D, 0.0D);
        e.setPickUpDelay(60);
        dino.level().addFreshEntity(e);
        dino.playSound(SoundEvents.ITEM_PICKUP, 0.4F, 0.7F);
        bone = e;
        return true;
    }

    public void keen() {
        keenUntil = dino.tickCount + 600;
        nextLook = 0;
    }

    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.6F && dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping()
                && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isInLove() && dino.hurtTime == 0;
    }

    /** From its middle to the bone under its snout. */
    private double reach() {
        return NewDinos.cracks(dino.speciesId()) * dino.getAgeScale() * dino.getScale();
    }

    private static boolean lies(@Nullable ItemEntity e) {
        return e != null && e.isAlive() && e.getItem().is(Items.BONE);
    }

    @Override
    public boolean canUse() {
        if (!dino.gift().isEmpty()) spit(); // the world was saved while it had a bone between its teeth
        if (!fit()) {
            bone = null;
            return false;
        }
        if (lies(bone)) return true;
        bone = null;
        boolean keen = dino.tickCount < keenUntil;
        if (dino.tickCount < nextLook || !keen && dino.hunger() < 30.0F) return false;
        nextLook = dino.tickCount + 20 + dino.getRandom().nextInt(20);
        double best = Double.MAX_VALUE;
        int range = keen ? KEEN_RANGE : RANGE;
        for (ItemEntity e : dino.level().getEntitiesOfClass(ItemEntity.class, dino.getBoundingBox().inflate(range, 3.0D, range), DinoCrackGoal::lies)) {
            double d = dino.distanceToSqr(e);
            if (d < best && e.onGround()) {
                best = d;
                bone = e;
            }
        }
        return bone != null;
    }

    @Override
    public boolean canContinueToUse() {
        return !over && fit() && (ticks >= TAKE || lies(bone));
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        ticks = -1;
        walked = 0;
        over = false;
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_CRACK) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        spit();
        bone = null;
        nextLook = dino.tickCount + 30;
    }

    private void spit() {
        if (dino.gift().isEmpty()) return;
        dino.spawnAtLocation(dino.gift());
        dino.setGift(ItemStack.EMPTY);
    }

    @Override
    public void tick() {
        if (ticks < 0) {
            approach();
            return;
        }
        ticks++;
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_CRACK);
        if (ticks < TAKE && bone != null) face(bone.getX(), bone.getZ(), 12.0F);
        else dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        if (ticks == TAKE && bone != null) {
            dino.setGift(bone.getItem().copyWithCount(1));
            bone.getItem().shrink(1);
            if (bone.getItem().isEmpty()) bone.discard();
            else bone.setItem(bone.getItem().copy()); // tells the clients the new number
            bone = null;
        }
        for (int i = 0; i < BITES.length; i++) if (ticks == BITES[i]) crunch(i == BITES.length - 1);
        if (ticks == LENGTH - 14) dino.playEatSound();
        if (ticks >= LENGTH) over = true;
    }

    private void approach() {
        if (bone == null) return;
        double dx = bone.getX() - dino.getX(), dz = bone.getZ() - dino.getZ(), d = Math.sqrt(dx * dx + dz * dz), reach = reach();
        face(bone.getX(), bone.getZ(), 14.0F);
        if (Math.abs(d - reach) < 0.22D && Math.abs(bone.getY() - dino.getY()) < 1.0D || walked > 60 && d < reach + 0.5D) {
            float yaw = (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90.0F;
            dino.getNavigation().stop();
            if (Math.abs(Mth.wrapDegrees(yaw - dino.getYRot())) < 12.0F) ticks = 0;
            return;
        }
        if (++walked > 240) {
            over = true;
            return;
        }
        if (d < reach) { // steps back until the bone lies under its snout
            double k = Math.max(d, 0.05D);
            dino.getMoveControl().setWantedPosition(bone.getX() - dx / k * reach, dino.getY(), bone.getZ() - dz / k * reach, DinoSpecies.STROLL_MULT);
        } else if (d < reach + 1.0D) dino.getMoveControl().setWantedPosition(bone.getX() - dx / d * reach, dino.getY(), bone.getZ() - dz / d * reach, DinoSpecies.STROLL_MULT);
        else if (walked % 10 == 1) dino.getNavigation().moveTo(bone, DinoSpecies.STROLL_MULT * 1.8D);
    }

    private void face(double x, double z, float step) {
        float yaw = (float) (Mth.atan2(z - dino.getZ(), x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, step));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
    }

    private void crunch(boolean through) {
        if (!(dino.level() instanceof ServerLevel level)) return;
        ItemStack stack = dino.gift().isEmpty() ? new ItemStack(Items.BONE) : dino.gift();
        Vec3 at = mouth();
        level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, stack), at.x, at.y, at.z, through ? 14 : 5, 0.05D, 0.05D, 0.05D, 0.06D);
        dino.playSound(through ? SoundEvents.BONE_BLOCK_BREAK : SoundEvents.BONE_BLOCK_HIT, 1.0F, through ? 0.75F : 1.15F);
        if (!through) return;
        if (dino.gift().isEmpty()) return;
        dino.playSound(SoundEvents.TURTLE_EGG_CRACK, 0.9F, 0.6F);
        dino.setGift(ItemStack.EMPTY);
        dino.feed(25.0F);
        dino.heal(3.0F);
        ItemEntity meal = new ItemEntity(level, at.x, at.y, at.z, new ItemStack(Items.BONE_MEAL, MEAL), 0.0D, 0.1D, 0.0D);
        meal.setDefaultPickUpDelay();
        level.addFreshEntity(meal);
    }

    private Vec3 mouth() {
        double r = reach() + 0.05D, a = dino.getYRot() * Mth.DEG_TO_RAD;
        return new Vec3(dino.getX() - Math.sin(a) * r, dino.getY() + dino.getBbHeight() * 0.62D, dino.getZ() + Math.cos(a) * r);
    }

    // ------------------------------------------------------------------ skeletons
    /** Bones that walk: what it hits falls apart after two bites. */
    public static boolean crushes(BaseDinoEntity dino, net.minecraft.world.entity.Entity target) {
        return target instanceof AbstractSkeleton && !(target instanceof WitherSkeleton) && NewDinos.cracks(dino.speciesId()) > 0.0D && dino.growth() >= 0.6F;
    }

    /** The jaws close on a bone of the skeleton: more damage, splinters, and it limps. */
    public static void crush(BaseDinoEntity dino, LivingEntity skeleton) {
        skeleton.invulnerableTime = 0;
        skeleton.hurt(dino.damageSources().mobAttack(dino), (float) dino.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE));
        skeleton.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, 100, 1, false, false), dino);
        dino.playSound(SoundEvents.BONE_BLOCK_BREAK, 1.0F, 0.9F);
        if (dino.level() instanceof ServerLevel level) {
            level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.BONE)), skeleton.getX(), skeleton.getY() + 0.7D, skeleton.getZ(), 10, 0.15D, 0.2D, 0.15D, 0.08D);
        }
    }

    /** Goes for skeletons nearby, hungry or not, as long as it is awake and grown. */
    public static class Hunt extends NearestAttackableTargetGoal<AbstractSkeleton> {
        private final BaseDinoEntity dino;

        public Hunt(BaseDinoEntity dino) {
            super(dino, AbstractSkeleton.class, 10, true, false, e -> crushes(dino, e) && !e.hasCustomName());
            this.dino = dino;
        }

        @Override
        public boolean canUse() {
            return !dino.isDinoSleeping() && dino.growth() >= 0.6F && dino.huntCooldown() <= 0 && dino.expelledTicks() <= 0 && !dino.isInLove()
                    && dino.dinoAction() != DinoAnimations.ACT_CRACK && super.canUse();
        }

        @Override
        public boolean canContinueToUse() {
            return !dino.isDinoSleeping() && super.canContinueToUse();
        }
    }

    /** Called every tick on the server: skeletons close by forget their bow and run, as they do from wolves. */
    public static void scare(BaseDinoEntity dino) {
        if (dino.tickCount % 8 != 0 || dino.growth() < 0.6F || dino.isDinoSleeping()) return;
        for (AbstractSkeleton s : dino.level().getEntitiesOfClass(AbstractSkeleton.class, dino.getBoundingBox().inflate(6.0D, 3.0D, 6.0D), e -> crushes(dino, e) && !e.isNoAi())) {
            if (s.getTarget() != null) s.setTarget(null);
            Vec3 away = DefaultRandomPos.getPosAway(s, 14, 5, dino.position());
            if (away != null && (s.getNavigation().isDone() || dino.tickCount % 24 == 0)) s.getNavigation().moveTo(away.x, away.y, away.z, 1.2D);
        }
    }
}
