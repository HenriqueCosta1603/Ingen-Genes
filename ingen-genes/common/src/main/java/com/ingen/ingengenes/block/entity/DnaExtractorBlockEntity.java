package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.genetics.DinoVariant;
import com.ingen.ingengenes.genetics.DnaGenome;
import com.ingen.ingengenes.item.AnimalSampleItem;
import com.ingen.ingengenes.lab.AnimalGeneData;
import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.lab.SampleData;
import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.registry.LabRegistries;
import com.ingen.ingengenes.registry.ModRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

import java.util.Random;

/**
 * DNA Extractor. Slots: 0 sample, 1 empty vial, 2 output.
 * <ul>
 *   <li>2.0.10 chain: fossil powder or amber sample + empty vial -> crude DNA extract (keeps species/region/quality).</li>
 *   <li>Pilot (2.0.6+) kept as it was: mosquito amber or regional fossil alone -> 72-nt DNA vial.</li>
 * </ul>
 * Inventory ("Items") and progress ("ExtractProgress") use the same NBT keys as 2.0.9, so placed extractors keep their items.
 */
public class DnaExtractorBlockEntity extends LabMachineBlockEntity {
    public static final int SLOT_SAMPLE = 0;
    public static final int SLOT_VIAL = 1;
    public static final int SLOT_OUTPUT = 2;
    public static final int MAX_PROGRESS = 120;

    public DnaExtractorBlockEntity(BlockPos pos, BlockState state) {
        super(ModRegistries.DNA_EXTRACTOR_BE.get(), pos, state, LabMachine.EXTRACTOR);
    }

    private static boolean isChainSample(ItemStack stack) {
        return stack.is(LabRegistries.FOSSIL_POWDER.get()) || stack.is(LabRegistries.AMBER_SAMPLE.get());
    }

    private static boolean isPilotSample(ItemStack stack) {
        // 2.0.13: a fossil still in rock is not catalogued, so it no longer goes straight into the extractor
        return stack.is(ModRegistries.MOSQUITO_AMBER.get());
    }

    /** 2.0.12: syringe sample of a living animal. */
    private static boolean isAnimalSample(ItemStack stack) {
        return stack.is(LabRegistries.ANIMAL_SAMPLE.get());
    }

    @Override
    protected boolean canProcess() {
        ItemStack sample = items.get(SLOT_SAMPLE);
        if (!items.get(SLOT_OUTPUT).isEmpty()) return false;
        if (isAnimalSample(sample)) return items.get(SLOT_VIAL).is(LabRegistries.EMPTY_VIAL.get());
        if (isChainSample(sample)) return items.get(SLOT_VIAL).is(LabRegistries.EMPTY_VIAL.get());
        return isPilotSample(sample);
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        ItemStack sample = items.get(SLOT_SAMPLE);
        if (isAnimalSample(sample)) {
            AnimalGeneData data = AnimalSampleItem.data(sample);
            if (data == null) data = new AnimalGeneData("minecraft:chicken", 70, "");
            ItemStack dna = new ItemStack(LabRegistries.ANIMAL_DNA.get());
            dna.set(LabRegistries.ANIMAL_GENE_DATA.get(), data.withPurity(data.purity() - random.nextInt(6)));
            items.set(SLOT_OUTPUT, dna);
            sample.shrink(1);
            items.get(SLOT_VIAL).shrink(1);
        } else if (isChainSample(sample)) {
            SampleData data = LabSampling.ensure(sample, level, worldPosition, random);
            data = LabSampling.degrade(data, 5, 15, random);
            data = com.ingen.ingengenes.lab.DnaPurity.step(data, -4, -1, random); // 2.0.22: handling adds modern DNA
            ItemStack extract = new ItemStack(LabRegistries.CRUDE_DNA.get());
            LabSampling.set(extract, data);
            items.set(SLOT_OUTPUT, extract);
            sample.shrink(1);
            items.get(SLOT_VIAL).shrink(1);
        } else {
            completePilotExtraction(level, worldPosition);
        }
    }

    /** Unchanged 2.0.9 behaviour. */
    private void completePilotExtraction(Level level, BlockPos pos) {
        DinoVariant variant = DinoVariant.fromBiome(level.getBiome(pos));
        DnaGenome genome = DnaGenome.createDefault(variant, new Random(level.getRandom().nextLong()));

        ItemStack vial = new ItemStack(ModRegistries.DNA_VIAL.get());
        CompoundTag dnaTag = new CompoundTag();
        dnaTag.putString("Sequence72", genome.getSequence());
        dnaTag.putString("RaceCode", variant.getRaceCode());
        vial.set(DataComponents.CUSTOM_DATA, CustomData.of(dnaTag));
        vial.set(DataComponents.CUSTOM_NAME, Component.translatable("item.ingen_genes.dna_vial.sample", variant.getRaceCode()));

        items.get(SLOT_SAMPLE).shrink(1);
        items.set(SLOT_OUTPUT, vial);
    }

    @Override
    protected String progressKey() {
        return "ExtractProgress";
    }
}
