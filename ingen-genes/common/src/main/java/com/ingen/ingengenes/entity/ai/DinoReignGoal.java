package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.NeutralMob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.Iterator;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * The king and its tribute (Rajasaurus, "king lizard", NewDinos.reigns). A sneaking player gives it meat: every piece buys ten minutes, up to an hour, in which it keeps the
 * place where it was paid. Monsters and other hunters that come within sight are met, roared at and sent away without a bite; one that still stands before it is thrown back
 * with the horn. It leaves the livestock there alone. In the last minute it walks up to somebody and demands the next tribute; if nobody pays, the pact is over and it is hungry.
 * Fact: one low horn, and a skull without the spongy bone that softens blows, so that it rather shoved or showed off than rammed; it was among the largest hunters of its island.
 * That other hunters gave way to it is a guess from large hunters of today, and the pact with people is made up.
 */
public class DinoReignGoal extends Goal {
    /** Ticks that a piece of meat buys, and the most it can be paid in advance. */
    public static final int PIECE = 12000, MOST = 72000;
    /** Blocks around the court that it keeps; blocks at which it hears of a stranger, and at which the roar works. */
    private static final double COURT = 26.0D, SEE = 26.0D, ROAR = 17.0D;
    /** Length of the roar in ticks, the part of it in which it works, how long the others run, the last minute of the pact. */
    private static final int EDICT = 48, FROM = 18, TO = 34, FEAR = 300, DUE = 1200;

    private enum Part { MEET, ROAR, WATCH, COLLECT }

    private final BaseDinoEntity dino;
    private final Map<Mob, Integer> afraid = new WeakHashMap<>();
    private Part part = Part.WATCH;
    @Nullable
    private Mob stranger;
    @Nullable
    private Player debtor;
    private int ticks, horn;
    private boolean over;

