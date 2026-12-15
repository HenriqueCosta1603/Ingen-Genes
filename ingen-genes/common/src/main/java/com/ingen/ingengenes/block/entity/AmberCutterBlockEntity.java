package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.lab.BodyPart;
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
 * Amber Cutter: opens the amber and frees what is inside.
 * Mosquito: blood sample of the dinosaur it bit. Other insect: only sometimes it carried dinosaur tissue.
 * Empty amber: no DNA, only amber shards. Slots: 0 amber, 1 sample, 2 amber shards.
 */
public class AmberCutterBlockEntity extends LabMachineBlockEntity {
    public static final float INSECT_DNA_CHANCE = 0.3f;

    public AmberCutterBlockEntity(BlockPos pos, BlockState state) {
        super(LabRegistries.AMBER_CUTTER_BE.get(), pos, state, LabMachine.AMBER_CUTTER);
    }

    @Override
    protected boolean canProcess() {
        return kind.accepts(0, items.get(0)) && items.get(1).isEmpty()
                && fits(2, new ItemStack(LabRegistries.AMBER_SHARD.get(), 2));
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        ItemStack amber = items.get(0);
        SampleData data = LabSampling.ensure(amber, level, worldPosition, random);
        SourceType type = data.sourceEnum().isAmber() ? data.sourceEnum() : SourceType.AMBER_MOSQUITO;

        boolean hasDna = type == SourceType.AMBER_MOSQUITO
                || (type == SourceType.AMBER_INSECT && random.nextFloat() < INSECT_DNA_CHANCE);
        if (hasDna) {
            // 2.0.13: the species was decided when the amber was found; opening it identifies the blood
            if (!data.hasSpecies()) data = LabSampling.withOrigin(data, data.regionEnum().rollSpecies(random, type), random);
            data = data.withSource(type).withPart(BodyPart.BLOOD).withIdentified(true);
            data = data.withIntegrity(Math.round(data.integrity() * type.dnaFactor));
            data = LabSampling.degrade(data, 0, 5, random);
            data = com.ingen.ingengenes.lab.DnaPurity.step(data, -3, 0, random); // 2.0.22: air touches the blood
            ItemStack sample = new ItemStack(LabRegistries.AMBER_SAMPLE.get());
            LabSampling.set(sample, data);
            items.set(1, sample);
        }
        output(2, new ItemStack(LabRegistries.AMBER_SHARD.get(), hasDna ? 1 : 2));
        amber.shrink(1);
    }
}
