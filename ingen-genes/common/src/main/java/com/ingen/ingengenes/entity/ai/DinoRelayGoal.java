package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * The relay (Albertosaurus). One of the pack runs behind the prey (DinoHuntGoal), the others lope after them and save
 * their breath. After a few seconds the one in front drops out and pants, and the freshest takes over; the prey has
 * nobody to take turns with and gets slower and slower. When it can no more, or turns to fight, all close in at once.
 * Animals of 2 to 28 years lie together in the bonebed of Dry Island, and the half-grown had the longest shins for their
 * size; Currie took from this that they hunted in packs, the quick young with the heavy old. Others think that a flood
 * brought them together. That they took turns is a guess, after wolves and dholes.
 */
public class DinoRelayGoal extends Goal {
    /** Ticks in front. */
    private static final int TURN = 100;
    private static final int BREATHER = 50;
    private static final int LONGEST = 1400;
    /** Ticks of running after which the prey gets slow, and after which it is done. */
    private static final int WEARY = 160;
    private static final int SPENT = 340;

    /** One hunt; all members hold the same object. */
    public static final class Relay {
        private final LivingEntity prey;
        private final List<BaseDinoEntity> pack = new ArrayList<>();
        private final Map<BaseDinoEntity, Long> led = new HashMap<>();
        private final long began;
        private BaseDinoEntity front;
        private long since;
        private long stamp;
        private Vec3 last;
        private Vec3 way = Vec3.ZERO;
        private int worn;
        private int still;
        private boolean closing;

        private Relay(LivingEntity prey, BaseDinoEntity front, long now) {
            this.prey = prey;
            this.front = front;
            this.began = now;
            this.since = now;
            this.last = prey.position();
        }

        public boolean against(@Nullable LivingEntity target) {
            return target == prey;
        }

        public BaseDinoEntity front() {
            return front;
        }

        public int worn() {
            return worn;
        }

        public boolean closing() {
            return closing;
        }

        /** The one in front runs with fresh legs, a half-grown one faster still. */
        public double pace(BaseDinoEntity d) {
            return closing || d != front ? 1.0D : d.growth() < 0.9F ? 1.14D : 1.06D;
        }

        /** Once in a tick for the whole pack. */
        private void step(long now) {
            if (stamp == now || closing) return;
            stamp = now;
            boolean spared = prey instanceof Player p && (p.isCreative() || p.isSpectator());
            for (BaseDinoEntity d : pack) { // the target selector forgets prey that gets out of its sight; the pack still sees it
                if (!spared && prey.isAlive() && d.relay() == this && d.getTarget() == null && fit(d) && d.distanceToSqr(prey) < 2500.0D) d.setTarget(prey);
            }
            pack.removeIf(d -> !d.isAlive() || d.relay() != this || d.getTarget() != prey);
            if (pack.size() < 2 || !prey.isAlive() || now - began > LONGEST || prey.getHealth() < prey.getMaxHealth() * 0.35F) {
                closing = true;
                return;
            }
            if ((now - began) % 10L == 9L) {
                Vec3 step = prey.position().subtract(last).multiply(1.0D, 0.0D, 1.0D);
                last = prey.position();
                if (step.lengthSqr() > 1.2D && front.distanceToSqr(prey) < 400.0D) {
                    way = way.add(step).normalize();
                    worn += 10;
                    still = 0;
                    tire();
                } else if (front.distanceToSqr(prey) < 100.0D) {
                    still += 10;
                }
                if (worn >= SPENT || still >= 50) { // done, or it stands at bay
                    closing = true;
                    return;
                }
            }
            if (!pack.contains(front) || now - since > TURN) next(now);
        }

