package com.ingen.ingengenes.entity;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * 2.0.12: real-world numbers of every species, in one place. 1 block = 1 metre, Steve = 1.8 m.
 * Used by the entity types (hitbox, eye height), attributes (speed, step height), growth (hatchling size),
 * the incubators (egg size, incubation time) and the gene splicer (clade compatibility).
 *
 * @param lengthM     adult length, snout to tail tip (wingspan for the pteranodon is in the guide only)
 * @param heightM     adult height standing (head, crest, plates or sail, whichever is highest) = hitbox height
 * @param widthM      hitbox width (body width / depth; Minecraft hitboxes are square)
 * @param eyeFrac     eye height as a fraction of the height (long-necked animals see from high up)
 * @param hatchLenM   length of a hatchling when it leaves the egg
 * @param topSpeedMs  estimated top speed in m/s (chase / flight from danger)
 * @param egg         incubator size the egg needs
 * @param incubationTicks ticks inside an incubator at the right temperature (6000 = 5 minutes, a quarter day)
 * @param health      max health (kept from 2.0.11 balance)
 * @param damage      attack damage (kept from 2.0.11 balance)
 */
public record DinoSpecies(String id, Clade clade, double lengthM, double heightM, double widthM, double eyeFrac,
                          double hatchLenM, double topSpeedMs, EggSize egg, int incubationTicks,
                          double health, double damage) {

    /** Which living animals have the closest DNA (used by the gene splicer to fill gaps). */
    public enum Clade { THEROPOD, ORNITHISCHIAN, SAUROPOD, PTEROSAUR }

    /** Egg size: P (small), M (medium), G (large). An egg only fits an incubator of its size or bigger. */
    public enum EggSize {
        SMALL("p"), MEDIUM("m"), LARGE("g");

        public final String letter;

        EggSize(String letter) {
            this.letter = letter;
        }

        public boolean fitsIn(EggSize incubator) {
            return this.ordinal() <= incubator.ordinal();
        }
    }

    /** Blocks/second for an attribute speed of 1.0 (a player with 0.1 walks 4.317 m/s). */
    private static final double SPEED_FACTOR = 43.17D;
    /** Chase / panic speed multiplier over the base speed; strolling uses {@link #STROLL_MULT}. */
    public static final double RUN_MULT = 2.0D;
    public static final double STROLL_MULT = 0.6D;

    private static final Map<String, DinoSpecies> ALL = new LinkedHashMap<>();

    static {
        //   id                    clade                     len   height width eye   hatch speed egg              incub   hp  dmg
        add("velociraptor",        Clade.THEROPOD,           2.0,  0.6,  0.5,  0.88, 0.30, 11.0, EggSize.SMALL,    6000,  36, 6);
        add("deinonychus",         Clade.THEROPOD,           3.4,  1.1,  0.7,  0.88, 0.40, 10.0, EggSize.SMALL,    7500,  36, 6);
        add("gallimimus",          Clade.THEROPOD,           6.0,  2.2,  0.9,  0.92, 0.50, 13.0, EggSize.MEDIUM,   9000,  36, 6);
        add("dilophosaurus",       Clade.THEROPOD,           7.0,  2.2,  1.1,  0.90, 0.60,  8.0, EggSize.MEDIUM,   9000,  36, 6);
        add("tyrannosaurus",       Clade.THEROPOD,          12.3,  4.0,  2.6,  0.90, 0.90,  7.5, EggSize.LARGE,   15000,  36, 6);
        add("spinosaurus",         Clade.THEROPOD,          15.0,  4.5,  2.6,  0.70, 0.90,  6.0, EggSize.LARGE,   15000,  36, 6);
        add("triceratops",         Clade.ORNITHISCHIAN,      9.0,  3.0,  2.5,  0.60, 0.90,  7.0, EggSize.LARGE,   12000,  36, 6);
        add("brachiosaurus",       Clade.SAUROPOD,          22.0, 12.0,  4.0,  0.95, 1.00,  4.0, EggSize.LARGE,   18000,  36, 6);
        add("stegosaurus",         Clade.ORNITHISCHIAN,      9.0,  4.0,  2.4,  0.35, 0.80,  5.0, EggSize.LARGE,   12000,  36, 6);
        add("ankylosaurus",        Clade.ORNITHISCHIAN,      7.0,  1.7,  2.0,  0.60, 0.60,  4.5, EggSize.MEDIUM,  10500,  36, 6);
        add("pteranodon",          Clade.PTEROSAUR,          1.8,  1.8,  1.2,  0.85, 0.35, 15.0, EggSize.SMALL,    7500,  24, 4);
        add("carnotaurus",         Clade.THEROPOD,           8.0,  3.0,  1.4,  0.90, 0.70, 13.0, EggSize.MEDIUM,  10500,  48, 9);
        add("parasaurolophus",     Clade.ORNITHISCHIAN,      9.5,  3.6,  1.8,  0.85, 0.90, 11.0, EggSize.LARGE,   12000,  52, 3);
        add("pachycephalosaurus",  Clade.ORNITHISCHIAN,      4.5,  1.8,  0.9,  0.85, 0.45,  8.0, EggSize.MEDIUM,   7500,  34, 7);
        add("compsognathus",       Clade.THEROPOD,           1.0,  0.3,  0.3,  0.85, 0.15, 12.0, EggSize.SMALL,    4500,   8, 2);
        add("microraptor",         Clade.THEROPOD,           0.8,  0.3,  0.3,  0.85, 0.12,  8.0, EggSize.SMALL,    4500,  10, 2);
        // 2.0.19
        add("allosaurus",          Clade.THEROPOD,           9.5,  3.0,  1.6,  0.90, 0.70,  9.0, EggSize.LARGE,   13500,  50, 8);
        add("baryonyx",            Clade.THEROPOD,           9.0,  2.6,  1.4,  0.85, 0.70,  8.0, EggSize.LARGE,   12000,  44, 7);
        add("oviraptor",           Clade.THEROPOD,           1.8,  0.9,  0.5,  0.90, 0.25, 11.0, EggSize.SMALL,    6000,  20, 3);
        add("iguanodon",           Clade.ORNITHISCHIAN,     10.0,  3.2,  2.0,  0.80, 0.80,  7.0, EggSize.LARGE,   12000,  56, 5);
        add("diplodocus",          Clade.SAUROPOD,          26.0,  5.0,  3.0,  0.90, 1.00,  4.0, EggSize.LARGE,   18000,  80, 6);
        add("dimorphodon",         Clade.PTEROSAUR,          1.0,  0.6,  0.6,  0.85, 0.15, 12.0, EggSize.SMALL,    4500,  10, 2);
    }

    private static void add(String id, Clade clade, double len, double h, double w, double eye, double hatch,
                            double speed, EggSize egg, int incub, double hp, double dmg) {
        ALL.put(id, new DinoSpecies(id, clade, len, h, w, eye, hatch, speed, egg, incub, hp, dmg));
    }

    public static DinoSpecies get(String id) {
        DinoSpecies s = ALL.get(id);
        return s != null ? s : ALL.get("velociraptor");
    }

    public static boolean exists(String id) {
        return ALL.containsKey(id);
    }

    public static Iterable<DinoSpecies> all() {
        return ALL.values();
    }

    public float width() {
        return (float) widthM;
    }

    public float height() {
        return (float) heightM;
    }

    public float eyeHeight() {
        return (float) (heightM * eyeFrac);
    }

    /**
     * Size of a fresh hatchling relative to the adult (hitbox and model). Real ratio from the hatchling length,
     * but never smaller than 0.2 blocks tall (so it can still be seen and clicked) and never above half size.
     */
    public float hatchlingScale() {
        double real = hatchLenM / lengthM;
        double minVisible = 0.2D / heightM;
        return (float) Math.max(0.06D, Math.min(0.5D, Math.max(real, minVisible)));
    }

    /** Attribute movement speed: strolls at {@link #STROLL_MULT}, chases / flees at {@link #RUN_MULT}. */
    public double baseSpeed() {
        return topSpeedMs / SPEED_FACTOR / RUN_MULT;
    }

    /** Step height: a tall animal walks over a block a small one has to jump. */
    public double stepHeight() {
        return Math.max(0.6D, Math.min(2.5D, heightM * 0.3D));
    }

    /** How far the jaws / horns / tail reach beyond the hitbox edge, as an adult. */
    public double attackReach() {
        return Math.max(Math.sqrt(2.04D) - 0.6D, (lengthM - widthM) * 0.5D * 0.6D);
    }

    /** Ticks from hatchling to adult: one Minecraft day for a raptor, about six for a brachiosaurus. */
    public int ticksToAdult() {
        return (int) (18000 + 11500 * heightM);
    }
}
