package com.ingen.ingengenes.entity;

import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.lab.GeneAnimal;

import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/** 2.0.74: what a living animal does beyond walking, eating and breeding. An animal without an entry keeps the plain goals of 2.0.19. */
public final class LivingHabits {
    /** Where a pastime can happen. */
    public enum Place { ANY, GRASS, EARTH, WATER, LEAVES, WALLOW, HEIGHT, SUN, HOT }

    /** How two of a kind stand when they measure their strength: not at all, side by side head to tail, or face to face. */
    public enum Spar { NONE, SIDE, FACE }

    /** A pastime: pose (DinoAnimations.ACT_*), length in ticks (a whole number of turns of its clip), how often it is picked, where. */
    public record Pastime(int act, int ticks, int weight, Place place) {}

    /** 2.0.77: what a bird does in the air. Speeds in blocks per tick. */
    public static final class Flight {
        /** Circles on still wings; otherwise it beats them most of the time. */
        public boolean soars;
        public double top = 0.45D;
        public double climb = 0.2D;
        /** Height above the ground, and how far it goes in one stretch (blocks). */
        public double height = 8.0D;
        public double range = 18.0D;
        public double circle = 6.0D;
        /** Degrees per tick. */
        public float turn = 7.0F;
        /** Usual time in the air and between two flights (ticks). */
        public int air = 200;
        public int rest = 700;
        /** A player who comes this near without sneaking or food puts it to flight; 0 = none does. */
        public double shy = 6.0D;
        /** The whole group goes up together. */
        public boolean flock;
        /** Share of its landings by day that are on the ground instead of on a tree. */
        public float ground = 0.4F;
        /** Swims, so water does not make it take off. */
        public boolean floats;
        /** Lives on nectar: stands still in the air before flowers, or before a hand that holds one (LivingFlyGoal). */
        public boolean hovers;
        /** What it strikes from above, and from how far it sees it; null = nothing. */
        public java.util.function.Predicate<net.minecraft.world.entity.LivingEntity> swoops;
        public double sight = 24.0D;
        /** Eats from dead bodies and meat that lies about: circles over it until nobody is near, then comes down (LivingFlyGoal). */
        public boolean scavenges;
        /** Finds it by the smell, also under trees. */
        public com.ingen.ingengenes.genetics.DinoVariant smells;
        /** Ticks of its takeoff clip before the feet leave the ground, and from one wing beat to the next; the sound of them. */
        public int crouch = 4;
        public int beat = 6;
        public float loud = 0.3F;
        public float pitch = 1.0F;
    }

