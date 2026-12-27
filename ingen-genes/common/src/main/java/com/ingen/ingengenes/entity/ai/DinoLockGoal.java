package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Horns that catch (Kosmoceratops, Nasutoceratops, NewDinos.locks; stands in for DinoDisputeGoal). Two grown ones of the same sex show each other the fringe,
 * put their heads together and wrestle: they shove and turn round each other until the weaker one is driven back, lets go and leaves. Nobody is
 * hurt. A hunter of up to two and a half times its weight that comes at it from the front is caught by the head in the same way: it cannot bite
 * or leave for some seconds, is pushed back and thrown off, and the herd has time to come or to get away. From the side or from behind it is
 * as easy to bite as any other. The horns were signals for rivals and mates to those who described the animal; how it wrestled is a guess.
 */
public class DinoLockGoal extends Goal {
    private static final double HOLDS = 2.5D;
    private static final int SHOW = 64; // one round of the "display" clip
    private static final int ROUND = 48; // one round of the "lock" clip
    private static final int CAUGHT = 76;
    private static final int PAUSE = 160;

    private enum Mode { LEAD, FOLLOW, CATCH, LEAVE }

    private final BaseDinoEntity dino;
    private Mode mode = Mode.LEAD;
    @Nullable
    private LivingEntity other;
    private int ticks;
    private int shown;
    private int locked;
    private int lasts;
    private boolean done;
    /** True when this one gives way in the end. */
    private boolean yields;
    private Vec3 middle = Vec3.ZERO;
    private float axis;
    private float turn;
    private int restUntil;

    public DinoLockGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private static boolean able(BaseDinoEntity d) {
        return d.growth() >= 0.8F && !d.isDinoSleeping() && !d.isInWater() && !d.isPassenger() && !d.isHeld() && !d.isLeashed();
    }

    private static boolean idle(BaseDinoEntity d) {
        return able(d) && d.growth() >= 1.0F && d.hurtTime == 0 && d.getTarget() == null && d.alarmTicks() <= 0 && d.expelledTicks() <= 0 && d.hunger() < 70.0F
                && !d.isInLove() && d.disputeCooldown() <= 0 && d.socialPartner() == null;
    }

    private static double reach(LivingEntity e) {
        return e instanceof BaseDinoEntity d && NewDinos.locks(d.speciesId()) ? NewDinos.lockReach(d.speciesId()) * d.getAgeScale() * d.getScale() : e.getBbWidth() * 1.35D;
    }

    /** A hunter in front of the horns, close enough to be caught. */
    private boolean catches(@Nullable LivingEntity e) {
        if (!(e instanceof BaseDinoEntity o) || !o.isAlive() || !o.temperament().hunts() || o.isHeld() || o.isPassenger() || o.isInWater() || o.expelledTicks() > 0) return false;
        double r = reach(dino) + reach(o) + 0.8D;
        return DinoClampGoal.mass(o) <= dino.bodyMass() * HOLDS && flat(o).lengthSqr() < r * r && Math.abs(o.getY() - dino.getY()) < 1.5D && dino.inFront(o.position(), 50.0F);
    }

    private Vec3 flat(LivingEntity e) {
        return e.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
    }

    @Override
    public boolean canUse() {
        if (dino.socialKind() == BaseDinoEntity.SOCIAL_DISPUTE && dino.socialPartner() != null) {
            mode = Mode.FOLLOW;
            other = dino.socialPartner();
            return true;
        }
        if (dino.expelledTicks() > 0 && dino.expelledFrom() != null && able(dino)) { // it lost
            mode = Mode.LEAVE;
            other = null;
            return true;
        }
        if (!able(dino) || !dino.onGround()) return false;
        if (dino.tickCount >= restUntil && catches(dino.getTarget())) {
            mode = Mode.CATCH;
            other = dino.getTarget();
            return true;
        }
        if (!idle(dino) || dino.getRandom().nextInt(reducedTickDelay(900)) != 0) return false;
        for (BaseDinoEntity o : DinoSenses.mates(dino, 16.0D)) {
            if (idle(o) && o.isMale() == dino.isMale() && dino.getSensing().hasLineOfSight(o)) {
                dino.setSocial(o, BaseDinoEntity.SOCIAL_DISPUTE, true);
                o.setSocial(dino, BaseDinoEntity.SOCIAL_DISPUTE, false);
                other = o;
                mode = Mode.LEAD;
                return true;
            }
        }
        return false;
    }

    @Override
    public boolean isInterruptable() {
        return locked == 0;
    }

    @Override
    public void start() {
        ticks = 0;
        shown = 0;
        locked = 0;
        done = false;
        dino.setEatingFrom(null);
        dino.setAggressive(false);
        dino.getNavigation().stop();
        if (mode == Mode.LEAD) {
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            dino.callSound();
        }
    }

