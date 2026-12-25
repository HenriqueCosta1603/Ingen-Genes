package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * 2.0.59: armed plant eaters (Defense.STAND: Triceratops, Stegosaurus, Ankylosaurus, Pachycephalosaurus, Iguanodon,
 * Diplodocus) do not wait for the first bite. When a predator hunts one of them, or comes close hungry, the adults put
 * themselves between it and the hatchlings, face it and threaten. If it keeps coming they charge (DinoHuntGoal).
 * The wall works: predators weigh the whole group (DinoSenses#isPrey) and give up. Group defence of Triceratops is a
 * hypothesis taken from musk oxen and buffalo.
 */
public class DinoGuardGoal extends Goal {
    private final BaseDinoEntity dino;
    @Nullable
    private BaseDinoEntity threat;
    private int ticks;
    /** Standing on its post; it only moves again when the group has clearly shifted. */
    private boolean posted;
    private int cracks;

    public DinoGuardGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean ours(@Nullable LivingEntity e) {
        return e != null && e.getType() == dino.getType() && dino.distanceToSqr(e) < 900.0D;
    }

    private boolean dangerous(BaseDinoEntity o) {
        if (!o.isAlive() || o.isDinoSleeping() || o.expelledTicks() > 0) return false;
        double d = dino.distanceToSqr(o);
        double near = (com.ingen.ingengenes.entity.NewDinos.smashes(dino.speciesId()) ? 16.0D : 10.0D) + dino.getBbWidth(); // the whip is heard from afar
        return ours(o.getTarget()) && d < 576.0D || o.hungry() && o.huntCooldown() <= 0 && d < near * near;
    }

    @Override
    public boolean canUse() {
        if (dino.growth() < 0.8F || dino.getTarget() != null || dino.getRandom().nextInt(reducedTickDelay(10)) != 0) return false;
        threat = null;
        for (BaseDinoEntity o : DinoSenses.predators(dino, 24.0D)) {
            if (!dangerous(o) || !dino.getSensing().hasLineOfSight(o)) continue;
            if (dino.isDinoSleeping() && !ours(o.getTarget())) continue;
            if (threat == null || dino.distanceToSqr(o) < dino.distanceToSqr(threat)) threat = o;
        }
        return threat != null;
    }

    @Override
    public boolean canContinueToUse() {
        return threat != null && dangerous(threat) && dino.getTarget() == null && ticks < 1200;
    }

    @Override
    public void start() {
        ticks = 0;
        posted = false;
        cracks = 0;
        dino.setDinoSleeping(false);
        if (!com.ingen.ingengenes.entity.NewDinos.bristles(dino.speciesId()) && !com.ingen.ingengenes.entity.NewDinos.hunkers(dino.speciesId()) && !com.ingen.ingengenes.entity.NewDinos.blushes(dino.speciesId())) dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
        dino.callSound();
        for (BaseDinoEntity mate : DinoSenses.mates(dino, 20.0D)) {
            if (mate.growth() < 0.5F) {
                mate.alarm(threat.position(), 80);
            } else if (mate.isDinoSleeping()) {
                mate.setDinoSleeping(false);
            }
        }
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        ticks++;
        if (!posted || !com.ingen.ingengenes.entity.NewDinos.sweeps(dino.speciesId())) dino.getLookControl().setLookAt(threat, 30.0F, 30.0F);
        double reach = (dino.getBbWidth() + threat.getBbWidth()) * 0.5D + (com.ingen.ingengenes.entity.NewDinos.charges(dino.speciesId()) ? 7.0D : 4.0D); // room for the run-up
        if (dino.distanceToSqr(threat) < reach * reach && ticks > 20) {
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.setTarget(threat);
            return;
        }
        Vec3 post = post();
        double slack = 4.0D + dino.getBbWidth() * dino.getBbWidth();
        if (dino.position().distanceToSqr(post) > (posted ? slack * 5.0D : slack)) {
            posted = false;
            if (dino.dinoAction() == DinoAnimations.ACT_DISPLAY) dino.setDinoAction(DinoAnimations.ACT_NONE);
            if (ticks % 10 == 1) dino.getNavigation().moveTo(post.x, post.y, post.z, DinoSpecies.STROLL_MULT * 2.0D);
            return;
        }
        posted = true;
        if (com.ingen.ingengenes.entity.NewDinos.smashes(dino.speciesId())) {
            cracks = dino.dinoAction() == DinoAnimations.ACT_DISPLAY ? DinoWhip.crack(dino, cracks) : 0;
        }
        dino.getNavigation().stop();
        // turn the whole body, weapon first: horns, or the spikes of the tail
        if (com.ingen.ingengenes.entity.NewDinos.sweeps(dino.speciesId())) {
            DinoSweepGoal.turnBack(dino, threat.position(), 6.0F);
        } else {
            Vec3 to = threat.position().subtract(dino.position());
            float yaw = (float) (Math.atan2(to.z, to.x) * 180.0D / Math.PI) - 90.0F;
            dino.setYRot(net.minecraft.util.Mth.approachDegrees(dino.getYRot(), yaw, 6.0F));
            dino.yBodyRot = dino.getYRot();
        }
        dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
        if (ticks % 80 == 0) {
            if (!com.ingen.ingengenes.entity.NewDinos.bristles(dino.speciesId()) && !com.ingen.ingengenes.entity.NewDinos.hunkers(dino.speciesId()) && !com.ingen.ingengenes.entity.NewDinos.blushes(dino.speciesId())) dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            dino.callSound();
        }
        if (ticks % 40 == 0) {
            for (BaseDinoEntity young : DinoSenses.mates(dino, 20.0D)) {
                if (young.growth() < 0.5F) young.alarm(threat.position(), 60);
            }
        }
    }

    /** In front of the hatchlings (or of the group), shoulder to shoulder: everybody gets a slot on the line. */
    private Vec3 post() {
        Vec3 young = Vec3.ZERO, all = dino.position();
        int ny = 0, n = 1, slot = 0, adults = 1;
        for (BaseDinoEntity m : DinoSenses.mates(dino, 20.0D)) {
            if (m.growth() < 0.5F) {
                young = young.add(m.position());
                ny++;
            } else {
                all = all.add(m.position());
                n++;
                adults++;
                if (m.getId() < dino.getId()) slot++;
            }
        }
        if (ny == 0 && adults == 1) return dino.position();
        Vec3 centre = ny > 0 ? young.scale(1.0D / ny) : all.scale(1.0D / n);
        Vec3 to = threat.position().subtract(centre).multiply(1.0D, 0.0D, 1.0D).normalize();
        double wide = (slot - (adults - 1) * 0.5D) * (dino.getBbWidth() + 1.0D);
        return centre.add(to.scale(dino.getBbWidth() + 2.0D)).add(-to.z * wide, 0.0D, to.x * wide);
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_DISPLAY) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        threat = null;
    }
}
