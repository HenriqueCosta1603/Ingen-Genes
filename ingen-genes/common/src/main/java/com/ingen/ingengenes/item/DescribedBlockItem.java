package com.ingen.ingengenes.item;

import com.ingen.ingengenes.block.machine.MachineBlock;
import com.ingen.ingengenes.block.machine.MachineBody;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;

import java.util.List;

/** Block item with a "what is this for" tooltip (tooltip.ingen_genes.&lt;id&gt; and an optional .step line). */
public class DescribedBlockItem extends BlockItem {
    public DescribedBlockItem(Block block, Properties properties) {
        super(block, properties);
    }

    /**
     * 2.0.68: machines bigger than one block. If the body does not fit to the right of the clicked block, try the
     * blocks to its left, so that a corner or a gap between two walls also works.
     */
    @Override
    public BlockPlaceContext updatePlacementContext(BlockPlaceContext context) {
        if (!(getBlock() instanceof MachineBlock machine)) return context;
        Direction facing = context.getHorizontalDirection().getOpposite();
        BlockPos clicked = context.getClickedPos();
        MachineBody body = machine.body();
        for (int shift = 0; shift < body.width; shift++) {
            BlockPos base = MachineBody.cell(clicked, facing, -shift, 0);
            if (machine.hasRoom(context, base, facing)) {
                return shift == 0 ? context : BlockPlaceContext.at(context, base, context.getClickedFace());
            }
        }
        if (context.getPlayer() != null && context.getLevel().isClientSide) {
            context.getPlayer().displayClientMessage(Component.translatable("message.ingen_genes.machine.no_room",
                    body.width, body.height), true);
        }
        return null;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        String id = BuiltInRegistries.ITEM.getKey(this).getPath();
        lines.add(Component.translatable("tooltip.ingen_genes." + id).withStyle(ChatFormatting.GRAY));
        lines.add(Component.translatable("tooltip.ingen_genes." + id + ".step").withStyle(ChatFormatting.DARK_AQUA));
    }
}
