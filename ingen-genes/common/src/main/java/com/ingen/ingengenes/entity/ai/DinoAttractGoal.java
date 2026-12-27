package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import dev.architectury.event.EventResult;
import dev.architectury.event.events.common.EntityEvent;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.npc.AbstractVillager;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;

/**
 * The living lightning rod (Bajadasaurus, NewDinos.attracts). In a thunderstorm it walks to open sky near a player and lifts its neck until the spines point up. Every bolt that would fall
 * within 48 blocks runs into the spines instead: no fire, no harm, no villager turned into a witch. It keeps up to three bolts. One bolt is spent on a shock for the attackers around it,
 * or fills three glass bottles with experience.
 * Fact: long, forked spines on the neck that bend forward, probably under a sheath of horn (Gallina and others 2019), read as a fence against hunters. That lightning goes to them is made up;
 * they are only the highest points of an animal in open country.
 */
public class DinoAttractGoal extends Goal {
    /** Most bolts it keeps; blocks around it in which it draws the lightning. */
    public static final int MOST = 3;
    private static final double DRAW = 48.0D;
    /** Blocks around it in which the shock jumps over, and how many it hits. */
    private static final double SHOCK = 8.0D;
    private static final int JUMPS = 4;
    /** Length of the clip in ticks and when the points come down; how long it stands with the spines up, and grazes in between. */
    private static final int CLIP = 36, HIT = 18, STAND = 400, PAUSE = 160;

    private enum Part { GO, STAND, SHOCK }

    private final BaseDinoEntity dino;
    private Part part = Part.GO;
    @Nullable
    private LivingEntity foe;
    @Nullable
    private Vec3 spot;
    private int ticks, restUntil, shockUntil;
    private boolean over;

    public DinoAttractGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    // ------------------------------------------------------------------ the bolt
    /** Before a bolt enters the world it is led to the nearest animal that can draw it. Bolts called by a player (trident) and mere shows stay where they are. */
    public static void registerEvents() {
        EntityEvent.ADD.register((entity, world) -> {
            if (entity instanceof LightningBolt bolt && world instanceof ServerLevel level && bolt.getCause() == null) lead(bolt, level);
            return EventResult.pass();
        });
    }

    private static void lead(LightningBolt bolt, ServerLevel level) {
        BaseDinoEntity rod = null;
        double least = DRAW * DRAW;
        for (BaseDinoEntity d : level.getEntitiesOfClass(BaseDinoEntity.class, new AABB(bolt.position(), bolt.position()).inflate(DRAW, 96.0D, DRAW), DinoAttractGoal::draws)) {
            double dx = d.getX() - bolt.getX(), dz = d.getZ() - bolt.getZ(), far = dx * dx + dz * dz;
            if (far < least) {
                least = far;
                rod = d;
            }
        }
        if (rod == null) return;
        Vec3 p = rod.points();
        bolt.setPos(p.x, p.y, p.z);
        bolt.setVisualOnly(true); // light and thunder, but neither fire nor harm
        rod.struck();
    }

    private static boolean draws(BaseDinoEntity d) {
        return NewDinos.attracts(d.speciesId()) && d.isAlive() && d.growth() >= 0.8F && !d.isInWater() && open(d);
    }

    private static boolean open(BaseDinoEntity d) {
        return d.level().canSeeSky(d.blockPosition().above());
    }

