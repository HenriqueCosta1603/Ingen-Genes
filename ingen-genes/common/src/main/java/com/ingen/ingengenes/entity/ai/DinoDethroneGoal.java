package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.FlyingMob;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.NeutralMob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.monster.PatrollingMonster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;

/**
 * The duel of the crowned one (Regaliceratops, NewDinos.jousts). When a gang of monsters comes near, it calls out their leader: crown upright, a scrape of the foot, a bellow.
 * The others stand back in a ring and only watch, as long as nobody strikes them. It meets the leader with the horn of its nose; if he falls, the rest lose heart and run,
 * if it is hurt too badly it gives up and walks off, he lets it go and they are free again. To whoever wears a golden helmet it bows, and near such a king it calls out even a single monster.
 * Fact: a crown of broad plates and a tall horn on the nose, which its line came to on its own, long after the other branch of the horned dinosaurs had both; such things are held to be
 * for show and for quarrels among their own kind (Brown and Henderson 2015). Guess: all the rest.
 */
public class DinoDethroneGoal extends Goal {
    private static final int B = DinoAnimations.BLEND;
    /** Ticks of the clip challenge: the scrapes, the bellow, the end; of the clip joust: the thrust, the end; of the bow. */
    private static final int SCRAPE = B + 23, SCRAPE2 = B + 28, BELLOW = B + 36, CALLED = B + 52, HIT = B + 8, THRUST = B + 24, BOW = B + 60, SHOW = 64;
    /** Blocks: where it notices a gang, how near it goes to call, how far the others stand back, where a king is noticed and bowed to; how far the horn of a grown one reaches. */
    private static final double SEE = 16.0D, CALL = 9.0D, RING = 5.5D, KING = 24.0D, COURT = 9.0D, REACH = 2.75D;
    private static final int GANG = 3, LONGEST = 900, FEAR = 200, REVERENCE = 1200;
    private static final float DAMAGE = 11.0F;

    private enum Part { GO, CHALLENGE, FIGHT, JOUST, TRIUMPH, RETREAT, HOMAGE }

    private final BaseDinoEntity dino;
    /** The others: the time of the last blow they took when the duel began, by which one that is struck is known. */
    private final Map<Mob, Integer> crowd = new HashMap<>();
    private final Map<Mob, Integer> afraid = new HashMap<>();
    private Part part = Part.GO;
    @Nullable
    private Mob leader;
    @Nullable
    private Player king;
    private int ticks, duel, nextLook, nextBow;
    private boolean over, quitted;

