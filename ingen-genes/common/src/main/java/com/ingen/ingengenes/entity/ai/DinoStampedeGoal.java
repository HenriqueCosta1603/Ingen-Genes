package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

/**
 * The stampede of a big herd (Edmontosaurus). The first one to notice a hunter on the attack, a blow or a lightning
 * strike rears up and calls; then the whole herd bolts in one direction, the young in the middle, and runs over
 * whatever small stands in its way. Its tail muscle gave it stamina and not a fast start (Persons and Currie 2014):
 * it does not tire, while the hunter behind it does (BaseDinoEntity#outlasts, DinoHuntGoal). Out of danger the herd stops
 * and the grown ones raise their heads and sniff. That a whole herd ran as one is a guess from the bonebeds of thousands.
 */
public class DinoStampedeGoal extends Goal {
    private static final double HEARS = 28.0D;
    /** A hunter that is so far behind counts no more. */
    private static final double FAR = 26.0D;
    /** Ticks between the call and the first step. */
    private static final int REARS = 14;
    private static final int LONGEST = 700;
    /** Ticks without a hunter behind them before they slow down. */
    private static final int SAFE = 90;
    private static final int SNIFFS = 110;

    /** One run of one herd; every member holds the same object. */
    public static final class Run {
        private Vec3 from;
        private Vec3 way;
        @Nullable
        private LivingEntity hunter;
        private final long since;
        private long danger;
        private long planned;
        private final List<BaseDinoEntity> herd = new ArrayList<>();

        private Run(BaseDinoEntity first, Vec3 from, @Nullable LivingEntity hunter) {
            this.from = from;
            this.hunter = hunter;
            this.since = first.level().getGameTime();
            this.danger = since;
            this.herd.add(first);
            this.way = away(first.position(), from, first);
        }

        private static Vec3 away(Vec3 at, Vec3 from, BaseDinoEntity dino) {
            Vec3 d = at.subtract(from).multiply(1.0D, 0.0D, 1.0D);
            return d.lengthSqr() < 0.01D ? Vec3.directionFromRotation(0.0F, dino.getYRot()) : d.normalize();
        }

        private boolean hunted() {
            if (hunter == null || !hunter.isAlive()) return false;
            LivingEntity prey = hunter instanceof net.minecraft.world.entity.Mob m ? m.getTarget() : null;
            return prey instanceof BaseDinoEntity d && herd.contains(d) && hunter.distanceToSqr(prey) < FAR * FAR;
        }

        private Vec3 middle() {
            Vec3 sum = Vec3.ZERO;
            for (BaseDinoEntity d : herd) sum = sum.add(d.position());
            return sum.scale(1.0D / herd.size());
        }

        /** Once in half a second for the whole herd: is there still danger, and which way now? */
        private void plan(long now) {
            if (now - planned < 10L) return;
            planned = now;
            herd.removeIf(d -> !d.isAlive() || d.stampede() != this);
            if (herd.isEmpty()) return;
            if (!hunted()) { // whom are they running from? the first one did not always see it
                for (BaseDinoEntity o : DinoSenses.predators(herd.get(0), FAR)) {
                    if (o.getTarget() instanceof BaseDinoEntity prey && herd.contains(prey)) hunter = o;
                }
            }
            if (hunted()) {
                danger = now;
                from = hunter.position();
            }
            Vec3 middle = middle();
            Vec3 want = hunted() ? away(middle, from, herd.get(0)) : way;
            // turns in a wide curve, never on the spot
            way = way.scale(3.0D).add(want).multiply(1.0D, 0.0D, 1.0D).normalize();
            BaseDinoEntity first = null;
            for (BaseDinoEntity d : herd) {
                if (d.growth() >= 0.5F && (first == null || d.position().subtract(first.position()).dot(way) > 0.0D)) first = d;
            }
            if (first == null) return;
            // the one in front sees water, a wall or a cliff and the others follow it round
            Vec3 clear = DefaultRandomPos.getPosTowards(first, 18, 7, first.position().add(way.scale(20.0D)), Math.PI / 5.0D);
            if (clear == null || first.horizontalCollision) clear = DefaultRandomPos.getPosAway(first, 18, 7, from);
            if (clear != null) {
                Vec3 to = clear.subtract(first.position()).multiply(1.0D, 0.0D, 1.0D);
                if (to.lengthSqr() > 9.0D) way = way.scale(2.0D).add(to.normalize()).normalize();
            }
        }

        private boolean over(long now) {
            return now - since > LONGEST || now - danger > SAFE;
        }
    }