        private void tire() {
            if (prey instanceof Player p) { // a person gets hungry instead
                p.causeFoodExhaustion(0.4F);
                return;
            }
            if (worn < WEARY) return;
            prey.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 200, worn >= SPENT ? 2 : worn >= (WEARY + SPENT) / 2 ? 1 : 0, false, false));
            if (prey.level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.SPLASH, prey.getX(), prey.getY() + prey.getBbHeight() * 0.8D, prey.getZ(), 6, prey.getBbWidth() * 0.4D, 0.2D, prey.getBbWidth() * 0.4D, 0.0D);
        }

        private void next(long now) {
            BaseDinoEntity best = null;
            double score = Double.MAX_VALUE;
            for (BaseDinoEntity d : pack) {
                if (d == front) continue;
                double rest = Math.min(600.0D, now - led.getOrDefault(d, now - 600L)); // who has rested longest and has not fallen too far behind
                double s = Math.sqrt(d.distanceToSqr(prey)) - rest * 0.06D;
                if (s < score) {
                    score = s;
                    best = d;
                }
            }
            if (best == null || best.distanceToSqr(prey) > 1600.0D) {
                since = now - TURN / 2; // nobody near enough: a little longer
                return;
            }
            led.put(front, now);
            front = best;
            since = now;
            best.callSound();
        }
    }

    private final BaseDinoEntity dino;
    private int ticks;

    public DinoRelayGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private static boolean fit(BaseDinoEntity d) {
        return d.isAlive() && d.growth() >= 0.35F && !d.isDinoSleeping() && d.huntCooldown() <= 0 && d.expelledTicks() <= 0 && !d.isLeashed() && !d.isHeld() && !d.isPassenger();
    }

    @Override
    public boolean canUse() {
        LivingEntity prey = dino.getTarget();
        if (prey == null || !prey.isAlive() || !fit(dino) || prey instanceof Player p && (p.isCreative() || p.isSpectator())) return false;
        Relay r = dino.relay();
        if (r != null && r.against(prey)) {
            r.step(dino.level().getGameTime());
            return !r.closing && r.front != dino;
        }
        double gap = dino.distanceToSqr(prey);
        if (gap < 25.0D || gap > 2500.0D) return false;
        List<BaseDinoEntity> group = new ArrayList<>();
        group.add(dino);
        for (BaseDinoEntity m : DinoSenses.mates(dino, 32.0D)) {
            if (!fit(m) || m.getTarget() != null && m.getTarget() != prey) continue;
            if (m.relay() != null && m.relay().against(prey)) { // comes in later
                if (m.relay().closing) return false;
                m.relay().pack.add(dino);
                dino.setRelay(m.relay());
                return true;
            }
            group.add(m);
        }
        if (group.size() < 2) return false;
        BaseDinoEntity front = dino;
        for (BaseDinoEntity m : group) { // the light ones begin
            if (m.bodyMass() < front.bodyMass() * 0.95F && m.distanceToSqr(prey) < 900.0D) front = m;
        }
        r = new Relay(prey, front, dino.level().getGameTime());
        r.pack.addAll(group);
        for (BaseDinoEntity m : group) {
            m.setRelay(r);
            m.setTarget(prey);
        }
        dino.callSound();
        return front != dino;
    }

    @Override
    public void start() {
        ticks = 0;
        dino.setEatingFrom(null);
        dino.setAggressive(true);
    }

    @Override
    public boolean canContinueToUse() {
        Relay r = dino.relay();
        return r != null && !r.closing && r.front != dino && r.prey.isAlive() && dino.getTarget() == r.prey && fit(dino);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        Relay r = dino.relay();
        if (r == null) return;
        long now = dino.level().getGameTime();
        r.step(now);
        if (r.closing || r.front == dino) return;
        ticks++;
        LivingEntity prey = r.prey;
        dino.getLookControl().setLookAt(prey, 30.0F, 30.0F);
        double dist = Math.sqrt(dino.distanceToSqr(prey));
        long out = now - r.led.getOrDefault(dino, -1000L);
        if (out < BREATHER && dist < 32.0D) {
            dino.getNavigation().stop();
            dino.setAggressive(false);
            dino.setDinoAction(DinoAnimations.ACT_PANT);
            if (out % 16L == 4L && dino.level() instanceof ServerLevel server) {
                Vec3 mouth = dino.position().add(Vec3.directionFromRotation(0.0F, dino.yBodyRot).scale(dino.getBbWidth() * 2.1D)).add(0.0D, dino.getBbHeight() * 0.65D, 0.0D);
                server.sendParticles(ParticleTypes.POOF, mouth.x, mouth.y, mouth.z, 2, 0.1D, 0.1D, 0.1D, 0.01D);
            }
            return;
        }
        if (dino.dinoAction() == DinoAnimations.ACT_PANT) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setAggressive(true);
        if (ticks % 8 != 1 && !dino.getNavigation().isDone()) return;
        // behind the prey, every one in its own lane
        int slot = Math.max(0, r.pack.indexOf(dino));
        Vec3 side = new Vec3(-r.way.z, 0.0D, r.way.x).scale((slot % 2 == 0 ? 1.0D : -1.0D) * (2.5D + slot / 2 * 3.0D));
        double back = 10.0D + slot * 1.5D;
        Vec3 to = prey.position().subtract(r.way.scale(back)).add(side);
        if (r.way == Vec3.ZERO) to = dist < back ? dino.position() : prey.position().lerp(dino.position(), back / dist);
        double off = dino.position().distanceTo(to);
        if (off < 2.0D || dist < back * 0.7D && dino.position().subtract(prey.position()).dot(r.way) < 0.0D) {
            dino.getNavigation().stop(); // does not crowd the one in front
            dino.setAggressive(false);
            return;
        }
        dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.RUN_MULT * (off > 14.0D ? 1.08D : off > 5.0D ? 0.92D : 0.75D));
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_PANT) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }
}
