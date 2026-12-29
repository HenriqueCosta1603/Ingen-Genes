package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.ai.TreeGnawGoal;
import com.ingen.ingengenes.entity.anim.DinoAnimations;

/** 2.0.77: the beaver on its hind legs at a trunk, propped on the tail (LivingHabits.gnaws). When the tree is down the family comes to eat the bark. */
public class LivingGnawGoal extends TreeGnawGoal {
    private final GeneAnimalEntity animal;
    private int meal;

    public LivingGnawGoal(GeneAnimalEntity animal, double pace) {
        super(animal, pace);
        this.animal = animal;
    }

    @Override
    protected double far() {
        return LivingHabits.of(animal.kind()).gnaws * animal.getScale() + 0.44D;
    }

    @Override
    protected boolean calm() {
        return animal.getTarget() == null && animal.hurtTime == 0 && !animal.frightened() && !animal.isInLove() && !animal.isLeashed() && !animal.isInWater() && !animal.isPassenger() && !animal.isDinoSleeping();
    }

    /** From late afternoon until the morning, one of the family at a time. */
    @Override
    protected boolean hour() {
        long t = animal.level().getDayTime() % 24000L;
        return (t > 10000L || t < 2000L) && animal.level().getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(16.0D, 6.0D, 16.0D),
                o -> o != animal && o.kind() == animal.kind() && o.gnawing()).isEmpty();
    }

    @Override
    protected boolean bites(int time) {
        return time > DinoAnimations.BLEND && time % 6 == 0; // the clip closes its teeth eight times in 48 ticks
    }

    @Override
    protected void pose(boolean on) {
        if (on) animal.setDinoAction(DinoAnimations.ACT_GNAW);
        else if (animal.dinoAction() == DinoAnimations.ACT_GNAW) animal.setDinoAction(DinoAnimations.ACT_NONE);
    }

    @Override
    protected void done() {
        for (GeneAnimalEntity o : animal.level().getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(20.0D, 6.0D, 20.0D), o -> o.kind() == animal.kind())) {
            o.eatBark();
        }
    }
}
