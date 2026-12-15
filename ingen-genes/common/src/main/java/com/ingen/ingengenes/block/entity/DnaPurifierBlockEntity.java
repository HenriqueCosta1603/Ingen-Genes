package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.genetics.GeneEditing;
import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.lab.SampleData;
import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.registry.LabRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;

/**
 * 2.0.19: DNA Purifier. Slots: 0 complete DNA sample (no gaps), 1 purified sample.
 * Joins the genes of the strand back onto the species' reference: every gene keeps its value (first codon of each
 * locus), the race marker and the region signature stay, and the filler letters return to the species, which removes
 * the foreign letters (mutations) collected while completing it. Readability goes to 100%. The sex of the future
 * animal is not part of the strand (the incubator temperature decides it), so it is not touched either.
 */
public class DnaPurifierBlockEntity extends LabMachineBlockEntity {
    public DnaPurifierBlockEntity(BlockPos pos, BlockState state) {
        super(LabRegistries.PURIFIER_BE.get(), pos, state, LabMachine.DNA_PURIFIER);
    }

    /** A sequenced, gap-free sample that still has something to purify. */
    public static boolean purifiable(ItemStack stack) {
        SampleData data = LabSampling.get(stack);
        if (data == null || !data.isSequenced() || !data.hasSpecies() || data.sequence().indexOf('-') >= 0) return false;
        return data.foreign() > 0 || data.integrity() < 100 || data.purityValue() < 100
                || GeneEditing.impurity(data.sequence(), data.species()) > 0;
    }

    @Override
    protected boolean canProcess() {
        return items.get(1).isEmpty() && purifiable(items.get(0));
    }

    @Override
    protected void whileWorking(ServerLevel level) {
        if (progress % 20 == 0) {
            level.sendParticles(ParticleTypes.END_ROD, worldPosition.getX() + 0.5D, worldPosition.getY() + 1.05D,
                    worldPosition.getZ() + 0.5D, 2, 0.15D, 0.05D, 0.15D, 0.01D);
        }
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        SampleData data = LabSampling.get(items.get(0));
        if (data == null) return;
        String pure = GeneEditing.purify(data.sequence(), data.species());
        // same result as 2.0.19-2.0.21 (no lab mutation, no edit count), and 2.0.22: 100% purity
        SampleData out = data.withSequence(pure).withIntegrity(100).withForeign(0).withMutation("").withEdits(0).withPurity(100);
        ItemStack result = new ItemStack(LabRegistries.DNA_SAMPLE.get());
        LabSampling.set(result, out);
        items.set(1, result);
        items.get(0).shrink(1);
    }
}
