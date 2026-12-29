package com.ingen.ingengenes.genetics;

import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.lab.GeneAnimal;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.network.chat.Component;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/**
 * 2.0.75: genes that no dinosaur was born with. Each one belongs to a living animal (the gene is real, its effect is the game's), is taken from it with the
 * Donor Syringe and written into the DNA of a dinosaur by the Gene Splicer. They stand next to the 72 letters of {@link DnaGenome}, which they never change,
 * so eggs, samples and dinosaurs of older worlds stay as they are. What they do: {@code entity.gene.ExtraTraits}; rules of the lab: {@link ExtraGenes}.
 */
public enum ExtraGene {
    // 200: body
    LOOSE_QUILLS(208, "porcupine"),
    BONE_PLATES(201, "crocodile"),
    DOUBLE_MUSCLE(202, "minecraft:cow"),
    MINI(203, "minecraft:wolf"),
    BALL(204, "minecraft:armadillo", 2500),
    RAM(205, "minecraft:goat"),
    GIRAFFE_HEART(206, "giraffe"),
    THICK_HIDE(207, "rhinoceros"),
    KERATIN_SCALES(209, "pangolin"),
    LOOSE_SKIN(210, "honey_badger"),
    SHELL(212, "giant_tortoise"),
    // 300: skin and colour
    MELANISM(301, "minecraft:chicken"),
    ALBINISM(302, "minecraft:rabbit"),
    LEUCISM(303, "minecraft:axolotl"),
    PARROT_COLOURS(304, "minecraft:parrot"),
    CARDINAL_RED(305, "cardinal"),
    STRIPES(306, "minecraft:cat"),
    ROSETTES(307, "minecraft:ocelot"),
    WINTER_COAT(308, "minecraft:fox"),
    GLOW(309, "minecraft:glow_squid"),
    GREEN_GLOW(310, "crystal_jelly"),
    LIVING_CAMOUFLAGE(311, "minecraft:squid"),
    MOOD_COLOURS(312, "chameleon"),
    IRIDESCENCE(313, "hummingbird"),
    GLASS_BODY(314, "glass_frog"),
    // 400: senses
    ECHOLOCATION(401, "minecraft:bat"),
    OWL_HEARING(402, "owl"),
    DRAGON_NOSE(403, "komodo_dragon"),
    WATER_SENSE(404, "crocodile"),
    ULTRAVIOLET(405, "minecraft:bee"),
    WIDE_SIGHT(406, "minecraft:sheep"),
    HEAT_SIGHT(407, "rattlesnake"),
    INNER_COMPASS(408, "robin"),
    ELECTRIC_SENSE(409, "platypus"),
    EAGLE_EYE(410, "golden_eagle"),
    STAR_NOSE(411, "star_nosed_mole"),
    INFRASOUND(412, "elephant"),
    // 500: weapons
    WEB(501, "minecraft:spider"),
    TOXIC_FLESH(502, "minecraft:pufferfish"),
    BLEEDING_BITE(503, "komodo_dragon"),
    CROCODILE_BITE(504, "crocodile"),
    NUMBING_VENOM(505, "spitting_cobra"),
    VENOM_SPIT(506, "spitting_cobra"),
    BLOOD_VENOM(507, "rattlesnake"),
    POISON_SKIN(508, "dart_frog"),
    ELECTRIC_SHOCK(509, "electric_eel"),
    UNBEARABLE_SMELL(511, "skunk"),
    CLUB_STRIKE(512, "mantis_shrimp"),
    IRON_TEETH(513, "beaver"),
    SHARK_TEETH(514, "shark"),
    // 600: what the body can stand
    ANTIFREEZE(601, "minecraft:cod"),
    BEAR_FAT(602, "minecraft:polar_bear"),
    WATER_SAVING(603, "minecraft:camel"),
    MOUNTAIN_BLOOD(604, "minecraft:llama"),
    DIVING_BREATH(605, "minecraft:dolphin"),
    BAMBOO(606, "minecraft:panda"),
    BAT_IMMUNITY(607, "minecraft:bat"),
    HIBERNATION(608, "brown_bear"),
    VULTURE_STOMACH(609, "black_vulture"),
    STOLEN_SUN(611, "sea_slug"),
    HUMMINGBIRD_ENGINE(612, "hummingbird"),
    NO_AIR(613, "naked_mole_rat"),
    RNA_EDITING(614, "octopus"),
    // 700: movement
    WALL_CLIMBING(701, "gecko", 60),
    HORSE_SPRINT(702, "minecraft:horse"),
    FROG_LEAP(703, "minecraft:frog", 1500),
    CAT_FALL(704, "minecraft:cat"),
    OSTRICH_STAMINA(705, "ostrich"),
    CHEETAH_BURST(706, "cheetah"),
    KANGAROO_HOP(707, "kangaroo", 4000),
    GLIDING_SKIN(708, "glider"),
    WEBBED_FEET(709, "duck"),
    WATER_RUN(710, "basilisk"),
    TUNNELLER(711, "star_nosed_mole", 1500),
    BELLY_SLIDE(712, "penguin"),
    // 800: mind
    DOG_TAMENESS(801, "minecraft:wolf"),
    MIMICRY(802, "minecraft:parrot"),
    BEE_DANCE(803, "minecraft:bee"),
    HALF_SLEEP(804, "minecraft:dolphin"),
    HERD_INSTINCT(805, "minecraft:sheep"),
    CROW_WIT(806, "crow"),
    PAIR_BOND(807, "prairie_vole"),
    SENTINEL(808, "meerkat"),
    ELEPHANT_MEMORY(809, "elephant"),
    SLEEPLESS(810, "cavefish"),
    FEARLESS(811, "honey_badger"),
    // 900: growth and breeding
    AXOLOTL_HEALING(901, "minecraft:axolotl"),
    FAST_GROWTH(902, "minecraft:salmon"),
    YEAR_ROUND_EGGS(903, "minecraft:chicken"),
    TWINS(904, "minecraft:sheep"),
    VIRGIN_BIRTH(905, "komodo_dragon"),
    DROP_TAIL(906, "gecko"),
    SEX_CHANGE(907, "minecraft:tropical_fish"),
    LONG_LIFE(908, "giant_tortoise"),
    LONG_HEALTH(909, "naked_mole_rat"),
    ANTI_TUMOUR(910, "elephant"),
    STARTS_OVER(911, "immortal_jelly"),
    HEART_REGROWTH(912, "zebrafish"),
    NAKED_NECK(913, "minecraft:chicken"),
    FEATHER_CREST(914, "pigeon"),
    LEGLESS(915, "python");

