package com.ingen.ingengenes.genetics;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.util.RandomSource;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;
import java.util.Set;
import java.util.StringJoiner;

/**
 * 2.0.75: the set of {@link ExtraGene}s of one sample, egg or dinosaur. It is stored as their numbers, "201,306", in the order of the numbers.
 * Three fit without trouble; each one more costs a lot of stress, and with six there is no room left.
 */
public final class ExtraGenes {
    public static final int SAFE = 3;
    public static final int MOST = 6;
    /** Stress of every gene over {@link #SAFE}, in the lab and in a bred egg. */
    public static final int CROWDED = 14;

    private ExtraGenes() {}

    public static EnumSet<ExtraGene> parse(@Nullable String text) {
        EnumSet<ExtraGene> out = EnumSet.noneOf(ExtraGene.class);
        if (text == null || text.isEmpty()) return out;
        for (String part : text.split(",")) {
            try {
                ExtraGene g = ExtraGene.byCode(Integer.parseInt(part.trim()));
                if (g != null) out.add(g);
            } catch (NumberFormatException ignored) {
                // a gene this version does not know
            }
        }
        return out;
    }

    public static String encode(Set<ExtraGene> genes) {
        StringJoiner out = new StringJoiner(",");
        for (ExtraGene g : EnumSet.copyOf(genes.isEmpty() ? EnumSet.noneOf(ExtraGene.class) : genes)) out.add(Integer.toString(g.code));
        return out.toString();
    }

    public static String with(String text, ExtraGene gene) {
        EnumSet<ExtraGene> set = parse(text);
        set.add(gene);
        return encode(set);
    }

    /** Why the Gene Splicer refuses, or null when the gene goes in. */
    @Nullable
    public static Component refusal(String text, ExtraGene gene, String species) {
        EnumSet<ExtraGene> now = parse(text);
        if (now.contains(gene)) return Component.translatable("gui.ingen_genes.gene_splicer.extra.has");
        for (ExtraGene g : now) if (g.clashes(gene)) return Component.translatable("gui.ingen_genes.gene_splicer.extra.clash", g.title());
        if (gene == ExtraGene.LEGLESS && !gene.fits(species)) return Component.translatable("gui.ingen_genes.gene_splicer.extra.needs_wings");
        if (!gene.fits(species)) return Component.translatable("gui.ingen_genes.gene_splicer.extra.too_big", (int) gene.maxMass);
        if (now.size() >= MOST) return Component.translatable("gui.ingen_genes.gene_splicer.extra.full", MOST);
        return null;
    }

    /** Stress of an egg made in the lab: what each donor costs, and the crowd. */
    public static int stress(Set<ExtraGene> genes) {
        int sum = crowding(genes);
        for (ExtraGene g : genes) sum += g.distance.stress;
        return sum;
    }

    /** A chick of living parents has got used to the genes themselves, not to too many of them. */
    public static int crowding(Set<ExtraGene> genes) {
        return Math.max(0, genes.size() - SAFE) * CROWDED;
    }

    /**
     * What a chick gets: a gene of both parents nearly always, a gene of one of them every second time. Two that cannot be together
     * never meet in it, and there is never more than {@link #MOST}.
     */
    public static EnumSet<ExtraGene> inherit(Set<ExtraGene> mother, Set<ExtraGene> father, RandomSource random) {
        EnumSet<ExtraGene> out = EnumSet.noneOf(ExtraGene.class);
        EnumSet<ExtraGene> all = EnumSet.noneOf(ExtraGene.class);
        all.addAll(mother);
        all.addAll(father);
        List<ExtraGene> order = new java.util.ArrayList<>(all);
        for (int i = order.size() - 1; i > 0; i--) java.util.Collections.swap(order, i, random.nextInt(i + 1)); // of two that clash, either may win
        for (ExtraGene g : order) {
            boolean both = mother.contains(g) && father.contains(g);
            if (out.size() >= MOST || random.nextFloat() >= (both ? 0.95F : 0.5F)) continue;
            if (out.stream().noneMatch(g::clashes)) out.add(g);
        }
        return out;
    }

    /** Two samples become one (Hybrid Composer): everything that goes together, the first one's genes first. */
    public static String merge(String first, String second) {
        EnumSet<ExtraGene> out = parse(first);
        for (ExtraGene g : parse(second)) if (out.size() < MOST && out.stream().noneMatch(g::clashes)) out.add(g);
        return encode(out);
    }

    /** Lines of a tooltip: a title with how many there are, then each gene. Nothing without genes. */
    public static void describe(String text, List<Component> lines) {
        EnumSet<ExtraGene> genes = parse(text);
        if (genes.isEmpty()) return;
        lines.add(Component.translatable("tooltip.ingen_genes.extra_genes", genes.size(), SAFE).withStyle(genes.size() > SAFE ? ChatFormatting.RED : ChatFormatting.GRAY));
        for (ExtraGene g : genes) lines.add(Component.literal("  ").append(g.line()));
        if (genes.size() > SAFE) lines.add(Component.translatable("tooltip.ingen_genes.extra_genes.too_many", crowding(genes)).withStyle(ChatFormatting.RED));
    }
}
