package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.effect.BleedingEffect;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.registry.ModRegistries;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

/**
 * The grip of the Acrocanthosaurus (NewDinos.hooks). Senter and Robins (2005) moved the bones of its arm by hand: it could not reach
 * forward for prey, but it bent hard and its curved claws pointed back at the chest. So the jaws catch first, then the claws hook in,
 * and prey that struggles drives them deeper itself. Here a landed bite turns into that grip:
 * prey of up to half its own mass is held under the chest, bigger prey is clung to from the side while it drags the hunter along.
 * Prey that keeps still loses little; every struggle wounds it and makes it bleed, but it is also the only way to tear loose.
 */
public final class DinoHook {
    /** Shares of the hunter's own mass: held under the chest, clung to. */
    private static final double UNDER_CHEST = 0.5D;
    private static final double CLINGS_TO = 4.0D;
    /** Below this many kg a bite is enough. */
    private static final double WORTH_IT = 40.0D;
    private static final int HOLD_TICKS = 120;
    private static final int CLING_TICKS = 160;
    private static final int PAUSE = 160;
    /** Middle of the prey under the chest in the "hook" clip, blocks ahead of the feet of an adult (measured on the model). */
    private static final double SPOT = 2.9D;
    /** From the feet to the claws in the "cling" clip. */
    private static final double REACH = 2.6D;

    private final BaseDinoEntity dino;
    @Nullable
    private LivingEntity prey;
    private boolean clings;
    private int left;
    private int readyAt;
    /** Ticks until the next wound by struggling can follow. */
    private int calm;
    /** Where it hangs on the prey: angle from the direction the prey faces. */
    private float side;

    public DinoHook(BaseDinoEntity dino) {
        this.dino = dino;
    }

    public boolean active() {
        return prey != null;
    }

    private boolean fit() {
        return NewDinos.hooks(dino.speciesId()) && dino.growth() >= 0.8F && dino.isAlive() && !dino.isInWater() && !dino.isHeld() && !dino.isPassenger() && dino.onGround();
    }

    /** After a bite that landed: true if it holds on. */
    public boolean begin(LivingEntity target) {
        if (prey != null || dino.tickCount < readyAt || !fit() || !target.isAlive() || target.isPassenger() || !dino.inFront(target.position(), 110.0F)) return false;
        double mass = DinoClampGoal.mass(target), own = dino.bodyMass();
        if (mass < WORTH_IT || mass > own * CLINGS_TO || target instanceof BaseDinoEntity o && o.isDinoFlying()) return false;
        prey = target;
        clings = mass > own * UNDER_CHEST;
        left = clings ? CLING_TICKS : HOLD_TICKS;
        calm = 15;
        Vec3 from = dino.position().subtract(target.position());
        float at = Mth.wrapDegrees((float) (Mth.atan2(from.z, from.x) * Mth.RAD_TO_DEG) - 90.0F - target.yBodyRot);
        side = (at < 0.0F ? -1.0F : 1.0F) * Mth.clamp(Math.abs(at), 70.0F, 125.0F); // on the flank, never in front of the head or behind the tail
        dino.getNavigation().stop();
        dino.setAggressive(false);
        dino.setDinoAction(pose());
        dino.playSound(SoundEvents.EVOKER_FANGS_ATTACK, 1.0F, 0.6F);
        return true;
    }

    private int pose() {
        return clings ? DinoAnimations.ACT_CLING : DinoAnimations.ACT_HOOK;
    }

    private double size() {
        return dino.getAgeScale() * dino.getScale();
    }

    /** Every tick on the server. */
    public void tick() {
        if (prey == null) {
            if (posed()) dino.setDinoAction(DinoAnimations.ACT_NONE); // the world was closed in the middle of it
            return;
        }
        if (!dino.isAlive() || dino.isDinoSleeping() || dino.isInWater() || dino.isHeld() || !prey.isAlive() || prey.isRemoved() || prey.level() != dino.level()
                || prey instanceof Player p && (p.isCreative() || p.isSpectator()) || --left <= 0 || far()) {
            letGo();
            return;
        }
        dino.getNavigation().stop();
        if (dino.dinoAction() != pose()) dino.setDinoAction(pose());
        if (calm > 0) calm--;
        // a blow from the prey or from outside may break the grip
        if (dino.hurtTime > 0 && dino.hurtTime == dino.hurtDuration - 1 && dino.getRandom().nextInt(clings ? 4 : 6) == 0) {
            letGo();
            return;
        }
        if (clings) cling();
        else hold();
        if (prey != null && left % 40 == 20) { // the jaws shift their grip
            dino.playSound(SoundEvents.FOX_BITE, 1.0F, 0.5F);
            wound(clings ? 0.35F : 0.25F);
        }
    }