    /** How far the donor stands from a dinosaur: the further, the more its gene upsets the egg. */
    public enum Distance {
        NEAR(3), MIDDLE(6), FAR(10);

        /** Genetic stress of one such gene written in the lab. */
        public final int stress;

        Distance(int stress) {
            this.stress = stress;
        }
    }

    public enum Group {
        BODY(ChatFormatting.GOLD), COLOUR(ChatFormatting.LIGHT_PURPLE), SENSES(ChatFormatting.AQUA), WEAPONS(ChatFormatting.RED), METABOLISM(ChatFormatting.BLUE),
        MOVEMENT(ChatFormatting.YELLOW), MIND(ChatFormatting.GREEN), GROWTH(ChatFormatting.DARK_AQUA);

        public final ChatFormatting colour;

        Group(ChatFormatting colour) {
            this.colour = colour;
        }
    }

    /** Gene number, 201 to 999. What is written on the vial is {@link #label}: the number and the version of the gene. */
    public final int code;
    /** Entity id of the animal it is taken from, "minecraft:cow" or "ingen_genes:gecko". */
    public final String donor;
    /** Heaviest species (kg) whose body can use it. */
    public final double maxMass;
    public final Distance distance;

    ExtraGene(int code, String donor) {
        this(code, donor, Double.MAX_VALUE);
    }

    ExtraGene(int code, String donor, double maxMass) {
        this.code = code;
        this.donor = donor.indexOf(':') < 0 ? "ingen_genes:" + donor : donor;
        this.maxMass = maxMass;
        this.distance = distanceOf(donor);
    }

