package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.genetics.DnaGenome;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * 2.0.23: ritual contests between adult males of the same species (fossil evidence: healed head-butt lesions on
 * pachycephalosaur domes, horn wounds on Triceratops, face bites on tyrannosaurs). The two face each other and
 * display (call, head up or horns down), then clash a few times without real damage. The weaker one (health,
 * aggression gene and luck) backs off; the winner calls. The one who starts it runs the contest; the rival follows.
 */
public class DinoDisputeGoal extends Goal {
    private static final int DISPLAY = 70;

    /** From middle to middle when both have the snout of the other one between their teeth (NewDinos.scars, measured on the Daspletosaurus). */
    private static final double GRIP = 6.6D;

    /** Side by side, head to tail, the club of each reaches the shoulder of the other (NewDinos.duels, measured on the Shunosaurus): distance and angle of the rival, counted from straight ahead to the left. */
    private static final double FLANK = 3.3D;
    private static final float ASIDE = 111.5F;
    private static final int SWING = 17;

    /** Face to face, neck beside neck, the rival a little to the left (NewDinos.smashes, measured on the Apatosaurus). */
    private static final double NECKS = 13.0D;
    private static final float NECKS_ASIDE = 10.6F;

    private final BaseDinoEntity dino;
    private int thud;
    private int ticks;
    private int clashes;
    private int shuffling;
    private int cracks;
    private boolean leader;
    @Nullable
    private Vec3 retreat;

    public DinoDisputeGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean able(BaseDinoEntity d) {
        return (d.isMale() || territorial(d)) && d.growth() >= 1.0F && !d.isDinoSleeping() && d.getTarget() == null && d.alarmTicks() <= 0
                && d.hunger() < 70.0F && !d.isInLove();
    }

    /** 2.0.58: lone predators of both sexes defend their area against their own sex. */
    private static boolean territorial(BaseDinoEntity d) {
        return d.temperament().hunts() && !d.temperament().groupLiving();
    }

    @Override
    public boolean canUse() {
        if (dino.socialKind() == BaseDinoEntity.SOCIAL_DISPUTE && dino.socialPartner() != null) {
            leader = false;
            return true;
        }
        if (dino.socialPartner() != null || dino.disputeCooldown() > 0 || !able(dino)) return false;
        if (dino.getRandom().nextInt(reducedTickDelay(territorial(dino) ? 400 : 2400)) != 0) return false;
        for (BaseDinoEntity rival : DinoSenses.mates(dino, 14.0D)) {
            if (able(rival) && rival.isMale() == dino.isMale() && rival.socialPartner() == null && rival.disputeCooldown() <= 0) {
                dino.setSocial(rival, BaseDinoEntity.SOCIAL_DISPUTE, true);
                rival.setSocial(dino, BaseDinoEntity.SOCIAL_DISPUTE, false);
                leader = true;
                return true;
            }
        }
        return false;
    }

    @Override
    public void start() {
        ticks = 0;
        clashes = 0;
        thud = 0;
        shuffling = 0;
        cracks = 0;
        retreat = null;
    }

    @Override
    public boolean canContinueToUse() {
        BaseDinoEntity rival = dino.socialPartner();
        if (retreat != null) return ticks < 120;
        return rival != null && rival.isAlive() && rival.socialPartner() == dino && ticks < 500 && !dino.isDinoSleeping()
                && dino.getTarget() == null;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        ticks++;
        if (retreat != null) {
            if (ticks % 20 == 1) dino.getNavigation().moveTo(retreat.x, retreat.y, retreat.z, DinoSpecies.STROLL_MULT * 2.0D);
            return;
        }
        BaseDinoEntity rival = dino.socialPartner();
        if (rival == null) return;
        dino.getLookControl().setLookAt(rival, 30.0F, 30.0F);
        boolean bites = NewDinos.scars(dino.speciesId());
        boolean duels = NewDinos.duels(dino.speciesId()) || necks();
        double face = bites ? GRIP + 0.2D : duels ? apart() * size() + 0.8D : Math.max(dino.getBbWidth() + 1.5D, NewDinos.noses(dino.speciesId()) * size());
        if (dino.distanceToSqr(rival) > face * face) {
            if (ticks % 10 == 1) dino.getNavigation().moveTo(rival, DinoSpecies.STROLL_MULT * 1.2D);
            return;
        }
        dino.getNavigation().stop();
        if (bites) stand(rival);
        if (duels && !beside(rival)) return;
        if (thud > 0 && --thud == 0) thud(rival);
        if (necks()) cracks = dino.dinoAction() == DinoAnimations.ACT_DISPLAY ? DinoWhip.crack(dino, cracks) : 0;
        if (!leader) {
            dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
            return;
        }
        // the leader runs the timing for both
        if (clashes == 0 && ticks < DISPLAY + 40) {
            dino.setDinoAction(DinoAnimations.ACT_DISPLAY);
            rival.setDinoAction(DinoAnimations.ACT_DISPLAY);
            if (ticks % 35 == 1) {
                dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
                dino.callSound();
            }
            if (ticks % 35 == 18) {
                rival.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
                rival.callSound();
            }
            if (ticks >= DISPLAY) clashes = 1;
            return;
        }
        if (ticks % (bites ? 40 : duels ? 46 : 25) == 0) {
            clash(rival);
            clashes++;
            if (clashes > 3 + dino.getRandom().nextInt(2)) decide(rival);
        }
    }