    /** 2.0.78: how it moves under water (LivingDiveGoal). Speeds in blocks per tick. */
    public static final class Dive {
        public double cruise = 0.1D;
        public double burst = 0.28D;
        /** Share of its speed that turns to the new way each tick. */
        public double turn = 0.14D;
        /** How far below the surface it goes (blocks), how long it holds its breath, how long it stays in (ticks). */
        public double deep = 8.0D;
        public int air = 300;
        public int stay = 500;
        /** Feels over the bottom with its bill and shovels its food out of the mud. */
        public boolean grubs;
        /** Never comes up: creeps over the bottom and lives in a den (LivingSeabedGoal). */
        public boolean seabed;
        /** 2.0.78, mantis shrimp: a burrow in loose ground, a club that hits like a bullet (LivingClubGoal). */
        public boolean clubs;
        /** 2.0.78, leaf slug: lives on light and the green of algae (LivingLeafSlugGoal). */
        public boolean leaf;
        /** 2.0.78, jellyfish: beats, sinks, swallows what sticks to it (LivingDriftGoal). */
        public boolean drifts;
        /** Flashes when it is touched and shines in ultraviolet light. */
        public boolean glows;
        /** Immortal jelly: what should kill it only sends it back to the bottom, to grow up again (GeneAnimalEntity.polyp). */
        public boolean restarts;
        /** Squirts ink at whoever hurts it. */
        public boolean inks;
        /** Out of the water one unit of its breath lasts this many ticks (300 units; a fish: 1). */
        public int dry = 1;
        /** Leaps out of the water while it swims. */
        public boolean leaps;
        public java.util.function.Predicate<net.minecraft.world.entity.LivingEntity> prey;
        /** 2.0.78, LivingFinGoal: degrees it can turn in a tick while it cruises, and how far its mouth is from its middle (widths of its body). */
        public float yaw = 6.0F;
        public double nose = 1.0D;
        /** Has to swim on to breathe; otherwise it stands still now and then. */
        public boolean ram;
        /** Keeps to others of its kind within so many blocks. */
        public double school;
        /** A large hunter: smells wounds, comes from below, threatens whoever crowds it. */
        public boolean blood;
        /** Often swims so high that its back fin cuts the surface. */
        public boolean patrols;
        /** How far it sees its prey (blocks). */
        public double sight = 12.0D;
        /** 2.0.78, electric eel: strength of its discharge (damage close by, 0 = none). It makes hidden prey twitch, stuns it, bends round strong prey and leaps at whoever hurts it. */
        public float volts;
        /** Has to come up for air every so many ticks (0 = breathes water). */
        public int gulps;
        /** Rests on the ground while the sun shines, or by night when it is an animal of the day. */
        public boolean rests;
        /** 2.0.78, danios: when one is hurt all the others of the school dart away, sink and keep still. */
        public boolean alarm;
        /** At first light the males court. */
        public boolean courts;
        /** Feeds along the ground, head down. */
        public boolean grazes;
        /** Its wounds close by themselves, slowly. */
        public boolean mends;
        /** Turned over by a calm hand it goes limp (GeneAnimalEntity.limp). */
        public boolean limps;
        /** Added to the square of the distance at which it bites. */
        public double bite;
    }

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
    /** What it hunts (LivingHuntGoal); null = nothing. */
    public java.util.function.Predicate<net.minecraft.world.entity.LivingEntity> prey;
    /** Top speed of a hunt relative to its walk, and how many ticks it can keep that up. */
    public double sprint = 2.0D;
    public int breath = 160;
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
    /** Lives in a pack with a burrow: one stands guard on a high place, its bark sends all of them under the ground, where they also spend the night (LivingBurrowGoal). */
    public boolean burrows;
    /** Speed of its walk relative to the attribute; short legs cannot follow the usual pace. */
    public double pace = 1.0D;
    /** Small dangerous creatures it goes for on sight, together with its pack; null = none. */
    public java.util.function.Predicate<net.minecraft.world.entity.LivingEntity> mobs;
    /** Poison does nothing to it. */
    public boolean venomProof;
    /** Ticks of poison in its bite (snakes); 0 = none. Whoever mobs snakes knows them by this. */
    public int venom;
    /** The male has a poisonous spur: it does not kill whoever is bigger, but it hurts for this many ticks. */
    public int spur;
    /** Spits venom into the eyes of whoever does not heed the threat, up to this many blocks (LivingSpitGoal); 0 = never. */
    public double spits;
    /** Small animals it bites and swallows whole (LivingSwallowGoal); null = none. */
    public java.util.function.Predicate<net.minecraft.world.entity.LivingEntity> swallows;
    /** Prey it seizes and crushes in its coils before it swallows it (LivingSqueezeGoal); such a meal lasts for days, and the belly shows it. null = none. */
    public java.util.function.Predicate<net.minecraft.world.entity.LivingEntity> squeezes;
    /** The mother lies round her eggs, warms them and bites whoever comes near, until they hatch (LivingBroodGoal). */
    public boolean broods;
    /** Rattles at whoever comes near, large grazers too, and holds its ground: it bites only who comes within reach, and never runs or follows. */
    public boolean rattles;
    /** Feels the warmth of a body: neither sneaking nor an invisibility potion hides anyone from it, but the cold undead go unnoticed. */
    public boolean feelsHeat;
    /** Its colours follow its mood and the warmth of the day; keeping still it takes on the shade of what it sits on (GeneAnimalEntity.mood). */
    public boolean moods;
    /** Climbs up the trunks of trees and stays there for a while (LivingTrunkGoal). */
    public boolean climbs;
    /** Only this race climbs; null = all of them. How far its body reaches up the trunk from its middle (blocks, female). */
    public com.ingen.ingengenes.genetics.DinoVariant climber;
    public double climbLength = 0.35D;
    /** Rolls into a ball instead of running away: hardly a blow gets through, and whoever strikes it cuts himself (LivingCurlGoal). */
    public boolean rollsUp;
    /** The mother carries her young on the base of the tail (same as the pouch, but by day as well). */
    public boolean ridesTail;
    /** Skin between its paws: blocks it gets ahead for every block it loses, from tree to tree (LivingGlideGoal); 0 = none. */
    public double glides;
    /** One mate for life (LivingPairGoal). */
    public boolean pairs;
    /** Lives in a colony with one queen: digs in a chain, sleeps in a heap (LivingColonyGoal). */
    public boolean colony;
    /** Lives in stale air and feels no sting and no burning: 18 minutes without a breath, and no harm from a wall, thorns or stings (naked mole-rat). */
    public boolean airless;
    /** Runs into the grass before a hunter and lies flat there (LivingHideGoal). */
    public boolean hides;
    /** Travels under the turf and throws up molehills (LivingTunnelGoal). */
    public boolean tunnels;
    /** Smells and feels its food under water as well: blows bubbles and draws them in again. */
    public boolean bubbles;
    /** Sleeps by day. */
    public boolean nocturnal;
    /** Shoots its tongue at insects, and at food in the hand of a player, from this far (blocks from the middle of the body, female); 0 = never (LivingTongueGoal). */
    public double tongue;
    /** Travels in leaps: speed relative to its walk at which it follows, and now and then moves on, instead of creeping along; 0 = no (kangaroo). */
    public double hops;
    /** Picks up things from the ground and gives them to the player who feeds it (LivingCollectGoal). */
    public boolean collects;
    /** Comes running to food thrown on the ground, the whole flock, and picks it up (LivingCollectGoal). */
    public boolean pecks;
    /** Poison in its skin (SkinPoison), as long as it finds wild ants to eat; those born in captivity have none. */
    public boolean skinPoison;
    /** It is the father who carries the young, and he lets them go at the water. */
    public boolean fatherCarries;
    /** Sleeps by day upside down under a leaf, and is hard to see there; the father keeps the eggs on the leaf until they hatch (LivingLeafGoal). */
    public boolean hangs;
    /** Only the males call, in the rain as well (frogs); a nocturnal one does it by night. */
    public boolean croaks;
    /** The male bows and turns before the females (LivingCourtGoal). */
    public boolean courts;
    /** The male carries some of the food he finds to a female (LivingCollectGoal). */
    public boolean feedsMate;
    /** Sings by day, and the neighbours answer (GeneAnimalEntity.sing). */
    public boolean sings;
    /** The male fights his own reflection in glass (LivingMirrorGoal). */
    public boolean fightsMirror;
    /** Comes to where a player digs in the ground, or a pig, and picks up the worms (robin). */
    public boolean gleans;
    /** Tips over in the water to feed from the bottom, and is on it most of the day (LivingSwimGoal). */
    public boolean dabbles;
    /** The young follow their mother in single file (LivingTrailGoal). */
    public boolean trails;
    /** Sings at night as well, where a lamp shines (robin). */
    public boolean singsByLamp;
    /** Mothers carry their small young in a pouch (GeneAnimalEntity.takeIn). */
    public boolean pouch;
    /** When one is hurt the nearest other stamps on the ground, and all of them make off. */
    public boolean stamps;
    /** Tears open bees' nests for the honey (LivingRaidGoal); stings do nothing to it. */
    public boolean raidsHives;
    /** Fishes from the bank (LivingFishGoal): how far its nose is then in front of the middle of the body (blocks, female); 0 = never. */
    public double fishes;
    /** Rubs its back on the trunks of trees (LivingRubGoal). */
    public boolean rubs;
    /** Where it snows it sleeps for days on end, and its wounds heal (LivingSleepGoal). */
    public boolean hibernates;
    /** Gnaws through the trunks of small trees (LivingGnawGoal): how far its nose is then in front of the middle of the body (blocks, female); 0 = never. */
    public double gnaws;
    /** At home in the water (LivingSwimGoal): how deep it lies in it (blocks, female), and flees into it; 0 = no. */
    public double swims;
    /** Swims under water (LivingDiveGoal); null = only on the surface. */
    public Dive dive;
    /** Slides on its belly over snow and ice, this fast relative to its walk (LivingSlideGoal); 0 = no. */
    public double slides;
    /** The male brings a pebble to a female (LivingPebbleGoal). */
    public boolean pebbles;
    /** Runs upright over the water this far before it sinks (LivingSkimGoal, blocks; the young go much farther), and lies on the bottom while danger is near; 0 = no. */
    public double skims;
    /** Armour points of a thick hide. */
    public double hide;
    /** Badly hurt it lets go a stinking cloud: whoever stands near feels sick, monsters run. */
    public boolean stinks;
    /** Turns its rear to the enemy and sprays musk this far (LivingSprayGoal, blocks); 0 = never. */
    public double sprays;
    /** Covered with quills: turns its rear to the enemy and runs backwards into whoever stands this near (LivingQuillGoal, blocks from skin to skin); whoever bites it is pricked too. 0 = none. */
    public double quills;
    /** How it flies (LivingFlyGoal); null = it does not. */
    public Flight flight;
    /** Brings up its last meal over whoever hurts it. */
    public boolean vomits;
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

