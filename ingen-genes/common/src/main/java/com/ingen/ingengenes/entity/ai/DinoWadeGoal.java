package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.ai.goal.FloatGoal;

/**
 * For a tall animal at home in shallow water: it walks on the bottom as long as the water does not reach its shoulders
 * and swims only where it is deeper. A young one, being smaller, swims earlier.
 */
public class DinoWadeGoal extends FloatGoal {
    private static final double SHOULDER = 0.46D;

    private final BaseDinoEntity dino;

    public DinoWadeGoal(BaseDinoEntity dino) {
        super(dino);
        this.dino = dino;
    }

    /** Can this animal stand in water of that depth? */
    static boolean stands(BaseDinoEntity dino, double depth) {
        return depth <= dino.getBbHeight() * SHOULDER;
    }

    @Override
    public boolean canUse() {
        boolean deep = !stands(dino, dino.getFluidHeight(FluidTags.WATER));
        dino.getNavigation().setCanFloat(deep || !dino.isInWater()); // paths run over the bottom while it wades
        return deep || dino.isInLava();
    }
}
