package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.stats.Stats;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Wraps its long tail round somebody who is cold (Leaellynasaura, NewDinos.coils). When a player crouches near a grown one at night, in a snowy place or half frozen,
 * it comes, lies down beside them and closes the ring with its tail: they thaw, heal slowly, and after a while they are as rested as after a night in bed, so that no
 * phantom comes. When a monster gets close it starts up, calls and shows where the monster is. At night it lies round its young in the same way.
 * Fact: it lived inside the Antarctic Circle of its time, with weeks of darkness and frost; the tail was about three times as long as the rest and, without bony tendons,
 * supple. That it wrapped the tail round itself for warmth, as foxes and squirrels do, is a guess, and that it did so for others is made up.
 */
public class DinoCoilGoal extends Goal {
    /** Blocks at which it notices somebody, and at which a monster wakes it. */
    private static final double SEE = 10.0D, NEAR = 10.0D;
    /** Ticks somebody has to keep still first; ticks in the ring until rested. */
    private static final int STILL = 24, REST = 240;

    private final BaseDinoEntity dino;
    @Nullable
    private LivingEntity friend, watched;
    @Nullable
    private Vec3 spot, was;
    private float yaw;
    private int seen, ticks, lying, wait;
    private boolean over;

    public DinoCoilGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.8F && dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && dino.hurtTime == 0 && dino.onGround()
                && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isVehicle() && !dino.isLeashed() && !dino.isInLove();
    }

    private static boolean cold(LivingEntity e) {
        Level level = e.level();
        return level.isNight() || e.getTicksFrozen() > 0 || level.getBiome(e.blockPosition()).value().coldEnoughToSnow(e.blockPosition());
    }

    private boolean wants(LivingEntity e) {
        if (!e.isAlive() || e.level() != dino.level() || e.isInWater() || e.isPassenger() || !e.onGround()) return false;
        if (e instanceof Player p) return p.isCrouching() && !p.isSpectator() && cold(p);
        return e instanceof BaseDinoEntity y && y.speciesId().equals(dino.speciesId()) && y.growth() < 0.4F && y.level().isNight() && y.getNavigation().isDone();
    }

    @Nullable
    private LivingEntity look() {
        LivingEntity best = null;
        double least = SEE * SEE;
        for (LivingEntity e : dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(SEE, 3.0D, SEE), this::wants)) {
            double d = e.distanceToSqr(dino) + (e instanceof Player ? 0.0D : 30.0D); // the player first
            if (d < least && dino.getSensing().hasLineOfSight(e) && !taken(e)) {
                least = d;
                best = e;
            }
        }
        return best;
    }

    /** Another one already lies round them. */
    private boolean taken(LivingEntity e) {
        return !dino.level().getEntitiesOfClass(BaseDinoEntity.class, e.getBoundingBox().inflate(1.0D), o -> o != dino && o.dinoAction() == DinoAnimations.ACT_COIL).isEmpty();
    }

    @Override
    public boolean canUse() {
        if (wait > 0) wait--;
        if (wait > 0 || !fit() || dino.tickCount % 4 > 1) return false;
        LivingEntity e = watched != null && wants(watched) && watched.distanceToSqr(dino) < SEE * SEE ? watched : look();
        if (e == null || e != watched || was == null || e.position().distanceToSqr(was) > 0.04D) {
            watched = e;
            was = e == null ? null : e.position();
            seen = dino.tickCount;
            return false;
        }
        if (dino.tickCount - seen < STILL || taken(e) || monster() != null || !place(e)) return false;
        friend = e;
        return true;
    }

    /** A free spot beside them, the one nearest to where it comes from; they will be on its left. */
    private boolean place(LivingEntity e) {
        double r = NewDinos.coils(dino.speciesId()) * dino.getAgeScale() * dino.getScale();
        double from = Mth.atan2(dino.getZ() - e.getZ(), dino.getX() - e.getX());
        for (int k = 0; k < 8; k++) {
            double a = from + (k % 2 == 0 ? 1 : -1) * ((k + 1) / 2) * Math.PI / 4.0D;
            Vec3 at = new Vec3(e.getX() + Math.cos(a) * r, e.getY(), e.getZ() + Math.sin(a) * r);
            AABB box = dino.getBoundingBox().move(at.subtract(dino.position()));
            if (!dino.level().noCollision(dino, box.deflate(0.02D)) || dino.level().noCollision(dino, box.move(0.0D, -0.3D, 0.0D))) continue;
            spot = at;
            yaw = (float) Math.toDegrees(Math.atan2(-Math.sin(a), -Math.cos(a)));
            return true;
        }
        return false;
    }

    @Override
    public boolean canContinueToUse() {
        return !over && fit() && friend != null && spot != null && wants(friend) && friend.position().distanceToSqr(was) < 0.25D;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        over = false;
        ticks = 0;
        lying = 0;
        if (dino.isDinoSleeping()) dino.setDinoSleeping(false);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
    }

    @Override
    public void stop() {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        friend = null;
        watched = null;
        spot = null;
        wait = 20;
    }

    @Override
    public void tick() {
        if (friend == null || spot == null || !(dino.level() instanceof ServerLevel level)) return;
        ticks++;
        if (lying == 0) {
            come();
            return;
        }
        lying++;
        dino.getNavigation().stop();
        Vec3 left = spot.subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        if (left.lengthSqr() > 1.0E-4D) dino.move(MoverType.SELF, left.length() > 0.05D ? left.normalize().scale(0.05D) : left);
        turned();
        if (lying == 12 && friend instanceof Player p) p.displayClientMessage(Component.translatable("message.ingen_genes.coil.start", dino.getDisplayName()), true);
        if (lying % 10 == 0) {
            Mob m = monster();
            if (m != null) {
                wake(m);
                return;
            }
        }
        if (lying < 20) return;
        friend.setTicksFrozen(Math.max(0, friend.getTicksFrozen() - 8)); // faster than powder snow freezes
        if (lying % 50 == 0 && friend.getHealth() < friend.getMaxHealth()) friend.heal(1.0F);
        if (lying % 40 == 0) level.sendParticles(ParticleTypes.HEART, friend.getX(), friend.getY() + friend.getBbHeight() + 0.2D, friend.getZ(), 1, 0.2D, 0.1D, 0.2D, 0.0D);
        if (lying % 90 == 30) dino.playSound(net.minecraft.sounds.SoundEvents.CAT_PURR, 0.5F, 1.3F);
        if (lying == REST && friend instanceof ServerPlayer p && level.isNight()) {
            p.resetStat(Stats.CUSTOM.get(Stats.TIME_SINCE_REST));
            p.displayClientMessage(Component.translatable("message.ingen_genes.coil.rested"), true);
        }
    }

    /** Walks round to its spot; the last steps straight, since a path ends beside whoever is in the way. */
    private void come() {
        double d = Math.sqrt(dino.position().subtract(spot).multiply(1.0D, 0.0D, 1.0D).lengthSqr());
        if (d < 0.5D) {
            dino.getNavigation().stop();
            if (turned() || ticks > 200) {
                lying = 1;
                dino.setDinoAction(DinoAnimations.ACT_COIL);
            }
            return;
        }
        if (ticks > 200) { // no way there
            over = true;
            wait = 200;
            return;
        }
        dino.getLookControl().setLookAt(friend, 30.0F, 30.0F);
        if (d < 1.6D) dino.getMoveControl().setWantedPosition(spot.x, spot.y, spot.z, mult(1.0D));
        else if (ticks % 20 == 1 || dino.getNavigation().isDone() && ticks % 5 == 0) dino.getNavigation().moveTo(spot.x, spot.y, spot.z, mult(d > 4.0D ? 2.4D : 1.4D));
    }

    @Nullable
    private Mob monster() {
        Mob best = null;
        double least = NEAR * NEAR;
        for (Mob m : dino.level().getEntitiesOfClass(Mob.class, dino.getBoundingBox().inflate(NEAR, 4.0D, NEAR), m -> m instanceof Enemy && m.isAlive() && !m.isNoAi())) {
            double d = m.distanceToSqr(dino);
            if (d < least && dino.getSensing().hasLineOfSight(m)) {
                least = d;
                best = m;
            }
        }
        return best;
    }

    /** Up with a call; the monster can be seen through walls for a while. */
    private void wake(Mob m) {
        m.addEffect(new MobEffectInstance(MobEffects.GLOWING, 200, 0, false, false), dino);
        dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
        dino.callSound();
        if (friend instanceof Player p) p.displayClientMessage(Component.translatable("message.ingen_genes.coil.wake", dino.getDisplayName()), true);
        over = true;
        wait = 100;
    }

    private boolean turned() {
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 12.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        return Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) < 2.0F;
    }

    private double mult(double speed) {
        return Math.sqrt(speed / 43.17D) / Math.max(0.01D, dino.getAttributeValue(Attributes.MOVEMENT_SPEED)); // see DinoSpecies.SPEED_FACTOR
    }
}
