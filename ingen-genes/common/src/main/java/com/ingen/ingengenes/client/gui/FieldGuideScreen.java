package com.ingen.ingengenes.client.gui;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.lab.BodyPart;
import com.ingen.ingengenes.lab.CatalogData;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.MutableComponent;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;

import java.util.List;

/**
 * The InGen Field Guidebook: a two-page spread (cover + contents, genetics chapters, one page per species).
 * Navigation: arrows / click the page corners, left-right keys, mouse wheel, Home/End, clickable contents.
 * Art lives in textures/gui (field_guide.png = book + arrows, guide/<species>.png = species plates) so it can
 * be replaced by hand-made or AI-generated art without touching this class.
 */
public class FieldGuideScreen extends Screen {
    private static final ResourceLocation BOOK = rl("textures/gui/field_guide.png");
    private static final ResourceLocation LOGO = rl("icon.png");
    private static final int TEX_W = 512;
    private static final int TEX_H = 256;

    private static final int BOOK_W = 280;
    private static final int BOOK_H = 180;
    private static final int PAGE_W = 118;
    private static final int LEFT_X = 15;
    private static final int RIGHT_X = 147;
    private static final int CONTENT_Y = 14;
    private static final int TEXT_Y = 34;
    private static final int TEXT_H = 122;

    private static final int ARROW_W = 23;
    private static final int ARROW_H = 13;
    private static final int ARROW_Y = 160;

    private static final int INK = 0xFF3B2A1A;
    private static final int INK_SOFT = 0xFF6B5638;
    private static final int GOLD = 0xFF9A6A12;

    private static int lastSpread = 0;   // reopening the book returns to the last spread

    private int spread;
    private int left;
    private int top;
    /** 2.0.13: fossil catalogue of the guide being read (data component of the held book). */
    private final CatalogData catalog;
    /** 2.0.71: pages of this book, only the catalogued species. */
    private final GuideContent content;

    public FieldGuideScreen() {
        this(CatalogData.EMPTY);
    }

    public FieldGuideScreen(CatalogData catalog) {
        super(Component.translatable("item.ingen_genes.ingen_field_guide"));
        this.catalog = catalog != null ? catalog : CatalogData.EMPTY;
        this.content = new GuideContent(this.catalog);
        this.spread = Math.max(0, Math.min(content.spreadCount() - 1, lastSpread));
    }

    private static void blitTex(GuiGraphics g, ResourceLocation tex, int x, int y, int u, int v, int w, int h, int texW, int texH) {
        g.blit(tex, x, y, (float) u, (float) v, w, h, texW, texH);
    }

