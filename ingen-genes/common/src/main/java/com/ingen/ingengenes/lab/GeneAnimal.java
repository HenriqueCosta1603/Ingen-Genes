package com.ingen.ingengenes.lab;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.genetics.DinoVariant;
import com.ingen.ingengenes.genetics.DnaGenome;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.BiomeTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biomes;
import org.jetbrains.annotations.Nullable;

import java.util.List;
import java.util.Random;

/**
 * 2.0.19: living animals added by InGen whose DNA is a clean source of ONE gene. The Donor Syringe takes a Gene
 * Fragment from them (12 letters = one locus); the Gene Splicer uses the fragment to complete that gene in a
 * dinosaur strand that has gaps there.
 * <ul>
 *   <li>{@link #gene}: the gene the fragment carries (100 size ... 150 regeneration).</li>
 *   <li>{@link #compat}: chance (0-100) that a filler letter of the fragment fits the dinosaur's group; the rest
 *       become foreign letters (mutations in the egg). The gene codon itself is always faithful.</li>
 *   <li>Real numbers: 1 block = 1 m, like {@link DinoSpecies}.</li>
 * </ul>
 */
public enum GeneAnimal {
    //            id               gene                          thero orni sauro ptero kind      food              hp  dmg  speed  w    h    hatch maleBig skittish weight min max biomes
    OSTRICH("ostrich", DnaGenome.GENE_SPEED_RACE, 95, 55, 50, 65, "feather", "herbivore_food", 20, 3, 0.30, 0.9, 2.5, 0.40, 0.06, true, 8, 2, 4,
            List.of(BiomeTags.IS_SAVANNA)),
    CROCODILE("crocodile", DnaGenome.GENE_SKIN, 80, 80, 80, 75, "skin", "piscivore_food", 30, 6, 0.16, 1.2, 0.6, 0.35, 0.30, false, 6, 1, 2,
            List.of(BiomeTags.IS_RIVER, tag("swamps"))),
    KOMODO_DRAGON("komodo_dragon", DnaGenome.GENE_AGGRESSION, 70, 60, 60, 55, "blood", "carnivore_food", 26, 5, 0.18, 0.8, 0.6, 0.40, 0.15, false, 5, 1, 2,
            List.of(BiomeTags.IS_JUNGLE, BiomeTags.IS_SAVANNA)),
    GIANT_TORTOISE("giant_tortoise", DnaGenome.GENE_SIZE, 60, 80, 90, 55, "blood", "herbivore_food", 30, 0, 0.08, 1.1, 0.8, 0.35, 0.20, false, 6, 1, 3,
            List.of(BiomeTags.IS_BEACH, BiomeTags.IS_SAVANNA)),
    OWL("owl", DnaGenome.GENE_NIGHT_VISION, 88, 50, 45, 60, "feather", "carnivore_food", 8, 2, 0.20, 0.4, 0.5, 0.45, -0.10, true, 6, 1, 2,
            List.of(BiomeTags.IS_TAIGA, BiomeTags.IS_FOREST, tag("deserts"))),
    GECKO("gecko", DnaGenome.GENE_REGENERATION, 55, 55, 55, 50, "skin", "carnivore_food", 4, 0, 0.25, 0.3, 0.15, 0.50, 0.10, true, 8, 2, 4,
            List.of(BiomeTags.IS_JUNGLE, tag("deserts"))),
    // 2.0.74: savanna, desert and jungle
    ELEPHANT("elephant", DnaGenome.GENE_SIZE, 55, 75, 95, 50, "blood", "herbivore_food", 80, 12, 0.17, 2.0, 2.7, 0.38, 0.23, false, 4, 2, 4,
            List.of(BiomeTags.IS_SAVANNA, BiomeTags.IS_JUNGLE)),
    GIRAFFE("giraffe", DnaGenome.GENE_SIZE, 60, 70, 95, 60, "blood", "herbivore_food", 44, 9, 0.21, 1.4, 4.3, 0.42, 0.18, false, 5, 2, 5,
            List.of(BiomeTags.IS_SAVANNA)),
    RHINOCEROS("rhinoceros", DnaGenome.GENE_SKIN, 60, 85, 80, 45, "skin", "herbivore_food", 60, 10, 0.20, 1.5, 1.75, 0.38, 0.07, false, 4, 1, 2,
            List.of(BiomeTags.IS_SAVANNA)),
    CHEETAH("cheetah", DnaGenome.GENE_SPEED_RACE, 92, 60, 50, 65, "blood", "carnivore_food", 22, 5, 0.20, 0.7, 0.9, 0.40, 0.10, false, 5, 1, 3,
            List.of(BiomeTags.IS_SAVANNA, tag("deserts"))),
    MEERKAT("meerkat", DnaGenome.GENE_REGENERATION, 70, 65, 45, 60, "blood", "insectivore_food", 6, 2, 0.22, 0.3, 0.35, 0.45, 0.0, false, 6, 4, 7,
            List.of(BiomeTags.IS_SAVANNA, tag("deserts"))),
    HONEY_BADGER("honey_badger", DnaGenome.GENE_AGGRESSION, 88, 70, 50, 60, "blood", "omnivore_food", 20, 6, 0.20, 0.55, 0.45, 0.42, 0.14, false, 4, 1, 2,
            List.of(BiomeTags.IS_SAVANNA, tag("deserts"), BiomeTags.IS_JUNGLE)),
    SPITTING_COBRA("spitting_cobra", DnaGenome.GENE_AGGRESSION, 72, 60, 50, 70, "skin", "carnivore_food", 10, 3, 0.20, 0.5, 0.35, 0.35, 0.10, false, 4, 1, 1,
            List.of(BiomeTags.IS_SAVANNA, tag("deserts"))),
    RATTLESNAKE("rattlesnake", DnaGenome.GENE_NIGHT_VISION, 74, 62, 50, 60, "skin", "carnivore_food", 12, 4, 0.18, 0.5, 0.35, 0.35, 0.15, false, 4, 1, 1,
            List.of(tag("deserts"), BiomeTags.IS_BADLANDS, BiomeTags.IS_FOREST)),
    CHAMELEON("chameleon", DnaGenome.GENE_SKIN, 60, 78, 60, 55, "skin", "insectivore_food", 6, 1, 0.16, 0.3, 0.25, 0.40, 0.30, false, 6, 1, 2,
            List.of(BiomeTags.IS_JUNGLE, tag("deserts"))),
    KANGAROO("kangaroo", DnaGenome.GENE_SPEED_RACE, 88, 72, 45, 60, "blood", "herbivore_food", 20, 6, 0.20, 0.6, 1.2, 0.40, 0.33, false, 6, 3, 5,
            List.of(BiomeTags.IS_SAVANNA, tag("deserts"), BiomeTags.IS_BADLANDS)),
    PANGOLIN("pangolin", DnaGenome.GENE_SKIN, 65, 90, 65, 45, "skin", "insectivore_food", 14, 0, 0.18, 0.45, 0.4, 0.45, 0.10, false, 5, 1, 1,
            List.of(BiomeTags.IS_SAVANNA, BiomeTags.IS_JUNGLE)),
    // 2.0.77: forest and mountain
    BROWN_BEAR("brown_bear", DnaGenome.GENE_REGENERATION, 78, 70, 70, 50, "blood", "omnivore_food", 40, 9, 0.20, 1.1, 1.15, 0.36, 0.22, false, 4, 1, 1,
            List.of(BiomeTags.IS_TAIGA, BiomeTags.IS_MOUNTAIN)),
    BEAVER("beaver", DnaGenome.GENE_SKIN, 55, 75, 55, 45, "blood", "herbivore_food", 14, 4, 0.20, 0.6, 0.55, 0.40, 0.0, false, 10, 2, 4,
            List.of(BiomeTags.IS_RIVER, BiomeTags.IS_FOREST, BiomeTags.IS_TAIGA)),
    SKUNK("skunk", DnaGenome.GENE_SKIN, 72, 65, 50, 60, "blood", "omnivore_food", 10, 2, 0.20, 0.45, 0.4, 0.40, 0.10, false, 7, 1, 2,
            List.of(BiomeTags.IS_FOREST, BiomeTags.IS_SAVANNA)),
    PORCUPINE("porcupine", DnaGenome.GENE_SKIN, 65, 85, 60, 45, "skin", "herbivore_food", 14, 4, 0.20, 0.7, 0.6, 0.42, 0.10, false, 6, 1, 2,
            List.of(BiomeTags.IS_TAIGA, BiomeTags.IS_FOREST, BiomeTags.IS_SAVANNA)),
    GOLDEN_EAGLE("golden_eagle", DnaGenome.GENE_NIGHT_VISION, 85, 45, 40, 90, "feather", "carnivore_food", 16, 7, 0.20, 0.6, 0.85, 0.45, -0.10, true, 4, 1, 2,
            List.of(BiomeTags.IS_MOUNTAIN)),
    CROW("crow", DnaGenome.GENE_NIGHT_VISION, 88, 50, 45, 85, "feather", "omnivore_food", 6, 1, 0.20, 0.35, 0.45, 0.45, 0.05, true, 8, 3, 5,
            List.of(BiomeTags.IS_FOREST, BiomeTags.IS_TAIGA)),
    BLACK_VULTURE("black_vulture", DnaGenome.GENE_REGENERATION, 85, 55, 45, 80, "feather", "carnivore_food", 10, 2, 0.20, 0.45, 0.65, 0.45, 0.0, true, 7, 3, 6,
            List.of(BiomeTags.IS_SAVANNA, BiomeTags.IS_BADLANDS)),
    /** Only in villages (PigeonFlocks), so no biome of its own. */
    PIGEON("pigeon", DnaGenome.GENE_SPEED_RACE, 82, 50, 40, 88, "feather", "grain_food", 5, 0, 0.20, 0.35, 0.4, 0.45, 0.05, true, 0, 3, 5,
            List.of()),
    CARDINAL("cardinal", DnaGenome.GENE_SKIN, 80, 48, 35, 86, "feather", "grain_food", 4, 0, 0.20, 0.25, 0.3, 0.50, 0.05, true, 9, 2, 2,
            List.of(BiomeTags.IS_FOREST, BiomeTags.IS_BADLANDS, tag("deserts"))),
    ROBIN("robin", DnaGenome.GENE_NIGHT_VISION, 80, 48, 35, 86, "feather", "insectivore_food", 3, 0, 0.20, 0.2, 0.2, 0.50, 0.05, true, 9, 1, 2,
            List.of(BiomeTags.IS_FOREST, BiomeTags.IS_TAIGA, BiomeTags.IS_JUNGLE)),
    HUMMINGBIRD("hummingbird", DnaGenome.GENE_SPEED_RACE, 78, 46, 35, 88, "feather", "nectar_food", 2, 0, 0.12, 0.2, 0.2, 0.50, -0.06, true, 9, 1, 2,
            List.of(tag("flower_fields"), BiomeTags.IS_JUNGLE, BiomeTags.IS_SAVANNA)),
    DUCK("duck", DnaGenome.GENE_SKIN, 76, 55, 48, 80, "feather", "grain_food", 6, 1, 0.20, 0.45, 0.55, 0.42, 0.06, true, 10, 2, 5,
            List.of(BiomeTags.IS_RIVER, tag("swamps"), BiomeTags.IS_JUNGLE)),
    GLIDER("glider", DnaGenome.GENE_SKIN, 72, 58, 40, 70, "skin", "glider_food", 4, 0, 0.22, 0.25, 0.25, 0.45, 0.06, true, 9, 3, 6,
            List.of(BiomeTags.IS_FOREST, BiomeTags.IS_JUNGLE)),
    STAR_NOSED_MOLE("star_nosed_mole", DnaGenome.GENE_SKIN, 72, 56, 42, 68, "skin", "mole_food", 4, 0, 0.20, 0.3, 0.22, 0.45, 0.0, true, 9, 1, 3,
            List.of(tag("swamps"), BiomeTags.IS_RIVER, BiomeTags.IS_TAIGA)),
    PRAIRIE_VOLE("prairie_vole", DnaGenome.GENE_AGGRESSION, 72, 56, 42, 68, "skin", "vole_food", 4, 0, 0.21, 0.28, 0.24, 0.6, 0.0, true, 12, 2, 4,
            List.of(tag("plains"), BiomeTags.IS_FOREST)),
    NAKED_MOLE_RAT("naked_mole_rat", DnaGenome.GENE_REGENERATION, 72, 56, 42, 68, "skin", "tuber_food", 4, 0, 0.20, 0.28, 0.2, 0.55, 0.0, true, 12, 5, 8,
            List.of(BiomeTags.IS_SAVANNA, tag("deserts"))),
    BASILISK("basilisk", DnaGenome.GENE_SPEED_RACE, 84, 72, 50, 62, "skin", "insectivore_food", 6, 1, 0.20, 0.35, 0.25, 0.35, 0.18, false, 10, 1, 3,
            List.of(BiomeTags.IS_JUNGLE, tag("swamps"), BiomeTags.IS_RIVER)),
    PYTHON("python", DnaGenome.GENE_SIZE, 72, 60, 58, 50, "skin", "carnivore_food", 28, 4, 0.19, 0.7, 0.38, 0.25, -0.25, false, 9, 1, 1,
            List.of(BiomeTags.IS_JUNGLE, BiomeTags.IS_SAVANNA, tag("swamps"))),
    DART_FROG("dart_frog", DnaGenome.GENE_SKIN, 60, 58, 48, 56, "skin", "insectivore_food", 3, 0, 0.20, 0.3, 0.2, 0.5, -0.10, false, 10, 2, 4,
            List.of(BiomeTags.IS_JUNGLE)),
    GLASS_FROG("glass_frog", DnaGenome.GENE_SKIN, 60, 58, 48, 56, "skin", "insectivore_food", 2, 0, 0.20, 0.26, 0.16, 0.5, -0.06, true, 10, 2, 4,
            List.of(BiomeTags.IS_JUNGLE)),
    PENGUIN("penguin", DnaGenome.GENE_SKIN, 76, 54, 44, 74, "feather", "piscivore_food", 8, 2, 0.25, 0.4, 0.7, 0.42, 0.06, true, 9, 3, 6,
            List.of(tag("cold_shores"), BiomeTags.IS_BEACH)),
    PLATYPUS("platypus", DnaGenome.GENE_SKIN, 74, 54, 46, 66, "skin", "mole_food", 8, 2, 0.24, 0.45, 0.28, 0.42, 0.10, true, 9, 1, 2,
            List.of(BiomeTags.IS_RIVER, tag("swamps"), BiomeTags.IS_JUNGLE)),
    OCTOPUS("octopus", DnaGenome.GENE_REGENERATION, 60, 58, 52, 62, "skin", "piscivore_food", 10, 2, 0.13, 0.6, 0.45, 0.30, -0.08, true, 6, 1, 1,
            List.of(BiomeTags.IS_OCEAN)),
    SHARK("shark", DnaGenome.GENE_AGGRESSION, 66, 56, 52, 58, "skin", "piscivore_food", 60, 9, 0.12, 1.5, 0.95, 0.33, -0.12, false, 2, 1, 1,
            List.of(BiomeTags.IS_OCEAN)),
    ELECTRIC_EEL("electric_eel", DnaGenome.GENE_AGGRESSION, 62, 56, 48, 60, "skin", "piscivore_food", 20, 3, 0.12, 0.55, 0.32, 0.35, 0.12, false, 5, 1, 2,
            List.of(BiomeTags.IS_RIVER, tag("swamps"), BiomeTags.IS_JUNGLE)),
    ZEBRAFISH("zebrafish", DnaGenome.GENE_REGENERATION, 58, 62, 54, 58, "skin", "insectivore_food", 3, 0, 0.12, 0.3, 0.24, 0.35, -0.08, true, 9, 4, 7,
            List.of(BiomeTags.IS_RIVER, tag("swamps"), BiomeTags.IS_JUNGLE)),
    CAVEFISH("cavefish", DnaGenome.GENE_NIGHT_VISION, 60, 58, 52, 60, "skin", "insectivore_food", 4, 1, 0.12, 0.36, 0.32, 0.35, -0.10, true, 9, 3, 6,
            List.of(tag("water_caves"), BiomeTags.IS_RIVER)),
    MANTIS_SHRIMP("mantis_shrimp", DnaGenome.GENE_AGGRESSION, 60, 58, 52, 64, "skin", "piscivore_food", 8, 5, 0.12, 0.42, 0.26, 0.35, 0.05, true, 7, 1, 2,
            List.of(tag("warm_seas"))),
    SEA_SLUG("sea_slug", DnaGenome.GENE_SKIN, 58, 62, 60, 52, "skin", "sea_slug_food", 4, 0, 0.05, 0.42, 0.2, 0.35, 0.0, true, 7, 1, 3,
            List.of(tag("swamps"), tag("warm_seas"))),
    CRYSTAL_JELLY("crystal_jelly", DnaGenome.GENE_SKIN, 56, 60, 58, 54, "skin", "piscivore_food", 4, 0, 0.05, 0.5, 0.55, 0.35, 0.0, true, 9, 2, 5,
            List.of(BiomeTags.IS_OCEAN)),
    IMMORTAL_JELLY("immortal_jelly", DnaGenome.GENE_REGENERATION, 95, 98, 52, 48, "skin", "piscivore_food", 3, 0, 0.05, 0.36, 0.62, 0.35, 0.0, true, 7, 2, 4,
            List.of(BiomeTags.IS_OCEAN));

