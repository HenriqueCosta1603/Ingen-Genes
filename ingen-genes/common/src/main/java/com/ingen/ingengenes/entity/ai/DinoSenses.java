package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.NewDinos;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.animal.Dolphin;
import net.minecraft.world.entity.animal.WaterAnimal;
import net.minecraft.world.entity.animal.horse.AbstractHorse;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.state.BlockState;
import org.jetbrains.annotations.Nullable;

import java.util.List;
import java.util.function.BiPredicate;

/** 2.0.23: shared "what can I see / smell" helpers for the dinosaur goals. */
public final class DinoSenses {
    private DinoSenses() {}

    /** Other living, adult-or-not members of the same species around the dinosaur. */
    public static List<BaseDinoEntity> mates(BaseDinoEntity dino, double radius) {
        return dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(radius),
                o -> o != dino && o.isAlive() && o.getType() == dino.getType());
    }

    private static double area(LivingEntity e) {
        return e.getBbWidth() * e.getBbHeight();
    }

    /**
     * Can this hungry predator hunt that animal? Never players (that is the aggression gene's job), pets, horses with
     * an owner, named or leashed animals, or the gene-donor animals. Fishers only take fish and squid in the water.
     * 2.0.57: dinosaurs of other species are prey too, by body mass (see preyMass).
     */
    public static boolean isPrey(BaseDinoEntity hunter, LivingEntity e) {
        if (e == hunter || !e.isAlive() || e instanceof Player || e instanceof GeneAnimalEntity) return false;
        if (e.getVehicle() instanceof BaseDinoEntity parent && parent.getType() == e.getType()) return false; // in the jaws of its parent (DinoCradleGoal)
        if (e.hasCustomName() || (e instanceof net.minecraft.world.entity.Mob m && m.isLeashed())) return false;
        if (e instanceof TamableAnimal t && t.isTame()) return false;
        if (e instanceof AbstractHorse h && h.isTamed()) return false;
        DinoTemperament temp = hunter.temperament();
        if (temp.hunt() == DinoTemperament.Hunt.FISHER) {
            // a tooth of Irritator (or a close relative) was found stuck in the neck of a pterosaur: a small one on the ground will do
            if (e instanceof BaseDinoEntity o && NewDinos.scoops(hunter.speciesId())) return o.flyer() && !o.isDinoFlying() && o.isAlive() && o.bodyMass() <= hunter.bodyMass() * 0.1D;
            return e instanceof WaterAnimal && !(e instanceof Dolphin) && e.isInWater()
                    && area(e) <= Math.max(0.5D, area(hunter) * 0.6D);
        }
        double factor = temp.hunt() == DinoTemperament.Hunt.PACK ? 3.0D : 0.8D;
        double limit = Math.max(0.3D, area(hunter) * factor);
        if (e instanceof BaseDinoEntity other) {
            return other.getType() != hunter.getType() && !other.guides() && !other.concealedFrom(hunter) && !DinoOrchard.shields(other, hunter) && other.bodyMass() + guardMass(hunter, other) <= preyMass(hunter, other);
        }
        return e instanceof Animal && !(e instanceof WaterAnimal) && area(e) <= limit;
    }

    /**
     * 2.0.57: heaviest dinosaur (kg) this hunter dares to attack. Alone: up to 1.2 times its own mass (T. rex takes
     * hadrosaurs and, at a risk, Triceratops); pack animals gain half of that per mate close by, up to 4 times; other
     * predators only when they are much smaller.
     */
    private static double preyMass(BaseDinoEntity hunter, BaseDinoEntity prey) {
        double own = hunter.bodyMass();
        if (prey.temperament().defense() == DinoTemperament.Defense.FIGHT) return own * 0.35D;
        double k = hunter.starving() ? 1.6D : 1.2D; // 2.0.59: starving animals take risks
        if (hunter.temperament().hunt() == DinoTemperament.Hunt.PACK) k = Math.min(4.0D, k + 0.6D * mates(hunter, 16.0D).size());
        // the two of a pair of big slicers take prey that one alone leaves in peace
        // and so do pouncers: one holds while the other bites
        else if ((NewDinos.slashes(hunter.speciesId()) || NewDinos.pounces(hunter.speciesId()) || NewDinos.drives(hunter.speciesId()) || NewDinos.hooks(hunter.speciesId())) && !mates(hunter, 20.0D).isEmpty()) k += 0.8D;
        if (hunter.hasGene(com.ingen.ingengenes.genetics.ExtraGene.FEARLESS)) k *= 2.5D;
        return own * k;
    }

    /**
     * 2.0.59: what the group adds to the weight of a prey: half the mass of each adult close to it that would fight
     * back, less when the hunter is starving and takes risks. So predators pick strays and leave a closed herd alone.
     */
    private static double guardMass(BaseDinoEntity hunter, BaseDinoEntity prey) {
        double sum = 0.0D;
        for (BaseDinoEntity m : mates(prey, 10.0D)) {
            if (m.growth() >= 0.8F && m.temperament().defense() != DinoTemperament.Defense.FLEE) sum += m.bodyMass();
        }
        for (BaseDinoEntity m : allies(prey)) sum += m.bodyMass();
        return sum * (hunter.starving() ? 0.2D : 0.5D);
    }

    /** Animals of another species that stand up for this one: its escort, or the giants it escorts (DinoEscortGoal). */
    private static List<BaseDinoEntity> allies(BaseDinoEntity prey) {
        return prey.level().getEntitiesOfClass(BaseDinoEntity.class, prey.getBoundingBox().inflate(12.0D), o -> o.isAlive() && o.growth() >= 0.8F && !o.isDinoSleeping()
                && (o.ward() != null && o.ward().getType() == prey.getType() || prey.ward() != null && prey.ward().getType() == o.getType()));
    }

    /** 2.0.61: heavier than the other with its herd: no reason to run from it. */
    public static boolean outweighs(BaseDinoEntity dino, BaseDinoEntity other) {
        double sum = other.bodyMass();
        for (BaseDinoEntity m : mates(other, 10.0D)) sum += m.bodyMass();
        return dino.bodyMass() > sum;
    }

    /** 2.0.59: does this animal have adults next to it that fight back? */
    public static boolean guarded(BaseDinoEntity prey) {
        for (BaseDinoEntity m : mates(prey, 10.0D)) {
            if (m.growth() >= 0.8F && m.temperament().defense() != DinoTemperament.Defense.FLEE) return true;
        }
        return !allies(prey).isEmpty();
    }

    /** 2.0.59: is this predator big enough (with its pack) to take that animal, whoever stands next to it? */
    public static boolean couldTake(BaseDinoEntity hunter, BaseDinoEntity prey) {
        return prey.bodyMass() <= preyMass(hunter, prey);
    }

    /** 2.0.59: awake land predators of other species that could take this dinosaur or one of its hatchlings. */
    public static List<BaseDinoEntity> predators(BaseDinoEntity dino, double radius) {
        return dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(radius, 8.0D, radius), o -> {
            if (o == dino || !o.isAlive() || o.getType() == dino.getType() || o.isDinoSleeping() || o.growth() < 0.35F) return false;
            DinoTemperament t = o.temperament();
            if (!t.hunts() || t.hunt() == DinoTemperament.Hunt.FISHER) return false;
            return couldTake(o, dino) || dino.temperament().defense() == DinoTemperament.Defense.STAND && o.getTarget() != null
                    && o.getTarget().getType() == dino.getType();
        });
    }

    /** 2.0.58: nearest dead dinosaur with meat on it; its own species only when starving. */
    @Nullable
    public static BaseDinoEntity findCarcass(BaseDinoEntity dino, double radius) {
        if (dino.temperament().diet() == DinoTemperament.Diet.HERBIVORE) return null;
        if (dino.hasGene(com.ingen.ingengenes.genetics.ExtraGene.DRAGON_NOSE)) radius = Math.min(96.0D, radius * 4.0D);
        BaseDinoEntity best = null;
        for (BaseDinoEntity b : dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(radius, 8.0D, radius),
                b -> b != dino && b.meat() > 0.0F && (b.getType() != dino.getType() || dino.starving() || NewDinos.devours(dino.speciesId())) && !b.hiddenFrom(dino))) {
            if (best == null || dino.distanceToSqr(b) < dino.distanceToSqr(best)) best = b;
        }
        return best;
    }

    /** 2.0.58: the adult that leads this pack (highest rank around), or the dinosaur itself. */
    public static BaseDinoEntity leader(BaseDinoEntity dino) {
        BaseDinoEntity best = dino;
        for (BaseDinoEntity m : mates(dino, 32.0D)) {
            if (m.growth() >= 1.0F && (best.growth() < 1.0F || m.dominance() > best.dominance())) best = m;
        }
        return best;
    }

    /** Nearest block (by straight distance) within a box around the dinosaur that passes the test. */
    @Nullable
    public static BlockPos findBlock(BaseDinoEntity dino, int horizontal, int below, int above,
                                     BiPredicate<BlockPos, BlockState> test) {
        BlockPos origin = dino.blockPosition();
        BlockPos best = null;
        double bestDist = Double.MAX_VALUE;
        BlockPos.MutableBlockPos cursor = new BlockPos.MutableBlockPos();
        for (int dy = -below; dy <= above; dy++) {
            for (int dx = -horizontal; dx <= horizontal; dx++) {
                for (int dz = -horizontal; dz <= horizontal; dz++) {
                    cursor.set(origin.getX() + dx, origin.getY() + dy, origin.getZ() + dz);
                    double d = dx * dx + dz * dz + dy * dy;
                    if (d >= bestDist) continue;
                    BlockState state = dino.level().getBlockState(cursor);
                    if (test.test(cursor, state)) {
                        best = cursor.immutable();
                        bestDist = d;
                    }
                }
            }
        }
        return best;
    }

    /** Dry ground to stand on, with room for legs and body. */
    public static boolean firm(net.minecraft.world.level.Level level, BlockPos pos) {
        return level.getBlockState(pos.below()).isFaceSturdy(level, pos.below(), net.minecraft.core.Direction.UP) && level.getFluidState(pos).isEmpty()
                && level.getBlockState(pos).getCollisionShape(level, pos).isEmpty() && level.getBlockState(pos.above()).getCollisionShape(level, pos.above()).isEmpty();
    }

    /** Distance (squared) at which the dinosaur counts as "at" something: grows with the body. */
    public static double reachSqr(BaseDinoEntity dino, double extra) {
        double r = dino.getBbWidth() * 0.5D + 1.2D + extra;
        return r * r;
    }
}