    private static Distance distanceOf(String donor) {
        return switch (donor) {
            case "minecraft:chicken", "minecraft:parrot", "ostrich", "owl", "crocodile", "komodo_dragon", "giant_tortoise", "gecko", "chameleon", "spitting_cobra", "rattlesnake" -> Distance.NEAR;
            case "minecraft:bee", "minecraft:spider", "minecraft:squid", "minecraft:glow_squid", "minecraft:pufferfish", "minecraft:cod", "minecraft:salmon", "minecraft:tropical_fish",
                    "python", "octopus", "shark", "electric_eel", "zebrafish", "cavefish", "mantis_shrimp", "sea_slug", "crystal_jelly", "immortal_jelly" -> Distance.FAR; // close kin, but what is copied is a broken switch (ZRS): the hardest blow to an embryo
            default -> Distance.MIDDLE;
        };
    }

    public Group group() {
        return Group.values()[code / 100 - 2];
    }

    /** "306001". */
    public String label() {
        return code + "001";
    }

    public String key() {
        return "extra_gene.ingen_genes." + code;
    }

    public MutableComponent title() {
        return Component.translatable(key());
    }

    public MutableComponent description() {
        return Component.translatable(key() + ".desc");
    }

    /** "306001 Tabby Stripes" in the colour of its group. */
    public MutableComponent line() {
        return Component.literal(label() + " ").append(title()).withStyle(group().colour);
    }

    public String donorKey() {
        return "entity." + donor.replace(':', '.');
    }

    public boolean fits(String species) {
        if (this == LEGLESS && DinoSpecies.get(species).clade() == DinoSpecies.Clade.PTEROSAUR) return false; // its wings are its arms
        return DinoSpecies.get(species).massKg() <= maxMass;
    }

    /** The two cannot be in one body: they pull the same thing in opposite ways. */
    public boolean clashes(ExtraGene other) {
        return clash(this, other) || clash(other, this);
    }

