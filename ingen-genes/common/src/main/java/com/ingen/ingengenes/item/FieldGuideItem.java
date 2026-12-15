package com.ingen.ingengenes.item;

import com.ingen.ingengenes.client.gui.GuideClient;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.lab.CatalogData;
import com.ingen.ingengenes.registry.LabRegistries;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.TooltipFlag;
import java.util.List;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/**
 * InGen Field Guidebook. Right-click opens the guide screen on the client.
 * (In 2.0.8 this was a plain {@link Item} with no use() override, which is why nothing happened.)
 */
public class FieldGuideItem extends Item {
    public FieldGuideItem(Properties properties) {
        super(properties);
    }

    /** 2.0.12: right-clicking a dinosaur opens its field record (genes, mutation and parents). */
    @Override
    public InteractionResult interactLivingEntity(ItemStack stack, Player player, LivingEntity target, InteractionHand hand) {
        if (target instanceof BaseDinoEntity dino) {
            if (player.level().isClientSide()) {
                GuideClient.openDinoInfo(dino);
            }
            return InteractionResult.sidedSuccess(player.level().isClientSide());
        }
        return InteractionResult.PASS;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable("tooltip.ingen_genes.ingen_field_guide.dino").withStyle(ChatFormatting.GRAY));
        // 2.0.13: fossil catalogue kept in the book
        CatalogData catalog = stack.getOrDefault(LabRegistries.CATALOG_DATA.get(), CatalogData.EMPTY);
        lines.add(Component.translatable("tooltip.ingen_genes.ingen_field_guide.catalog", catalog.species().size(),
                catalog.foundParts()).withStyle(ChatFormatting.GOLD));
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (level.isClientSide()) {
            // GuideClient is only loaded here (client side); the dedicated server never touches it.
            GuideClient.openGuide(stack.getOrDefault(LabRegistries.CATALOG_DATA.get(), CatalogData.EMPTY));
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide());
    }
}
