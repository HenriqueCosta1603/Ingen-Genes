package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.lab.DnaPurity;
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
 * Centrifuge: spins the crude extract and separates the genetic material from debris. Slots: 0 crude, 1 purified.
 * 2.0.22: raises the DNA purity; purified DNA can be spun again (more purity, less integrity).
 */
public class CentrifugeBlockEntity extends LabMachineBlockEntity {
    public CentrifugeBlockEntity(BlockPos pos, BlockState state) {
        super(LabRegistries.CENTRIFUGE_BE.get(), pos, state, LabMachine.CENTRIFUGE);
    }

    @Override
    protected boolean canProcess() {
        return kind.accepts(0, items.get(0)) && items.get(1).isEmpty();
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        SampleData data = LabSampling.ensure(items.get(0), level, worldPosition, random);
        if (items.get(0).is(LabRegistries.PURIFIED_DNA.get())) {
            // 2.0.22: a second spin separates more contamination but shears some DNA
            data = LabSampling.degrade(data, 3, 8, random);
            data = DnaPurity.raise(data, 5, 10, DnaPurity.CENTRIFUGE_CAP, random);
        } else {
            data = LabSampling.degrade(data, 0, 10, random);
            data = DnaPurity.raise(data, 8, 15, DnaPurity.CENTRIFUGE_CAP, random);
        }
        ItemStack purified = new ItemStack(LabRegistries.PURIFIED_DNA.get());
        LabSampling.set(purified, data);
        items.set(1, purified);
        items.get(0).shrink(1);
    }
}
