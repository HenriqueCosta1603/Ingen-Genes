package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.gameevent.GameEvent;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * 2.0.23: eating on its own. A hungry dinosaur scavenges food items lying around (meat, fish or plants, by diet, so it
 * also eats what its prey dropped); plant eaters graze grass and ferns, browse leaves at head height, or eat from a
 * hay bale. After a kill the predator stays at the carcass for a while (feedTicks). Eating lowers hunger and makes
 * it want a rest.
 */
public class DinoEatGoal extends Goal {
    private static final int EAT_TICKS = 60;

    private final BaseDinoEntity dino;
    @Nullable
    private ItemEntity item;
    @Nullable
    private BlockPos plant;
    private int eating;
    private int timeout;

    public DinoEatGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        if (dino.isDinoSleeping() || dino.getTarget() != null) return false;
        if (dino.feedTicks() > 0) {
            item = null;
            plant = null;
            return true;
        }
        if (dino.hunger() < 35.0F || dino.getRandom().nextInt(reducedTickDelay(40)) != 0) return false;
        item = findFoodItem();
        plant = null;
        if (item == null && dino.hasGene(com.ingen.ingengenes.genetics.ExtraGene.BAMBOO)) plant = DinoSenses.findBlock(dino, 10, 2, 3, (pos, state) -> state.is(Blocks.BAMBOO) || state.is(Blocks.BAMBOO_SAPLING));
        if (item == null && plant == null && dino.temperament().eatsPlants() && !fromTrees()) plant = findPlant();
        return item != null || plant != null;
    }

    /** Grown, it leaves the ground to the others: DinoCraneGoal, DinoPruneGoal. Its young still eat there. */
    private boolean fromTrees() {
        return NewDinos.cranes(dino.speciesId()) && dino.growth() >= 0.8F || NewDinos.prunes(dino.speciesId()) && dino.growth() >= 0.6F && !dino.starving();
    }

    @Nullable
    private ItemEntity findFoodItem() {
        List<ItemEntity> items = dino.level().getEntitiesOfClass(ItemEntity.class, dino.getBoundingBox().inflate(ultraviolet() ? 26.0D : 12.0D, 4.0D, ultraviolet() ? 26.0D : 12.0D),
                e -> e.isAlive() && dino.isFood(e.getItem()) && !(fromTrees() && (e.getItem().is(ItemTags.LEAVES) || e.getItem().is(ItemTags.SAPLINGS))));
        ItemEntity best = null;
        double bestDist = Double.MAX_VALUE;
        for (ItemEntity e : items) {
            double d = dino.distanceToSqr(e);
            if (d < bestDist) {
                best = e;
                bestDist = d;
            }
        }
        return best;
    }

    /** 2.0.75: flowers and ripe plants shine out from afar. */
    private boolean ultraviolet() {
        return dino.hasGene(com.ingen.ingengenes.genetics.ExtraGene.ULTRAVIOLET);
    }

    /** Grass and ferns on the ground; leaves up to head height; hay bales anywhere close. */
    @Nullable
    private BlockPos findPlant() {
        int head = (int) Math.ceil(dino.getEyeHeight());
        if (NewDinos.ferns(dino.speciesId())) { // walks past the grass, unless it is starving
            BlockPos fern = DinoSenses.findBlock(dino, 16, 2, 2, (pos, state) -> state.is(Blocks.FERN) || state.is(Blocks.LARGE_FERN) || state.is(Blocks.HAY_BLOCK));
            if (fern != null || !dino.starving()) return fern;
        }
        if (NewDinos.browses(dino.speciesId())) {
            BlockPos leaves = DinoSenses.findBlock(dino, 10, 1, head + 1, (pos, state) ->
                    pos.getY() - dino.blockPosition().getY() >= head - 3 && state.is(BlockTags.LEAVES));
            if (leaves != null) return leaves;
        }
        return DinoSenses.findBlock(dino, ultraviolet() ? 16 : 8, 1, Math.max(1, head), (pos, state) -> {
            if (state.is(Blocks.HAY_BLOCK)) return true;
            int dy = pos.getY() - dino.blockPosition().getY();
            if (dy <= 1 && (state.is(Blocks.SHORT_GRASS) || state.is(Blocks.TALL_GRASS) || state.is(Blocks.FERN)
                    || state.is(Blocks.LARGE_FERN) || state.is(Blocks.SWEET_BERRY_BUSH))) return true;
            return dy >= head - 2 && state.is(BlockTags.LEAVES) && !NewDinos.pulls(dino.speciesId()); // that one uses its hands: DinoPullGoal
        });
    }

    @Override
    public void start() {
        eating = 0;
        timeout = 0;
        if (dino.feedTicks() > 0) dino.setDinoAction(DinoAnimations.ACT_EAT);
    }

    @Override
    public boolean canContinueToUse() {
        if (dino.isDinoSleeping() || dino.getTarget() != null || timeout > 400) return false;
        if (dino.feedTicks() > 0) return true;
        if (item != null) return item.isAlive();
        return plant != null && eating <= EAT_TICKS;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        timeout++;
        if (dino.feedTicks() > 0) {
            dino.getNavigation().stop();
            dino.setDinoAction(DinoAnimations.ACT_EAT);
            if (dino.feedTicks() % 15 == 0) dino.playEatSound();
            return;
        }
        if (item != null && (!item.isAlive() || item.getItem().isEmpty())) { // another one got it first, in this very tick
            item = null;
            return;
        }
        if (item != null) {
            dino.getLookControl().setLookAt(item, 30.0F, 30.0F);
            if (dino.distanceToSqr(item) > DinoSenses.reachSqr(dino, 0.0D)) {
                if (dino.getNavigation().isDone() && dino.distanceToSqr(item) < 25.0D + dino.getBbWidth() * dino.getBbWidth()) { // the way of a big animal ends a body width before the food
                    dino.getMoveControl().setWantedPosition(item.getX(), item.getY(), item.getZ(), DinoSpecies.STROLL_MULT * 1.2D);
                } else if (timeout % 10 == 1) dino.getNavigation().moveTo(item, DinoSpecies.STROLL_MULT * 1.6D);
                return;
            }
            dino.getNavigation().stop();
            dino.setDinoAction(eatLow());
            if (++eating % 15 == 0) dino.playEatSound();
            if (eating >= EAT_TICKS) {
                if (dino.level() instanceof ServerLevel server) {
                    server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, item.getItem().copyWithCount(1)), item.getX(), item.getY() + 0.2D,
                            item.getZ(), 8, 0.2D, 0.1D, 0.2D, 0.05D);
                }
                boolean rotten = item.getItem().is(net.minecraft.world.item.Items.ROTTEN_FLESH);
                item.getItem().shrink(1);
                if (item.getItem().isEmpty()) item.discard();
                dino.feed(rotten ? dino.rottenMeal(35.0F) : 35.0F);
                item = null;
            }
            return;
        }
        if (plant == null) return;
        dino.getLookControl().setLookAt(plant.getX() + 0.5D, plant.getY() + 0.5D, plant.getZ() + 0.5D);
        double dx = plant.getX() + 0.5D - dino.getX(), dz = plant.getZ() + 0.5D - dino.getZ();
        double reach = dino.getBbWidth() * 0.5D + 1.5D + (dino.temperament().eatsPlants() ? dino.getBbHeight() * 0.3D : 0.0D);
        if (dx * dx + dz * dz > reach * reach) {
            if (timeout % 10 == 1) dino.getNavigation().moveTo(plant.getX() + 0.5D, plant.getY(), plant.getZ() + 0.5D,
                    DinoSpecies.STROLL_MULT * 1.3D);
            return;
        }
        dino.getNavigation().stop();
        BlockState state = dino.level().getBlockState(plant);
        boolean high = state.is(BlockTags.LEAVES) && plant.getY() > dino.getY() + 1;
        dino.setDinoAction(high ? eatHigh() : eatLow());
        if (++eating % 15 == 0) {
            dino.playEatSound();
            if (dino.level() instanceof ServerLevel server) {
                server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, state), plant.getX() + 0.5D, plant.getY() + 0.6D,
                        plant.getZ() + 0.5D, 4, 0.25D, 0.2D, 0.25D, 0.05D);
            }
        }
        if (eating >= EAT_TICKS) {
            if (state.is(Blocks.HAY_BLOCK)) {
                dino.feed(50.0F);
                if (griefing() && dino.getRandom().nextInt(6) == 0) dino.level().destroyBlock(plant, false);
            } else if (state.is(BlockTags.LEAVES)) {
                dino.feed(25.0F); // browsing never strips trees bare
            } else {
                boolean fern = NewDinos.ferns(dino.speciesId()) && (state.is(Blocks.FERN) || state.is(Blocks.LARGE_FERN));
                if (fern) dino.ateFern();
                if (NewDinos.orchards(dino.speciesId())) dino.orchard().grazed();
                dino.feed(25.0F);
                if (griefing() && fern) {
                    boolean large = state.is(Blocks.LARGE_FERN);
                    BlockPos low = large && state.getValue(net.minecraft.world.level.block.DoublePlantBlock.HALF) == net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER ? plant.below() : plant;
                    dino.level().destroyBlock(low, false);
                    if (large) dino.level().setBlock(low, Blocks.FERN.defaultBlockState(), 3); // the lower half is left
                    dino.gameEvent(GameEvent.EAT);
                } else if (griefing() && dino.getRandom().nextInt(3) == 0) {
                    dino.level().destroyBlock(plant, false);
                    dino.gameEvent(GameEvent.EAT);
                }
            }
            eating = EAT_TICKS + 1;
        }
    }

    /** The clip that reaches the ground, and the one that reaches a branch: an arm browser has them the other way round. */
    private int eatLow() {
        return NewDinos.browses(dino.speciesId()) ? DinoAnimations.ACT_SNIFF : DinoAnimations.ACT_EAT;
    }

    private int eatHigh() {
        return NewDinos.browses(dino.speciesId()) ? DinoAnimations.ACT_EAT : DinoAnimations.ACT_SNIFF;
    }

    private boolean griefing() {
        return dino.level().getGameRules().getBoolean(net.minecraft.world.level.GameRules.RULE_MOBGRIEFING);
    }

    @Override
    public void stop() {
        item = null;
        plant = null;
        if (dino.dinoAction() == DinoAnimations.ACT_EAT || dino.dinoAction() == DinoAnimations.ACT_SNIFF) {
            dino.setDinoAction(DinoAnimations.ACT_NONE);
        }
    }
}
