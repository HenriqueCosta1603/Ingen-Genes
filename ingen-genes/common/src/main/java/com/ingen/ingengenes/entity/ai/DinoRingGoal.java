package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;

/**
 * The defence of musk oxen: when a hunter comes, three or more adults close a ring, heads outwards, and the young stand in the middle.
 * A closed ring makes hunters hesitate (BaseDinoEntity#awe) and after a while they leave; one that comes too close is shoved away.
 * With fewer adults they defend themselves like the other armed plant eaters (DinoGuardGoal).
 * Herds of all ages are known from bonebeds of Pachyrhinosaurus; the ring itself is a guess.
 */
public class DinoRingGoal extends Goal {
    private static final double SEES = 24.0D;
    private static final int ADULTS = 3;
    private static final int LONGEST = 1600;
    /** So long after the last sight of danger the ring opens again. */
    private static final int CALM = 100;
    /** Ticks a closed ring has to hold before the hunters give up; starving ones wait longer. */
    private static final int HOLD = 300;
    /** Every so many ticks a hunter plucks up its courage and has a try, for so long. */
    private static final int PAUSE = 140;
    private static final int TRY = 50;

    /** One ring, shared by all that stand in it. */
    public static final class Ring {
        private final Vec3 centre;
        private final double radius;
        private final List<BaseDinoEntity> adults;
        private final double start;
        private final long since;
        private long danger;
        private long counted;
        private int held;

        private Ring(Vec3 centre, double radius, List<BaseDinoEntity> adults, double start, long now) {
            this.centre = centre;
            this.radius = radius;
            this.adults = adults;
            this.start = start;
            this.since = now;
            this.danger = now;
        }

        private boolean stands(long now) {
            if (now - danger > CALM || now - since > LONGEST) return false;
            int n = 0;
            for (BaseDinoEntity a : adults) if (a.isAlive() && a.ring() == this) n++;
            return n >= 2;
        }

        private Vec3 post(BaseDinoEntity dino) {
            double a = start + Math.PI * 2.0D * adults.indexOf(dino) / adults.size();
            return centre.add(Math.cos(a) * radius, 0.0D, Math.sin(a) * radius);
        }

        private boolean closed() {
            int n = 0;
            for (BaseDinoEntity a : adults) if (a.isAlive() && a.ring() == this && a.position().subtract(post(a)).horizontalDistanceSqr() < 6.0D) n++;
            return n >= ADULTS;
        }
    }

    private final BaseDinoEntity dino;
    private final int strikeTick;
    private int ticks;
    private int hitIn;
    private int cooldown;
    private boolean posted;
    @Nullable
    private BaseDinoEntity rival;

    public DinoRingGoal(BaseDinoEntity dino, int strikeTick) {
        this.dino = dino;
        this.strikeTick = strikeTick;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean able() {
        return !dino.isHeld() && !dino.isPassenger() && !dino.isLeashed() && !dino.isInWater();
    }

    private boolean ours(@Nullable LivingEntity e) {
        return e != null && e.getType() == dino.getType() && dino.distanceToSqr(e) < 900.0D;
    }

    private boolean dangerous(BaseDinoEntity o) {
        if (!o.isAlive() || o.isDinoSleeping() || o.expelledTicks() > 0) return false;
        return ours(o.getTarget()) || o.hungry() && o.huntCooldown() <= 0 && dino.distanceToSqr(o) < 196.0D;
    }

    @Nullable
    private BaseDinoEntity danger() {
        return DinoSenses.predators(dino, SEES).stream().filter(o -> dangerous(o) && dino.getSensing().hasLineOfSight(o))
                .min(Comparator.comparingDouble(dino::distanceToSqr)).orElse(null);
    }

    @Override
    public boolean canUse() {
        if (!able()) return false;
        if (dino.ring() != null) {
            if (dino.ring().stands(dino.level().getGameTime())) return true;
            dino.setRing(null);
        }
        if (dino.growth() < 0.8F || dino.getRandom().nextInt(reducedTickDelay(8)) != 0) return false;
        BaseDinoEntity threat = danger();
        return threat != null && !(dino.isDinoSleeping() && !ours(threat.getTarget())) && close(threat);
    }

    /** Calls the herd together and gives everybody a place; false if there are too few. */
    private boolean close(BaseDinoEntity threat) {
        List<BaseDinoEntity> adults = new ArrayList<>(List.of(dino)), young = new ArrayList<>();
        for (BaseDinoEntity m : DinoSenses.mates(dino, 20.0D)) {
            if (m.isHeld() || m.isInWater() || m.isLeashed() || m.isPassenger()) continue;
            if (m.growth() >= 0.8F) adults.add(m);
            else young.add(m);
        }
        if (adults.size() < ADULTS) return false;
        Vec3 sum = Vec3.ZERO;
        for (BaseDinoEntity m : adults) sum = sum.add(m.position());
        Vec3 centre = sum.scale(1.0D / adults.size());
        double first = Mth.atan2(threat.getZ() - centre.z, threat.getX() - centre.x);
        // in the order in which they already stand around the middle, so that nobody has to cross over
        adults.sort(Comparator.comparingDouble(m -> {
            double a = Mth.atan2(m.getZ() - centre.z, m.getX() - centre.x) - first + Math.PI / adults.size();
            return a - Math.floor(a / (Math.PI * 2.0D)) * Math.PI * 2.0D;
        }));
        double wide = dino.getBbWidth();
        Ring ring = new Ring(centre, Math.max(wide * 2.1D, adults.size() * (wide + 0.5D) / (Math.PI * 2.0D)), adults, first, dino.level().getGameTime());
        for (BaseDinoEntity m : adults) m.setRing(ring);
        for (BaseDinoEntity m : young) m.setRing(ring);
        dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
        dino.callSound();
        return true;
    }

    @Override
    public boolean canContinueToUse() {
        return able() && dino.ring() != null && dino.ring().stands(dino.level().getGameTime());
    }

    @Override
    public void start() {
        ticks = 0;
        hitIn = 0;
        cooldown = 0;
        posted = false;
        rival = null;
        dino.setDinoSleeping(false);
        dino.setEatingFrom(null);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        Ring ring = dino.ring();
        if (ring == null) return;
        ticks++;
        if (!ring.adults.contains(dino)) {
            shelter(ring);
            return;
        }
        long now = dino.level().getGameTime();
        if (ticks % 10 == 1) {
            rival = danger();
            if (rival != null) ring.danger = now;
        }
        if (cooldown > 0) cooldown--;
        if (hitIn > 0 && --hitIn == 0) shove();
        if (now != ring.counted) { // once a tick, whoever comes first
            ring.counted = now;
            hold(ring);
        }
        Vec3 post = ring.post(dino);
        double off = dino.position().subtract(post).horizontalDistanceSqr();
        if (off > (posted ? 4.0D : 0.5D) && hitIn == 0) {
            posted = false;
            if (dino.dinoAction() != DinoAnimations.ACT_NONE) dino.setDinoAction(DinoAnimations.ACT_NONE);
            go(post, off, DinoSpecies.STROLL_MULT * 2.2D);
            return;
        }
        posted = true;
        dino.getNavigation().stop();
        Vec3 out = post.subtract(ring.centre);
        float yaw = yaw(out);
        if (rival != null) {
            float to = yaw(rival.position().subtract(dino.position()));
            if (Math.abs(Mth.degreesDifference(yaw, to)) < 70.0F) yaw = to;
            else rival = null; // the others have that side
        }
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 8.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        dino.setDinoAction(rival != null ? DinoAnimations.ACT_DISPLAY : DinoAnimations.ACT_ALERT);
        if (rival != null && cooldown == 0 && hitIn == 0 && reaches(rival, 2.2D) && Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) < 25.0F) {
            hitIn = strikeTick;
            cooldown = 40;
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        }
    }

