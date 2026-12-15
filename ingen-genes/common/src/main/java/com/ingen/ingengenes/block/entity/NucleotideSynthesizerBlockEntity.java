package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.registry.GeneLabRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;

/**
 * 2.0.20: Nucleotide Synthesizer. Slots: 0 material, 1 empty vial, 2 fuel (optional, doubles the speed), 3 flasks.
 * The material decides the base (item tags {@code ingen_genes:nucleotide_source/*}): sand -> A (adenine),
 * coal / charcoal -> C (cytosine), lapis -> G (guanine), bone meal -> T (thymine). One material + one vial = 2 flasks.
 */
public class NucleotideSynthesizerBlockEntity extends LabMachineBlockEntity {
    public static final int FLASKS_PER_RUN = 2;

    public NucleotideSynthesizerBlockEntity(BlockPos pos, BlockState state) {
        super(GeneLabRegistries.SYNTHESIZER_BE.get(), pos, state, LabMachine.NUCLEOTIDE_SYNTHESIZER);
    }

    private ItemStack result() {
        char base = LabMachine.synthesizedBase(items.get(0));
        return base == 0 ? ItemStack.EMPTY : new ItemStack(GeneLabRegistries.flask(base), FLASKS_PER_RUN);
    }

    @Override
    protected boolean canProcess() {
        ItemStack result = result();
        return !result.isEmpty() && items.get(1).is(com.ingen.ingengenes.registry.LabRegistries.EMPTY_VIAL.get()) && fits(3, result);
    }

    @Override
    protected void whileWorking(ServerLevel level) {
        if (progress % 16 == 0) {
            level.sendParticles(ParticleTypes.BUBBLE_POP, worldPosition.getX() + 0.5D, worldPosition.getY() + 1.02D,
                    worldPosition.getZ() + 0.5D, 3, 0.2D, 0.02D, 0.2D, 0.01D);
        }
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        ItemStack result = result();
        if (result.isEmpty()) return;
        output(3, result);
        items.get(0).shrink(1);
        items.get(1).shrink(1);
    }
}
