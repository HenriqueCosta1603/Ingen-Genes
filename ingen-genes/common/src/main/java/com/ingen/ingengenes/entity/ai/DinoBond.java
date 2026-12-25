package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import org.jetbrains.annotations.Nullable;

import java.util.UUID;

/** The mate for life of one animal (NewDinos.pairs, DinoPairGoal): who it is, whether it lives, and until when the one that is left mourns and stays alone. */
public final class DinoBond {
    /** Two minutes beside the body. */
    private static final int MOURNS = 2400;
    /** Two days before it dances with another. */
    private static final int ALONE = 48000;
    /** A mate that has not been seen for so long is gone for good (one day with this animal loaded). */
    private static final int GONE = 24000;
    /** How many times its own weight an attacker may have before it does not dare to help. */
    private static final double DARES = 4.0D;
    /** Up to how many times its own weight a hunter may let go of the prey when the mate strikes it. */
    private static final double IMPRESSED = 1.5D;

    private final BaseDinoEntity dino;
    @Nullable
    private UUID mate;
    @Nullable
    private BaseDinoEntity body;
    private long mournUntil;
    private long freeAt;
    private int missing;
    /** Game time from which it feels like dancing again. */
    long danceAt;
    @Nullable
    DinoPairGoal.Dance dance;

    public DinoBond(BaseDinoEntity dino) {
        this.dino = dino;
    }

    private long now() {
        return dino.level().getGameTime();
    }

    public boolean paired() {
        return mate != null;
    }

    boolean free() {
        return mate == null && now() >= freeAt;
    }

    /** The living mate, when it is anywhere near. */
    @Nullable
    public BaseDinoEntity mate() {
        return mate != null && dino.level() instanceof ServerLevel level && level.getEntity(mate) instanceof BaseDinoEntity m && m.isAlive() ? m : null;
    }

    /** The dead mate it still stays with. */
    @Nullable
    BaseDinoEntity body() {
        return body != null && !body.isRemoved() && now() < mournUntil ? body : null;
    }

    /** Two that are free become a pair; one that has a mate keeps it. */
    public static void join(BaseDinoEntity a, BaseDinoEntity b) {
        if (!NewDinos.pairs(a.speciesId()) || a.bond().paired() || b.bond().paired()) return;
        a.bond().mate = b.getUUID();
        b.bond().mate = a.getUUID();
        a.bond().missing = b.bond().missing = 0;
        a.bond().danceAt = b.bond().danceAt = a.level().getGameTime() + 9000L + a.getRandom().nextInt(6000);
    }

    /** A hunter struck by the mate of its prey: every other time it gives up and looks for something easier. */
    public static void struck(BaseDinoEntity hunter, @Nullable Entity by) {
        if (!(by instanceof BaseDinoEntity m) || !NewDinos.pairs(m.speciesId()) || !m.cornered() || !m.bond().paired() || !hunter.temperament().hunts()
                || hunter.expelledTicks() > 0 || hunter.bodyMass() > m.bodyMass() * IMPRESSED || hunter.getRandom().nextBoolean()) return;
        hunter.setTarget(null);
        hunter.setHuntCooldown(1200);
        hunter.expel(m.position(), 200);
        m.setTarget(null);
    }

    /** Faithful: while its mate is about, no other will do. */
    public boolean refuses(BaseDinoEntity other) {
        BaseDinoEntity m = mate();
        return m != null && m != other && m.distanceToSqr(dino) < 48.0D * 48.0D;
    }

    /** Once a second. */
    public void tick() {
        if (mate == null || !(dino.level() instanceof ServerLevel level)) return;
        Entity e = level.getEntity(mate);
        if (e instanceof BaseDinoEntity m) {
            missing = 0;
            if (m.isAlive()) return;
            if (body == null) {
                body = m;
                mournUntil = now() + MOURNS;
            }
        } else if (body == null && (missing += 20) < GONE) {
            return;
        }
        if (body() == null) {
            mate = null;
            body = null;
            freeAt = now() + ALONE;
        }
    }

    /** Somebody bites this animal: its mate comes and fights at its side. */
    public void bitten(@Nullable Entity by) {
        BaseDinoEntity m = mate();
        if (m == null || !(by instanceof BaseDinoEntity foe) || foe == m || !foe.isAlive() || m.growth() < 0.8F || m.isHeld() || m.isPassenger()
                || m.distanceToSqr(dino) > 32.0D * 32.0D || foe.bodyMass() > m.bodyMass() * DARES) return;
        m.setDinoSleeping(false);
        m.standsUpTo(foe, 240);
    }

    public void save(CompoundTag tag) {
        if (mate != null) tag.putUUID("InGenMate", mate);
        if (freeAt > now()) tag.putLong("InGenWidowed", freeAt);
        if (danceAt > now()) tag.putLong("InGenDance", danceAt);
    }

    public void load(CompoundTag tag) {
        mate = tag.hasUUID("InGenMate") ? tag.getUUID("InGenMate") : null;
        freeAt = tag.getLong("InGenWidowed");
        danceAt = tag.getLong("InGenDance");
    }
}
