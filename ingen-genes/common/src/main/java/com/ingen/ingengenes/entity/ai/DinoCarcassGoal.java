package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * 2.0.58: meat eaters feed on the body of a dead dinosaur (BaseDinoEntity#meat) instead of getting full at once.
 * Who eats is a matter of rank (BaseDinoEntity#dominance): in a pack the leader eats first and the others wait around;
 * a bigger predator of another species takes the carcass over and the smaller one backs off until it is done.
 * Hatchlings are always let in, and adults feed the ones close by.
 */
public class DinoCarcassGoal extends Goal {
    private static final int BITE_EVERY = 15;
    /** Hunger points per bite: an empty stomach is full after about 15 seconds. */
    private static final float BITE = 5.0F;
    /** An opened body (DinoRipGoal) gives that much more with every bite. */
    private static final float OPENED = 1.6F;
    private static final int GIVE_UP = 1200;

    private final BaseDinoEntity dino;
    @Nullable
    private BaseDinoEntity carcass;
    private int ticks;
    private int eating;
    private int waited;

    public DinoCarcassGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private static boolean young(BaseDinoEntity d) {
        return d.growth() < 0.5F;
    }

    @Override
    public boolean canUse() {
        if (dino.isDinoSleeping() || dino.getTarget() != null || dino.alarmTicks() > 0 || dino.expelledTicks() > 0) return false;
        BaseDinoEntity own = dino.takeKill();
        if (own != null) {
            carcass = own;
            return true;
        }
        if (dino.hunger() < 35.0F || dino.getRandom().nextInt(reducedTickDelay(20)) != 0) return false;
        carcass = DinoSenses.findCarcass(dino, 40.0D);
        return carcass != null && !DinoRipGoal.scraps(dino, carcass);
    }

    @Override
    public boolean canContinueToUse() {
        return carcass != null && !carcass.isRemoved() && carcass.meat() > 0.0F && dino.hunger() > 2.0F
                && dino.getTarget() == null && !dino.isDinoSleeping() && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0
                && waited < GIVE_UP && (eating > 0 || ticks - waited < 600);
    }

    @Override
    public void start() {
        ticks = 0;
        eating = 0;
        waited = 0;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    /** Somebody who outranks this dinosaur is eating from the same body. */
    @Nullable
    private BaseDinoEntity superior() {
        if (young(dino)) return null;
        for (BaseDinoEntity o : dino.level().getEntitiesOfClass(BaseDinoEntity.class, carcass.getBoundingBox().inflate(10.0D),
                o -> o != dino && o.isAlive() && o.eatingFrom() == carcass && !young(o))) {
            boolean same = o.getType() == dino.getType();
            // once the leader took the edge off its hunger the pack may join; another species never shares
            if (same && o.hunger() < 25.0F) continue;
            if (o.dominance() > dino.dominance() || (o.dominance() == dino.dominance() && o.getId() > dino.getId())) return o;
        }
        return null;
    }

    @Override
    public void tick() {
        ticks++;
        dino.getLookControl().setLookAt(carcass, 30.0F, 30.0F);
        BaseDinoEntity boss = superior();
        if (boss != null) {
            if (ticks % 10 == 0 && DinoRipGoal.scraps(dino, carcass)) { // DinoEatGoal takes over
                waited = GIVE_UP;
                return;
            }
            if (dino.eatingFrom() != null) {
                dino.setEatingFrom(null);
                dino.retreatFrom(boss.position());
            }
            waitTurn(boss);
            return;
        }
        double reach = (dino.getBbWidth() + carcass.getBbWidth()) * 0.5D + 1.0D;
        double dx = carcass.getX() - dino.getX(), dz = carcass.getZ() - dino.getZ();
        if (dx * dx + dz * dz > reach * reach || Math.abs(carcass.getY() - dino.getY()) > 2.0D + dino.getBbHeight()) {
            if (dino.dinoAction() != DinoAnimations.ACT_NONE) dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.setEatingFrom(null);
            if (ticks % 10 == 1) dino.getNavigation().moveTo(carcass, DinoSpecies.STROLL_MULT * 1.5D);
            return;
        }
        dino.getNavigation().stop();
        if (dino.eatingFrom() != carcass) {
            boolean takeover = !young(dino) && !dino.level().getEntitiesOfClass(BaseDinoEntity.class, carcass.getBoundingBox().inflate(6.0D),
                    o -> o != dino && o.isAlive() && o.eatingFrom() == carcass && o.getType() != dino.getType()).isEmpty();
            if (takeover) {
                dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
                dino.callSound();
            }
            dino.setEatingFrom(carcass);
        }
        dino.setDinoAction(DinoAnimations.ACT_EAT);
        if (++eating % BITE_EVERY == 0) bite();
    }

    private void bite() {
        dino.playEatSound();
        float bite = carcass.timesOpened() > 0 ? BITE * OPENED : BITE;
        float got = carcass.eatMeat(dino, bite);
        dino.feed(carcass.rotten() && eating % (BITE_EVERY * 4) == 0 ? dino.rottenMeal(got) : carcass.rotten() && !dino.hasGene(com.ingen.ingengenes.genetics.ExtraGene.VULTURE_STOMACH) ? got * 0.5F : got);
        if (!young(dino)) {
            for (BaseDinoEntity baby : DinoSenses.mates(dino, 16.0D)) {
                if (young(baby) && baby.hunger() > 10.0F) baby.feed(carcass.eatMeat(baby, bite));
            }
        }
        if (dino.level() instanceof ServerLevel server) {
            server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.BEEF)), carcass.getX(),
                    carcass.getY() + carcass.getBbWidth() * 0.5D, carcass.getZ(), 6, 0.2D, 0.1D, 0.2D, 0.05D);
        }
    }

    /** Stands a few steps away, watching. */
    private void waitTurn(BaseDinoEntity boss) {
        waited++;
        double keep = (boss.getBbWidth() + dino.getBbWidth()) * 0.5D + (boss.getType() == dino.getType() ? 3.0D : 7.0D);
        double d = dino.distanceToSqr(boss);
        if (d < keep * keep * 0.6D) {
            if (dino.dinoAction() != DinoAnimations.ACT_NONE) dino.setDinoAction(DinoAnimations.ACT_NONE);
            if (dino.getNavigation().isDone()) {
                Vec3 away = DefaultRandomPos.getPosAway(dino, 8, 4, boss.position());
                if (away != null) dino.getNavigation().moveTo(away.x, away.y, away.z, DinoSpecies.STROLL_MULT * 1.5D);
            }
        } else if (d > keep * keep * 3.0D) {
            if (ticks % 10 == 1) dino.getNavigation().moveTo(carcass, DinoSpecies.STROLL_MULT * 1.5D);
        } else {
            dino.getNavigation().stop();
            dino.setDinoAction(DinoAnimations.ACT_ALERT);
        }
    }

    @Override
    public void stop() {
        dino.setEatingFrom(null);
        carcass = null;
        int a = dino.dinoAction();
        if (a == DinoAnimations.ACT_EAT || a == DinoAnimations.ACT_ALERT) dino.setDinoAction(DinoAnimations.ACT_NONE);
    }
}
