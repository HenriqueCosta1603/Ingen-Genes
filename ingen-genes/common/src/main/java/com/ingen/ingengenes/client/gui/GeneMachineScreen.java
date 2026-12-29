package com.ingen.ingengenes.client.gui;

import com.ingen.ingengenes.block.entity.GeneticWorkbenchBlockEntity;
import com.ingen.ingengenes.block.entity.HybridComposerBlockEntity;
import com.ingen.ingengenes.block.entity.MutationChamberBlockEntity;
import com.ingen.ingengenes.block.entity.RaceGeneratorBlockEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.genetics.DinoEggData;
import com.ingen.ingengenes.genetics.DinoMutation;
import com.ingen.ingengenes.genetics.DinoVariant;
import com.ingen.ingengenes.genetics.DnaGenome;
import com.ingen.ingengenes.genetics.GeneLab;
import com.ingen.ingengenes.item.AnimalSampleItem;
import com.ingen.ingengenes.item.DinoEggItem;
import com.ingen.ingengenes.item.GeneFragmentItem;
import com.ingen.ingengenes.item.SampleItem;
import com.ingen.ingengenes.lab.AnimalDonor;
import com.ingen.ingengenes.lab.AnimalGeneData;
import com.ingen.ingengenes.lab.GeneAnimal;
import com.ingen.ingengenes.lab.GeneFragmentData;
import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.lab.SampleData;
import com.ingen.ingengenes.menu.LabMachine;
import com.ingen.ingengenes.menu.LabMachineMenu;
import com.ingen.ingengenes.registry.GeneLabRegistries;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

import java.util.ArrayList;
import java.util.List;

/**
 * 2.0.20: GUI of the genetic engineering machines. Everything is drawn procedurally like {@link LabMachineScreen}.
 * The numbers shown (costs, odds, effects) come from {@link GeneLab}, the same code the server runs; the item data
 * shown comes from the items' synced data components; the workbench draft comes from the menu's data slots. Buttons
 * are sent to the server with the vanilla "menu button" packet (no custom networking needed on either loader).
 */
public class GeneMachineScreen extends LabMachineScreen {
    private static final int GRID_X = 48;
    private static final int GRID_Y = 18;
    private static final int ROW_H = 15;
    private static final int CELL = 8;

    private record Btn(int x, int y, int w, int h, int id, String label, boolean selected, boolean enabled, Component tip) {}

