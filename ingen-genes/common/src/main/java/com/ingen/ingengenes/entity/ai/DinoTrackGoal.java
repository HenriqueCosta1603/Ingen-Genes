package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Reads the tracks of others (Megalosaurus, NewDinos.tracks). Hungry and with no prey in sight, it stoops over a trail, walks along it with the
 * snout over the ground, stops now and then to read a print, and when it sees the animal that left it the hunt begins
 * (DinoHuntGoal). Where the trail goes into water it is lost. In Oxfordshire the tracks of a large theropod, most likely this one, cross those of
 * giants in the mud of a lagoon; that it followed tracks is a guess, after hunters of today that do.
 */
public class DinoTrackGoal extends Goal {
    private enum Phase { READ, FOLLOW, LOST }

    /** How far a trail is noticed, and how far away the animal that left it may be. */
    private static final double NOSE = 12.0D;
    private static final double FAR = 90.0D;
    /** The "sniff" clip of this species. */
    private static final int READ_TICKS = 80;
    /** Points of the trail between two stops. */
    private static final int LEG = 12;
    private static final double PACE = DinoSpecies.RUN_MULT * 0.5D;
    private static final int PATIENCE = 2400;
    private static final int REST = 1200;

    private final BaseDinoEntity dino;
    private Phase phase = Phase.READ;
    @Nullable
    private BaseDinoEntity quarry;
    @Nullable
    private DinoTracks.Mark mark;
    private int since;
    private int legs;
    private int walking;
    private int stuck;
    private int nextLook;
    private boolean over;

    public DinoTrackGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean ready() {
        return (dino.hungry() || dino.huntsForYoung()) && dino.getTarget() == null && dino.huntCooldown() <= 0 && dino.growth() >= 0.5F
                && !dino.isDinoSleeping() && dino.expelledTicks() <= 0 && !dino.isInWater();
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < nextLook || !ready()) return false;
        nextLook = dino.tickCount + 40;
        if (DinoSenses.findCarcass(dino, 24.0D) != null) return false;
        long newest = Long.MIN_VALUE;
        quarry = null;
        for (BaseDinoEntity o : dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(FAR, 16.0D, FAR))) {
            if (o.getType() == dino.getType() || o.tracks().length() < 3 || seen(o)) continue;
            DinoTracks.Mark m = o.tracks().near(dino.position(), NOSE);
            if (m == null || m.wet() || m.time() <= newest || !DinoSenses.isPrey(dino, o)) continue;
            newest = m.time();
            quarry = o;
            mark = m;
        }
        return quarry != null;
    }

    private boolean seen(BaseDinoEntity o) {
        double sight = dino.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.FOLLOW_RANGE) * 0.6D;
        return dino.distanceToSqr(o) < sight * sight && dino.getSensing().hasLineOfSight(o);
    }

    @Override
    public boolean canContinueToUse() {
        return !over && quarry != null && quarry.isAlive() && quarry.level() == dino.level() && ready() && walking < PATIENCE;
    }

    @Override
    public void start() {
        over = false;
        walking = 0;
        stuck = 0;
        legs = LEG; // the first print is read
        go(Phase.FOLLOW);
    }

    private void go(Phase to) {
        phase = to;
        since = 0;
        if (to == Phase.FOLLOW) {
            dino.setDinoAction(DinoAnimations.ACT_TRACK);
        } else {
            dino.getNavigation().stop();
            dino.setDinoAction(DinoAnimations.ACT_SNIFF);
        }
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_TRACK || dino.dinoAction() == DinoAnimations.ACT_SNIFF) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        nextLook = dino.tickCount + (dino.getTarget() != null ? 100 : REST);
        quarry = null;
        mark = null;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (quarry == null || mark == null) return;
        since++;
        walking++;
        if (phase != Phase.LOST && walking % 10 == 0 && seen(quarry)) { // there it is
            if (DinoSenses.isPrey(dino, quarry)) dino.setTarget(quarry);
            over = true;
            return;
        }
        if (phase != Phase.FOLLOW) {
            dino.getNavigation().stop();
            if (since % 14 == 6 && since < 40) dino.playSound(SoundEvents.SNIFFER_SNIFFING, 0.8F, 0.7F + dino.getRandom().nextFloat() * 0.1F);
            DinoTracks.Mark next = quarry.tracks().after(mark);
            if (next != null && !next.wet()) dino.getLookControl().setLookAt(next.at().x, next.at().y + (since > 46 ? 1.5D : 0.0D), next.at().z, 10.0F, 30.0F);
            if (since < READ_TICKS) return;
            if (phase == Phase.LOST) over = true;
            else go(Phase.FOLLOW);
            return;
        }
        dino.setDinoAction(DinoAnimations.ACT_TRACK); // being hit or fed resets it
        Vec3 at = mark.at();
        double close = dino.getBbWidth() * 0.5D + 1.4D;
        if (at.subtract(dino.position()).horizontalDistanceSqr() < close * close) {
            stuck = 0;
            DinoTracks.Mark next = quarry.tracks().after(mark);
            if (++legs >= LEG) {
                legs = 0;
                go(Phase.READ);
                return;
            }
            if (next == null || next.wet()) { // the end of it: into the water, or the animal flew up
                go(Phase.LOST);
                return;
            }
            mark = next;
            walk();
        } else if (dino.getNavigation().isDone() || since % 20 == 0) {
            if (++stuck > 12) { // cannot get there; the trail goes on behind the obstacle, perhaps
                DinoTracks.Mark next = quarry.tracks().after(mark);
                if (next == null || next.wet() || stuck > 24) {
                    go(Phase.LOST);
                    return;
                }
                mark = next;
            }
            walk();
        }
        dino.getLookControl().setLookAt(mark.at().x, mark.at().y, mark.at().z, 10.0F, 30.0F);
    }

    private void walk() {
        if (mark == null) return;
        dino.getNavigation().moveTo(mark.at().x, mark.at().y, mark.at().z, PACE);
    }
}
