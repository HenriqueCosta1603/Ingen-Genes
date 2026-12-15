package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.item.AnimalSampleItem;
import com.ingen.ingengenes.lab.AnimalDonor;
import com.ingen.ingengenes.lab.AnimalGeneData;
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
 * DNA Sequencer: reads the purified DNA and writes the 72-letter strand (A, C, G, T) plus the numeric gene codes.
 * Unreadable letters become gaps; the lower the integrity, the more gaps. Slots: 0 purified DNA, 1 DNA sample.
 */
public class DnaSequencerBlockEntity extends LabMachineBlockEntity {
    public DnaSequencerBlockEntity(BlockPos pos, BlockState state) {
        super(LabRegistries.SEQUENCER_BE.get(), pos, state, LabMachine.SEQUENCER);
    }

    @Override
    protected boolean canProcess() {
        return kind.accepts(0, items.get(0)) && items.get(1).isEmpty();
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        if (items.get(0).is(LabRegistries.ANIMAL_DNA.get())) {
            // 2.0.12: living animals have complete DNA: the sequencer reads the whole strand
            AnimalGeneData animal = AnimalSampleItem.data(items.get(0));
            if (animal == null) animal = new AnimalGeneData("minecraft:chicken", 70, "");
            AnimalDonor donor = animal.donor();
            ItemStack genes = new ItemStack(LabRegistries.ANIMAL_GENES.get());
            genes.set(LabRegistries.ANIMAL_GENE_DATA.get(), animal.withPurity(animal.purity() - random.nextInt(4))
                    .withGenes(donor != null ? donor.strand() : AnimalDonor.CHICKEN.strand()));
            items.set(1, genes);
            items.get(0).shrink(1);
            return;
        }
        SampleData data = LabSampling.ensure(items.get(0), level, worldPosition, random);
        data = LabSampling.degrade(data, 0, 5, random);
        // 2.0.22: contamination becomes wrong letters (foreign) and can make the race marker read as another region
        com.ingen.ingengenes.lab.DnaPurity.Read read = com.ingen.ingengenes.lab.DnaPurity.contaminate(
                LabSampling.sequence(data, random), data.purityValue(), data.regionEnum(), random);
        data = data.withSequence(read.strand()).withForeign(data.foreign() + read.contaminants())
                .withPurity(data.purityValue());
        ItemStack sample = new ItemStack(LabRegistries.DNA_SAMPLE.get());
        LabSampling.set(sample, data);
        items.set(1, sample);
        items.get(0).shrink(1);
    }
}
