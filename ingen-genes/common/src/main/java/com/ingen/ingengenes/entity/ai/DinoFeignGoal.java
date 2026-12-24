package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

/**
 * The broken wing (Struthiomimus). When a hunter comes for the young, one adult runs across its path, then limps off with
 * a dragging wing, always just out of reach. A hunter follows such an easy meal at a trot (DinoHuntGoal). Far from the
 * young the cripple is suddenly well, races away and comes back to them in a wide arc; the hunter has lost both.
 * A player who comes running at the young gets the same show.
 * Fact: ostriches and plovers do this. That ornithomimids did is a guess; the related Ornithomimus had wings only when grown.
 */
public class DinoFeignGoal extends Goal {
    /** 2.2 m/s for an animal that runs 16 m/s: the speed of the "feign" clip. */
    private static final double LIMP = 0.75D;
    private static final double SEE = 26.0D;
    /** How far from the young the hunter is taken. */
    private static final double FAR = 34.0D;
    private static final double CLOSE = 4.5D;

    private enum Part { APPROACH, LIMP, AWAY, BACK }

    private final BaseDinoEntity dino;
    @Nullable
    private LivingEntity hunter;
    /** Where the young were when the hunter came. */
    @Nullable
    private Vec3 brood;
    private final List<BaseDinoEntity> young = new ArrayList<>();
    private Part part = Part.APPROACH;
    private int ticks;
    private int burst;
    private int bored;
    private int readyAt;
    private double side = 1.0D;

    public DinoFeignGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean able() {
        return dino.isAlive() && dino.growth() >= 0.8F && !dino.isDinoSleeping() && !dino.isInWater() && !dino.isPassenger() && !dino.isLeashed() && !dino.isHeld();
    }

    private static double gap(LivingEntity a, LivingEntity b) {
        return a.position().subtract(b.position()).horizontalDistance() - (a.getBbWidth() + b.getBbWidth()) * 0.5D;
    }

    // ------------------------------------------------------------------ who comes

