package com.ingen.ingengenes.item;

import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.genetics.DinoEggData;
import com.ingen.ingengenes.genetics.DinoMutation;
import com.ingen.ingengenes.genetics.DnaGenome;
import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.registry.IncubationRegistries;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/**
 * 2.0.12: a fertile dinosaur egg (small, medium or large item, by species). Hatches only in an incubator of
 * its size or bigger. Carries {@link DinoEggData}: species, genome, parents and mutations.
 */
public class DinoEggItem extends Item {
    private final DinoSpecies.EggSize size;

    public DinoEggItem(Properties properties, DinoSpecies.EggSize size) {
        super(properties);
        this.size = size;
    }

    public DinoSpecies.EggSize size() {
        return size;
    }

    @Nullable
    public static DinoEggData data(ItemStack stack) {
        return stack.get(IncubationRegistries.EGG_DATA.get());
    }

    /** New egg stack of the right size for the species. */
    public static ItemStack create(DinoEggData data) {
        DinoSpecies spec = DinoSpecies.get(data.species());
        Item item = switch (spec.egg()) {
            case SMALL -> IncubationRegistries.DINO_EGG_SMALL.get();
            case MEDIUM -> IncubationRegistries.DINO_EGG_MEDIUM.get();
            case LARGE -> IncubationRegistries.DINO_EGG_LARGE.get();
        };
        ItemStack stack = new ItemStack(item);
        stack.set(IncubationRegistries.EGG_DATA.get(), data);
        return stack;
    }

    /** Ideal incubation temperature in tenths of a degree (birds and theropods warmer, sauropods cooler). */
    public static int idealTemperature(DinoSpecies spec) {
        return switch (spec.clade()) {
            case THEROPOD -> 365;
            case PTEROSAUR -> 340;
            case ORNITHISCHIAN -> 330;
            case SAUROPOD -> 310;
        };
    }

    @Override
    public Component getName(ItemStack stack) {
        DinoEggData data = data(stack);
        if (data == null) return super.getName(stack);
        return Component.translatable("item.ingen_genes.dino_egg.of", Component.translatable("entity.ingen_genes." + data.species()));
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable("tooltip.ingen_genes.dino_egg.size." + size.letter).withStyle(ChatFormatting.GRAY));
        DinoEggData data = data(stack);
        if (data == null) {
            lines.add(Component.translatable("tooltip.ingen_genes.dino_egg.empty").withStyle(ChatFormatting.DARK_GRAY, ChatFormatting.ITALIC));
            return;
        }
        DinoSpecies spec = DinoSpecies.get(data.species());
        int ideal = idealTemperature(spec);
        lines.add(Component.translatable("tooltip.ingen_genes.dino_egg.temperature", ideal / 10 + "," + ideal % 10)
                .withStyle(ChatFormatting.GOLD));
        lines.add(Component.translatable("tooltip.ingen_genes.dino_egg.time", Math.max(1, spec.incubationTicks() / 1200))
                .withStyle(ChatFormatting.GRAY));
        appendParents(data, lines);
        DinoMutation mutation = DinoMutation.byId(data.mutation());
        if (mutation != DinoMutation.NONE) {
            lines.add(Component.translatable("tooltip.ingen_genes.dino_egg.mutation", mutation.describe())
                    .withStyle(ChatFormatting.LIGHT_PURPLE));
        }
        com.ingen.ingengenes.genetics.ExtraGenes.describe(data.extras(), lines); // 2.0.75
        // 2.0.21: genetic stress and what it means at hatching
        lines.add(com.ingen.ingengenes.genetics.GeneticStress.describe(data.stress(), false));
        if (data.stress() > 0) lines.add(com.ingen.ingengenes.genetics.GeneticStress.odds(data.stress()));
        if (data.mutations() > 0) {
            lines.add(Component.translatable("tooltip.ingen_genes.dino_egg.changed", data.mutations()).withStyle(ChatFormatting.DARK_PURPLE));
        }
        lines.add(Component.literal(String.join(" ", LabSampling.numericCodes(data.genomeOrDefault().getSequence())))
                .withStyle(ChatFormatting.AQUA));
        if (data.genome().length() != DnaGenome.TOTAL_LENGTH) {
            lines.add(Component.translatable("tooltip.ingen_genes.dino_egg.repaired").withStyle(ChatFormatting.RED));
        }
    }

    public static void appendParents(DinoEggData data, List<Component> lines) {
        if (data.fromLab()) {
            lines.add(Component.translatable("tooltip.ingen_genes.dino_egg.lab").withStyle(ChatFormatting.DARK_AQUA));
            return;
        }
        lines.add(Component.translatable("tooltip.ingen_genes.dino_egg.mother", data.mother()).withStyle(ChatFormatting.LIGHT_PURPLE));
        lines.add(Component.translatable("tooltip.ingen_genes.dino_egg.father", data.father()).withStyle(ChatFormatting.BLUE));
        lines.add(Component.translatable("tooltip.ingen_genes.dino_egg.generation", data.generation()).withStyle(ChatFormatting.GRAY));
    }
}
