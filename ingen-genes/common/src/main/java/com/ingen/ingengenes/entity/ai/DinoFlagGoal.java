package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

/**
 * The white flag (Dryosaurus, NewDinos.flags). The first of the herd to notice a hunter stamps its foot and throws the tail up, white
 * side out; the others do the same and burst apart like a covey of quail, the young each behind a grown one. A hunter runs after the
 * white. When it is all but there, or has stared at it long enough, the tail drops and the animal throws itself aside: most hunters run on to where the white
 * was going and stand there. One that has been fooled that day falls for it less often. Later the herd comes together again.
 * Fact: it had long legs and no other weapon; the relative Dysalotosaurus lived in herds of all ages (Huebner 2011).
 * Guess: the white tail and all that is done with it, after white-tailed deer, pronghorns and cottontail rabbits.
 */
public class DinoFlagGoal extends Goal {
    private static final double SEES = 24.0D;
    /** Clip "startle": the foot comes down, comes down again, the tail is up. */
    private static final int STAMP = 9;
    private static final int STAMP_AGAIN = 13;
    private static final int UP = 16;
    /** Ticks with the tail up before the trick can work: the hunter has to have the white in its eyes. */
    private static final int SHOWN = 24;
    private static final double CLOSE = 5.0D;
    /** A slower hunter never gets that close: this long after the white it can be fooled from further off. */
    private static final int STARED = 60;
    private static final double FAR = 16.0D;
    private static final int SLIPS = 55;
    private static final int LONGEST = 600;
    private static final int GATHERS = 500;
    /** Part of the hunters that are fooled, and of those that were fooled less than a day ago. */
    private static final float FOOLED = 0.85F;
    private static final float WISER = 0.4F;
    /** How far the hunter runs on past the place of the trick, and how long it is at a loss. */
    private static final double RUNS_ON = 13.0D;
    private static final int LOST = 90;

    private enum Part { STAMPING, FLAG, SLIP, GATHER }

    /** What a fooled hunter keeps in mind: where the white was going, until when it looks for it. */
    public record Decoy(Vec3 to, long since, long until) {}

    private final BaseDinoEntity dino;
    private Part part = Part.FLAG;
    private int ticks;
    private int calm;
    private int readyAt;
    @Nullable
    private LivingEntity hunter;
    @Nullable
    private Vec3 danger;
    /** The grown one whose tail this young one follows. */
    @Nullable
    private BaseDinoEntity guide;
    private Vec3 slip = Vec3.ZERO;
    private final List<BaseDinoEntity> herd = new ArrayList<>();

    public DinoFlagGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean able() {
        return dino.isAlive() && !dino.isDinoSleeping() && !dino.isInWater() && !dino.isPassenger() && !dino.isHeld() && !dino.isLeashed();
    }

    private static boolean flagging(BaseDinoEntity d) {
        return d.dinoAction() == DinoAnimations.ACT_FLAG;
    }

    /** The nearest hunter in sight that is after one of its kind; the one after itself counts first. */
    @Nullable
    private BaseDinoEntity spot() {
        BaseDinoEntity best = null;
        double nearest = Double.MAX_VALUE;
        for (BaseDinoEntity o : DinoSenses.predators(dino, SEES)) {
            if (o.getTarget() == null || o.getTarget().getType() != dino.getType() || o.decoy() != null) continue;
            if (o.sneaks() && (dino.distanceToSqr(o) > 144.0D || dino.getRandom().nextInt(5) != 0)) continue; // crouched: goes unnoticed most of the time
            double d = dino.distanceToSqr(o) * (o.getTarget() == dino ? 0.1D : 1.0D);
            if (d >= nearest || !dino.getSensing().hasLineOfSight(o)) continue;
            nearest = d;
            best = o;
        }
        return best;
    }

    // ------------------------------------------------------------------ goal

    @Override
    public boolean canUse() {
        if (dino.tickCount < readyAt || !able()) return false;
        if (dino.alarmTicks() > 0 && dino.alarmFrom() != null) {
            danger = dino.alarmFrom();
            hunter = spot();
            if (hunter == null) hunter = dino.getLastHurtByMob();
            if (hunter != null && (!hunter.isAlive() || dino.distanceToSqr(hunter) > 900.0D)) hunter = null;
            return true;
        }
        if (dino.getRandom().nextInt(reducedTickDelay(8)) != 0) return false;
        hunter = spot();
        if (hunter == null) return false;
        danger = hunter.position();
        return true;
    }

