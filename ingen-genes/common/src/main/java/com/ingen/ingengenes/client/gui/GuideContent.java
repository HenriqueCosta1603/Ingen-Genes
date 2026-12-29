package com.ingen.ingengenes.client.gui;

import com.ingen.ingengenes.genetics.ExtraGene;
import com.ingen.ingengenes.lab.CatalogData;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Page list of one field guide. 2.0.71: built for the catalogue of the book being read, so a species only has pages
 * after a fossil of it was catalogued with that book. All text lives in the lang files (guide.ingen_genes.*).
 */
public final class GuideContent {
    /** 2.0.13: CATALOG = fossil catalogue page of one species, PARTS = part -> genes table.
     *  2.0.71: PROGRESS = how many species this guide has catalogued.
     *  2.0.75: GENES = some of the extra genes of one group, "extra_group_<group>.<first>.<count>". */
    public enum Kind { COVER, CONTENTS, TEXT, SPECIES, CREDITS, CATALOG, PARTS, PROGRESS, GENES }

    /** @param id lang key stem; for SPECIES pages it is also the species id (texture + entity name). */
    public record Page(Kind kind, String id) {
        public String titleKey() {
            if (kind == Kind.GENES) return "guide.ingen_genes." + id.substring(0, id.indexOf('.')) + ".title";
            return kind == Kind.SPECIES || kind == Kind.CATALOG ? "entity.ingen_genes." + id : "guide.ingen_genes." + id + ".title";
        }

        /** Title component as if this page were of {@code as} kind (catalogue pages reuse the species name). */
        public net.minecraft.network.chat.Component titleKeyFor(Kind as) {
            return net.minecraft.network.chat.Component.translatable(as == Kind.SPECIES ? "entity.ingen_genes." + id : titleKey());
        }

        public String bodyKey() {
            return kind == Kind.SPECIES ? "guide.ingen_genes.species." + id + ".desc"
                    : "guide.ingen_genes." + id + ".body";
        }

        public String infoKey() {
            return "guide.ingen_genes.species." + id + ".info";
        }
    }

    /** @param titleKey chapter name, @param page first page of the chapter (0-based) */
    public record Chapter(String titleKey, int page) {}

    public static final String[] SPECIES = java.util.stream.Stream.concat(java.util.stream.Stream.of(
            "velociraptor", "deinonychus", "gallimimus", "dilophosaurus", "tyrannosaurus", "spinosaurus",
            "triceratops", "brachiosaurus", "stegosaurus", "ankylosaurus", "pteranodon",
            // 2.0.11
            "carnotaurus", "parasaurolophus", "pachycephalosaurus", "compsognathus", "microraptor",
            // 2.0.19
            "allosaurus", "baryonyx", "oviraptor", "iguanodon", "diplodocus", "dimorphodon"),
            com.ingen.ingengenes.entity.NewDinos.all().stream().map(d -> d.id)).toArray(String[]::new);

    public final List<Page> pages = new ArrayList<>();
    public final List<Chapter> chapters = new ArrayList<>();

