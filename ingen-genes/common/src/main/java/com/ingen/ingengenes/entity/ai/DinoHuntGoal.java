package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.23: replaces the vanilla melee goal. How the dinosaur closes in depends on its hunting style:
 * <ul>
 *   <li>AMBUSH (T. rex, allosaurus, dilophosaurus, microraptor): creeps up crouched and slow, then a short burst;
 *       gives up quickly if the burst misses (heavy ambush predators cannot chase for long).</li>
 *   <li>PURSUIT (carnotaurus): straight, long chase.</li>
 *   <li>PACK (raptors, compys): calls the pack onto the same prey and each one comes in from a side.</li>
 *   <li>FISHER (spinosaurids, dimorphodon): short dashes at fish.</li>
 *   <li>slicers (Giganotosaurus): an ambush, one cut that bleeds, then they keep away until the prey is weaker.</li>
 *   <li>pouncers (Utahraptor): an ambush that ends in a long leap; the prey falls and is held down, by two if it is big.</li>
 *   <li>none (herbivores that stand their ground): a short defensive charge.</li>
 * </ul>
 */
public class DinoHuntGoal extends Goal {
    private enum Phase { STALK, CHASE, WAIT }

    private final BaseDinoEntity dino;
    private Phase phase = Phase.CHASE;
    private int chaseTicks;
    private int burstTicks;
    private int attackCooldown;
    private int repath;
    private boolean gaveUp;
    /** Ticks behind a herd that does not tire. */
    private int tired;
    /** 2.0.57: ticks until the bite that is already being played lands (0 = none). */
    private int biteIn;

    /** Slicers (NewDinos.slashes): how long they still keep away from the wounded prey. */
    private int waitTicks;

    /** 2.0.61: when the jaws close in the attack animation of each species (gen_theropods61.py, gen_herbivores62.py and gen_light63.py print it). */
    private static int biteTicks(String species) {
        NewDinos.NewDino d = NewDinos.get(species);
        if (d != null) return d.strikeTick;
        return switch (species) {
            case "brachiosaurus", "diplodocus" -> 10;
            case "tyrannosaurus", "allosaurus", "spinosaurus", "stegosaurus", "ankylosaurus" -> 8;
            case "parasaurolophus", "iguanodon" -> 7;
            case "baryonyx", "triceratops", "gallimimus", "pachycephalosaurus" -> 6;
            case "dilophosaurus" -> 5;
            default -> 4;
        };
    }

    /** 2.0.62: a tail swing or a stamp takes longer than a bite; the next one waits until it is over. */
    private static int pause(String species) {
        NewDinos.NewDino d = NewDinos.get(species);
        if (d != null) return d.strikePause;
        return switch (species) {
            case "brachiosaurus", "diplodocus" -> 28;
            case "stegosaurus", "ankylosaurus" -> 24;
            default -> 20;
        };
    }

    /** 2.0.57: raptor prey restraint (Fowler et al. 2011): leaps on the prey and holds it down with the sickle claws. */
    private int leapCooldown;
    private int leaping;
    private int pinTicks;
    /** 2.0.57: the animal being hunted; the target selector forgets a dead target before stop() runs. */
    private LivingEntity prey;

    public DinoHuntGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private DinoTemperament.Hunt style() {
        return dino.temperament().hunt();
    }

