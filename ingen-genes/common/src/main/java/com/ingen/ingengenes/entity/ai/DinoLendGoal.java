package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Lends a player its wings (Yi qi, NewDinos.lends). For a spider eye it climbs on their back and stays for ten minutes; when they fall it climbs on their head and spreads its wings, and both glide
 * where the player looks, about three blocks far for every block down, and land unhurt. Sneaking in the air folds the wings; sneaking on the ground with a look at the sky sends it off.
 * The fall is stopped here, on the server; the glide itself is steered on the player's own client ({@link #steer}), as all movement of a player is.
 * Fact: wings of skin on a rod at the wrist (Xu et al. 2015), a poor glider that could not start from the ground (Dececchi et al. 2020). Guess: insects as food. That 380 grams would carry a player is made up.
 */
public class DinoLendGoal extends Goal {
    /** Ticks on the back, and the warning before the end. */
    private static final int STAY = 12000, WARN = 600;
    /** Blocks of free fall before the wings open. */
    private static final float DROP = 2.0F;
    /** Blocks per tick: the push forwards (half of it is left after the drag) the way down, and what holds that against gravity. */
    private static final double AHEAD = 0.60D, SINK = 0.13D, LIFT = 0.01D;

    private final BaseDinoEntity dino;
    @Nullable
    private Player host;
    private int ticks, left;
    private boolean open;

    public DinoLendGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    /** Whether it takes the spider eye. */
    public boolean offer(Player player) {
        if (host != null) return false;
        if (!player.getPassengers().isEmpty()) {
            player.displayClientMessage(Component.translatable("message.ingen_genes.lend.taken"), true);
            return false;
        }
        host = player;
        ticks = 0;
        left = STAY;
        dino.setDinoSleeping(false);
        dino.feed(20.0F);
        dino.playEatSound();
        return true;
    }

    private boolean riding() {
        return host != null && dino.getVehicle() == host;
    }

    @Override
    public boolean canUse() {
        return host != null && host.isAlive() && dino.isAlive() && !dino.isHeld() && host.level() == dino.level();
    }

    @Override
    public boolean canContinueToUse() {
        return canUse() && left > 0 && (riding() || ticks < 200 && dino.distanceTo(host) < 24.0F);
    }

    @Override
    public boolean isInterruptable() {
        return false;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        dino.getNavigation().stop();
        dino.setTarget(null);
    }

    @Override
    public void stop() {
        if (riding()) off();
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        host = null;
        open = false;
    }

    private void tell(String what) {
        if (host != null) host.displayClientMessage(Component.translatable("message.ingen_genes.lend." + what, dino.getDisplayName()), true);
    }

    @Override
    public void tick() {
        if (host == null) return;
        ticks++;
        if (!riding()) {
            dino.getLookControl().setLookAt(host);
            if (dino.distanceTo(host) < 1.7F) {
                if (!dino.startRiding(host, true)) left = 0;
                else {
                    dino.playSound(SoundEvents.PARROT_FLY, 0.6F, 1.1F);
                    dino.setDinoAction(DinoAnimations.ACT_PERCHED);
                    tell("up");
                }
            } else if (ticks % 5 == 1) dino.getNavigation().moveTo(host, DinoSpecies.STROLL_MULT * 3.0D);
            return;
        }
        left--;
        boolean air = !host.onGround() && !host.isInWater() && !host.isInLava() && !host.onClimbable() && !host.isPassenger() && !host.isFallFlying() && !host.getAbilities().flying && !host.isSleeping();
        boolean was = open;
        open = air && !host.isShiftKeyDown() && (open || host.fallDistance > DROP);
        if (open) host.resetFallDistance();
        if (open != was) dino.playSound(SoundEvents.PARROT_FLY, 0.9F, open ? 0.7F : 1.1F);
        dino.setDinoAction(open ? DinoAnimations.ACT_LIFT : DinoAnimations.ACT_PERCHED);
        if (left == WARN) tell("soon");
        if (host.onGround() && (left <= 1 || host.isShiftKeyDown() && host.getXRot() < -50.0F)) {
            tell("off");
            left = 0;
        } else if (left <= 1) left = 2; // not in the middle of the air
    }

    private void off() {
        Vec3 side = Vec3.directionFromRotation(0.0F, host == null ? 0.0F : host.getYRot() + 90.0F).scale(0.8D);
        dino.stopRiding();
        if (host == null) return;
        Vec3 at = host.position().add(side);
        if (!dino.level().noCollision(dino, dino.getDimensions(dino.getPose()).makeBoundingBox(at))) at = host.position();
        dino.moveTo(at.x, at.y, at.z, host.getYRot(), 0.0F);
        dino.resetFallDistance();
    }

    // ------------------------------------------------------------------ both sides
    /** Where it sits: behind the back, or on the head. From the feet of the player. */
    public static Vec3 seat(BaseDinoEntity dino, Player player) {
        boolean up = dino.dinoAction() == DinoAnimations.ACT_LIFT;
        Vec3 ahead = Vec3.directionFromRotation(0.0F, player.yBodyRot);
        return ahead.scale(up ? -0.04D : -0.30D).add(0.0D, (up ? 1.80D : 0.98D) * player.getBbHeight() / 1.8D, 0.0D);
    }

    /** On the player's own client, every tick while the wings are open. */
    public static void steer(BaseDinoEntity dino) {
        if (dino.dinoAction() != DinoAnimations.ACT_LIFT || !(dino.getVehicle() instanceof Player player) || !player.isLocalPlayer() || player.onGround() || player.isShiftKeyDown()) return;
        Vec3 v = player.getDeltaMovement(), to = Vec3.directionFromRotation(0.0F, player.getYRot()).scale(AHEAD);
        double y = v.y < -SINK ? Mth.lerp(0.35D, v.y, LIFT) : v.y;
        player.setDeltaMovement(Mth.lerp(0.18D, v.x, to.x), y, Mth.lerp(0.18D, v.z, to.z));
        player.resetFallDistance();
    }

    public static boolean carried(Entity e) {
        return e.getVehicle() instanceof Player;
    }
}
