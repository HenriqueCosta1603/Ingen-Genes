package com.ingen.ingengenes.entity;

import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.lab.GeneAnimal;

import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/** 2.0.74: what a living animal does beyond walking, eating and breeding. An animal without an entry keeps the plain goals of 2.0.19. */
public final class LivingHabits {
    /** Where a pastime can happen. */
    public enum Place { ANY, GRASS, EARTH, WATER }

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