    static {
        LivingHabits c = put(GeneAnimal.CHEETAH);
        c.pastimes = List.of(new Pastime(DinoAnimations.ACT_WATCH, 480, 8, Place.HEIGHT), new Pastime(DinoAnimations.ACT_WATCH, 160, 2, Place.GRASS),
                new Pastime(DinoAnimations.ACT_REST, 480, 4, Place.ANY), new Pastime(DinoAnimations.ACT_DRINK, 216, 5, Place.WATER), new Pastime(DinoAnimations.ACT_ALERT, 80, 2, Place.ANY));
        c.hitTicks = 6;
        c.charge = 1.9D;
        c.flee = 2.4D;
        c.warnRangeYoung = 6.0D;
        c.warnTicks = 48;
        c.timid = true;
        c.prey = e -> (e instanceof net.minecraft.world.entity.animal.Rabbit || e instanceof net.minecraft.world.entity.animal.Chicken
                || e instanceof net.minecraft.world.entity.animal.Sheep || e instanceof net.minecraft.world.entity.animal.goat.Goat) && !e.hasCustomName();
        c.sprint = 2.9D;
        c.breath = 160;
        c.sleeps = true;
        c.stepHeight = 1.0D;
    }

    static {
        LivingHabits m = put(GeneAnimal.MEERKAT);
        m.pastimes = List.of(new Pastime(DinoAnimations.ACT_WATCH, 640, 10, Place.HEIGHT), new Pastime(DinoAnimations.ACT_WATCH, 160, 2, Place.ANY),
                new Pastime(DinoAnimations.ACT_DIG, 320, 8, Place.EARTH), new Pastime(DinoAnimations.ACT_BASK, 480, 14, Place.SUN),
                new Pastime(DinoAnimations.ACT_DRINK, 180, 2, Place.WATER), new Pastime(DinoAnimations.ACT_REST, 320, 1, Place.ANY));
        m.hitTicks = 5;
        m.pace = 0.55D;
        m.charge = 1.3D;
        m.flee = 1.5D;
        m.burrows = true;
        m.sleeps = true;
        m.venomProof = true;
        m.mobs = e -> viper(e) || e instanceof net.minecraft.world.entity.monster.Silverfish || e instanceof net.minecraft.world.entity.monster.Endermite
                || e instanceof net.minecraft.world.entity.monster.CaveSpider;
        m.stepHeight = 1.0D;
    }

    static {
        LivingHabits h = put(GeneAnimal.HONEY_BADGER);
        h.pastimes = List.of(new Pastime(DinoAnimations.ACT_DIG, 320, 8, Place.EARTH), new Pastime(DinoAnimations.ACT_DRINK, 180, 3, Place.WATER),
                new Pastime(DinoAnimations.ACT_ALERT, 80, 2, Place.ANY), new Pastime(DinoAnimations.ACT_REST, 480, 2, Place.ANY));
        h.hitTicks = 7;
        h.pace = 0.8D;
        h.charge = 1.6D;
        h.warnRange = 3.0D;
        h.warnRangeYoung = 7.0D;
        h.warnTicks = 48;
        h.sleeps = true;
        h.venomProof = true;
        h.raidsHives = true;
        h.stinks = true;
        h.hide = 8.0D;
        h.mobs = e -> viper(e) || e instanceof net.minecraft.world.entity.monster.Silverfish || e instanceof net.minecraft.world.entity.monster.Endermite
                || e instanceof net.minecraft.world.entity.monster.CaveSpider;
        h.stepHeight = 1.0D;
        h.knockback = 0.4D;
        h.steadiness = 0.7D;
    }

    /** A snake whose bite is dangerous. */
    private static boolean viper(net.minecraft.world.entity.LivingEntity e) {
        return e instanceof GeneAnimalEntity g && of(g.kind()).venom > 0;
    }

    static {
        LivingHabits n = put(GeneAnimal.SPITTING_COBRA);
        n.pastimes = List.of(new Pastime(DinoAnimations.ACT_REST, 640, 5, Place.ANY), new Pastime(DinoAnimations.ACT_BASK, 480, 6, Place.SUN),
                new Pastime(DinoAnimations.ACT_ALERT, 80, 2, Place.ANY), new Pastime(DinoAnimations.ACT_DRINK, 120, 2, Place.WATER));
        n.hitTicks = 7;
        n.charge = 1.0D;
        n.flee = 1.1D;
        n.warnRange = 6.0D;
        n.warnRangeYoung = 6.0D;
        n.warnTicks = 60;
        n.timid = true;
        n.venom = 160;
        n.spits = 5.5D;
        n.venomProof = true;
        n.pace = 0.6D;
        n.swallows = e -> e instanceof net.minecraft.world.entity.animal.Rabbit || e instanceof net.minecraft.world.entity.animal.frog.Frog
                || e instanceof net.minecraft.world.entity.animal.Chicken c && c.isBaby() || e instanceof GeneAnimalEntity g && g.kind() == GeneAnimal.GECKO;
    }

    static {
        LivingHabits r = put(GeneAnimal.RATTLESNAKE);
        r.pastimes = List.of(new Pastime(DinoAnimations.ACT_REST, 640, 7, Place.ANY), new Pastime(DinoAnimations.ACT_BASK, 480, 5, Place.SUN),
                new Pastime(DinoAnimations.ACT_ALERT, 80, 1, Place.ANY), new Pastime(DinoAnimations.ACT_DRINK, 120, 2, Place.WATER));
        r.hitTicks = 6;
        r.charge = 1.0D;
        r.flee = 1.1D;
        r.warnRange = 5.0D;
        r.warnRangeYoung = 5.0D;
        r.timid = true;
        r.rattles = true;
        r.feelsHeat = true;
        r.venom = 200;
        r.venomProof = true;
        r.pace = 0.55D;
        r.swallows = e -> e instanceof net.minecraft.world.entity.animal.Rabbit || e instanceof net.minecraft.world.entity.animal.Chicken c && c.isBaby()
                || e instanceof GeneAnimalEntity g && g.kind() == GeneAnimal.GECKO;
    }

    static {
        LivingHabits c = put(GeneAnimal.CHAMELEON);
        c.pastimes = List.of(new Pastime(DinoAnimations.ACT_BASK, 480, 8, Place.SUN), new Pastime(DinoAnimations.ACT_REST, 480, 3, Place.ANY),
                new Pastime(DinoAnimations.ACT_ALERT, 160, 4, Place.ANY));
        c.hitTicks = 6;
        c.pace = 0.4D;
        c.charge = 0.6D;
        c.flee = 0.75D;
        c.timid = true;
        c.sleeps = true;
        c.moods = true;
        c.climbs = true;
        c.tongue = 0.5D;
        c.spar = Spar.SIDE;
        c.sparGap = 0.45D;
    }

