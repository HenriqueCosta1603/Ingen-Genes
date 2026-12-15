package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.toy.ToyBallEntity;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;
import java.util.UUID;

/**
 * 2.0.23: curiosity. Now and then a calm dinosaur notices something new (a player, an item on the ground, another
 * animal, a hatchling of its own kind), walks up, and smells it with the head low for a few seconds, sometimes with a
 * call or a playful hop. How often depends on the species (raptors and compys are very curious, armoured herbivores
 * barely) and hatchlings are more curious than adults.
 * Skittish species stop farther away and bolt if a player sprints at them; a crouching player lets them come closer.
 */
public class DinoCuriosityGoal extends Goal {
    private final BaseDinoEntity dino;
    @Nullable
    private Entity subject;
    @Nullable
    private UUID lastSubject;
    private int sniffing;
    private int timeout;

    public DinoCuriosityGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean skittish() {
        return dino.temperament().defense() == DinoTemperament.Defense.FLEE;
    }

    @Override
    public boolean canUse() {
        if (dino.isDinoSleeping() || dino.getTarget() != null || dino.hunger() > 75.0F || dino.alarmTicks() > 0) return false;
        int curiosity = dino.temperament().curiosity();
        if (dino.growth() < 0.5F) curiosity = Math.min(100, curiosity + curiosity / 2);
        // a curious species looks into something about every 30 s, an incurious one every few minutes
        int oneIn = 600 + (100 - curiosity) * 40;
        if (dino.getRandom().nextInt(reducedTickDelay(oneIn)) != 0) return false;
        subject = pickSubject();
        return subject != null;
    }

    @Nullable
    private Entity pickSubject() {
        List<Entity> options = new ArrayList<>();
        for (Entity e : dino.level().getEntities(dino, dino.getBoundingBox().inflate(12.0D, 4.0D, 12.0D))) {
            if (!e.isAlive() || e.getUUID().equals(lastSubject)) continue;
            if (e instanceof Player p) {
                if (!p.isSpectator()) options.add(p);
            } else if (e instanceof ItemEntity || e instanceof ToyBallEntity) {
                options.add(e);
            } else if (e instanceof LivingEntity living && living.getBbWidth() * living.getBbHeight()
                    < dino.getBbWidth() * dino.getBbHeight() * 3.0D) {
                if (e instanceof BaseDinoEntity other && other.getType() == dino.getType() && other.growth() >= 0.5F
                        && dino.growth() >= 0.5F) continue; // grown mates are not news
                options.add(e);
            }
        }
        return options.isEmpty() ? null : options.get(dino.getRandom().nextInt(options.size()));
    }

    private double stopDistance() {
        double d = dino.getBbWidth() * 0.5D + 1.2D;
        if (skittish() && subject instanceof Player p) d += p.isCrouching() ? 1.0D : 4.0D;
        return d;
    }

    @Override
    public void start() {
        sniffing = 0;
        timeout = 0;
    }

    @Override
    public boolean canContinueToUse() {
        return subject != null && subject.isAlive() && timeout < 400 && sniffing < 100 && dino.getTarget() == null
                && !dino.isDinoSleeping() && dino.alarmTicks() <= 0 && dino.distanceToSqr(subject) < 400.0D;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (subject == null) return;
        timeout++;
        dino.getLookControl().setLookAt(subject, 20.0F, 20.0F);
        // a skittish animal bolts if the player runs at it
        if (skittish() && subject instanceof Player p && p.isSprinting() && dino.distanceToSqr(p) < 49.0D) {
            Vec3 away = DefaultRandomPos.getPosAway(dino, 12, 5, p.position());
            if (away != null) dino.getNavigation().moveTo(away.x, away.y, away.z, DinoSpecies.RUN_MULT);
            sniffing = 100;
            return;
        }
        double stop = stopDistance();
        if (dino.distanceToSqr(subject) > stop * stop) {
            if (timeout % 10 == 1) dino.getNavigation().moveTo(subject, DinoSpecies.STROLL_MULT * 1.1D);
            if (dino.dinoAction() == DinoAnimations.ACT_SNIFF) dino.setDinoAction(DinoAnimations.ACT_NONE);
            return;
        }
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_SNIFF);
        sniffing++;
        if (sniffing % 25 == 5 && dino.level() instanceof ServerLevel server) {
            Vec3 nose = dino.position().add(dino.getLookAngle().scale(dino.getBbWidth() * 0.6D + 0.4D));
            server.sendParticles(ParticleTypes.POOF, nose.x, subject.getY() + 0.2D, nose.z, 1, 0.05D, 0.02D, 0.05D, 0.0D);
        }
        if (sniffing == 60) {
            int roll = dino.getRandom().nextInt(10);
            if (roll == 0) {
                dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
                dino.callSound();
            } else if (roll < 3 && dino.temperament().playfulness() >= 40) {
                dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.PLAY);
            }
        }
    }

    @Override
    public void stop() {
        if (subject != null) lastSubject = subject.getUUID();
        subject = null;
        if (dino.dinoAction() == DinoAnimations.ACT_SNIFF) dino.setDinoAction(DinoAnimations.ACT_NONE);
    }
}