    private static boolean clash(ExtraGene a, ExtraGene b) {
        return switch (a) {
            case DOUBLE_MUSCLE -> b == MINI;
            case CARDINAL_RED -> b == MELANISM || b == ALBINISM || b == LEUCISM || b == PARROT_COLOURS;
            case BELLY_SLIDE -> b == MELANISM || b == ALBINISM || b == LEUCISM || b == PARROT_COLOURS || b == CARDINAL_RED || b == POISON_SKIN || b == GLASS_BODY || b == STRIPES || b == ROSETTES; // the coat of a penguin
            case ELECTRIC_SHOCK -> b == MELANISM || b == ALBINISM || b == LEUCISM || b == PARROT_COLOURS || b == CARDINAL_RED || b == POISON_SKIN || b == GLASS_BODY || b == BELLY_SLIDE || b == RNA_EDITING || b == STRIPES || b == ROSETTES; // the skin of an electric eel
            case STOLEN_SUN -> b == MELANISM || b == ALBINISM || b == LEUCISM || b == PARROT_COLOURS || b == CARDINAL_RED || b == POISON_SKIN || b == GLASS_BODY || b == BELLY_SLIDE || b == ELECTRIC_SHOCK || b == HEART_REGROWTH || b == SLEEPLESS || b == CLUB_STRIKE || b == RNA_EDITING || b == LIVING_CAMOUFLAGE || b == MOOD_COLOURS || b == STRIPES || b == ROSETTES; // green skin, or no light
            case CLUB_STRIKE -> b == MELANISM || b == ALBINISM || b == LEUCISM || b == PARROT_COLOURS || b == CARDINAL_RED || b == POISON_SKIN || b == GLASS_BODY || b == BELLY_SLIDE || b == ELECTRIC_SHOCK || b == HEART_REGROWTH || b == SLEEPLESS || b == RNA_EDITING || b == LIVING_CAMOUFLAGE || b == MOOD_COLOURS || b == STRIPES || b == ROSETTES; // the colours of a peacock mantis shrimp
            case SLEEPLESS -> b == HALF_SLEEP || b == HIBERNATION || b == MELANISM || b == ALBINISM || b == LEUCISM || b == PARROT_COLOURS || b == CARDINAL_RED || b == POISON_SKIN || b == GLASS_BODY || b == BELLY_SLIDE || b == ELECTRIC_SHOCK || b == HEART_REGROWTH || b == RNA_EDITING || b == LIVING_CAMOUFLAGE || b == MOOD_COLOURS || b == STRIPES || b == ROSETTES; // no sleep to share out, and the bare skin of a cavefish
            case HEART_REGROWTH -> b == MELANISM || b == ALBINISM || b == LEUCISM || b == PARROT_COLOURS || b == CARDINAL_RED || b == POISON_SKIN || b == GLASS_BODY || b == BELLY_SLIDE || b == ELECTRIC_SHOCK || b == RNA_EDITING || b == LIVING_CAMOUFLAGE || b == MOOD_COLOURS || b == STRIPES || b == ROSETTES; // the stripes of a zebrafish
            case RNA_EDITING -> b == MELANISM || b == ALBINISM || b == LEUCISM || b == PARROT_COLOURS || b == CARDINAL_RED || b == POISON_SKIN || b == GLASS_BODY || b == BELLY_SLIDE || b == LIVING_CAMOUFLAGE || b == MOOD_COLOURS || b == STRIPES || b == ROSETTES; // the skin of an octopus
            case GLASS_BODY -> b == MELANISM || b == ALBINISM || b == LEUCISM || b == PARROT_COLOURS || b == CARDINAL_RED || b == POISON_SKIN || b == WINTER_COAT || b == LIVING_CAMOUFLAGE || b == MOOD_COLOURS || b == STRIPES || b == ROSETTES; // no colour to put on glass
            case POISON_SKIN -> b == MELANISM || b == ALBINISM || b == LEUCISM || b == PARROT_COLOURS || b == CARDINAL_RED || b == LIVING_CAMOUFLAGE || b == MOOD_COLOURS || b == STRIPES || b == ROSETTES; // it lives by being seen
            case MELANISM -> b == ALBINISM || b == LEUCISM || b == PARROT_COLOURS;
            case ALBINISM -> b == LEUCISM || b == PARROT_COLOURS || b == STRIPES || b == ROSETTES; // no pigment, no pattern
            case LEUCISM -> b == PARROT_COLOURS || b == STRIPES || b == ROSETTES;
            case STRIPES -> b == ROSETTES;
            case LIVING_CAMOUFLAGE -> b == MOOD_COLOURS || b == GLOW;
            case SHARK_TEETH -> b == IRON_TEETH || b == ELECTRIC_SENSE; // one set of teeth, and none in a bill
            case ELECTRIC_SENSE -> b == STAR_NOSE; // one snout
            case BALL -> b == SHELL;
            case STARTS_OVER -> b == BALL || b == SHELL || b == STOLEN_SUN || b == LOOSE_QUILLS; // one thing on its back
            case BEAR_FAT -> b == NAKED_NECK;
            case HORSE_SPRINT -> b == CHEETAH_BURST;
            case FROG_LEAP -> b == KANGAROO_HOP;
            case LEGLESS -> b == FROG_LEAP || b == KANGAROO_HOP || b == HORSE_SPRINT || b == CHEETAH_BURST || b == WALL_CLIMBING || b == GLIDING_SKIN || b == WEBBED_FEET || b == WATER_RUN;
            case DOG_TAMENESS -> b == ELEPHANT_MEMORY || b == FEARLESS;
            case SEX_CHANGE -> b == VIRGIN_BIRTH;
            default -> false;
        };
    }

    /** The 12 letters read out of the donor: always the same ones for the same gene. */
    public String letters() {
        Random rng = new Random(code * 7919L + 5L);
        StringBuilder sb = new StringBuilder(DnaGenome.LOCUS_LENGTH);
        for (int i = 0; i < DnaGenome.LOCUS_LENGTH; i++) sb.append("ACGT".charAt(rng.nextInt(4)));
        return sb.toString();
    }

    @Nullable
    public static ExtraGene byCode(int code) {
        for (ExtraGene g : values()) if (g.code == code) return g;
        return null;
    }

    /** Everything this animal has to give, in the order of the numbers. */
    public static List<ExtraGene> of(String entityId) {
        List<ExtraGene> out = new ArrayList<>();
        for (ExtraGene g : values()) if (g.donor.equals(entityId)) out.add(g);
        return out;
    }

    public static List<ExtraGene> of(GeneAnimal animal) {
        return of(animal.entityId());
    }
}