    @Override
    public boolean canUse() {
        LivingEntity target = dino.getTarget();
        if (target != null && !target.isAlive()) {
            dino.setTarget(null); // a target given by a pack mate is nobody else's to clear: it would stare at the place for ever
            return false;
        }
        if (dino.growth() < 0.5F && !dino.temperament().hunts()) return false;
        if (target instanceof BaseDinoEntity o && !dino.temperament().hunts() && o.expelledTicks() > 0 && (dino.distanceToSqr(o) > 36.0D || NewDinos.shears(dino.speciesId()))) return false;
        if (target != null && dino.temperament().hunts() && dino.huntCooldown() > 0 && dino.getLastHurtByMob() != target) {
            dino.setTarget(null); // still resting from the last hunt: with a target it may not chase it would only stand and stare
            return false;
        }
        return target != null && target.isAlive() && !dino.isDinoSleeping() && dino.expelledTicks() <= 0
                && (dino.huntCooldown() <= 0 || dino.getLastHurtByMob() == target) // it can always fight back
                && !(target instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    @Override
    public boolean canContinueToUse() {
        LivingEntity target = dino.getTarget();
        if (gaveUp || target == null || !target.isAlive() || dino.isDinoSleeping()) return false;
        if (target instanceof Player p && (p.isCreative() || p.isSpectator())) return false;
        if (dino.decoy() != null) return true;
        double follow = dino.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.FOLLOW_RANGE) * 1.5D;
        return dino.distanceToSqr(target) < follow * follow;
    }

    @Override
    public void start() {
        chaseTicks = 0;
        burstTicks = 0;
        repath = 0;
        gaveUp = false;
        tired = 0;
        biteIn = 0;
        leaping = 0;
        pinTicks = 0;
        LivingEntity target = dino.getTarget();
        prey = target;
        double burst = burstDistance();
        phase = style() == DinoTemperament.Hunt.AMBUSH && target != null && dino.distanceToSqr(target) > burst * burst
                && !(dino.getLastHurtByMob() == target) && !(dino.drive() != null && dino.drive().against(target)) ? Phase.STALK : Phase.CHASE;
        dino.setAggressive(phase == Phase.CHASE);
        if (target != null && pouncer()) { // its mate creeps up as well, without a sound
            for (BaseDinoEntity mate : DinoSenses.mates(dino, 20.0D)) {
                if (mate.getTarget() == null && mate.huntCooldown() <= 0 && !mate.isDinoSleeping() && mate.growth() >= 0.5F) mate.setTarget(target);
            }
        }
        if (target != null && (style() == DinoTemperament.Hunt.PACK || slicer() && (!(target instanceof BaseDinoEntity o) || o.bodyMass() > dino.bodyMass() * 0.8D))) {
            // the one who found the prey calls the pack
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            dino.callSound();
            for (BaseDinoEntity mate : DinoSenses.mates(dino, 16.0D)) {
                if (mate.getTarget() == null && mate.huntCooldown() <= 0 && !mate.isDinoSleeping() && mate.growth() >= 0.35F) {
                    mate.setTarget(target);
                }
            }
        }
    }

    /** 2.0.75: runs on when others have long given up. */
    private int stamina() {
        return dino.hasGene(com.ingen.ingengenes.genetics.ExtraGene.OSTRICH_STAMINA) || dino.hasGene(com.ingen.ingengenes.genetics.ExtraGene.GIRAFFE_HEART) ? 2 : 1;
    }

    private double burstDistance() {
        return 5.0D + dino.getBbWidth() * 1.5D;
    }

    @Override
    public void stop() {
        if (prey != null && prey.isDeadOrDying() && dino.distanceToSqr(prey) < 400.0D && dino.temperament().hunts()) {
            dino.onKill(prey);
        }
        prey = null;
        dino.lose(null);
        if (gaveUp) {
            if (tired > 60) dino.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, 200, 1, false, false)); // out of breath
            dino.setTarget(null);
            dino.setHuntCooldown(400 + dino.getRandom().nextInt(400));
        }
        dino.setAggressive(false);
        if (dino.dinoAction() == DinoAnimations.ACT_STALK || dino.dinoAction() == DinoAnimations.ACT_PIN
                || dino.dinoAction() == DinoAnimations.ACT_ALERT) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        LivingEntity target = dino.getTarget();
        if (target == null) return;
        prey = target;
        if (dino.isHeld()) { // lies under the hunter
            biteIn = 0;
            return;
        }
        if (dino.hoist().active() || dino.hook().active() || dino.wrest().active()) { // has something in its jaws
            biteIn = 0;
            burstTicks = 0;
            repath = 0;
            dino.getNavigation().stop();
            return;
        }
        if (dino.decoy() != null) { // the white tail went out before its eyes
            biteIn = 0;
            repath = 0;
            if (DinoFlagGoal.search(dino)) gaveUp = true;
            return;
        }
        dino.getLookControl().setLookAt(target, 30.0F, 30.0F);
        if (dino.isAwed() && pinTicks == 0 && leaping == 0) { // the prey shows its sail: is it really that big?
            biteIn = 0;
            repath = 0;
            dino.getNavigation().stop();
            dino.setDinoAction(DinoAnimations.ACT_ALERT);
            return;
        }
        if (dino.dinoAction() == DinoAnimations.ACT_ALERT) dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (dino.gagged() && pinTicks == 0 && leaping == 0) { // caught the tail: a mouthful of down instead of meat
            biteIn = 0;
            repath = 0;
            dino.getNavigation().stop();
            return;
        }
        double dist = dino.distanceToSqr(target);
        chaseTicks++;
        if (attackCooldown > 0) attackCooldown--;
        if (leapCooldown > 0) leapCooldown--;
        if (biteIn > 0 && --biteIn == 0) {
            if (inReach(target, 1.5D)) {
                dino.swing(InteractionHand.MAIN_HAND);
                if (dino.doHurtTarget(target)) {
                    if (slicer()) cut(target);
                    if (NewDinos.smashes(dino.speciesId())) DinoWhip.floor(dino, target);
                    if (dino.hook().begin(target)) return;
                }
            }
            if (NewDinos.treads(dino.speciesId())) dino.tread().stomp(target);
            if (!target.isAlive()) return;
        }
        // 2.0.59: not worth it any more - badly hurt, or the herd closed its ranks around the prey
        if (target instanceof BaseDinoEntity other && dino.temperament().hunts() && pinTicks == 0 && leaping == 0) {
            // alone, a nearly dead prey is worth finishing; with its herd hitting back it is not
            boolean hurt = dino.hurtTime > 0 && DinoSenses.guarded(other) ? dino.getHealth() < dino.getMaxHealth() * 0.65F
                    : dino.getHealth() < dino.getMaxHealth() * 0.35F && target.getHealth() > dino.getHealth() * 0.5F;
            if (dino.cornered() || DinoSenses.outweighs(dino, other)) hurt = false; // 2.0.61
            if (hurt || chaseTicks % 20 == 0 && dino.getLastHurtByMob() != target && !(slicer() && bleeds(target)) && !(dino.relay() != null && dino.relay().against(target)) && !(NewDinos.devours(dino.speciesId()) && other.getType() == dino.getType()) && !DinoSenses.isPrey(dino, other)) {
                gaveUp = true;
                if (hurt || dist < 225.0D && DinoSenses.guarded(other)) dino.expel(target.position(), 160);
                return;
            }
        }
        if (leapsAndPins() && leapOrPin(target, dist)) return;