    @Override
    public boolean canContinueToUse() {
        if (!able() || danger == null) return false;
        return switch (part) {
            case STAMPING -> true;
            case FLAG -> ticks < LONGEST;
            case SLIP -> ticks < SLIPS;
            case GATHER -> ticks < GATHERS && !herd.isEmpty();
        };
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        calm = 0;
        guide = null;
        dino.setEatingFrom(null);
        dino.setTarget(null);
        herd.clear();
        herd.addAll(DinoSenses.mates(dino, 28.0D));
        boolean first = dino.growth() >= 0.8F && dino.alarmTicks() <= 0 && hunter != null && dino.distanceToSqr(hunter) > 49.0D;
        for (BaseDinoEntity m : herd) if (flagging(m)) first = false;
        next(first ? Part.STAMPING : Part.FLAG);
        dino.getNavigation().stop();
        if (first) dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.STARTLE);
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(p == Part.FLAG ? DinoAnimations.ACT_FLAG : DinoAnimations.ACT_NONE);
    }

    @Override
    public void tick() {
        ticks++;
        if (hunter != null && !hunter.isAlive()) hunter = null;
        if (hunter != null && part != Part.GATHER) danger = hunter.position();
        switch (part) {
            case STAMPING -> stamp();
            case FLAG -> flag();
            case SLIP -> {
                if (ticks > 8 && (ticks % 10 == 0 || dino.getNavigation().isDone())) run(slip, Math.PI / 5.0D, DinoSpecies.RUN_MULT);
                if (ticks >= SLIPS - 1) next(Part.GATHER);
            }
            case GATHER -> gather();
        }
    }

    private void stamp() {
        dino.getNavigation().stop();
        if (hunter != null) dino.getLookControl().setLookAt(hunter, 30.0F, 30.0F);
        if (ticks == STAMP || ticks == STAMP_AGAIN) {
            dino.playSound(SoundEvents.HORSE_STEP_WOOD, 1.2F, 0.8F);
            dust(5);
            if (ticks == STAMP) for (BaseDinoEntity m : herd) if (m.isAlive()) m.alarm(danger, 100);
        }
        if (ticks < UP) return;
        dino.callSound();
        next(Part.FLAG);
    }

    private void flag() {
        if (ticks % 10 == 0) {
            BaseDinoEntity now = spot();
            if (now != null) {
                hunter = now;
                danger = now.position();
            }
            boolean safe = now == null && dino.alarmTicks() <= 0;
            calm = safe ? calm + 10 : 0;
            if (calm >= 40) {
                next(Part.GATHER);
                return;
            }
        }
        if (trick()) return;
        if (ticks % 8 != 1 && !dino.getNavigation().isDone()) return;
        if (dino.growth() < 0.5F && follow()) return;
        Vec3 away = flat(dino.position().subtract(danger));
        Vec3 mid = Vec3.ZERO;
        int n = 0;
        boolean young = false;
        for (BaseDinoEntity m : herd) {
            if (!m.isAlive() || m.distanceToSqr(dino) > 400.0D) continue;
            mid = mid.add(m.position());
            n++;
            young |= m.growth() < 0.5F && dino.growth() >= 0.8F && m.distanceToSqr(dino) < 100.0D;
        }
        // apart from the others and away from the hunter
        if (n > 0 && ticks < 60) away = flat(away.add(flat(dino.position().subtract(mid.scale(1.0D / n))).scale(0.9D)));
        double tired = ticks < 200 ? 1.0D : 0.8D;
        boolean near = hunter != null && dino.distanceToSqr(hunter) < 64.0D;
        run(away, Math.PI / 6.0D, DinoSpecies.RUN_MULT * (young && !near ? 0.7D : tired)); // a grown one with young behind it does not leave them
    }

    /** Runs after the nearest white tail. */
    private boolean follow() {
        if (guide == null || !guide.isAlive() || guide.distanceToSqr(dino) > 900.0D) {
            guide = null;
            for (BaseDinoEntity m : herd) {
                if (m.isAlive() && m.growth() >= 0.8F && flagging(m) && (guide == null || dino.distanceToSqr(m) < dino.distanceToSqr(guide))) guide = m;
            }
        }
        return guide != null && dino.getNavigation().moveTo(guide, DinoSpecies.RUN_MULT);
    }

    // ------------------------------------------------------------------ the trick

    private boolean trick() {
        if (ticks < SHOWN || !(hunter instanceof BaseDinoEntity h) || h.getTarget() != dino || h.sneaks() || h.decoy() != null || !dino.onGround()) return false;
        Vec3 line = dino.position().subtract(h.position()).multiply(1.0D, 0.0D, 1.0D);
        if (line.length() - (dino.getBbWidth() + h.getBbWidth()) * 0.5D > (ticks < STARED ? CLOSE : FAR)) return false;
        line = flat(line);
        long now = dino.level().getGameTime();
        boolean fooled = dino.getRandom().nextFloat() < (now - h.fooledAt() < 24000L ? WISER : FOOLED);
        slip = line.yRot(dino.getRandom().nextBoolean() ? 1.65F : -1.65F);
        if (!free(slip)) slip = slip.scale(-1.0D);
        if (!free(slip)) return false; // hemmed in: runs on
        if (fooled) {
            Decoy decoy = new Decoy(h.position().add(line.scale(RUNS_ON)), now, now + LOST);
            for (BaseDinoEntity mate : DinoSenses.mates(h, 20.0D)) if (mate.getTarget() == dino) mate.lose(decoy); // the whole pack looked at the same white
            h.lose(decoy);
        }
        next(Part.SLIP);
        readyAt = dino.tickCount + 260; // the tail stays down: a second time it is plain running (DinoFleeGoal)
        dino.getNavigation().stop();
        dino.setDeltaMovement(slip.x * 0.62D, 0.24D, slip.z * 0.62D);
        dino.hasImpulse = true;
        dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.JINK);
        dino.playSound(SoundEvents.PLAYER_ATTACK_NODAMAGE, 0.6F, 1.3F);
        dust(12);
        return true;
    }

    private boolean free(Vec3 way) {
        return dino.level().noCollision(dino, dino.getBoundingBox().move(way.scale(2.5D)).move(0.0D, 0.3D, 0.0D));
    }

    /** The hunter's side of it (DinoHuntGoal): on to where the white was going, then it stands and looks about; true when it gives up. */
    static boolean search(BaseDinoEntity h) {
        Decoy d = h.decoy();
        if (d == null) return false;
        long now = h.level().getGameTime();
        if (now >= d.until()) {
            h.lose(null);
            return true;
        }
        Vec3 to = d.to();
        boolean there = h.position().subtract(to).horizontalDistanceSqr() < 4.0D || now - d.since() > LOST / 2;
        if (there) {
            h.getNavigation().stop();
            h.setDinoAction(DinoAnimations.ACT_ALERT);
        } else {
            h.getLookControl().setLookAt(to.x, h.getEyeY(), to.z);
            if ((now - d.since()) % 6 == 0) h.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.RUN_MULT);
        }
        return false;
    }

    // ------------------------------------------------------------------ afterwards

    private void gather() {
        if (ticks % 10 != 1) return;
        if (spot() != null) { // it goes on
            danger = null;
            return;
        }
        herd.removeIf(m -> !m.isAlive() || m.distanceToSqr(dino) > 10000.0D);
        if (herd.isEmpty()) return;
        if (dino.growth() < 0.5F && guide != null && guide.isAlive()) { // back to the one it ran after
            if (dino.distanceToSqr(guide) < 9.0D) herd.clear();
            else dino.getNavigation().moveTo(guide, DinoSpecies.RUN_MULT * 0.7D);
            return;
        }
        Vec3 mid = dino.position();
        for (BaseDinoEntity m : herd) mid = mid.add(m.position());
        mid = mid.scale(1.0D / (herd.size() + 1));
        if (ticks == 1 && dino.growth() >= 0.8F && dino.getRandom().nextInt(3) == 0) {
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            dino.callSound();
        }
        if (dino.position().subtract(mid).horizontalDistanceSqr() < 36.0D) {
            herd.clear();
            return;
        }
        if (ticks % 40 == 1 || dino.getNavigation().isDone()) run(mid.subtract(dino.position()), Math.PI / 8.0D, DinoSpecies.STROLL_MULT * 1.8D);
    }

    private static Vec3 flat(Vec3 v) {
        Vec3 h = v.multiply(1.0D, 0.0D, 1.0D);
        return h.lengthSqr() < 0.01D ? new Vec3(1.0D, 0.0D, 0.0D) : h.normalize();
    }

    private void run(Vec3 way, double spread, double speed) {
        Vec3 far = dino.position().add(flat(way).scale(20.0D));
        Vec3 to = null;
        // most of the points drawn from a tall box hang in the air: level ground first, hills after that
        for (int up = 1; up <= 7 && to == null; up += 2) to = DefaultRandomPos.getPosTowards(dino, 14, up, far, spread);
        if (to == null && danger != null && part != Part.GATHER) to = DefaultRandomPos.getPosAway(dino, 14, 7, danger);
        if (to == null) to = DefaultRandomPos.getPos(dino, 12, 7);
        if (to != null) dino.getNavigation().moveTo(to.x, to.y, to.z, speed);
    }

    private void dust(int n) {
        if (!(dino.level() instanceof ServerLevel level)) return;
        BlockState under = level.getBlockState(dino.blockPosition().below());
        if (under.getRenderShape() != RenderShape.INVISIBLE) {
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, under), dino.getX(), dino.getY() + 0.05D, dino.getZ(), n, 0.2D, 0.02D, 0.2D, 0.1D);
        }
    }

    @Override
    public void stop() {
        if (flagging(dino)) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        hunter = null;
        guide = null;
        danger = null;
        herd.clear();
    }
}
