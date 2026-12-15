package com.ingen.ingengenes.registry;

import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ItemLike;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

/**
 * Single catalog of everything that belongs in the "InGen Genes" creative tab, grouped by category.
 * The tab renders the categories in declaration order. When the mod outgrows one page (45 slots),
 * the same categories can drive extra tabs or a client-side category sidebar without touching registrations.
 */
public final class InGenCatalog {
    public enum Category {
        MACHINES("machines"),
        ORES("ores"),
        FOSSILS("fossils"),
        GENETICS("genetics"),
        STORAGE("storage"),
        DINOSAURS("dinosaurs");

        public final String id;

        Category(String id) {
            this.id = id;
        }
    }

    private static final Map<Category, List<Supplier<? extends ItemLike>>> ENTRIES = new EnumMap<>(Category.class);
    /** 2.0.12: ready-made stacks with data components (e.g. one fertile egg per species), shown after the items. */
    private static final Map<Category, List<Supplier<ItemStack>>> STACKS = new EnumMap<>(Category.class);

    static {
        for (Category c : Category.values()) {
            ENTRIES.put(c, new ArrayList<>());
            STACKS.put(c, new ArrayList<>());
        }
    }

    public static void addStack(Category category, Supplier<ItemStack> stack) {
        STACKS.get(category).add(stack);
    }

    private static void fillCategory(CreativeModeTab.Output output, Category category) {
        for (Supplier<? extends ItemLike> entry : ENTRIES.get(category)) {
            output.accept(entry.get());
        }
        for (Supplier<ItemStack> stack : STACKS.get(category)) {
            output.accept(stack.get());
        }
    }

    private InGenCatalog() {}

    public static void add(Category category, Supplier<? extends ItemLike> item) {
        ENTRIES.get(category).add(item);
    }

    public static List<Supplier<? extends ItemLike>> get(Category category) {
        return ENTRIES.get(category);
    }

    /** Fills a category sub-tab with the given categories only (2.0.10). */
    public static void fill(CreativeModeTab.Output output, Category... categories) {
        for (Category category : categories) {
            fillCategory(output, category);
        }
    }

    /** Fills the creative tab, category by category. */
    public static void fill(CreativeModeTab.Output output) {
        for (Category category : Category.values()) {
            fillCategory(output, category);
        }
    }
}
