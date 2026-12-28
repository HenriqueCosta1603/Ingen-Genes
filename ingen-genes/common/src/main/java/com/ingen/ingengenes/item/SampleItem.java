package com.ingen.ingengenes.item;

import com.ingen.ingengenes.client.gui.LabTooltipClient;
import com.ingen.ingengenes.lab.BodyPart;
import com.ingen.ingengenes.lab.FossilRegion;
import com.ingen.ingengenes.lab.LabSampling;
import com.ingen.ingengenes.lab.SampleData;
import com.ingen.ingengenes.lab.SourceType;
import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/**
 * Any item of the DNA chain. It shows its {@link SampleData} in the tooltip.
 * Raw items (fossil in rock, amber) record the region where they were picked up if nothing stamped them before.
 */
public class SampleItem extends Item {
    @Nullable
    private final SourceType source;
    private final boolean raw;
    /** 2.0.13: fixed body part of a catalogued part item (Fossil Skull, Fossil Claw...), null otherwise. */
    @Nullable
    private final BodyPart part;

    public SampleItem(Properties properties, @Nullable SourceType source, boolean raw) {
        this(properties, source, raw, null);
    }

    public SampleItem(Properties properties, @Nullable SourceType source, boolean raw, @Nullable BodyPart part) {
        super(properties);
        this.source = source;
        this.raw = raw;
        this.part = part;
    }

    @Nullable
    public BodyPart part() {
        return part;
    }

    /** 2.0.13: a cleaned fossil (bone, tooth, egg, part item...): needs cataloguing before extraction. */
    public boolean isFossil() {
        return source != null && !raw && !source.isAmber();
    }

    /** 2.0.13: true if {@code stack} is a cleaned fossil that was already catalogued. */
    public static boolean isCatalogued(ItemStack stack) {
        SampleData data = LabSampling.get(stack);
        return data != null && data.identified() && data.hasSpecies() && data.hasPart();
    }

    /**
     * 2.0.13: "Unidentified Bone" until catalogued, then "Tyrannosaurus Bone - Skull" (from the data component, so the
     * client shows it without any extra packet).
     */
    @Override
    public Component getName(ItemStack stack) {
        if (isFossil()) {
            SampleData data = LabSampling.get(stack);
            if (data != null && data.identified() && data.hasSpecies() && data.partEnum() != null) {
                BodyPart p = data.partEnum();
                return Component.translatable(p.bone && source != SourceType.FOOTPRINT
                                ? "item.ingen_genes.fossil.identified_bone" : "item.ingen_genes.fossil.identified",
                        Component.translatable("entity.ingen_genes." + data.species()), Component.translatable(p.translationKey()));
            }
            return Component.translatable(getDescriptionId() + ".unidentified");
        }
        return super.getName(stack);
    }

    @Nullable
    public SourceType source() {
        return source;
    }

    public boolean isRaw() {
        return raw;
    }

    /**
     * 2.0.22: tint of the liquid layer (layer 1) of the DNA vials: the stage's clean colour, turning yellow and then
     * murky brown as purity drops. Registered by each loader's client entry point.
     */
    public static int liquidColor(ItemStack stack, int tintIndex) {
        if (tintIndex != 1) return 0xFFFFFFFF;
        String id = BuiltInRegistries.ITEM.getKey(stack.getItem()).getPath();
        int pure = switch (id) {
            case "crude_dna" -> 0xD8B070;
            case "purified_dna" -> 0x84DCFD;
            default -> 0x63F29A;
        };
        SampleData data = LabSampling.get(stack);
        if (data == null) return 0xFF000000 | pure;
        return com.ingen.ingengenes.lab.DnaPurity.liquidColor(pure, data.purityValue());
    }

    @Override
    public void inventoryTick(ItemStack stack, Level level, Entity entity, int slot, boolean selected) {
        if (raw && !level.isClientSide() && level.getGameTime() % 20 == 0) {
            LabSampling.stampIfRaw(stack, level, entity.blockPosition(), level.getRandom());
        }
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        String id = BuiltInRegistries.ITEM.getKey(this).getPath();
        lines.add(Component.translatable("tooltip.ingen_genes." + id).withStyle(ChatFormatting.GRAY));

        SampleData data = LabSampling.get(stack);
        if (data == null) {
            lines.add(Component.translatable(raw ? "tooltip.ingen_genes.sample.unstamped" : "tooltip.ingen_genes.sample.no_data")
                    .withStyle(ChatFormatting.DARK_GRAY, ChatFormatting.ITALIC));
            return;
        }
        // 2.0.13: raw and uncatalogued fossils hide their species and part (already decided, not yet known)
        boolean hidden = raw || (isFossil() && !data.identified());
        appendData(data, lines, hidden);
    }