    public GuideContent(CatalogData catalog) {
        pages.add(new Page(Kind.COVER, "cover"));
        pages.add(new Page(Kind.CONTENTS, "contents"));

        chapter("guide.ingen_genes.chapter.genome", new Page(Kind.TEXT, "genome"), new Page(Kind.TEXT, "loci"));
        chapter("guide.ingen_genes.chapter.field", new Page(Kind.TEXT, "ores"), new Page(Kind.TEXT, "extractor"));
        chapter("guide.ingen_genes.chapter.lab",
                new Page(Kind.TEXT, "lab_overview"), new Page(Kind.TEXT, "lab_regions"),
                new Page(Kind.TEXT, "lab_fossils"), new Page(Kind.TEXT, "lab_amber"),
                new Page(Kind.TEXT, "lab_cleaning"), new Page(Kind.TEXT, "lab_grinding"),
                new Page(Kind.TEXT, "lab_extraction"), new Page(Kind.TEXT, "lab_sequencing"),
                new Page(Kind.TEXT, "lab_integrity"), new Page(Kind.TEXT, "lab_storage"));
        // 2.0.12: living animals fill the gaps of old DNA
        chapter("guide.ingen_genes.chapter.animals", new Page(Kind.TEXT, "animals_collect"), new Page(Kind.TEXT, "animals_splice"),
                new Page(Kind.TEXT, "animals_table"));
        // 2.0.19: living gene-donor animals, completing and purifying genes
        chapter("guide.ingen_genes.chapter.gene_animals", new Page(Kind.TEXT, "gene_animals"), new Page(Kind.TEXT, "gene_animals_more"), new Page(Kind.TEXT, "gene_animals_where"),
                new Page(Kind.TEXT, "gene_animals_savanna"), new Page(Kind.TEXT, "gene_animals_grazers"), // 2.0.74
                new Page(Kind.TEXT, "gene_animals_hunters"), new Page(Kind.TEXT, "gene_animals_snakes"), new Page(Kind.TEXT, "gene_animals_scales"),
                new Page(Kind.TEXT, "gene_animals_woods"), new Page(Kind.TEXT, "gene_animals_wet"), new Page(Kind.TEXT, "gene_animals_bears"), // 2.0.77
                new Page(Kind.TEXT, "gene_animals_birds"), new Page(Kind.TEXT, "gene_animals_songs"), new Page(Kind.TEXT, "gene_animals_small"), new Page(Kind.TEXT, "gene_animals_jungle"),
                new Page(Kind.TEXT, "gene_animals_sea_where"), new Page(Kind.TEXT, "gene_animals_shore"), new Page(Kind.TEXT, "gene_animals_deep"), new Page(Kind.TEXT, "gene_animals_fish"), new Page(Kind.TEXT, "gene_animals_drift"), new Page(Kind.TEXT, "uv_lamp"), // 2.0.78
                new Page(Kind.TEXT, "gene_complete"), new Page(Kind.TEXT, "gene_purify"));
        // 2.0.75: genes of other animals
        List<Page> extra = new ArrayList<>(List.of(new Page(Kind.TEXT, "extra_what"), new Page(Kind.TEXT, "extra_how"), new Page(Kind.TEXT, "extra_limits")));
        for (var group : com.ingen.ingengenes.genetics.ExtraGene.Group.values()) {
            addGenes(group, extra);
        }
        chapter("guide.ingen_genes.chapter.extra_genes", extra.toArray(Page[]::new));
        // 2.0.20: genetic engineering machines
        chapter("guide.ingen_genes.chapter.genetic_machines", new Page(Kind.TEXT, "gm_chain"), new Page(Kind.TEXT, "gm_synthesizer"),
                new Page(Kind.TEXT, "gm_workbench"), new Page(Kind.TEXT, "gm_workbench2"), new Page(Kind.TEXT, "gm_analyzer"),
                new Page(Kind.TEXT, "gm_race"), new Page(Kind.TEXT, "gm_hybrid"), new Page(Kind.TEXT, "gm_mutation"),
                new Page(Kind.TEXT, "gm_cloning"), new Page(Kind.TEXT, "gm_bank"));
        // 2.0.12: embryo calcifier and incubators
        chapter("guide.ingen_genes.chapter.incubation", new Page(Kind.TEXT, "calcifier"), new Page(Kind.TEXT, "incubators"),
                new Page(Kind.TEXT, "temperature"));
        // 2.0.25: race markers M1 / M2 / M3 of gene 130
        chapter("guide.ingen_genes.chapter.variants", new Page(Kind.TEXT, "variants"), new Page(Kind.TEXT, "race_markers"),
                new Page(Kind.TEXT, "race_regions"), new Page(Kind.TEXT, "race_heredity"), new Page(Kind.TEXT, "dimorphism"),
                new Page(Kind.TEXT, "growth"), new Page(Kind.TEXT, "behaviour"),
                new Page(Kind.TEXT, "scale"), new Page(Kind.TEXT, "scale2"));
        // 2.0.12: breeding, heredity, mutations, family records
        chapter("guide.ingen_genes.chapter.breeding", new Page(Kind.TEXT, "breeding"), new Page(Kind.TEXT, "heredity"),
                new Page(Kind.TEXT, "mutations"), new Page(Kind.TEXT, "lineage"));
        // 2.0.21: mutation severity and genetic stress
        chapter("guide.ingen_genes.chapter.stress", new Page(Kind.TEXT, "stress_severity"), new Page(Kind.TEXT, "stress_aberrations"),
                new Page(Kind.TEXT, "stress_sources"), new Page(Kind.TEXT, "stress_hatch"));
        // 2.0.22: DNA purity
        chapter("guide.ingen_genes.chapter.purity", new Page(Kind.TEXT, "purity_what"), new Page(Kind.TEXT, "purity_sources"),
                new Page(Kind.TEXT, "purity_lab"), new Page(Kind.TEXT, "purity_effects"));
        // 2.0.23: behaviour and toys
        chapter("guide.ingen_genes.chapter.behaviour", new Page(Kind.TEXT, "behaviour_needs"), new Page(Kind.TEXT, "behaviour_day"),
                new Page(Kind.TEXT, "behaviour_social"), new Page(Kind.TEXT, "behaviour_hunt"),
                new Page(Kind.TEXT, "behaviour_rank"), new Page(Kind.TEXT, "behaviour_rotten"), new Page(Kind.TEXT, "behaviour_defend"),
                new Page(Kind.TEXT, "behaviour_fly"), new Page(Kind.TEXT, "behaviour_toys"),
                new Page(Kind.TEXT, "behaviour_tablet"));
        // 2.0.13: fossil catalogue (one page per species catalogued on the Cataloguing Table)
        chapters.add(new Chapter("guide.ingen_genes.chapter.catalog", pages.size()));
        pages.add(new Page(Kind.TEXT, "catalog_intro"));
        pages.add(new Page(Kind.TEXT, "catalog_origin"));
        pages.add(new Page(Kind.PARTS, "catalog_parts"));
        List<String> known = Arrays.stream(SPECIES).filter(catalog::knows).toList();
        for (String species : known) {
            pages.add(new Page(Kind.CATALOG, species));
        }

        chapters.add(new Chapter("guide.ingen_genes.chapter.species", pages.size()));
        pages.add(new Page(Kind.PROGRESS, "species_progress"));
        for (String species : known) {
            pages.add(new Page(Kind.SPECIES, species));
        }
        pages.add(new Page(Kind.CREDITS, "credits"));
        if (pages.size() % 2 != 0) {
            pages.add(new Page(Kind.CREDITS, "blank"));
        }
    }

