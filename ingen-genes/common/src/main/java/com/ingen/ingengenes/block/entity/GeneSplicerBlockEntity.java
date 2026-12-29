package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.lab.AnimalDonor;
import com.ingen.ingengenes.lab.AnimalGeneData;
import com.ingen.ingengenes.lab.FossilRegion;
import com.ingen.ingengenes.lab.GeneAnimal;
import com.ingen.ingengenes.lab.GeneFragmentData;
import com.ingen.ingengenes.item.GeneFragmentItem;
import com.ingen.ingengenes.genetics.ExtraGene;
import com.ingen.ingengenes.genetics.ExtraGenes;
import com.ingen.ingengenes.genetics.GeneEditing;
import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.lab.SampleData;
import com.ingen.ingengenes.item.AnimalSampleItem;
import com.ingen.ingengenes.genetics.DnaGenome;
import com.ingen.ingengenes.genetics.GeneticInheritance;
import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.registry.LabRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;

import java.util.ArrayList;
import java.util.List;

/**
 * 2.0.12: Gene Splicer. Fills gaps ('-') of a dinosaur DNA sample with the sequenced genes of a living animal.
 * Slots: 0 DNA sample with gaps, 1 animal genes or (2.0.13) a second DNA sample of the same species, 2 completed sample.
 * <p>2.0.13: two samples of the same species (e.g. a skull and a leg) fill each other's gaps with faithful letters;
 * a gene whose letters came mostly from the second sample takes its origin ("Speed - T. rex - Hind Limb").
 * Samples of different species are refused: their genes only meet in a hybrid, on purpose.
 * <ul>
 *   <li>How many gaps: the animal's fill rate times the purity of its sample (a chicken fills ~80%, a cow ~50%).</li>
 *   <li>How faithful: the animal's compatibility with the dinosaur's group. A filled letter is faithful with that
 *       chance; otherwise it is foreign and becomes a mutation when the egg is made.</li>
 *   <li>The letters come from the animal's own strand, so its signature gene shows up in the dinosaur.</li>
 * </ul>
 * <p>2.0.75: a vial set to one of the animal's own genes ({@link ExtraGene}, picked by using the vial) writes that gene into any sequenced
 * sample, with or without gaps.
 */
public class GeneSplicerBlockEntity extends LabMachineBlockEntity {
    public GeneSplicerBlockEntity(BlockPos pos, BlockState state) {
        super(LabRegistries.SPLICER_BE.get(), pos, state, LabMachine.GENE_SPLICER);
    }

    private static boolean hasGaps(ItemStack stack) {
        SampleData data = LabSampling.get(stack);
        return data != null && data.isSequenced() && data.hasSpecies() && data.sequence().indexOf('-') >= 0;
    }

    /** 2.0.13: second slot holds a sequenced sample of the same species as the first. */
    public static boolean sameSpeciesDonor(ItemStack first, ItemStack second) {
        SampleData a = LabSampling.get(first);
        SampleData b = LabSampling.get(second);
        return second.is(LabRegistries.DNA_SAMPLE.get()) && a != null && b != null && b.isSequenced() && b.hasSpecies()
                && a.species().equals(b.species());
    }

    /** 2.0.19: slot 1 holds a Gene Fragment whose gene still has gaps in the sample of slot 0. */
    public static boolean fragmentFits(ItemStack sample, ItemStack fragment) {
        SampleData data = LabSampling.get(sample);
        GeneFragmentData frag = GeneFragmentItem.data(fragment);
        return data != null && frag != null && frag.source() != null && data.isSequenced() && data.hasSpecies()
                && GeneEditing.hasGaps(data.sequence(), frag.locus());
    }

    /** 2.0.75: the extra gene chosen in the vial of the second slot, or null. */
    @org.jetbrains.annotations.Nullable
    public static ExtraGene extraGene(ItemStack stack) {
        GeneFragmentData frag = GeneFragmentItem.data(stack);
        if (frag != null) return frag.extraGene();
        AnimalGeneData genes = AnimalSampleItem.data(stack);
        return genes == null ? null : genes.extraGene();
    }