    public static void appendData(SampleData data, List<Component> lines) {
        appendData(data, lines, false);
    }

    public static void appendData(SampleData data, List<Component> lines, boolean hidden) {
        FossilRegion region = data.regionEnum();
        Component species = data.hasSpecies() && !hidden
                ? Component.translatable("entity.ingen_genes." + data.species()).withStyle(ChatFormatting.WHITE)
                : Component.translatable("tooltip.ingen_genes.sample.species_unknown").withStyle(ChatFormatting.DARK_GRAY);
        lines.add(label("species", species));
        if (!hidden && data.partEnum() != null) {
            lines.add(label("part", Component.translatable(data.partEnum().translationKey()).withStyle(ChatFormatting.WHITE)));
            // 2.0.13: "Origin: Tyrannosaurus / Skull"
            lines.add(label("origin", origin(data.ownOrigin()).withStyle(ChatFormatting.GOLD)));
        } else if (!hidden && data.hasSpecies()) {
            // 2.0.13: DNA made before 2.0.13 has no part; a machine gives it a stable one the next time it runs
            lines.add(label("part", Component.translatable("part.ingen_genes.unknown").withStyle(ChatFormatting.DARK_GRAY)));
        } else if (hidden && data.sourceEnum() != SourceType.AMBER_EMPTY) {
            lines.add(label("part", Component.translatable("part.ingen_genes.unknown").withStyle(ChatFormatting.DARK_GRAY)));
        }
        lines.add(label("region", Component.translatable(region.translationKey())
                .append(" (").append(Component.translatable(region.formationKey())).append(")").withStyle(ChatFormatting.WHITE)));
        lines.add(label("age", Component.translatable("tooltip.ingen_genes.sample.age_value", data.ageMa()).withStyle(ChatFormatting.WHITE)));
        lines.add(label("source", Component.translatable(data.sourceEnum().translationKey()).withStyle(ChatFormatting.WHITE)));
        lines.add(label("quality", Component.literal(data.quality() + "%").withStyle(color(data.quality()))));
        lines.add(label("integrity", Component.literal(data.integrity() + "%").withStyle(color(data.integrity()))));
        // 2.0.22: purity bar (how much of the vial is really dinosaur DNA)
        if (data.sourceEnum() != SourceType.AMBER_EMPTY) {
            lines.add(label("purity", com.ingen.ingengenes.lab.DnaPurity.bar(data.purityValue())));
        }

        if (data.isSequenced()) {
            String seq = data.sequence();
            lines.add(label("readable", Component.literal(LabSampling.completeness(seq) + "%")
                    .withStyle(color(LabSampling.completeness(seq)))));
            lines.add(label("codes", Component.literal(String.join(" ", LabSampling.numericCodes(seq))).withStyle(ChatFormatting.AQUA)));
            // 2.0.25: race read from the 3 markers of gene 130, and the region whose signature M3 carries
            com.ingen.ingengenes.genetics.RaceMarkers.Reading race = com.ingen.ingengenes.genetics.RaceMarkers.read(seq);
            MutableComponent raceLine = com.ingen.ingengenes.genetics.RaceMarkers.summary(race);
            if (race.signature() != null) {
                raceLine.append(Component.literal(" \u00b7 ").withStyle(ChatFormatting.DARK_GRAY))
                        .append(Component.translatable("tooltip.ingen_genes.race_markers.signature",
                                Component.translatable(race.signature().translationKey())).withStyle(ChatFormatting.GRAY));
            }
            lines.add(label("race_markers", raceLine));
            // 2.0.13: every gene with the species and part it came from ("Size 100047 - Tyrannosaurus - Skull")
            String[] codes = LabSampling.numericCodes(seq);
            String[] origins = data.originArray();
            for (int g = 0; g < SampleData.GENES; g++) {
                lines.add(Component.literal("  ").append(Component.translatable("gene.ingen_genes." + (100 + g * 10)))
                        .append(" " + codes[g] + " - ").withStyle(ChatFormatting.DARK_AQUA)
                        .append(origin(origins[g]).withStyle(ChatFormatting.GRAY)));
            }
            com.ingen.ingengenes.genetics.ExtraGenes.describe(data.extras(), lines); // 2.0.75
            // 2.0.21: lab mutation with its severity, and the genetic stress an egg made from this DNA would have
            com.ingen.ingengenes.genetics.DinoMutation labMut = com.ingen.ingengenes.genetics.DinoMutation.byId(data.mutation());
            if (labMut != com.ingen.ingengenes.genetics.DinoMutation.NONE) {
                lines.add(label("mutation", labMut.describe()));
            }
            if (data.hasSpecies()) {
                int stress = com.ingen.ingengenes.genetics.GeneticStress.ofSample(data,
                        com.ingen.ingengenes.genetics.GeneticStress.gaps(data));
                lines.add(com.ingen.ingengenes.genetics.GeneticStress.describe(stress, true));
            }
            // 2.0.12: gaps filled by the Gene Splicer
            if (!data.donors().isEmpty()) {
                MutableComponent donors = Component.empty();
                String[] ids = data.donors().split(",");
                for (int i = 0; i < ids.length; i++) {
                    if (i > 0) donors.append(", ");
                    donors.append(Component.translatable("entity." + ids[i].replace(':', '.')));
                }
                lines.add(label("donors", donors.withStyle(ChatFormatting.WHITE)));
                lines.add(label("foreign", Component.literal(String.valueOf(data.foreign()))
                        .withStyle(data.foreign() == 0 ? ChatFormatting.GREEN : ChatFormatting.YELLOW)));
            }
            if (LabTooltipClient.shiftDown()) {
                for (int locus = 0; locus < 6; locus++) {
                    lines.add(strand(seq, locus));
                }
            } else {
                // 2.0.22: partial sequence (first two genes) so the strand is visible without Shift
                lines.add(Component.translatable("tooltip.ingen_genes.sample.partial").withStyle(ChatFormatting.GRAY));
                lines.add(strand(seq, 0));
                lines.add(strand(seq, 1).copy().append(Component.literal("...").withStyle(ChatFormatting.DARK_GRAY)));
                lines.add(Component.translatable("tooltip.ingen_genes.sample.hold_shift").withStyle(ChatFormatting.DARK_GRAY));
            }
        }
    }

