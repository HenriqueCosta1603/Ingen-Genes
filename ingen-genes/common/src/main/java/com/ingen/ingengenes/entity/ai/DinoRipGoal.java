package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Opens the body of a big animal (Torvosaurus, NewDinos.rips): bites, digs both thumb claws in, hauls back three times until a piece
 * comes off, and flings it aside (the "rip" animation). It does so up to three times, then it eats (DinoCarcassGoal).
 * The pieces lie around the body as food for its young, for small hunters that would not get near it otherwise, and for a brave player.
 * An opened body is also eaten faster by everyone. That it took giants apart and fed others that way is a hypothesis from its arms and teeth.
 */
public class DinoRipGoal extends Goal {
    /** Times of the clip in ticks: bites in, hauls, piece comes off, lets go of it. */
    private static final int LENGTH = 72;
    private static final int BITES = DinoAnimations.BLEND + 13;
    private static final int TEARS = DinoAnimations.BLEND + 44;
    private static final int FLINGS = DinoAnimations.BLEND + 56;
    private static final int RIPS = 3;
    private static final int WALK = 400;
    /** Shares of its own mass and kilos: a smaller body is eaten as it is. */
    private static final double WORTH_IT = 0.2D;
    private static final double KG = 300.0D;
    /** Part of the body that one piece takes away. */
    private static final float PIECE = 0.05F;
    private static final double SCRAPS = 12.0D;

    private final BaseDinoEntity dino;
    @Nullable
    private BaseDinoEntity body;
    /** The piece between its teeth. */
    @Nullable
    private ItemEntity piece;
    private boolean tearing;
    private int ticks;

