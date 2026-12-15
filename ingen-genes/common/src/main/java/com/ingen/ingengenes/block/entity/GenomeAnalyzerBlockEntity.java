package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.item.SampleItem;
import com.ingen.ingengenes.lab.BodyPart;
import com.ingen.ingengenes.lab.CatalogData;
import com.ingen.ingengenes.lab.FossilCatalog;
import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.lab.SampleData;
import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.registry.GeneLabRegistries;
import com.ingen.ingengenes.registry.LabRegistries;
import com.ingen.ingengenes.registry.ModRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;

/**
 * 2.0.20: Genome Analyzer. Slots: 0 item to read (DNA chain, animal genes, gene fragment, dinosaur egg, cloned egg),
 * 1 Field Guide (optional), 2 analysed item. The item moves to slot 2 after the scan; the GUI then shows its species,
 * race, sex, age and the 6 genes (read on the client from the item's own data component, which the server syncs).
 * With the Field Guide in slot 1, a dinosaur sample of a known body part is written into the guide's fossil catalogue
 * (only the first time that part is seen, so the guide's count is not inflated).
 */
public class GenomeAnalyzerBlockEntity extends LabMachineBlockEntity {
    public GenomeAnalyzerBlockEntity(BlockPos pos, BlockState state) {
        super(GeneLabRegistries.ANALYZER_BE.get(), pos, state, LabMachine.GENOME_ANALYZER);
    }

    @Override
    protected boolean canProcess() {
        return items.get(2).isEmpty() && items.get(0).is(LabMachine.ANALYZABLE);
    }

    @Override
    protected void whileWorking(ServerLevel level) {
        if (progress % 10 == 0) {
            level.sendParticles(ParticleTypes.ELECTRIC_SPARK, worldPosition.getX() + 0.5D, worldPosition.getY() + 1.02D,
                    worldPosition.getZ() + 0.5D, 2, 0.25D, 0.02D, 0.25D, 0.02D);
        }
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        ItemStack in = items.get(0);
        ItemStack out = in.split(1);
        items.set(2, out);
        boolean news = false;
        SampleData data = LabSampling.get(out);
        ItemStack guide = items.get(1);
        boolean hidden = out.getItem() instanceof SampleItem s && (s.isRaw() || (s.isFossil() && data != null && !data.identified()));
        if (data != null && data.hasSpecies() && !hidden && guide.is(ModRegistries.FIELD_GUIDEBOOK.get())) {
            BodyPart part = data.partEnum();
            CatalogData catalog = guide.getOrDefault(LabRegistries.CATALOG_DATA.get(), CatalogData.EMPTY);
            CatalogData.Entry entry = catalog.get(data.species());
            if (part != null && (entry == null || !entry.hasFound(part))) {
                CatalogData.Recorded rec = catalog.record(data.species(), part, FossilCatalog.of(data.species()));
                guide.set(LabRegistries.CATALOG_DATA.get(), rec.data());
                news = true;
            }
        }
        level.playSound(null, worldPosition, news ? SoundEvents.PLAYER_LEVELUP : SoundEvents.UI_CARTOGRAPHY_TABLE_TAKE_RESULT,
                SoundSource.BLOCKS, news ? 0.5F : 0.8F, 1.2F);
    }
}
