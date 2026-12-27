package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.CaveSpider;
import net.minecraft.world.entity.monster.Endermite;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.monster.Silverfish;
import net.minecraft.world.entity.monster.Slime;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * A snout like a pair of tongs (Qianzhousaurus, NewDinos.tweezes). It plucks monsters off what they ride, swings them up and throws them to its left, and then fights them on foot;
 * small quick monsters it simply hunts down. With a player it does the opposite of rough: asked with an empty hand, it draws the arrows out of him one by one with the tips of its
 * jaws, and bee stings too. Every arrow falls to the ground and heals half a heart.
 * Fact: a snout two thirds as long as the skull, slim, with many narrow teeth, too weak for big prey (Lu and others 2014; Foster and others 2022); the snouts of tyrannosaurids were
 * full of openings for nerves, like those of crocodiles, which feel the lightest touch and carry their eggs between the teeth (Carr and others 2017). Guess: all the rest.
 */
public class DinoTweezeGoal extends Goal {
    private static final int B = DinoAnimations.BLEND;
    /** Ticks of the clip unseat: the jaws shut, open again, the end. */
    private static final int GRAB = B + 6, FLING = B + 24, LENGTH = B + 34;
    /** Ticks of the loop tweeze: the tips close, the arrow is out, it falls; one round. */
    private static final int NIP = B + 14, OUT = B + 20, DROP = B + 32, ROUND = 40;
    /** Way of the tips of the jaws in the clip unseat, measured on the model of a grown one: tick, to its left, up, forward. */
    private static final double[][] TIPS = {{6, 0.0, 1.25, 2.9}, {9, 0.0, 1.4, 2.9}, {13, 0.15, 2.9, 2.55}, {16, -0.35, 2.85, 2.55}, {18, -0.7, 2.8, 2.45}, {22, 1.25, 2.35, 2.3}, {24, 1.35, 2.3, 2.15}};
    private static final double REACH = 2.85D, RANGE = 16.0D;

    private enum Part { GO, UNSEAT, TWEEZE }

    private final BaseDinoEntity dino;
    private Part part = Part.GO;
    @Nullable
    private LivingEntity rider;
    @Nullable
    private Player patient;
    private boolean held, over;
    private int ticks, nextLook, pulled;

    public DinoTweezeGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    // ------------------------------------------------------------------ the player's side
    private static int stuck(Player player) {
        return player.getArrowCount() + player.getStingerCount();
    }

    public void ask(Player player) {
        if (patient != null || part == Part.UNSEAT && rider != null) return;
        if (stuck(player) == 0) {
            say(player, "none");
            return;
        }
        if (dino.getTarget() != null || !fit()) return;
        patient = player;
        say(player, "start");
    }

    private void say(Player player, String what, Object... more) {
        Object[] args = new Object[more.length + 1];
        args[0] = dino.getDisplayName();
        System.arraycopy(more, 0, args, 1, more.length);
        player.displayClientMessage(Component.translatable("message.ingen_genes.tweeze." + what, args), true);
    }