    public DinoRipGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld()
                && !dino.isPassenger() && !dino.isLeashed() && !dino.isInWater();
    }

    private boolean worthIt(BaseDinoEntity b) {
        return !b.isRemoved() && b.meat() > 0.0F && b.timesOpened() < RIPS && b.bodyMass() >= Math.max(KG, dino.bodyMass() * WORTH_IT) && !b.isInWater();
    }

    /** Somebody stronger feeds there, or another of its kind is at it. */
    private boolean taken(BaseDinoEntity b) {
        return !dino.level().getEntitiesOfClass(BaseDinoEntity.class, b.getBoundingBox().inflate(10.0D),
                o -> o != dino && o.isAlive() && (o.eatingFrom() == b || o.dinoAction() == DinoAnimations.ACT_RIP) && o.dominance() > dino.dominance()).isEmpty();
    }

    @Override
    public boolean canUse() {
        if (dino.growth() < 0.8F || !calm()) return false;
        BaseDinoEntity own = dino.freshKill();
        if (own != null && worthIt(own)) {
            body = own;
            return true;
        }
        if (dino.hunger() < 30.0F || dino.getRandom().nextInt(reducedTickDelay(20)) != 0) return false;
        body = DinoSenses.findCarcass(dino, 40.0D);
        return body != null && worthIt(body) && !taken(body);
    }

    @Override
    public void start() {
        tearing = false;
        ticks = 0;
    }

    @Override
    public boolean canContinueToUse() {
        if (body == null || body.isRemoved() || !calm()) return false;
        return tearing || worthIt(body) && ticks < WALK;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    private double size() {
        return dino.getAgeScale() * dino.getScale();
    }

    /** From its own middle to the middle of the body when the jaws are on the flank. */
    private double spot() {
        return NewDinos.get(dino.speciesId()).ripReach * size() + body.getBbWidth() * 0.2D;
    }

    private float face(Vec3 at, float turn) {
        Vec3 to = at.subtract(dino.position());
        float yaw = (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, turn));
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        return Math.abs(Mth.degreesDifference(dino.getYRot(), yaw));
    }

    @Override
    public void tick() {
        if (body == null || !(dino.level() instanceof ServerLevel server)) return;
        ticks++;
        if (tearing) tear(server);
        else walk();
    }

    private void walk() {
        if (!worthIt(body)) return; // that was the last piece: now it eats
        double off = body.position().subtract(dino.position()).horizontalDistance(), spot = spot();
        if (off > spot + 0.6D) {
            if (ticks % 10 == 1) dino.getNavigation().moveTo(body, DinoSpecies.STROLL_MULT * 1.5D);
            return;
        }
        dino.getNavigation().stop();
        if (off < spot - 0.8D && ticks < WALK / 2) { // too close: a few steps back
            Vec3 back = dino.position().subtract(body.position()).multiply(1.0D, 0.0D, 1.0D);
            if (back.lengthSqr() < 0.01D) back = Vec3.directionFromRotation(0.0F, dino.getYRot() + 180.0F);
            back = back.normalize().scale(0.06D);
            dino.setDeltaMovement(back.x, dino.getDeltaMovement().y, back.z);
            face(body.position(), 6.0F);
            return;
        }
        if (face(body.position(), 6.0F) > 6.0F) return;
        tearing = true;
        ticks = 0;
        dino.setEatingFrom(body); // the others keep away or wait (DinoCarcassGoal)
        dino.setDinoAction(DinoAnimations.ACT_RIP);
    }

    private Vec3 at(double ahead, double up, double left) {
        Vec3 f = Vec3.directionFromRotation(0.0F, dino.getYRot());
        double k = size();
        return dino.position().add(f.x * ahead * k + f.z * left * k, up * k, f.z * ahead * k - f.x * left * k);
    }

    private void tear(ServerLevel server) {
        dino.getNavigation().stop();
        face(body.position(), 3.0F);
        int t = ticks;
        double jaws = NewDinos.get(dino.speciesId()).ripReach;
        if (t == BITES) {
            dino.playSound(SoundEvents.EVOKER_FANGS_ATTACK, 1.2F, 0.6F);
            shreds(server, at(jaws, 0.9D, 0.0D), 8);
        } else if (t > BITES && t < TEARS && (t - BITES) % 11 == 7) { // each haul
            dino.playSound(SoundEvents.SLIME_BLOCK_BREAK, 1.0F, 0.5F);
            shreds(server, at(jaws, 1.0D, 0.0D), 5);
        } else if (t == TEARS) {
            int n = Mth.clamp((int) (body.bodyMass() / 1200.0D) + 1, 1, 4);
            body.open(PIECE);
            dino.playSound(SoundEvents.TURTLE_EGG_BREAK, 1.4F, 0.4F);
            dino.playEatSound();
            Vec3 m = at(jaws, 1.3D, 0.0D);
            shreds(server, m, 14);
            piece = new ItemEntity(server, m.x, m.y, m.z, new ItemStack(Items.BEEF, n), 0.0D, 0.0D, 0.0D);
            piece.setNoGravity(true);
            piece.setNeverPickUp();
            server.addFreshEntity(piece);
        } else if (t > TEARS && t < FLINGS && piece != null) { // goes up with the head
            float k = Math.min(1.0F, (t - TEARS) / 5.0F);
            Vec3 m = at(jaws + 0.15D * k, 1.2D + 1.0D * k, 0.0D);
            piece.setPos(m.x, m.y, m.z);
            piece.setDeltaMovement(Vec3.ZERO);
        } else if (t == FLINGS) {
            fling(server);
        }
        if (t < LENGTH + DinoAnimations.BLEND) return;
        ticks = 0;
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        tearing = false;
    }

    /** The piece breaks up in the air and lands beside the body; no part of it is thrown twice to the same side. */
    private void fling(ServerLevel server) {
        if (piece == null) return;
        Vec3 from = piece.position();
        int n = piece.isRemoved() ? 0 : piece.getItem().getCount();
        piece.discard();
        piece = null;
        dino.playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 1.0F, 0.6F);
        for (int i = 0; i < n; i++) {
            float turn = dino.getYRot() + (i % 2 == 0 ? 1.0F : -1.0F) * (55.0F + dino.getRandom().nextFloat() * 60.0F);
            Vec3 v = Vec3.directionFromRotation(0.0F, turn).scale(0.26D + 0.16D * dino.getRandom().nextDouble());
            ItemEntity e = new ItemEntity(server, from.x, from.y, from.z, new ItemStack(Items.BEEF), v.x, 0.22D, v.z);
            e.setPickUpDelay(20);
            server.addFreshEntity(e);
        }
        shreds(server, from, 6);
    }

    private static void shreds(ServerLevel server, Vec3 at, int n) {
        server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.BEEF)), at.x, at.y, at.z, n, 0.3D, 0.2D, 0.3D, 0.08D);
    }

    @Override
    public void stop() {
        if (piece != null && dino.level() instanceof ServerLevel server) fling(server); // startled: it drops what it holds
        if (dino.dinoAction() == DinoAnimations.ACT_RIP) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setEatingFrom(null);
        body = null;
        tearing = false;
    }

    /** For the others (DinoCarcassGoal): pieces of an opened body lie about, so a smaller hunter need not wait for its turn at it. */
    public static boolean scraps(BaseDinoEntity eater, BaseDinoEntity body) {
        if (body.timesOpened() == 0 || eater.hunger() < 35.0F || NewDinos.rips(eater.speciesId()) && eater.growth() >= 0.8F) return false;
        return !eater.level().getEntitiesOfClass(ItemEntity.class, eater.getBoundingBox().inflate(SCRAPS, 4.0D, SCRAPS),
                e -> e.isAlive() && !e.isNoGravity() && eater.isFood(e.getItem())).isEmpty();
    }
}