    @Override
    public boolean canContinueToUse() {
        if (mode == Mode.LEAVE) return dino.expelledTicks() > 0 && able(dino);
        if (done || other == null || !other.isAlive() || other.isRemoved() || !able(dino) || ticks > 800) return false;
        if (mode == Mode.CATCH) return true;
        return other instanceof BaseDinoEntity o && able(o) && dino.getTarget() == null && dino.hurtTime == 0 && dino.socialPartner() == o && o.socialPartner() == dino;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (mode == Mode.LEAVE) {
            if (ticks++ % 30 == 0 || dino.getNavigation().isDone()) dino.retreatFrom(dino.expelledFrom());
            return;
        }
        if (other == null) return;
        ticks++;
        if (mode == Mode.FOLLOW) { // the leader runs the timing and moves both
            if (dino.dinoAction() == DinoAnimations.ACT_LOCKB) return;
            dino.getNavigation().stop();
            face(dino, other, 8.0F);
            return;
        }
        if (mode == Mode.CATCH) {
            if (locked == 0) engage(CAUGHT);
            wrestle();
            return;
        }
        BaseDinoEntity rival = (BaseDinoEntity) other;
        double gap = Math.sqrt(flat(rival).lengthSqr()), touch = reach(dino) + reach(rival);
        if (locked > 0) {
            wrestle();
            return;
        }
        if (shown == 0 && gap > touch + 1.8D) {
            dino.getLookControl().setLookAt(rival, 30.0F, 30.0F);
            if (ticks % 10 == 1) dino.getNavigation().moveTo(rival, DinoSpecies.STROLL_MULT * 1.2D);
            return;
        }
        face(dino, rival, 8.0F);
        if (shown < SHOW) { // first the fringe, then the horns
            dino.getNavigation().stop();
            dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
            rival.setDinoAction(DinoAnimations.ACT_DISPLAY);
            if (++shown == SHOW / 3) rival.callSound();
            if (gap < touch + 0.6D) shove(dino, flat(rival).normalize().scale(-0.05D)); // room to show it
            return;
        }
        int more = dino.trims().count() - rival.trims().count();
        if (Math.abs(more) >= DinoTrims.OUTDONE) { // the plants on the horns say it all
            yields = more < 0;
            decide(rival);
            done = true;
            return;
        }
        if (dino.inFront(rival.position(), 12.0F) && rival.inFront(dino.position(), 12.0F)) {
            yields = strength(dino) < strength(rival);
            engage(ROUND * (3 + dino.getRandom().nextInt(3)));
        }
    }

    /** What decides: weight, health and standing, and some luck. */
    private static double strength(BaseDinoEntity d) {
        return d.dominance() * d.trims().pomp() * (0.85D + 0.3D * d.getRandom().nextDouble());
    }

    private void engage(int time) {
        locked = 1;
        lasts = time;
        Vec3 to = flat(other);
        double share = reach(dino) / (reach(dino) + reach(other));
        middle = dino.position().add(to.scale(share));
        axis = (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG);
        turn = dino.getRandom().nextBoolean() ? 0.55F : -0.55F;
        dino.playSound(SoundEvents.GOAT_RAM_IMPACT, 1.2F, 0.6F + dino.getRandom().nextFloat() * 0.2F);
        if (mode == Mode.CATCH) strike(0.3F);
    }

    /** Moves both along one line that turns and wanders, so that the horns stay in each other. */
    private void wrestle() {
        boolean catching = mode == Mode.CATCH;
        dino.setDinoAction(DinoAnimations.ACT_LOCK);
        dino.getNavigation().stop();
        if (other instanceof BaseDinoEntity o) {
            o.getNavigation().stop();
            if (catching) {
                o.awe(6);
                if (o.dinoAction() != DinoAnimations.ACT_ALERT) o.setDinoAction(DinoAnimations.ACT_ALERT);
            } else {
                o.setDinoAction(DinoAnimations.ACT_LOCKB);
            }
        }
        double a = axis * Mth.DEG_TO_RAD;
        Vec3 line = new Vec3(Math.cos(a), 0.0D, Math.sin(a));
        boolean last = locked > lasts - ROUND;
        double drift = catching ? 0.07D * Math.min(1.3D, dino.bodyMass() / DinoClampGoal.mass(other)) : last ? (yields ? -0.07D : 0.07D) : 0.045D * Mth.sin(locked * Mth.TWO_PI / 67.0F);
        Vec3 next = middle.add(line.scale(drift));
        if (firm(next.add(line.scale(drift > 0 ? reach(other) : -reach(dino))))) middle = next; // nobody is driven over an edge or into a wall
        axis += last ? turn * 0.3F : turn;
        a = axis * Mth.DEG_TO_RAD;
        line = new Vec3(Math.cos(a), 0.0D, Math.sin(a));
        follow(dino, middle.subtract(line.scale(reach(dino))), axis - 90.0F);
        follow(other, middle.add(line.scale(reach(other))), axis + 90.0F);
        if (locked % 24 == 12) {
            dino.playSound(SoundEvents.BONE_BLOCK_HIT, 1.1F, 0.6F + dino.getRandom().nextFloat() * 0.25F);
            dust(dino);
            dust(other);
        }
        if (catching && locked % 24 == 20) strike(0.2F);
        if (++locked < lasts) return;
        if (catching) throwOff(line);
        else decide((BaseDinoEntity) other);
        done = true;
    }