    public final String id;
    public final int gene;
    private final int theropod;
    private final int ornithischian;
    private final int sauropod;
    private final int pterosaur;
    /** feather, skin, blood (lang key sample_kind.ingen_genes.*). */
    public final String sampleKind;
    /** Item tag (ingen_genes namespace) the animal eats and breeds with. */
    public final String foodTag;
    public final double health;
    public final double damage;
    public final double speed;
    public final float width;
    public final float height;
    /** Size of a baby relative to the adult (renderer). */
    public final float babyScale;
    /** Sexual dimorphism: extra scale of the male (negative = the female is bigger, like owls). */
    public final double maleBigger;
    /** Runs away when hurt instead of biting back. */
    public final boolean skittish;
    public final int spawnWeight;
    public final int spawnMin;
    public final int spawnMax;
    public final List<TagKey<Biome>> biomes;

    GeneAnimal(String id, int gene, int theropod, int ornithischian, int sauropod, int pterosaur, String sampleKind,
               String foodTag, double health, double damage, double speed, double width, double height, double babyScale,
               double maleBigger, boolean skittish, int spawnWeight, int spawnMin, int spawnMax, List<TagKey<Biome>> biomes) {
        this.id = id;
        this.gene = gene;
        this.theropod = theropod;
        this.ornithischian = ornithischian;
        this.sauropod = sauropod;
        this.pterosaur = pterosaur;
        this.sampleKind = sampleKind;
        this.foodTag = foodTag;
        this.health = health;
        this.damage = damage;
        this.speed = speed;
        this.width = (float) width;
        this.height = (float) height;
        this.babyScale = (float) babyScale;
        this.maleBigger = maleBigger;
        this.skittish = skittish;
        this.spawnWeight = spawnWeight;
        this.spawnMin = spawnMin;
        this.spawnMax = spawnMax;
        this.biomes = biomes;
    }