    // ------------------------------------------------------------------ when
    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.8F && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isDinoSleeping() && dino.expelledTicks() <= 0;
    }

    /** A monster that sits on another creature and is small enough for the slim jaws. */
    private boolean mounted(LivingEntity e) {
        return e instanceof Enemy && e.isAlive() && e.getVehicle() instanceof LivingEntity v && !(v instanceof BaseDinoEntity) && !e.hasCustomName() && !e.isInvulnerable() && e.getBbWidth() < 1.0F
                && Math.abs(e.getY() - dino.getY()) < 3.5D;
    }

    private boolean nimble(LivingEntity e) {
        return e instanceof Enemy && e.isAlive() && !e.hasCustomName() && !e.isInvulnerable()
                && (e.isBaby() || e instanceof Slime s && s.getSize() <= 2 || e instanceof Silverfish || e instanceof Endermite || e instanceof CaveSpider);
    }

    @Override
    public boolean canUse() {
        if (!fit()) {
            patient = null;
            return false;
        }
        if (patient != null) return true;
        if (dino.tickCount < nextLook || dino.isInLove()) return false;
        nextLook = dino.tickCount + 10;
        double least = Double.MAX_VALUE;
        LivingEntity small = null;
        rider = null;
        for (LivingEntity e : dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(RANGE, 5.0D, RANGE), x -> mounted(x) || nimble(x))) {
            double d = dino.distanceToSqr(e);
            boolean up = mounted(e);
            if (up == (rider != null) ? d >= least : !up) continue;            // the nearest; a rider before all others
            if (!dino.getSensing().hasLineOfSight(e)) continue;
            least = d;
            if (up) rider = e;
            else small = e;
        }
        if (rider == null && small != null && dino.getTarget() == null) dino.setTarget(small); // DinoHuntGoal does the rest
        return rider != null;
    }

    @Override
    public boolean canContinueToUse() {
        if (over || !fit()) return false;
        if (patient != null) return patient.isAlive() && !patient.isSpectator() && patient.distanceToSqr(dino) < 256.0D && dino.getTarget() == null;
        return rider != null && rider.isAlive() && (part == Part.UNSEAT || mounted(rider) && rider.distanceToSqr(dino) < 900.0D);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        over = held = false;
        pulled = 0;
        next(Part.GO);
    }

    @Override
    public void stop() {
        if (patient != null) say(patient, pulled > 0 ? "done" : "gone", pulled);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setAggressive(false);
        dino.getNavigation().stop();
        if (rider != null && rider.isAlive() && !rider.isPassenger() && patient == null) dino.setTarget(rider);
        patient = null;
        rider = null;
        held = false;
        nextLook = dino.tickCount + 20;
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(p == Part.UNSEAT ? DinoAnimations.ACT_UNSEAT : p == Part.TWEEZE ? DinoAnimations.ACT_TWEEZE : DinoAnimations.ACT_NONE);
        if (p != Part.GO) {
            dino.setAggressive(false);
            dino.getNavigation().stop();
        }
    }

    // ------------------------------------------------------------------ what it does
    @Override
    public void tick() {
        ticks++;
        LivingEntity to = patient != null ? patient : rider;
        if (to == null || !(dino.level() instanceof ServerLevel level)) return;
        switch (part) {
            case GO -> go(to);
            case UNSEAT -> unseat(level, to);
            case TWEEZE -> tweeze(level);
        }
    }

    private double size() {
        return dino.getAgeScale() * dino.getScale();
    }

    private double away(LivingEntity to) {
        double dx = to.getX() - dino.getX(), dz = to.getZ() - dino.getZ();
        return Math.sqrt(dx * dx + dz * dz);
    }

    private void go(LivingEntity to) {
        if (ticks > 300) {
            over = true;
            nextLook = dino.tickCount + 200;
            return;
        }
        double d = away(to), r = REACH * size();
        boolean hunt = patient == null;
        if (!hunt && stuck(patient) == 0) {
            over = true;
            return;
        }
        if (d < r + (hunt ? 0.8D : 0.35D)) {
            dino.getNavigation().stop();
            if (!turn(to, hunt ? 40.0F : 10.0F)) return;
            if (!hunt && d < r - 0.45D) {                                      // too near for the long snout: a few steps back
                dino.getMoveControl().strafe(-0.5F, 0.0F);
                return;
            }
            next(hunt ? Part.UNSEAT : Part.TWEEZE);
            return;
        }
        dino.setAggressive(hunt);
        double speed = hunt ? DinoSpecies.RUN_MULT : DinoSpecies.STROLL_MULT * 1.5D;
        if (d < r + 2.0D && Math.abs(to.getY() - dino.getY()) < 1.5D && !dino.horizontalCollision) dino.getMoveControl().setWantedPosition(to.getX(), dino.getY(), to.getZ(), speed);
        else if (ticks % 6 == 1) dino.getNavigation().moveTo(to, speed);
    }

    /** Where the tips of the jaws are, for a place measured on the model. */
    private Vec3 at(double left, double up, double fore) {
        double a = dino.getYRot() * Mth.DEG_TO_RAD, s = size();
        return dino.position().add((Math.cos(a) * left - Math.sin(a) * fore) * s, up * s, (Math.sin(a) * left + Math.cos(a) * fore) * s);
    }

    private Vec3 tips(int t) {
        for (int i = 1; i < TIPS.length; i++) {
            double[] p = TIPS[i - 1], q = TIPS[i];
            if (t > q[0]) continue;
            double f = Mth.clamp((t - p[0]) / (q[0] - p[0]), 0.0D, 1.0D);
            return at(Mth.lerp(f, p[1], q[1]), Mth.lerp(f, p[2], q[2]), Mth.lerp(f, p[3], q[3]));
        }
        double[] e = TIPS[TIPS.length - 1];
        return at(e[1], e[2], e[3]);
    }

    private void unseat(ServerLevel level, LivingEntity to) {
        dino.setDinoAction(DinoAnimations.ACT_UNSEAT);
        dino.getNavigation().stop();
        if (ticks < GRAB) turn(to, 25.0F);
        if (ticks == GRAB) {
            if (!to.isPassenger() || Math.abs(away(to) - REACH * size()) > 1.4D || to.getY() + to.getBbHeight() < dino.getY()) {
                dino.playSound(SoundEvents.FOX_BITE, 0.8F, 0.8F);
            } else {
                to.stopRiding();
                held = true;
                dino.playSound(SoundEvents.FOX_BITE, 1.0F, 0.7F);
                to.hurt(dino.damageSources().mobAttack(dino), 4.0F);
            }
        }
        if (held && ticks <= FLING) carry(to);
        if (held && ticks == FLING) {
            held = false;
            Vec3 way = at(1.0D, 0.0D, 0.25D).subtract(dino.position()).normalize();
            to.invulnerableTime = 0;
            to.hurt(dino.damageSources().mobAttack(dino), 5.0F);
            to.setDeltaMovement(way.x * 1.0D, 0.42D, way.z * 1.0D);
            to.hasImpulse = true;
            to.hurtMarked = true;
            level.sendParticles(ParticleTypes.CLOUD, to.getX(), to.getY() + 0.5D, to.getZ(), 6, 0.2D, 0.2D, 0.2D, 0.03D);
            dino.playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 0.9F, 0.8F);
        }
        if (ticks >= LENGTH) {
            if (mounted(to)) next(Part.GO);
            else over = true;
        }
    }

    /** Between the tips of the jaws, by the middle; it can do nothing there. */
    private void carry(LivingEntity to) {
        if (to instanceof Mob m) {
            m.getNavigation().stop();
            m.setTarget(null);
            m.setLastHurtByMob(null);
        }
        Vec3 p = tips(ticks - B);
        to.setDeltaMovement(Vec3.ZERO);
        to.fallDistance = 0.0F;
        to.setPos(p.x, Math.max(dino.getY() + 0.05D, p.y - to.getBbHeight() * 0.7D), p.z);
    }

    private void tweeze(ServerLevel level) {
        Player p = patient;
        if (p == null) return;
        dino.setDinoAction(DinoAnimations.ACT_TWEEZE);
        dino.getNavigation().stop();
        int t = (ticks - NIP) % ROUND + NIP;                                      // the loop runs on, the first round only starts later
        if (ticks < NIP) t = ticks;
        if (t < NIP || t > DROP) turn(p, 6.0F);
        boolean near = Math.abs(away(p) - REACH * size()) < 0.9D && Math.abs(p.getY() - dino.getY()) < 1.0D;
        if (t < OUT && !near || t == NIP && !facing(p)) {
            next(Part.GO);
            return;
        }
        if (t == NIP) dino.playSound(SoundEvents.CHICKEN_STEP, 0.6F, 1.4F);
        if (t == OUT) {
            if (stuck(p) == 0) {
                over = true;
                return;
            }
            held = p.getArrowCount() > 0;
            if (held) p.setArrowCount(p.getArrowCount() - 1);
            else {
                p.setStingerCount(p.getStingerCount() - 1);
                p.removeEffect(MobEffects.POISON);
            }
            p.heal(1.0F);
            pulled++;
            level.sendParticles(ParticleTypes.HEART, p.getX(), p.getY() + p.getBbHeight() + 0.4D, p.getZ(), 1, 0.1D, 0.1D, 0.1D, 0.0D); // above the head, not before the eyes
            dino.playSound(SoundEvents.CROSSBOW_LOADING_END.value(), 0.5F, 1.6F);
        }
        if (t == DROP) {
            if (held) {
                Vec3 at = at(0.55D, 1.1D, 2.5D);
                ItemEntity arrow = new ItemEntity(level, at.x, at.y, at.z, new ItemStack(Items.ARROW), 0.0D, 0.0D, 0.0D);
                arrow.setDefaultPickUpDelay();
                level.addFreshEntity(arrow);
                held = false;
            }
            if (stuck(p) == 0) over = true;
        }
    }

    private float yaw(LivingEntity to) {
        return (float) (Mth.atan2(to.getZ() - dino.getZ(), to.getX() - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
    }

    private boolean facing(LivingEntity to) {
        return Math.abs(Mth.wrapDegrees(yaw(to) - dino.getYRot())) < 12.0F;
    }

    private boolean turn(LivingEntity to, float step) {
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw(to), step));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        return facing(to);
    }
}
