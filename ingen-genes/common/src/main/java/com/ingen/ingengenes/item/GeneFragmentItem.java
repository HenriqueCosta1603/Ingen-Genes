package com.ingen.ingengenes.item;

import com.ingen.ingengenes.lab.GeneAnimal;
import com.ingen.ingengenes.lab.GeneFragmentData;
import com.ingen.ingengenes.registry.LabRegistries;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/**
 * 2.0.19: Gene Fragment. One locus (12 letters) of a living gene-donor animal (ostrich, crocodile, komodo dragon,
 * giant tortoise, owl, gecko), taken with the Donor Syringe. In the Gene Splicer it completes that gene in a
 * dinosaur DNA sample.
 */
public class GeneFragmentItem extends Item {
    public GeneFragmentItem(Properties properties) {
        super(properties);
    }

    @Nullable
    public static GeneFragmentData data(ItemStack stack) {
        return stack.get(LabRegistries.GENE_FRAGMENT_DATA.get());
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        GeneFragmentData data = data(stack);
        if (data == null) {
            lines.add(Component.translatable("tooltip.ingen_genes.gene_fragment.empty").withStyle(ChatFormatting.GRAY));
            return;
        }
        GeneAnimal animal = data.source();
        if (animal != null) {
            lines.add(Component.translatable("tooltip.ingen_genes.gene_fragment.animal", Component.translatable(animal.nameKey()))
                    .withStyle(ChatFormatting.GRAY));
        }
        lines.add(Component.translatable("tooltip.ingen_genes.gene_fragment.gene",
                Component.translatable("gene.ingen_genes." + data.gene()), Integer.toString(data.gene()))
                .withStyle(ChatFormatting.AQUA));
        lines.add(Component.literal(data.letters()).withStyle(ChatFormatting.DARK_AQUA));
        lines.add(Component.translatable("tooltip.ingen_genes.gene_fragment.purity", data.purity()).withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable("tooltip.ingen_genes.gene_fragment.step").withStyle(ChatFormatting.DARK_GREEN));
    }
}