    /** 2.0.75: why this gene does not go into that sample, or null when it does. The sample may have gaps or not. */
    @org.jetbrains.annotations.Nullable
    public static net.minecraft.network.chat.Component refusal(ItemStack sample, ExtraGene gene) {
        SampleData data = LabSampling.get(sample);
        if (data == null || !data.isSequenced() || !data.hasSpecies() || !DinoSpecies.exists(data.species())) return net.minecraft.network.chat.Component.translatable("gui.ingen_genes.gene_splicer.extra.no_sample");
        return ExtraGenes.refusal(data.extras(), gene, data.species());
    }

    /** 2.0.75: writes one gene of a living animal next to the 72 letters. An unclean vial brings some foreign letters along. */
    private void insert(ExtraGene gene, RandomSource random) {
        SampleData data = LabSampling.get(items.get(0));
        if (data == null) return;
        GeneFragmentData frag = GeneFragmentItem.data(items.get(1));
        AnimalGeneData genes = AnimalSampleItem.data(items.get(1));
        int purity = frag != null ? frag.purity() : genes != null ? genes.purity() : 50;
        int foreign = random.nextInt(1 + (100 - Math.max(0, Math.min(100, purity))) / 12);
        ItemStack out = new ItemStack(LabRegistries.DNA_SAMPLE.get());
        LabSampling.set(out, data.withExtras(ExtraGenes.with(data.extras(), gene)).withSplice(data.sequence(), foreign, gene.donor));
        items.set(2, out);
        items.get(0).shrink(1);
        items.get(1).shrink(1);
    }

    @Override
    protected boolean canProcess() {
        ExtraGene extra = extraGene(items.get(1));
        if (extra != null) return items.get(2).isEmpty() && kind.accepts(1, items.get(1)) && refusal(items.get(0), extra) == null;
        if (!items.get(2).isEmpty() || !hasGaps(items.get(0))) return false;
        if (items.get(1).is(LabRegistries.GENE_FRAGMENT.get())) return fragmentFits(items.get(0), items.get(1));
        if (items.get(1).is(LabRegistries.DNA_SAMPLE.get())) return sameSpeciesDonor(items.get(0), items.get(1));
        AnimalGeneData genes = AnimalSampleItem.data(items.get(1));
        return kind.accepts(1, items.get(1)) && genes != null && genes.donor() != null && !genes.genes().isEmpty();
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        ExtraGene extra = extraGene(items.get(1));
        if (extra != null) {
            insert(extra, random);
            return;
        }
        if (items.get(1).is(LabRegistries.DNA_SAMPLE.get())) {
            mergeSameSpecies();
            return;
        }
        if (items.get(1).is(LabRegistries.GENE_FRAGMENT.get())) {
            completeWithFragment(random);
            return;
        }
        SampleData data = LabSampling.get(items.get(0));
        AnimalGeneData genes = AnimalSampleItem.data(items.get(1));
        if (data == null || genes == null || genes.donor() == null) return;
        AnimalDonor donor = genes.donor();
        DinoSpecies spec = DinoSpecies.get(data.species());
        int compat = donor.compat(spec.clade());

        StringBuilder strand = new StringBuilder(GeneticInheritance.normalise(data.sequence()));
        String animal = GeneticInheritance.normalise(genes.genes());
        int[] filledPerGene = new int[SampleData.GENES];
        List<Integer> gaps = new ArrayList<>();
        for (int i = 0; i < strand.length(); i++) {
            if (strand.charAt(i) == '-') gaps.add(i);
        }
        int toFill = Math.max(1, Math.round(gaps.size() * donor.fillRate * genes.purity() / 100.0F));
        int foreign = 0;
        char[] bases = {'A', 'C', 'G', 'T'};
        for (int n = 0; n < toFill && !gaps.isEmpty(); n++) {
            int pos = gaps.remove(random.nextInt(gaps.size()));
            char letter = animal.charAt(pos) != '-' ? animal.charAt(pos) : bases[random.nextInt(4)];
            if (random.nextInt(100) >= compat) {
                foreign++;
                // a poorly matching animal sometimes gives a letter that does not even match its own strand
                if (random.nextBoolean()) letter = bases[random.nextInt(4)];
            }
            strand.setCharAt(pos, letter);
            filledPerGene[pos / DnaGenome.LOCUS_LENGTH]++;
        }
        // 2.0.13: a gene filled mostly by the animal says so
        String[] origins = data.originArray();
        for (int g = 0; g < SampleData.GENES; g++) {
            if (filledPerGene[g] * 2 > DnaGenome.LOCUS_LENGTH) origins[g] = donor.entityId;
        }
        ItemStack out = new ItemStack(LabRegistries.DNA_SAMPLE.get());
        LabSampling.set(out, data.withSplice(strand.toString(), foreign, donor.entityId).withOrigins(origins));
        items.set(2, out);
        items.get(0).shrink(1);
        items.get(1).shrink(1);
    }

