package com.ingen.ingengenes.lab;

import com.ingen.ingengenes.item.SampleItem;
import com.ingen.ingengenes.registry.LabRegistries;
import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.storage.loot.LootContext;
import net.minecraft.world.level.storage.loot.functions.LootItemConditionalFunction;
import net.minecraft.world.level.storage.loot.functions.LootItemFunctionType;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.level.storage.loot.predicates.LootItemCondition;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/**
 * 2.0.13 loot function {@code ingen_genes:fossil_origin}: stamps a fossil or amber dropped by a loot table with its
 * origin (region from where it dropped, species, body part by the species' weights). Optional {@code "species"}
 * fixes the species (entity loot tables: a Carnotaurus drops Carnotaurus bones); otherwise the region picks it.
 * <pre>{ "function": "ingen_genes:fossil_origin", "species": "carnotaurus" }</pre>
 */
public class FossilOriginFunction extends LootItemConditionalFunction {
    public static final MapCodec<FossilOriginFunction> CODEC = RecordCodecBuilder.mapCodec(i -> commonFields(i)
            .and(Codec.STRING.optionalFieldOf("species", "").forGetter(f -> f.species))
            .apply(i, FossilOriginFunction::new));

    private final String species;

    protected FossilOriginFunction(List<LootItemCondition> conditions, String species) {
        super(conditions);
        this.species = species;
    }

    @Override
    public LootItemFunctionType<? extends LootItemConditionalFunction> getType() {
        return LabRegistries.FOSSIL_ORIGIN.get();
    }

    @Override
    protected ItemStack run(ItemStack stack, LootContext context) {
        if (!(stack.getItem() instanceof SampleItem item) || item.source() == null || LabSampling.get(stack) != null) {
            return stack;
        }
        Vec3 origin = context.getParamOrNull(LootContextParams.ORIGIN);
        BlockPos pos = origin != null ? BlockPos.containing(origin) : BlockPos.ZERO;
        SampleData data = LabSampling.found(context.getLevel(), pos, item.source(), context.getRandom());
        if (!species.isEmpty() && item.source() != SourceType.AMBER_EMPTY) {
            data = LabSampling.withOrigin(data, species, context.getRandom());
        }
        if (item.part() != null) {
            data = data.withPart(item.part());
        }
        LabSampling.set(stack, data);
        return stack;
    }
}