    /**
     * 2.0.52: living animals only have the regional races that exist in real life (dinosaurs keep all three).
     * <ul>
     *   <li>Ostrich: DESERT = savanna, pink neck (Masai ostrich); FOREST = bushland, blue-grey neck (Somali ostrich).</li>
     *   <li>Crocodile: DESERT = savanna rivers, large and olive (Nile crocodile); FOREST = wooded wetlands, small and
     *       brown (West African crocodile).</li>
     *   <li>Komodo dragon: DESERT = savanna, brown (Komodo and Rinca islands); FOREST = jungle, greyish yellow with
     *       speckled legs (colour morph of Riung, Flores). No subspecies exist.</li>
     *   <li>Giant tortoise: FOREST = coast, dark grey dome (Aldabra); DESERT = dry savanna, smaller, raised brown
     *       shell (Galapagos saddleback).</li>
     *   <li>Great horned owl, all three real: FOREST = brown woodland birds; DESERT = pale sandy (pallescens, deserts
     *       of the south-west USA and Mexico); ARCTIC = whitish (subarcticus, northern taiga).</li>
     *   <li>Gecko: FOREST = rainforest, blue-grey with orange spots (tokay gecko); DESERT = smaller, yellow with black
     *       spots and a fat tail (leopard gecko).</li>
     *   <li>Elephant: DESERT = savanna, large, pointed ears, curved tusks (African bush elephant); FOREST = jungle, smaller,
     *       round ears, straight tusks (African forest elephant).</li>
     *   <li>Giraffe: DESERT = dry open savanna, large polygons, white stockings (reticulated giraffe); FOREST = the hilly, wooded savanna,
     *       jagged vine-leaf blotches (Masai giraffe).</li>
     *   <li>Rhinoceros: DESERT = open savanna, large, pale, square lips, hump on the nape (white rhinoceros); FOREST = the hilly, wooded savanna,
     *       smaller, dark, hooked upper lip (black rhinoceros).</li>
     *   <li>Cheetah: FOREST = savanna, golden with black spots (southern and eastern Africa); DESERT = desert, smaller, nearly white, faded spots
     *       (Saharan cheetah).</li>
     *   <li>Meerkat: FOREST = dry savanna, darker (Kalahari and South Africa); DESERT = desert, paler (Namib).</li>
     *   <li>Honey badger: DESERT = savanna and dry country, white mantle (Cape ratel); FOREST = jungle, entirely black (black ratel of the Congo).</li>
     *   <li>Spitting cobra: FOREST = savanna, tan with black bars (zebra spitting cobra); DESERT = desert, matt black (black spitting cobra).</li>
     *   <li>Rattlesnake: DESERT = deserts and badlands, khaki with dark diamonds, tail ringed black and white (western diamondback); FOREST = woods,
     *       smaller, dark zigzag bands, black tail (timber rattlesnake).</li>
     *   <li>Chameleon: FOREST = jungle, green and red (panther chameleon, Madagascar); DESERT = desert, smaller, grey brown, short tail (Namaqua chameleon).</li>
     *   <li>Kangaroo: FOREST = savanna, grey brown, both sexes alike (eastern grey kangaroo); DESERT = deserts and badlands, male rust red, female blue-grey (red kangaroo).</li>
     *   <li>Pangolin: DESERT = savanna, olive brown, broad scales, walks on its hind legs (Temminck's ground pangolin); FOREST = jungle, smaller, darker,
     *       three-pointed scales, white belly, climbs trees (white-bellied pangolin).</li>
     *   <li>Brown bear: FOREST = taiga, even brown (European brown bear); ARCTIC = snow and mountains, high hump, silver-tipped (grizzly).</li>
     *   <li>Beaver: FOREST = rivers and woods, dark red-brown, broad tail (American beaver); ARCTIC = taiga and cold rivers, paler, narrower tail (Eurasian beaver).</li>
     *   <li>Skunk: FOREST = woods, white cap and two broad stripes (striped skunk); DESERT = savanna and dry scrub, smaller, two narrow stripes, long bare nose,
     *       white tail (striped hog-nosed skunk, the jaritataca of the Brazilian caatinga).</li>
     *   <li>Porcupine: FOREST = taiga and woods, short pale quills in long dark hair, thick tail, climbs trees (North American porcupine); DESERT = savanna,
     *       long banded quills and a crest (crested porcupine).</li>
     *   <li>Golden eagle: FOREST = green mountains, brown with a broad golden nape (European golden eagle); DESERT = high snowy or bare peaks, larger and very dark, reddish nape
     *       (the berkut of Central Asia).</li>
     *   <li>Crow: FOREST = woods, all black (carrion crow); DESERT = taiga and cold country, ash grey body, black head, wings and tail (hooded crow).</li>
     *   <li>Vulture: FOREST = savanna, black with a grey head (black vulture); DESERT = badlands, brownish with a bare red head, finds carrion by its smell (turkey vulture).</li>
     *   <li>Pigeon: FOREST = most villages, blue grey with two black bars (the wild rock dove); DESERT = villages of deserts and savannas, ash red with a crest (a domestic breed gone wild).</li>
     *   <li>Cardinal: FOREST = woods, male crimson with a black mask, female fawn (northern cardinal); DESERT = deserts and badlands, grey with red, yellow parrot bill (pyrrhuloxia).</li>
     *   <li>Robin: FOREST = woods and taiga, olive brown with an orange breast (European robin); DESERT = jungle, deeper orange, white belly and a white ring round the eye (Tenerife robin,
     *       of the evergreen laurel woods of the Canary Islands).</li>
     *   <li>Hummingbird: FOREST = meadows and woods full of flowers, green, the male with a ruby throat (ruby-throated hummingbird); DESERT = savanna and jungle, larger, blue head and breast,
     *       long forked tail (swallow-tailed hummingbird, the beija-flor-tesoura of Brazil). Both are drawn twice as large as they are, or nobody would see them.</li>
     *   <li>Duck: FOREST = rivers and swamps, drake with a green head, duck mottled brown (mallard); DESERT = mangroves and jungle, larger, black with a white wing patch and red warts round the bill
     *       (the wild muscovy duck, the pato-do-mato of Brazil).</li>
     *   <li>Glider: FOREST = woods, blue grey with a cream belly (sugar glider); DESERT = jungle, half as large again, dusky brown with a yellow belly and black feet (yellow-bellied glider).
     *       Drawn one and a half times as large as they are.</li>
     *   <li>Star-nosed mole: FOREST = river banks and taiga, blackish (northern); DESERT = swamps, smaller and browner (southern). Drawn twice as large as they are, or nobody would see the star.</li>
     *   <li>Prairie vole: FOREST = plains, grizzled brown (Microtus ochrogaster); DESERT = woods, chestnut and smaller (woodland vole, M. pinetorum). Both pair for life. Drawn twice as large as they are.</li>
     *   <li>Naked mole-rat: FOREST = savanna, bare pink skin (Heterocephalus glaber); DESERT = deserts, half as large again, brown fur with a white patch on the crown (Damaraland mole-rat, Fukomys damarensis).
     *       Both live in a colony with one queen. Drawn twice as large as they are.</li>
     *   <li>Basilisk: FOREST = jungle, bright green, the male with crests on head, back and tail (plumed basilisk, Basiliscus plumifrons); DESERT = warm rivers and swamps, brown with a cream stripe, a little smaller (common basilisk, B. basiliscus). Both run over water.</li>
     *   <li>Python: FOREST = jungle, a net of black, gold and silver with white spots (reticulated python, the longest snake); DESERT = savanna and swamps, a little shorter, brown blotches and a dark
     *       arrowhead on the crown (African rock python). The females are larger and brood their eggs.</li>
     *   <li>Dart frog: FOREST = jungle, sky blue with black spots and azure limbs (dyeing dart frog, Dendrobates tinctorius "azureus"); DESERT = other stretches of the jungle, golden yellow all over, a little larger and
     *       far more poisonous (golden poison frog, Phyllobates terribilis). Each stretch has its own (GeneAnimalEntity.finalizeSpawn). Drawn four times as large as they are.</li>
     *   <li>Glass frog: FOREST = jungle, lime green with faint yellow dots (northern glass frog, Hyalinobatrachium fleischmanni); DESERT = other stretches of the jungle, large yellow spots in a green net
     *       (reticulated glass frog, H. valerioi). Clear belly, the organs show. Drawn five times as large as they are.</li>
     *   <li>Penguin: ARCTIC = snow and ice, black and white with a white ring round the eye (Adelie penguin, Pygoscelis adeliae); FOREST = mild shores, two black bands on the breast and a white band
     *       round the face (Magellanic penguin, Spheniscus magellanicus, which drifts to the beaches of Brazil).</li>
     *   <li>Shark: FOREST = mild and cool seas, grey above and white below, a cone of a snout (great white shark, Carcharodon carcharias, 4.5 m); DESERT slot = warm seas, barred, a blunt snout, the upper lobe of the tail
     *       twice as long (tiger shark, Galeocerdo cuvier, just under 4 m).</li>
     *   <li>Electric eel: FOREST = swamps and jungle, nearly black, throat orange (lowland eel, Electrophorus varii, up to 572 volts); DESERT slot = rivers, olive brown with a clear band, a flat broad head
     *       (Volta's eel, E. voltai, 860 volts, hunts in packs).</li>
     *   <li>Immortal jelly: FOREST = warm seas (immortal jelly, Turritopsis dohrnii; the real one is smaller than a fingernail); DESERT slot = colder seas, redder and a little larger (crimson jelly, T. rubra).</li>
     *   <li>Crystal jelly: FOREST = cold and temperate seas, clear as glass (crystal jelly, Aequorea victoria; drawn five times life size); DESERT slot = warm seas, bluish, half as large again
     *       (belt jelly, A. coerulescens, three times life size).</li>
     *   <li>Leaf slug: FOREST = swamps, emerald green with pale veins, like a leaf (eastern emerald elysia, Elysia chlorotica); DESERT slot = warm seas, ruffled, blue rim (lettuce sea slug, E. crispata).
     *       Drawn eight times life size.</li>
     *   <li>Mantis shrimp: FOREST = warm sea with coral reefs, green with orange legs and leopard spots (peacock mantis shrimp, Odontodactylus scyllarus); DESERT slot = lukewarm seas, dark green, a purple spot on
     *       each arm, two thirds of the size (purple spot mantis shrimp, Gonodactylus smithii). Drawn three times life size.</li>
     *   <li>Cavefish: FOREST = blind cavefish (Astyanax mexicanus, Pachon cave); DESERT slot = the same species in the river, silver, with eyes. Drawn four times life size.</li>
     *   <li>Zebrafish: FOREST = zebrafish (Danio rerio, rivers and swamps); DESERT slot = orange-finned danio (D. kyathit, jungle streams of Myanmar). Drawn ten times life size.</li>
     *   <li>Platypus: FOREST = Tasmania and the south, up to 3 kg, dark; DESERT slot = north Queensland, jungle rivers, males about 1 kg, more reddish. Drawn one and a half times life size.</li>
     * </ul>
     */
    /** 2.0.78: lives in the water and nowhere else (spawning, breath, movement). */
    public boolean aquatic() {
        return this == OCTOPUS || this == SHARK || this == ELECTRIC_EEL || this == ZEBRAFISH || this == CAVEFISH || this == MANTIS_SHRIMP || this == SEA_SLUG || this == CRYSTAL_JELLY || this == IMMORTAL_JELLY;
    }

