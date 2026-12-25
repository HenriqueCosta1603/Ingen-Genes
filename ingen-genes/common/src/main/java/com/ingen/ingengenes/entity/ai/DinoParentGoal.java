package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * 2.0.23: hatchlings follow their mother (matched by the lineage written into the egg) or, if she is gone, the
 * closest adult of their species, like young ornithopods in a Maiasaura colony. Adults defend hatchlings: see
 * BaseDinoEntity#alertGroup.
 */
public class DinoParentGoal extends Goal {
    private final BaseDinoEntity dino;
    @Nullable
    private BaseDinoEntity parent;
    private int repath;

    public DinoParentGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE));
    }

    private double close() {
        double r = (parent != null ? parent.getBbWidth() : 1.0D) + 2.5D;
        return r * r;
    }

    @Override
    public boolean canUse() {
        if (dino.growth() >= 0.5F || dino.isDinoSleeping() || dino.alarmTicks() > 0) return false;
        if (dino.getRandom().nextInt(reducedTickDelay(20)) != 0) return false;
        String mother = dino.lineage()[0];
        BaseDinoEntity best = null;
        double bestDist = Double.MAX_VALUE;
        for (BaseDinoEntity m : DinoSenses.mates(dino, 24.0D)) {
            if (m.growth() < 1.0F) continue;
            double d = dino.distanceToSqr(m);
            if (!mother.isEmpty() && mother.equals(m.lineageName())) d *= 0.01D; // mum first
            if (d < bestDist) {
                best = m;
                bestDist = d;
            }
        }
        parent = best;
        return parent != null && dino.distanceToSqr(parent) > close() && !mealNearParent();
    }

    @Override
    public boolean canContinueToUse() {
        return parent != null && parent.isAlive() && dino.distanceToSqr(parent) > close() * 0.5D
                && dino.distanceToSqr(parent) < 1024.0D && !dino.isDinoSleeping()
                && !(dino.tickCount % 10 == 0 && mealNearParent());
    }

    /** Hungry, with something to eat lying in sight of the parent: it eats first (DinoEatGoal). Beside a giant the food is often further off than it would stray. */
    private boolean mealNearParent() {
        return parent != null && dino.hunger() >= 35.0F && dino.distanceToSqr(parent) < 196.0D
                && !dino.level().getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, dino.getBoundingBox().inflate(10.0D, 3.0D, 10.0D),
                        e -> e.isAlive() && dino.isFood(e.getItem())).isEmpty();
    }

    @Override
    public void start() {
        repath = 0;
    }

    @Override
    public void tick() {
        if (parent != null && --repath <= 0) {
            repath = 10;
            dino.getNavigation().moveTo(parent, 1.1D);
        }
    }

    @Override
    public void stop() {
        parent = null;
    }
}
