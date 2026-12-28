package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.ExtraTraits;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.EnumSet;

/** 2.0.75: the behaviours that genes of other animals bring along (ExtraGene). They are only given to a dinosaur that has such a gene. */
public final class DinoGeneGoals {
    private DinoGeneGoals() {}

    /** Shoots something at its target from a distance: a ball of silk that holds it (ExtraGene.WEB) or venom into its eyes (ExtraGene.VENOM_SPIT). */
    public static class Shoot extends Goal {
        private static final int AIM = 12;
        private static final DustParticleOptions VENOM = new DustParticleOptions(new Vector3f(0.80F, 0.92F, 0.42F), 0.9F);
        private final BaseDinoEntity dino;
        private final boolean web;
        private LivingEntity target;
        private int time;
        private long again;

        public Shoot(BaseDinoEntity dino, boolean web) {
            this.dino = dino;
            this.web = web;
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        @Override
        public boolean canUse() {
            target = dino.getTarget();
            if (target == null || !target.isAlive() || dino.growth() < 0.5F || dino.isHeld() || dino.level().getGameTime() < again) return false;
            double near = 2.0D + dino.getBbWidth() * 0.5D, d = dino.distanceTo(target);
            return d > near && d < near + (web ? 11.0D : 9.0D) && (web || !target.hasEffect(MobEffects.BLINDNESS)) && dino.getSensing().hasLineOfSight(target);
        }

        @Override
        public boolean canContinueToUse() {
            return target != null && target.isAlive() && time <= AIM + 6;
        }

        @Override
        public void start() {
            time = 0;
            dino.getNavigation().stop();
        }

        @Override
        public void tick() {
            dino.getLookControl().setLookAt(target, 40.0F, 40.0F);
            Vec3 to = target.position().subtract(dino.position());
            float yaw = (float) Math.toDegrees(Math.atan2(-to.x, to.z));
            dino.setYRot(net.minecraft.util.Mth.approachDegrees(dino.getYRot(), yaw, 15.0F));
            if (++time == AIM - 4) dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
            if (time == AIM) shoot();
        }

        private void shoot() {
            if (!(dino.level() instanceof ServerLevel level)) return;
            again = level.getGameTime() + (web ? 200L : 140L);
            Vec3 mouth = dino.getEyePosition().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(dino.getBbWidth() * 0.6D));
            Vec3 way = target.getEyePosition().subtract(mouth);
            ParticleOptions drop = web ? new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.STRING)) : VENOM;
            for (int i = 1; i <= 24; i++) {
                double k = i / 24.0D, wide = 0.03D + 0.14D * k;
                Vec3 p = mouth.add(way.scale(k)).add(0.0D, 0.25D * Math.sin(Math.PI * k), 0.0D);
                level.sendParticles(drop, p.x, p.y, p.z, 2, wide, wide, wide, 0.0D);
            }
            dino.playSound(web ? SoundEvents.SPIDER_AMBIENT : SoundEvents.LLAMA_SPIT, 1.0F, web ? 1.4F : 0.9F);
            if (!dino.hasLineOfSight(target)) return;
            if (target.isBlocking() && target.getLookAngle().dot(way.normalize()) < -0.2D) {
                level.playSound(null, target.blockPosition(), SoundEvents.SHIELD_BLOCK, target.getSoundSource(), 0.8F, 1.2F);
                return;
            }
            ExtraTraits traits = dino.traits();
            if (web) {
                if (traits != null) traits.web(target);
                return;
            }
            if (target.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.HEAD).is(Items.CARVED_PUMPKIN)) return;
            target.hurt(dino.damageSources().mobAttack(dino), 1.0F);
            target.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 160, 0), dino);
            if (target instanceof Mob m) {
                m.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 160, 2), dino);
                m.setTarget(null);
                m.setLastHurtByMob(null);
                m.getNavigation().stop();
            }
        }

        @Override
        public void stop() {
            target = null;
        }
    }

    /** 2.0.77: walks back to the nest it hatched in, from however far (ExtraGene.INNER_COMPASS): first it feels for the direction, then it goes round lakes and cliffs. Before it lies down to sleep it goes home from wherever it is. */
    public static class WayHome extends Goal {
        private static final int FEEL = 50;
        private static final DustParticleOptions BLUE = new DustParticleOptions(new Vector3f(0.35F, 0.65F, 1.0F), 0.7F);
        private final BaseDinoEntity dino;
        private final DinoWayfinder way;
        private BlockPos nest;
        private int time, wait = 100;
        private boolean under;

        public WayHome(BaseDinoEntity dino) {
            this.dino = dino;
            this.way = new DinoWayfinder(dino);
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        private boolean fit() {
            return DinoWitGoals.calm(dino) && !dino.isLeashed() && !dino.isInLove() && dino.flight() == BaseDinoEntity.FLIGHT_NONE && (dino.traits() == null || dino.traits().friend() == null);
        }

        private double left() { return Math.hypot(nest.getX() + 0.5D - dino.getX(), nest.getZ() + 0.5D - dino.getZ()); }

        @Override
        public boolean requiresUpdateEveryTick() { return true; }

        @Override
        public boolean canUse() {
            if (--wait > 0) return false;
            wait = 40;
            nest = dino.traits() == null ? null : dino.traits().nest();
            if (nest == null || !fit()) return false;
            return left() > (under ? 6.0D : dino.temperament().bedtime(dino.level()) ? 12.0D : Math.max(24.0D, dino.territoryRadius())); // comes home to sleep
        }

        @Override
        public boolean canContinueToUse() { return fit() && left() > 5.0D && wait <= 40; }

        @Override
        public void start() {
            time = under ? FEEL : 0; // disturbed on its way: it still knows
            way.forget();
            dino.getNavigation().stop();
            dino.setDinoAction(DinoAnimations.ACT_NONE);
        }

        @Override
        public void stop() {
            dino.getNavigation().stop();
            if (left() > 5.0D) return;
            under = false;
            dino.callSound();
        }

        @Override
        public void tick() {
            if (!(dino.level() instanceof ServerLevel level)) return;
            if (++time < FEEL) {
                double a = Math.atan2(nest.getZ() + 0.5D - dino.getZ(), nest.getX() + 0.5D - dino.getX()), swing = Math.toRadians(70.0D * Math.cos(time * 0.2D) * (1.0D - time / (double) FEEL)); // swings to and fro like a needle, until it points home
                dino.setYRot(net.minecraft.util.Mth.approachDegrees(dino.getYRot(), (float) Math.toDegrees(a + swing) - 90.0F, 8.0F));
                dino.yBodyRot = dino.yHeadRot = dino.getYRot();
                if (time % 4 == 0) {
                    Vec3 e = dino.position().add(0.0D, dino.getBbHeight() * 1.1D, 0.0D).add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(dino.getBbWidth() * 0.9D));
                    level.sendParticles(BLUE, e.x, e.y, e.z, 2, 0.12D * dino.getBbWidth(), 0.08D, 0.12D * dino.getBbWidth(), 0.0D);
                }
                return;
            }
            under = true;
            int now = way.step(level, nest, DinoSpecies.STROLL_MULT * 1.8D);
            if (now == DinoWayfinder.NEAR) under = false;
            if (now != DinoWayfinder.GOING) wait = 1200; // tries again in a minute
        }
    }

    /** Walks to where one of its kind called it (BaseDinoEntity.callTo). */
    public static class Answer extends Goal {
        private final BaseDinoEntity dino;

        public Answer(BaseDinoEntity dino) {
            this.dino = dino;
            setFlags(EnumSet.of(Flag.MOVE));
        }

        @Override
        public boolean canUse() {
            BlockPos to = dino.calledTo();
            double near = 5.0D + dino.getBbWidth() * 1.5D;
            return to != null && dino.getTarget() == null && dino.alarmTicks() <= 0 && !dino.isDinoSleeping() && !dino.isLeashed() && to.distToCenterSqr(dino.position()) > near * near;
        }

        @Override
        public void tick() {
            BlockPos to = dino.calledTo();
            if (to == null || dino.tickCount % 20 >= 2 && dino.getNavigation().isInProgress()) return;
            Vec3 goal = Vec3.atBottomCenterOf(to);
            Vec3 way = goal.subtract(dino.position());
            if (way.horizontalDistance() > 24.0D) { // further than one path reaches: in stages
                Vec3 stage = net.minecraft.world.entity.ai.util.DefaultRandomPos.getPosTowards(dino, 20, 8, goal, Math.PI / 5.0D);
                if (stage != null) goal = stage;
            }
            dino.getNavigation().moveTo(goal.x, goal.y, goal.z, DinoSpecies.STROLL_MULT * 1.8D);
        }

        @Override
        public void stop() {
            dino.getNavigation().stop();
        }
    }

    /** Bites through the trunk of a small tree (ExtraGene.IRON_TEETH). */
    public static class Gnaw extends TreeGnawGoal {
        private static final int EVERY = 24;
        private final BaseDinoEntity dino;

        public Gnaw(BaseDinoEntity dino) {
            super(dino, DinoSpecies.STROLL_MULT * 1.4D);
            this.dino = dino;
        }

        @Override
        protected double far() {
            double size = dino.getAgeScale() * dino.getScale();
            return Math.max(dino.getBbWidth() * 0.5D + 0.55D, dino.species().attackReach() * size * 1.25D + 0.45D);
        }

        @Override
        protected boolean calm() {
            return dino.growth() >= 0.6F && dino.getTarget() == null && dino.alarmTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isVehicle()
                    && !dino.isLeashed() && !dino.isInLove() && dino.hurtTime == 0;
        }

        @Override
        protected boolean hour() {
            return dino.level().isDay();
        }

        @Override
        protected boolean bites(int time) {
            if (time % EVERY == 1) dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
            return time % EVERY == 11;
        }

        /** The heavier the animal the fewer bites it takes: some thirty for a small one, three for a giant. */
        @Override
        protected double strength() {
            return 4.0D + 8.0D * dino.getBbWidth();
        }
    }

    /** Goes along with the player who fed it (ExtraGene.DOG_TAMENESS). */
    public static class Follow extends Goal {
        private final BaseDinoEntity dino;

        public Follow(BaseDinoEntity dino) {
            this.dino = dino;
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        private double near() {
            return 4.0D + dino.getBbWidth();
        }

        private Player friend() {
            return dino.traits() == null ? null : dino.traits().friend();
        }

        @Override
        public boolean canUse() {
            Player p = friend();
            return p != null && dino.getTarget() == null && dino.alarmTicks() <= 0 && !dino.isDinoSleeping() && !dino.isLeashed() && dino.distanceToSqr(p) > near() * near() * 1.8D;
        }

        @Override
        public boolean canContinueToUse() {
            Player p = friend();
            return p != null && dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.distanceToSqr(p) > near() * near();
        }

        @Override
        public void tick() {
            Player p = friend();
            if (p == null) return;
            dino.getLookControl().setLookAt(p, 20.0F, 20.0F);
            if (dino.tickCount % 10 < 2) dino.getNavigation().moveTo(p, dino.distanceToSqr(p) > 196.0D ? DinoSpecies.RUN_MULT * 0.6D : DinoSpecies.STROLL_MULT * 1.8D);
        }

        @Override
        public void stop() {
            dino.getNavigation().stop();
        }
    }
}