    static {
        LivingHabits k = put(GeneAnimal.KANGAROO);
        k.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 280, 10, Place.GRASS), new Pastime(DinoAnimations.ACT_LICK, 240, 8, Place.HOT),
                new Pastime(DinoAnimations.ACT_REST, 640, 4, Place.ANY), new Pastime(DinoAnimations.ACT_DRINK, 180, 4, Place.WATER), new Pastime(DinoAnimations.ACT_ALERT, 160, 3, Place.ANY));
        k.hitTicks = 9;
        k.pace = 0.7D;
        k.hops = 1.5D;
        k.charge = 1.6D;
        k.flee = 2.2D;
        k.timid = true;
        k.reach = 1.3D;
        k.pouch = true;
        k.stamps = true;
        k.sleeps = true;
        k.spar = Spar.FACE;
        k.sparGap = 0.85D;
        k.sparHits = new int[]{9, 19, 29, 69};
        k.stepHeight = 1.1D;
        k.knockback = 1.6D;
    }

    static {
        LivingHabits p = put(GeneAnimal.PANGOLIN);
        p.pastimes = List.of(new Pastime(DinoAnimations.ACT_DIG, 320, 12, Place.EARTH), new Pastime(DinoAnimations.ACT_ALERT, 160, 4, Place.ANY),
                new Pastime(DinoAnimations.ACT_DRINK, 180, 3, Place.WATER));
        p.pace = 0.5D;
        p.flee = 0.75D;
        p.hide = 4.0D;
        p.rollsUp = true;
        p.pouch = true;
        p.ridesTail = true;
        p.climbs = true;
        p.climber = com.ingen.ingengenes.genetics.DinoVariant.FOREST_130001;
        p.climbLength = 1.0D;
        p.tongue = 0.62D;
        p.sleeps = true;
        p.nocturnal = true;
        p.venomProof = true;
        p.stepHeight = 1.0D;
        p.steadiness = 0.6D;
    }

    static {
        LivingHabits b = put(GeneAnimal.BROWN_BEAR);
        b.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 240, 8, Place.GRASS), new Pastime(DinoAnimations.ACT_DIG, 320, 5, Place.EARTH),
                new Pastime(DinoAnimations.ACT_WATCH, 160, 3, Place.ANY), new Pastime(DinoAnimations.ACT_DRINK, 180, 3, Place.WATER), new Pastime(DinoAnimations.ACT_REST, 480, 3, Place.ANY));
        b.hitTicks = 10;
        b.pace = 0.8D;
        b.charge = 2.0D;
        b.reach = 1.9D;
        b.warnRange = 5.0D;
        b.warnRangeYoung = 11.0D;
        b.warnTicks = 80;
        b.raidsHives = true;
        b.fishes = 1.55D;
        b.rubs = true;
        b.hibernates = true;
        b.sleeps = true;
        b.hide = 4.0D;
        b.stepHeight = 1.1D;
        b.knockback = 1.2D;
        b.steadiness = 0.7D;
    }

    static {
        LivingHabits b = put(GeneAnimal.BEAVER);
        b.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 240, 6, Place.GRASS), new Pastime(DinoAnimations.ACT_GROOM, 240, 6, Place.ANY),
                new Pastime(DinoAnimations.ACT_DIG, 160, 2, Place.EARTH), new Pastime(DinoAnimations.ACT_ALERT, 80, 2, Place.ANY), new Pastime(DinoAnimations.ACT_REST, 480, 1, Place.ANY));
        b.hitTicks = 7;
        b.pace = 0.42D;
        b.charge = 0.9D;
        b.flee = 0.95D;
        b.warnRangeYoung = 4.0D;
        b.warnTicks = 48;
        b.timid = true;
        b.stamps = true;
        b.gnaws = 0.46D;
        b.swims = 0.42D;
        b.sleeps = true;
        b.nocturnal = true;
        b.stepHeight = 1.0D;
    }

    static {
        LivingHabits k = put(GeneAnimal.SKUNK);
        k.pastimes = List.of(new Pastime(DinoAnimations.ACT_DIG, 320, 8, Place.EARTH), new Pastime(DinoAnimations.ACT_EAT, 160, 3, Place.GRASS),
                new Pastime(DinoAnimations.ACT_DRINK, 120, 2, Place.WATER), new Pastime(DinoAnimations.ACT_ALERT, 80, 2, Place.ANY), new Pastime(DinoAnimations.ACT_REST, 480, 1, Place.ANY));
        k.hitTicks = 7;
        k.pace = 0.42D;
        k.charge = 0.8D;
        k.flee = 0.85D;
        k.warnRange = 3.2D;
        k.warnRangeYoung = 5.0D;
        k.warnTicks = 64;
        k.timid = true;
        k.sprays = 4.5D;
        k.mobs = e -> e instanceof net.minecraft.world.entity.monster.Silverfish || e instanceof net.minecraft.world.entity.monster.Endermite;
        k.sleeps = true;
        k.nocturnal = true;
        k.stepHeight = 1.0D;
    }

    static {
        LivingHabits p = put(GeneAnimal.PORCUPINE);
        p.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 240, 8, Place.GRASS), new Pastime(DinoAnimations.ACT_DIG, 240, 4, Place.EARTH),
                new Pastime(DinoAnimations.ACT_DRINK, 120, 2, Place.WATER), new Pastime(DinoAnimations.ACT_ALERT, 80, 2, Place.ANY), new Pastime(DinoAnimations.ACT_REST, 480, 2, Place.ANY));
        p.hitTicks = 6;
        p.pace = 0.5D;
        p.charge = 0.9D;
        p.flee = 0.9D;
        p.warnRange = 3.0D;
        p.warnRangeYoung = 5.0D;
        p.warnTicks = 60;
        p.quills = 1.8D;
        p.climbs = true;
        p.climber = com.ingen.ingengenes.genetics.DinoVariant.FOREST_130001;
        p.climbLength = 0.7D;
        p.sleeps = true;
        p.nocturnal = true;
        p.stepHeight = 1.0D;
        p.steadiness = 0.4D;
    }

    static {
        LivingHabits a = put(GeneAnimal.GOLDEN_EAGLE);
        a.pastimes = List.of(new Pastime(DinoAnimations.ACT_ALERT, 176, 5, Place.ANY), new Pastime(DinoAnimations.ACT_DRINK, 132, 2, Place.WATER), new Pastime(DinoAnimations.ACT_REST, 552, 4, Place.ANY));
        a.pace = 0.5D;
        a.flee = 1.4D;
        a.sleeps = true;
        a.stepHeight = 1.0D;
        a.flight = new Flight();
        a.flight.soars = true;
        a.flight.top = 0.62D;
        a.flight.climb = 0.24D;
        a.flight.height = 18.0D;
        a.flight.range = 36.0D;
        a.flight.circle = 9.0D;
        a.flight.turn = 5.0F;
        a.flight.air = 900;
        a.flight.rest = 900;
        a.flight.shy = 9.0D;
        a.flight.ground = 0.08F;
        a.flight.swoops = e -> e instanceof net.minecraft.world.entity.animal.Rabbit || e instanceof net.minecraft.world.entity.animal.Chicken || e instanceof GeneAnimalEntity g && g.kind() == GeneAnimal.MEERKAT
                || e.isBaby() && (e instanceof net.minecraft.world.entity.animal.Fox || e instanceof net.minecraft.world.entity.animal.goat.Goat || e instanceof net.minecraft.world.entity.animal.Sheep);
        a.flight.sight = 56.0D;
        a.flight.crouch = 6;
        a.flight.beat = 12;
        a.flight.loud = 0.5F;
        a.flight.pitch = 0.6F;
    }

    static {
        LivingHabits c = put(GeneAnimal.CROW);
        c.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 144, 6, Place.EARTH), new Pastime(DinoAnimations.ACT_ALERT, 68, 5, Place.ANY), new Pastime(DinoAnimations.ACT_DRINK, 102, 2, Place.WATER), new Pastime(DinoAnimations.ACT_REST, 272, 2, Place.ANY));
        c.pace = 0.5D;
        c.flee = 1.4D;
        c.sleeps = true;
        c.collects = true;
        c.stepHeight = 1.0D;
        c.flight = new Flight();
        c.flight.top = 0.42D;
        c.flight.climb = 0.18D;
        c.flight.height = 9.0D;
        c.flight.range = 22.0D;
        c.flight.turn = 7.0F;
        c.flight.air = 240;
        c.flight.rest = 700;
        c.flight.shy = 4.0D;
        c.flight.flock = true;
        c.flight.ground = 0.5F;
        // several together drive a bird of prey away
        c.flight.swoops = e -> e instanceof GeneAnimalEntity g && (g.kind() == GeneAnimal.GOLDEN_EAGLE || g.kind() == GeneAnimal.OWL) && !g.isBaby()
                && e.level().getEntitiesOfClass(GeneAnimalEntity.class, e.getBoundingBox().inflate(24.0D, 16.0D, 24.0D), o -> o.kind() == GeneAnimal.CROW && !o.isBaby()).size() > 1;
        c.flight.sight = 24.0D;
        c.flight.crouch = 4;
        c.flight.beat = 9;
        c.flight.loud = 0.3F;
        c.flight.pitch = 0.9F;
    }

    static {
        LivingHabits p = put(GeneAnimal.PIGEON);
        p.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 144, 10, Place.ANY), new Pastime(DinoAnimations.ACT_ALERT, 68, 3, Place.ANY), new Pastime(DinoAnimations.ACT_DRINK, 102, 2, Place.WATER), new Pastime(DinoAnimations.ACT_REST, 272, 2, Place.ANY));
        p.pace = 0.5D;
        p.flee = 1.4D;
        p.sleeps = true;
        p.pecks = true;
        p.courts = true;
        p.stepHeight = 1.0D;
        p.flight = new Flight();
        p.flight.top = 0.5D;
        p.flight.climb = 0.24D;
        p.flight.height = 9.0D;
        p.flight.range = 24.0D;
        p.flight.turn = 8.0F;
        p.flight.air = 200;
        p.flight.rest = 800;
        p.flight.shy = 2.5D; // used to people
        p.flight.flock = true;
        p.flight.ground = 0.7F;
        p.flight.crouch = 3;
        p.flight.beat = 5;
        p.flight.loud = 0.45F;
        p.flight.pitch = 1.3F;
    }

    static {
        LivingHabits c = put(GeneAnimal.CARDINAL);
        c.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 144, 6, Place.EARTH), new Pastime(DinoAnimations.ACT_ALERT, 60, 4, Place.ANY), new Pastime(DinoAnimations.ACT_DRINK, 102, 2, Place.WATER), new Pastime(DinoAnimations.ACT_REST, 272, 2, Place.ANY));
        c.pace = 0.6D;
        c.flee = 1.4D;
        c.sleeps = true;
        c.pecks = true;
        c.feedsMate = true;
        c.sings = true;
        c.fightsMirror = true;
        c.stepHeight = 1.0D;
        c.flight = new Flight();
        c.flight.top = 0.4D;
        c.flight.climb = 0.2D;
        c.flight.height = 5.0D;
        c.flight.range = 14.0D;
        c.flight.turn = 9.0F;
        c.flight.air = 100;
        c.flight.rest = 600;
        c.flight.shy = 4.0D;
        c.flight.ground = 0.3F;
        c.flight.crouch = 3;
        c.flight.beat = 4;
        c.flight.loud = 0.2F;
        c.flight.pitch = 1.7F;
    }

    static {
        // robin: looks for worms where somebody digs, sings all year and by lamplight also at night, drives his own picture away
        LivingHabits r = put(GeneAnimal.ROBIN);
        r.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 144, 6, Place.EARTH), new Pastime(DinoAnimations.ACT_ALERT, 60, 5, Place.ANY), new Pastime(DinoAnimations.ACT_DRINK, 102, 2, Place.WATER), new Pastime(DinoAnimations.ACT_REST, 272, 2, Place.ANY));
        r.pace = 0.6D;
        r.flee = 1.4D;
        r.sleeps = true;
        r.pecks = true;
        r.feedsMate = true;
        r.gleans = true;
        r.sings = true;
        r.singsByLamp = true;
        r.fightsMirror = true;
        r.stepHeight = 1.0D;
        r.flight = new Flight();
        r.flight.top = 0.38D;
        r.flight.climb = 0.2D;
        r.flight.height = 4.0D;
        r.flight.range = 11.0D;
        r.flight.turn = 10.0F;
        r.flight.air = 80;
        r.flight.rest = 600;
        r.flight.shy = 2.0D; // the tamest of the small birds
        r.flight.ground = 0.3F;
        r.flight.crouch = 3;
        r.flight.beat = 4;
        r.flight.loud = 0.15F;
        r.flight.pitch = 1.9F;
    }

    static {
        // hummingbird: from flower to flower, still in the air before each one; the male drives every other male away
        LivingHabits h = put(GeneAnimal.HUMMINGBIRD);
        h.pastimes = List.of(new Pastime(DinoAnimations.ACT_ALERT, 60, 6, Place.ANY), new Pastime(DinoAnimations.ACT_REST, 272, 3, Place.ANY));
        h.pace = 0.4D; // its feet are only good for sitting
        h.flee = 1.2D;
        h.sleeps = true;
        h.stepHeight = 0.6D;
        h.flight = new Flight();
        h.flight.hovers = true;
        h.flight.top = 0.5D;
        h.flight.climb = 0.28D;
        h.flight.height = 3.0D;
        h.flight.range = 10.0D;
        h.flight.turn = 20.0F;
        h.flight.air = 500;
        h.flight.rest = 160;
        h.flight.shy = 1.2D;
        h.flight.ground = 0.0F;
        h.flight.crouch = 2;
        h.flight.beat = 20; // the hum lasts a second
        h.flight.loud = 0.35F;
        h.flight.pitch = 1.0F;
    }

    static {
        // glider: asleep by day; at night up a trunk, at the sap for a while, and off through the air to the next one; barks when a hunter comes, sugar brings it to the hand
        LivingHabits g = put(GeneAnimal.GLIDER);
        g.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 160, 5, Place.GRASS), new Pastime(DinoAnimations.ACT_ALERT, 80, 4, Place.ANY), new Pastime(DinoAnimations.ACT_DRINK, 120, 2, Place.WATER));
        g.pace = 0.7D;
        g.flee = 1.5D;
        g.glides = 1.82D;
        g.climbLength = 0.3D;
        g.sleeps = true;
        g.nocturnal = true;
        g.stepHeight = 1.0D;
    }

    static {
        // star-nosed mole: awake by day and night; under the turf, out of a molehill, into the water; never fights, always down a hole
        LivingHabits m = put(GeneAnimal.STAR_NOSED_MOLE);
        m.pastimes = List.of(new Pastime(DinoAnimations.ACT_DIG, 160, 8, Place.EARTH), new Pastime(DinoAnimations.ACT_EAT, 80, 3, Place.GRASS), new Pastime(DinoAnimations.ACT_ALERT, 80, 3, Place.ANY),
                new Pastime(DinoAnimations.ACT_DRINK, 120, 2, Place.WATER), new Pastime(DinoAnimations.ACT_REST, 320, 1, Place.ANY));
        m.pace = 0.5D;
        m.flee = 0.95D;
        m.tunnels = true;
        m.bubbles = true;
        m.swims = 0.06D;
        m.stepHeight = 1.0D;
    }

    static {
        // prairie vole: always two, side by side, combing each other; a hunter sends both into the grass
        LivingHabits v = put(GeneAnimal.PRAIRIE_VOLE);
        v.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 160, 9, Place.GRASS), new Pastime(DinoAnimations.ACT_ALERT, 80, 4, Place.ANY), new Pastime(DinoAnimations.ACT_DIG, 80, 2, Place.EARTH), new Pastime(DinoAnimations.ACT_DRINK, 120, 2, Place.WATER));
        v.pace = 0.55D;
        v.flee = 1.25D;
        v.pairs = true;
        v.hides = true;
        v.pecks = true;
        v.stepHeight = 1.0D;
    }

    static {
        // naked mole-rat: hardly ever alone, always at work, and gone into the ground when somebody comes; it never drinks
        LivingHabits n = put(GeneAnimal.NAKED_MOLE_RAT);
        n.pastimes = List.of(new Pastime(DinoAnimations.ACT_REST, 320, 5, Place.ANY), new Pastime(DinoAnimations.ACT_DIG, 160, 3, Place.EARTH), new Pastime(DinoAnimations.ACT_EAT, 120, 3, Place.EARTH), new Pastime(DinoAnimations.ACT_ALERT, 80, 2, Place.ANY));
        n.pace = 0.5D;
        n.flee = 1.0D;
        n.tunnels = true;
        n.colony = true;
        n.airless = true;
        n.pecks = true;
        n.stepHeight = 1.0D;
    }

    static {
        // basilisk: on the bank in the sun, off over the water at the first fright; females and young sit on trunks over the river
        LivingHabits b = put(GeneAnimal.BASILISK);
        b.pastimes = List.of(new Pastime(DinoAnimations.ACT_BASK, 480, 8, Place.SUN), new Pastime(DinoAnimations.ACT_EAT, 120, 5, Place.GRASS), new Pastime(DinoAnimations.ACT_DRINK, 180, 2, Place.WATER),
                new Pastime(DinoAnimations.ACT_ALERT, 160, 4, Place.ANY), new Pastime(DinoAnimations.ACT_DISPLAY, 144, 3, Place.ANY), new Pastime(DinoAnimations.ACT_REST, 480, 3, Place.ANY));
        b.hitTicks = 6;
        b.pace = 0.5D;
        b.charge = 1.0D;
        b.flee = 1.3D;
        b.timid = true;
        b.sleeps = true;
        b.climbs = true;
        b.swims = 0.075D;
        b.skims = 7.0D;
        b.stepHeight = 1.0D;
    }

    static {
        // dart frog: out by day in its bright coat, leaps about after ants; the males call, wrestle and carry the tadpoles to the water
        LivingHabits f = put(GeneAnimal.DART_FROG);
        f.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 120, 9, Place.ANY), new Pastime(DinoAnimations.ACT_DISPLAY, 144, 3, Place.ANY), new Pastime(DinoAnimations.ACT_ALERT, 160, 3, Place.ANY),
                new Pastime(DinoAnimations.ACT_DRINK, 160, 3, Place.WATER), new Pastime(DinoAnimations.ACT_REST, 320, 2, Place.ANY));
        f.pace = 0.38D;
        f.hops = 0.62D;
        f.flee = 0.85D;
        f.sleeps = true;
        f.climbs = true;
        f.climber = com.ingen.ingengenes.genetics.DinoVariant.FOREST_130001;
        f.climbLength = 0.15D;
        f.tongue = 0.27D;
        f.spar = Spar.FACE;
        f.sparGap = 0.17D;
        f.sings = true;
        f.croaks = true;
        f.skinPoison = true;
        f.pouch = true;
        f.ridesTail = true;
        f.fatherCarries = true;
        f.stepHeight = 1.0D;
    }

    static {
        // glass frog: hangs under a leaf by day, all but invisible; by night it hunts, the males peep from their leaf and guard the eggs
        LivingHabits g = put(GeneAnimal.GLASS_FROG);
        g.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 120, 7, Place.ANY), new Pastime(DinoAnimations.ACT_ALERT, 160, 4, Place.ANY),
                new Pastime(DinoAnimations.ACT_DRINK, 160, 3, Place.WATER), new Pastime(DinoAnimations.ACT_REST, 320, 2, Place.ANY));
        g.pace = 0.36D;
        g.hops = 0.62D;
        g.flee = 0.90D;
        g.sleeps = true;
        g.nocturnal = true;
        g.hangs = true;
        g.tongue = 0.24D;
        g.spar = Spar.FACE;
        g.sparGap = 0.15D;
        g.sings = true;
        g.croaks = true;
        g.stepHeight = 1.0D;
    }

    static {
        // python: lies in wait near the water, crushes what comes by and digests it for days; the mother does not leave her eggs
        LivingHabits p = put(GeneAnimal.PYTHON);
        p.pastimes = List.of(new Pastime(DinoAnimations.ACT_REST, 640, 7, Place.ANY), new Pastime(DinoAnimations.ACT_BASK, 480, 5, Place.SUN),
                new Pastime(DinoAnimations.ACT_ALERT, 160, 3, Place.ANY), new Pastime(DinoAnimations.ACT_DRINK, 120, 2, Place.WATER));
        p.hitTicks = 6;
        p.charge = 1.0D;
        p.flee = 1.1D;
        p.reach = 2.0D;
        p.warnRange = 3.5D;
        p.warnRangeYoung = 5.0D;
        p.warnTicks = 60;
        p.timid = true;
        p.feelsHeat = true;
        p.pace = 0.6D;
        p.swims = 0.12D;
        p.broods = true;
        p.squeezes = e -> e instanceof net.minecraft.world.entity.animal.Rabbit || e instanceof net.minecraft.world.entity.animal.Chicken
                || e.isBaby() && (e instanceof net.minecraft.world.entity.animal.Pig || e instanceof net.minecraft.world.entity.animal.Sheep || e instanceof net.minecraft.world.entity.animal.goat.Goat)
                || e instanceof GeneAnimalEntity g && (g.kind() == GeneAnimal.DUCK || g.kind() == GeneAnimal.PIGEON || g.kind() == GeneAnimal.PRAIRIE_VOLE || g.kind() == GeneAnimal.MEERKAT || g.kind() == GeneAnimal.GLIDER);
        p.stepHeight = 1.0D;
        p.steadiness = 0.4D;
    }

    static {
        // duck: afloat most of the day, head down and tail up; bread brings the whole flock; the ducklings swim behind their mother in a row
        LivingHabits d = put(GeneAnimal.DUCK);
        d.pastimes = List.of(new Pastime(DinoAnimations.ACT_EAT, 100, 5, Place.GRASS), new Pastime(DinoAnimations.ACT_DRINK, 108, 3, Place.WATER), new Pastime(DinoAnimations.ACT_ALERT, 72, 2, Place.ANY), new Pastime(DinoAnimations.ACT_REST, 288, 3, Place.ANY));
        d.pace = 0.6D;
        d.flee = 1.3D;
        d.sleeps = true;
        d.pecks = true;
        d.dabbles = true;
        d.trails = true;
        d.swims = 0.115D;
        d.stepHeight = 1.0D;
        d.flight = new Flight();
        d.flight.top = 0.55D;
        d.flight.climb = 0.22D;
        d.flight.height = 9.0D;
        d.flight.range = 26.0D;
        d.flight.turn = 7.0F;
        d.flight.air = 140;
        d.flight.rest = 1600;
        d.flight.shy = 3.0D;
        d.flight.flock = true;
        d.flight.floats = true;
        d.flight.ground = 1.0F;
        d.flight.crouch = 3;
        d.flight.beat = 4;
        d.flight.loud = 0.4F;
        d.flight.pitch = 1.2F;
    }

    static {
        // platypus: by day in a burrow in the bank; from dusk on it dives, eyes shut, and finds its food in the mud with the bill; the male has a spur
        LivingHabits o = put(GeneAnimal.PLATYPUS);
        o.pastimes = List.of(new Pastime(DinoAnimations.ACT_GROOM, 288, 6, Place.ANY), new Pastime(DinoAnimations.ACT_DIG, 160, 3, Place.EARTH), new Pastime(DinoAnimations.ACT_ALERT, 80, 2, Place.ANY), new Pastime(DinoAnimations.ACT_REST, 320, 1, Place.ANY));
        o.hitTicks = 8;
        o.pace = 0.5D;
        o.charge = 0.9D;
        o.flee = 1.0D;
        o.timid = true;
        o.burrows = true;
        o.nocturnal = true;
        o.spur = 900;
        o.steadiness = 0.8D;
        o.swims = 0.05D;
        o.stepHeight = 1.0D;
        o.dive = new Dive();
        o.dive.cruise = 0.05D;
        o.dive.burst = 0.13D;
        o.dive.turn = 0.12D;
        o.dive.air = 500;
        o.dive.stay = 700;
        o.dive.grubs = true;
        o.dive.prey = e -> e instanceof net.minecraft.world.entity.animal.frog.Tadpole;
    }

    static {
        // shark: never stops, smells blood, comes from below and bursts through the surface; one bite, then it waits; on its back it goes limp
        LivingHabits s = put(GeneAnimal.SHARK);
        s.hitTicks = 8;
        s.dive = new Dive();
        s.dive.cruise = 0.085D;
        s.dive.burst = 0.52D;
        s.dive.yaw = 2.6F;
        s.dive.nose = 1.45D;
        s.dive.deep = 22.0D;
        s.dive.ram = true;
        s.dive.blood = true;
        s.dive.patrols = true;
        s.dive.leaps = true;
        s.dive.limps = true;
        s.dive.sight = 20.0D;
        s.dive.dry = 6;
        s.dive.prey = e -> e instanceof net.minecraft.world.entity.animal.AbstractFish && !(e instanceof net.minecraft.world.entity.animal.Pufferfish) || e instanceof net.minecraft.world.entity.animal.Squid || e instanceof GeneAnimalEntity g && (g.kind() == GeneAnimal.PENGUIN || g.kind() == GeneAnimal.OCTOPUS || g.kind() == GeneAnimal.ZEBRAFISH || g.kind() == GeneAnimal.CAVEFISH);
        // electric eel: rests by day, comes up for air every two minutes, hunts by night with pulses; bends into a ring round strong prey
        LivingHabits z = put(GeneAnimal.ELECTRIC_EEL);
        z.hitTicks = 5;
        z.nocturnal = true;
        z.dive = new Dive();
        z.dive.cruise = 0.05D;
        z.dive.burst = 0.26D;
        z.dive.yaw = 5.0F;
        z.dive.nose = 1.0D;
        z.dive.deep = 12.0D;
        z.dive.sight = 12.0D;
        z.dive.dry = 12; // can stand hours on land as long as its skin is wet
        z.dive.volts = 5.0F;
        z.dive.gulps = 2400;
        z.dive.rests = true;
        z.dive.prey = e -> e instanceof net.minecraft.world.entity.animal.AbstractFish && !(e instanceof net.minecraft.world.entity.animal.Pufferfish) || e instanceof net.minecraft.world.entity.animal.frog.Tadpole || e instanceof net.minecraft.world.entity.animal.frog.Frog || e instanceof GeneAnimalEntity g && (g.kind() == GeneAnimal.ZEBRAFISH || g.kind() == GeneAnimal.CAVEFISH);
        // zebrafish: a school that swims in bursts, scatters when one is hurt, sleeps by night tail down, courts at first light
        LivingHabits f = put(GeneAnimal.ZEBRAFISH);
        f.hitTicks = 3;
        f.dive = new Dive();
        f.dive.cruise = 0.055D;
        f.dive.burst = 0.34D;
        f.dive.yaw = 13.0F;
        f.dive.nose = 0.7D;
        f.dive.deep = 7.0D;
        f.dive.dry = 3;
        f.dive.school = 10.0D;
        f.dive.rests = true;
        f.dive.alarm = true;
        f.dive.mends = true;
        f.dive.courts = true;
        // cavefish: the blind one (GeneAnimalEntity.blind) never rests, feels its way along the walls and comes to whatever stirs the water; its kin in the river swims in schools, sees, sleeps by night
        LivingHabits c = put(GeneAnimal.CAVEFISH);
        c.hitTicks = 3;
        c.dive = new Dive();
        c.dive.cruise = 0.06D;
        c.dive.burst = 0.32D;
        c.dive.yaw = 11.0F;
        c.dive.nose = 0.7D;
        c.dive.deep = 9.0D;
        c.dive.dry = 3;
        c.dive.school = 9.0D;
        c.dive.rests = true;
        c.dive.alarm = true;
        c.dive.grazes = true;
        // crystal jelly: beats and sinks, near the surface by night; swallows smaller jellies and tadpoles that touch it
        LivingHabits j = put(GeneAnimal.CRYSTAL_JELLY);
        j.dive = new Dive();
        j.dive.drifts = true;
        j.dive.glows = true;
        j.dive.cruise = 0.05D;
        j.dive.burst = 0.09D;
        j.dive.deep = 7.0D;
        j.dive.dry = 2;
        j.dive.prey = e -> e instanceof net.minecraft.world.entity.animal.frog.Tadpole || e instanceof GeneAnimalEntity g && g.kind() == GeneAnimal.IMMORTAL_JELLY && !g.polyp(); // eaten it is dead for good
        // immortal jelly: lives on plankton; hurt to death, or old, it shrinks to a ball, grows into a colony of polyps and buds off young ones
        LivingHabits i = put(GeneAnimal.IMMORTAL_JELLY);
        i.dive = new Dive();
        i.dive.drifts = true;
        i.dive.restarts = true;
        i.dive.cruise = 0.045D;
        i.dive.burst = 0.085D;
        i.dive.deep = 9.0D;
        i.dive.dry = 2;
        // leaf slug: brown until its first alga, then green; by day it lies in the sun with open wings, by night folded; hurt it flaps away
        LivingHabits e1 = put(GeneAnimal.SEA_SLUG);
        e1.stepHeight = 1.0D;
        e1.moods = true;
        e1.dive = new Dive();
        e1.dive.seabed = true;
        e1.dive.leaf = true;
        e1.dive.cruise = 0.008D;
        e1.dive.burst = 0.05D;
        e1.dive.dry = 6;
        // mantis shrimp: keeps a burrow in the sand, looks out of it with both eyes, smashes shells, small fish and whoever comes too near; two of them settle a quarrel with blows on the rolled-up tail
        LivingHabits m = put(GeneAnimal.MANTIS_SHRIMP);
        m.hitTicks = 6;
        m.broods = true;
        m.stepHeight = 1.0D;
        m.dive = new Dive();
        m.dive.seabed = true;
        m.dive.clubs = true;
        m.dive.cruise = 0.022D;
        m.dive.burst = 0.30D;
        m.dive.dry = 8;
        m.dive.prey = e -> e instanceof net.minecraft.world.entity.animal.TropicalFish || e instanceof net.minecraft.world.entity.animal.Turtle t && t.isBaby() || e instanceof net.minecraft.world.entity.monster.Silverfish;
        // octopus: a den by day, the colour of the ground, eight arms for crabs and fish by night; pale and wide when somebody comes near, then ink and jets of water
        LivingHabits k = put(GeneAnimal.OCTOPUS);
        k.hitTicks = 8;
        k.nocturnal = true;
        k.moods = true;
        k.broods = true;
        k.stepHeight = 1.0D;
        k.dive = new Dive();
        k.dive.seabed = true;
        k.dive.inks = true;
        k.dive.cruise = 0.024D;
        k.dive.burst = 0.42D;
        k.dive.dry = 20;
        k.dive.prey = e -> e instanceof net.minecraft.world.entity.animal.AbstractFish && !(e instanceof net.minecraft.world.entity.animal.Pufferfish) || e instanceof net.minecraft.world.entity.animal.frog.Tadpole;
    }

    static {
        // penguin: waddles, slides over the snow in a line, flies under water after fish and leaps out of it; a pebble for the female, a chorus with the bill to the sky
        LivingHabits p = put(GeneAnimal.PENGUIN);
        p.pastimes = List.of(new Pastime(DinoAnimations.ACT_ALERT, 64, 3, Place.ANY), new Pastime(DinoAnimations.ACT_DISPLAY, 128, 2, Place.ANY), new Pastime(DinoAnimations.ACT_REST, 480, 2, Place.ANY));
        p.pace = 0.5D;
        p.flee = 0.75D;
        p.sleeps = true;
        p.pecks = true;
        p.feedsMate = true;
        p.sings = true;
        p.pebbles = true;
        p.slides = 1.25D;
        p.swims = 0.16D;
        p.stepHeight = 1.0D;
        p.dive = new Dive();
        p.dive.leaps = true;
        p.dive.prey = e -> e instanceof net.minecraft.world.entity.animal.AbstractFish && !(e instanceof net.minecraft.world.entity.animal.Pufferfish) || e instanceof net.minecraft.world.entity.animal.Squid && e.isBaby();
    }

    static {
        // black vulture (savanna) and turkey vulture (badlands): up on warm air all day, one follows the other down to a dead body, wings open to the morning sun
        LivingHabits v = put(GeneAnimal.BLACK_VULTURE);
        v.pastimes = List.of(new Pastime(DinoAnimations.ACT_BASK, 480, 14, Place.SUN), new Pastime(DinoAnimations.ACT_ALERT, 192, 4, Place.ANY), new Pastime(DinoAnimations.ACT_DRINK, 144, 2, Place.WATER), new Pastime(DinoAnimations.ACT_REST, 576, 4, Place.ANY));
        v.pace = 0.5D;
        v.flee = 1.4D;
        v.sleeps = true;
        v.vomits = true;
        v.stepHeight = 1.0D;
        v.flight = new Flight();
        v.flight.soars = true;
        v.flight.top = 0.5D;
        v.flight.climb = 0.2D;
        v.flight.height = 16.0D;
        v.flight.range = 34.0D;
        v.flight.circle = 7.5D;
        v.flight.turn = 6.0F;
        v.flight.air = 1000;
        v.flight.rest = 800;
        v.flight.shy = 5.0D;
        v.flight.flock = true;
        v.flight.ground = 0.35F;
        v.flight.scavenges = true;
        v.flight.smells = com.ingen.ingengenes.genetics.DinoVariant.DESERT_130002;
        v.flight.sight = 64.0D;
        v.flight.crouch = 6;
        v.flight.beat = 9;
        v.flight.loud = 0.4F;
        v.flight.pitch = 0.65F;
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
