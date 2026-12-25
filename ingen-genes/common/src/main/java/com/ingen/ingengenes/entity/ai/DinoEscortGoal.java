package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Company of the giants (Miragaia). It keeps close to a long-necked giant, stretches its own long neck for the leaves
 * that rain down while the giant feeds, and in return it puts itself, tail first, between a hunter and the young of the
 * giant. Hunters count it as one of the herd (DinoSenses). When a hunter bites the Miragaia, the giants step in.
 * Fact: Miragaia and the giant Lusotitan lived in the same place at the same time (Lourinha). That they walked together
 * is a guess, after the mixed herds of zebras, wildebeest and giraffes.
 * Two goals share this class: the guard comes before sleep, the walk and the meal before ordinary feeding. The blow
 * itself is the one of DinoSweepGoal, which takes over as soon as this goal gives it a target.
 */
public class DinoEscortGoal extends Goal {
    /** How many times its own weight a grown animal has to have to be good company. */
    private static final double GIANT = 2.5D;
    private static final double SEARCH = 40.0D;
    private static final double LOSE = 56.0D;
    private static final double WATCH = 28.0D;
    private static final int MOUTHFUL = 46;

    private final BaseDinoEntity dino;
    private final boolean guard;
    @Nullable
    private BaseDinoEntity foe;
    @Nullable
    private BaseDinoEntity charge;
    private int ticks;
    private int calm;
    private boolean under;
    @Nullable
    private BlockState leaves;

    public DinoEscortGoal(BaseDinoEntity dino, boolean guard) {
        this.dino = dino;
        this.guard = guard;
        this.setFlags(guard ? EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP) : EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean free() {
        return dino.growth() >= 0.5F && !dino.isDinoSleeping() && dino.getTarget() == null && !dino.isInWater() && !dino.isPassenger() && !dino.isLeashed();
    }

    /** The giant it keeps to; looks for another one when that is gone. */
    @Nullable
    private BaseDinoEntity ward() {
        BaseDinoEntity w = dino.ward();
        if (w != null && w.isAlive() && w.level() == dino.level() && w.distanceToSqr(dino) < LOSE * LOSE) return w;
        BaseDinoEntity best = null;
        for (BaseDinoEntity o : dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(SEARCH, 12.0D, SEARCH),
                o -> o.isAlive() && o.growth() >= 0.8F && o.temperament().diet() == DinoTemperament.Diet.HERBIVORE && o.bodyMass() >= dino.bodyMass() * GIANT)) {
            if (best == null || o.distanceToSqr(dino) < best.distanceToSqr(dino)) best = o;
        }
        dino.setWard(best);
        return best;
    }

    private static double gap(BaseDinoEntity a, LivingEntity b) {
        double dx = a.getX() - b.getX(), dz = a.getZ() - b.getZ();
        return Math.sqrt(dx * dx + dz * dz) - (a.getBbWidth() + b.getBbWidth()) * 0.5D;
    }

    // ------------------------------------------------------------------ the hunter

    /** A hunter that goes for the giants or their young, or stands too close to a young one. */
    private boolean spot(BaseDinoEntity w) {
        foe = null;
        charge = null;
        double best = Double.MAX_VALUE;
        for (BaseDinoEntity o : w.level().getEntitiesOfClass(BaseDinoEntity.class, w.getBoundingBox().inflate(WATCH, 10.0D, WATCH),
                o -> o.isAlive() && !o.isDinoSleeping() && o.growth() >= 0.35F && o.expelledTicks() <= 0
                        && o.temperament().hunts() && o.temperament().hunt() != DinoTemperament.Hunt.FISHER)) {
            BaseDinoEntity c = null;
            if (o.getTarget() instanceof BaseDinoEntity t && t.isAlive() && (t.getType() == w.getType() || t.getType() == dino.getType())) {
                c = t == dino ? w : t;
            } else {
                for (BaseDinoEntity y : DinoSenses.mates(w, 20.0D)) {
                    if (y.growth() < 0.5F && y.distanceToSqr(o) < 144.0D && DinoSenses.couldTake(o, y)) c = y;
                }
            }
            if (c == null) continue;
            double d = o.distanceToSqr(dino);
            if (d < best) {
                best = d;
                foe = o;
                charge = c;
            }
        }
        return foe != null;
    }