        if (phase == Phase.WAIT && keepAway(target, dist)) return;

        double speed = DinoSpecies.RUN_MULT;
        Vec3 goal = target.position();
        boolean flank = false;
        switch (style()) {
            case AMBUSH -> {
                if (phase == Phase.STALK) {
                    dino.setDinoAction(DinoAnimations.ACT_STALK);
                    speed = DinoSpecies.STROLL_MULT * (slicer() || NewDinos.hooks(dino.speciesId()) ? 1.5D : 0.8D); // long legs: as fast as its creeping step really is
                    double burst = burstDistance();
                    if (dist < burst * burst || chaseTicks > 500 || dino.hurtTime > 0 || slicer() && bleeds(target)) { // or its partner has struck already
                        phase = Phase.CHASE;
                        dino.setDinoAction(DinoAnimations.ACT_NONE);
                        dino.setAggressive(true);
                        repath = 0;
                    }
                } else {
                    speed = DinoSpecies.RUN_MULT;
                    burstTicks++;
                    if (burstTicks > (dino.isWarm() ? 160 : 100) * stamina() && !dino.isWithinMeleeAttackRange(target)) {
                        if (pouncer() && mateOn(target)) burstTicks = 0; // does not leave its mate alone with the prey
                        else gaveUp = true;
                    }
                }
            }
            case PURSUIT -> {
                if (chaseTicks > 600 * stamina()) gaveUp = true;
            }
            case PACK -> {
                speed = DinoSpecies.RUN_MULT * 0.95D;
                if (dist > 36.0D) {
                    // come in from a side: each pack member keeps its own flank (by entity id)
                    Vec3 toTarget = target.position().subtract(dino.position());
                    Vec3 side = new Vec3(-toTarget.z, 0.0D, toTarget.x).normalize().scale((dino.getId() % 2 == 0 ? 1 : -1) * 4.0D);
                    goal = target.position().add(side);
                    flank = true;
                }
                if (chaseTicks > 500 * stamina()) gaveUp = true;
            }
            case FISHER -> {
                speed = DinoSpecies.RUN_MULT * 0.9D;
                if (chaseTicks > 260) gaveUp = true;
            }
            default -> {
                // defensive charge of a herbivore: short, then back to the herd
                if (chaseTicks > 300 || dist > 400.0D) gaveUp = true;
                // 2.0.59: the predator is running away, that is all it wanted
                if (dist > 36.0D && target instanceof BaseDinoEntity o && o.expelledTicks() > 0) gaveUp = true;
            }
        }
        if (phase == Phase.CHASE && dino.temperament().hunts() && target instanceof BaseDinoEntity o && o.outlasts()) {
            tired++; // the sprint is the hunter's, the long run is the herd's (DinoStampedeGoal)
            if (stamina() > 1 && chaseTicks % 2 == 0) tired--;
            if (tired > 60) speed *= Math.max(0.7D, 1.0D - (tired - 60) * 0.004D);
            if (tired > 200) gaveUp = true;
        }
        if (target instanceof BaseDinoEntity o && o.isBait() && dino.temperament().hunts() && dist > 9.0D) { // lame, it seems: no need to hurry
            if (phase == Phase.STALK) {
                phase = Phase.CHASE;
                dino.setDinoAction(DinoAnimations.ACT_NONE);
            }
            speed = DinoFeignGoal.trot(dino, o);
            burstTicks = 0;
            gaveUp = false;
            dino.setAggressive(false);
        }
        if (dino.relay() != null && dino.relay().against(target)) speed *= dino.relay().pace(dino);
        if (biteIn > 0 && style() == DinoTemperament.Hunt.NONE) {
            dino.getNavigation().stop(); // 2.0.62: stands firm for the horns, the tail or the hooves
            repath = 0;
        } else if (--repath <= 0) {
            repath = phase == Phase.STALK ? 10 : 6;
            if (!flank) {
                dino.getNavigation().moveTo(target, speed);
            } else {
                dino.getNavigation().moveTo(goal.x, goal.y, goal.z, speed);
            }
        }
        if (attackCooldown <= 0 && inReach(target, 1.0D) && dino.getSensing().hasLineOfSight(target)) {
            attackCooldown = pause(dino.speciesId());
            if (phase == Phase.STALK) {
                phase = Phase.CHASE;
                dino.setDinoAction(DinoAnimations.ACT_NONE);
            }
            if (!dino.hoist().begin(target) && !dino.wrest().begin(target)) bite();
        }
    }

    /** 2.0.61: the big ones need longer to strike, so they begin sooner and throw the neck forward after the prey. */
    private boolean inReach(LivingEntity target, double lunge) {
        if (dino.isWithinMeleeAttackRange(target)) return true;
        if (biteTicks(dino.speciesId()) <= 4) return false;
        double more = 0.8D + dino.getBbWidth() * 0.35D * lunge;
        return dino.getBoundingBox().inflate(more, 0.0D, more).intersects(target.getBoundingBox());
    }

    private void bite() {
        dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        biteIn = biteTicks(dino.speciesId());
    }

    private boolean slicer() {
        return NewDinos.slashes(dino.speciesId()) && dino.growth() >= 0.5F;
    }

    private static net.minecraft.core.Holder<net.minecraft.world.effect.MobEffect> bleeding() {
        return net.minecraft.core.registries.BuiltInRegistries.MOB_EFFECT.wrapAsHolder(com.ingen.ingengenes.registry.ModRegistries.BLEEDING.get());
    }

    private static boolean bleeds(LivingEntity e) {
        return e.hasEffect(bleeding());
    }

    /** The wound bleeds; from big prey the hunter then steps back, instead of trading blows with it. */
    private void cut(LivingEntity target) {
        if (!com.ingen.ingengenes.effect.BleedingEffect.canBleed(target)) return;
        net.minecraft.world.effect.MobEffectInstance old = target.getEffect(bleeding());
        target.addEffect(new net.minecraft.world.effect.MobEffectInstance(bleeding(), 300, old == null ? 0 : Math.min(2, old.getAmplifier() + 1)), dino);
        if (target.isAlive() && target instanceof BaseDinoEntity big && big.bodyMass() > dino.bodyMass() * 0.25D) {
            phase = Phase.WAIT;
            waitTicks = 70 + dino.getRandom().nextInt(40);
            repath = 0;
        }
    }

    /** Circles at a distance with its eyes on the prey. False when it is time for the next bite. */
    private boolean keepAway(LivingEntity target, double dist) {
        double near = 5.0D + (dino.getBbWidth() + target.getBbWidth()) * 0.8D;
        // caught by the prey, or the prey is about to fall: no more waiting
        if (--waitTicks <= 0 || dino.hurtTime > 0 && waitTicks < 30 || target.getHealth() < target.getMaxHealth() * 0.15F) {
            phase = Phase.CHASE;
            burstTicks = 0;
            repath = 0;
            return false;
        }
        if (--repath <= 0) {
            repath = 10;
            Vec3 away = dino.position().subtract(target.position()).multiply(1.0D, 0.0D, 1.0D);
            if (away.lengthSqr() < 0.01D) away = new Vec3(1.0D, 0.0D, 0.0D);
            Vec3 side = away.normalize().yRot((dino.getId() % 2 == 0 ? 1 : -1) * 0.5F);
            Vec3 to = target.position().add(side.scale(near + 2.0D));
            dino.getNavigation().moveTo(to.x, to.y, to.z, dist < near * near || dist > (near + 7.0D) * (near + 7.0D) ? DinoSpecies.RUN_MULT : DinoSpecies.STROLL_MULT); // a prey that runs is followed
        }
        return true;
    }

    private boolean pouncer() {
        return NewDinos.pounces(dino.speciesId());
    }

    private boolean mateOn(LivingEntity target) {
        for (BaseDinoEntity mate : DinoSenses.mates(dino, 20.0D)) {
            if (mate.getTarget() == target && mate.huntCooldown() <= 0 && mate.distanceToSqr(target) < 36.0D) return true;
        }
        return false;
    }

    /** Heaviest prey (kg) it can keep on the ground: 1.5 times its own mass, and as much again for each mate that is on it too. */
    private double holds(LivingEntity target) {
        double k = 1.5D;
        if (pouncer()) {
            for (BaseDinoEntity mate : DinoSenses.mates(dino, 10.0D)) {
                if (mate.getTarget() == target && mate.growth() >= 0.5F && mate.distanceToSqr(target) < 81.0D) k += 1.5D;
            }
        }
        return dino.bodyMass() * k;
    }

    private boolean leapsAndPins() {
        // 2.0.61: also the Velociraptor, found locked in combat with a Protoceratops
        return (pouncer() || "deinonychus".equals(dino.speciesId()) || "velociraptor".equals(dino.speciesId())) && dino.growth() >= 0.5F;
    }

    /** Melee range ignores the height, so a raptor in the air would fly over a small animal without touching it. */
    private boolean onTopOf(LivingEntity target) {
        return dino.getBoundingBox().inflate(0.7D, 1.5D, 0.7D).intersects(target.getBoundingBox());
    }

    /** True while the leap or the hold is in charge of the body. */
    private boolean leapOrPin(LivingEntity target, double dist) {
        if (pinTicks > 0) {
            pinTicks--;
            dino.getNavigation().stop();
            boolean held = dino.isWithinMeleeAttackRange(target) || onTopOf(target);
            // a blow from outside, or from a player who fights back, may shake it off
            if (pouncer() && dino.hurtTime > 0 && dino.hurtTime == dino.hurtDuration - 1 && dino.getRandom().nextInt(5) < 2) held = false;
            if (dino.dinoAction() != DinoAnimations.ACT_PIN) dino.setDinoAction(DinoAnimations.ACT_PIN); // being hit resets it
            if (held) {
                target.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                        net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, 10, 5, false, false), dino);
                if (pouncer() && target instanceof BaseDinoEntity down) down.hold(5);
                if (pinTicks % (pouncer() ? 30 : 20) == 10 && biteIn == 0) {
                    dino.swing(InteractionHand.MAIN_HAND);
                    dino.doHurtTarget(target);
                }
            }
            if (!held || pinTicks == 0 || !target.isAlive()) {
                pinTicks = 0;
                dino.setDinoAction(DinoAnimations.ACT_NONE);
                attackCooldown = 10;
            }
            return true;
        }
        if (leaping > 0) {
            leaping--;
            if (leaping < 18 && onTopOf(target)) {
                leaping = 0;
                if (DinoSweepGoal.spikes(target, dino)) {
                    attackCooldown = 40;
                    return true;
                }
                double prey = target instanceof BaseDinoEntity other ? other.bodyMass()
                        : 130.0D * target.getBbWidth() * target.getBbWidth() * target.getBbHeight();
                // only prey of about its own size can be held down; it falls before it can cry out or bite back
                if (pouncer() && prey <= holds(target)) knockDown(target);
                dino.swing(InteractionHand.MAIN_HAND);
                dino.doHurtTarget(target);
                if (target.isAlive() && prey <= holds(target)) {
                    pinTicks = pouncer() ? 90 : 60;
                    dino.setDeltaMovement(dino.getDeltaMovement().x * 0.2D, -0.3D, dino.getDeltaMovement().z * 0.2D);
                    dino.setDinoAction(DinoAnimations.ACT_PIN);
                }
                attackCooldown = 15;
            } else if (leaping < 14 && dino.onGround()) {
                leaping = 0; // missed
            }
            return true;
        }
        if (leapCooldown <= 0 && dino.onGround() && !dino.isInWater() && dist > 6.0D && dist < (pouncer() ? 64.0D : 25.0D)
                && Math.abs(target.getY() - dino.getY()) < 2.0D && dino.getSensing().hasLineOfSight(target)) {
            Vec3 to = target.position().add(target.getDeltaMovement().scale(9.0D)).subtract(dino.position());
            Vec3 flat = new Vec3(to.x, 0.0D, to.z);
            double power = pouncer() ? Math.min(1.4D, flat.length() * 0.18D) : Math.min(1.1D, flat.length() * 0.22D);
            Vec3 jump = flat.normalize().scale(power);
            dino.getNavigation().stop();
            dino.setDeltaMovement(jump.x, 0.42D, jump.z);
            dino.hasImpulse = true;
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.LEAP);
            leaping = 20;
            leapCooldown = pouncer() ? 160 : 100;
            return true;
        }
        return false;
    }

    /** The weight of the hunter lands on the prey: it goes down in a cloud of dust. */
    private void knockDown(LivingEntity target) {
        if (target instanceof BaseDinoEntity down) down.hold(10);
        target.setDeltaMovement(dino.getDeltaMovement().multiply(0.25D, 0.0D, 0.25D));
        dino.playSound(net.minecraft.sounds.SoundEvents.PLAYER_ATTACK_KNOCKBACK, 1.0F, 0.6F);
        if (dino.level() instanceof net.minecraft.server.level.ServerLevel server) {
            net.minecraft.world.level.block.state.BlockState ground = server.getBlockState(target.getOnPos());
            if (!ground.isAir()) {
                double r = target.getBbWidth() * 0.6D;
                server.sendParticles(new net.minecraft.core.particles.BlockParticleOption(net.minecraft.core.particles.ParticleTypes.BLOCK, ground),
                        target.getX(), target.getY() + 0.1D, target.getZ(), 30, r, 0.1D, r, 0.15D);
            }
        }
    }
}
