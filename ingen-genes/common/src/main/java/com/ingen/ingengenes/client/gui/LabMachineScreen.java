package com.ingen.ingengenes.client.gui;

import com.ingen.ingengenes.block.entity.CleaningTableBlockEntity;
import com.ingen.ingengenes.item.SampleItem;
import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.lab.SampleData;
import net.minecraft.world.item.ItemStack;
import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.menu.LabMachineMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;

/**
 * GUI of every DNA lab machine, drawn procedurally (no texture needed): vanilla-style panel, slot frames,
 * the furnace progress arrow and a percentage. Hovering an empty input slot says what goes there.
 */
public class LabMachineScreen extends AbstractContainerScreen<LabMachineMenu> {
    private static final ResourceLocation FURNACE = ResourceLocation.withDefaultNamespace("textures/gui/container/furnace.png");
    private static final ResourceLocation ARROW = ResourceLocation.withDefaultNamespace("container/furnace/burn_progress");
    private static final ResourceLocation LIT = ResourceLocation.withDefaultNamespace("container/furnace/lit_progress");
    private static final int WATER_X = 82;
    private static final int WATER_Y = 50;

    public LabMachineScreen(LabMachineMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title);
        this.imageWidth = 176;
        this.imageHeight = menu.kind.height; // 2.0.20: taller GUIs for the genetic machines
        this.inventoryLabelY = imageHeight - 94;
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.render(g, mouseX, mouseY, partialTick);
        renderTooltip(g, mouseX, mouseY);
        Slot slot = hoveredSlot;
        if (slot instanceof LabMachineMenu.MachineSlot ms && !slot.hasItem() && !ms.isOutput() && menu.getCarried().isEmpty()) {
            g.renderTooltip(font, Component.translatable(menu.kind.slotHintKey(slot.getContainerSlot())), mouseX, mouseY);
        }
        if (menu.kind == LabMachine.CLEANING_TABLE && isHovering(WATER_X, WATER_Y, 6, 18, mouseX, mouseY)) {
            g.renderTooltip(font, Component.translatable("gui.ingen_genes.fossil_cleaning_table.water",
                    menu.extra(), CleaningTableBlockEntity.MAX_WATER), mouseX, mouseY);
        }
        if (menu.kind.fuelSlot >= 0) {
            int[] f = menu.kind.inputs[menu.kind.fuelSlot];
            if (isHovering(f[0], f[1] - 17, 16, 16, mouseX, mouseY)) {
                g.renderTooltip(font, Component.translatable(menu.kind.fuelRequired ? "gui.ingen_genes.fuel.required"
                        : "gui.ingen_genes.fuel.optional"), mouseX, mouseY);
            }
        }
        renderExtraTooltips(g, mouseX, mouseY);
        if (isHovering(menu.kind.arrowX, menu.kind.arrowY, 24, 17, mouseX, mouseY)) {
            g.renderTooltip(font, Component.translatable("gui.ingen_genes." + menu.kind.id + ".hint"), mouseX, mouseY);
        }
    }

    @Override
    protected void renderBg(GuiGraphics g, float partialTick, int mouseX, int mouseY) {
        int x = leftPos;
        int y = topPos;
        panel(g, x, y, imageWidth, imageHeight);
        for (Slot slot : menu.slots) {
            boolean output = slot instanceof LabMachineMenu.MachineSlot ms && ms.isOutput();
            slotFrame(g, x + slot.x - 1, y + slot.y - 1, output);
        }
        // empty arrow from the furnace background, then the filled part
        int ax = menu.kind.arrowX;
        int ay = menu.kind.arrowY;
        g.blit(FURNACE, x + ax - 1, y + ay, 79, 34, 24, 17);
        int w = menu.progressScaled(24);
        if (w > 0) {
            g.blitSprite(ARROW, 24, 16, 0, 0, x + ax - 1, y + ay, w, 16);
        }
        // 2.0.20: flame above the fuel slot, like the furnace
        if (menu.kind.fuelSlot >= 0) {
            int[] f = menu.kind.inputs[menu.kind.fuelSlot];
            int fx = x + f[0] + 1;
            int fy = y + f[1] - 16;
            g.blit(FURNACE, fx, fy, 56, 36, 14, 14);
            int h = Math.round(menu.burnFraction() * 13.0F) + (menu.burnFraction() > 0 ? 1 : 0);
            if (h > 0) {
                g.blitSprite(LIT, 14, 14, 0, 14 - h, fx, fy + 14 - h, 14, h);
            }
        }
        renderExtraBg(g, x, y, mouseX, mouseY);
        if (menu.kind == LabMachine.CLEANING_TABLE) {
            // vertical water gauge right of the water slot
            int bx = x + WATER_X;
            int by = y + WATER_Y;
            g.fill(bx, by, bx + 6, by + 18, 0xFF373737);
            int water = Math.min(CleaningTableBlockEntity.MAX_WATER, menu.extra());
            int h = water * 16 / CleaningTableBlockEntity.MAX_WATER;
            g.fill(bx + 1, by + 17 - h, bx + 5, by + 17, 0xFF3F76E4);
        }
    }

    @Override
    protected void renderLabels(GuiGraphics g, int mouseX, int mouseY) {
        TextFit.line(g, font, title, titleLabelX, titleLabelY, imageWidth - 14, 0xFF404040); // 2.0.81: long names stay in the panel
        TextFit.line(g, font, playerInventoryTitle, inventoryLabelX, inventoryLabelY, showOrigin() ? 66 : imageWidth - 14, 0xFF404040);
        if (menu.progress() > 0) {
            String pct = menu.progress() * 100 / menu.totalTime() + "%";
            g.drawString(font, pct, menu.kind.arrowX + 12 - font.width(pct) / 2, menu.kind.arrowY - 10, 0xFF404040, false);
        }
        renderExtraLabels(g, mouseX, mouseY);
        if (menu.kind == LabMachine.GENE_SPLICER) { // 2.0.75: why an extra gene does not go in
            var gene = com.ingen.ingengenes.block.entity.GeneSplicerBlockEntity.extraGene(menu.getSlot(1).getItem());
            Component no = gene == null || menu.getSlot(0).getItem().isEmpty() ? null : com.ingen.ingengenes.block.entity.GeneSplicerBlockEntity.refusal(menu.getSlot(0).getItem(), gene);
            if (no != null) {
                float s = Math.min(0.8F, (imageWidth - 16) / (float) Math.max(1, font.width(no)));
                g.pose().pushPose();
                g.pose().translate(imageWidth / 2.0F - font.width(no) * s / 2.0F, inventoryLabelY - 9, 0);
                g.pose().scale(s, s, 1.0F);
                g.drawString(font, no, 0, 0, 0xFFB02020, false);
                g.pose().popPose();
            }
        }
        if (!showOrigin()) return;
        // 2.0.13: "Origin: Tyrannosaurus - Skull" of the sample in the first slot (hidden until catalogued)
        ItemStack first = menu.getSlot(0).getItem();
        SampleData data = LabSampling.get(first);
        if (data != null && data.hasSpecies()) {
            boolean hidden = first.getItem() instanceof SampleItem item && (item.isRaw() || (item.isFossil() && !data.identified()));
            Component origin = Component.translatable("tooltip.ingen_genes.sample.origin").append(" ")
                    .append(hidden ? Component.translatable("part.ingen_genes.unknown") : SampleItem.origin(data.ownOrigin()));
            int w = Math.round(font.width(origin) * TextFit.scale(font, origin, 95, 0.75F));
            TextFit.line(g, font, origin, imageWidth - 7 - Math.min(w, 95), inventoryLabelY + 1, 95, 0.75F, 0xFF5A4A2A);
        }
    }

    /** 2.0.20: hooks for the genetic machines (see GeneMachineScreen). */
    protected void renderExtraBg(GuiGraphics g, int x, int y, int mouseX, int mouseY) {}

    protected void renderExtraLabels(GuiGraphics g, int mouseX, int mouseY) {}

    protected void renderExtraTooltips(GuiGraphics g, int mouseX, int mouseY) {}

    protected boolean showOrigin() {
        return true;
    }

    /** Vanilla-like grey panel with bevelled edges. */
    static void panel(GuiGraphics g, int x, int y, int w, int h) {
        g.fill(x + 1, y, x + w - 1, y + h, 0xFF000000);
        g.fill(x, y + 1, x + w, y + h - 1, 0xFF000000);
        g.fill(x + 1, y + 1, x + w - 1, y + h - 1, 0xFFC6C6C6);
        g.fill(x + 1, y + 1, x + w - 2, y + 3, 0xFFFFFFFF);
        g.fill(x + 1, y + 1, x + 3, y + h - 2, 0xFFFFFFFF);
        g.fill(x + 3, y + h - 3, x + w - 1, y + h - 1, 0xFF555555);
        g.fill(x + w - 3, y + 3, x + w - 1, y + h - 1, 0xFF555555);
    }

    /** 18x18 slot frame; output slots get a slightly bigger frame like the furnace result slot. */
    static void slotFrame(GuiGraphics g, int x, int y, boolean output) {
        if (output) {
            g.fill(x - 4, y - 4, x + 22, y + 22, 0xFF8B8B8B);
            g.fill(x - 4, y - 4, x + 21, y - 3, 0xFF373737);
            g.fill(x - 4, y - 4, x - 3, y + 21, 0xFF373737);
            g.fill(x - 3, y + 21, x + 22, y + 22, 0xFFFFFFFF);
            g.fill(x + 21, y - 3, x + 22, y + 22, 0xFFFFFFFF);
        }
        g.fill(x, y, x + 18, y + 18, 0xFF8B8B8B);
        g.fill(x, y, x + 17, y + 1, 0xFF373737);
        g.fill(x, y, x + 1, y + 17, 0xFF373737);
        g.fill(x + 1, y + 17, x + 18, y + 18, 0xFFFFFFFF);
        g.fill(x + 17, y + 1, x + 18, y + 18, 0xFFFFFFFF);
    }
}
