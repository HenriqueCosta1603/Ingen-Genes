package com.ingen.ingengenes.client.gui;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.genetics.DinoMutation;
import com.ingen.ingengenes.genetics.DnaGenome;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import org.jetbrains.annotations.Nullable;

/**
 * 2.0.12: field record of one dinosaur, opened by right-clicking it with the field guide. Shows sex, race,
 * growth, mutation, generation, the parents' names and, for each of the six genes, the child's value next to
 * the mother's and the father's. Everything shown is synced entity data (no extra packets).
 */
public class DinoInfoScreen extends Screen {
    private static final int W = 236;
    private static final int PLAIN_H = 186;
    private static final int[] GENES = {DnaGenome.GENE_SIZE, DnaGenome.GENE_AGGRESSION, DnaGenome.GENE_SKIN,
            DnaGenome.GENE_SPEED_RACE, DnaGenome.GENE_NIGHT_VISION, DnaGenome.GENE_REGENERATION};
    private static final int INK = 0xFF3B2A1A;
    private static final int INK_SOFT = 0xFF6B5638;
    private static final int GOLD = 0xFF9A6A12;

    private final BaseDinoEntity dino;

    public DinoInfoScreen(BaseDinoEntity dino) {
        super(Component.translatable("gui.ingen_genes.dino_info.title"));
        this.dino = dino;
    }

    /** 2.0.75: genes of other animals take lines of their own, two on each. */
    private int extraHeight() {
        int n = dino.extraGenes().size();
        return n == 0 ? 0 : 15 + (n + 1) / 2 * 11;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Nullable
    private static DnaGenome parse(String dna) {
        try {
            return dna.isEmpty() ? null : new DnaGenome(dna);
        } catch (IllegalArgumentException e) {
            return null;
        }
    }

    /** Drawn once, before the card: the call in {@code super.render} would blur the card itself. */
    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {}

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.renderBackground(g, mouseX, mouseY, partialTick);
        int H = PLAIN_H + extraHeight();
        int x = (width - W) / 2;
        int y = (height - H) / 2;
        // paper card
        g.fill(x - 1, y - 1, x + W + 1, y + H + 1, 0xFF5A4022);
        g.fill(x, y, x + W, y + H, 0xFFF3E6C4);
        g.fill(x + 3, y + 3, x + W - 3, y + 4, 0x66705532);

        Component name = dino.getName();
        g.drawString(font, name, x + 8, y + 8, INK, false);
        String tag = dino.lineageName();
        g.drawString(font, tag, x + W - 8 - font.width(tag), y + 8, INK_SOFT, false);

        int ly = y + 22;
        Component sex = Component.translatable(dino.isMale() ? "gui.ingen_genes.dino_info.male" : "gui.ingen_genes.dino_info.female");
        g.drawString(font, Component.translatable("gui.ingen_genes.dino_info.sex", sex), x + 8, ly, INK, false);
        g.drawString(font, Component.translatable("gui.ingen_genes.dino_info.age", Math.round(dino.growth() * 100)),
                x + 124, ly, INK, false);
        ly += 11;
        g.drawString(font, Component.translatable("gui.ingen_genes.dino_info.race",
                Component.translatable("race.ingen_genes." + dino.getVariant().getKey())), x + 8, ly, INK, false);
        ly += 11;
        DinoMutation mutation = dino.getMutation();
        // 2.0.21: with its severity ("Melanistic (mild)")
        int mutColor = switch (mutation.severity) {
            case NONE -> INK;
            case MILD -> 0xFF2E7D32;
            case MODERATE -> 0xFFB06A00;
            case ABERRATION -> 0xFFA01818;
        };
        g.drawString(font, Component.translatable("gui.ingen_genes.dino_info.mutation",
                mutation.describe().withStyle(net.minecraft.ChatFormatting.RESET)), x + 8, ly, mutColor, false);

        // genes: child / mother / father
        String[] lineage = dino.lineage();
        DnaGenome child = dino.genome();
        DnaGenome mother = parse(lineage[2]);
        DnaGenome father = parse(lineage[3]);
        ly += 15;
        g.drawString(font, Component.translatable("gui.ingen_genes.dino_info.genes"), x + 8, ly, GOLD, false);
        ly += 11;
        for (int gene : GENES) {
            g.drawString(font, Component.literal(gene + " ").append(Component.translatable("gene.ingen_genes." + gene)),
                    x + 8, ly, INK, false);
            int bx = x + 116;
            bar(g, bx, ly, child.readLocusValue(gene), 0xFF2E8B57);
            if (mother != null) bar(g, bx, ly + 3, mother.readLocusValue(gene), 0xFFC0508A);
            if (father != null) bar(g, bx, ly + 6, father.readLocusValue(gene), 0xFF3A6AC0);
            String v = String.valueOf(child.readLocusValue(gene));
            g.drawString(font, v, x + W - 8 - font.width(v), ly, INK_SOFT, false);
            ly += 11;
        }
        g.drawString(font, Component.translatable("gui.ingen_genes.dino_info.legend"), x + 8, ly, INK_SOFT, false);

        // parents
        ly += 14;
        g.drawString(font, Component.translatable("gui.ingen_genes.dino_info.parents"), x + 8, ly, GOLD, false);
        ly += 11;
        if (lineage[0].isEmpty() && lineage[1].isEmpty()) {
            g.drawString(font, Component.translatable("gui.ingen_genes.dino_info.wild"), x + 8, ly, INK_SOFT, false);
        } else {
            g.drawString(font, Component.translatable("gui.ingen_genes.dino_info.mother", lineage[0]), x + 8, ly, 0xFFC0508A, false);
            g.drawString(font, Component.translatable("gui.ingen_genes.dino_info.father", lineage[1]), x + 84, ly, 0xFF3A6AC0, false);
            g.drawString(font, Component.translatable("gui.ingen_genes.dino_info.generation", lineage[4]), x + 162, ly, INK_SOFT, false);
        }
        if (!dino.extraGenes().isEmpty()) {
            ly += 15;
            g.drawString(font, Component.translatable("tooltip.ingen_genes.extra_genes", dino.extraGenes().size(), com.ingen.ingengenes.genetics.ExtraGenes.SAFE), x + 8, ly, GOLD, false);
            int i = 0;
            for (var gene : dino.extraGenes()) {
                if (i % 2 == 0) ly += 11;
                g.drawString(font, font.plainSubstrByWidth(gene.code + " " + gene.title().getString().replaceAll(" \\(.*\\)$", ""), 108), x + 8 + i % 2 * 112, ly, INK, false);
                i++;
            }
        }
        super.render(g, mouseX, mouseY, partialTick);
    }

    /** 90 px bar for a gene value of 5-100. */
    private static void bar(GuiGraphics g, int x, int y, int value, int color) {
        g.fill(x, y, x + 90, y + 2, 0x33000000);
        g.fill(x, y, x + Math.round(value * 0.9F), y + 2, color);
    }
}