    public boolean hasRace(DinoVariant race) {
        return switch (this) {
            case ELECTRIC_EEL, ZEBRAFISH, CAVEFISH, MANTIS_SHRIMP, SEA_SLUG, CRYSTAL_JELLY, IMMORTAL_JELLY, OSTRICH, CROCODILE, KOMODO_DRAGON, GIANT_TORTOISE, GECKO, ELEPHANT, GIRAFFE, RHINOCEROS, CHEETAH, MEERKAT, HONEY_BADGER, SPITTING_COBRA, RATTLESNAKE, CHAMELEON, KANGAROO, PANGOLIN, SKUNK, PORCUPINE, GOLDEN_EAGLE, CROW, BLACK_VULTURE, PIGEON, CARDINAL, ROBIN, HUMMINGBIRD, DUCK, GLIDER, STAR_NOSED_MOLE, PRAIRIE_VOLE, NAKED_MOLE_RAT, BASILISK, PYTHON, DART_FROG, GLASS_FROG, PLATYPUS, SHARK -> race != DinoVariant.ARCTIC_130003;
            case OWL -> true;
            case BROWN_BEAR, BEAVER, PENGUIN, OCTOPUS -> race != DinoVariant.DESERT_130002;
        };
    }

    /** The race itself when it is real, otherwise the most common real one (also repairs animals of old worlds). */
    public DinoVariant realRace(DinoVariant race) {
        return hasRace(race) ? race : hasRace(DinoVariant.DESERT_130002) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
    }

