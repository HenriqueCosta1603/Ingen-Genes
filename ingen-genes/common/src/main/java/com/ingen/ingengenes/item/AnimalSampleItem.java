package com.ingen.ingengenes.item;

import com.ingen.ingengenes.client.gui.LabTooltipClient;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.genetics.ExtraGene;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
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

    /** 2.0.75: used in the hand, the vial is read at the next gene of the animal: the whole strand first, then each extra gene. */
    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        AnimalGeneData data = data(stack);
        List<ExtraGene> genes = data == null || data.genes().isEmpty() ? List.of() : ExtraGene.of(data.animal());
        if (genes.isEmpty()) return InteractionResultHolder.pass(stack);
        if (!level.isClientSide) {
            AnimalGeneData to = data.withExtra(next(genes, data.extra(), player.isSecondaryUseActive()));
            stack.set(LabRegistries.ANIMAL_GENE_DATA.get(), to);
            ExtraGene now = to.extraGene();
            player.displayClientMessage(Component.translatable("message.ingen_genes.gene_picked", now != null ? now.line() : Component.translatable("tooltip.ingen_genes.extra_choice.strand")), true);
            level.playSound(null, player.blockPosition(), SoundEvents.UI_LOOM_SELECT_PATTERN, SoundSource.PLAYERS, 0.6F, 1.3F);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    /** Next gene of the list after this one; sneaking goes backwards. 0 stands for what the vial did before 2.0.75. */
    public static int next(List<ExtraGene> genes, int now, boolean back) {
        int at = 0;
        for (int i = 0; i < genes.size(); i++) if (genes.get(i).code == now) at = i + 1;
        at = Math.floorMod(at + (back ? -1 : 1), genes.size() + 1);
        return at == 0 ? 0 : genes.get(at - 1).code;
    }

    /** What the vial has to offer, the chosen one marked. */
    public static void choices(List<ExtraGene> genes, int now, Component old, List<Component> lines) {
        if (genes.isEmpty()) return;
        lines.add(Component.translatable("tooltip.ingen_genes.extra_choice").withStyle(ChatFormatting.DARK_GREEN));
        lines.add(Component.literal(now == 0 ? "\u25b6 " : "   ").withStyle(ChatFormatting.WHITE).append(old.copy().withStyle(now == 0 ? ChatFormatting.WHITE : ChatFormatting.DARK_GRAY)));
        for (ExtraGene g : genes) {
            boolean on = g.code == now;
            lines.add(Component.literal(on ? "\u25b6 " : "   ").withStyle(ChatFormatting.WHITE).append(on ? g.line() : g.line().withStyle(ChatFormatting.DARK_GRAY)));
            if (on) lines.add(Component.literal("   ").append(g.description()).withStyle(ChatFormatting.GRAY));
        }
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
        if (!data.genes().isEmpty()) choices(ExtraGene.of(data.animal()), data.extra(), Component.translatable("tooltip.ingen_genes.extra_choice.strand"), lines);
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
