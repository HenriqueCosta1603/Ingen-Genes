package com.ingen.ingengenes.block;

import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.lab.SourceType;
import com.ingen.ingengenes.registry.ModRegistries;
import net.minecraft.util.RandomSource;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/**
 * Amber / fossil ore: drops are stamped with the region (biome), quality and age of the spot where it was mined.
 * <p>2.0.13: every ore block already "is" one species and one body part: the roll is seeded by the world seed and the
 * block position, so the same block always gives the same fossil (fortune copies stack together). A silk-touched
 * Fossil Ore keeps that identity in its item form (same data component), still unidentified.
 */
public class RegionalOreBlock extends Block {
    public RegionalOreBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected List<ItemStack> getDrops(BlockState state, LootParams.Builder params) {
        List<ItemStack> drops = super.getDrops(state, params);
        ServerLevel level = params.getLevel();
        Vec3 origin = params.getOptionalParameter(LootContextParams.ORIGIN);
        if (origin != null) {
            BlockPos pos = BlockPos.containing(origin);
            long seed = level.getSeed() ^ pos.asLong() * 0x9E3779B97F4A7C15L;
            for (ItemStack stack : drops) {
                LabSampling.stampIfRaw(stack, level, pos, RandomSource.create(seed));
                if (stack.is(ModRegistries.FOSSIL_ORE_ITEM.get()) && LabSampling.get(stack) == null) {
                    LabSampling.set(stack, LabSampling.found(level, pos, SourceType.ROCK, RandomSource.create(seed)));
                }
            }
        }
        return drops;
    }
}