    /** Race of an animal that spawns in this biome. */
    public DinoVariant raceFor(Holder<Biome> biome) {
        return switch (this) {
            // savanna = open grassland; its hilly versions and any other place with trees = bushland
            case OSTRICH, GIRAFFE, RHINOCEROS -> biome.is(Biomes.SAVANNA_PLATEAU) || biome.is(Biomes.WINDSWEPT_SAVANNA)
                    || DinoVariant.fromBiome(biome) == DinoVariant.FOREST_130001
                    ? DinoVariant.FOREST_130001 : DinoVariant.DESERT_130002;
            case CHEETAH, MEERKAT, SPITTING_COBRA, CHAMELEON -> biome.is(tag("deserts")) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case KANGAROO -> biome.is(tag("deserts")) || biome.is(BiomeTags.IS_BADLANDS) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case CROCODILE -> biome.is(tag("swamps")) || biome.is(BiomeTags.IS_JUNGLE) || biome.is(BiomeTags.IS_FOREST)
                    ? DinoVariant.FOREST_130001 : DinoVariant.DESERT_130002;
            case ELEPHANT, HONEY_BADGER, RATTLESNAKE, PANGOLIN, SKUNK -> biome.is(BiomeTags.IS_JUNGLE) || biome.is(BiomeTags.IS_FOREST) ? DinoVariant.FOREST_130001 : DinoVariant.DESERT_130002;
            case PORCUPINE -> biome.is(BiomeTags.IS_SAVANNA) || biome.is(tag("deserts")) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case GOLDEN_EAGLE -> biome.value().getBaseTemperature() < 0.15F || biome.is(Biomes.WINDSWEPT_GRAVELLY_HILLS) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case CROW -> biome.is(BiomeTags.IS_TAIGA) || biome.value().getBaseTemperature() < 0.3F ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case BLACK_VULTURE -> biome.is(BiomeTags.IS_BADLANDS) || biome.is(tag("deserts")) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case CARDINAL -> biome.is(BiomeTags.IS_BADLANDS) || biome.is(tag("deserts")) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case ROBIN -> biome.is(BiomeTags.IS_JUNGLE) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case STAR_NOSED_MOLE -> biome.is(tag("swamps")) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case PRAIRIE_VOLE -> biome.is(BiomeTags.IS_FOREST) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case NAKED_MOLE_RAT -> biome.is(tag("deserts")) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case BASILISK, PYTHON -> biome.is(BiomeTags.IS_JUNGLE) ? DinoVariant.FOREST_130001 : DinoVariant.DESERT_130002;
            case GLIDER -> biome.is(BiomeTags.IS_JUNGLE) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case DUCK -> biome.is(BiomeTags.IS_JUNGLE) || biome.is(Biomes.MANGROVE_SWAMP) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case HUMMINGBIRD -> biome.is(BiomeTags.IS_JUNGLE) || biome.is(BiomeTags.IS_SAVANNA) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case PIGEON -> biome.is(BiomeTags.IS_SAVANNA) || biome.is(tag("deserts")) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case BROWN_BEAR -> biome.is(BiomeTags.IS_MOUNTAIN) || biome.value().getBaseTemperature() < 0.15F ? DinoVariant.ARCTIC_130003 : DinoVariant.FOREST_130001;
            case PLATYPUS -> biome.is(BiomeTags.IS_JUNGLE) || biome.value().getBaseTemperature() > 0.85F ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case IMMORTAL_JELLY -> biome.is(tag("warm_seas")) ? DinoVariant.FOREST_130001 : DinoVariant.DESERT_130002;
            case CRYSTAL_JELLY -> biome.is(tag("warm_seas")) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case SEA_SLUG -> biome.is(tag("swamps")) ? DinoVariant.FOREST_130001 : DinoVariant.DESERT_130002;
            case MANTIS_SHRIMP -> biome.is(Biomes.WARM_OCEAN) ? DinoVariant.FOREST_130001 : DinoVariant.DESERT_130002;
            case CAVEFISH -> biome.is(tag("water_caves")) ? DinoVariant.FOREST_130001 : DinoVariant.DESERT_130002;
            case ZEBRAFISH -> biome.is(BiomeTags.IS_JUNGLE) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case ELECTRIC_EEL -> biome.is(BiomeTags.IS_RIVER) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case SHARK -> biome.is(Biomes.WARM_OCEAN) || biome.is(Biomes.LUKEWARM_OCEAN) || biome.is(Biomes.DEEP_LUKEWARM_OCEAN) ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
            case OCTOPUS -> biome.is(Biomes.FROZEN_OCEAN) || biome.is(Biomes.DEEP_FROZEN_OCEAN) ? DinoVariant.ARCTIC_130003 : DinoVariant.FOREST_130001;
            case PENGUIN -> biome.value().getBaseTemperature() < 0.15F ? DinoVariant.ARCTIC_130003 : DinoVariant.FOREST_130001;
            case BEAVER -> biome.is(BiomeTags.IS_TAIGA) || biome.value().getBaseTemperature() < 0.3F ? DinoVariant.ARCTIC_130003 : DinoVariant.FOREST_130001;
            case GIANT_TORTOISE -> biome.is(BiomeTags.IS_BEACH) ? DinoVariant.FOREST_130001
                    : realRace(DinoVariant.fromBiome(biome));
            default -> realRace(DinoVariant.fromBiome(biome));
        };
    }

