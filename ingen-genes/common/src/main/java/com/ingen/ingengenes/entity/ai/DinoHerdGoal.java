package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * 2.0.23: social species keep together. Herds and packs drift back towards the middle of the group when they wander
 * too far; pairs stay near their partner. Hatchlings are handled by DinoParentGoal.
 */
public class DinoHerdGoal extends Goal {
    private final BaseDinoEntity dino;
    @Nullable
    private Vec3 middle;
    private int repath;

    public DinoHerdGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE));
    }

    private double radius() {
        return switch (dino.temperament().social()) {
            case HERD -> 6.0D + dino.getBbWidth() * 3.0D;
            case PACK -> 5.0D + dino.getBbWidth() * 2.0D;
            case PAIR -> 6.0D + dino.getBbWidth() * 2.0D;
            default -> dino.hasGene(com.ingen.ingengenes.genetics.ExtraGene.HERD_INSTINCT) ? 6.0D + dino.getBbWidth() * 3.0D : Double.MAX_VALUE;
        };
    }

    @Override
    public boolean canUse() {
        if (!dino.temperament().groupLiving() && !dino.hasGene(com.ingen.ingengenes.genetics.ExtraGene.HERD_INSTINCT) || dino.isDinoSleeping() || dino.getTarget() != null || dino.growth() < 0.5F) return false;
        if (dino.getRandom().nextInt(reducedTickDelay(40)) != 0) return false;
        List<BaseDinoEntity> mates = DinoSenses.mates(dino, 32.0D);
        if (mates.isEmpty()) return false;
        Vec3 sum = Vec3.ZERO;
        int n = 0;
        for (BaseDinoEntity m : mates) {
            if (m.growth() < 0.5F) continue;
            sum = sum.add(m.position());
            n++;
            if (dino.temperament().social() == DinoTemperament.Social.PAIR) break;
        }
        if (n == 0) return false;
        middle = sum.scale(1.0D / n);
        if (dino.temperament().social() == DinoTemperament.Social.PACK) {
            // 2.0.58: a pack follows its leader; the leader goes where it wants
            BaseDinoEntity leader = DinoSenses.leader(dino);
            if (leader == dino) return false;
            middle = leader.position();
        }
        double r = radius();
        return dino.position().distanceToSqr(middle) > r * r;
    }

    @Override
    public boolean canContinueToUse() {
        if (middle == null || dino.getTarget() != null || dino.isDinoSleeping()) return false;
        double r = radius() * 0.6D;
        return dino.position().distanceToSqr(middle) > r * r && !dino.getNavigation().isDone();
    }

    @Override
    public void start() {
        repath = 0;
        if (middle != null) dino.getNavigation().moveTo(middle.x, middle.y, middle.z, DinoSpecies.STROLL_MULT * 1.4D);
    }

    @Override
    public void tick() {
        if (middle != null && ++repath % 40 == 0) {
            dino.getNavigation().moveTo(middle.x, middle.y, middle.z, DinoSpecies.STROLL_MULT * 1.4D);
        }
    }

    @Override
    public void stop() {
        middle = null;
    }
}
