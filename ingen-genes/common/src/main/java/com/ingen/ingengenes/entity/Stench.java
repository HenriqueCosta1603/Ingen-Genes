package com.ingen.ingengenes.entity;

import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.EntityTypeTags;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.NeutralMob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;
import org.joml.Vector3f;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;

/**
 * 2.0.77: the musk of a skunk, for the animal itself (LivingSprayGoal) and for a dinosaur with its gene (ExtraTraits).
 * Whoever is hit forgets the hunt and keeps away for a while, a player sees nothing for a moment and feels sick. The undead smell nothing; milk helps, as always.
 */
public final class Stench {
    private static final DustParticleOptions MUSK = new DustParticleOptions(new Vector3f(0.80F, 0.82F, 0.34F), 0.8F);
    private static final DustParticleOptions THICK = new DustParticleOptions(new Vector3f(0.80F, 0.82F, 0.34F), 3.0F);
    /** Ticks a mob stays away, and those until the glands are full again. */
    private static final int KEEPS_OFF = 240;
    private final LivingEntity owner;
    private final int refill;
    /** Until when each of them stays away; negative = nothing to smell on it. */
    private final Map<LivingEntity, Integer> hit = new HashMap<>();
    private int again;
    private int unwanted;

    public Stench(LivingEntity owner, int refill) {
        this.owner = owner;
        this.refill = refill;
    }

    public boolean ready() {
        return owner.tickCount >= again;
    }

    /** For a moment nobody has it as an enemy: that is what ends the vanilla goals, which otherwise name their old target again. */
    public boolean unwanted() {
        return owner.tickCount < unwanted;
    }

    /** Would it impress this one at all? */
    public static boolean smells(LivingEntity e) {
        return !e.getType().is(EntityTypeTags.UNDEAD) && !(e instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    /** Lets go from this point in this direction (a cone), or all around when there is none. */
    public void spray(Vec3 from, @Nullable Vec3 way, double range) {
        if (!(owner.level() instanceof ServerLevel level)) return;
        again = owner.tickCount + refill;
        double size = Math.max(1.0D, range / 5.0D);
        if (way != null) {
            for (int i = 1; i <= 30; i++) {
                double k = i / 30.0D, wide = 0.03D + 0.45D * k;
                Vec3 p = from.add(way.scale(range * k)).add(0.0D, 0.25D * Math.sin(Math.PI * k), 0.0D);
                level.sendParticles(MUSK, p.x, p.y, p.z, 3, wide, wide * 0.6D, wide, 0.0D);
                if (i > 14 && i % 3 == 0) level.sendParticles(ParticleTypes.SNEEZE, p.x, p.y, p.z, 1, wide, wide * 0.6D, wide, 0.0D);
            }
        } else {
            level.sendParticles(size > 1.3D ? THICK : MUSK, from.x, from.y, from.z, (int) (130 * size), range * 0.35D, 0.5D * size, range * 0.4D, 0.0D);
            level.sendParticles(ParticleTypes.SNEEZE, from.x, from.y, from.z, (int) (40 * size), range * 0.35D, 0.4D * size, range * 0.35D, 0.01D);
        }
        owner.playSound(SoundEvents.PANDA_SNEEZE, 1.0F, 0.6F);
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, owner.getBoundingBox().inflate(range, 3.0D, range), o -> o != owner && o.isAlive() && o.getType() != owner.getType() && smells(o) && !owner.isAlliedTo(o))) {
            Vec3 to = e.getBoundingBox().getCenter().subtract(from).multiply(1.0D, 0.0D, 1.0D);
            double reach = range + e.getBbWidth() * 0.5D;
            if (to.lengthSqr() > reach * reach || way != null && to.lengthSqr() > 1.0D && to.normalize().dot(way.multiply(1.0D, 0.0D, 1.0D).normalize()) < 0.75D || !owner.hasLineOfSight(e)) continue;
            hit(e);
        }
    }

    /** Without any smell: this one has had enough and keeps away (quills). */
    public void repel(Mob m) {
        hit.put(m, -(owner.tickCount + KEEPS_OFF));
        if (m instanceof BaseDinoEntity d) {
            d.setHuntCooldown(1200);
            d.expel(owner.position(), KEEPS_OFF);
        }
        drive(m, true);
    }

    private void hit(LivingEntity e) {
        hit.put(e, owner.tickCount + KEEPS_OFF);
        e.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 220, 0), owner);
        if (e instanceof Player) e.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 60, 0), owner);
        if (e instanceof BaseDinoEntity d) {
            d.setHuntCooldown(1200);
            d.expel(owner.position(), KEEPS_OFF);
        }
        drive(e, true);
    }

    private void drive(LivingEntity e, boolean first) {
        if (!(e instanceof Mob m)) return;
        if (first || m.getTarget() == owner) {
            m.setTarget(null);
            m.setLastHurtByMob(null);
            if (m instanceof NeutralMob n) n.stopBeingAngry();
            unwanted = owner.tickCount + 10;
        }
        if (m instanceof BaseDinoEntity || !(m instanceof PathfinderMob p) || m.distanceToSqr(owner) > 196.0D || !first && !p.getNavigation().isDone()) return;
        Vec3 away = DefaultRandomPos.getPosAway(p, 12, 5, owner.position());
        if (away != null) p.getNavigation().moveTo(away.x, away.y, away.z, 1.3D);
    }

    /** Once a tick: those that were hit carry the smell about and stay away. */
    public void tick() {
        if (hit.isEmpty() || !(owner.level() instanceof ServerLevel level)) return;
        for (Iterator<Map.Entry<LivingEntity, Integer>> it = hit.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<LivingEntity, Integer> h = it.next();
            LivingEntity e = h.getKey();
            if (owner.tickCount > Math.abs(h.getValue()) || !e.isAlive() || e.level() != level) {
                it.remove();
                continue;
            }
            if ((owner.tickCount + e.getId()) % 8 != 0) continue;
            if (h.getValue() > 0) level.sendParticles(MUSK, e.getX(), e.getY(0.6D), e.getZ(), 1 + (int) e.getBbWidth(), e.getBbWidth() * 0.4D, e.getBbHeight() * 0.25D, e.getBbWidth() * 0.4D, 0.0D);
            drive(e, false);
        }
    }
}
