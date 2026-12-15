package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.genetics.DinoEggData;
import com.ingen.ingengenes.genetics.DinoMutation;
import com.ingen.ingengenes.genetics.GeneticInheritance;
import com.ingen.ingengenes.item.ClonedEggItem;
import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.lab.SampleData;
import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.registry.GeneLabRegistries;
import com.ingen.ingengenes.registry.LabRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;

/**
 * 2.0.20: Cloning Tank (genetic incubation tank). Slots: 0 complete DNA sample (no gaps; hybrids allowed), 1 empty egg,
 * 2-5 one flask each of A, C, G, T, 6 fuel (required: the tank stops without it), 7 cloned egg.
 * <p>One minute of work (1200 ticks, fuel burning the whole time). The cloned egg works like a spawn egg and the
 * hatchling gets exactly the sample's genome, foreign letters (as mutation count) and lab mutation.
 */
public class CloningTankBlockEntity extends LabMachineBlockEntity {
    private static final int[] COST = {1, 1, 1, 1};

    public CloningTankBlockEntity(BlockPos pos, BlockState state) {
        super(GeneLabRegistries.CLONING_TANK_BE.get(), pos, state, LabMachine.CLONING_TANK);
    }

    public static boolean clonable(ItemStack stack) {
        SampleData data = stack.is(LabRegistries.DNA_SAMPLE.get()) ? LabSampling.get(stack) : null;
        return data != null && data.isComplete() && DinoSpecies.exists(data.species());
    }

    @Override
    protected boolean canProcess() {
        return items.get(7).isEmpty() && clonable(items.get(0)) && items.get(1).is(GeneLabRegistries.EMPTY_EGG.get())
                && hasFlasks(COST);
    }

    @Override
    protected void whileWorking(ServerLevel level) {
        if (progress % 20 == 0) {
            level.sendParticles(ParticleTypes.BUBBLE_COLUMN_UP, worldPosition.getX() + 0.5D, worldPosition.getY() + 0.6D,
                    worldPosition.getZ() + 0.5D, 6, 0.2D, 0.2D, 0.2D, 0.05D);
        }
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        SampleData data = LabSampling.get(items.get(0));
        if (data == null) return;
        DinoMutation visible = DinoMutation.byId(data.mutation());
        // a very damaged strand can still come out with a random visible mutation
        if (visible == DinoMutation.NONE && random.nextFloat() < data.foreign() / 10.0F * 0.03F) {
            visible = GeneticInheritance.randomVisible(random);
        }
        // 2.0.21: genetic stress of the sample (no gaps here: a cloned strand is always complete)
        int stress = com.ingen.ingengenes.genetics.GeneticStress.ofSample(data, 0);
        DinoEggData egg = new DinoEggData(data.species(), data.sequence(), "", "", "", "", data.foreign(), visible.id, 0, stress);
        items.set(7, ClonedEggItem.create(egg));
        items.get(0).shrink(1);
        items.get(1).shrink(1);
        useFlasks(COST);
        level.sendParticles(ParticleTypes.HAPPY_VILLAGER, worldPosition.getX() + 0.5D, worldPosition.getY() + 1.1D,
                worldPosition.getZ() + 0.5D, 12, 0.3D, 0.2D, 0.3D, 0.0D);
    }
}