    /** Size of a race relative to the model (West African crocodiles, saddleback tortoises and leopard geckos are smaller). */
    public double raceScale(DinoVariant race) {
        if (this == CROCODILE && race == DinoVariant.FOREST_130001) return 0.7D;
        if (this == STAR_NOSED_MOLE && race == DinoVariant.DESERT_130002) return 0.85D;
        if (this == PRAIRIE_VOLE && race == DinoVariant.DESERT_130002) return 0.85D;
        if (this == NAKED_MOLE_RAT && race == DinoVariant.DESERT_130002) return 1.5D;
        if (this == BASILISK && race == DinoVariant.DESERT_130002) return 0.88D;
        if (this == PYTHON && race == DinoVariant.DESERT_130002) return 0.9D;
        if (this == DART_FROG && race == DinoVariant.DESERT_130002) return 1.12D;
        if (this == GLIDER && race == DinoVariant.DESERT_130002) return 1.45D;
        if (this == DUCK && race == DinoVariant.DESERT_130002) return 1.25D;
        if (this == HUMMINGBIRD) return race == DinoVariant.DESERT_130002 ? 2.3D : 2.0D;
        if (this == GECKO && race == DinoVariant.DESERT_130002) return 0.8D;
        if (this == ELEPHANT && race == DinoVariant.FOREST_130001) return 0.77D;
        if (this == RHINOCEROS && race == DinoVariant.FOREST_130001) return 0.88D;
        if (this == RATTLESNAKE && race == DinoVariant.FOREST_130001) return 0.9D;
        if (this == CHAMELEON && race == DinoVariant.DESERT_130002) return 0.8D;
        if (this == PANGOLIN && race == DinoVariant.FOREST_130001) return 0.85D;
        if (this == SKUNK && race == DinoVariant.DESERT_130002) return 0.88D;
        if (this == GOLDEN_EAGLE && race == DinoVariant.DESERT_130002) return 1.08D;
        if (this == PLATYPUS && race == DinoVariant.DESERT_130002) return 0.78D;
        if (this == SHARK && race == DinoVariant.DESERT_130002) return 0.87D;
        if (this == ELECTRIC_EEL && race == DinoVariant.DESERT_130002) return 1.1D;
        if (this == IMMORTAL_JELLY && race == DinoVariant.DESERT_130002) return 1.3D;
        if (this == CRYSTAL_JELLY && race == DinoVariant.DESERT_130002) return 1.5D;
        if (this == MANTIS_SHRIMP && race == DinoVariant.DESERT_130002) return 0.68D;
        if (this == OCTOPUS && race == DinoVariant.ARCTIC_130003) return 0.6D; // mantle of 15 cm instead of 25
        if (this == CHEETAH && race == DinoVariant.DESERT_130002) return 0.92D;
        return this == GIANT_TORTOISE && race == DinoVariant.DESERT_130002 ? 0.85D : 1.0D;
    }