    private static void follow(LivingEntity e, Vec3 to, float yaw) {
        Vec3 v = to.subtract(e.position()).multiply(1.0D, 0.0D, 1.0D).scale(0.35D);
        if (v.lengthSqr() > 0.09D) v = v.normalize().scale(0.3D);
        e.setDeltaMovement(v.x, Math.min(0.0D, e.getDeltaMovement().y), v.z);
        e.hurtMarked = true;
        e.setYRot(Mth.approachDegrees(e.getYRot(), yaw, 8.0F));
        e.yBodyRot = e.getYRot();
        e.yHeadRot = e.getYRot();
        e.setXRot(0.0F);
    }

    private boolean firm(Vec3 at) {
        BlockPos feet = BlockPos.containing(at.x, dino.getY() + 0.1D, at.z);
        if (!dino.level().getBlockState(feet.above()).getCollisionShape(dino.level(), feet.above()).isEmpty()) return false;
        for (int i = 0; i < 3; i++) {
            BlockState s = dino.level().getBlockState(feet.below(i));
            if (!s.getFluidState().isEmpty()) return false;
            if (!s.getCollisionShape(dino.level(), feet.below(i)).isEmpty()) return true;
        }
        return false;
    }

    private static void face(BaseDinoEntity d, LivingEntity e, float step) {
        Vec3 to = e.position().subtract(d.position());
        d.setYRot(Mth.approachDegrees(d.getYRot(), (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F, step));
        d.yBodyRot = d.getYRot();
        d.yHeadRot = d.getYRot();
        d.setXRot(0.0F);
    }

    private static void shove(LivingEntity e, Vec3 v) {
        e.push(v.x, v.y, v.z);
        e.hurtMarked = true;
    }

    private void dust(LivingEntity e) {
        BlockState ground = e.level().getBlockState(e.blockPosition().below());
        if (e.level() instanceof ServerLevel server && !ground.isAir()) {
            server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), e.getX(), e.getY() + 0.1D, e.getZ(), 14, e.getBbWidth() * 0.5D, 0.05D, e.getBbWidth() * 0.5D, 0.05D);
        }
    }

    private void strike(float share) {
        other.hurt(dino.damageSources().mobAttack(dino), (float) dino.getAttributeValue(Attributes.ATTACK_DAMAGE) * share);
    }

    /** The end of a hunter's visit: a toss of the horns. */
    private void throwOff(Vec3 line) {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        strike(0.8F);
        double f = Mth.clamp(dino.bodyMass() / DinoClampGoal.mass(other), 0.4D, 1.6D);
        other.setDeltaMovement(line.x * 0.8D * f, 0.32D, line.z * 0.8D * f);
        other.hurtMarked = true;
        dino.playSound(SoundEvents.GOAT_RAM_IMPACT, 1.4F, 0.5F);
        if (!(other instanceof BaseDinoEntity o) || !o.isAlive()) return;
        o.setDinoAction(DinoAnimations.ACT_NONE);
        if (!o.starving() && dino.getRandom().nextFloat() < 0.6F) { // had enough
            o.setTarget(null);
            o.expel(dino.position(), 200);
            o.setHuntCooldown(1200);
            if (dino.getTarget() == o) dino.setTarget(null);
        }
    }

    private void decide(BaseDinoEntity rival) {
        BaseDinoEntity loser = yields ? dino : rival, winner = yields ? rival : dino;
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        rival.setDinoAction(DinoAnimations.ACT_NONE);
        winner.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
        winner.callSound();
        winner.contestResult(true);
        loser.contestResult(false);
        loser.expel(winner.position(), 160);
        dino.setDisputeCooldown(6000);
        rival.setDisputeCooldown(6000);
    }

    @Override
    public void stop() {
        if (mode == Mode.CATCH) restUntil = dino.tickCount + PAUSE;
        else {
            BaseDinoEntity o = dino.socialPartner();
            if (o != null && o.socialPartner() == dino) o.clearSocial();
            dino.clearSocial();
        }
        int act = dino.dinoAction();
        if (act == DinoAnimations.ACT_DISPLAY || act == DinoAnimations.ACT_LOCK || act == DinoAnimations.ACT_LOCKB) dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (mode == Mode.CATCH && other instanceof BaseDinoEntity o && o.dinoAction() == DinoAnimations.ACT_ALERT) o.setDinoAction(DinoAnimations.ACT_NONE);
        locked = 0;
        other = null;
    }
}