    /** Face to face at the length of two heads. */
    private void stand(BaseDinoEntity rival) {
        Vec3 to = rival.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F, 9.0F));
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        if (to.length() < GRIP - 0.2D) dino.setDeltaMovement(to.normalize().scale(-0.07D).add(0.0D, dino.getDeltaMovement().y, 0.0D));
    }

    private double size() {
        return dino.getAgeScale() * dino.getScale();
    }

    private boolean necks() {
        return NewDinos.smashes(dino.speciesId());
    }

    private double apart() {
        return necks() ? NECKS : FLANK;
    }

    /** Turns to the rival at the angle of the contest, and so does the rival: head to tail, or neck beside neck. False until it stands. */
    private boolean beside(BaseDinoEntity rival) {
        Vec3 to = rival.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        float yaw = (float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F + (necks() ? NECKS_ASIDE : ASIDE);
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 5.0F));
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        double off = to.length() - apart() * size();
        if (Math.abs(off) > 0.15D) dino.setDeltaMovement(to.normalize().scale(Mth.clamp(off, necks() ? -0.12D : -0.05D, 0.05D)).add(0.0D, dino.getDeltaMovement().y, 0.0D));
        boolean there = Math.abs(Mth.degreesDifference(dino.getYRot(), yaw)) < 12.0F && Math.abs(off) < 0.5D;
        if (!there && ticks < DISPLAY) ticks--; // the contest begins when both stand
        if (there || ++shuffling > 200) return true;
        return false;
    }

    /** The clubs, or the necks, land. */
    private void thud(BaseDinoEntity rival) {
        dino.playSound(SoundEvents.PLAYER_ATTACK_KNOCKBACK, 1.2F, 0.5F);
        dino.playSound(SoundEvents.BONE_BLOCK_HIT, 1.0F, 0.6F);
        if (!(dino.level() instanceof ServerLevel server)) return;
        if (necks()) {
            Vec3 mid = dino.position().add(rival.position()).scale(0.5D);
            dino.playSound(SoundEvents.RAVAGER_ATTACK, 1.0F, 0.5F);
            server.sendParticles(ParticleTypes.CRIT, mid.x, dino.getY() + 3.6D * size(), mid.z, 14, 0.5D, 0.3D, 0.5D, 0.2D);
            server.sendParticles(ParticleTypes.POOF, mid.x, dino.getY() + 3.4D * size(), mid.z, 5, 0.5D, 0.3D, 0.5D, 0.02D);
            return;
        }
        Vec3 mid = dino.position().add(rival.position()).scale(0.5D), along = Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(2.4D * size());
        for (int k = -1; k <= 1; k += 2) server.sendParticles(ParticleTypes.CRIT, mid.x + along.x * k, dino.getY() + 1.8D * size(), mid.z + along.z * k, 6, 0.2D, 0.2D, 0.2D, 0.1D);
    }

    private void clash(BaseDinoEntity rival) {
        if (NewDinos.duels(dino.speciesId()) || necks()) {
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            rival.setDinoAction(DinoAnimations.ACT_NONE);
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.HEADBUTT);
            rival.triggerAnim(DinoAnimations.ACTION, DinoAnimations.HEADBUTT);
            dino.playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 1.0F, 0.5F);
            thud = SWING;
            return;
        }
        if (NewDinos.scars(dino.speciesId())) { // they seize each other by the face and wrench (Brown, Currie and Therrien 2021)
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.HEADBUTT);
            rival.triggerAnim(DinoAnimations.ACTION, DinoAnimations.HEADBUTT);
            dino.playSound(SoundEvents.EVOKER_FANGS_ATTACK, 0.8F, 0.6F + dino.getRandom().nextFloat() * 0.2F);
            if (dino.level() instanceof ServerLevel server) {
                Vec3 mid = dino.position().add(rival.position()).scale(0.5D);
                server.sendParticles(ParticleTypes.CRIT, mid.x, mid.y + dino.getBbHeight() * 0.65D, mid.z, 6, 0.2D, 0.2D, 0.2D, 0.1D);
            }
            return;
        }
        // 2.0.62: Ankylosaurus rivals hit each other's flanks with the club (Arbour et al. 2022, on Zuul)
        boolean butt = dino.temperament().headButter(dino.speciesId()) && !"ankylosaurus".equals(dino.speciesId());
        String anim = butt ? DinoAnimations.HEADBUTT : DinoAnimations.ATTACK;
        dino.triggerAnim(DinoAnimations.ACTION, anim);
        rival.triggerAnim(DinoAnimations.ACTION, anim);
        dino.playSound(butt ? SoundEvents.GOAT_RAM_IMPACT : SoundEvents.PLAYER_ATTACK_WEAK, 1.0F, 0.6F + dino.getRandom().nextFloat() * 0.3F);
        // shove both apart a little: a test of strength, not a real fight
        Vec3 push = rival.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D).normalize().scale(0.25D);
        rival.push(push.x, 0.05D, push.z);
        dino.push(-push.x * 0.6D, 0.0D, -push.z * 0.6D);
        if (dino.level() instanceof ServerLevel server) {
            Vec3 mid = dino.position().add(rival.position()).scale(0.5D);
            server.sendParticles(ParticleTypes.CRIT, mid.x, mid.y + dino.getBbHeight() * 0.6D, mid.z, 6, 0.2D, 0.2D, 0.2D, 0.1D);
        }
    }

    private void decide(BaseDinoEntity rival) {
        float mine = dino.getHealth() + dino.gene(DnaGenome.GENE_AGGRESSION) * 0.2F + dino.getRandom().nextFloat() * 20.0F;
        float theirs = rival.getHealth() + rival.gene(DnaGenome.GENE_AGGRESSION) * 0.2F + rival.getRandom().nextFloat() * 20.0F;
        if (NewDinos.scars(dino.speciesId())) { // old fighters know the grip
            mine += dino.scars() * 5.0F;
            theirs += rival.scars() * 5.0F;
        }
        BaseDinoEntity loser = mine >= theirs ? rival : dino;
        BaseDinoEntity winner = loser == dino ? rival : dino;
        winner.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
        winner.callSound();
        loser.retreatFrom(winner.position());
        if (NewDinos.scars(dino.speciesId())) {
            loser.setScars(loser.scars() + 1);
            if (dino.getRandom().nextFloat() < 0.35F) winner.setScars(winner.scars() + 1); // it seldom ends without a mark for the winner too
        }
        winner.contestResult(true);
        loser.contestResult(false);
        if (territorial(loser)) loser.expel(winner.position(), 200); // the winner keeps the area
        dino.setDisputeCooldown(6000);
        rival.setDisputeCooldown(6000);
        rival.clearSocial();
        dino.clearSocial();
        if (loser == dino) {
            retreat = DefaultRandomPos.getPosAway(dino, 14, 5, winner.position());
            ticks = 0;
        } else {
            ticks = 9999; // done
        }
    }

    @Override
    public void stop() {
        BaseDinoEntity rival = dino.socialPartner();
        if (rival != null && rival.socialPartner() == dino) rival.clearSocial();
        dino.clearSocial();
        if (dino.dinoAction() == DinoAnimations.ACT_DISPLAY) dino.setDinoAction(DinoAnimations.ACT_NONE);
        retreat = null;
    }
}