    private void keepGuard(BaseDinoEntity w) {
        if (foe == null || charge == null || !foe.isAlive() || !charge.isAlive() || foe.expelledTicks() > 0) return;
        double near = gap(dino, foe);
        if (near < 5.0D) { // close enough for the tail: DinoSweepGoal does the rest
            dino.setTarget(foe);
            return;
        }
        Vec3 way = foe.position().subtract(charge.position()).multiply(1.0D, 0.0D, 1.0D);
        way = way.lengthSqr() < 0.01D ? Vec3.directionFromRotation(0.0F, charge.getYRot()) : way.normalize();
        Vec3 to = charge.position().add(way.scale(Math.min(charge.getBbWidth() * 0.5D + dino.getBbWidth() * 0.5D + 2.5D, charge.distanceTo(foe) * 0.6D)));
        double off = to.subtract(dino.position()).horizontalDistance();
        if (off > (dino.dinoAction() == DinoAnimations.ACT_DISPLAY ? 4.5D : 2.0D) && dino.getNavigation().isDone() || off > 4.5D && ticks % 8 == 0) {
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.setAggressive(true); // the running clip
            if (!dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.RUN_MULT)) dino.getMoveControl().setWantedPosition(to.x, to.y, to.z, DinoSpecies.RUN_MULT);
        } else if (off <= 2.0D || dino.getNavigation().isDone()) {
            dino.getNavigation().stop();
            dino.setAggressive(false);
            DinoSweepGoal.turnBack(dino, foe.position(), 5.0F);
            dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
        }
    }

    /** Bitten while it stands guard: the giants it walks with turn on the hunter. */
    public static void calledBy(BaseDinoEntity bitten, @Nullable Entity by) {
        BaseDinoEntity w = bitten.ward();
        if (w == null || !w.isAlive() || w.level() != bitten.level() || w.distanceToSqr(bitten) > 576.0D || !(by instanceof BaseDinoEntity hunter) || !hunter.temperament().hunts()) return;
        help(w, hunter);
        for (BaseDinoEntity m : DinoSenses.mates(w, 16.0D)) help(m, hunter);
    }

    private static void help(BaseDinoEntity giant, BaseDinoEntity hunter) {
        if (giant.getTarget() == null && giant.growth() >= 0.8F && !giant.isDinoSleeping() && giant.temperament().defense() != DinoTemperament.Defense.FLEE) giant.setTarget(hunter);
    }

    // ------------------------------------------------------------------ the walk and the meal

    private boolean raining(BaseDinoEntity w) {
        return w.dinoAction() == DinoAnimations.ACT_CRANE && dino.hunger() >= 12.0F;
    }

    private boolean wants(BaseDinoEntity w) {
        double far = gap(dino, w);
        return raining(w) && far < 24.0D || far > 9.0D + dino.getId() % 4;
    }

    private void walk(BaseDinoEntity w) {
        boolean rain = raining(w);
        Vec3 ahead = Vec3.directionFromRotation(0.0F, w.yBodyRot), side = new Vec3(-ahead.z, 0.0D, ahead.x).scale(dino.getId() % 2 == 0 ? 1.0D : -1.0D);
        double row = dino.getId() / 2 % 3;
        Vec3 to = rain ? w.position().add(ahead.scale(w.getBbWidth() * 0.9D + row * 2.5D)).add(side.scale(w.getBbWidth() * 0.5D + dino.getBbWidth() * 0.5D + 1.2D))
                : w.position().add(ahead.scale(-row * 3.0D)).add(side.scale(w.getBbWidth() * 0.5D + dino.getBbWidth() + 3.0D));
        double off = to.subtract(dino.position()).horizontalDistance();
        if (under && (!rain || off > 5.0D)) {
            under = false;
            if (dino.dinoAction() == DinoAnimations.ACT_REACH) dino.setDinoAction(DinoAnimations.ACT_NONE);
        }
        if (rain && (under || off < 3.2D || dino.getNavigation().isDone() && off < 4.0D && ticks > 20)) {
            if (!under) {
                under = true;
                ticks = 1;
                leaves = overhead(w);
            }
            meal();
            return;
        }
        dino.getLookControl().setLookAt(w, 20.0F, 20.0F);
        if (ticks % 15 == 1 || dino.getNavigation().isDone()) {
            double speed = off > 22.0D ? DinoSpecies.RUN_MULT * 0.8D : DinoSpecies.STROLL_MULT * 1.5D;
            if (!dino.getNavigation().moveTo(to.x, to.y, to.z, speed) && off > 1.5D) dino.getMoveControl().setWantedPosition(to.x, to.y, to.z, speed);
        }
    }

    /** What kind of leaves the giant is picking. */
    private BlockState overhead(BaseDinoEntity w) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        Vec3 ahead = Vec3.directionFromRotation(0.0F, w.yBodyRot);
        for (int d = 2; d <= 14; d += 2) {
            for (int y = 2; y <= 18; y += 2) {
                for (int s = -4; s <= 4; s += 2) {
                    p.set(w.getX() + ahead.x * d - ahead.z * s, w.getY() + y, w.getZ() + ahead.z * d + ahead.x * s);
                    BlockState b = w.level().getBlockState(p);
                    if (b.is(BlockTags.LEAVES)) return b;
                }
            }
        }
        return Blocks.OAK_LEAVES.defaultBlockState();
    }

    private void meal() {
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_REACH);
        dino.yHeadRot = dino.yBodyRot;
        if (!(dino.level() instanceof ServerLevel server)) return;
        Vec3 mouth = dino.position().add(Vec3.directionFromRotation(0.0F, dino.yBodyRot).scale(dino.getBbWidth() * 1.7D)).add(0.0D, dino.getBbHeight() * 1.5D, 0.0D);
        if (leaves != null && ticks % 3 == 0) server.sendParticles(new BlockParticleOption(ParticleTypes.FALLING_DUST, leaves), mouth.x, mouth.y + 1.5D, mouth.z, 1, 0.9D, 0.6D, 0.9D, 0.0D);
        if (ticks % MOUTHFUL != 0) return;
        dino.playEatSound();
        dino.feed(8.0F);
        for (ItemEntity i : server.getEntitiesOfClass(ItemEntity.class, dino.getBoundingBox().inflate(4.0D, 1.0D, 4.0D), i -> i.isAlive() && (i.getItem().is(ItemTags.LEAVES) || i.getItem().is(ItemTags.SAPLINGS)))) {
            i.getItem().shrink(1); // what fell to the ground is gone as well
            if (i.getItem().isEmpty()) i.discard();
            break;
        }
    }

    // ------------------------------------------------------------------ goal

    @Override
    public boolean canUse() {
        if (!free() || dino.getRandom().nextInt(reducedTickDelay(guard ? 6 : 20)) != 0) return false;
        BaseDinoEntity w = ward();
        if (w == null) return false;
        if (guard) return spot(w);
        return dino.thirst() < 70.0F && !w.isDinoSleeping() && wants(w);
    }

    @Override
    public boolean canContinueToUse() {
        BaseDinoEntity w = dino.ward();
        if (!free() || w == null || !w.isAlive() || w.distanceToSqr(dino) > LOSE * LOSE) return false;
        if (guard) return calm < 60;
        return dino.thirst() < 80.0F && ticks < 1200 && (raining(w) || gap(dino, w) > 5.0D);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        ticks = 0;
        calm = 0;
        under = false;
        dino.setEatingFrom(null);
        if (guard) {
            dino.getNavigation().stop();
            dino.callSound();
        }
    }

    @Override
    public void tick() {
        BaseDinoEntity w = dino.ward();
        if (w == null) return;
        ticks++;
        if (!guard) {
            walk(w);
            return;
        }
        if (ticks % 10 == 0) calm = spot(w) ? 0 : calm + 10;
        if (foe != null) keepGuard(w);
    }

    @Override
    public void stop() {
        int a = dino.dinoAction();
        if (a == DinoAnimations.ACT_REACH || guard && a == DinoAnimations.ACT_DISPLAY) dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (guard) dino.setAggressive(false);
        dino.getNavigation().stop();
        foe = null;
        charge = null;
        under = false;
    }
}
