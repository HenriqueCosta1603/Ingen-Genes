package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.item.SampleItem;
import com.ingen.ingengenes.lab.BodyPart;
import com.ingen.ingengenes.lab.CatalogData;
import com.ingen.ingengenes.lab.FossilCatalog;
import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.lab.SampleData;
import com.ingen.ingengenes.lab.SourceType;
import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.registry.LabRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;

/**
 * 2.0.13: Cataloguing Table. Studies a cleaned fossil with a brush or a spyglass (magnifier) and writes it down on
 * paper: the fossil is identified (species + body part) and becomes "Tyrannosaurus Bone - Skull". With the Field
 * Guide in its slot the find is also recorded in the guide; the first fossil of a species unlocks its catalogue page,
 * each new part fills a line of it.
 * <p>Slots: 0 unidentified fossil, 1 brush or spyglass, 2 paper, 3 Field Guide (optional, stays), 4 catalogued fossil.
 * Only catalogued fossils go into the Fossil Grinder.
 */
public class CatalogTableBlockEntity extends LabMachineBlockEntity {
    public static final int SLOT_FOSSIL = 0;
    public static final int SLOT_TOOL = 1;
    public static final int SLOT_PAPER = 2;
    public static final int SLOT_GUIDE = 3;
    public static final int SLOT_OUTPUT = 4;

    public CatalogTableBlockEntity(BlockPos pos, BlockState state) {
        super(LabRegistries.CATALOG_TABLE_BE.get(), pos, state, LabMachine.CATALOG_TABLE);
    }

    /** A cleaned fossil that was not catalogued yet. */
    public static boolean needsCataloguing(ItemStack stack) {
        return stack.getItem() instanceof SampleItem item && item.isFossil() && !SampleItem.isCatalogued(stack);
    }

    @Override
    protected boolean canProcess() {
        return needsCataloguing(items.get(SLOT_FOSSIL))
                && (items.get(SLOT_TOOL).is(Items.BRUSH) || items.get(SLOT_TOOL).is(Items.SPYGLASS))
                && items.get(SLOT_PAPER).is(Items.PAPER)
                && items.get(SLOT_OUTPUT).isEmpty();
    }

    /** Simple animation while working: dust from the brush and a few enchant glyphs over the notes. */
    @Override
    protected void whileWorking(ServerLevel level) {
        double x = worldPosition.getX() + 0.5;
        double y = worldPosition.getY() + 1.05;
        double z = worldPosition.getZ() + 0.5;
        if (progress % 6 == 0) {
            level.sendParticles(ParticleTypes.ENCHANT, x, y + 0.3, z, 3, 0.25, 0.15, 0.25, 0.4);
        }
        if (progress % 20 == 0) {
            level.sendParticles(ParticleTypes.WHITE_ASH, x, y, z, 4, 0.2, 0.02, 0.2, 0.01);
            level.playSound(null, worldPosition, items.get(SLOT_TOOL).is(Items.BRUSH)
                    ? SoundEvents.BRUSH_GRAVEL : SoundEvents.SPYGLASS_USE, SoundSource.BLOCKS, 0.6f, 1.0f);
        }
    }

    @Override
    protected void process(ServerLevel level, RandomSource random) {
        ItemStack in = items.get(SLOT_FOSSIL);
        SampleData data = LabSampling.ensure(in, level, worldPosition, random); // 2.0.12 items get a stable species + part
        BodyPart part = data.partEnum() != null ? data.partEnum() : FossilCatalog.rollPart(data.species(), random);
        data = data.withPart(part).withIdentified(true);

        // trace fossils (footprint, eggshell) stay what they are; everything else becomes the item of its part
        SourceType material = data.sourceEnum();
        ItemStack out;
        if (material == SourceType.FOOTPRINT || material == SourceType.EGGSHELL) {
            out = new ItemStack(in.getItem());
        } else {
            out = new ItemStack(LabRegistries.partItem(part));
            data = data.withSource(part.material());
        }
        LabSampling.set(out, data);
        items.set(SLOT_OUTPUT, out);
        in.shrink(1);
        items.get(SLOT_PAPER).shrink(1);
        if (items.get(SLOT_TOOL).is(Items.BRUSH)) {
            items.get(SLOT_TOOL).hurtAndBreak(1, level, null, item -> {});
        }

        boolean news = false;
        ItemStack guide = items.get(SLOT_GUIDE);
        if (guide.is(com.ingen.ingengenes.registry.ModRegistries.FIELD_GUIDEBOOK.get())) {
            CatalogData catalog = guide.getOrDefault(LabRegistries.CATALOG_DATA.get(), CatalogData.EMPTY);
            CatalogData.Recorded rec = catalog.record(data.species(), part, FossilCatalog.of(data.species()));
            guide.set(LabRegistries.CATALOG_DATA.get(), rec.data());
            news = rec.newSpecies() || rec.newPart();
        }
        level.playSound(null, worldPosition, news ? SoundEvents.PLAYER_LEVELUP : SoundEvents.BOOK_PAGE_TURN,
                SoundSource.BLOCKS, news ? 0.5f : 1.0f, 1.0f);
        level.sendParticles(news ? ParticleTypes.HAPPY_VILLAGER : ParticleTypes.ENCHANT,
                worldPosition.getX() + 0.5, worldPosition.getY() + 1.2, worldPosition.getZ() + 0.5, news ? 10 : 4, 0.3, 0.2, 0.3, 0.1);
    }
}