    private static ResourceLocation rl(String path) {
        return ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, path);
    }

    @Override
    protected void init() {
        this.left = (this.width - BOOK_W) / 2;
        this.top = (this.height - BOOK_H) / 2;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    // ------------------------------------------------------------------------------------------ rendering

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        this.renderBackground(g, mouseX, mouseY, partialTick);
        blitTex(g, BOOK, left, top, 0, 0, BOOK_W, BOOK_H, TEX_W, TEX_H);

        drawPage(g, content.pages.get(spread * 2), left + LEFT_X, top + CONTENT_Y, mouseX, mouseY);
        drawPage(g, content.pages.get(spread * 2 + 1), left + RIGHT_X, top + CONTENT_Y, mouseX, mouseY);

        // page numbers
        drawCentered(g, Component.literal(String.valueOf(spread * 2 + 1)), left + LEFT_X + PAGE_W / 2, top + ARROW_Y + 3, INK_SOFT);
        drawCentered(g, Component.literal(String.valueOf(spread * 2 + 2)), left + RIGHT_X + PAGE_W / 2, top + ARROW_Y + 3, INK_SOFT);

        // navigation arrows
        if (spread > 0) {
            boolean hover = inside(mouseX, mouseY, prevX(), top + ARROW_Y, ARROW_W, ARROW_H);
            blitTex(g, BOOK, prevX(), top + ARROW_Y, 312, hover ? 13 : 0, ARROW_W, ARROW_H, TEX_W, TEX_H);
        }
        if (spread < content.spreadCount() - 1) {
            boolean hover = inside(mouseX, mouseY, nextX(), top + ARROW_Y, ARROW_W, ARROW_H);
            blitTex(g, BOOK, nextX(), top + ARROW_Y, 288, hover ? 13 : 0, ARROW_W, ARROW_H, TEX_W, TEX_H);
        }

        // "contents" link under the book
        Component contents = Component.translatable("gui.ingen_genes.guide.contents");
        int cw = this.font.width(contents);
        int cx = left + (BOOK_W - cw) / 2;
        int cy = top + BOOK_H + 5;
        boolean hoverContents = inside(mouseX, mouseY, cx - 3, cy - 2, cw + 6, 12);
        g.drawString(this.font, contents, cx, cy, hoverContents ? 0xFFFFD27A : 0xFFD8C9A8, true);
    }

    private void drawPage(GuiGraphics g, GuideContent.Page page, int x, int y, int mouseX, int mouseY) {
        switch (page.kind()) {
            case COVER -> drawCover(g, x, y);
            case CONTENTS -> drawContents(g, x, y, mouseX, mouseY);
            case SPECIES -> drawSpecies(g, page, x, y);
            case CATALOG -> drawCatalog(g, page, x, y);
            case PARTS -> drawParts(g, page, x, y);
            case GENES -> drawGenes(g, page, x, y);
            case PROGRESS -> drawProgress(g, page, x, y);
            default -> {
                drawTitle(g, page, x, y);
                drawWrapped(g, Component.translatable(page.bodyKey()), x, y + TEXT_Y - CONTENT_Y, PAGE_W, TEXT_H, INK);
            }
        }
    }

    private void drawCover(GuiGraphics g, int x, int y) {
        g.blit(LOGO, x + (PAGE_W - 64) / 2, y + 6, 64, 64, 0.0F, 0.0F, 400, 400, 400, 400);
        drawCenteredScaled(g, Component.translatable("guide.ingen_genes.cover.title"), x + PAGE_W / 2, y + 82, 1.25F, INK);
        drawCenteredScaled(g, Component.translatable("guide.ingen_genes.cover.subtitle"), x + PAGE_W / 2, y + 100, 0.8F, GOLD);
        drawCenteredScaled(g, Component.translatable("guide.ingen_genes.cover.version", InGenGenes.MOD_VERSION), x + PAGE_W / 2, y + 132, 0.7F, INK_SOFT);
    }

    private void drawContents(GuiGraphics g, int x, int y, int mouseX, int mouseY) {
        drawCenteredScaled(g, Component.translatable("gui.ingen_genes.guide.contents"), x + PAGE_W / 2, y + 2, 1.1F, INK);
        g.fill(x + 6, y + 15, x + PAGE_W - 6, y + 16, 0x66705532);
        int rowY = y + 24;
        for (GuideContent.Chapter chapter : content.chapters) {
            int targetSpread = chapter.page() / 2;
            boolean hover = inside(mouseX, mouseY, x, rowY - 2, PAGE_W, rowStep() - 2);
            Component title = Component.translatable(chapter.titleKey());
            int color = hover ? GOLD : INK;
            Component number = Component.literal(String.valueOf(chapter.page() + 1));
            drawFitted(g, title, x + 4, rowY, PAGE_W - 12 - rowWidth(number), rowScale(), color);
            drawFitted(g, number, x + PAGE_W - 4 - rowWidth(number), rowY, PAGE_W, rowScale(), INK_SOFT);
            if (hover) {
                int under = rowStep() >= 11 ? 9 : rowStep() - 1;
                g.fill(x + 4, rowY + under, x + PAGE_W - 4, rowY + under + 1, 0x88705532);
            }
            rowY += rowStep();
        }
        if (rowY <= y + 118) {
            drawWrapped(g, Component.translatable("gui.ingen_genes.guide.tip"), x + 4, y + 118, PAGE_W - 8, 40, INK_SOFT);
        }
    }

    /**
     * 2.0.12: more chapters than fit at 16 px per row are packed closer (10 chapters at 13 px).
     * 2.0.22: 15 chapters no longer fit at 11 px (the last rows ran into the arrows): rows go down to 8 px and the
     * titles are drawn smaller when they are packed below 11 px.
     * 2.0.23: 16 chapters: rows go down to 7 px.
     */
    private int rowStep() {
        return Math.max(7, Math.min(16, 122 / Math.max(1, content.chapters.size())));
    }

    private float rowScale() {
        return rowStep() >= 11 ? 1.0F : rowStep() >= 8 ? 0.8F : 0.75F;
    }

    private int rowWidth(Component text) {
        return Math.round(this.font.width(text) * rowScale());
    }

    /** 2.0.71: one line at {@code scale}, drawn smaller if it would be wider than {@code w}. */
    private void drawFitted(GuiGraphics g, Component text, int x, int y, int w, float scale, int color) {
        float s = Math.min(scale, w / (float) Math.max(1, this.font.width(text)));
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(s, s, 1.0F);
        g.drawString(this.font, text, 0, 0, color, false);
        g.pose().popPose();
    }

    private void drawSpecies(GuiGraphics g, GuideContent.Page page, int x, int y) {
        drawTitle(g, page, x, y);
        // plate with a thin frame
        int px = x + (PAGE_W - 112) / 2;
        int py = y + 20;
        g.fill(px - 2, py - 2, px + 114, py + 66, 0x55705532);
        g.fill(px - 1, py - 1, px + 113, py + 65, 0x33FFF6DC);
        blitTex(g, rl("textures/gui/guide/" + page.id() + ".png"), px, py, 0, 0, 112, 64, 112, 64);

        Component info = Component.translatable(page.infoKey());
        drawWrapped(g, info, x, y + 90, PAGE_W, 10, GOLD); // one line, so that the text below ends above the arrows
        drawWrapped(g, Component.translatable(page.bodyKey()), x, y + 101, PAGE_W, 43, INK);
    }

    /**
     * 2.0.13: catalogue page of one species: every part it has, found ones marked, with how rare it is. 2.0.71: the
     * genes of each part are only on the parts page (the lines ran over the next page) and species that were not
     * catalogued have no page at all.
     */
    private void drawCatalog(GuiGraphics g, GuideContent.Page page, int x, int y) {
        CatalogData.Entry entry = catalog.get(page.id());
        drawTitle(g, page.titleKeyFor(GuideContent.Kind.SPECIES), x, y);
        Component summary = Component.translatable("guide.ingen_genes.catalog.summary", entry.found().size(), entry.partCount(), entry.count());
        drawWrapped(g, summary, x + 2, y + 19, PAGE_W - 4, 10, GOLD);
        int rowY = y + 31;
        float s = 0.62F;
        for (BodyPart part : BodyPart.FOSSIL_PARTS) {
            if (!entry.has(part)) continue;
            boolean found = entry.hasFound(part);
            MutableComponent line = Component.literal(found ? "\u2714 " : "\u00b7 ")
                    .append(Component.translatable(part.translationKey()))
                    .append(" (").append(Component.translatable("rarity.ingen_genes." + entry.rarity(part))).append(")");
            drawFitted(g, line, x + 2, rowY, PAGE_W - 4, TextFit.dense(line) ? TextFit.crisp(0.85F) : s, found ? INK : INK_SOFT);
            rowY += 9;
        }
    }

    /** 2.0.71: first page of the species chapter: how many species this guide knows and how to add more. */
    private void drawProgress(GuiGraphics g, GuideContent.Page page, int x, int y) {
        drawTitle(g, page, x, y);
        int known = content.knownSpecies();
        int total = GuideContent.SPECIES.length;
        drawCenteredScaled(g, Component.literal(known + " / " + total), x + PAGE_W / 2, y + 28, 1.8F, GOLD);
        g.fill(x + 10, y + 50, x + PAGE_W - 10, y + 56, 0x55705532);
        g.fill(x + 10, y + 50, x + 10 + (PAGE_W - 20) * known / total, y + 56, GOLD);
        drawWrapped(g, Component.translatable(page.bodyKey()), x + 4, y + 66, PAGE_W - 8, 76, INK);
    }

    /** 2.0.75: number, name, donor and effect of a few extra genes. */
    private void drawGenes(GuiGraphics g, GuideContent.Page page, int x, int y) {
        drawTitle(g, page, x, y);
        int rowY = y + 19;
        for (com.ingen.ingengenes.genetics.ExtraGene gene : GuideContent.genesOn(page)) {
            drawFitted(g, Component.literal(gene.code + " ").append(gene.title()), x + 2, rowY, PAGE_W - 4, 0.75F, GOLD);
            float s = GuideContent.geneScale(gene);
            int line = 0;
            for (FormattedCharSequence l : GuideContent.geneLines(this.font, gene)) {
                g.pose().pushPose();
                g.pose().translate(x + 2, rowY + 8 + line++ * 10.3F * s, 0);
                g.pose().scale(s, s, 1.0F);
                g.drawString(this.font, l, 0, 0, INK, false);
                g.pose().popPose();
            }
            rowY += GuideContent.geneHeight(this.font, gene);
        }
    }

    /** 2.0.13: which genes every part reads best (static, from {@link BodyPart}). */
    private void drawParts(GuiGraphics g, GuideContent.Page page, int x, int y) {
        drawTitle(g, page, x, y);
        int rowY = y + 21;
        float s = 0.62F;
        for (BodyPart part : BodyPart.FOSSIL_PARTS) {
            MutableComponent line = Component.translatable(part.translationKey()).withStyle(ChatFormatting.BOLD)
                    .append(Component.literal(": ").withStyle(ChatFormatting.RESET)).append(genesOf(part).withStyle(ChatFormatting.RESET));
            drawFitted(g, line, x + 2, rowY, PAGE_W - 4, TextFit.dense(line) ? 0.85F : s, INK);
            rowY += 9;
        }
        drawWrapped(g, Component.translatable("guide.ingen_genes.catalog_parts.note"), x + 2, rowY + 2, PAGE_W - 4, 16, INK_SOFT);
    }

    private static MutableComponent genesOf(BodyPart part) {
        MutableComponent out = Component.empty();
        int[] loci = part.goodLoci();
        for (int i = 0; i < loci.length; i++) {
            if (i > 0) out.append(", ");
            out.append(Component.translatable("gene.ingen_genes." + (100 + loci[i] * 10) + ".short"));
        }
        return out;
    }

    private void drawTitle(GuiGraphics g, Component title, int x, int y) {
        drawCenteredScaled(g, title, x + PAGE_W / 2, y + 2, this.font.width(title) > 100 ? 0.9F : 1.15F, INK);
        g.fill(x + 6, y + 15, x + PAGE_W - 6, y + 16, 0x66705532);
    }

    private void drawTitle(GuiGraphics g, GuideContent.Page page, int x, int y) {
        Component title = Component.translatable(page.titleKey());
        drawCenteredScaled(g, title, x + PAGE_W / 2, y + 2, this.font.width(title) > 100 ? 0.9F : 1.15F, INK);
        g.fill(x + 6, y + 15, x + PAGE_W - 6, y + 16, 0x66705532);
    }

    /** Draws wrapped text, shrinking it step by step until it fits the box; never draws outside it. */
    private void drawWrapped(GuiGraphics g, Component text, int x, int y, int w, int h, int color) {
        float[] scales = {1.0F, 0.9F, 0.8F, 0.7F, 0.65F, 0.6F, 0.55F, 0.5F};
        int lineStep = this.font.lineHeight + 1;
        for (int i = 0; i < scales.length; i++) {
            float s = scales[i];
            List<FormattedCharSequence> lines = TextFit.split(this.font, text, Math.round(w / s));
            boolean last = i == scales.length - 1;
            if (lines.size() * lineStep * s <= h || last) {
                if (s < 0.9F && TextFit.dense(text)) { // 2.0.81: sharper glyphs
                    s = TextFit.crisp(s);
                    lines = TextFit.split(this.font, text, Math.round(w / s));
                }
                int maxLines = Math.max(1, (int) (h / (lineStep * s)));
                PoseStack pose = g.pose();
                pose.pushPose();
                pose.translate(x, y, 0);
                pose.scale(s, s, 1.0F);
                for (int l = 0; l < lines.size() && l < maxLines; l++) {
                    g.drawString(this.font, lines.get(l), 0, l * lineStep, color, false);
                }
                pose.popPose();
                return;
            }
        }
    }

    private void drawCentered(GuiGraphics g, Component text, int cx, int y, int color) {
        g.drawString(this.font, text, cx - this.font.width(text) / 2, y, color, false);
    }

    private void drawCenteredScaled(GuiGraphics g, Component text, int cx, int y, float scale, int color) {
        PoseStack pose = g.pose();
        pose.pushPose();
        float fit = Math.min(scale, (PAGE_W + 2) / (float) Math.max(1, this.font.width(text))); // 2.0.81: never wider than the page
        pose.translate(cx, y + (scale - fit) * 4.0F, 0);
        pose.scale(fit, fit, 1.0F);
        g.drawString(this.font, text, -this.font.width(text) / 2, 0, color, false);
        pose.popPose();
    }

    // ------------------------------------------------------------------------------------------ input

    private int prevX() {
        return left + LEFT_X + 2;
    }

    private int nextX() {
        return left + RIGHT_X + PAGE_W - ARROW_W - 2;
    }

    private static boolean inside(double mx, double my, int x, int y, int w, int h) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    private void goTo(int newSpread) {
        int clamped = Math.max(0, Math.min(content.spreadCount() - 1, newSpread));
        if (clamped != spread) {
            spread = clamped;
            lastSpread = clamped;
            Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.BOOK_PAGE_TURN, 1.0F));
        }
    }

    @Override
    public boolean mouseClicked(double mx, double my, int button) {
        if (button == 0) {
            if (spread > 0 && inside(mx, my, prevX(), top + ARROW_Y, ARROW_W, ARROW_H)) {
                goTo(spread - 1);
                return true;
            }
            if (spread < content.spreadCount() - 1 && inside(mx, my, nextX(), top + ARROW_Y, ARROW_W, ARROW_H)) {
                goTo(spread + 1);
                return true;
            }
            Component contents = Component.translatable("gui.ingen_genes.guide.contents");
            int cw = this.font.width(contents);
            if (inside(mx, my, left + (BOOK_W - cw) / 2 - 3, top + BOOK_H + 3, cw + 6, 12)) {
                goTo(0);
                return true;
            }
            // contents page (right page of spread 0)
            if (spread == 0) {
                int rowY = top + CONTENT_Y + 24;
                for (GuideContent.Chapter chapter : content.chapters) {
                    if (inside(mx, my, left + RIGHT_X, rowY - 2, PAGE_W, rowStep() - 2)) {
                        goTo(chapter.page() / 2);
                        return true;
                    }
                    rowY += rowStep();
                }
            }
        }
        return super.mouseClicked(mx, my, button);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double scrollX, double scrollY) {
        if (scrollY != 0) {
            goTo(spread + (scrollY < 0 ? 1 : -1));
            return true;
        }
        return super.mouseScrolled(mx, my, scrollX, scrollY);
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (keyCode == 263 || keyCode == 65) {            // LEFT, A
            goTo(spread - 1);
            return true;
        }
        if (keyCode == 262 || keyCode == 68) {            // RIGHT, D
            goTo(spread + 1);
            return true;
        }
        if (keyCode == 268) {                             // HOME
            goTo(0);
            return true;
        }
        if (keyCode == 269) {                             // END
            goTo(content.spreadCount() - 1);
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }
}
