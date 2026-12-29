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

    /**
     * Feels the current of living muscles with the bill of a platypus (ExtraGene.ELECTRIC_SENSE): sparks show whoever is hidden, a small one in the earth is dug out,
     * and in wet ground, also at the bottom of the water, it finds its own food.
     */
    public static class Bill extends Goal {
        private static final double RANGE = 12.0D;
        private static final int SWEEPS = 90;
        private final BaseDinoEntity dino;
        private net.minecraft.world.entity.LivingEntity hidden;
        private BlockPos spot;
        private int time, walk, look, wait;

        public Bill(BaseDinoEntity dino) {
            this.dino = dino;
            this.wait = 60 + dino.getRandom().nextInt(200);
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
        }

        @Override
        public boolean requiresUpdateEveryTick() { return true; }

        private boolean calm() {
            return dino.growth() >= 0.10F && dino.getTarget() == null && dino.alarmTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isPassenger() && !dino.isVehicle() && !dino.isLeashed() && !dino.isInLove()
                    && dino.hurtTime == 0 && dino.tucked() == 0 && (dino.onGround() || dino.isInWater());
        }

        private boolean unseen(net.minecraft.world.entity.LivingEntity e) {
            if (e == dino || !e.isAlive() || e.isSpectator() || e instanceof net.minecraft.world.entity.player.Player p && p.isCreative()) return false;
            return e.isInvisible() || e instanceof com.ingen.ingengenes.entity.GeneAnimalEntity g && g.underGround() || e instanceof BaseDinoEntity d && d.underGround() || e.isUnderWater() && dino.isInWater();
        }

        /** Whatever is out of sight and near enough; the nearest small animal in the earth comes out of it as prey. */
        private void feel(ServerLevel level) {
            hidden = null;
            double least = Double.MAX_VALUE;
            int shown = 0;
            for (var e : level.getEntitiesOfClass(net.minecraft.world.entity.LivingEntity.class, dino.getBoundingBox().inflate(RANGE), this::unseen)) {
                if (shown++ < 8) level.sendParticles(ParticleTypes.ELECTRIC_SPARK, e.getX(), e.getY() + e.getBbHeight() * 0.6D + (e.isUnderWater() ? 0.0D : 0.3D), e.getZ(), 6, 0.2D, 0.15D, 0.2D, 0.05D);
                double d = dino.distanceToSqr(e);
                if (e instanceof com.ingen.ingengenes.entity.GeneAnimalEntity g && g.underGround() && !dino.isInWater() && d < least) {
                    least = d;
                    hidden = e;
                }
            }
        }

        @Override
        public boolean canUse() {
            if (!(dino.level() instanceof ServerLevel level)) return false;
            if (++look % 15 == 0 && !dino.isDinoSleeping()) feel(level);
            if (!calm()) return false;
            if (hidden != null && hidden.isAlive() && dino.hunger() > 25.0F && DinoTemperament.of(dino.speciesId()).diet() != DinoTemperament.Diet.HERBIVORE) {
                spot = hidden.blockPosition().below();
                return true;
            }
            hidden = null;
            if ((wait -= 2) > 0) return false;
            wait = 40;
            spot = mud();
            return spot != null;
        }

        /** Soft ground with water at most three blocks away, or the bottom of the water itself. */
        private BlockPos mud() {
            for (int i = 0; i < 24; i++) {
                BlockPos p = dino.blockPosition().offset(dino.getRandom().nextInt(17) - 8, 0, dino.getRandom().nextInt(17) - 8);
                for (int y = 1; y >= -4; y--) {
                    BlockPos g = p.above(y - 1), a = p.above(y);
                    var s = dino.level().getBlockState(g);
                    if (!ExtraTraits.soft(s) && !s.is(net.minecraft.world.level.block.Blocks.MUD) || !dino.level().getBlockState(a).getCollisionShape(dino.level(), a).isEmpty()) continue;
                    if (dino.level().getFluidState(a).is(net.minecraft.tags.FluidTags.WATER)) {
                        if (dino.level().getFluidState(a.above(Math.max(1, net.minecraft.util.Mth.ceil(dino.getBbHeight())))).isEmpty()) return g; // no deeper than it can stand in
                        continue;
                    }
                    if (s.is(net.minecraft.world.level.block.Blocks.MUD)) return g;
                    for (BlockPos w : BlockPos.betweenClosed(g.offset(-3, -1, -3), g.offset(3, 0, 3))) if (dino.level().getFluidState(w).is(net.minecraft.tags.FluidTags.WATER)) return g;
                }
            }
            return null;
        }

        @Override
        public boolean canContinueToUse() { return spot != null && calm() && walk < 240 && time < SWEEPS; }

        @Override
        public void start() { time = walk = 0; }

        @Override
        public void tick() {
            if (spot == null || !(dino.level() instanceof ServerLevel level)) return;
            if (++look % 15 == 0) {
                var before = hidden;
                feel(level);
                if (before != null && hidden != null) spot = hidden.blockPosition().below(); // it digs on, and the bill follows
                else if (before != null) {
                    spot = null;
                    return;
                }
            }
            Vec3 to = Vec3.atCenterOf(spot).add(0.0D, 0.5D, 0.0D);
            dino.getLookControl().setLookAt(to.x, to.y, to.z, 20.0F, 40.0F);
            double reach = dino.getBbWidth() * 0.5D + 0.8D;
            if (time == 0 && to.subtract(dino.position()).horizontalDistance() > reach) {
                if (walk++ % 10 == 0) dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 1.3D);
                return;
            }
            dino.getNavigation().stop();
            time++;
            dino.setDinoAction(time < SWEEPS * 2 / 3 ? DinoAnimations.ACT_SNIFF : DinoAnimations.ACT_EAT);
            Vec3 side = Vec3.directionFromRotation(0.0F, dino.yBodyRot + 90.0F).scale(Math.sin(time * 0.4D) * 0.3D * Math.max(0.6D, dino.getBbWidth())); // the bill sweeps from side to side
            Vec3 mouth = dino.position().add(Vec3.directionFromRotation(0.0F, dino.yBodyRot).scale(reach)).add(side);
            if (time % 4 == 0) level.sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK, level.getBlockState(spot)), mouth.x, to.y + 0.05D, mouth.z, 4, 0.08D, 0.02D, 0.08D, 0.03D);
            if (time % 12 == 0) level.sendParticles(ParticleTypes.ELECTRIC_SPARK, mouth.x, to.y + 0.1D, mouth.z, 4, 0.15D, 0.05D, 0.15D, 0.03D);
            if (hidden instanceof com.ingen.ingengenes.entity.GeneAnimalEntity g) {
                if (time < 40) return;
                if (g.underGround() && g.isAlive()) {
                    g.dugOut = true;
                    dino.playSound(SoundEvents.ROOTED_DIRT_BREAK, 1.0F, 0.8F);
                    dino.setTarget(g);
                }
                hidden = null;
                spot = null;
                return;
            }
            if (time == SWEEPS - 20 || time == SWEEPS - 8) dino.playSound(SoundEvents.GENERIC_EAT, 0.5F, 1.2F);
            if (time == SWEEPS - 8) dino.feed((float) net.minecraft.util.Mth.clamp(80.0D / (1.0D + Math.sqrt(dino.bodyMass() / 20.0D)), 4.0D, 40.0D));
        }

        @Override
        public void stop() {
            if (dino.dinoAction() == DinoAnimations.ACT_SNIFF || dino.dinoAction() == DinoAnimations.ACT_EAT) dino.setDinoAction(DinoAnimations.ACT_NONE);
            wait = time < SWEEPS - 10 ? 100 : dino.hunger() > 40.0F ? 300 + dino.getRandom().nextInt(300) : 1200 + dino.getRandom().nextInt(1800);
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

    /** Two that touch noses and then lie down side by side; both hold the same. */
    static final class Couple {
        final BaseDinoEntity a, b;
        final float yaw;
        final int rest;
        int time = -1, waits;
        boolean over;

        Couple(BaseDinoEntity a, BaseDinoEntity b, int rest) {
            this.a = a;
            this.b = b;
            this.rest = rest;
            Vec3 way = b.position().subtract(a.position());
            this.yaw = (float) Math.toDegrees(Math.atan2(way.z, way.x)); // across the line between them
        }
    }

    /** One mate for life (ExtraGene.PAIR_BOND, DinoBond): finds it, stays near it, lies beside it so that the wounds of both heal, sends rivals away, and does not leave the body when it dies. */
    public static class Devotion extends Goal {
        private enum Mode { TOGETHER, FOLLOW, MOURN }

        private static final int TOUCH = 60;
        private final BaseDinoEntity dino;
        private Mode mode = Mode.FOLLOW;
        private int time, wait = 40;
        private long rivalAgain;

        public Devotion(BaseDinoEntity dino) {
            this.dino = dino;
            setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        private static boolean calm(BaseDinoEntity d) {
            return d.isAlive() && !d.isDinoSleeping() && !d.isInWater() && !d.isPassenger() && !d.isLeashed() && !d.isHeld() && !d.isInLove() && d.alarmTicks() <= 0 && d.expelledTicks() <= 0
                    && d.getTarget() == null && d.hurtTime == 0 && d.hunger() < 80.0F && d.thirst() < 80.0F && d.flight() == BaseDinoEntity.FLIGHT_NONE;
        }

        private static double gap(BaseDinoEntity a, BaseDinoEntity b) {
            return (a.getBbWidth() + b.getBbWidth()) * 0.55D;
        }

        @Override
        public boolean canUse() {
            if (!calm(dino)) return false;
            DinoBond bond = dino.bond();
            if (bond.couple != null) {
                if (bond.couple.over) bond.couple = null;
                else {
                    mode = Mode.TOGETHER;
                    return true;
                }
            }
            if (bond.body() != null) {
                mode = Mode.MOURN;
                return bond.body().distanceToSqr(dino) < 2304.0D;
            }
            BaseDinoEntity mate = bond.mate();
            if (mate != null) {
                rival(mate);
                double far = 8.0D + gap(dino, mate) * 2.0D;
                if (!mate.isDinoSleeping() && dino.isMale() && mate.distanceToSqr(dino) > far * far && mate.distanceToSqr(dino) < 4096.0D) {
                    mode = Mode.FOLLOW;
                    return true;
                }
            }
            if (--wait > 0) return false;
            wait = 40;
            if (dino.growth() < 1.0F || dino.dinoAction() != DinoAnimations.ACT_NONE) return false;
            BaseDinoEntity with = mate;
            if (!bond.paired()) {
                if (!bond.free() || !dino.hasGene(com.ingen.ingengenes.genetics.ExtraGene.PAIR_BOND)) return false;
                for (BaseDinoEntity o : DinoSenses.mates(dino, 20.0D))
                    if (o.isMale() != dino.isMale() && o.growth() >= 1.0F && o.bond().free() && (with == null || dino.distanceToSqr(o) < dino.distanceToSqr(with))) with = o;
            }
            if (with == null || with.bond().couple != null || !calm(with) || with.dinoAction() != DinoAnimations.ACT_NONE || with.distanceToSqr(dino) > 900.0D) return false;
            with.keepsToMate();
            bond.couple = with.bond().couple = new Couple(dino, with, 300 + dino.getRandom().nextInt(300));
            mode = Mode.TOGETHER;
            return true;
        }

        /** Another of its sex that has no mate and comes too near to its own. */
        private void rival(BaseDinoEntity mate) {
            long now = dino.level().getGameTime();
            if (now < rivalAgain || dino.tickCount % 20 > 1 || dino.growth() < 1.0F) return;
            for (BaseDinoEntity o : DinoSenses.mates(mate, 5.0D + mate.getBbWidth())) {
                if (o == dino || o.isMale() != dino.isMale() || o.growth() < 1.0F || !o.bond().free() || o.expelledTicks() > 0) continue;
                rivalAgain = now + 1200L;
                dino.getLookControl().setLookAt(o, 60.0F, 40.0F);
                dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
                dino.callSound();
                o.expel(dino.position(), 120);
                return;
            }
        }

        @Override
        public boolean canContinueToUse() {
            if (!calm(dino)) return false;
            DinoBond bond = dino.bond();
            return switch (mode) {
                case TOGETHER -> bond.couple != null && !bond.couple.over;
                case FOLLOW -> bond.couple == null && bond.mate() != null && time < 400 && bond.mate().distanceToSqr(dino) > Math.pow(2.5D + gap(dino, bond.mate()), 2.0D);
                case MOURN -> bond.body() != null;
            };
        }

        @Override
        public void start() {
            time = 0;
            dino.getNavigation().stop();
            dino.setDinoAction(DinoAnimations.ACT_NONE);
        }

        @Override
        public void tick() {
            time++;
            DinoBond bond = dino.bond();
            switch (mode) {
                case TOGETHER -> together(bond.couple);
                case FOLLOW -> {
                    BaseDinoEntity m = bond.mate();
                    if (m == null) return;
                    dino.getLookControl().setLookAt(m, 10.0F, 20.0F);
                    if (time % 15 == 1) dino.getNavigation().moveTo(m, DinoSpecies.STROLL_MULT * (m.distanceToSqr(dino) > 400.0D ? 2.2D : 1.5D));
                }
                case MOURN -> {
                    BaseDinoEntity body = bond.body();
                    if (body == null) return;
                    if (dino.distanceTo(body) > gap(dino, body) + 1.0D && time < 300 && dino.dinoAction() != DinoAnimations.ACT_REST) {
                        if (time % 15 == 1) dino.getNavigation().moveTo(body, DinoSpecies.STROLL_MULT * 1.5D);
                        return;
                    }
                    dino.getNavigation().stop();
                    dino.setDinoAction(DinoAnimations.ACT_REST);
                    if (time % 240 == 200) dino.callSound();
                }
            }
        }

        private void together(Couple c) {
            if (c == null || c.over) return;
            boolean first = c.a == dino;
            BaseDinoEntity o = first ? c.b : c.a;
            if (!calm(o) || o.bond().couple != c) {
                c.over = true;
                return;
            }
            double near = gap(dino, o);
            if (c.time < 0) {
                dino.getLookControl().setLookAt(o, 30.0F, 30.0F);
                if (dino.distanceTo(o) <= near * 1.9D + 0.3D) { // nose to nose
                    dino.getNavigation().stop();
                    if (first) c.time = 0;
                } else if (first && time % 10 == 1) dino.getNavigation().moveTo(o, DinoSpecies.STROLL_MULT * 1.5D);
                if (first && ++c.waits > 400) c.over = true;
                return;
            }
            if (c.time < TOUCH) {
                dino.getNavigation().stop();
                DinoPairGoal.turn(dino, o.position(), 10.0F);
                if (dino.dinoAction() != DinoAnimations.ACT_SNIFF) dino.setDinoAction(DinoAnimations.ACT_SNIFF);
            } else if (c.time < TOUCH + 100 && dino.dinoAction() != DinoAnimations.ACT_REST && dino.distanceTo(o) > near + 0.4D) { // a few steps closer
                if (dino.dinoAction() != DinoAnimations.ACT_NONE) dino.setDinoAction(DinoAnimations.ACT_NONE);
                dino.getLookControl().setLookAt(o, 20.0F, 20.0F);
                if (time % 10 == 0) dino.getNavigation().moveTo(o, DinoSpecies.STROLL_MULT);
            } else {
                dino.getNavigation().stop();
                dino.setYRot(net.minecraft.util.Mth.approachDegrees(dino.getYRot(), c.yaw, 6.0F));
                dino.yBodyRot = dino.getYRot();
                boolean turned = Math.abs(net.minecraft.util.Mth.degreesDifference(dino.getYRot(), c.yaw)) < 5.0F;
                int act = turned ? DinoAnimations.ACT_REST : DinoAnimations.ACT_NONE;
                if (dino.dinoAction() != act) dino.setDinoAction(act);
                if (c.time % 40 == 0) dino.heal(Math.max(1.0F, dino.getMaxHealth() * 0.02F));
            }
            if (!first) return;
            if (++c.time == TOUCH) {
                DinoBond.join(c.a, c.b);
                if (dino.level() instanceof ServerLevel level) {
                    Vec3 mid = dino.position().add(o.position()).scale(0.5D);
                    level.sendParticles(ParticleTypes.HEART, mid.x, mid.y + dino.getBbHeight() * 0.9D, mid.z, 5, 0.4D, 0.2D, 0.4D, 0.0D);
                }
                dino.callSound();
            }
            if (c.time > TOUCH + c.rest) c.over = true;
        }

        @Override
        public void stop() {
            DinoBond bond = dino.bond();
            if (mode == Mode.TOGETHER && bond.couple != null) {
                bond.couple.over = true;
                bond.couple = null;
            }
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.getNavigation().stop();
            wait = 600 + dino.getRandom().nextInt(600); // counts every other tick
        }
    }
}