    /** Height of the gene list on a page. */
    private static final int GENES_H = 126;
    /** Width of the gene texts. */
    private static final int GENES_W = 114;

    private static List<ExtraGene> genes(ExtraGene.Group group) {
        return Arrays.stream(ExtraGene.values()).filter(g -> g.group() == group).toList();
    }

    /** 2.0.81: as many genes on a page as fit; it was always four and the long texts ran over each other. */
    private static void addGenes(ExtraGene.Group group, List<Page> to) {
        Font font = Minecraft.getInstance().font;
        List<ExtraGene> all = genes(group);
        for (int from = 0; from < all.size(); ) {
            int height = 0, count = 0;
            while (from + count < all.size() && (count == 0 || height + geneHeight(font, all.get(from + count)) <= GENES_H)) {
                height += geneHeight(font, all.get(from + count++));
            }
            to.add(new Page(Kind.GENES, "extra_group_" + group.ordinal() + "." + from + "." + count));
            from += count;
        }
    }

    /** The genes on a page of kind GENES. */
    public static List<ExtraGene> genesOn(Page page) {
        String[] at = page.id().substring("extra_group_".length()).split("\\.");
        return genes(ExtraGene.Group.values()[Integer.parseInt(at[0])]).stream().skip(Integer.parseInt(at[1])).limit(Integer.parseInt(at[2])).toList();
    }

    private static Component geneText(ExtraGene gene) {
        return Component.translatable("guide.ingen_genes.extra_gene.line", Component.translatable(gene.donorKey()), gene.description());
    }

    static float geneScale(ExtraGene gene) {
        return TextFit.dense(gene.description()) ? TextFit.crisp(0.7F) : 0.62F;
    }

    static List<FormattedCharSequence> geneLines(Font font, ExtraGene gene) {
        return TextFit.split(font, geneText(gene), Math.round(GENES_W / geneScale(gene)));
    }

    /** Title, text and the space below. */
    static int geneHeight(Font font, ExtraGene gene) {
        return 11 + Math.round(geneLines(font, gene).size() * 10.3F * geneScale(gene));
    }

    private void chapter(String titleKey, Page... pages) {
        chapters.add(new Chapter(titleKey, this.pages.size()));
        for (Page p : pages) {
            this.pages.add(p);
        }
    }

    /** Species with pages in this guide. */
    public int knownSpecies() {
        return (int) pages.stream().filter(p -> p.kind() == Kind.SPECIES).count();
    }

    public int spreadCount() {
        return pages.size() / 2;
    }
}
