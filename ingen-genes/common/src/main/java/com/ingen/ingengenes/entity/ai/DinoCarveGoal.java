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
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

/**
 * Takes a meal from a giant without killing it (Mapusaurus, NewDinos.carves). A hungry group looks for a grown giant that stands away from its herd. One of them, the
 * bait, steps in front of it, ducks, lunges and snaps at the air, so that the giant turns to it; another comes up to its flank, cuts a slab off with three pulls and
 * runs off with it. Then they change places until each one has eaten. The giant swings round at whoever bit it, and one that is too slow is struck and drops the
 * slab. It is left alone for a day after that, and it does not die of it.
 * Fact: seven to nine animals of all ages lie in one bonebed, with blade teeth that cut rather than crush, and giant sauropods lived beside them (Coria and Currie 2006).
 * That such hunters sliced meals from living giants ("flesh grazing") is an idea, and so is the bait; no fossil shows either.
 */
public class DinoCarveGoal extends Goal {
    /** A giant is at least so many times as heavy as the hunter. */
    private static final double GIANT = 2.0D;
    private static final double SEES = 40.0D, GROUP = 32.0D, HERD = 16.0D;
    private static final float HUNGRY = 40.0F, MEAL = 60.0F;
    /** One cut costs the giant this part of its full health, and it is spared when it has less than half left. */
    private static final float WOUND = 0.04F, SPARED = 0.5F;
    private static final int MOST_CUTS = 4, LONGEST = 3000, HEALS = 24000;
    /** Length of the "carve" clip in ticks, the tick the jaws close, and the one at which the slab comes off. */
    private static final int LENGTH = 64, BITES = DinoAnimations.BLEND + 12, TEARS = DinoAnimations.BLEND + 42;
    private static final int[] PULLS = {DinoAnimations.BLEND + 21, DinoAnimations.BLEND + 30};
    private static final int SWALLOWS = 50;

    /** One such meal; the group and the giant hold the same object. */
    public static final class Plan {
        private final BaseDinoEntity giant;
        private final List<BaseDinoEntity> pack = new ArrayList<>();
        private final List<BaseDinoEntity> fed = new ArrayList<>();
        private final long began;
        private BaseDinoEntity bait;
        @Nullable
        private BaseDinoEntity knife;
        /** Who bit the giant last, and when it strikes back at that one. */
        @Nullable
        private BaseDinoEntity biter;
        private long strikes;
        private int cuts;
        private boolean baited, over;

        private Plan(BaseDinoEntity giant, List<BaseDinoEntity> group) {
            this.giant = giant;
            this.pack.addAll(group);
            this.began = giant.level().getGameTime();
            this.bait = group.getFirst();
        }

        /** While it lasts nobody of the group hunts, but they defend themselves, only not against the giant. */
        public boolean refuses(BaseDinoEntity dino, LivingEntity target) {
            return !over && (target == giant || dino != giant && dino.getLastHurtByMob() != target);
        }

        private boolean runs() {
            if (over) return false;
            pack.removeIf(d -> d.carve() != this || !able(d));
            if (pack.size() < 2 || !giant.isAlive() || giant.carve() != this || giant.getHealth() < giant.getMaxHealth() * SPARED || giant.isInWater()
                    || giant.level().getGameTime() - began > LONGEST) end();
            return !over;
        }

        private void end() {
            over = true;
            if (cuts > 0) giant.setCarvedUntil(giant.level().getGameTime() + HEALS);
            if (giant.carve() == this) giant.setCarve(null);
            for (BaseDinoEntity d : pack) if (d.carve() == this) d.setCarve(null);
        }

        /** Who cuts next; the one before the giant goes last, and one that has eaten takes its place. */
        private void next() {
            knife = null;
            if (cuts >= MOST_CUTS) {
                end();
                return;
            }
            for (BaseDinoEntity d : pack) if (d != bait && !fed.contains(d) && (knife == null || d.hunger() > knife.hunger())) knife = d;
            if (knife == null && !fed.contains(bait)) {
                knife = bait;
                bait = null;
                for (BaseDinoEntity d : pack) if (d != knife && (bait == null || d.distanceToSqr(giant) < bait.distanceToSqr(giant))) bait = d;
                baited = false;
            }
            if (knife == null) end();
        }
    }

