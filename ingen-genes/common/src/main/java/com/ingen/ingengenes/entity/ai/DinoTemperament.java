package com.ingen.ingengenes.entity.ai;

import net.minecraft.world.level.Level;

import java.util.HashMap;
import java.util.Map;

/**
 * 2.0.23: how each species lives, from fossil evidence and living relatives (see the guide chapter "Behaviour").
 * Diet, social life, hunting style, daily rhythm (scleral-ring studies: raptors and microraptor nocturnal, big
 * herbivores cathemeral), curiosity and playfulness (0-100) and what it does when threatened.
 */
public record DinoTemperament(Diet diet, Social social, Hunt hunt, Activity activity, int curiosity, int playfulness,
                              Defense defense) {

    public enum Diet { CARNIVORE, PISCIVORE, OMNIVORE, HERBIVORE }

    public enum Social { SOLITARY, PAIR, PACK, HERD }

    /** AMBUSH: creeps up crouched and bursts; PURSUIT: long chase; PACK: flanks with the pack; FISHER: fish. */
    public enum Hunt { NONE, AMBUSH, PURSUIT, PACK, FISHER }

    public enum Activity { DIURNAL, NOCTURNAL, CATHEMERAL }

    /** FLEE: runs (and makes the herd run); STAND: faces the threat and charges; FIGHT: predators. */
    public enum Defense { FLEE, STAND, FIGHT }

    private static final Map<String, DinoTemperament> ALL = new HashMap<>();
    private static final DinoTemperament DEFAULT =
            new DinoTemperament(Diet.HERBIVORE, Social.SOLITARY, Hunt.NONE, Activity.DIURNAL, 40, 30, Defense.STAND);

    static {
        //   species               diet             social           hunt          activity             cur  play defense
        put("velociraptor",       Diet.CARNIVORE,  Social.PACK,     Hunt.PACK,    Activity.NOCTURNAL,  85, 60, Defense.FIGHT);
        put("deinonychus",        Diet.CARNIVORE,  Social.PACK,     Hunt.PACK,    Activity.CATHEMERAL, 70, 55, Defense.FIGHT);
        put("compsognathus",      Diet.CARNIVORE,  Social.PACK,     Hunt.PACK,    Activity.CATHEMERAL, 90, 70, Defense.FLEE);
        put("microraptor",        Diet.CARNIVORE,  Social.SOLITARY, Hunt.AMBUSH,  Activity.NOCTURNAL,  75, 50, Defense.FIGHT);
        put("dilophosaurus",      Diet.CARNIVORE,  Social.PAIR,     Hunt.AMBUSH,  Activity.CATHEMERAL, 50, 30, Defense.FIGHT);
        put("tyrannosaurus",      Diet.CARNIVORE,  Social.SOLITARY, Hunt.AMBUSH,  Activity.DIURNAL,    40, 25, Defense.FIGHT);
        put("allosaurus",         Diet.CARNIVORE,  Social.SOLITARY, Hunt.AMBUSH,  Activity.DIURNAL,    45, 30, Defense.FIGHT);
        put("carnotaurus",        Diet.CARNIVORE,  Social.SOLITARY, Hunt.PURSUIT, Activity.DIURNAL,    45, 30, Defense.FIGHT);
        put("spinosaurus",        Diet.PISCIVORE,  Social.SOLITARY, Hunt.FISHER,  Activity.DIURNAL,    40, 20, Defense.FIGHT);
        put("baryonyx",           Diet.PISCIVORE,  Social.SOLITARY, Hunt.FISHER,  Activity.CATHEMERAL, 45, 25, Defense.FIGHT);
        put("dimorphodon",        Diet.PISCIVORE,  Social.HERD,     Hunt.FISHER,  Activity.DIURNAL,    60, 40, Defense.FLEE);
        put("pteranodon",         Diet.PISCIVORE,  Social.HERD,     Hunt.FISHER,  Activity.DIURNAL,    45, 35, Defense.FLEE);
        put("gallimimus",         Diet.OMNIVORE,   Social.HERD,     Hunt.NONE,    Activity.DIURNAL,    65, 50, Defense.FLEE);
        put("oviraptor",          Diet.OMNIVORE,   Social.PAIR,     Hunt.NONE,    Activity.CATHEMERAL, 75, 45, Defense.FLEE);
        put("triceratops",        Diet.HERBIVORE,  Social.HERD,     Hunt.NONE,    Activity.CATHEMERAL, 35, 35, Defense.STAND);
        put("stegosaurus",        Diet.HERBIVORE,  Social.SOLITARY, Hunt.NONE,    Activity.DIURNAL,    25, 20, Defense.STAND);
        put("ankylosaurus",       Diet.HERBIVORE,  Social.SOLITARY, Hunt.NONE,    Activity.DIURNAL,    25, 15, Defense.STAND);
        put("brachiosaurus",      Diet.HERBIVORE,  Social.HERD,     Hunt.NONE,    Activity.CATHEMERAL, 30, 20, Defense.FLEE);
        put("diplodocus",         Diet.HERBIVORE,  Social.HERD,     Hunt.NONE,    Activity.CATHEMERAL, 30, 20, Defense.STAND);
        put("parasaurolophus",    Diet.HERBIVORE,  Social.HERD,     Hunt.NONE,    Activity.DIURNAL,    50, 45, Defense.FLEE);
        put("pachycephalosaurus", Diet.HERBIVORE,  Social.HERD,     Hunt.NONE,    Activity.DIURNAL,    55, 60, Defense.STAND);
        put("iguanodon",          Diet.HERBIVORE,  Social.HERD,     Hunt.NONE,    Activity.DIURNAL,    40, 35, Defense.STAND);
        for (com.ingen.ingengenes.entity.NewDinos.NewDino d : com.ingen.ingengenes.entity.NewDinos.all()) {
            put(d.id, d.diet, d.social, d.hunt, d.activity, d.curiosity, d.playfulness, d.defense);
        }
    }

    private static void put(String id, Diet d, Social s, Hunt h, Activity a, int cur, int play, Defense def) {
        ALL.put(id, new DinoTemperament(d, s, h, a, cur, play, def));
    }

    public static DinoTemperament of(String species) {
        return ALL.getOrDefault(species, DEFAULT);
    }

    public boolean hunts() {
        return hunt != Hunt.NONE;
    }

    public boolean groupLiving() {
        return social != Social.SOLITARY;
    }

    public boolean eatsPlants() {
        return diet == Diet.HERBIVORE || diet == Diet.OMNIVORE;
    }

    /** Species whose display is head-down (horns, domes, beaks) instead of jaws-open. */
    public boolean headButter(String species) {
        return diet == Diet.HERBIVORE;
    }

    /** Should this species be asleep right now? Cathemeral animals only sleep the second half of the night. */
    public boolean sleepTime(Level level) { return sleepTime(level.getDayTime() % 24000L); }

    /** The last hour and a half or so before it lies down. */
    public boolean bedtime(Level level) {
        long t = level.getDayTime() % 24000L;
        return !sleepTime(t) && sleepTime((t + 1800L) % 24000L);
    }

    private boolean sleepTime(long t) {
        return switch (activity) {
            case DIURNAL -> t >= 13000L && t < 23000L;
            case NOCTURNAL -> t >= 2000L && t < 11000L;
            case CATHEMERAL -> t >= 18000L && t < 23500L;
        };
    }

    /** Hot midday: diurnal and cathemeral animals like a siesta (rest lying down, or a mud bath). */
    public static boolean midday(Level level) {
        long t = level.getDayTime() % 24000L;
        return t >= 5000L && t < 8000L;
    }
}