    private boolean posed() {
        return dino.dinoAction() == DinoAnimations.ACT_HOOK || dino.dinoAction() == DinoAnimations.ACT_CLING;
    }

    private boolean far() {
        double r = spot() + prey.getBbWidth() * 0.5D + 3.0D, dx = dino.getX() - prey.getX(), dz = dino.getZ() - prey.getZ();
        return dx * dx + dz * dz > r * r || Math.abs(prey.getY() - dino.getY()) > 4.0D;
    }

    private double spot() {
        return (clings ? REACH : SPOT) * size();
    }

    private void hold() {
        turnTo(prey.position(), 4.0F);
        Vec3 ahead = Vec3.directionFromRotation(0.0F, dino.getYRot());
        Vec3 pull = dino.position().add(ahead.scale(spot())).subtract(prey.position()).multiply(1.0D, 0.0D, 1.0D);
        dino.setDeltaMovement(0.0D, Math.min(0.0D, dino.getDeltaMovement().y), 0.0D);
        boolean moved;
        if (prey instanceof Player p) { // it feels every step the player tries to take; one who crouches keeps still
            slow(2);
            moved = !p.isShiftKeyDown() && pull.lengthSqr() > 0.01D && left < HOLD_TICKS - 15;
        } else {
            if (prey instanceof BaseDinoEntity down) down.hold(4);
            slow(6);
            moved = calm == 0 && dino.getRandom().nextInt(12) == 0;
        }
        if (pull.lengthSqr() > 0.01D) {
            double k = Math.min(0.35D, 0.6D / pull.length());
            prey.setDeltaMovement(pull.x * k, Math.min(0.0D, prey.getDeltaMovement().y), pull.z * k);
            prey.hurtMarked = true;
        }
        if (moved) struggle(14);
    }

    private void cling() {
        double angle = (prey.yBodyRot + side) * Mth.DEG_TO_RAD, r = spot() + prey.getBbWidth() * 0.5D;
        Vec3 to = prey.position().add(-Math.sin(angle) * r, 0.0D, Math.cos(angle) * r).subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        turnTo(prey.position(), 10.0F);
        double k = to.length() < 0.05D ? 0.0D : Math.min(0.5D, 0.6D / to.length());
        dino.setDeltaMovement(to.x * k, dino.getDeltaMovement().y, to.z * k);
        slow(2); // six tonnes hang on it
        double dx = prey.getX() - prey.xOld, dz = prey.getZ() - prey.zOld;
        if (dx * dx + dz * dz > 0.0009D) struggle(30); // each step pulls at the claws
    }

    private void slow(int strength) {
        prey.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 6, strength, false, false), dino);
    }

    /** It drives the claws deeper itself, but now and then it tears loose. */
    private void struggle(int chance) {
        if (calm > 0) return;
        calm = 16;
        wound(0.2F);
        if (!prey.isAlive()) return;
        if (BleedingEffect.canBleed(prey)) {
            Holder<MobEffect> bleeding = BuiltInRegistries.MOB_EFFECT.wrapAsHolder(ModRegistries.BLEEDING.get());
            MobEffectInstance old = prey.getEffect(bleeding);
            prey.addEffect(new MobEffectInstance(bleeding, 200, old == null ? 0 : Math.min(2, old.getAmplifier() + 1)), dino);
        }
        if (dino.getRandom().nextInt(chance) == 0) letGo();
    }

    private void wound(float part) {
        prey.hurt(dino.damageSources().mobAttack(dino), (float) dino.getAttributeValue(Attributes.ATTACK_DAMAGE) * part);
    }

    private void letGo() {
        prey = null;
        readyAt = dino.tickCount + PAUSE;
        if (posed()) dino.setDinoAction(DinoAnimations.ACT_NONE);
    }

    private void turnTo(Vec3 to, float step) {
        float yaw = (float) (Mth.atan2(to.z - dino.getZ(), to.x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, step));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
    }
}