    private enum Step { WAIT, CIRCLE, CUT, RUN, EAT }

    private final BaseDinoEntity dino;
    private Step step = Step.WAIT;
    private int ticks, nextLook;
    private double side = 1.0D;
    /** Beside the giant, ready to go in. */
    private boolean lined;

    public DinoCarveGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private static boolean able(BaseDinoEntity d) {
        return d.isAlive() && d.growth() >= 0.7F && d.getTarget() == null && !d.isDinoSleeping() && d.expelledTicks() <= 0 && !d.isHeld() && !d.isPassenger() && !d.isLeashed()
                && !d.isInWater() && !d.isInLove();
    }

    private static double length(BaseDinoEntity d) {
        return d.species().lengthM() * d.getAgeScale() * d.getScale();
    }

    /** From its middle to the tips of its teeth in the moment of the bite. */
    private double reach() {
        return length(dino) * 0.41D;
    }

    /** A grown giant in good health, apart from its herd, that has not been cut today. */
    private boolean suits(BaseDinoEntity o) {
        if (o.species().clade() != DinoSpecies.Clade.SAUROPOD || !o.isAlive() || o.growth() < 0.8F || o.bodyMass() < dino.bodyMass() * GIANT || o.isPassenger() || o.isLeashed()
                || o.isInWater() || o.hasCustomName() || o.getTarget() != null || o.carve() != null || o.carvedUntil() > o.level().getGameTime() || o.getHealth() < o.getMaxHealth() * 0.7F) return false;
        for (BaseDinoEntity m : DinoSenses.mates(o, HERD)) if (m.growth() >= 0.8F) return false;
        return true;
    }

