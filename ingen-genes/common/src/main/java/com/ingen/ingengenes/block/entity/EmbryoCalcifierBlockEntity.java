package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.genetics.DinoEggData;
import com.ingen.ingengenes.genetics.DinoMutation;
import com.ingen.ingengenes.genetics.GeneticInheritance;
import com.ingen.ingengenes.item.DinoEggItem;
import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.lab.SampleData;
import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.registry.LabRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;

/**
 * 2.0.12: Embryo Calcifier. Injects a sequenced DNA sample into a chicken egg emptied of its own embryo and
 * grows a shell around it: the result is a fertile dinosaur egg. Slots: 0 DNA sample, 1 chicken egg, 2 egg.
 * <p>The strand must be at least {@link #MIN_READABLE}% readable. The gaps that are still open are guessed at
 * random (each guessed letter counts as a mutation); fill them first with animal DNA in the Gene Splicer.
 * Guessing many letters also gives a small chance of a visible mutation.
 */
public class EmbryoCalcifierBlockEntity extends LabMachineBlockEntity {
    public static final int MIN_READABLE = 50;

    public EmbryoCalcifierBlockEntity(BlockPos pos, BlockState state) {
        super(LabRegistries.CALCIFIER_BE.get(), pos, state, LabMachine.EMBRYO_CALCIFIER);
    }

    public static boolean usable(ItemStack sample) {
        SampleData data = LabSampling.get(sample);
        return data != null && data.isSequenced() && data.hasSpecies() && DinoSpecies.exists(data.species())
                && data.pureSpecies() // 2.0.13: genes of another species only go into hybrids, on purpose
                && LabSampling.completeness(data.sequence()) >= MIN_READABLE;
    }

    @Override
    protected boolean canProcess() {
        return items.get(2).isEmpty() && kind.accepts(1, items.get(1)) && usable(items.get(0));
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        SampleData data = LabSampling.get(items.get(0));
        if (data == null) return;
        GeneticInheritance.Result filled = GeneticInheritance.fillGapsRandomly(data.sequence(), random);
        // guessed letters and foreign letters from a poorly matching animal (Gene Splicer) are both mutations
        int mutations = filled.mutations() + data.foreign();
        // 2.0.20: a mutation made in the Mutation Chamber is already written in the sample
        DinoMutation visible = DinoMutation.byId(data.mutation());
        // every 10 changed letters: 3% chance of a visible mutation
        // 2.0.22: impure DNA adds up to +15% (DnaPurity.visibleMutationBonus)
        float chance = mutations / 10.0F * 0.03F + com.ingen.ingengenes.lab.DnaPurity.visibleMutationBonus(data.purityValue());
        if (visible == DinoMutation.NONE && random.nextFloat() < chance) {
            visible = GeneticInheritance.randomVisible(random);
        }
        // 2.0.21: genetic stress (forced edits, hybrid distance, low purity, guessed letters, mutation severity)
        int stress = com.ingen.ingengenes.genetics.GeneticStress.ofSample(data, filled.mutations());
        DinoEggData egg = new DinoEggData(data.species(), filled.genome(), "", "", "", "", mutations, visible.id, 0, stress).withExtras(data.extras());
        items.set(2, DinoEggItem.create(egg));
        items.get(0).shrink(1);
        items.get(1).shrink(1);
    }
}
