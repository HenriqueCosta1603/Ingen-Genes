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

    /**
     * Feels its way over soft ground with the star (ExtraGene.STAR_NOSE) and eats what lives in it: worms for the meat eaters, roots for the others. A small one lives on that, for a giant it is a crumb.
     * Now and then something comes up that it does not eat. Where something old lies buried (suspicious sand and gravel) it stops and the place glitters.
     */
    public static class StarNose extends Goal {
        private static final net.minecraft.world.item.Item[] FINDS = {Items.CARROT, Items.POTATO, Items.BEETROOT_SEEDS, Items.CLAY_BALL, Items.CLAY_BALL, Items.FLINT, Items.FLINT, Items.BONE, Items.IRON_NUGGET, Items.GOLD_NUGGET};
        private static final int FEELS = 50, EATS = 40, SHOWS = 120;
        private final BaseDinoEntity dino;
        private final java.util.Set<Long> shown = new java.util.HashSet<>();
        private BlockPos spot;
        private boolean old;
        private int time, walk;
        private int wait;

        public StarNose(BaseDinoEntity dino) {
            this.dino = dino;
            this.wait = 100 + dino.getRandom().nextInt(300);
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        private boolean calm() {
            return dino.growth() >= 0.15F && dino.getTarget() == null && dino.alarmTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isVehicle()
                    && !dino.isLeashed() && !dino.isInLove() && dino.hurtTime == 0 && dino.tucked() == 0 && dino.onGround();
        }

        private double far() {
            return dino.getBbWidth() * 0.5D + 0.7D;
        }

        @Override
        public boolean canUse() {
            if ((wait -= 2) > 0 || !calm()) return false;
            wait = 40;
            spot = buried();
            old = spot != null;
            if (spot == null) spot = soft();
            return spot != null;
        }

        private BlockPos buried() {
            BlockPos b = dino.blockPosition(), best = null;
            double least = Double.MAX_VALUE;
            for (BlockPos p : BlockPos.betweenClosed(b.offset(-10, -4, -10), b.offset(10, 1, 10))) {
                if (!(dino.level().getBlockState(p).getBlock() instanceof net.minecraft.world.level.block.BrushableBlock) || shown.contains(p.asLong())) continue;
                double d = p.distToCenterSqr(dino.position());
                if (d < least) {
                    least = d;
                    best = p.immutable();
                }
            }
            return best;
        }

        private BlockPos soft() {
            for (int i = 0; i < 20; i++) {
                BlockPos p = dino.blockPosition().offset(dino.getRandom().nextInt(13) - 6, 0, dino.getRandom().nextInt(13) - 6);
                for (int y = 1; y >= -2; y--) if (ExtraTraits.soft(dino.level().getBlockState(p.above(y - 1))) && dino.level().getBlockState(p.above(y)).canBeReplaced() && dino.level().getFluidState(p.above(y)).isEmpty()) return p.above(y - 1);
            }
            return null;
        }

        @Override
        public boolean canContinueToUse() {
            return spot != null && calm() && walk < 200 && time <= (old ? FEELS + SHOWS : FEELS + EATS);
        }

        @Override
        public void start() {
            time = walk = 0;
        }

        @Override
        public void tick() {
            if (!(dino.level() instanceof ServerLevel level)) return;
            Vec3 to = Vec3.atCenterOf(spot).add(0.0D, 0.5D, 0.0D);
            dino.getLookControl().setLookAt(to.x, to.y, to.z, 20.0F, 40.0F);
            double d = to.subtract(dino.position()).horizontalDistance();
            if (time == 0 && d > far() && !(old && walk > 120 && d < far() + 3.0D)) {
                if (walk++ % 10 == 0) dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 1.3D);
                return;
            }
            dino.getNavigation().stop();
            time++;
            if (time < FEELS || !old) dino.setDinoAction(time < FEELS ? DinoAnimations.ACT_SNIFF : DinoAnimations.ACT_EAT);
            else dino.setDinoAction(DinoAnimations.ACT_ALERT);
            Vec3 mouth = dino.position().add(Vec3.directionFromRotation(0.0F, dino.yBodyRot).scale(far()));
            if (time % 6 == 0 && (time < FEELS || !old)) level.sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK, level.getBlockState(spot)), mouth.x, to.y + 0.05D, mouth.z, 4, 0.12D, 0.02D, 0.12D, 0.03D);
            if (time == 10 || time == 30) dino.playSound(SoundEvents.SNIFFER_SNIFFING, 0.5F, 1.5F);
            if (old) {
                if (time >= FEELS && time % 4 == 0) level.sendParticles(ParticleTypes.WAX_ON, to.x, to.y + 0.1D, to.z, 3, 0.3D, 0.1D, 0.3D, 0.5D);
                if (time == FEELS) {
                    shown.add(spot.asLong());
                    dino.playSound(SoundEvents.SNIFFER_SEARCHING, 1.0F, 1.2F);
                }
                return;
            }
            if (time == FEELS + 12 || time == FEELS + 24) dino.playSound(SoundEvents.GENERIC_EAT, 0.5F, 1.2F);
            if (time == FEELS + 24) found(level, mouth.x, to.y, mouth.z);
        }

        private void found(ServerLevel level, double x, double y, double z) {
            dino.feed((float) net.minecraft.util.Mth.clamp(60.0D / (1.0D + Math.sqrt(dino.bodyMass() / 20.0D)), 3.0D, 30.0D));
            if (dino.getRandom().nextInt(4) != 0 || !level.getGameRules().getBoolean(net.minecraft.world.level.GameRules.RULE_DOMOBLOOT)) return;
            var find = new net.minecraft.world.entity.item.ItemEntity(level, x, y + 0.2D, z, new ItemStack(FINDS[dino.getRandom().nextInt(FINDS.length)]));
            find.setDeltaMovement(0.0D, 0.2D, 0.0D);
            level.addFreshEntity(find);
        }

        @Override
        public void stop() {
            if (dino.dinoAction() == DinoAnimations.ACT_SNIFF || dino.dinoAction() == DinoAnimations.ACT_EAT || dino.dinoAction() == DinoAnimations.ACT_ALERT) dino.setDinoAction(DinoAnimations.ACT_NONE);
            boolean done = spot != null && time > FEELS;
            wait = !done ? 100 : dino.hunger() > 40.0F ? 300 + dino.getRandom().nextInt(300) : 1200 + dino.getRandom().nextInt(1800);
            spot = null;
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