    private final BaseDinoEntity dino;
    private int ticks;
    private int sniffs;
    private int stuck;
    @Nullable
    private Vec3 last;

    public DinoStampedeGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean able() {
        return dino.isAlive() && !dino.isHeld() && !dino.isPassenger() && !dino.isLeashed() && !dino.cornered();
    }

    @Override
    public boolean canUse() {
        if (!able()) return false;
        if (dino.stampede() != null) {
            if (!dino.stampede().over(now())) return true;
            dino.setStampede(null);
        }
        if (dino.alarmTicks() > 0 && dino.alarmFrom() != null) {
            start(dino.alarmFrom(), hunter());
            return true;
        }
        if (dino.growth() < 0.5F) return false; // the grown ones keep watch
        if (dino.level().isThundering()) {
            for (LightningBolt bolt : dino.level().getEntitiesOfClass(LightningBolt.class, dino.getBoundingBox().inflate(48.0D))) {
                start(bolt.position(), null);
                return true;
            }
        }
        if (dino.getRandom().nextInt(reducedTickDelay(8)) != 0) return false;
        LivingEntity hunter = hunter();
        if (hunter != null) {
            start(hunter.position(), hunter);
            return true;
        }
        return false;
    }

    private long now() {
        return dino.level().getGameTime();
    }

    /** The nearest one that attacks the herd; a crouched stalker goes unnoticed most of the time. */
    @Nullable
    private LivingEntity hunter() {
        BaseDinoEntity best = null;
        for (BaseDinoEntity o : DinoSenses.predators(dino, dino.isDinoSleeping() ? 8.0D : HEARS)) {
            if (o.getTarget() == null || o.getTarget().getType() != dino.getType()) continue;
            if (o.sneaks() && (dino.distanceToSqr(o) > 144.0D || dino.getRandom().nextInt(5) != 0)) continue;
            if (!dino.getSensing().hasLineOfSight(o)) continue;
            if (best == null || dino.distanceToSqr(o) < dino.distanceToSqr(best)) best = o;
        }
        if (best != null) return best;
        LivingEntity by = dino.getLastHurtByMob();
        return by != null && by.isAlive() && dino.tickCount - dino.getLastHurtByMobTimestamp() < 60 && !(by instanceof Player) ? by : null;
    }

