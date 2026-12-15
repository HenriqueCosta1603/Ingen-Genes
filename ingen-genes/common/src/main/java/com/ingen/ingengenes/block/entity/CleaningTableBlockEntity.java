package com.ingen.ingengenes.block.entity;

import com.ingen.ingengenes.lab.BodyPart;
import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.lab.SampleData;
import com.ingen.ingengenes.lab.SourceType;
import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.registry.LabRegistries;
import com.ingen.ingengenes.registry.ModRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Fossil Cleaning Table: brush + water remove the rock around a raw fossil and reveal what it is
 * (2.0.13: the species and part stay hidden until the Cataloguing Table identifies the fossil).
 * Slots: 0 fossil in rock, 1 brush, 2 water bucket, 3 cleaned fossil, 4 rubble (gravel / bone meal).
 */
public class CleaningTableBlockEntity extends LabMachineBlockEntity {
    public static final int WATER_PER_BUCKET = 4;
    public static final int MAX_WATER = 8;

    public CleaningTableBlockEntity(BlockPos pos, BlockState state) {
        super(LabRegistries.CLEANING_TABLE_BE.get(), pos, state, LabMachine.CLEANING_TABLE);
    }

    @Override
    protected void beforeTick() {
        ItemStack water = items.get(2);
        if (water.is(Items.WATER_BUCKET) && extra + WATER_PER_BUCKET <= MAX_WATER) {
            extra += WATER_PER_BUCKET;
            items.set(2, new ItemStack(Items.BUCKET));
            setChanged();
        }
    }

    @Override
    protected boolean canProcess() {
        return items.get(0).is(ModRegistries.REGIONAL_FOSSIL.get())
                && items.get(1).is(Items.BRUSH)
                && extra > 0
                && items.get(3).isEmpty();
    }

    /**
     * 2.0.13: the species and the body part were decided when the fossil was mined; cleaning only frees it from the
     * rock. Bones come out as "Unidentified Bone" (catalogue them to learn what they are); teeth, skin/feather and
     * eggs keep their own material. A hind leg is sometimes only its footprint, an egg sometimes only shell.
     */
    @Override
    protected void process(ServerLevel level, RandomSource random) {
        SampleData data = LabSampling.ensure(items.get(0), level, worldPosition, random);
        BodyPart part = data.partEnum() != null ? data.partEnum() : BodyPart.SPINE;
        SourceType type = cleanedMaterial(part, random);
        data = data.withSource(type).withIdentified(false);
        data = LabSampling.degrade(data, 0, 8, random);
        // 2.0.22: brushing off the rock removes surface contamination; trace fossils stay dirty
        boolean trace = type == SourceType.FOOTPRINT || type == SourceType.EGGSHELL || type == SourceType.COPROLITE;
        data = com.ingen.ingengenes.lab.DnaPurity.step(data, trace ? -8 : 3, trace ? -2 : 8, random);

        ItemStack fossil = new ItemStack(LabRegistries.fossilItem(type));
        LabSampling.set(fossil, data);
        items.set(3, fossil);
        items.get(0).shrink(1);
        items.get(1).hurtAndBreak(1, level, null, item -> {});
        extra--;

        float roll = random.nextFloat();
        ItemStack rubble = roll < 0.35f ? new ItemStack(Items.GRAVEL) : roll < 0.5f ? new ItemStack(Items.BONE_MEAL) : ItemStack.EMPTY;
        if (!rubble.isEmpty() && fits(4, rubble)) output(4, rubble);
    }

    private static SourceType cleanedMaterial(BodyPart part, RandomSource random) {
        if (part == BodyPart.HINDLIMB && random.nextFloat() < 0.15f) return SourceType.FOOTPRINT;
        if (part == BodyPart.EGG && random.nextFloat() < 0.4f) return SourceType.EGGSHELL;
        return part.material();
    }
}
