package com.ingen.ingengenes.client.gui;

import com.ingen.ingengenes.block.entity.IncubatorBlockEntity;
import com.ingen.ingengenes.menu.IncubatorMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;

/**
 * 2.0.12: incubator GUI, drawn procedurally like the lab machines: three egg slots with a progress bar each,
 * a thermometer (current temperature, target and the ideal of each egg) and four buttons to set the target.
 */
public class IncubatorScreen extends AbstractContainerScreen<IncubatorMenu> {
    private static final String[] LABELS = {"-1", "-.1", "+.1", "+1"};
    private static final int BAR_Y = 38;
    private static final int THERMO_X = 8;
    private static final int THERMO_Y = 16;
    private static final int THERMO_H = 52;

    public IncubatorScreen(IncubatorMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title);
        this.imageWidth = 176;
        this.imageHeight = 166;
        this.inventoryLabelY = imageHeight - 94;
    }

    @Override
    protected void init() {
        super.init();
        for (int i = 0; i < LABELS.length; i++) {
            final int id = i;
            addRenderableWidget(Button.builder(Component.literal(LABELS[i]), b -> {
                if (minecraft != null && minecraft.gameMode != null) {
                    minecraft.gameMode.handleInventoryButtonClick(menu.containerId, id);
                }
            }).bounds(leftPos + 44 + i * 25, topPos + 54, 23, 14).build());
        }
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.render(g, mouseX, mouseY, partialTick);
        renderTooltip(g, mouseX, mouseY);
        Slot slot = hoveredSlot;
        if (slot instanceof IncubatorMenu.EggSlot && !slot.hasItem() && menu.getCarried().isEmpty()) {
            g.renderTooltip(font, Component.translatable("gui.ingen_genes.incubator.slot." + menu.size.letter), mouseX, mouseY);
        }
        if (isHovering(THERMO_X, THERMO_Y, 10, THERMO_H, mouseX, mouseY)) {
            g.renderComponentTooltip(font, java.util.List.of(
                    Component.translatable("gui.ingen_genes.incubator.temperature", deg(menu.temperature())),
                    Component.translatable("gui.ingen_genes.incubator.target", deg(menu.target())),
                    Component.translatable("gui.ingen_genes.incubator.sex_hint")), mouseX, mouseY);
        }
    }

    private static String deg(int tenths) {
        return tenths / 10 + "," + Math.abs(tenths % 10) + " °C";
    }

    private int thermoY(int tenths) {
        float t = (tenths - IncubatorBlockEntity.MIN_TEMP) / (float) (IncubatorBlockEntity.MAX_TEMP - IncubatorBlockEntity.MIN_TEMP);
        return topPos + THERMO_Y + THERMO_H - 2 - Math.round(Math.max(0, Math.min(1, t)) * (THERMO_H - 4));
    }

    @Override
    protected void renderBg(GuiGraphics g, float partialTick, int mouseX, int mouseY) {
        int x = leftPos;
        int y = topPos;
        LabMachineScreen.panel(g, x, y, imageWidth, imageHeight);
        for (Slot slot : menu.slots) {
            LabMachineScreen.slotFrame(g, x + slot.x - 1, y + slot.y - 1, false);
        }
        // egg progress bars, green when on the right temperature, amber when slow, red when stopped
        for (int i = 0; i < IncubatorBlockEntity.SLOTS; i++) {
            int bx = x + IncubatorMenu.SLOT_X[i] - 1;
            int by = y + BAR_Y;
            g.fill(bx, by, bx + 18, by + 5, 0xFF373737);
            int ideal = menu.ideal(i);
            if (ideal > 0) {
                int diff = Math.abs(menu.temperature() - ideal);
                int color = diff <= 10 ? 0xFF4CC24C : diff <= 30 ? 0xFFE0A030 : 0xFFC03030;
                int w = menu.progressPermille(i) * 16 / 1000;
                g.fill(bx + 1, by + 1, bx + 1 + w, by + 4, color);
            }
        }
        // thermometer
        int tx = x + THERMO_X;
        int ty = y + THERMO_Y;
        g.fill(tx, ty, tx + 10, ty + THERMO_H, 0xFF373737);
        g.fill(tx + 1, ty + 1, tx + 9, ty + THERMO_H - 1, 0xFFDDDDDD);
        int level = thermoY(menu.temperature());
        g.fill(tx + 3, level, tx + 7, ty + THERMO_H - 2, 0xFFD03A2A);
        int tgt = thermoY(menu.target());
        g.fill(tx - 2, tgt, tx + 12, tgt + 1, 0xFF2A6AD0);
        for (int i = 0; i < IncubatorBlockEntity.SLOTS; i++) {
            if (menu.ideal(i) > 0) {
                int iy = thermoY(menu.ideal(i));
                g.fill(tx + 10, iy, tx + 14, iy + 1, 0xFF2E9E2E);
            }
        }
    }

    @Override
    protected void renderLabels(GuiGraphics g, int mouseX, int mouseY) {
        super.renderLabels(g, mouseX, mouseY);
        String now = deg(menu.temperature());
        g.drawString(font, now, 44, 45, 0xFF404040, false);
        String tgt = "→ " + deg(menu.target());
        g.drawString(font, tgt, imageWidth - 8 - font.width(tgt), 45, 0xFF2A4A90, false);
    }
}
