package com.ingen.ingengenes.entity;

import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.lab.GeneAnimal;

import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/** 2.0.74: what a living animal does beyond walking, eating and breeding. An animal without an entry keeps the plain goals of 2.0.19. */
public final class LivingHabits {
    /** Where a pastime can happen. */
    public enum Place { ANY, GRASS, EARTH, WATER, LEAVES, WALLOW }

    /** How two of a kind stand when they measure their strength: not at all, side by side head to tail, or face to face. */
    public enum Spar { NONE, SIDE, FACE }

    /** A pastime: pose (DinoAnimations.ACT_*), length in ticks (a whole number of turns of its clip), how often it is picked, where. */
    public record Pastime(int act, int ticks, int weight, Place place) {}

    private static final Map<GeneAnimal, LivingHabits> ALL = new EnumMap<>(GeneAnimal.class);
    private static final LivingHabits PLAIN = new LivingHabits();

    /** Things it does on its own while nothing is going on. */
    public List<Pastime> pastimes = List.of();
    /** Ticks from the start of the attack clip until the blow lands. */
    public int hitTicks = 5;
    /** Speed of its charge relative to its walk. */
    public double charge = 1.4D;
    /** Speed at which it runs away relative to its walk. */
    public double flee = 1.6D;
    /** Lets an intruder come this close before it threatens; with young ones around the second value counts. 0 = never threatens. */
    public double warnRange;
    public double warnRangeYoung;
    /** Length of the threat in ticks; whoever is still inside two thirds of the range after it is attacked. */
    public int warnTicks = 80;
    /** The whole herd comes to help. */
    public boolean herdDefends;
    /** Remembers for life who hurt it or one of its herd, and forgives after being fed. */
    public boolean remembers;
    /** Sleeps on its feet for part of the night. */
    public boolean sleeps;
    /** Runs from whoever hurts it, but first strikes one who stands close; never gives chase. */
    public boolean timid;
    /** Sees badly: a player who stands still or sneaks is not noticed beyond arm's reach, and whoever freezes during the threat is left alone. */
    public boolean dimSighted;
    /** How far its blow reaches from the middle of the body (blocks, female); it stops there instead of walking into the target. 0 = the vanilla reach. */
    public double reach;
    /** Charges in a straight line from a distance (LivingChargeGoal): it cannot turn, so a step aside is enough. */
    public boolean rams;
    /** Race that loses its temper in half the time; null = none. */
    public com.ingen.ingengenes.genetics.DinoVariant hotRace;
    /** Friendly fights between adult males, at this distance from middle to middle (blocks, adult male), blows of the clip at these ticks. */
    public Spar spar = Spar.NONE;
    public double sparGap;
    public int[] sparHits = {};
    public double stepHeight = 0.6D;
    public double knockback;
    public double steadiness;

    private LivingHabits() {}

    static {
        LivingHabits e = put(GeneAnimal.ELEPHANT);
        e.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 224, 6, Place.GRASS), new Pastime(DinoAnimations.ACT_DUSTBATH, 200, 3, Place.EARTH),
                new Pastime(DinoAnimations.ACT_DRINK, 200, 6, Place.WATER), new Pastime(DinoAnimations.ACT_ALERT, 100, 2, Place.ANY));
        e.hitTicks = 9;
        e.charge = 2.0D;
        e.warnRange = 5.0D;
        e.warnRangeYoung = 9.0D;
        e.herdDefends = true;
        e.remembers = true;
        e.sleeps = true;
        e.stepHeight = 1.1D;
        e.knockback = 1.6D;
        e.steadiness = 0.9D;

        LivingHabits g = put(GeneAnimal.GIRAFFE);
        g.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 224, 8, Place.LEAVES), new Pastime(DinoAnimations.ACT_DRINK, 200, 6, Place.WATER),
                new Pastime(DinoAnimations.ACT_ALERT, 100, 2, Place.ANY), new Pastime(DinoAnimations.ACT_REST, 480, 1, Place.GRASS));
        g.hitTicks = 9;
        g.charge = 1.8D;
        g.flee = 2.6D;
        g.warnRangeYoung = 6.0D;
        g.warnTicks = 60;
        g.timid = true;
        g.spar = Spar.SIDE;
        g.sparGap = 1.75D;
        g.sparHits = new int[] {32, 74};
        g.sleeps = true;
        g.stepHeight = 1.1D;
        g.knockback = 1.2D;
    }

    static {
        LivingHabits r = put(GeneAnimal.RHINOCEROS);
        r.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 224, 8, Place.GRASS), new Pastime(DinoAnimations.ACT_DUSTBATH, 160, 6, Place.WALLOW),
                new Pastime(DinoAnimations.ACT_DRINK, 200, 5, Place.WATER), new Pastime(DinoAnimations.ACT_ALERT, 100, 2, Place.ANY),
                new Pastime(DinoAnimations.ACT_REST, 320, 1, Place.GRASS));
        r.hitTicks = 8;
        r.charge = 2.1D;
        r.reach = 3.0D;
        r.warnRange = 7.0D;
        r.warnRangeYoung = 10.0D;
        r.warnTicks = 80;
        r.hotRace = com.ingen.ingengenes.genetics.DinoVariant.FOREST_130001;
        r.dimSighted = true;
        r.rams = true;
        r.spar = Spar.FACE;
        r.sparGap = 5.6D;
        r.sparHits = new int[] {19, 73};
        r.sleeps = true;
        r.stepHeight = 1.1D;
        r.knockback = 1.5D;
        r.steadiness = 0.8D;
    }

    private static LivingHabits put(GeneAnimal animal) {
        LivingHabits h = new LivingHabits();
        ALL.put(animal, h);
        return h;
    }

    public static LivingHabits of(GeneAnimal animal) {
        return ALL.getOrDefault(animal, PLAIN);
    }
}
