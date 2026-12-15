package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.genetics.DinoVariant;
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
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import org.jetbrains.annotations.Nullable;

/**
 * 2.0.20: Race Generator. Slots: 0 complete DNA sample, 1-4 flasks A / C / G / T, 5 sample with the new race.
 * Buttons 0 / 1 / 2 pick the target race (130001 forest, 130002 desert, 130003 arctic), kept in {@code extra} as 1-3.
 * <p>Rewrites the race marker and the region signature (codons 2 and 4 of gene 130), one flask per changed letter.
 * Only works when the DNA has a compatible base ({@link GeneLab#raceCompatible}): its clade must have lived in that
 * race's region.
 */
public class RaceGeneratorBlockEntity extends LabMachineBlockEntity {
    public RaceGeneratorBlockEntity(BlockPos pos, BlockState state) {
        super(GeneLabRegistries.RACE_BE.get(), pos, state, LabMachine.RACE_GENERATOR);
    }

    @Nullable
    public static DinoVariant target(int extra) {
        return extra >= 1 && extra <= 3 ? DinoVariant.values()[extra - 1] : null;
    }

    /** The strand the sample would get, or null if the change is impossible / pointless. */
    @Nullable
    public static String result(ItemStack stack, int extra) {
        SampleData data = HybridComposerBlockEntity.complete(stack);
        DinoVariant target = target(extra);
        if (data == null || target == null || !GeneLab.raceCompatible(data.species(), target)) return null;
        if (GeneLab.raceOf(data.sequence()) == target) return null;
        return GeneLab.withRace(data.sequence(), target);
    }

    private int[] cost() {
        SampleData data = LabSampling.get(items.get(0));
        String next = result(items.get(0), extra);
        return data == null || next == null ? new int[4] : GeneLab.editCost(data.sequence(), next);
    }

    @Override
    public boolean onButton(Player player, int id) {
        if (id < 0 || id > 2) return false;
        extra = id + 1;
        progress = 0;
        setChanged();
        return true;
    }

    @Override
    protected boolean canProcess() {
        return items.get(5).isEmpty() && result(items.get(0), extra) != null && hasFlasks(cost());
    }

    @Override
    protected void whileWorking(ServerLevel level) {
        if (progress % 15 == 0) {
            level.sendParticles(ParticleTypes.COMPOSTER, worldPosition.getX() + 0.5D, worldPosition.getY() + 1.05D,
                    worldPosition.getZ() + 0.5D, 3, 0.2D, 0.05D, 0.2D, 0.0D);
        }
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        SampleData data = LabSampling.get(items.get(0));
        String next = result(items.get(0), extra);
        if (data == null || next == null) return;
        useFlasks(cost());
        ItemStack out = new ItemStack(LabRegistries.DNA_SAMPLE.get());
        LabSampling.set(out, data.withSequence(next).withEdits(data.edits() + 3)); // 2.0.21: forced edit
        items.set(5, out);
        items.get(0).shrink(1);
    }
}