    // ------------------------------------------------------------------ when
    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.8F && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isVehicle() && !dino.isLeashed() && dino.expelledTicks() <= 0;
    }

    private boolean storm() {
        return dino.level().isThundering() && dino.getTarget() == null && !dino.isInLove() && dino.hurtTime == 0 && dino.tickCount >= restUntil;
    }

    @Override
    public boolean canUse() {
        if (!fit()) return false;
        if (dino.volts() > 0 && dino.tickCount >= shockUntil && dino.tickCount % 3 == 0 && (foe = attacker()) != null) {
            part = Part.SHOCK;
            return true;
        }
        if (dino.tickCount % 20 > 1 || !storm()) return false;
        spot = clearing();
        part = Part.GO;
        return spot != null;
    }

    @Override
    public boolean canContinueToUse() {
        return !over && fit() && (part == Part.SHOCK || storm());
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
        if (part == Part.SHOCK) shockUntil = dino.tickCount + 40;
        else if (over) restUntil = dino.tickCount + PAUSE;
        foe = null;
        spot = null;
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(p == Part.SHOCK ? DinoAnimations.ACT_DISCHARGE : p == Part.STAND ? DinoAnimations.ACT_ATTRACT : DinoAnimations.ACT_NONE);
        if (p != Part.GO) dino.getNavigation().stop();
    }

    /** Open sky close to the nearest player, or else where it stands. */
    @Nullable
    private Vec3 clearing() {
        Player p = dino.level().getNearestPlayer(dino, 32.0D);
        if (p != null && !p.isSpectator() && p.distanceTo(dino) > 12.0F) {
            Vec3 way = dino.position().subtract(p.position()).multiply(1.0D, 0.0D, 1.0D).normalize();
            for (int turn = 0; turn < 8; turn++) {
                Vec3 at = p.position().add(way.yRot((turn + 1) / 2 * (turn % 2 == 0 ? 0.7F : -0.7F)).scale(8.0D));
                net.minecraft.core.BlockPos b = dino.level().getHeightmapPos(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, net.minecraft.core.BlockPos.containing(at));
                if (Math.abs(b.getY() - dino.getY()) < 6.0D && dino.level().getFluidState(b.below()).isEmpty()) return Vec3.atBottomCenterOf(b);
            }
        }
        return open(dino) ? dino.position() : null;
    }

    // ------------------------------------------------------------------ what it does
    @Override
    public void tick() {
        ticks++;
        if (!(dino.level() instanceof ServerLevel level)) return;
        switch (part) {
            case GO -> {
                if (spot == null || spot.distanceToSqr(dino.position()) < 16.0D || ticks > 300 || ticks > 20 && dino.getNavigation().isDone()) {
                    if (open(dino)) next(Part.STAND);
                    else over = true;
                    return;
                }
                if (ticks % 20 == 1) dino.getNavigation().moveTo(spot.x, spot.y, spot.z, DinoSpecies.STROLL_MULT * 1.3D);
            }
            case STAND -> {
                if (dino.volts() > 0 && dino.tickCount >= shockUntil && ticks % 5 == 0 && (foe = attacker()) != null) {
                    next(Part.SHOCK);
                    return;
                }
                if (ticks % 12 == 0) {
                    Vec3 p = dino.points();
                    level.sendParticles(ParticleTypes.ELECTRIC_SPARK, p.x, p.y, p.z, 2, 0.5D, 0.4D, 0.5D, 0.05D);
                }
                if (ticks > STAND) over = true;
            }
            case SHOCK -> {
                if (foe != null && ticks < HIT) turn(foe.position());
                if (ticks == HIT) shock(level);
                if (ticks >= CLIP) over = true;
            }
        }
    }

    // ------------------------------------------------------------------ the shock
    /** Somebody close by who is after this animal, its herd, a player or a villager. */
    private boolean hostile(LivingEntity e) {
        if (e == dino || !e.isAlive() || e instanceof BaseDinoEntity o && o.speciesId().equals(dino.speciesId())) return false;
        if (e == dino.getLastHurtByMob() && dino.tickCount - dino.getLastHurtByMobTimestamp() < 100) return !(e instanceof Player p && (p.isCreative() || p.isSpectator()));
        if (!(e instanceof Mob m) || m.getTarget() == null) return false;
        LivingEntity t = m.getTarget();
        return t == dino || t instanceof BaseDinoEntity o && o.speciesId().equals(dino.speciesId()) || m instanceof Enemy && (t instanceof Player || t instanceof AbstractVillager);
    }

    private List<LivingEntity> hostiles() {
        return dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(SHOCK, 4.0D, SHOCK), e -> hostile(e) && dino.getSensing().hasLineOfSight(e));
    }

    @Nullable
    private LivingEntity attacker() {
        return hostiles().stream().min(Comparator.comparingDouble(e -> e.distanceToSqr(dino))).orElse(null);
    }

    /** From the points to the nearest one and on from one to the next. */
    private void shock(ServerLevel level) {
        List<LivingEntity> all = hostiles();
        if (all.isEmpty()) return;
        dino.setVolts(dino.volts() - 1);
        Vec3 from = dino.points();
        dino.playSound(SoundEvents.TRIDENT_THUNDER.value(), 0.8F, 1.8F);
        dino.playSound(SoundEvents.FIREWORK_ROCKET_TWINKLE, 1.5F, 1.6F);
        for (int i = 0; i < JUMPS && !all.isEmpty(); i++) {
            Vec3 f = from;
            LivingEntity e = all.stream().min(Comparator.comparingDouble(x -> x.distanceToSqr(f))).get();
            all.remove(e);
            Vec3 to = e.position().add(0.0D, e.getBbHeight() * 0.6D, 0.0D);
            arc(level, from, to);
            e.hurt(level.damageSources().mobAttack(dino), 10.0F);
            e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 100, 4), dino);
            e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 100, 1), dino);
            e.knockback(0.8D, dino.getX() - e.getX(), dino.getZ() - e.getZ());
            if (e instanceof Mob m) m.setTarget(null);
            if (e instanceof BaseDinoEntity o) o.expel(dino.position(), 200);
            from = to;
        }
        dino.setTarget(null);
    }

    private void arc(ServerLevel level, Vec3 a, Vec3 b) {
        int n = Math.max(6, (int) (a.distanceTo(b) * 5.0D));
        for (int i = 0; i <= n; i++) {
            Vec3 p = a.lerp(b, i / (double) n);
            double w = 0.22D * Math.sin(Math.PI * i / n);
            level.sendParticles(ParticleTypes.ELECTRIC_SPARK, p.x + dino.getRandom().nextGaussian() * w, p.y + dino.getRandom().nextGaussian() * w, p.z + dino.getRandom().nextGaussian() * w, 1, 0.0D, 0.0D, 0.0D, 0.0D);
        }
        level.sendParticles(ParticleTypes.ELECTRIC_SPARK, b.x, b.y, b.z, 16, 0.3D, 0.5D, 0.3D, 0.4D);
    }

    private void turn(Vec3 to) {
        float yaw = (float) (Mth.atan2(to.z - dino.getZ(), to.x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 9.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
    }
}