    /** Joins a run that a mate has begun already, or begins one and takes the herd along. */
    private void start(Vec3 from, @Nullable LivingEntity hunter) {
        List<BaseDinoEntity> mates = DinoSenses.mates(dino, HEARS);
        for (BaseDinoEntity m : mates) {
            if (m.stampede() != null && !m.stampede().over(now())) {
                Run run = m.stampede();
                if (run.hunter == null) run.hunter = hunter;
                dino.setStampede(run);
                run.herd.add(dino);
                return;
            }
        }
        Run run = new Run(dino, from, hunter);
        dino.setStampede(run);
        for (BaseDinoEntity m : mates) {
            if (m.isHeld() || m.isLeashed() || m.isPassenger()) continue;
            m.setStampede(run);
            run.herd.add(m);
        }
        run.way = Run.away(run.middle(), from, dino);
        dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.STARTLE);
        dino.callSound();
    }

    @Override
    public boolean canContinueToUse() {
        return able() && dino.stampede() != null && sniffs < SNIFFS && (sniffs == 0 || dino.alarmTicks() <= 0);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        ticks = 0;
        sniffs = 0;
        stuck = 0;
        last = null;
        dino.setDinoSleeping(false);
        dino.setEatingFrom(null);
        dino.setTarget(null);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_SCENT) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setStampede(null);
        dino.getNavigation().stop();
    }

    @Override
    public void tick() {
        Run run = dino.stampede();
        if (run == null) return;
        long now = now();
        if (sniffs > 0 || run.over(now)) {
            sniff(run);
            return;
        }
        ticks++;
        if (now - run.since < REARS + dino.getId() % 5) { // the call first, then one after the other within a quarter of a second
            dino.getNavigation().stop();
            dino.getLookControl().setLookAt(run.from.x, run.from.y + 2.0D, run.from.z, 30.0F, 30.0F);
            return;
        }
        run.plan(now);
        if (run.herd.isEmpty()) return;
        if (ticks % 6 == 1 || dino.getNavigation().isDone()) lead(run);
        if (dino.growth() >= 0.5F) trample(run);
    }

    /** Its own lane beside the others: the young keep to the middle, the grown ones at both sides of them. */
    private void lead(Run run) {
        int slot = 0;
        for (BaseDinoEntity d : run.herd) if (d.growth() >= 0.5F && d.getId() < dino.getId()) slot++;
        boolean young = dino.growth() < 0.5F;
        double lane = young ? (dino.getId() % 3 - 1) * 1.2D : (slot % 2 == 0 ? 1.0D : -1.0D) * (0.7D + slot / 2 % 3) * dino.getBbWidth() * 2.2D;
        Vec3 middle = run.middle();
        Vec3 side = new Vec3(-run.way.z, 0.0D, run.way.x);
        Vec3 rel = dino.position().subtract(middle);
        double off = lane - rel.dot(side);
        double ahead = rel.dot(run.way);
        Vec3 to = dino.position().add(run.way.scale(12.0D)).add(side.scale(Math.max(-5.0D, Math.min(5.0D, off))));
        double speed = DinoSpecies.RUN_MULT * (young ? ahead > 3.0D ? 0.75D : ahead < -3.0D ? 1.25D : 0.95D : ahead > 9.0D ? 0.85D : ahead < -9.0D ? 1.08D : 1.0D); // keeps the herd together
        if (!dino.getNavigation().moveTo(to.x, to.y, to.z, speed) || dino.horizontalCollision) stuck++;
        else stuck = 0;
        if (stuck > 2) {
            Vec3 out = DefaultRandomPos.getPosAway(dino, 14, 7, run.from);
            if (out == null) out = DefaultRandomPos.getPos(dino, 12, 7);
            if (out != null) dino.getNavigation().moveTo(out.x, out.y, out.z, speed);
            stuck = 0;
        }
    }

    /** Several tons at a run: small animals and people in the way go down, a hunter is only pushed aside. */
    private void trample(Run run) {
        Vec3 v = last == null ? Vec3.ZERO : dino.position().subtract(last).multiply(1.0D, 0.0D, 1.0D);
        last = dino.position();
        if (v.lengthSqr() < 0.03D || !dino.onGround()) return;
        if (dino.level() instanceof ServerLevel server && dino.tickCount % 4 == 0) {
            BlockState ground = dino.getBlockStateOn();
            if (!ground.isAir()) server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), dino.getX(), dino.getY() + 0.1D, dino.getZ(), 6,
                    dino.getBbWidth() * 0.4D, 0.05D, dino.getBbWidth() * 0.4D, 0.1D);
            if (dino.tickCount % 8 == 0) dino.playSound(SoundEvents.RAVAGER_STEP, 1.2F, 0.6F);
        }
        Vec3 dir = v.normalize();
        for (LivingEntity e : dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().move(dir.scale(dino.getBbWidth() * 0.6D)).inflate(0.2D, 0.0D, 0.2D),
                e -> e != dino && e.isAlive() && e.getType() != dino.getType() && !e.isSpectator() && !(e instanceof ArmorStand))) {
            if (e.invulnerableTime > 10 || e instanceof Player p && p.isCreative()) continue;
            boolean small = e instanceof BaseDinoEntity o ? o.bodyMass() < dino.bodyMass() * 0.3D : e.getBbWidth() < 1.8F;
            Vec3 out = e.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
            double cross = dir.x * out.z - dir.z * out.x; // thrown to the side on which it stands
            Vec3 aside = new Vec3(-dir.z, 0.0D, dir.x).scale(cross >= 0.0D ? 1.0D : -1.0D);
            if (small && !e.hurt(dino.damageSources().mobAttack(dino), 8.0F * dino.growth())) continue;
            double push = (small ? 0.9D : 0.25D) * (1.0D - e.getAttributeValue(Attributes.KNOCKBACK_RESISTANCE));
            e.push(dir.x * push * 0.5D + aside.x * push, small ? 0.25D : 0.0D, dir.z * push * 0.5D + aside.z * push);
            e.hurtMarked = true;
        }
    }

    /** Out of danger: slows down, stands with its head high and tests the wind. */
    private void sniff(Run run) {
        if (sniffs++ == 0) dino.getNavigation().stop();
        if (sniffs < 12) return;
        if (dino.growth() < 0.5F) { // to the nearest grown one
            BaseDinoEntity big = null;
            for (BaseDinoEntity m : run.herd) {
                if (m.growth() >= 0.5F && (big == null || dino.distanceToSqr(m) < dino.distanceToSqr(big))) big = m;
            }
            if (big != null && sniffs % 10 == 0 && dino.distanceToSqr(big) > 16.0D) dino.getNavigation().moveTo(big, DinoSpecies.STROLL_MULT * 2.0D);
            return;
        }
        dino.setDinoAction(DinoAnimations.ACT_SCENT);
    }
}
