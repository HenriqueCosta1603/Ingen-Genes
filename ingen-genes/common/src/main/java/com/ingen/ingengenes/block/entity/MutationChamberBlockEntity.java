package com.ingen.ingengenes.block.entity;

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
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;

/**
 * 2.0.20: Mutation Chamber. Slots: 0 complete DNA sample, 1 radiation catalyst, 2 fuel (optional, 2x speed),
 * 3 mutated sample. The GUI picks the target gene (buttons 0-5) and the direction (button {@link #TOGGLE_DIR}: raise or
 * lower). {@code extra} keeps the choice: locus + 8 when lowering.
 * <p>Odds come from {@link GeneLab#mutationOdds} and are shown in the GUI before starting:
 * <ul>
 *   <li>success: the chosen gene moves 6-13 codon steps the chosen way (about 10-20 points);</li>
 *   <li>negative: it moves 4-9 steps the other way, 1-2 letters scramble and the sample loses 10% integrity;</li>
 *   <li>aberration: ABERRANT mutation, 5-9 scrambled letters, -15% integrity.</li>
 * </ul>
 */
public class MutationChamberBlockEntity extends LabMachineBlockEntity {
    public static final int TOGGLE_DIR = 10;

    public MutationChamberBlockEntity(BlockPos pos, BlockState state) {
        super(GeneLabRegistries.MUTATION_BE.get(), pos, state, LabMachine.MUTATION_CHAMBER);
    }

    public static int locus(int extra) {
        return Math.max(0, Math.min(5, extra & 7));
    }

    public static boolean lowering(int extra) {
        return (extra & 8) != 0;
    }

    @Override
    public boolean onButton(Player player, int id) {
        if (id >= 0 && id < 6) {
            extra = (extra & 8) | id;
        } else if (id == TOGGLE_DIR) {
            extra ^= 8;
        } else {
            return false;
        }
        progress = 0;
        setChanged();
        return true;
    }

    @Override
    protected boolean canProcess() {
        return items.get(3).isEmpty() && HybridComposerBlockEntity.complete(items.get(0)) != null
                && items.get(1).is(LabMachine.RADIATION);
    }

    @Override
    protected void whileWorking(ServerLevel level) {
        if (progress % 8 == 0) {
            level.sendParticles(ParticleTypes.GLOW, worldPosition.getX() + 0.5D, worldPosition.getY() + 1.05D,
                    worldPosition.getZ() + 0.5D, 2, 0.25D, 0.05D, 0.25D, 0.02D);
        }
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        SampleData data = HybridComposerBlockEntity.complete(items.get(0));
        if (data == null) return;
        int locus = locus(extra);
        int dir = lowering(extra) ? -1 : 1;
        int[] odds = GeneLab.mutationOdds(data.integrity(), data.foreign(), !data.mutation().isEmpty());
        int roll = random.nextInt(100);
        SampleData out;
        if (roll < odds[0]) {
            out = data.withSequence(GeneLab.shiftGene(data.sequence(), locus, dir * (6 + random.nextInt(8))));
        } else if (roll < odds[0] + odds[1]) {
            int n = 1 + random.nextInt(2);
            String s = GeneLab.shiftGene(data.sequence(), locus, -dir * (4 + random.nextInt(6)));
            out = data.withSequence(GeneLab.scramble(s, n, random::nextInt)).withForeign(data.foreign() + n)
                    .withIntegrity(data.integrity() - 10);
        } else {
            int n = 5 + random.nextInt(5);
            out = data.withSequence(GeneLab.scramble(data.sequence(), n, random::nextInt)).withForeign(data.foreign() + n)
                    .withIntegrity(data.integrity() - 15).withMutation(DinoMutation.ABERRANT.id);
        }
        out = out.withEdits(data.edits() + 6); // 2.0.21: an induced mutation is a forced edit (genetic stress)
        ItemStack result = new ItemStack(LabRegistries.DNA_SAMPLE.get());
        LabSampling.set(result, out);
        items.set(3, result);
        items.get(0).shrink(1);
        items.get(1).shrink(1);
        level.playSound(null, worldPosition, SoundEvents.BEACON_POWER_SELECT, SoundSource.BLOCKS, 0.6F, 1.6F);
    }
}
