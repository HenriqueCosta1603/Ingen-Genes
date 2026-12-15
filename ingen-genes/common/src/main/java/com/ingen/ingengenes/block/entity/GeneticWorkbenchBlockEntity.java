package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.genetics.DnaGenome;
import com.ingen.ingengenes.genetics.GeneLab;
import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.lab.SampleData;
import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.registry.GeneLabRegistries;
import com.ingen.ingengenes.registry.LabRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import org.jetbrains.annotations.Nullable;

/**
 * 2.0.20: Genetic Workbench, the genome editor. Slots: 0 complete DNA sample, 1-4 flasks A / C / G / T, 5 edited sample.
 * <p>The GUI shows the 72 letters (6 loci x 4 codons). Clicking a letter changes it in a draft kept here on the
 * server (menu button id = position * 4 + base); the draft travels back to the client in 9 data slots (8 letters of
 * 2 bits per 16-bit slot). "Apply" (button {@link #APPLY}) starts the edit: one flask of the new letter per changed
 * letter, and each letter has {@link GeneLab#editErrorChance} percent to come out as a random other letter (a
 * mutation, counted as a foreign letter). The race block (marker + region signature of gene 130) is locked here: that
 * is the Race Generator's job.
 */
public class GeneticWorkbenchBlockEntity extends LabMachineBlockEntity {
    public static final int APPLY = 300;
    public static final int RESET = 301;
    public static final int DRAFT_WORDS = 9;
    public static final int FLAG_PENDING = 1;
    public static final int FLAG_SAMPLE = 2;

    private String draft = "";
    private int sampleHash;
    private boolean pending;

    public GeneticWorkbenchBlockEntity(BlockPos pos, BlockState state) {
        super(GeneLabRegistries.WORKBENCH_BE.get(), pos, state, LabMachine.GENETIC_WORKBENCH);
    }

    /** A sequenced sample of a known species with no gaps. */
    @Nullable
    public static SampleData editable(ItemStack stack) {
        SampleData data = stack.is(LabRegistries.DNA_SAMPLE.get()) ? LabSampling.get(stack) : null;
        return data != null && data.isComplete() && DinoSpecies.exists(data.species()) ? data : null;
    }

    @Override
    protected void beforeTick() {
        SampleData data = editable(items.get(0));
        if (data == null) {
            if (sampleHash != 0 || pending || !draft.isEmpty()) {
                sampleHash = 0;
                pending = false;
                draft = "";
                setChanged();
            }
            return;
        }
        int hash = data.sequence().hashCode() * 31 + data.species().hashCode();
        if (hash == 0) hash = 1;
        if (hash != sampleHash || draft.length() != DnaGenome.TOTAL_LENGTH) {
            sampleHash = hash;
            draft = data.sequence();
            pending = false;
            setChanged();
        }
    }

    private int[] cost() {
        SampleData data = editable(items.get(0));
        return data == null ? new int[4] : GeneLab.editCost(data.sequence(), draft);
    }

    @Override
    protected boolean canProcess() {
        if (!pending || editable(items.get(0)) == null || !items.get(5).isEmpty()) return false;
        int[] cost = cost();
        return GeneLab.total(cost) > 0 && hasFlasks(cost);
    }

    @Override
    public boolean onButton(Player player, int id) {
        SampleData data = editable(items.get(0));
        if (data == null || draft.length() != DnaGenome.TOTAL_LENGTH) return false;
        if (id >= 0 && id < DnaGenome.TOTAL_LENGTH * 4) {
            int pos = id / 4;
            if (pending || !GeneLab.editable(pos)) return false;
            StringBuilder sb = new StringBuilder(draft);
            sb.setCharAt(pos, GeneLab.BASES.charAt(id % 4));
            draft = sb.toString();
            setChanged();
            return true;
        }
        if (id == APPLY) {
            int[] cost = cost();
            if (GeneLab.total(cost) == 0 || !hasFlasks(cost)) return false;
            pending = true;
            setChanged();
            return true;
        }
        if (id == RESET) {
            draft = data.sequence();
            pending = false;
            progress = 0;
            setChanged();
            return true;
        }
        return false;
    }

    @Override
    protected int customData(int index) {
        if (index < DRAFT_WORDS) {
            int word = 0;
            for (int j = 0; j < 8; j++) {
                int pos = index * 8 + j;
                int b = pos < draft.length() ? GeneLab.BASES.indexOf(draft.charAt(pos)) : 0;
                word |= Math.max(0, b) << (2 * j);
            }
            return (short) word;
        }
        return (pending ? FLAG_PENDING : 0) | (draft.length() == DnaGenome.TOTAL_LENGTH ? FLAG_SAMPLE : 0);
    }

    /** Client side: rebuilds the 72-letter draft from the 9 synced words. */
    public static String decodeDraft(int[] words) {
        StringBuilder sb = new StringBuilder(DnaGenome.TOTAL_LENGTH);
        for (int pos = 0; pos < DnaGenome.TOTAL_LENGTH; pos++) {
            int word = words[pos / 8] & 0xFFFF;
            sb.append(GeneLab.BASES.charAt((word >> (2 * (pos % 8))) & 3));
        }
        return sb.toString();
    }

    @Override
    protected void whileWorking(ServerLevel level) {
        if (progress % 10 == 0) {
            level.sendParticles(ParticleTypes.ENCHANT, worldPosition.getX() + 0.5D, worldPosition.getY() + 1.1D,
                    worldPosition.getZ() + 0.5D, 4, 0.25D, 0.1D, 0.25D, 0.2D);
        }
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        SampleData data = editable(items.get(0));
        if (data == null) return;
        int[] cost = cost();
        int chance = GeneLab.editErrorChance(data.integrity(), data.foreign());
        StringBuilder out = new StringBuilder(draft);
        int errors = 0;
        for (int i = 0; i < DnaGenome.TOTAL_LENGTH; i++) {
            if (out.charAt(i) == data.sequence().charAt(i)) continue;
            if (random.nextInt(100) < chance) {
                char wrong;
                do {
                    wrong = GeneLab.BASES.charAt(random.nextInt(4));
                } while (wrong == draft.charAt(i));
                out.setCharAt(i, wrong);
                errors++;
            }
        }
        useFlasks(cost);
        // 2.0.21: every edited letter is a forced edit (genetic stress)
        SampleData edited = data.withSequence(out.toString()).withForeign(data.foreign() + errors)
                .withEdits(data.edits() + GeneLab.total(cost));
        ItemStack result = new ItemStack(LabRegistries.DNA_SAMPLE.get());
        LabSampling.set(result, edited);
        items.set(5, result);
        items.get(0).shrink(1);
        pending = false;
        level.sendParticles(errors > 0 ? ParticleTypes.SMOKE : ParticleTypes.HAPPY_VILLAGER, worldPosition.getX() + 0.5D,
                worldPosition.getY() + 1.1D, worldPosition.getZ() + 0.5D, 8, 0.3D, 0.1D, 0.3D, 0.0D);
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        tag.putString("Draft", draft);
        tag.putInt("SampleHash", sampleHash);
        tag.putBoolean("Pending", pending);
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        draft = tag.getString("Draft");
        sampleHash = tag.getInt("SampleHash");
        pending = tag.getBoolean("Pending");
    }
}
