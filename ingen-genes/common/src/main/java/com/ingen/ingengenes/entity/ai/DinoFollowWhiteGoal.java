package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/** The young of a species with a white tail (NewDinos.flags) run after anything white: a player who holds white wool or a white banner leads them home. */
public class DinoFollowWhiteGoal extends Goal {
    public static final TagKey<Item> WHITE = TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "white_flags"));
    private static final double SEES = 14.0D;
    private static final double LOSES = 20.0D;

    private final BaseDinoEntity dino;
    @Nullable
    private Player player;

    public DinoFollowWhiteGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean ready() {
        return dino.growth() < 0.5F && !dino.isDinoSleeping() && dino.alarmTicks() <= 0 && !dino.isLeashed() && !dino.isPassenger();
    }

    private static boolean white(Player p) {
        return p.isAlive() && !p.isSpectator() && (p.getMainHandItem().is(WHITE) || p.getOffhandItem().is(WHITE));
    }

    @Override
    public boolean canUse() {
        if (!ready() || dino.getRandom().nextInt(reducedTickDelay(8)) != 0) return false;
        player = null;
        for (Player p : dino.level().getEntitiesOfClass(Player.class, dino.getBoundingBox().inflate(SEES, 6.0D, SEES), DinoFollowWhiteGoal::white)) {
            if ((player == null || dino.distanceToSqr(p) < dino.distanceToSqr(player)) && dino.getSensing().hasLineOfSight(p)) player = p;
        }
        return player != null;
    }

    @Override
    public boolean canContinueToUse() {
        return ready() && player != null && white(player) && dino.distanceToSqr(player) < LOSES * LOSES;
    }

    @Override
    public void tick() {
        if (player == null) return;
        dino.getLookControl().setLookAt(player, 30.0F, 30.0F);
        double d = dino.distanceToSqr(player);
        if (d < 5.0D) {
            dino.getNavigation().stop();
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            return;
        }
        boolean far = d > 20.0D;
        dino.setDinoAction(far ? DinoAnimations.ACT_FLAG : DinoAnimations.ACT_NONE); // hurrying after it, its own tail goes up
        dino.getNavigation().moveTo(player, far ? DinoSpecies.RUN_MULT * 0.6D : DinoSpecies.STROLL_MULT * 1.4D);
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_FLAG) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        player = null;
    }
}
