package com.ingen.ingengenes.item;

import com.ingen.ingengenes.genetics.ExtraGene;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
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

    /** 2.0.75: used in the hand, the vial is read at the next gene of the animal: its old gene first, then each extra one. */
    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        GeneFragmentData data = data(stack);
        GeneAnimal from = data == null ? null : data.source();
        if (from == null) return InteractionResultHolder.pass(stack);
        if (!level.isClientSide) {
            int now = data.extraGene() == null ? 0 : data.gene();
            GeneFragmentData to = data.at(AnimalSampleItem.next(ExtraGene.of(from), now, player.isSecondaryUseActive()));
            stack.set(LabRegistries.GENE_FRAGMENT_DATA.get(), to);
            player.displayClientMessage(Component.translatable("message.ingen_genes.gene_picked", to.extraGene() != null ? to.extraGene().line() : old(from)), true);
            level.playSound(null, player.blockPosition(), SoundEvents.UI_LOOM_SELECT_PATTERN, SoundSource.PLAYERS, 0.6F, 1.3F);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    private static Component old(GeneAnimal animal) {
        return Component.translatable("tooltip.ingen_genes.gene_fragment.gene", Component.translatable("gene.ingen_genes." + animal.gene), Integer.toString(animal.gene));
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
        ExtraGene extra = data.extraGene();
        if (animal != null) AnimalSampleItem.choices(ExtraGene.of(animal), extra == null ? 0 : data.gene(), old(animal), lines);
        lines.add(Component.literal(data.letters()).withStyle(ChatFormatting.DARK_AQUA));
        lines.add(Component.translatable("tooltip.ingen_genes.gene_fragment.purity", data.purity()).withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable(extra == null ? "tooltip.ingen_genes.gene_fragment.step" : "tooltip.ingen_genes.gene_fragment.step.extra").withStyle(ChatFormatting.DARK_GREEN));
    }
}