    public DinoReignGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.9F && dino.getTarget() == null && dino.expelledTicks() <= 0 && !dino.isHeld() && !dino.isInWater()
                && !dino.isPassenger() && !dino.isLeashed() && !dino.isInLove() && dino.court() != null;
    }

    @Override
    public boolean canUse() {
        if (!fit() || dino.tickCount % 5 > 1) return false;
        if (dino.pactLeft() <= 0) {
            finish();
            return false;
        }
        stranger = strangest();
        if (stranger != null) {
            part = Part.MEET;
            return true;
        }
        if (dino.pactLeft() < DUE && (debtor = payer()) != null) {
            part = Part.COLLECT;
            return true;
        }
        return false;
    }

    private void finish() {
        if (payer() instanceof Player p) p.displayClientMessage(Component.translatable("message.ingen_genes.reign.over", dino.getDisplayName()), true);
        dino.endPact();
    }

    @Override
    public boolean canContinueToUse() {
        return !over && fit();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        over = false;
        if (dino.isDinoSleeping()) dino.setDinoSleeping(false);
        next(part);
    }

    @Override
    public void stop() {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        stranger = null;
        debtor = null;
        afraid.clear();
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(p == Part.ROAR ? DinoAnimations.ACT_EDICT : DinoAnimations.ACT_NONE);
        if (p != Part.WATCH) dino.getNavigation().stop();
    }

    // ------------------------------------------------------------------ who has to go
    private boolean strange(Mob m) {
        BlockPos court = dino.court();
        if (court == null || m == dino || !m.isAlive() || m.isNoAi() || m.isPassenger() || afraid.containsKey(m) || Math.abs(m.getY() - dino.getY()) > 6.0D) return false;
        double dx = m.getX() - court.getX() - 0.5D, dz = m.getZ() - court.getZ() - 0.5D;
        if (dx * dx + dz * dz > COURT * COURT) return false;
        if (m instanceof BaseDinoEntity o) {
            return !o.speciesId().equals(dino.speciesId()) && o.temperament().hunts() && o.growth() >= 0.5F && !o.isLeashed() && !o.isVehicle() && o.expelledTicks() <= 0 && !o.isDinoSleeping()
                    && (o.getTarget() != null || o.hunger() > 50.0F) && o.dominance() < dino.dominance() * 1.2D;
        }
        return m instanceof Enemy && !(m instanceof NeutralMob && m.getTarget() == null) && m.getMaxHealth() < 150.0F;
    }

    @Nullable
    private Mob strangest() {
        Mob best = null;
        double least = Double.MAX_VALUE;
        for (Mob m : dino.level().getEntitiesOfClass(Mob.class, dino.getBoundingBox().inflate(SEE, 6.0D, SEE), this::strange)) {
            double d = m.distanceToSqr(dino);
            if (d < least && dino.getSensing().hasLineOfSight(m)) {
                least = d;
                best = m;
            }
        }
        return best;
    }

    /** The one who paid if they are near, or else the nearest player. */
    @Nullable
    private Player payer() {
        Player best = null;
        double least = 40.0D * 40.0D;
        for (Player p : dino.level().players()) {
            double d = p.distanceToSqr(dino);
            if (p.isSpectator() || !p.isAlive() || d > 40.0D * 40.0D) continue;
            if (p.getUUID().equals(dino.vassal())) return p;
            if (d < least) {
                least = d;
                best = p;
            }
        }
        return best;
    }

    // ------------------------------------------------------------------ its rounds
    @Override
    public void tick() {
        ticks++;
        if (horn > 0) horn--;
        if (!(dino.level() instanceof ServerLevel level)) return;
        chase();
        gore(level);
        switch (part) {
            case MEET -> {
                if (stranger == null || !stranger.isAlive() || afraid.containsKey(stranger) || ticks > 300) {
                    next(Part.WATCH);
                    return;
                }
                double d = dino.distanceTo(stranger);
                dino.getLookControl().setLookAt(stranger, 30.0F, 30.0F);
                if (d > 10.0D || !dino.getSensing().hasLineOfSight(stranger)) {
                    if (ticks % 10 == 1) dino.getNavigation().moveTo(stranger, DinoSpecies.RUN_MULT * 0.8D);
                    return;
                }
                dino.getNavigation().stop();
                if (turned(stranger.position(), 9.0F)) next(Part.ROAR);
            }
            case ROAR -> {
                if (stranger != null && ticks < FROM) turned(stranger.position(), 5.0F);
                if (ticks == 10) dino.callSound();
                if (ticks == FROM) dino.playSound(SoundEvents.RAVAGER_ROAR, 1.6F, 0.6F);
                if (ticks >= FROM && ticks <= TO) {
                    if (ticks % 2 == 0) roar(level);
                }
                if (ticks >= EDICT) next(Part.WATCH);
            }
            case WATCH -> {
                if (ticks % 5 == 0 && (stranger = strangest()) != null) {
                    next(Part.MEET);
                    return;
                }
                BlockPos court = dino.court();
                if (ticks == 40 && court != null && !court.closerToCenterThan(dino.position(), 8.0D)) dino.getNavigation().moveTo(court.getX() + 0.5D, court.getY(), court.getZ() + 0.5D, DinoSpecies.STROLL_MULT);
                if (afraid.isEmpty() && ticks > 60 && dino.getNavigation().isDone() || ticks > 600) over = true;
            }
            case COLLECT -> collect();
        }
    }

    /** Everybody before it who has no business here loses heart. */
    private void roar(ServerLevel level) {
        Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.yBodyRot);
        for (Mob m : level.getEntitiesOfClass(Mob.class, dino.getBoundingBox().inflate(ROAR, 6.0D, ROAR), this::strange)) {
            Vec3 to = m.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
            if (to.length() > ROAR || to.length() > 4.0D && to.normalize().dot(ahead) < 0.35D || !dino.getSensing().hasLineOfSight(m)) continue;
            m.setTarget(null);
            if (m instanceof BaseDinoEntity o) o.expel(dino.position(), FEAR);
            afraid.put(m, dino.tickCount + FEAR);
            m.knockback(0.5D, dino.getX() - m.getX(), dino.getZ() - m.getZ());
        }
        Vec3 mouth = dino.position().add(ahead.scale(dino.getBbWidth() * 0.5D + 2.2D)).add(0.0D, dino.getBbHeight() * 0.8D, 0.0D);
        level.sendParticles(ParticleTypes.CLOUD, mouth.x, mouth.y, mouth.z, 3, 0.2D, 0.2D, 0.2D, 0.08D);
    }

    /** Monsters have no goal for running away: it is done here, as long as it watches them go. */
    private void chase() {
        for (Iterator<Map.Entry<Mob, Integer>> it = afraid.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<Mob, Integer> e = it.next();
            Mob m = e.getKey();
            if (!m.isAlive() || dino.tickCount > e.getValue() || m.distanceToSqr(dino) > 34.0D * 34.0D) {
                it.remove();
                continue;
            }
            if (m instanceof BaseDinoEntity) continue; // runs by itself (DinoTerritoryGoal)
            m.setTarget(null);
            if (m instanceof PathfinderMob p && (p.tickCount % 15 == 0 || p.getNavigation().isDone())) {
                Vec3 away = DefaultRandomPos.getPosAway(p, 16, 6, dino.position());
                if (away != null) p.getNavigation().moveTo(away.x, away.y, away.z, 1.35D);
            }
        }
    }

    /** Whoever still stands right before it is thrown back with the horn. */
    private void gore(ServerLevel level) {
        if (horn > 0) {
            if (horn == 24) {
                for (Mob m : level.getEntitiesOfClass(Mob.class, dino.getBoundingBox().inflate(2.6D, 1.0D, 2.6D), this::near)) {
                    m.hurt(level.damageSources().mobAttack(dino), 5.0F);
                    m.knockback(1.6D, dino.getX() - m.getX(), dino.getZ() - m.getZ());
                    m.setDeltaMovement(m.getDeltaMovement().add(0.0D, 0.25D, 0.0D));
                    m.setTarget(null);
                    afraid.put(m, dino.tickCount + FEAR);
                }
            }
            return;
        }
        if (part == Part.ROAR) return;
        for (Mob m : level.getEntitiesOfClass(Mob.class, dino.getBoundingBox().inflate(2.0D, 1.0D, 2.0D), this::near)) {
            turned(m.position(), 90.0F);
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
            horn = 30;
            return;
        }
    }

    private boolean near(Mob m) {
        return !(m instanceof BaseDinoEntity) && (afraid.containsKey(m) || strange(m));
    }

    /** Walks up to somebody and waits before them; the tribute itself is taken in BaseDinoEntity#mobInteract. */
    private void collect() {
        if (dino.pactLeft() <= 0) {
            finish();
            over = true;
            return;
        }
        if (dino.pactLeft() > DUE || debtor == null || !debtor.isAlive() || debtor.isSpectator() || debtor.distanceToSqr(dino) > 48.0D * 48.0D) {
            over = true;
            return;
        }
        if (ticks % 5 == 0 && (stranger = strangest()) != null) {
            next(Part.MEET);
            return;
        }
        dino.getLookControl().setLookAt(debtor, 30.0F, 30.0F);
        double gap = dino.getBbWidth() * 0.5D + 3.2D, d = Math.sqrt(dino.position().subtract(debtor.position()).multiply(1.0D, 0.0D, 1.0D).lengthSqr());
        boolean asks = dino.dinoAction() == DinoAnimations.ACT_DEMAND;
        if (d > gap + (asks ? 2.5D : 0.6D)) {
            if (asks) dino.setDinoAction(DinoAnimations.ACT_NONE);
            if (ticks % 10 == 1) dino.getNavigation().moveTo(debtor, DinoSpecies.STROLL_MULT * 1.2D);
            return;
        }
        dino.getNavigation().stop();
        if (!turned(debtor.position(), asks ? 2.0F : 6.0F) || asks) {
            if (asks && ticks % 100 == 45) dino.callSound();
            if (asks && ticks % 200 == 0) ask();
            return;
        }
        dino.setDinoAction(DinoAnimations.ACT_DEMAND);
        ask();
    }

    private void ask() {
        if (debtor != null) debtor.displayClientMessage(Component.translatable("message.ingen_genes.reign.demand", dino.getDisplayName()), true);
    }

    private boolean turned(Vec3 to, float step) {
        float yaw = (float) (Mth.atan2(to.z - dino.getZ(), to.x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, step));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        return Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) < 4.0F;
    }
}
