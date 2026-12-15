package com.ingen.ingengenes.item;

import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.block.Block;

import java.util.List;

/** Block item with a "what is this for" tooltip (tooltip.ingen_genes.&lt;id&gt; and an optional .step line). */
public class DescribedBlockItem extends BlockItem {
    public DescribedBlockItem(Block block, Properties properties) {
        super(block, properties);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        String id = BuiltInRegistries.ITEM.getKey(this).getPath();
        lines.add(Component.translatable("tooltip.ingen_genes." + id).withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable("tooltip.ingen_genes." + id + ".step").withStyle(ChatFormatting.DARK_AQUA));
    }
}