    public GeneMachineScreen(LabMachineMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title);
        if (menu.kind == LabMachine.GENETIC_WORKBENCH || menu.kind == LabMachine.GENOME_ANALYZER) {
            this.imageWidth = 240;
            this.inventoryLabelY = 10000; // the machine slots sit where the label would be
        }
    }

    @Override
    protected boolean showOrigin() {
        return menu.kind != LabMachine.GENETIC_WORKBENCH && menu.kind != LabMachine.GENOME_ANALYZER
                && menu.kind != LabMachine.NUCLEOTIDE_SYNTHESIZER;
    }

    private ItemStack item(int slot) {
        return menu.getSlot(slot).getItem();
    }

    private void press(int id) {
        if (minecraft != null && minecraft.gameMode != null) {
            minecraft.gameMode.handleInventoryButtonClick(menu.containerId, id);
        }
    }

    // ------------------------------------------------------------------ workbench helpers
    private String draft() {
        int[] words = new int[GeneticWorkbenchBlockEntity.DRAFT_WORDS];
        for (int i = 0; i < words.length; i++) words[i] = menu.custom(i);
        return GeneticWorkbenchBlockEntity.decodeDraft(words);
    }

    private int flags() {
        return menu.custom(GeneticWorkbenchBlockEntity.DRAFT_WORDS);
    }

    private static int letterX(int i) {
        return GRID_X + i * CELL + (i / 3) * 3;
    }

    /** Letter position under the mouse (0-71) or -1. */
    private int letterAt(double mx, double my) {
        int rx = (int) mx - leftPos;
        int ry = (int) my - topPos;
        for (int locus = 0; locus < DnaGenome.LOCUS_COUNT; locus++) {
            int y = GRID_Y + locus * ROW_H;
            if (ry < y - 1 || ry >= y + 10) continue;
            for (int i = 0; i < DnaGenome.LOCUS_LENGTH; i++) {
                int x = letterX(i);
                if (rx >= x - 1 && rx < x + CELL - 1) return locus * DnaGenome.LOCUS_LENGTH + i;
            }
        }
        return -1;
    }

    // ------------------------------------------------------------------ buttons
    private List<Btn> buttons() {
        List<Btn> list = new ArrayList<>();
        switch (menu.kind) {
            case GENETIC_WORKBENCH -> {
                SampleData data = GeneticWorkbenchBlockEntity.editable(item(0));
                boolean ready = data != null && (flags() & GeneticWorkbenchBlockEntity.FLAG_SAMPLE) != 0;
                boolean pending = (flags() & GeneticWorkbenchBlockEntity.FLAG_PENDING) != 0;
                int[] cost = ready ? GeneLab.editCost(data.sequence(), draft()) : new int[4];
                boolean afford = true;
                for (int i = 0; i < 4; i++) afford &= item(1 + i).getCount() >= cost[i];
                list.add(new Btn(84, 117, 36, 16, GeneticWorkbenchBlockEntity.APPLY,
                        Component.translatable("gui.ingen_genes.genetic_workbench.apply").getString(), pending,
                        ready && !pending && GeneLab.total(cost) > 0 && afford,
                        Component.translatable("gui.ingen_genes.genetic_workbench.apply.tip")));
                list.add(new Btn(8, 40, 18, 12, GeneticWorkbenchBlockEntity.RESET, "↺", false, ready,
                        Component.translatable("gui.ingen_genes.genetic_workbench.reset")));
            }
            case MUTATION_CHAMBER -> {
                int extra = menu.extra();
                for (int i = 0; i < 6; i++) {
                    list.add(new Btn(8 + i * 24, 74, 22, 12, i, String.valueOf(100 + i * 10),
                            MutationChamberBlockEntity.locus(extra) == i, true,
                            Component.translatable("gene.ingen_genes." + (100 + i * 10))));
                }
                boolean down = MutationChamberBlockEntity.lowering(extra);
                list.add(new Btn(152, 74, 18, 12, MutationChamberBlockEntity.TOGGLE_DIR, down ? "▼" : "▲", false, true,
                        Component.translatable(down ? "gui.ingen_genes.mutation_chamber.lower" : "gui.ingen_genes.mutation_chamber.raise")));
            }
            case RACE_GENERATOR -> {
                DinoVariant[] all = DinoVariant.values();
                SampleData data = HybridComposerBlockEntity.complete(item(0));
                for (int i = 0; i < all.length; i++) {
                    boolean ok = data == null || GeneLab.raceCompatible(data.species(), all[i]);
                    list.add(new Btn(26 + i * 48, 74, 46, 14, i, all[i].getRaceCode(), menu.extra() == i + 1, ok,
                            Component.translatable("race.ingen_genes." + all[i].getKey())));
                }
            }
            default -> {}
        }
        return list;
    }

    @Override
    public boolean mouseClicked(double mx, double my, int button) {
        for (Btn b : buttons()) {
            if (b.enabled && button == 0 && isHovering(b.x, b.y, b.w, b.h, mx, my)) {
                press(b.id);
                playClick();
                return true;
            }
        }
        if (menu.kind == LabMachine.GENETIC_WORKBENCH && (button == 0 || button == 1)) {
            int pos = letterAt(mx, my);
            boolean pending = (flags() & GeneticWorkbenchBlockEntity.FLAG_PENDING) != 0;
            if (pos >= 0 && GeneLab.editable(pos) && !pending && (flags() & GeneticWorkbenchBlockEntity.FLAG_SAMPLE) != 0) {
                int current = GeneLab.BASES.indexOf(draft().charAt(pos));
                int next = (current + (button == 0 ? 1 : 3)) % 4;
                press(pos * 4 + next);
                playClick();
                return true;
            }
        }
        return super.mouseClicked(mx, my, button);
    }

    private void playClick() {
        if (minecraft != null) {
            minecraft.getSoundManager().play(net.minecraft.client.resources.sounds.SimpleSoundInstance.forUI(
                    net.minecraft.sounds.SoundEvents.UI_BUTTON_CLICK, 1.0F));
        }
    }

    // ------------------------------------------------------------------ drawing
    @Override
    protected void renderExtraBg(GuiGraphics g, int x, int y, int mouseX, int mouseY) {
        for (Btn b : buttons()) {
            boolean hover = isHovering(b.x, b.y, b.w, b.h, mouseX, mouseY);
            int bx = x + b.x;
            int by = y + b.y;
            int face = !b.enabled ? 0xFF8B8B8B : b.selected ? 0xFF3A8A5A : hover ? 0xFFA0B4D0 : 0xFFD8D8D8;
            g.fill(bx, by, bx + b.w, by + b.h, 0xFF000000);
            g.fill(bx + 1, by + 1, bx + b.w - 1, by + b.h - 1, face);
            g.fill(bx + 1, by + 1, bx + b.w - 1, by + 2, b.selected ? 0xFF5AB07A : 0xFFFFFFFF);
            int color = !b.enabled ? 0xFF555555 : b.selected ? 0xFFFFFFFF : 0xFF202020;
            float s = font.width(b.label) > b.w - 4 ? Math.min(0.75F, (b.w - 3) / (float) font.width(b.label)) : 1.0F;
            g.pose().pushPose();
            g.pose().translate(bx + b.w / 2.0F - font.width(b.label) * s / 2.0F, by + (b.h - 8 * s) / 2.0F + 0.5F, 0);
            g.pose().scale(s, s, 1.0F);
            g.drawString(font, b.label, 0, 0, color, false);
            g.pose().popPose();
        }
        if (menu.kind == LabMachine.GENETIC_WORKBENCH) {
            drawGenomeGrid(g, x, y, mouseX, mouseY);
        } else if (menu.kind == LabMachine.GENOME_ANALYZER) {
            // dark screen of the analyzer
            g.fill(x + 30, y + 16, x + 233, y + 136, 0xFF101A14);
            g.fill(x + 31, y + 17, x + 232, y + 135, 0xFF14261C);
        }
    }

    private void drawGenomeGrid(GuiGraphics g, int x, int y, int mouseX, int mouseY) {
        g.fill(x + 28, y + 15, x + 236, y + 15 + ROW_H * 6 + 2, 0xFF2A2F36);
        SampleData data = GeneticWorkbenchBlockEntity.editable(item(0));
        boolean ready = data != null && (flags() & GeneticWorkbenchBlockEntity.FLAG_SAMPLE) != 0;
        if (!ready) {
            Component msg = Component.translatable(item(0).isEmpty() ? "gui.ingen_genes.genetic_workbench.empty"
                    : "gui.ingen_genes.genetic_workbench.invalid");
            int line = 0;
            for (var l : font.split(msg, 196)) {
                g.drawString(font, l, x + 34, y + 40 + line++ * 10, 0xFFE0C070, false);
            }
            return;
        }
        String draft = draft();
        String orig = data.sequence();
        int hovered = letterAt(mouseX, mouseY);
        for (int locus = 0; locus < DnaGenome.LOCUS_COUNT; locus++) {
            int ry = y + GRID_Y + locus * ROW_H;
            g.drawString(font, String.valueOf(100 + locus * 10), x + 30, ry, 0xFF9FB4C8, false);
            for (int i = 0; i < DnaGenome.LOCUS_LENGTH; i++) {
                int pos = locus * DnaGenome.LOCUS_LENGTH + i;
                int lx = x + letterX(i);
                if (i < 3) g.fill(lx - 1, ry - 1, lx + CELL - 1, ry + 9, 0xFF3C4A5A); // gene value codon
                if (pos == hovered && GeneLab.editable(pos)) g.fill(lx - 1, ry - 1, lx + CELL - 1, ry + 9, 0xFF6A7F96);
                char c = draft.charAt(pos);
                int color;
                if (!GeneLab.editable(pos)) color = 0xFFC8963C;          // race block: Race Generator only
                else if (c != orig.charAt(pos)) color = 0xFF58B4FF;      // edited
                else color = baseColor(c);
                g.drawString(font, String.valueOf(c), lx, ry, color, false);
            }
            // value + predicted effect
            int value = GeneLab.geneValue(draft.substring(locus * 12, locus * 12 + 3));
            int before = GeneLab.geneValue(orig.substring(locus * 12, locus * 12 + 3));
            GeneLab.Effect effect = GeneLab.effect(locus, value);
            String v = String.valueOf(value);
            g.drawString(font, v, x + 158, ry, value == before ? 0xFFDDDDDD : 0xFF58B4FF, false);
            Component eff = Component.translatable(effect.key(), signed(effect.number()));
            TextFit.line(g, font, eff, x + 174, ry + 1, 60, 0.72F, severityColor(effect.severity()));
        }
    }

    private static String signed(int n) {
        return n > 0 ? "+" + n : String.valueOf(n);
    }

    private static int baseColor(char c) {
        return switch (c) {
            case 'A' -> 0xFF7FD67F;
            case 'C' -> 0xFF7FB4FF;
            case 'G' -> 0xFFFFD27F;
            default -> 0xFFFF8A8A;
        };
    }

    private static int severityColor(GeneLab.Severity s) {
        return switch (s) {
            case GOOD -> 0xFF8FE08F;
            case NEUTRAL -> 0xFFCCCCCC;
            case BAD -> 0xFFFFB070;
            case DANGER -> 0xFFFF5A5A;
        };
    }

    @Override
    protected void renderExtraLabels(GuiGraphics g, int mouseX, int mouseY) {
        switch (menu.kind) {
            case GENETIC_WORKBENCH -> workbenchLabels(g);
            case NUCLEOTIDE_SYNTHESIZER -> {
                char base = LabMachine.synthesizedBase(item(0));
                if (base != 0) {
                    small(g, Component.translatable("gui.ingen_genes.nucleotide_synthesizer.makes",
                            Component.translatable("item.ingen_genes." + flaskId(base))), 100, 58, 0xFF2A5A2A, 70);
                }
            }
            case CLONING_TANK -> {
                SampleData data = LabSampling.get(item(0));
                if (data != null && data.hasSpecies()) {
                    small(g, Component.translatable("entity.ingen_genes." + data.species()), 100, 60, 0xFF303030, 70);
                    if (data.isHybrid()) small(g, Component.translatable("gui.ingen_genes.hybrid"), 100, 68, 0xFF7A3A9A, 70);
                    if (!data.isComplete()) small(g, Component.translatable("gui.ingen_genes.need_complete"), 100, 68, 0xFFAA2222, 70);
                }
            }
            case HYBRID_COMPOSER -> composerLabels(g);
            case MUTATION_CHAMBER -> mutationLabels(g);
            case RACE_GENERATOR -> raceLabels(g);
            case GENOME_ANALYZER -> analyzerLabels(g);
            default -> {}
        }
    }

    private static String flaskId(char base) {
        return switch (base) {
            case 'A' -> "nucleotide_adenine";
            case 'C' -> "nucleotide_cytosine";
            case 'G' -> "nucleotide_guanine";
            default -> "nucleotide_thymine";
        };
    }

    private void small(GuiGraphics g, Component text, int x, int y, int color, int maxWidth) {
        TextFit.line(g, font, text, x, y, maxWidth, 0.75F, color);
    }

    private void workbenchLabels(GuiGraphics g) {
        SampleData data = GeneticWorkbenchBlockEntity.editable(item(0));
        if (data == null || (flags() & GeneticWorkbenchBlockEntity.FLAG_SAMPLE) == 0) return;
        int[] cost = GeneLab.editCost(data.sequence(), draft());
        MutableComponent line = Component.translatable("gui.ingen_genes.genetic_workbench.cost");
        for (int i = 0; i < 4; i++) {
            boolean ok = item(1 + i).getCount() >= cost[i];
            line.append(Component.literal(" " + GeneLab.BASES.charAt(i) + cost[i]).withStyle(ok ? ChatFormatting.DARK_GREEN : ChatFormatting.RED));
        }
        line.append(Component.literal("  "))
                .append(Component.translatable("gui.ingen_genes.genetic_workbench.error", GeneLab.editErrorChance(data.integrity(), data.foreign())));
        small(g, line, 30, 108, 0xFF303030, 120);
        if ((flags() & GeneticWorkbenchBlockEntity.FLAG_PENDING) != 0) {
            small(g, Component.translatable("gui.ingen_genes.genetic_workbench.pending"), 160, 108, 0xFF2050A0, 75);
        }
    }

    private void composerLabels(GuiGraphics g) {
        SampleData a = HybridComposerBlockEntity.complete(item(0));
        SampleData b = HybridComposerBlockEntity.complete(item(1));
        if (a == null || b == null) {
            if (!item(0).isEmpty() || !item(1).isEmpty()) {
                small(g, Component.translatable("gui.ingen_genes.need_complete"), 96, 58, 0xFFAA2222, 76);
            }
            return;
        }
        int compat = GeneLab.hybridCompat(a.species(), b.species());
        if (a.species().equals(b.species())) {
            small(g, Component.translatable("gui.ingen_genes.hybrid_composer.same"), 96, 58, 0xFFAA2222, 76);
            return;
        }
        int color = compat >= GeneLab.MIN_HYBRID_COMPAT ? 0xFF2A6A2A : 0xFFAA2222;
        small(g, Component.translatable("gui.ingen_genes.hybrid_composer.compat", compat), 96, 58, color, 76);
        if (compat >= GeneLab.MIN_HYBRID_COMPAT) {
            int ab = GeneLab.aberrationChance(compat, a.foreign(), b.foreign());
            small(g, Component.translatable("gui.ingen_genes.hybrid_composer.aberration", ab), 96, 66, ab >= 30 ? 0xFFAA2222 : 0xFF8A6A1A, 76);
        } else {
            small(g, Component.translatable("gui.ingen_genes.hybrid_composer.incompatible"), 96, 66, 0xFFAA2222, 76);
        }
    }

    private void mutationLabels(GuiGraphics g) {
        SampleData data = HybridComposerBlockEntity.complete(item(0));
        if (data == null) {
            if (!item(0).isEmpty()) small(g, Component.translatable("gui.ingen_genes.need_complete"), 66, 58, 0xFFAA2222, 104);
            return;
        }
        int[] odds = GeneLab.mutationOdds(data.integrity(), data.foreign(), !data.mutation().isEmpty());
        small(g, Component.translatable("gui.ingen_genes.mutation_chamber.odds", odds[0], odds[1], odds[2]), 66, 58, 0xFF303030, 104);
        // risk bar: green success, orange negative, red aberration
        int bx = 66;
        int by = 66;
        int w = 104;
        g.fill(bx, by, bx + w, by + 4, 0xFF373737);
        int ok = odds[0] * w / 100;
        int bad = odds[1] * w / 100;
        g.fill(bx, by, bx + ok, by + 4, 0xFF4CB04C);
        g.fill(bx + ok, by, bx + ok + bad, by + 4, 0xFFE0A030);
        g.fill(bx + ok + bad, by, bx + w, by + 4, 0xFFC03030);
    }

    private void raceLabels(GuiGraphics g) {
        SampleData data = HybridComposerBlockEntity.complete(item(0));
        if (data == null) {
            if (!item(0).isEmpty()) small(g, Component.translatable("gui.ingen_genes.need_complete"), 100, 44, 0xFFAA2222, 70);
            return;
        }
        DinoVariant now = GeneLab.raceOf(data.sequence());
        small(g, Component.translatable("gui.ingen_genes.race_generator.now", Component.translatable("race.ingen_genes." + now.getKey())),
                26, 40, 0xFF303030, 70);
        DinoVariant target = RaceGeneratorBlockEntity.target(menu.extra());
        if (target == null) {
            small(g, Component.translatable("gui.ingen_genes.race_generator.pick"), 100, 44, 0xFF505050, 70);
            return;
        }
        if (!GeneLab.raceCompatible(data.species(), target)) {
            small(g, Component.translatable("gui.ingen_genes.race_generator.incompatible"), 100, 44, 0xFFAA2222, 70);
            return;
        }
        if (target == now) {
            small(g, Component.translatable("gui.ingen_genes.race_generator.same"), 100, 44, 0xFF505050, 70);
            return;
        }
        String next = RaceGeneratorBlockEntity.result(item(0), menu.extra());
        int[] cost = next == null ? new int[4] : GeneLab.editCost(data.sequence(), next);
        MutableComponent line = Component.translatable("gui.ingen_genes.genetic_workbench.cost");
        for (int i = 0; i < 4; i++) {
            if (cost[i] > 0) {
                line.append(Component.literal(" " + GeneLab.BASES.charAt(i) + cost[i])
                        .withStyle(item(1 + i).getCount() >= cost[i] ? ChatFormatting.DARK_GREEN : ChatFormatting.RED));
            }
        }
        small(g, Component.translatable("gui.ingen_genes.race_generator.ok"), 100, 44, 0xFF2A6A2A, 70);
        small(g, line, 100, 56, 0xFF303030, 70);
    }

    // ------------------------------------------------------------------ analyzer
    private void analyzerLabels(GuiGraphics g) {
        ItemStack stack = item(2).isEmpty() ? item(0) : item(2);
        boolean done = !item(2).isEmpty();
        int x = 34;
        int y = 20;
        List<Component> lines = new ArrayList<>();
        if (stack.isEmpty()) {
            lines.add(Component.translatable("gui.ingen_genes.genome_analyzer.empty"));
        } else if (!done) {
            lines.add(Component.translatable("gui.ingen_genes.genome_analyzer.scanning", menu.progress() * 100 / menu.totalTime()));
        } else {
            describe(stack, lines);
        }
        // 2.0.81: smaller when the lines of a longer language would run out of the screen
        float s = 1.0F;
        List<net.minecraft.util.FormattedCharSequence> rows = rows(lines, s);
        while (rows.size() * 10 * s > 114 && s > 0.65F) rows = rows(lines, s -= 0.1F);
        if (s < 0.95F && !lines.isEmpty() && TextFit.dense(lines.get(0))) rows = rows(lines, s = TextFit.crisp(s));
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(s, s, 1.0F);
        for (int i = 0; i < rows.size() && (i + 1) * 10 * s <= 116; i++) g.drawString(font, rows.get(i), 0, i * 10, 0xFF9CF0B0, false);
        g.pose().popPose();
    }

    private List<net.minecraft.util.FormattedCharSequence> rows(List<Component> lines, float s) {
        List<net.minecraft.util.FormattedCharSequence> rows = new ArrayList<>();
        for (Component c : lines) rows.addAll(font.split(c, Math.round(196 / s)));
        return rows;
    }

    private void describe(ItemStack stack, List<Component> lines) {
        SampleData data = LabSampling.get(stack);
        DinoEggData egg = DinoEggItem.data(stack);
        GeneFragmentData frag = GeneFragmentItem.data(stack);
        AnimalGeneData animal = AnimalSampleItem.data(stack);
        String strand = "";
        if (data != null) {
            boolean hidden = stack.getItem() instanceof SampleItem s && (s.isRaw() || (s.isFossil() && !data.identified()));
            lines.add(kv("species", hidden || !data.hasSpecies() ? Component.translatable("tooltip.ingen_genes.sample.species_unknown")
                    : Component.translatable("entity.ingen_genes." + data.species())));
            if (data.isHybrid()) lines.add(Component.translatable("gui.ingen_genes.hybrid").withStyle(ChatFormatting.LIGHT_PURPLE));
            if (data.isSequenced()) {
                strand = data.sequence();
                lines.add(kv("race", com.ingen.ingengenes.genetics.RaceMarkers.summary(
                        com.ingen.ingengenes.genetics.RaceMarkers.read(strand)))); // 2.0.25: race markers
            }
            // 2.0.22: the sex line (always "decided by the incubator" for DNA) made room for the purity bar
            lines.add(kv("age", Component.translatable("tooltip.ingen_genes.sample.age_value", data.ageMa())));
            lines.add(kv("integrity", Component.literal(data.integrity() + "%  ")
                    .append(Component.translatable("gui.ingen_genes.genome_analyzer.foreign", data.foreign()))));
            int purity = data.purityValue();
            lines.add(Component.translatable("gui.ingen_genes.genome_analyzer.purity").withStyle(ChatFormatting.GRAY)
                    .append(Component.literal(": ").withStyle(ChatFormatting.GRAY))
                    .append(com.ingen.ingengenes.lab.DnaPurity.bar(purity)));
            if (com.ingen.ingengenes.lab.DnaPurity.wrongRaceChance(purity) > 0 && !data.isSequenced()) {
                lines.add(Component.translatable("gui.ingen_genes.genome_analyzer.purity_risk",
                        com.ingen.ingengenes.lab.DnaPurity.wrongRaceChance(purity)).withStyle(ChatFormatting.GOLD));
            }
            DinoMutation m = DinoMutation.byId(data.mutation());
            if (m != DinoMutation.NONE) lines.add(kv("mutation", m.describe()));
            com.ingen.ingengenes.genetics.ExtraGenes.describe(data.extras(), lines); // 2.0.75
            if (data.isSequenced() && data.hasSpecies()) {
                lines.add(com.ingen.ingengenes.genetics.GeneticStress.describe(com.ingen.ingengenes.genetics.GeneticStress
                        .ofSample(data, com.ingen.ingengenes.genetics.GeneticStress.gaps(data)), true));
            }
            if (!data.isSequenced()) lines.add(Component.translatable("gui.ingen_genes.genome_analyzer.not_sequenced"));
        } else if (egg != null) {
            strand = egg.genomeOrDefault().getSequence();
            lines.add(kv("species", Component.translatable("entity.ingen_genes." + egg.species())));
            lines.add(kv("race", com.ingen.ingengenes.genetics.RaceMarkers.summary(
                    com.ingen.ingengenes.genetics.RaceMarkers.read(strand))));
            lines.add(kv("sex", Component.translatable(stack.is(GeneLabRegistries.CLONED_EGG.get())
                    ? "gui.ingen_genes.genome_analyzer.sex_random" : "gui.ingen_genes.genome_analyzer.sex_incubator")));
            lines.add(kv("age", Component.translatable(egg.fromLab() ? "gui.ingen_genes.genome_analyzer.age_lab"
                    : "gui.ingen_genes.genome_analyzer.age_generation", egg.generation())));
            DinoMutation m = DinoMutation.byId(egg.mutation());
            if (m != DinoMutation.NONE) lines.add(kv("mutation", m.describe()));
            com.ingen.ingengenes.genetics.ExtraGenes.describe(egg.extras(), lines);
            lines.add(com.ingen.ingengenes.genetics.GeneticStress.describe(egg.stress(), false));
        } else if (frag != null) {
            GeneAnimal src = frag.source();
            lines.add(kv("species", src != null ? Component.translatable(src.nameKey()) : Component.literal(frag.animal())));
            lines.add(kv("gene", Component.translatable("gene.ingen_genes." + frag.gene()).append(" " + frag.letters())));
            lines.add(kv("age", Component.translatable("gui.ingen_genes.genome_analyzer.age_living")));
            lines.add(kv("integrity", Component.literal(frag.purity() + "%")));
        } else if (animal != null) {
            AnimalDonor donor = animal.donor();
            lines.add(kv("species", donor != null ? Component.translatable(donor.nameKey()) : Component.literal(animal.animal())));
            lines.add(kv("age", Component.translatable("gui.ingen_genes.genome_analyzer.age_living")));
            lines.add(kv("integrity", Component.literal(animal.purity() + "%")));
            strand = animal.genes();
        } else {
            lines.add(Component.translatable("gui.ingen_genes.genome_analyzer.no_data"));
        }
        if (!strand.isEmpty()) {
            String[] codes = LabSampling.numericCodes(strand);
            for (int g = 0; g < SampleData.GENES; g++) {
                int start = g * DnaGenome.LOCUS_LENGTH;
                String codon = strand.length() >= start + 3 ? strand.substring(start, start + 3) : "---";
                GeneLab.Effect e = GeneLab.effect(g, GeneLab.geneValue(codon));
                lines.add(Component.literal(codes[g] + " ").withStyle(ChatFormatting.AQUA)
                        .append(Component.translatable("gene.ingen_genes." + (100 + g * 10)).withStyle(ChatFormatting.GRAY))
                        .append(Component.literal(": ").withStyle(ChatFormatting.GRAY))
                        .append(Component.translatable(e.key(), signed(e.number())).withStyle(ChatFormatting.WHITE)));
            }
        }
    }

    private static Component kv(String key, Component value) {
        return Component.translatable("gui.ingen_genes.genome_analyzer." + key).withStyle(ChatFormatting.GRAY)
                .append(Component.literal(": ").withStyle(ChatFormatting.GRAY)).append(value.getStyle().getColor() == null
                        ? value.copy().withStyle(ChatFormatting.WHITE) : value);
    }

    @Override
    protected void renderExtraTooltips(GuiGraphics g, int mouseX, int mouseY) {
        for (Btn b : buttons()) {
            if (b.tip != null && isHovering(b.x, b.y, b.w, b.h, mouseX, mouseY)) {
                g.renderTooltip(font, b.tip, mouseX, mouseY);
                return;
            }
        }
        if (menu.kind == LabMachine.GENETIC_WORKBENCH) {
            int pos = letterAt(mouseX, mouseY);
            if (pos >= 0 && (flags() & GeneticWorkbenchBlockEntity.FLAG_SAMPLE) != 0) {
                int locus = pos / DnaGenome.LOCUS_LENGTH;
                int codon = (pos % DnaGenome.LOCUS_LENGTH) / 3;
                List<Component> tip = new ArrayList<>();
                tip.add(Component.translatable("gene.ingen_genes." + (100 + locus * 10)).withStyle(ChatFormatting.AQUA));
                tip.add(Component.translatable(!GeneLab.editable(pos) ? "gui.ingen_genes.genetic_workbench.locked"
                        : codon == 0 ? "gui.ingen_genes.genetic_workbench.value_codon"
                        : "gui.ingen_genes.genetic_workbench.filler").withStyle(ChatFormatting.GRAY));
                if (GeneLab.editable(pos)) tip.add(Component.translatable("gui.ingen_genes.genetic_workbench.click").withStyle(ChatFormatting.DARK_GRAY));
                g.renderComponentTooltip(font, tip, mouseX, mouseY);
            }
        }
    }

    /** Species name check used by the hybrid labels (kept for readability of the GUI code). */
    @SuppressWarnings("unused")
    private static boolean known(String species) {
        return DinoSpecies.exists(species);
    }
}