    public DinoDethroneGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    // ------------------------------------------------------------------ when
    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.9F && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isLeashed() && dino.expelledTicks() <= 0;
    }

    private boolean strong(float least) {
        return dino.getHealth() > dino.getMaxHealth() * least;
    }

    /** Whoever can be called out or can stand by: monsters on foot, none of the great ones, none that means no harm. */
    private boolean rogue(Mob m) {
        return m instanceof Enemy && m.isAlive() && !m.isNoAi() && !(m instanceof BaseDinoEntity) && !(m instanceof FlyingMob) && !m.isNoGravity() && !m.hasCustomName() && !m.isInvulnerable()
                && !m.isPassenger() && m.getMaxHealth() < 150.0F && Math.abs(m.getY() - dino.getY()) < 5.0D && !(m instanceof NeutralMob && m.getTarget() == null) && !afraid.containsKey(m);
    }

    private List<Mob> gang() {
        return dino.level().getEntitiesOfClass(Mob.class, dino.getBoundingBox().inflate(SEE, 5.0D, SEE), this::rogue);
    }

    /** The captain of a patrol, or else the toughest; never a creeper, which has no honour. */
    @Nullable
    private Mob first(List<Mob> gang) {
        Mob best = null;
        double most = 0.0D;
        for (Mob m : gang) {
            if (m instanceof Creeper || !dino.getSensing().hasLineOfSight(m)) continue;
            double rank = (m instanceof PatrollingMonster p && p.isPatrolLeader() ? 1000.0D : 0.0D) + m.getMaxHealth() + m.getArmorValue() - dino.distanceTo(m) * 0.05D;
            if (rank > most) {
                most = rank;
                best = m;
            }
        }
        return best;
    }

    private static boolean crowned(Player p) {
        return p.isAlive() && !p.isSpectator() && p.getItemBySlot(EquipmentSlot.HEAD).is(Items.GOLDEN_HELMET);
    }

    @Nullable
    private Player king() {
        Player best = null;
        double least = KING * KING;
        for (Player p : dino.level().players()) {
            double d = p.distanceToSqr(dino);
            if (d < least && crowned(p)) {
                least = d;
                best = p;
            }
        }
        return best;
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < nextLook || !fit() || dino.isInLove()) return false;
        nextLook = dino.tickCount + 10;
        king = king();
        if (strong(0.4F)) {
            List<Mob> gang = gang();
            if (gang.size() >= (king != null ? 1 : GANG) && (leader = first(gang)) != null) {
                part = Part.GO;
                return true;
            }
        }
        if (king != null && dino.getTarget() == null && !dino.isDinoSleeping() && dino.tickCount >= nextBow && king.distanceToSqr(dino) < COURT * COURT && dino.getSensing().hasLineOfSight(king)) {
            part = Part.HOMAGE;
            return true;
        }
        return false;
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
        duel = 0;
        crowd.clear();
        if (dino.isDinoSleeping()) dino.setDinoSleeping(false);
        next(part);
    }

    @Override
    public void stop() {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setAggressive(false);
        dino.getNavigation().stop();
        leader = null;
        king = null;
        crowd.clear();
        afraid.clear();
        nextLook = dino.tickCount + (quitted ? 1200 : strong(0.4F) ? 20 : 400);
        quitted = false;
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(switch (p) {
            case CHALLENGE -> DinoAnimations.ACT_CHALLENGE;
            case JOUST -> DinoAnimations.ACT_JOUST;
            case TRIUMPH -> DinoAnimations.ACT_DISPLAY;
            case HOMAGE -> DinoAnimations.ACT_HOMAGE;
            default -> DinoAnimations.ACT_NONE;
        });
        dino.getNavigation().stop();
    }

    private void tell(String what, Object... more) {
        Object[] args = new Object[more.length + 1];
        args[0] = dino.getDisplayName();
        System.arraycopy(more, 0, args, 1, more.length);
        for (Player p : dino.level().players()) {
            if (p.distanceToSqr(dino) < KING * KING) p.displayClientMessage(Component.translatable("message.ingen_genes.dethrone." + what, args), true);
        }
    }

    // ------------------------------------------------------------------ what it does
    @Override
    public void tick() {
        ticks++;
        if (!(dino.level() instanceof ServerLevel level)) return;
        chase();
        if (part == Part.HOMAGE) {
            homage(level);
            return;
        }
        if (part == Part.TRIUMPH) {
            if (ticks == 8) dino.callSound();
            if (ticks >= SHOW && dino.dinoAction() != DinoAnimations.ACT_NONE) dino.setDinoAction(DinoAnimations.ACT_NONE);
            if (ticks >= SHOW && afraid.isEmpty() || ticks > FEAR) over = true;
            return;
        }
        if (part == Part.RETREAT) {
            retreat();
            return;
        }
        if (leader == null || !leader.isAlive()) {
            if (part == Part.GO) over = true;
            else if (part != Part.JOUST || ticks >= THRUST) win(level);        // the toss is played to its end
            return;
        }
        if (part != Part.GO) {
            dino.setTarget(null);
            duel++;
            hold(leader);
            if (!strong(0.25F) || duel > LONGEST || leader.distanceToSqr(dino) > 900.0D) {
                tell("lost", leader.getDisplayName());
                quitted = true;
                dino.yieldFor(240);
                next(Part.RETREAT);
                return;
            }
        }
        switch (part) {
            case GO -> {
                if (ticks > 200) {
                    over = true;
                    return;
                }
                dino.getLookControl().setLookAt(leader, 30.0F, 30.0F);
                if (away(leader) > CALL || !dino.getSensing().hasLineOfSight(leader)) {
                    if (ticks % 10 == 1) dino.getNavigation().moveTo(leader, DinoSpecies.RUN_MULT * 0.8D);
                    return;
                }
                dino.getNavigation().stop();
                if (turn(leader, 12.0F)) {
                    next(Part.CHALLENGE);
                    tell("start", leader.getDisplayName());
                }
            }
            case CHALLENGE -> {
                turn(leader, 5.0F);
                leader.getNavigation().stop();                                  // he hears it out
                if (ticks == SCRAPE || ticks == SCRAPE2) {
                    dino.playSound(SoundEvents.HOGLIN_STEP, 1.2F, 0.6F);
                    Vec3 foot = at(-0.35D, 0.05D, 0.9D);
                    level.sendParticles(ParticleTypes.CLOUD, foot.x, foot.y, foot.z, 4, 0.15D, 0.02D, 0.15D, 0.02D);
                }
                if (ticks == BELLOW) dino.callSound();
                if (ticks >= CALLED) next(Part.FIGHT);
            }
            case FIGHT -> {
                double d = away(leader) - leader.getBbWidth() * 0.5D, r = REACH * size();
                dino.setAggressive(true);
                if (d > r) {
                    if (d < r + 4.0D && Math.abs(leader.getY() - dino.getY()) < 1.5D && !dino.horizontalCollision) dino.getMoveControl().setWantedPosition(leader.getX(), dino.getY(), leader.getZ(), DinoSpecies.RUN_MULT);
                    else if (ticks % 8 == 1) dino.getNavigation().moveTo(leader, DinoSpecies.RUN_MULT);
                    return;
                }
                dino.getNavigation().stop();
                if (turn(leader, 20.0F) && ticks > 14) next(Part.JOUST);
            }
            case JOUST -> {
                if (ticks < HIT) turn(leader, 12.0F);
                if (ticks == HIT) thrust(level, leader);
                if (ticks >= THRUST) next(Part.FIGHT);
            }
            default -> {
            }
        }
    }

    private void thrust(ServerLevel level, Mob to) {
        if (away(to) - to.getBbWidth() * 0.5D > REACH * size() + 0.8D || Math.abs(to.getY() - dino.getY()) > 2.5D) return;
        to.invulnerableTime = 0;
        to.hurt(level.damageSources().mobAttack(dino), DAMAGE);
        Vec3 way = Vec3.directionFromRotation(0.0F, dino.getYRot());
        double k = 1.0D - Mth.clamp(to.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.KNOCKBACK_RESISTANCE), 0.0D, 0.9D);
        to.setDeltaMovement(way.x * 0.7D * k, 0.5D * k, way.z * 0.7D * k);
        to.hasImpulse = true;
        to.hurtMarked = true;
        dino.playSound(SoundEvents.GOAT_HORN_BREAK, 1.2F, 0.7F);
        level.sendParticles(ParticleTypes.CRIT, to.getX(), to.getY() + to.getBbHeight() * 0.6D, to.getZ(), 12, 0.3D, 0.3D, 0.3D, 0.2D);
    }

    private void win(ServerLevel level) {
        for (Mob m : gang()) crowd.putIfAbsent(m, m.getLastHurtByMobTimestamp());
        int n = 0;
        for (Mob m : crowd.keySet()) {
            if (!m.isAlive()) continue;
            afraid.put(m, dino.tickCount + FEAR);
            m.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, FEAR * 2, 0));
            n++;
        }
        crowd.clear();
        tell(n > 0 ? "won" : "alone");
        next(Part.TRIUMPH);
    }

    /** The leader has eyes only for it, and the others keep their distance; one that somebody strikes may defend itself. */
    private void hold(Mob first) {
        if (first.getTarget() != dino) first.setTarget(dino);
        if (duel % 10 == 1) {
            for (Mob m : gang()) if (m != first) crowd.putIfAbsent(m, m.getLastHurtByMobTimestamp());
        }
        Vec3 middle = dino.position().add(first.position()).scale(0.5D);
        for (Iterator<Map.Entry<Mob, Integer>> it = crowd.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<Mob, Integer> e = it.next();
            Mob m = e.getKey();
            if (!m.isAlive() || m.distanceToSqr(dino) > 900.0D) {
                it.remove();
                continue;
            }
            LivingEntity by = m.getLastHurtByMob();
            if (m.getLastHurtByMobTimestamp() != e.getValue() && by != null && by != dino) continue; // struck by somebody: it is out of the game, and stays so
            m.setTarget(null);
            if (m instanceof Creeper c) c.setSwellDir(-1);
            m.getLookControl().setLookAt(first, 30.0F, 30.0F);
            double d = m.position().distanceTo(middle);
            if (d >= RING) {
                m.getNavigation().stop();
            } else if ((duel + m.getId()) % 10 == 0 || m.getNavigation().isDone()) {
                Vec3 out = m.position().subtract(middle).multiply(1.0D, 0.0D, 1.0D);
                out = (out.lengthSqr() < 0.01D ? new Vec3(1.0D, 0.0D, 0.0D) : out.normalize()).scale(RING + 1.5D).add(middle);
                m.getNavigation().moveTo(out.x, m.getY(), out.z, 1.0D);
            }
        }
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
            m.setTarget(null);
            if (m instanceof Creeper c) c.setSwellDir(-1);
            if (m instanceof PathfinderMob p && (p.tickCount % 15 == 0 || p.getNavigation().isDone())) {
                Vec3 away = DefaultRandomPos.getPosAway(p, 16, 6, dino.position());
                if (away != null) p.getNavigation().moveTo(away.x, away.y, away.z, 1.35D);
            }
        }
    }

    /** Beaten: it walks off, and the winner lets it go. */
    private void retreat() {
        dino.setTarget(null);
        dino.setLastHurtByMob(null);
        if (leader != null && leader.isAlive()) {
            if (leader.getTarget() == dino) leader.setTarget(null);
            if (leader.getLastHurtByMob() == dino) leader.setLastHurtByMob(null);
            if (ticks % 30 == 1) {
                Vec3 away = DefaultRandomPos.getPosAway(dino, 16, 6, leader.position());
                if (away != null) dino.getNavigation().moveTo(away.x, away.y, away.z, DinoSpecies.RUN_MULT * 0.7D);
            }
        }
        if (ticks > 160) over = true;
    }

    private void homage(ServerLevel level) {
        if (king == null || !crowned(king) || king.distanceToSqr(dino) > KING * KING || dino.getTarget() != null) {
            over = true;
            return;
        }
        if (ticks < B + 16 && !turn(king, 12.0F) && ticks < 14) {              // first it faces the king, then it bows
            ticks = 0;
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            return;
        }
        dino.setDinoAction(DinoAnimations.ACT_HOMAGE);
        if (ticks == 1) nextBow = dino.tickCount + REVERENCE;
        if (ticks == B + 20) {
            king.displayClientMessage(Component.translatable("message.ingen_genes.dethrone.homage", dino.getDisplayName()), true);
            level.sendParticles(ParticleTypes.HAPPY_VILLAGER, dino.getX(), dino.getY() + dino.getBbHeight() + 0.3D, dino.getZ(), 8, 0.8D, 0.2D, 0.8D, 0.0D);
        }
        if (ticks >= BOW) over = true;
    }

    // ------------------------------------------------------------------ measures
    private double size() {
        return dino.getAgeScale() * dino.getScale();
    }

    private double away(LivingEntity to) {
        double dx = to.getX() - dino.getX(), dz = to.getZ() - dino.getZ();
        return Math.sqrt(dx * dx + dz * dz);
    }

    /** A place measured on the model: to its left, up, forward. */
    private Vec3 at(double left, double up, double fore) {
        double a = dino.getYRot() * Mth.DEG_TO_RAD, s = size();
        return dino.position().add((Math.cos(a) * left - Math.sin(a) * fore) * s, up * s, (Math.sin(a) * left + Math.cos(a) * fore) * s);
    }

    private boolean turn(LivingEntity to, float step) {
        float yaw = (float) (Mth.atan2(to.getZ() - dino.getZ(), to.getX() - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, step));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        return Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) < 6.0F;
    }
}