    /**
     * 2.0.13: "Tyrannosaurus - Skull" for a fossil origin, the animal's name for a living donor
     * ("minecraft:chicken"), "Tyrannosaurus - unidentified" when a 2.0.12 sample has no part.
     */
    public static MutableComponent origin(String origin) {
        if (origin.indexOf(':') >= 0) {
            return Component.translatable("entity." + origin.replace(':', '.'));
        }
        String species = SampleData.originSpecies(origin);
        BodyPart part = BodyPart.byId(SampleData.originPart(origin));
        MutableComponent out = species.isEmpty() ? Component.literal("?")
                : Component.translatable("entity.ingen_genes." + species);
        return out.append(" - ").append(Component.translatable(part != null ? part.translationKey() : "part.ingen_genes.unknown"));
    }

    private static Component label(String key, Component value) {
        return Component.translatable("tooltip.ingen_genes.sample." + key).withStyle(ChatFormatting.GRAY).append(" ").append(value);
    }

    private static ChatFormatting color(int percent) {
        return percent >= 70 ? ChatFormatting.GREEN : percent >= 40 ? ChatFormatting.YELLOW : ChatFormatting.RED;
    }

    /** One locus (12 letters) with coloured bases, e.g. "100 ATG GCT C-A TTA". */
    private static MutableComponent strand(String seq, int locus) {
        MutableComponent line = Component.literal((100 + locus * 10) + " ").withStyle(ChatFormatting.DARK_AQUA);
        int start = locus * 12;
        for (int i = 0; i < 12 && start + i < seq.length(); i++) {
            char c = seq.charAt(start + i);
            ChatFormatting f = switch (c) {
                case 'A' -> ChatFormatting.GREEN;
                case 'C' -> ChatFormatting.BLUE;
                case 'G' -> ChatFormatting.GOLD;
                case 'T' -> ChatFormatting.RED;
                default -> ChatFormatting.DARK_GRAY;
            };
            line.append(Component.literal(String.valueOf(c)).withStyle(f));
            if (i % 3 == 2) line.append(" ");
        }
        return line;
    }
}
