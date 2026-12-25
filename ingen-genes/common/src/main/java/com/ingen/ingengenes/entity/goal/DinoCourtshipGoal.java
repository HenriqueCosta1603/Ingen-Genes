package com.ingen.ingengenes.entity.goal;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.ai.DinoPairGoal;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.targeting.TargetingConditions;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * 2.0.12: courtship. A dinosaur in love looks for an adult of the same species and the other sex that is also in
 * love, walks up to it, and the pair display to each other (the male calls / bobs, notes float up) for about
 * five seconds. Then the female lays an egg ({@link BaseDinoEntity#spawnChildFromBreeding}).
 * Unlike the vanilla breed goal, the meeting distance grows with the body, so two brachiosaurs can still meet.
 */
public class DinoCourtshipGoal extends Goal {
    private static final TargetingConditions PARTNER = TargetingConditions.forNonCombat().range(16.0D).ignoreLineOfSight();
    private static final int DISPLAY_TICKS = 100;
    /** From middle to middle when the cheeks of a pair lie side by side (measured on the Daspletosaurus). */
    private static final double CHEEK = 6.3D;

    private final BaseDinoEntity dino;
    @Nullable
    private BaseDinoEntity partner;
    private int display;

    public DinoCourtshipGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        if (!dino.isInLove() || dino.isDinoSleeping()) return false;
        this.partner = findPartner();
        return partner != null;
    }

    @Override
    public boolean canContinueToUse() {
        return partner != null && partner.isAlive() && partner.isInLove() && dino.isInLove() && display < displayTicks() + 40;
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_BLUSH || dino.dinoAction() == DinoAnimations.ACT_CARESS || dino.dinoAction() == DinoAnimations.ACT_DANCE) dino.setDinoAction(DinoAnimations.ACT_NONE);
        partner = null;
        display = 0;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    /** A pair that dances dances one round to the end. */
    private int displayTicks() {
        return NewDinos.pairs(dino.speciesId()) ? DinoPairGoal.CLIP : DISPLAY_TICKS;
    }

    private double meetDistance() {
        if (partner != null && NewDinos.pairs(dino.speciesId())) {
            double d = DinoPairGoal.between(dino, partner);
            return d * d * 1.05D;
        }
        double w = dino.getBbWidth() * (NewDinos.blushes(dino.speciesId()) ? 2.4D : 1.0D); // a long frill needs room to bow, and to be seen
        if (NewDinos.cradles(dino.speciesId())) return CHEEK * CHEEK * 1.05D;
        double apart = Math.max(w + 2.0D, NewDinos.noses(dino.speciesId()) * dino.getScale());
        return apart * apart;
    }

    @Override
    public void tick() {
        if (partner == null) return;
        dino.getLookControl().setLookAt(partner, 10.0F, dino.getMaxHeadXRot());
        if (dino.distanceToSqr(partner) > meetDistance()) {
            dino.getNavigation().moveTo(partner, DinoSpecies.STROLL_MULT * 1.5D);
            return;
        }
        dino.getNavigation().stop();
        display++;
        if (dino.isMale() && NewDinos.blushes(dino.speciesId())) { // Chasmosaurus: he bows and shows her the colours of his frill
            Vec3 to = partner.position().subtract(dino.position());
            dino.setYRot(Mth.approachDegrees(dino.getYRot(), (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F, 9.0F));
            dino.yBodyRot = dino.yHeadRot = dino.getYRot();
            dino.setDinoAction(DinoAnimations.ACT_BLUSH);
        }
        if (NewDinos.cradles(dino.speciesId())) { // Daspletosaurus: both rub their scaly cheeks together (Carr et al. 2017)
            dino.setYRot(Mth.approachDegrees(dino.getYRot(), (float) (Mth.atan2(partner.getZ() - dino.getZ(), partner.getX() - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F, 9.0F));
            dino.yBodyRot = dino.yHeadRot = dino.getYRot();
            Vec3 apart = dino.position().subtract(partner.position()).multiply(1.0D, 0.0D, 1.0D);
            if (apart.length() < CHEEK - 0.25D) dino.setDeltaMovement(apart.normalize().scale(0.06D).add(0.0D, dino.getDeltaMovement().y, 0.0D));
            dino.setDinoAction(DinoAnimations.ACT_CARESS);
        }
        if (NewDinos.pairs(dino.speciesId())) { // Olorotitan: the dance of DinoPairGoal
            DinoPairGoal.turn(dino, partner.position(), 9.0F);
            Vec3 apart = dino.position().subtract(partner.position()).multiply(1.0D, 0.0D, 1.0D);
            if (apart.length() < DinoPairGoal.between(dino, partner) - 0.25D) dino.setDeltaMovement(apart.normalize().scale(0.06D).add(0.0D, dino.getDeltaMovement().y, 0.0D));
            dino.setDinoAction(DinoAnimations.ACT_DANCE);
            DinoPairGoal.beat(dino, partner, (display - 1) % DinoPairGoal.CLIP, dino.isMale());
        }
        if (dino.level() instanceof ServerLevel server) {
            if (dino.isMale() && !NewDinos.pairs(dino.speciesId()) && display % 30 == 1) {
                // 2.0.62: plant-eaters call; their attack would be a tail swing at the partner
                if (!NewDinos.cradles(dino.speciesId())) dino.triggerAnim(DinoAnimations.ACTION, !dino.temperament().hunts() ? DinoAnimations.CALL : DinoAnimations.ATTACK);
                server.sendParticles(ParticleTypes.NOTE, dino.getX(), dino.getY() + dino.getBbHeight() + 0.3D, dino.getZ(),
                        1, 0.2D, 0.1D, 0.2D, 1.0D);
            }
            // only one of the pair lays the egg: the female finishes the courtship
            if (display >= displayTicks() && !dino.isMale()) {
                dino.spawnChildFromBreeding(server, partner);
                partner = null; // this goal ticks twice between two looks at canContinueToUse: without this there were now and then two eggs
            }
        }
    }

    @Nullable
    private BaseDinoEntity findPartner() {
        List<? extends BaseDinoEntity> near = dino.level().getNearbyEntities(BaseDinoEntity.class, PARTNER, dino,
                dino.getBoundingBox().inflate(16.0D));
        double best = Double.MAX_VALUE;
        BaseDinoEntity found = null;
        for (BaseDinoEntity other : near) {
            if (dino.canMate(other) && other.canMate(dino) && dino.distanceToSqr(other) < best) {
                found = other;
                best = dino.distanceToSqr(other);
            }
        }
        return found;
    }
}
