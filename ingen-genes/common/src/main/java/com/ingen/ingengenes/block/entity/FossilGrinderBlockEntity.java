package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.lab.SampleData;
import com.ingen.ingengenes.lab.SourceType;
import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.registry.LabRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Fossil Grinder: turns a cleaned fossil into fossil powder. How much DNA survives depends on the fossil type
 * (a tooth keeps much more than a footprint). Slots: 0 fossil, 1 powder.
 */
public class FossilGrinderBlockEntity extends LabMachineBlockEntity {
    public FossilGrinderBlockEntity(BlockPos pos, BlockState state) {
        super(LabRegistries.GRINDER_BE.get(), pos, state, LabMachine.GRINDER);
    }

    @Override
    protected boolean canProcess() {
        return kind.accepts(0, items.get(0)) && items.get(1).isEmpty();
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        SampleData data = LabSampling.ensure(items.get(0), level, worldPosition, random);
        // 2.0.13: a body part keeps its own share of DNA; trace fossils (footprint, eggshell) keep the material's
        SourceType material = data.sourceEnum();
        boolean trace = material == SourceType.FOOTPRINT || material == SourceType.EGGSHELL || material == SourceType.COPROLITE;
        float factor = data.partEnum() != null && !trace ? data.partEnum().dnaFactor : material.dnaFactor;
        data = data.withIntegrity(Math.round(data.integrity() * factor));
        data = LabSampling.degrade(data, 2, 8, random);
        data = com.ingen.ingengenes.lab.DnaPurity.step(data, -5, -2, random); // 2.0.22: rock dust gets into the powder
        ItemStack powder = new ItemStack(LabRegistries.FOSSIL_POWDER.get());
        LabSampling.set(powder, data);
        items.set(1, powder);
        items.get(0).shrink(1);
    }
}