    private static float yaw(Vec3 to) {
        return (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F;
    }

    private void go(Vec3 to, double off, double speed) {
        if (off < 5.0D) { // a path ends some way short of the place: the last steps go straight
            dino.getNavigation().stop();
            dino.getMoveControl().setWantedPosition(to.x, to.y, to.z, speed * 0.7D);
        } else if (ticks % 10 == 1) dino.getNavigation().moveTo(to.x, to.y, to.z, speed);
    }

    /** The young ones huddle in the middle. */
    private void shelter(Ring ring) {
        double a = dino.getId() * 2.4D;
        Vec3 to = ring.centre.add(Math.cos(a) * ring.radius * 0.2D, 0.0D, Math.sin(a) * ring.radius * 0.2D);
        double off = dino.position().subtract(to).horizontalDistanceSqr();
        if (off > 0.8D) go(to, off, DinoSpecies.STROLL_MULT * 2.6D);
        else dino.getNavigation().stop();
    }

    private boolean reaches(LivingEntity e, double extra) {
        double r = (dino.getBbWidth() + e.getBbWidth()) * 0.5D + extra;
        return dino.position().subtract(e.position()).horizontalDistanceSqr() < r * r && Math.abs(e.getY() - dino.getY()) < 3.0D;
    }

    private void shove() {
        if (rival == null || !rival.isAlive() || !reaches(rival, 2.8D)) return;
        dino.doHurtTarget(rival);
        double weight = Mth.clamp(dino.bodyMass() / Math.max(1.0D, rival.bodyMass()), 0.3D, 1.5D);
        rival.knockback(1.6D * weight, dino.getX() - rival.getX(), dino.getZ() - rival.getZ());
        rival.hurtMarked = true;
        dino.playSound(SoundEvents.GOAT_RAM_IMPACT, 1.2F, 0.5F);
        if (!rival.starving() && dino.getRandom().nextInt(3) == 0) { // that was enough
            rival.expel(dino.position(), 240);
            rival.setHuntCooldown(1200);
        }
    }

    /** A closed ring keeps the hunters at a distance until they have had enough. */
    private void hold(Ring ring) {
        if (!ring.closed()) return;
        ring.held++;
        for (BaseDinoEntity o : DinoSenses.predators(dino, 18.0D)) {
            if (!dangerous(o)) continue;
            // it comes up to a few steps, stands there and looks for a gap
            double far = ring.radius + dino.getBbWidth() + o.getBbWidth() * 0.5D + 4.0D;
            double near = far - 2.5D; // at the heads of the others there is no standing still
            double d = o.position().subtract(ring.centre).horizontalDistanceSqr();
            if (o.getTarget() != null && ring.held % PAUSE < PAUSE - TRY && d < far * far && d > near * near) o.awe(5);
            if (ring.held < (o.starving() ? HOLD * 2 : HOLD)) continue;
            o.expel(ring.centre, 240);
            o.setHuntCooldown(1200);
        }
    }

    @Override
    public void stop() {
        int act = dino.dinoAction();
        if (act == DinoAnimations.ACT_DISPLAY || act == DinoAnimations.ACT_ALERT) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        if (dino.getTarget() instanceof BaseDinoEntity o && (o.expelledTicks() > 0 || dino.distanceToSqr(o) > 100.0D)) dino.setTarget(null);
        dino.setRing(null);
        rival = null;
    }
}
