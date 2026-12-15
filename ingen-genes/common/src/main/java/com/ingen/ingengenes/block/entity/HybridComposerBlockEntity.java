package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.genetics.DinoMutation;
import com.ingen.ingengenes.genetics.GeneLab;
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
import org.jetbrains.annotations.Nullable;

/**
 * 2.0.20: Hybrid Composer. Slots: 0 primary DNA (gives the species, body and race), 1 secondary DNA (another species),
 * 2 fuel (optional, 2x speed), 3 hybrid DNA sample.
 * <p>Both samples must be complete and their clades compatible ({@link GeneLab#cladeCompat}, at least
 * {@link GeneLab#MIN_HYBRID_COMPAT}%). Each locus comes whole from one parent (55% primary; the race locus always from
 * the primary), every gene keeps its origin, so the sample says which genes are foreign. With
 * {@link GeneLab#aberrationChance} percent the hybrid is an aberration: ABERRANT mutation and 4-8 scrambled letters.
 * Hybrids are refused by the Embryo Calcifier on purpose: only the Cloning Tank makes their eggs.
 */
public class HybridComposerBlockEntity extends LabMachineBlockEntity {
    public HybridComposerBlockEntity(BlockPos pos, BlockState state) {
        super(GeneLabRegistries.COMPOSER_BE.get(), pos, state, LabMachine.HYBRID_COMPOSER);
    }

    @Nullable
    public static SampleData complete(ItemStack stack) {
        SampleData data = stack.is(LabRegistries.DNA_SAMPLE.get()) ? LabSampling.get(stack) : null;
        return data != null && data.isComplete() && DinoSpecies.exists(data.species()) ? data : null;
    }

    /** Compatibility of the two samples in the GUI (0 = refused / missing). */
    public static int compat(ItemStack a, ItemStack b) {
        SampleData x = complete(a);
        SampleData y = complete(b);
        return x == null || y == null ? 0 : GeneLab.hybridCompat(x.species(), y.species());
    }

    @Override
    protected boolean canProcess() {
        return items.get(3).isEmpty() && compat(items.get(0), items.get(1)) >= GeneLab.MIN_HYBRID_COMPAT;
    }

    @Override
    protected void whileWorking(ServerLevel level) {
        if (progress % 12 == 0) {
            level.sendParticles(ParticleTypes.WITCH, worldPosition.getX() + 0.5D, worldPosition.getY() + 1.05D,
                    worldPosition.getZ() + 0.5D, 3, 0.2D, 0.05D, 0.2D, 0.01D);
        }
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        SampleData a = complete(items.get(0));
        SampleData b = complete(items.get(1));
        if (a == null || b == null) return;
        int compat = GeneLab.hybridCompat(a.species(), b.species());
        GeneLab.Hybrid mix = GeneLab.mix(a.sequence(), b.sequence(), random::nextInt);
        String[] origins = a.originArray();
        String[] other = b.originArray();
        for (int g = 0; g < SampleData.GENES; g++) {
            if (mix.fromSecondary()[g]) origins[g] = other[g];
        }
        String strand = mix.strand();
        int foreign = a.foreign() + b.foreign();
        String mutation = a.mutation().isEmpty() ? b.mutation() : a.mutation();
        boolean aberration = random.nextInt(100) < GeneLab.aberrationChance(compat, a.foreign(), b.foreign());
        if (aberration) {
            int n = 4 + random.nextInt(5);
            strand = GeneLab.scramble(strand, n, random::nextInt);
            foreign += n;
            mutation = DinoMutation.ABERRANT.id;
        }
        String donors = a.donors().isEmpty() ? b.donors() : b.donors().isEmpty() ? a.donors() : a.donors() + "," + b.donors();
        SampleData hybrid = new SampleData(a.species(), a.region(), a.source(), Math.min(a.quality(), b.quality()), a.ageMa(),
                Math.min(a.integrity(), b.integrity()), strand, foreign, donors, a.part(), a.identified(), "", mutation,
                a.edits() + b.edits(), Math.min(a.purityValue(), b.purityValue()))
                .withOrigins(origins);
        ItemStack result = new ItemStack(LabRegistries.DNA_SAMPLE.get());
        LabSampling.set(result, hybrid);
        items.set(3, result);
        items.get(0).shrink(1);
        items.get(1).shrink(1);
        level.sendParticles(aberration ? ParticleTypes.SQUID_INK : ParticleTypes.HAPPY_VILLAGER, worldPosition.getX() + 0.5D,
                worldPosition.getY() + 1.1D, worldPosition.getZ() + 0.5D, 10, 0.3D, 0.1D, 0.3D, 0.0D);
    }
}