    /**
     * 2.0.19: completes ONE gene with a Gene Fragment of a living gene-donor animal: every gap of that locus is
     * filled (gene codon faithful, filler letters by the animal's compatibility, race block rebuilt from the fossil's
     * region so the race never changes). The gene then says it came from that animal.
     */
    private void completeWithFragment(RandomSource random) {
        SampleData data = LabSampling.get(items.get(0));
        GeneFragmentData frag = GeneFragmentItem.data(items.get(1));
        if (data == null || frag == null || frag.source() == null) return;
        GeneAnimal animal = frag.source();
        DinoSpecies spec = DinoSpecies.get(data.species());
        FossilRegion region = data.regionEnum();
        GeneEditing.Completion done = GeneEditing.complete(data.sequence(), frag.locus(), frag.letters(),
                animal.compat(spec.clade()), frag.purity(), region.raceCodon, region.markerCodon, region.signature,
                random::nextInt);
        String[] origins = data.originArray();
        if (done.filled() * 2 > DnaGenome.LOCUS_LENGTH) origins[frag.locus()] = animal.entityId();
        ItemStack out = new ItemStack(LabRegistries.DNA_SAMPLE.get());
        LabSampling.set(out, data.withSplice(done.strand(), done.foreign(), animal.entityId()).withOrigins(origins));
        items.set(2, out);
        items.get(0).shrink(1);
        items.get(1).shrink(1);
    }

    /** 2.0.13: fills the gaps of slot 0 with the letters slot 1 could read (same species, so nothing is foreign). */
    private void mergeSameSpecies() {
        SampleData a = LabSampling.get(items.get(0));
        SampleData b = LabSampling.get(items.get(1));
        if (a == null || b == null) return;
        StringBuilder strand = new StringBuilder(GeneticInheritance.normalise(a.sequence()));
        String other = GeneticInheritance.normalise(b.sequence());
        String[] origins = a.originArray();
        String[] otherOrigins = b.originArray();
        for (int g = 0; g < SampleData.GENES; g++) {
            int start = g * DnaGenome.LOCUS_LENGTH;
            int own = 0;
            int filled = 0;
            for (int i = start; i < start + DnaGenome.LOCUS_LENGTH; i++) {
                if (strand.charAt(i) != '-') {
                    own++;
                } else if (other.charAt(i) != '-') {
                    strand.setCharAt(i, other.charAt(i));
                    filled++;
                }
            }
            if (filled > own) origins[g] = otherOrigins[g];
        }
        SampleData merged = a.withSequence(strand.toString()).withOrigins(origins)
                .withIntegrity(Math.max(a.integrity(), b.integrity()));
        ItemStack out = new ItemStack(LabRegistries.DNA_SAMPLE.get());
        LabSampling.set(out, merged);
        items.set(2, out);
        items.get(0).shrink(1);
        items.get(1).shrink(1);
    }
}