    /** Common convention tags (c:is_swamp style) are loader specific; we use our own biome tags instead. */
    private static TagKey<Biome> tag(String path) {
        return TagKey.create(Registries.BIOME, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, path));
    }

    public int compat(DinoSpecies.Clade clade) {
        return switch (clade) {
            case THEROPOD -> theropod;
            case ORNITHISCHIAN -> ornithischian;
            case SAUROPOD -> sauropod;
            case PTEROSAUR -> pterosaur;
        };
    }

    /** Entity id, "ingen_genes:ostrich". Used as the gene origin in {@link SampleData#origins}. */
    public String entityId() {
        return InGenGenes.MOD_ID + ":" + id;
    }

    public String nameKey() {
        return "entity." + InGenGenes.MOD_ID + "." + id;
    }

    /** Index 0-5 of the locus this animal's gene lives in. */
    public int locus() {
        return (gene - DnaGenome.GENE_SIZE) / 10;
    }

    /**
     * The 12 letters of the animal's gene locus, the same for every animal of the kind: a strong first codon (the
     * gene value, 52-63 of 63) and three filler codons.
     */
    public String locusLetters() {
        Random rng = new Random(id.hashCode() * 131L + 19L);
        StringBuilder sb = new StringBuilder(DnaGenome.LOCUS_LENGTH);
        sb.append(DnaGenome.encodeCodon(52 + rng.nextInt(12)));
        for (int c = 1; c < 4; c++) sb.append(DnaGenome.encodeCodon(16 + rng.nextInt(32)));
        return sb.toString();
    }

    @Nullable
    public static GeneAnimal byId(String id) {
        if (id == null) return null;
        String path = id.startsWith(InGenGenes.MOD_ID + ":") ? id.substring(InGenGenes.MOD_ID.length() + 1) : id;
        for (GeneAnimal a : values()) {
            if (a.id.equals(path)) return a;
        }
        return null;
    }
}
