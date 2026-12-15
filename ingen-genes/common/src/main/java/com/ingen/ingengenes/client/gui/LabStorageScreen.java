package com.ingen.ingengenes.client.gui;

import com.ingen.ingengenes.menu.LabStorageMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;

/** DNA Fridge / Sample Archive screen: the vanilla chest background with 3 or 6 rows. */
public class LabStorageScreen extends AbstractContainerScreen<LabStorageMenu> {
    private static final ResourceLocation CHEST = ResourceLocation.withDefaultNamespace("textures/gui/container/generic_54.png");
    private final int rows;

    public LabStorageScreen(LabStorageMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title);
        this.rows = menu.rows();
        this.imageHeight = 114 + rows * 18;
        this.inventoryLabelY = imageHeight - 94;
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.render(g, mouseX, mouseY, partialTick);
        renderTooltip(g, mouseX, mouseY);
    }

    @Override
    protected void renderBg(GuiGraphics g, float partialTick, int mouseX, int mouseY) {
        int x = (width - imageWidth) / 2;
        int y = (height - imageHeight) / 2;
        g.blit(CHEST, x, y, 0, 0, imageWidth, rows * 18 + 17);
        g.blit(CHEST, x, y + rows * 18 + 17, 0, 126, imageWidth, 96);
    }
}
