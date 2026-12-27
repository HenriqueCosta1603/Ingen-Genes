package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * The herd goes with the player who outblew its male (DinoBalloonGoal) for two minutes; each new blast of the horn makes it two minutes again. It ends
 * when the player hurts one of them or gets too far away. Danger, sleep and a mate come first.
 */
public class DinoBandGoal extends Goal {
    public static final int LASTS = 2400;
    private static final double HERD = 32.0D;
    private static final double LOSES = 64.0D;

    private final BaseDinoEntity dino;
    @Nullable
    private Player player;
    private int ticks;

    public DinoBandGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    /** All that see the end of the contest go with the winner. */
    static void gather(BaseDinoEntity dino, Player player) {
        dino.joinBand(player, LASTS);
        for (BaseDinoEntity m : DinoSenses.mates(dino, HERD)) if (!m.isLeashed()) m.joinBand(player, LASTS);
    }

    /** The player has hurt one of them: so much for the new leader. */
    public static void scatter(BaseDinoEntity dino, Player player) {
        for (BaseDinoEntity m : DinoSenses.mates(dino, HERD)) if (m.bandLeader() == player) m.leaveBand();
        dino.leaveBand();
    }

    private double near() {
        return 3.0D + dino.getBbWidth() * 2.0D + dino.getId() % 3; // not all on one spot
    }

    @Nullable
    private Player leader() {
        Player p = dino.bandLeader();
        if (p == null) return null;
        if (!p.isAlive() || p.isSpectator() || p.level() != dino.level() || dino.distanceToSqr(p) > LOSES * LOSES) {
            dino.leaveBand();
            return null;
        }
        if (DinoBalloonGoal.blows(p)) dino.joinBand(p, LASTS);
        return p;
    }

    private boolean ready() {
        return !dino.isDinoSleeping() && dino.alarmTicks() <= 0 && dino.getTarget() == null && !dino.isLeashed() && !dino.isPassenger() && !dino.isHeld() && !dino.isInLove()
                && !dino.starving();
    }

    @Override
    public boolean canUse() {
        player = leader();
        return player != null && ready() && dino.distanceToSqr(player) > near() * near();
    }

    @Override
    public boolean canContinueToUse() {
        return leader() == player && player != null && ready() && dino.distanceToSqr(player) > near() * near() * 0.7D;
    }

    @Override
    public void start() {
        ticks = 0;
        dino.setEatingFrom(null);
    }

    @Override
    public void tick() {
        if (player == null) return;
        dino.getLookControl().setLookAt(player, 20.0F, 30.0F);
        if (ticks++ % 5 != 0) return;
        double d = Math.sqrt(dino.distanceToSqr(player));
        dino.getNavigation().moveTo(player, DinoSpecies.STROLL_MULT * (d > near() * 2.0D ? 2.4D : 1.5D));
        if (ticks % 40 == 1 && dino.level() instanceof ServerLevel server) {
            server.sendParticles(ParticleTypes.NOTE, dino.getX(), dino.getY() + dino.getBbHeight() * 1.1D, dino.getZ(), 1, 0.3D, 0.1D, 0.3D, 1.0D);
        }
    }

    @Override
    public void stop() {
        dino.getNavigation().stop();
        player = null;
    }
}
