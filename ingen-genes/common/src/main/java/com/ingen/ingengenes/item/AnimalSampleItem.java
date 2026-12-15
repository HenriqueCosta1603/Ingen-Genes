package com.ingen.ingengenes.item;

import com.ingen.ingengenes.client.gui.LabTooltipClient;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.lab.AnimalDonor;
import com.ingen.ingengenes.lab.AnimalGeneData;
import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.registry.LabRegistries;
import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/**
 * 2.0.12: the animal DNA chain. One class for the three steps: syringe sample (blood / feather / hair...),
 * extracted animal DNA and sequenced animal genes. The tooltip says how well the animal matches each dinosaur group.
 */
public class AnimalSampleItem extends Item {
    public AnimalSampleItem(Properties properties) {
        super(properties);
    }

    @Nullable
    public static AnimalGeneData data(ItemStack stack) {
        return stack.get(LabRegistries.ANIMAL_GENE_DATA.get());
    }

    /** Colour of the fill layer (layer 1) for the client colour handler. */
    public static int fillColor(ItemStack stack, int tintIndex) {
        if (tintIndex != 1) return 0xFFFFFFFF;
        AnimalGeneData data = data(stack);
        AnimalDonor donor = data != null ? data.donor() : null;
        return 0xFF000000 | (donor != null ? donor.color : 0xB03030);
    }

    @Override
    public Component getName(ItemStack stack) {
        AnimalGeneData data = data(stack);
        if (data == null) return super.getName(stack);
        String id = BuiltInRegistries.ITEM.getKey(this).getPath();
        AnimalDonor donor = data.donor();
        Component animal = donor != null ? Component.translatable(donor.nameKey()) : Component.literal(data.animal());
        return Component.translatable("item.ingen_genes." + id + ".of", animal);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        String id = BuiltInRegistries.ITEM.getKey(this).getPath();
        lines.add(Component.translatable("tooltip.ingen_genes." + id).withStyle(ChatFormatting.GRAY));
        AnimalGeneData data = data(stack);
        if (data == null) {
            lines.add(Component.translatable("tooltip.ingen_genes.animal.no_data").withStyle(ChatFormatting.DARK_GRAY, ChatFormatting.ITALIC));
            return;
        }
        AnimalDonor donor = data.donor();
        if (donor == null) return;
        lines.add(Component.translatable("tooltip.ingen_genes.animal.kind",
                Component.translatable("animal_class.ingen_genes." + donor.animalClass),
                Component.translatable("sample_kind.ingen_genes." + donor.sampleKind)).withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable("tooltip.ingen_genes.animal.purity", data.purity()).withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable("tooltip.ingen_genes.animal.gene", donor.gene,
                Component.translatable("gene.ingen_genes." + donor.gene)).withStyle(ChatFormatting.AQUA));
        lines.add(Component.translatable("tooltip.ingen_genes.animal.fill", Math.round(donor.fillRate * data.purity()))
                .withStyle(ChatFormatting.GRAY));
        for (DinoSpecies.Clade clade : DinoSpecies.Clade.values()) {
            int c = donor.compat(clade);
            ChatFormatting color = c >= 75 ? ChatFormatting.GREEN : c >= 50 ? ChatFormatting.YELLOW : ChatFormatting.RED;
            lines.add(Component.translatable("tooltip.ingen_genes.animal.compat",
                    Component.translatable("clade.ingen_genes." + clade.name().toLowerCase(java.util.Locale.ROOT)), c).withStyle(color));
        }
        if (!data.genes().isEmpty()) {
            lines.add(Component.literal(String.join(" ", LabSampling.numericCodes(data.genes()))).withStyle(ChatFormatting.DARK_AQUA));
            if (!LabTooltipClient.shiftDown()) {
                lines.add(Component.translatable("tooltip.ingen_genes.sample.hold_shift").withStyle(ChatFormatting.DARK_GRAY));
            } else {
                lines.add(Component.literal(data.genes()).withStyle(ChatFormatting.DARK_GRAY));
            }
        }
    }
}