    @Override
    public boolean canUse() {
        Plan plan = dino.carve();
        if (plan != null) {
            if (plan.runs() && dino.carve() == plan) return true;
            if (dino.carve() == plan) dino.setCarve(null);
            return false;
        }
        if (!dino.gift().isEmpty()) { // the world was saved while it carried its slab
            dino.setGift(ItemStack.EMPTY);
            dino.feed(MEAL);
        }
        if (dino.hunger() < HUNGRY || dino.tickCount < nextLook || !able(dino)) return false;
        nextLook = dino.tickCount + 40 + dino.getRandom().nextInt(40);
        List<BaseDinoEntity> group = new ArrayList<>();
        group.add(dino);
        for (BaseDinoEntity m : DinoSenses.mates(dino, GROUP)) if (able(m) && m.carve() == null && group.size() < MOST_CUTS) group.add(m);
        if (group.size() < 2) return false;
        BaseDinoEntity giant = null;
        for (BaseDinoEntity o : dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(SEES, 12.0D, SEES), this::suits)) {
            if ((giant == null || dino.distanceToSqr(o) < dino.distanceToSqr(giant)) && dino.getSensing().hasLineOfSight(o)) giant = o;
        }
        if (giant == null) return false;
        group.sort((a, b) -> Double.compare(b.bodyMass(), a.bodyMass())); // the biggest one stands before the giant
        plan = new Plan(giant, group);
        giant.setCarve(plan);
        for (BaseDinoEntity m : group) {
            m.setCarve(plan);
            m.setEatingFrom(null);
        }
        plan.next();
        dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
        dino.callSound();
        return true;
    }

    @Override
    public boolean canContinueToUse() {
        Plan plan = dino.carve();
        return step == Step.RUN && !dino.gift().isEmpty() && able(dino) || step == Step.EAT && ticks < SWALLOWS && able(dino) || plan != null && plan.runs() && dino.carve() == plan;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        enter(Step.WAIT);
    }

    private void enter(Step next) {
        step = next;
        ticks = 0;
        dino.setDinoAction(DinoAnimations.ACT_NONE);
    }

    @Override
    public void stop() {
        if (step == Step.EAT && !dino.gift().isEmpty()) swallow();
        enter(Step.WAIT);
        dino.getNavigation().stop();
        if (dino.carve() != null && !able(dino)) dino.setCarve(null);
        nextLook = dino.tickCount + 100;
    }

    @Override
    public void tick() {
        ticks++;
        if (step == Step.RUN) {
            runOff();
            return;
        }
        if (step == Step.EAT) {
            eat();
            return;
        }
        Plan plan = dino.carve();
        if (plan == null) return;
        if (plan.knife != null && !plan.pack.contains(plan.knife) || !plan.pack.contains(plan.bait)) { // somebody was called away
            if (!plan.pack.contains(plan.bait)) {
                plan.bait = plan.pack.getFirst();
                plan.baited = false;
            }
            plan.next();
            if (plan.over) return;
        }
        if (dino == plan.bait) bait(plan);
        else if (dino == plan.knife) knife(plan);
        else watch(plan);
    }

    // ------------------------------------------------------------------ the one in front
    private void bait(Plan plan) {
        BaseDinoEntity giant = plan.giant;
        dino.getLookControl().setLookAt(giant, 30.0F, 30.0F);
        Vec3 out = away(giant, dino.position());
        double r = length(giant) * 0.40D + reach() + 1.5D; // just out of reach of head and forefeet
        double d = flat(dino.position(), giant.position());
        if (Math.abs(d - r) > (plan.baited ? 3.5D : 1.5D)) {
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            Vec3 to = giant.position().add(out.scale(r));
            go(to, DinoSpecies.STROLL_MULT * 1.9D);
            if (ticks > 400) plan.end(); // no way to get there
            return;
        }
        dino.getNavigation().stop();
        turn(dino, giant.position(), 7.0F);
        dino.setDinoAction(DinoAnimations.ACT_BAIT);
        plan.baited = true;
        if ((ticks + dino.getId()) % 60 == 12) dino.playSound(SoundEvents.EVOKER_FANGS_ATTACK, 0.9F, 0.7F);
        ticks = Math.min(ticks, 300);
    }

    // ------------------------------------------------------------------ the one at the flank
    private void knife(Plan plan) {
        BaseDinoEntity giant = plan.giant;
        if (step == Step.CUT) {
            cut(plan);
            return;
        }
        if (step != Step.CIRCLE) {
            enter(Step.CIRCLE);
            lined = false;
            side = across(giant, dino.position()) >= 0.0D ? 1.0D : -1.0D;
        }
        dino.getLookControl().setLookAt(giant, 30.0F, 30.0F);
        double close = giant.getBbWidth() * 0.5D + reach();
        float at = angle(giant, dino.position()), goal = (float) (side * 95.0D);
        float off = Mth.wrapDegrees(goal - at);
        double d = flat(dino.position(), giant.position());
        if (Math.abs(off) <= 30.0F) lined = true;
        else if (Math.abs(off) > 55.0F) lined = false;
        if (!plan.baited || !lined) { // round it in a wide circle, never under its tail
            float next = at + Mth.clamp(off, -35.0F, 35.0F);
            Vec3 to = giant.position().add(Vec3.directionFromRotation(0.0F, giant.getYRot() + next).scale(close + 6.0D));
            if (lined && d < close + 8.0D) {
                dino.getNavigation().stop();
                turn(dino, giant.position(), 6.0F);
            } else go(to, DinoSpecies.STROLL_MULT * 2.0D);
        } else if (Math.abs(d - close) > 0.5D) { // in
            go(giant.position().add(away(giant, dino.position()).scale(close)), DinoSpecies.STROLL_MULT * (d > close + 2.0D ? 1.8D : 1.2D));
            if (d < close) turn(dino, giant.position(), 5.0F); // steps back without turning its tail to it
        } else {
            dino.getNavigation().stop();
            if (turn(dino, giant.position(), 9.0F) < 8.0F) enter(Step.CUT);
        }
        if (step == Step.CIRCLE && ticks > 700) { // not today
            plan.fed.add(dino);
            enter(Step.WAIT);
            plan.next();
        }
    }

    private void cut(Plan plan) {
        BaseDinoEntity giant = plan.giant;
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_CARVE);
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        if (!(dino.level() instanceof ServerLevel level)) return;
        Vec3 m = dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(reach())).add(0.0D, dino.getBbHeight() * 0.62D, 0.0D);
        boolean there = flat(dino.position(), giant.position()) < giant.getBbWidth() * 0.5D + reach() + 2.0D;
        if (ticks == BITES && there) {
            dino.playSound(SoundEvents.EVOKER_FANGS_ATTACK, 1.3F, 0.55F);
            shreds(level, m, 8);
        }
        for (int p : PULLS) if (ticks == p && there) {
            dino.playSound(SoundEvents.SLIME_BLOCK_BREAK, 1.0F, 0.5F);
            shreds(level, m, 5);
        }
        if (ticks == TEARS) {
            if (there) {
                dino.playSound(SoundEvents.TURTLE_EGG_BREAK, 1.4F, 0.4F);
                shreds(level, m, 16);
                giant.hurt(giant.damageSources().generic(), giant.getMaxHealth() * WOUND);
                dino.setGift(new ItemStack(Items.BEEF));
                for (int i = 0; i < 2; i++) { // what falls down is for the young, or for a brave player
                    Vec3 v = Vec3.directionFromRotation(0.0F, dino.getYRot() + 180.0F + (i == 0 ? 70.0F : -70.0F)).scale(0.16D);
                    ItemEntity e = new ItemEntity(level, m.x, m.y, m.z, new ItemStack(Items.BEEF), v.x, 0.15D, v.z);
                    e.setPickUpDelay(20);
                    level.addFreshEntity(e);
                }
                plan.cuts++;
                plan.biter = dino;
                plan.strikes = level.getGameTime() + 22 + dino.getRandom().nextInt(22);
            }
            plan.fed.add(dino);
        }
        if (ticks < LENGTH + DinoAnimations.BLEND) return;
        boolean got = !dino.gift().isEmpty();
        enter(got ? Step.RUN : Step.WAIT);
        plan.next();
    }

    private void runOff() {
        if (dino.gift().isEmpty()) { // struck: the slab is gone
            enter(Step.WAIT);
            return;
        }
        if (ticks == 1) from = dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(reach()));
        if (ticks > 160 || flat(dino.position(), from) > 20.0D) {
            dino.getNavigation().stop();
            enter(Step.EAT);
            return;
        }
        if (ticks % 10 != 1 && !dino.getNavigation().isDone()) return;
        Vec3 way = dino.position().subtract(from).multiply(1.0D, 0.0D, 1.0D).normalize();
        Vec3 to = dino.position().add(way.scale(9.0D));
        if (!dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.RUN_MULT * 0.8D)) {
            Vec3 other = net.minecraft.world.entity.ai.util.DefaultRandomPos.getPosAway(dino, 14, 5, from);
            if (other != null) dino.getNavigation().moveTo(other.x, other.y, other.z, DinoSpecies.RUN_MULT * 0.8D);
        }
    }

    private Vec3 from = Vec3.ZERO;

    private void eat() {
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_EAT);
        if (ticks % 12 == 0) {
            dino.playEatSound();
            if (dino.level() instanceof ServerLevel level) shreds(level, dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(reach() * 0.8D)).add(0.0D, 0.4D, 0.0D), 4);
        }
        if (ticks < SWALLOWS - 2) return;
        swallow();
        enter(Step.WAIT);
    }

    private void swallow() {
        dino.setGift(ItemStack.EMPTY);
        dino.feed(MEAL);
    }

    /** The others stand in a wide ring and look on. */
    private void watch(Plan plan) {
        BaseDinoEntity giant = plan.giant;
        dino.getLookControl().setLookAt(giant, 30.0F, 30.0F);
        double r = length(giant) * 0.4D + reach() + 6.0D, d = flat(dino.position(), giant.position());
        if (Math.abs(d - r) > 4.0D) {
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            Vec3 to = giant.position().add(away(giant, dino.position()).scale(r));
            go(to, DinoSpecies.STROLL_MULT * 1.6D);
        } else {
            dino.getNavigation().stop();
            turn(dino, giant.position(), 4.0F);
            dino.setDinoAction(DinoAnimations.ACT_ALERT);
        }
    }

    // ------------------------------------------------------------------ where things are
    /** The path finder stops a body length short of a point, so the last steps go straight. */
    private void go(Vec3 to, double speed) {
        if (flat(dino.position(), to) < 5.0D) {
            dino.getNavigation().stop();
            dino.getMoveControl().setWantedPosition(to.x, to.y, to.z, speed);
        } else if (ticks % 8 == 1 || dino.getNavigation().isDone()) dino.getNavigation().moveTo(to.x, to.y, to.z, speed);
    }

    private static double flat(Vec3 a, Vec3 b) {
        return a.subtract(b).horizontalDistance();
    }

    private static Vec3 away(BaseDinoEntity giant, Vec3 p) {
        Vec3 v = p.subtract(giant.position()).multiply(1.0D, 0.0D, 1.0D);
        return v.lengthSqr() < 0.01D ? giant.getForward() : v.normalize();
    }

    /** Where somebody stands seen from the giant: 0 = straight ahead, 90 = on its right side, -90 = left. */
    private static float angle(BaseDinoEntity giant, Vec3 p) {
        Vec3 v = p.subtract(giant.position());
        return Mth.wrapDegrees((float) (Mth.atan2(v.z, v.x) * Mth.RAD_TO_DEG) - 90.0F - giant.getYRot());
    }

    private static double across(BaseDinoEntity giant, Vec3 p) {
        return angle(giant, p);
    }

    /** Turns the whole animal and says how far it still has to go. */
    private static float turn(BaseDinoEntity d, Vec3 to, float step) {
        float yaw = (float) (Mth.atan2(to.z - d.getZ(), to.x - d.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        d.setYRot(Mth.approachDegrees(d.getYRot(), yaw, step));
        d.yBodyRot = d.getYRot();
        d.yHeadRot = d.getYRot();
        return Math.abs(Mth.wrapDegrees(yaw - d.getYRot()));
    }

    private static void shreds(ServerLevel level, Vec3 at, int n) {
        level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.BEEF)), at.x, at.y, at.z, n, 0.25D, 0.2D, 0.25D, 0.08D);
    }

    // ------------------------------------------------------------------ the giant
    /** The giant keeps its head to the bait, and turns on whoever has just bitten it. */
    public static class Bay extends Goal {
        private static final float TURNS = 2.2F;
        private final BaseDinoEntity dino;

        public Bay(BaseDinoEntity dino) {
            this.dino = dino;
            this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
        }

        @Override
        public boolean canUse() {
            Plan plan = dino.carve();
            if (plan != null && (plan.giant != dino || plan.over || !plan.runs())) {
                dino.setCarve(null);
                return false;
            }
            return plan != null && plan.baited;
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        @Override
        public void start() {
            dino.setDinoSleeping(false);
            dino.setEatingFrom(null);
            dino.getNavigation().stop();
        }

        @Override
        public void tick() {
            Plan plan = dino.carve();
            if (plan == null) return;
            dino.getNavigation().stop();
            long now = dino.level().getGameTime();
            BaseDinoEntity biter = plan.biter;
            if (biter != null && now > plan.strikes + 12) plan.biter = biter = null;
            if (biter == null) {
                if (turn(dino, plan.bait.position(), TURNS) < 25.0F) dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
                else dino.setDinoAction(DinoAnimations.ACT_NONE);
                return;
            }
            if (dino.dinoAction() == DinoAnimations.ACT_DISPLAY) { // it felt that
                dino.setDinoAction(DinoAnimations.ACT_NONE);
                dino.callSound();
            }
            turn(dino, biter.position(), TURNS);
            int lands = NewDinos.get(dino.speciesId()) == null ? 6 : NewDinos.get(dino.speciesId()).strikeTick;
            if (now == plan.strikes - lands) dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
            if (now != plan.strikes || flat(biter.position(), dino.position()) > dino.getBbWidth() * 0.5D + length(biter) * 0.41D + 3.0D) return;
            biter.hurt(dino.damageSources().mobAttack(dino), (float) dino.getAttributeValue(Attributes.ATTACK_DAMAGE) * 0.5F);
            biter.knockback(1.4D, dino.getX() - biter.getX(), dino.getZ() - biter.getZ());
        }

        @Override
        public void stop() {
            if (dino.dinoAction() == DinoAnimations.ACT_DISPLAY) dino.setDinoAction(DinoAnimations.ACT_NONE);
        }
    }
}