    private boolean spot() {
        List<BaseDinoEntity> kin = DinoSenses.mates(dino, 24.0D);
        Vec3 sum = Vec3.ZERO;
        int n = 0;
        young.clear();
        for (BaseDinoEntity m : kin) {
            if (m.isBait()) return false; // one is enough
            if (m.growth() >= 0.5F) continue;
            sum = sum.add(m.position());
            n++;
            young.add(m);
        }
        if (n == 0) return false;
        brood = sum.scale(1.0D / n);
        hunter = null;
        double best = Double.MAX_VALUE;
        for (BaseDinoEntity o : dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(SEE, 8.0D, SEE),
                o -> o.isAlive() && !o.isDinoSleeping() && o.growth() >= 0.35F && o.expelledTicks() <= 0 && o.huntCooldown() <= 0
                        && o.temperament().hunts() && o.temperament().hunt() != DinoTemperament.Hunt.FISHER)) {
            if (!DinoSenses.couldTake(o, dino)) continue; // a small one does not go for a grown animal, however lame
            if (o.getTarget() instanceof BaseDinoEntity b && b.isBait()) continue; // another one leads it already
            boolean after = o.getTarget() != null && o.getTarget().getType() == dino.getType();
            if (!after && !(o.getTarget() == null && o.hungry() && o.distanceToSqr(brood) < 324.0D)) continue;
            double d = o.distanceToSqr(brood);
            if (d < best && dino.getSensing().hasLineOfSight(o)) {
                best = d;
                hunter = o;
            }
        }
        if (hunter == null) {
            for (Player p : dino.level().getEntitiesOfClass(Player.class, dino.getBoundingBox().inflate(16.0D, 6.0D, 16.0D),
                    p -> !p.isCreative() && !p.isSpectator() && p.isSprinting() && p.distanceToSqr(brood) < 100.0D)) hunter = p;
        }
        if (hunter == null) return false;
        double mine = dino.distanceToSqr(hunter);
        for (BaseDinoEntity m : kin) { // the nearest adult goes
            if (m.growth() >= 0.8F && !m.isDinoSleeping() && m.distanceToSqr(hunter) < mine) return false;
        }
        return true;
    }

    // ------------------------------------------------------------------ goal

    @Override
    public boolean canUse() {
        return dino.tickCount >= readyAt && able() && dino.getRandom().nextInt(reducedTickDelay(4)) == 0 && spot();
    }

    @Override
    public boolean canContinueToUse() {
        return able() && hunter != null && brood != null && (part != Part.BACK || ticks < 600 && dino.position().distanceToSqr(brood) > 64.0D);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        next(Part.APPROACH);
        burst = 0;
        bored = 0;
        dino.setTarget(null);
        dino.setEatingFrom(null);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.callSound();
        for (BaseDinoEntity m : DinoSenses.mates(dino, 24.0D)) if (m.growth() < 0.5F && hunter != null) m.alarm(hunter.position(), 80); // the young run the other way
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.getNavigation().stop();
    }

    private void run(double x, double z, double speed) {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setAggressive(true);
        go(x, z, speed);
    }

    private void go(double x, double z, double speed) {
        if (dino.getNavigation().moveTo(x, dino.getY(), z, speed)) return;
        Vec3 to = DefaultRandomPos.getPosTowards(dino, 10, 5, new Vec3(x, dino.getY(), z), Math.PI / 2.0D); // something in the way
        if (to != null) dino.getNavigation().moveTo(to.x, to.y, to.z, speed);
    }

    @Override
    public void tick() {
        if (hunter == null || brood == null) return;
        ticks++;
        switch (part) {
            case APPROACH -> approach();
            case LIMP -> limp();
            case AWAY -> {
                if (ticks % 10 == 1) {
                    Vec3 out = away(hunter.position()), across = new Vec3(-out.z * side, 0.0D, out.x * side);
                    Vec3 to = dino.position().add(out.scale(6.0D)).add(across.scale(9.0D));
                    run(to.x, to.z, DinoSpecies.RUN_MULT);
                }
                if (ticks > 70) next(Part.BACK);
            }
            case BACK -> {
                double best = Double.MAX_VALUE;
                for (BaseDinoEntity y : young) { // they have run, too
                    if (!y.isAlive() || y.distanceToSqr(dino) >= best) continue;
                    best = y.distanceToSqr(dino);
                    brood = y.position();
                }
                if (ticks % 20 == 1) run(brood.x, brood.z, DinoSpecies.RUN_MULT * 0.7D);
            }
        }
    }

    private Vec3 away(Vec3 from) {
        Vec3 v = dino.position().subtract(from).multiply(1.0D, 0.0D, 1.0D);
        return v.lengthSqr() < 0.01D ? Vec3.directionFromRotation(0.0F, dino.getYRot()) : v.normalize();
    }

    /** Runs to a place some way in front of the hunter, beside its line to the young. */
    private void approach() {
        dino.setBait(5);
        double near = gap(dino, hunter);
        if (!hunter.isAlive() || ticks > 160) {
            next(Part.BACK);
            return;
        }
        if (near < 9.0D && dino.getSensing().hasLineOfSight(hunter)) {
            next(Part.LIMP);
            lure();
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            dino.callSound();
            return;
        }
        if (ticks % 8 != 1) return;
        Vec3 line = brood.subtract(hunter.position()).multiply(1.0D, 0.0D, 1.0D);
        line = line.lengthSqr() < 0.01D ? away(hunter.position()) : line.normalize();
        Vec3 across = new Vec3(-line.z, 0.0D, line.x);
        side = dino.position().subtract(hunter.position()).dot(across) >= 0.0D ? 1.0D : -1.0D;
        double r = 6.5D + (dino.getBbWidth() + hunter.getBbWidth()) * 0.5D;
        Vec3 to = hunter.position().add(across.scale(side * r)).add(line.scale(2.0D));
        run(to.x, to.z, DinoSpecies.RUN_MULT * 0.85D);
    }

    /** The hunter turns to the easier meal. */
    private boolean lure() {
        if (!(hunter instanceof BaseDinoEntity h)) return true;
        if (h.getTarget() == dino) return true;
        if (h.huntCooldown() > 0 || h.expelledTicks() > 0 || h.isDinoSleeping()) return false;
        h.setTarget(dino);
        return h.getTarget() == dino;
    }

    private void limp() {
        double near = gap(dino, hunter);
        dino.setBait(5);
        boolean lost = !hunter.isAlive() || !lure() || near > 18.0D;
        bored = lost ? bored + 1 : 0;
        boolean far = hunter.position().distanceToSqr(brood) > FAR * FAR;
        if (bored > 60 || far || ticks > 900 || dino.hurtTime > 0 && ticks > 5) {
            recover(far);
            return;
        }
        if (burst > 0) burst--;
        else if (near < CLOSE) { // almost caught: a few quick steps, then lame again
            burst = 14;
            dino.getNavigation().stop();
        }
        boolean quick = burst > 0;
        if (ticks % 10 == 1 || burst == 14 || dino.getNavigation().isDone()) {
            Vec3 out = away(hunter.position()).scale(0.8D).add(away(brood)); // off the hunter's nose, and always further from the young
            out = out.lengthSqr() < 0.01D ? away(hunter.position()) : out.normalize();
            Vec3 weave = new Vec3(-out.z, 0.0D, out.x).scale(Math.sin(ticks * 0.05D) * 0.35D);
            Vec3 to = dino.position().add(out.add(weave).normalize().scale(quick ? 10.0D : 6.0D));
            if (quick) run(to.x, to.z, DinoSpecies.RUN_MULT * 0.75D);
            else if (near > 13.0D) dino.getNavigation().stop(); // waits for it, quivering
            else go(to.x, to.z, LIMP);
        }
        dino.setAggressive(quick);
        dino.setDinoAction(quick ? DinoAnimations.ACT_NONE : DinoAnimations.ACT_FEIGN);
        if (!quick && ticks % 45 == 20) dino.playSound(SoundEvents.PARROT_HURT, 1.0F, 0.55F + dino.getRandom().nextFloat() * 0.1F);
    }

    /** Suddenly well again: off it goes, and the hunter stands there. */
    private void recover(boolean fooled) {
        dino.setBait(0);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (hunter instanceof BaseDinoEntity h && h.getTarget() == dino) {
            h.setTarget(null);
            h.setHuntCooldown(fooled ? 900 : 300);
        }
        dino.callSound();
        next(Part.AWAY);
    }

    @Override
    public void stop() {
        dino.setBait(0);
        if (dino.dinoAction() == DinoAnimations.ACT_FEIGN) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setAggressive(false);
        dino.getNavigation().stop();
        readyAt = dino.tickCount + (part == Part.APPROACH ? 60 : 300);
        hunter = null;
        brood = null;
        young.clear();
    }

    /** Multiplier at which a hunter trots behind such a bait: a little faster than the bait limps, whatever its own top speed is. */
    static double trot(BaseDinoEntity h, BaseDinoEntity bait) {
        double a = h.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED), b = bait.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED);
        return Math.min(DinoSpecies.RUN_MULT, LIMP * 1.14D * b / Math.max(0.01D, a));
    }
}
