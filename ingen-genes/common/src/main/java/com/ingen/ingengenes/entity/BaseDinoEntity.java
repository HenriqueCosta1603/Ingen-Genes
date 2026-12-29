package com.ingen.ingengenes.entity;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.entity.ai.DinoCarcassGoal;
import com.ingen.ingengenes.entity.ai.DinoCuriosityGoal;
import com.ingen.ingengenes.entity.ai.DinoDisputeGoal;
import com.ingen.ingengenes.entity.ai.DinoDrinkGoal;
import com.ingen.ingengenes.entity.ai.DinoEatGoal;
import com.ingen.ingengenes.entity.ai.DinoFleeGoal;
import com.ingen.ingengenes.entity.ai.DinoFlyGoal;
import com.ingen.ingengenes.entity.ai.DinoGuardGoal;
import com.ingen.ingengenes.entity.ai.DinoHerdGoal;
import com.ingen.ingengenes.entity.ai.DinoHuntGoal;
import com.ingen.ingengenes.entity.ai.DinoParentGoal;
import com.ingen.ingengenes.entity.ai.DinoPlayGoal;
import com.ingen.ingengenes.entity.ai.DinoPreyTargetGoal;
import com.ingen.ingengenes.entity.ai.DinoRestGoal;
import com.ingen.ingengenes.entity.ai.DinoTerritoryGoal;
import com.ingen.ingengenes.entity.ai.DinoSenses;
import com.ingen.ingengenes.entity.ai.DinoTemperament;
import com.ingen.ingengenes.entity.goal.DinoCourtshipGoal;
import com.ingen.ingengenes.entity.goal.DinoSleepGoal;
import com.ingen.ingengenes.genetics.DinoEggData;
import com.ingen.ingengenes.genetics.DinoMutation;
import com.ingen.ingengenes.genetics.DinoVariant;
import com.ingen.ingengenes.genetics.RaceMarkers;
import com.ingen.ingengenes.genetics.DnaGenome;
import com.ingen.ingengenes.genetics.GeneticInheritance;
import com.ingen.ingengenes.item.DinoEggItem;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.AgeableMob;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ExperienceOrb;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.PanicGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.TemptGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.phys.AABB;
import org.jetbrains.annotations.Nullable;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.AnimatableManager;
import software.bernie.geckolib.util.GeckoLibUtil;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.Set;

public class BaseDinoEntity extends Animal implements DinoAnimations.Animated, DinoAnimations.Textured {
    private static final EntityDataAccessor<String> DATA_DNA =
            SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Boolean> DATA_MALE =
            SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Integer> DATA_VARIANT =
            SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.INT);
    /** 2.0.11: 0 = hatchling, 1 = adult. Saves from 2.0.10 have no tag and load as adults. */
    private static final EntityDataAccessor<Float> DATA_GROWTH =
            SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Boolean> DATA_SLEEPING =
            SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.BOOLEAN);
    /** 2.0.12: visible mutation id ("" = none). */
    private static final EntityDataAccessor<String> DATA_MUTATION =
            SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.STRING);
    /** 2.0.12: parents, synced so the field guide can show them: mother|father|motherDna|fatherDna|generation. */
    private static final EntityDataAccessor<String> DATA_LINEAGE =
            SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.STRING);

    /** 2.0.21: an aberration is having a tremor fit (client shakes the model). */
    private static final EntityDataAccessor<Boolean> DATA_TREMOR =
            SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.BOOLEAN);

    /** 2.0.23: looping behaviour pose (DinoAnimations.ACT_*): rest, sniff, eat, drink, rub, stalk, display, alert. */
    private static final EntityDataAccessor<Integer> DATA_ACTION =
            SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.INT);

    /** 2.0.58: what is left of a dead body, 0..1 (the client darkens it as it is eaten). */
    private static final EntityDataAccessor<Float> DATA_MEAT =
            SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.FLOAT);

    /** 2.0.75: genes of other animals, "201,306" (ExtraGenes); what the client has to know of their effects (ExtraTraits); how much of the tail is there. */
    private static final EntityDataAccessor<String> DATA_EXTRAS =
            SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Integer> DATA_TRAIT =
            SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> DATA_TAIL =
            SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.FLOAT);

    private static final ResourceLocation SEX_SCALE_MODIFIER_ID = rl("sexual_dimorphism_scale");
    private static final ResourceLocation SEX_HEALTH_MODIFIER_ID = rl("sexual_dimorphism_health");
    private static final ResourceLocation GENE_SIZE_ID = rl("gene_size");
    private static final ResourceLocation GENE_SPEED_ID = rl("gene_speed");
    private static final ResourceLocation WARM_SPEED_ID = rl("warm_speed");
    /** 2.0.20: skin gene (120) gives natural armour, night vision gene (140) a longer sight range. */
    private static final ResourceLocation GENE_SKIN_ID = rl("gene_skin");
    private static final ResourceLocation GENE_NIGHT_ID = rl("gene_night_vision");
    private static final ResourceLocation MUTATION_HEALTH_ID = rl("mutation_health");

    /** Species that run away instead of fighting back when hurt. */
    private static final Set<String> SKITTISH = Set.of("gallimimus", "brachiosaurus", "compsognathus", "parasaurolophus",
            "oviraptor", "dimorphodon");
    /** 2.0.19: the dimorphodon glides like the microraptor (short wings; no true flight yet). */
    private static final Set<String> GLIDERS = Set.of("microraptor", "dimorphodon", "pteranodon");
    private int glideTicks;

    private boolean glides() { return GLIDERS.contains(speciesId()) || NewDinos.perches(speciesId()); }
    private static final Set<String> CARNIVORES = Set.of("velociraptor", "deinonychus", "dilophosaurus", "tyrannosaurus",
            "carnotaurus", "compsognathus", "microraptor", "allosaurus");
    private static final Set<String> PISCIVORES = Set.of("spinosaurus", "baryonyx", "dimorphodon", "pteranodon");
    private static final Set<String> OMNIVORES = Set.of("gallimimus", "oviraptor");
    private static final TagKey<net.minecraft.world.item.Item> CARNIVORE_FOOD = itemTag("carnivore_food");
    private static final TagKey<net.minecraft.world.item.Item> HERBIVORE_FOOD = itemTag("herbivore_food");
    private static final TagKey<net.minecraft.world.item.Item> PISCIVORE_FOOD = itemTag("piscivore_food");
    /** Aggression gene value from which a predator also hunts players (wild genomes stay below it). */
    public static final int HUNTS_PLAYERS_FROM = 80;
    /** Ticks a pair waits before it can court again (5 minutes, same as vanilla animals). */
    public static final int BREED_COOLDOWN = 6000;

    /** Set after super(); Mob's constructor calls registerGoals() before that, so always read it through speciesId(). */
    private String speciesId;
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private float growthServer = 1.0F;
    private int generation = 0;
    /** 2.0.21: current aberrant fit (0 none, 1 tremor, 2 circling, 3 unstable aggression) and ticks left. */
    private int fitKind = 0;
    private int fitTicks = 0;
    /** 2.0.21: chance per tick that an adult aberration starts a fit (about once every 40 seconds). */
    public static final int FIT_ONE_IN = 800;
    /** 2.0.21: chance (0-100) that a pair with an aberrant parent lays no egg at all. */
    public static final int ABERRANT_INFERTILE = 50;

    // ------------------------------------------------------------------ 2.0.23 needs and social state (server only)
    public static final int SOCIAL_NONE = 0;
    public static final int SOCIAL_PLAY = 1;
    public static final int SOCIAL_DISPUTE = 2;
    /** 0 = full, 100 = starving. Fills in about 1.5 game days. */
    private float hunger = 20.0F;
    /** 0 = quenched, 100 = parched. Fills in about one game day. */
    private float thirst = 10.0F;
    /** 0 = busy, 100 = very bored. Fills in about 5 minutes (hatchlings twice as fast). */
    private float boredom = 0.0F;
    private int alarmTicks;
    @Nullable
    private net.minecraft.world.phys.Vec3 alarmFrom;
    private int huntCooldown;
    /** Until this tick somebody of the herd has the lookout (DinoBoomGoal). */
    private int quietUntil;
    private boolean youngHungry;
    private int feedTicks;
    private int restAfterMeal;
    private int disputeCooldown;
    /** Game day on which this herd animal is the night sentinel (-1 = not). */
    private long sentinelDay = -1L;
    private long sentinelChecked = -1L;
    @Nullable
    private BaseDinoEntity socialPartner;
    private int socialKind;
    private boolean socialChaser;

    public BaseDinoEntity(EntityType<? extends Animal> entityType, Level level, String speciesId) {
        super(entityType, level);
        this.speciesId = speciesId;
    }

    private static ResourceLocation rl(String path) {
        return ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, path);
    }

    private static TagKey<net.minecraft.world.item.Item> itemTag(String path) {
        return TagKey.create(Registries.ITEM, rl(path));
    }

    /** Kept for addons that called it in 2.0.11; same as {@link #attributesFor(String)} for a velociraptor. */
    public static AttributeSupplier.Builder createDinoAttributes() {
        return attributesFor("velociraptor");
    }

    /**
     * 2.0.12: attributes from the real species numbers ({@link DinoSpecies}): health and damage keep the 2.0.11
     * balance, speed comes from the real top speed and step height from the real height.
     */
    public static AttributeSupplier.Builder attributesFor(String species) {
        DinoSpecies spec = DinoSpecies.get(species);
        return Animal.createMobAttributes()
                .add(Attributes.MAX_HEALTH, spec.health())
                .add(Attributes.MOVEMENT_SPEED, spec.baseSpeed())
                .add(Attributes.ATTACK_DAMAGE, spec.damage())
                .add(Attributes.ARMOR, bonyArmor(species))
                .add(Attributes.ARMOR_TOUGHNESS, bonyArmor(species) * 0.75D)
                .add(Attributes.STEP_HEIGHT, step(species))
                .add(Attributes.FOLLOW_RANGE, (DinoTemperament.of(species).hunts() ? 30.0D : 16.0D) + spec.heightM() * 2.0D)
                .add(Attributes.WATER_MOVEMENT_EFFICIENCY, wading(species))
                .add(Attributes.SCALE, 1.0D);
    }

    /** 2.0.64: the bone plates of Ankylosaurus. With them a fight against a T. rex can end either way. */
    /** How well it walks in water; the others are slowed down by it like any animal. */
    private static double wading(String species) {
        return NewDinos.dredges(species) ? 0.8D : NewDinos.stirs(species) || NewDinos.scoops(species) ? 0.7D : 0.0D;
    }

    /** One that wades has to get out over the edge of a pond, where it cannot jump. */
    private static double step(String species) {
        double step = DinoSpecies.get(species).stepHeight();
        return wading(species) > 0.0D || NewDinos.crosses(species) ? Math.max(1.05D, step) : step;
    }

    private static double bonyArmor(String species) {
        NewDinos.NewDino d = NewDinos.get(species);
        return d != null ? d.armor : "ankylosaurus".equals(species) ? 16.0D : 0.0D;
    }

    public DinoSpecies species() {
        return DinoSpecies.get(speciesId());
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(DATA_DNA, DnaGenome.createDefault(DinoVariant.FOREST_130001, new Random(0L)).getSequence());
        builder.define(DATA_MALE, true);
        builder.define(DATA_VARIANT, 0);
        builder.define(DATA_GROWTH, 1.0F);
        builder.define(DATA_SLEEPING, false);
        builder.define(DATA_MUTATION, "");
        builder.define(DATA_LINEAGE, "");
        builder.define(DATA_TREMOR, false);
        builder.define(DATA_ACTION, 0);
        builder.define(DATA_MEAT, 1.0F);
        builder.define(DATA_FLIGHT, 0);
        builder.define(DATA_SCARS, 0);
        builder.define(DATA_DUST, 0);
        builder.define(DATA_TRIMS, "");
        builder.define(DATA_SPLINTERS, 0);
        builder.define(DATA_GIFT, ItemStack.EMPTY);
        builder.define(DATA_EXTRAS, "");
        builder.define(DATA_TRAIT, 0);
        builder.define(DATA_TAIL, 1.0F);
    }

    /**
     * 2.0.23: realistic behaviour (see DinoTemperament and the ai package). Higher in the list wins:
     * survival (swim, flee, fight/hunt), sleep, courtship, staying with the parent, eating and drinking, contests,
     * play, curiosity, keeping with the herd, resting, then wandering and looking around.
     */
    @Override
    protected void registerGoals() {
        // ConcurrentModificationException-safe pattern: collect into intermediate list before mutating
        DinoTemperament temp = temperament();
        boolean flees = temp.defense() == DinoTemperament.Defense.FLEE;
        List<net.minecraft.world.entity.ai.goal.Goal> safeGoals = new ArrayList<>();
        safeGoals.add(NewDinos.dredges(speciesId()) || NewDinos.stirs(speciesId()) || NewDinos.scoops(speciesId()) ? new com.ingen.ingengenes.entity.ai.DinoWadeGoal(this) : NewDinos.crosses(speciesId()) ? new com.ingen.ingengenes.entity.ai.DinoCrossGoal.Paddle(this) : new FloatGoal(this));
        if (species().clade() == DinoSpecies.Clade.SAUROPOD) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoCarveGoal.Bay(this)); // only while somebody baits it
        boolean flyer = flyer(); // 2.0.60: pterosaurs fish and escape in the air (DinoFlyGoal)
        if (flyer) safeGoals.add(new DinoFlyGoal(this));
        if (flees) {
            // fire, cactus and the like; from an attacker it runs the right way (DinoFleeGoal)
            safeGoals.add(new PanicGoal(this, DinoSpecies.RUN_MULT) {
                @Override
                protected boolean shouldPanic() {
                    return super.shouldPanic() && BaseDinoEntity.this.getLastHurtByMob() == null;
                }
            });
        }
        if (flees && !flyer && !temp.hunts()) {
            // 2.0.62, 2.0.63: Brachiosaurus, Parasaurolophus, Gallimimus and Oviraptor run, but stamp, kick or bite when there is no other way (see hurt)
            safeGoals.add(new DinoHuntGoal(this) {
                @Override
                public boolean canUse() {
                    return cornered() && super.canUse();
                }

                @Override
                public boolean canContinueToUse() {
                    return cornered() && super.canContinueToUse();
                }

                @Override
                public void stop() {
                    super.stop();
                    BaseDinoEntity.this.setTarget(null);
                }
            });
        }
        if (NewDinos.booms(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoBoomGoal(this));
        if (NewDinos.looms(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoLoomGoal(this));
        if (NewDinos.rattles(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoRattleGoal(this)); // before fleeing: only at the last moment
        if (NewDinos.hides(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoHideGoal(this)); // before fleeing: runs only when that fails
        if (NewDinos.orchards(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoThicketGoal(this)); // before fleeing: runs on only when there is no thicket
        if (NewDinos.flaunts(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoFlauntGoal(this));
        if (NewDinos.rings(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoRingGoal(this, NewDinos.get(speciesId()).strikeTick));
        if (NewDinos.steals(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoStealGoal(this)); // before fleeing: it keeps its nerve beside a feeding hunter
        if (NewDinos.lends(speciesId())) safeGoals.add(lending = new com.ingen.ingengenes.entity.ai.DinoLendGoal(this)); // first of all: nothing else moves it from there
        if (NewDinos.perches(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoPerchGoal(this)); // before fleeing: a tree is safer than running
        if (NewDinos.flanks(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoFlankGoal(this)); // before fleeing: the young run behind the grown ones
        if (NewDinos.stampedes(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoStampedeGoal(this)); // before fleeing: the herd runs as one
        if (NewDinos.flags(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoFlagGoal(this)); // before fleeing: plain running is what is left when the trick is spent
        if (NewDinos.feigns(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoFeignGoal(this)); // before fleeing: one stays to lead the hunter away
        if (NewDinos.devours(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoDevourGoal(this)); // before the hunt and before minding its own business
        if (NewDinos.blushes(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoBlushGoal(this)); // before the fight: only when the trick fails
        if (NewDinos.cradles(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoCradleGoal(this)); // before the hunt: the hatchling first
        safeGoals.add(new DinoFleeGoal(this));
        if (NewDinos.locks(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoLockGoal(this)); // before the plain blow of DinoHuntGoal
        if (NewDinos.balloons(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoBalloonGoal(this));
        if (NewDinos.charges(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoChargeGoal(this));
        if (NewDinos.bristles(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoBristleGoal(this));
        if (NewDinos.hunkers(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoHunkerGoal(this));
        if (NewDinos.dews(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoDewGoal(this)); // before the fight: somebody burns; before sleep: the dew falls while it is still dark
        if (NewDinos.sweeps(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoSweepGoal(this));
        if (NewDinos.escorts(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoEscortGoal(this, true)); // after the blow of the tail, which it only prepares
        if (NewDinos.clamps(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoClampGoal(this));
        if (NewDinos.outwits(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoOutwitGoal(this)); // before the hunt: prey behind a fence is seen, but not reached
        if (NewDinos.relays(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoRelayGoal(this)); // before the hunt: only the one in front hunts
        if (NewDinos.drives(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoDriveGoal(this)); // before the hunt it prepares
        if (NewDinos.stamps(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoStampGoal(this)); // before the fight: vermin that bites is trodden on too
        if (NewDinos.boosts(speciesId())) safeGoals.add(booster = new com.ingen.ingengenes.entity.ai.DinoBoostGoal(this));
        if (NewDinos.plugs(speciesId())) safeGoals.add(plug = new com.ingen.ingengenes.entity.ai.DinoPlugGoal(this)); // before the fight and before sleep: at night it is a door
        if (NewDinos.carves(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoCarveGoal(this)); // before the hunt: nobody has to die for this meal
        if (NewDinos.snatches(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoSnatchGoal(this)); // before the hunt: prey behind a fence is seen, but not reached
        if (NewDinos.envenoms(speciesId())) safeGoals.add(venomer = new com.ingen.ingengenes.entity.ai.DinoVenomGoal(this)); // before the hunt: first the bite, then the wait, then the meal
        if (NewDinos.jousts(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoDethroneGoal(this)); // before the hunt and the guard: one against one; before sleep: a gang wakes it
        if (NewDinos.tweezes(speciesId())) safeGoals.add(tweezer = new com.ingen.ingengenes.entity.ai.DinoTweezeGoal(this)); // before the hunt: first the rider comes down
        if (NewDinos.attracts(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoAttractGoal(this)); // before the fight: the shock comes first; before sleep: a storm wakes it
        if (NewDinos.bulwarks(speciesId())) safeGoals.add(bulwark = new com.ingen.ingengenes.entity.ai.DinoBulwarkGoal(this)); // before the plain stamp of DinoHuntGoal and the guard: it moves for others too
        if (NewDinos.parries(speciesId())) safeGoals.add(parry = new com.ingen.ingengenes.entity.ai.DinoParryGoal(this)); // before the guard: it goes for whoever shoots
        if (!flyer && (!flees || temp.hunts())) {
            safeGoals.add(new DinoHuntGoal(this));
        }
        if (temp.defense() == DinoTemperament.Defense.STAND && !NewDinos.flanks(speciesId())) safeGoals.add(new DinoGuardGoal(this));
        if (NewDinos.warns(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoWarnGoal(this));
        if (NewDinos.climbs(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoRefugeGoal(this)); // before sleep: a storm wakes them
        if (NewDinos.broods(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoBroodGoal(this)); // before sleep: at night it sits on the eggs or over its young
        if (NewDinos.reigns(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoReignGoal(this)); // before sleep: the pact holds at night too
        if (NewDinos.coils(speciesId()) > 0.0D) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoCoilGoal(this)); // before sleep: a freezing friend wakes it
        if (NewDinos.homes(speciesId())) safeGoals.add(homing = new com.ingen.ingengenes.entity.ai.DinoHomeGoal(this)); // before sleep: it brings its follower home first
        safeGoals.add(new DinoSleepGoal(this));
        safeGoals.add(new DinoCourtshipGoal(this));
        if (NewDinos.woos(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoWooGoal(this)); // before it eats: the gift is not for him
        if (NewDinos.groomAhead(speciesId()) > 0.0D) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoGroomGoal(this));
        if (NewDinos.pairs(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoPairGoal(this));
        if (NewDinos.crosses(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoCrossGoal(this)); // before the young follow their mother: they swim beside her
        if (NewDinos.splinters(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoHoneGoal(this));
        if (NewDinos.leads(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoLeadGoal(this)); // before it eats: the big prey first
        if (NewDinos.unearths(speciesId()) > 0.0D) safeGoals.add(unearth = new com.ingen.ingengenes.entity.ai.DinoUnearthGoal(this));
        if (NewDinos.lights(speciesId()) > 0.0D) safeGoals.add(lighter = new com.ingen.ingengenes.entity.ai.DinoLightGoal(this)); // before it grazes: it has its mouth full
        if (NewDinos.scents(speciesId()) > 0.0D) safeGoals.add(scent = new com.ingen.ingengenes.entity.ai.DinoScentGoal(this)); // before it grazes and before it is tempted: it has work to do
        if (NewDinos.shoves(speciesId()) > 0.0D) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoShoveGoal(this)); // before it grazes: the cart does not wait
        if (NewDinos.races(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoRaceGoal(this)); // before it grazes: nobody waits for it
        if (NewDinos.fells(speciesId()) > 0.0D) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoFellGoal(this)); // before it grazes: the leaves of a whole tree are better
        if (NewDinos.trails(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoTrailGoal(this)); // before the young follow their mother: they walk in the file
        if (NewDinos.nests(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoNestGoal(this)); // before the young follow their mother about
        if (NewDinos.flags(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoFollowWhiteGoal(this)); // before the young follow their mother
        if (NewDinos.balloons(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoBandGoal(this)); // before the young follow their mother: she goes too
        safeGoals.add(new DinoParentGoal(this));
        if (NewDinos.sings(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoSingGoal(this));
        if (NewDinos.answers(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoAnswerGoal(this)); // after sleep, courtship and care of the young
        if (NewDinos.mills(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoMillGoal(this)); // before it is tempted: it has its mouth full
        if (NewDinos.probes(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoProbeGoal(this)); // before it is tempted: prey first
        if (NewDinos.eases(speciesId())) safeGoals.add(easing = new com.ingen.ingengenes.entity.ai.DinoEaseGoal(this)); // before it is tempted: it is at work
        if (NewDinos.batters(speciesId())) safeGoals.add(battering = new com.ingen.ingengenes.entity.ai.DinoBatterGoal(this)); // before it is tempted: it is at work
        if (NewDinos.sheds(speciesId())) safeGoals.add(shedding = new com.ingen.ingengenes.entity.ai.DinoShedGoal(this)); // before it is tempted: it is at work
        safeGoals.add(new TemptGoal(this, 1.0D, Ingredient.of(foodTag()), false));
        if (NewDinos.stashes(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoStashGoal(this));
        if (NewDinos.tugReach(speciesId()) > 0.0D) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoTugGoal(this)); // before it eats
        if (NewDinos.rips(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoRipGoal(this)); // before it eats
        if (temp.diet() != DinoTemperament.Diet.HERBIVORE) safeGoals.add(new DinoCarcassGoal(this));
        if (NewDinos.mires(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoMireGoal(this)); // no prey in sight: the mud may have caught some
        if (NewDinos.tracks(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoTrackGoal(this)); // no prey in sight, no carcass near
        if (temp.hunts() && !flyer) safeGoals.add(new DinoTerritoryGoal(this));
        if (NewDinos.basks(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoBaskGoal(this));
        if (NewDinos.cranes(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoCraneGoal(this));
        if (NewDinos.angles(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoAngleGoal(this));
        if (NewDinos.stirs(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoStirGoal(this));
        if (NewDinos.scoops(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoScoopGoal(this));
        if (NewDinos.pulls(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoPullGoal(this));
        if (NewDinos.prunes(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoPruneGoal(this));
        if (NewDinos.dredges(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoDredgeGoal(this));
        if (NewDinos.mows(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoMowGoal(this));
        if (NewDinos.roots(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoRootGoal(this));
        if (NewDinos.plucks(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoPluckGoal(this));
        if (NewDinos.termites(speciesId()) > 0.0D) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoTermiteGoal(this));
        if (NewDinos.escorts(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoEscortGoal(this, false));
        if (NewDinos.flushes(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoFlushGoal(this));
        if (NewDinos.grinds(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoGizzardGoal(this));
        if (NewDinos.dusts(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoDustGoal(this));
        if (NewDinos.adornReach(speciesId()) > 0.0D) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoAdornGoal(this));
        if (NewDinos.orchards(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoOrchardGoal(this));
        if (NewDinos.cracks(speciesId()) > 0.0D) safeGoals.add(cracker = new com.ingen.ingengenes.entity.ai.DinoCrackGoal(this)); // before it eats: a bone is for the teeth
        if (NewDinos.composts(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoCompostGoal(this)); // before it eats: what lies about is not all food
        safeGoals.add(new DinoEatGoal(this));
        safeGoals.add(new DinoDrinkGoal(this));
        if (NewDinos.delves(speciesId())) safeGoals.add(new com.ingen.ingengenes.entity.ai.DinoDelveGoal(this)); // no water near
        if (!NewDinos.flaunts(speciesId()) && !NewDinos.locks(speciesId()) && !NewDinos.balloons(speciesId())) safeGoals.add(new DinoDisputeGoal(this)); // those that flaunt, wrestle or blow themselves up have their own way
        safeGoals.add(new DinoPlayGoal(this));
        safeGoals.add(new DinoCuriosityGoal(this));
        safeGoals.add(new DinoHerdGoal(this));
        safeGoals.add(new DinoRestGoal(this));
        safeGoals.add(new WaterAvoidingRandomStrollGoal(this, DinoSpecies.STROLL_MULT));
        safeGoals.add(new LookAtPlayerGoal(this, Player.class, 8.0F));
        safeGoals.add(new RandomLookAroundGoal(this));
        for (int i = 0; i < safeGoals.size(); i++) {
            this.goalSelector.addGoal(i, safeGoals.get(i));
        }
        if (!flees) {
            this.targetSelector.addGoal(1, new HurtByTargetGoal(this) {
                @Override
                public boolean canUse() {
                    return BaseDinoEntity.this.growth() >= 0.5F && BaseDinoEntity.this.expelledTicks() <= 0 && super.canUse(); // hatchlings run to the adults
                }
            });
        }
        if (carnivore()) {
            // 2.0.12: only very aggressive genomes (bred or mutated) hunt players; wild ones only fight back
            this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, 10, true, false,
                    p -> huntsPlayers() && !isDinoSleeping()));
        }
        if (temp.hunts() && !flyer) {
            if (NewDinos.cracks(speciesId()) > 0.0D) this.targetSelector.addGoal(3, new com.ingen.ingengenes.entity.ai.DinoCrackGoal.Hunt(this));
            this.targetSelector.addGoal(3, new DinoPreyTargetGoal(this));
        }
    }

    @Override
    public SpawnGroupData finalizeSpawn(
            ServerLevelAccessor level,
            DifficultyInstance difficulty,
            MobSpawnType spawnType,
            @Nullable SpawnGroupData spawnData
    ) {
        DinoVariant variant = DinoVariant.fromBiome(level.getBiome(this.blockPosition()));
        initGenetics(variant, level.getRandom().nextBoolean(), level.getRandom().nextLong());
        if (NewDinos.scars(speciesId()) && growth() >= 1.0F && level.getRandom().nextFloat() < 0.6F) setScars(1 + level.getRandom().nextInt(MOST_SCARS)); // six of ten grown tyrannosaurs
        hunger = 10.0F + level.getRandom().nextFloat() * 35.0F; // 2.0.57: not everybody gets hungry at the same time
        return super.finalizeSpawn(level, difficulty, spawnType, spawnData);
    }

    /** Race, sex and a fresh genome; also used for hatchlings made from a spawn egg. */
    public void initGenetics(DinoVariant variant, boolean isMale, long seed) {
        DnaGenome genome = DnaGenome.createDefault(variant, new Random(seed));
        this.entityData.set(DATA_DNA, genome.getSequence());
        this.entityData.set(DATA_MALE, isMale);
        this.entityData.set(DATA_VARIANT, variant.ordinal());
        applyDimorphismModifiers(isMale);
        applyGenomeTraits();
    }

    /**
     * 2.0.12: a hatchling leaving an incubator egg. Genome, race, parents and mutation come from the egg; the sex
     * was decided by the incubation temperature.
     */
    public void hatchFrom(DinoEggData egg, boolean isMale) {
        isMale |= egg.fatherless(); // 2.0.75
        DnaGenome genome = egg.genomeOrDefault();
        this.entityData.set(DATA_DNA, genome.getSequence());
        this.entityData.set(DATA_MALE, isMale);
        this.entityData.set(DATA_VARIANT, genome.readVariant().ordinal());
        this.entityData.set(DATA_MUTATION, DinoMutation.byId(egg.mutation()).id);
        this.entityData.set(DATA_LINEAGE, String.join("|", egg.mother(), egg.father(), egg.motherDna(), egg.fatherDna(),
                Integer.toString(egg.generation())));
        this.generation = egg.generation();
        applyDimorphismModifiers(isMale);
        applyMutationHealth();
        setExtras(egg.extras());
        applyGenomeTraits();
        this.setHealth(this.getMaxHealth());
        setGrowth(0.0F);
    }

    private void applyDimorphismModifiers(boolean isMale) {
        AttributeInstance scaleAttr = this.getAttribute(Attributes.SCALE);
        if (scaleAttr != null) {
            scaleAttr.removeModifier(SEX_SCALE_MODIFIER_ID);
            scaleAttr.addPermanentModifier(new AttributeModifier(SEX_SCALE_MODIFIER_ID, isMale ? 0.04D : 0.08D,
                    AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        }
        AttributeInstance healthAttr = this.getAttribute(Attributes.MAX_HEALTH);
        if (healthAttr != null) {
            healthAttr.removeModifier(SEX_HEALTH_MODIFIER_ID);
            healthAttr.addPermanentModifier(new AttributeModifier(SEX_HEALTH_MODIFIER_ID, isMale ? 0.0D : 0.12D,
                    AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
            this.setHealth(this.getMaxHealth());
        }
    }

    private void applyMutationHealth() {
        AttributeInstance health = this.getAttribute(Attributes.MAX_HEALTH);
        if (health == null) return;
        health.removeModifier(MUTATION_HEALTH_ID);
        double bonus = getMutation().healthBonus;
        if (bonus != 0.0D) {
            health.addPermanentModifier(new AttributeModifier(MUTATION_HEALTH_ID, bonus, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        }
    }

    /**
     * 2.0.12: the genome shows in the body. Gene 100 changes the size (up to +-15%), gene 130 the speed
     * (up to +-12%); gigantism / dwarfism add on top. Recomputed on load (transient modifiers).
     */
    private void applyGenomeTraits() {
        DinoMutation mutation = getMutation();
        AttributeInstance scale = this.getAttribute(Attributes.SCALE);
        if (scale != null) {
            double size = (gene(DnaGenome.GENE_SIZE) - 50) / 50.0D * 0.15D + mutation.sizeBonus() + NewDinos.ownSize(speciesId(), getUUID()) - 1.0D;
            scale.addOrUpdateTransientModifier(new AttributeModifier(GENE_SIZE_ID, size, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        }
        AttributeInstance speed = this.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed != null) {
            // 2.0.57: the ground speed is the square of the attribute
            double fast = Math.sqrt(1.0D + (gene(DnaGenome.GENE_SPEED_RACE) - 50) / 50.0D * 0.12D + mutation.speedBonus) - 1.0D;
            speed.addOrUpdateTransientModifier(new AttributeModifier(GENE_SPEED_ID, fast, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        }
        // 2.0.20: same formulas as GeneLab.effect (shown in the Genetic Workbench before editing)
        AttributeInstance armor = this.getAttribute(Attributes.ARMOR);
        if (armor != null) {
            double skin = Math.max(0, Math.round((gene(DnaGenome.GENE_SKIN) - 50) / 50.0F * 4.0F));
            armor.addOrUpdateTransientModifier(new AttributeModifier(GENE_SKIN_ID, skin, AttributeModifier.Operation.ADD_VALUE));
        }
        AttributeInstance follow = this.getAttribute(Attributes.FOLLOW_RANGE);
        if (follow != null) {
            double sight = Math.round((gene(DnaGenome.GENE_NIGHT_VISION) - 50) / 50.0F * 25.0F) / 100.0D;
            follow.addOrUpdateTransientModifier(new AttributeModifier(GENE_NIGHT_ID, sight, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        }
        this.refreshDimensions();
    }

    // ------------------------------------------------------------------ genes of other animals (2.0.75)
    /** Null in a dinosaur without such genes, which are most of them. */
    @Nullable
    private ExtraTraits traits;
    @Nullable
    private net.minecraft.core.BlockPos calledTo;
    private int calledUntil;
    private boolean answers;

    @Nullable
    public ExtraTraits traits() { return traits; }

    public boolean hasGene(com.ingen.ingengenes.genetics.ExtraGene gene) { return traits != null && traits.has(gene); }

    public Set<com.ingen.ingengenes.genetics.ExtraGene> extraGenes() { return traits == null ? Set.of() : traits.genes(); }

    /** As it is stored: "201,306". */
    public String extras() { return this.entityData.get(DATA_EXTRAS); }

    /** Without legs it is lower (ExtraGene.LEGLESS), and fits under a slab or two where its kin does not. */
    @Override
    protected net.minecraft.world.entity.EntityDimensions getDefaultDimensions(net.minecraft.world.entity.Pose pose) {
        net.minecraft.world.entity.EntityDimensions d = super.getDefaultDimensions(pose);
        return hasGene(com.ingen.ingengenes.genetics.ExtraGene.LEGLESS) ? d.scale(1.0F, 0.6F) : d;
    }

    /** Nothing to tread with. */
    @Override
    protected void playStepSound(net.minecraft.core.BlockPos pos, net.minecraft.world.level.block.state.BlockState state) {
        if (!hasGene(com.ingen.ingengenes.genetics.ExtraGene.LEGLESS)) super.playStepSound(pos, state);
    }

    /** Writes them all anew; the body changes at once. */
    public void setExtras(String text) {
        java.util.EnumSet<com.ingen.ingengenes.genetics.ExtraGene> genes = com.ingen.ingengenes.genetics.ExtraGenes.parse(text);
        if (genes.isEmpty() && traits == null) return;
        Set<com.ingen.ingengenes.genetics.ExtraGene> had = extraGenes();
        this.entityData.set(DATA_EXTRAS, com.ingen.ingengenes.genetics.ExtraGenes.encode(genes));
        ExtraTraits now = new ExtraTraits(this, genes);
        now.apply(); // also takes away what an old gene had given
        traits = genes.isEmpty() ? null : now;
        if (this.level().isClientSide) return;
        for (com.ingen.ingengenes.genetics.ExtraGene g : genes) if (!had.contains(g)) giveGoals(g);
        this.refreshDimensions();
        if (this.getHealth() > this.getMaxHealth()) this.setHealth(this.getMaxHealth());
    }

    /** The place in the order of goals right before the first of these. */
    private int before(Class<?>... goals) {
        int first = 40;
        for (var g : this.goalSelector.getAvailableGoals()) for (Class<?> c : goals) if (c.isInstance(g.getGoal())) first = Math.min(first, g.getPriority());
        return Math.max(0, first - 1);
    }

    private void giveGoals(com.ingen.ingengenes.genetics.ExtraGene gene) {
        switch (gene) {
            case WEB -> this.goalSelector.addGoal(before(DinoHuntGoal.class), new com.ingen.ingengenes.entity.ai.DinoGeneGoals.Shoot(this, true));
            case VENOM_SPIT -> this.goalSelector.addGoal(before(DinoHuntGoal.class), new com.ingen.ingengenes.entity.ai.DinoGeneGoals.Shoot(this, false));
            case DOG_TAMENESS -> {
                this.goalSelector.addGoal(before(DinoParentGoal.class), new TemptGoal(this, DinoSpecies.STROLL_MULT * 1.6D, stack -> isFood(stack), false));
                this.goalSelector.addGoal(before(DinoCarcassGoal.class, TemptGoal.class), new com.ingen.ingengenes.entity.ai.DinoGeneGoals.Follow(this));
            }
            case IRON_TEETH -> {
                if (com.ingen.ingengenes.entity.NewDinos.fells(speciesId()) <= 0.0D) this.goalSelector.addGoal(before(DinoEatGoal.class), new com.ingen.ingengenes.entity.ai.DinoGeneGoals.Gnaw(this));
            }
            case CROW_WIT -> {
                if (this.getNavigation() instanceof net.minecraft.world.entity.ai.navigation.GroundPathNavigation g) g.setCanOpenDoors(true);
                int first = before(DinoCarcassGoal.class, TemptGoal.class);
                this.goalSelector.addGoal(first, new com.ingen.ingengenes.entity.ai.DinoWitGoals.Gate(this));
                if (!carriesByNature()) this.goalSelector.addGoal(first, new com.ingen.ingengenes.entity.ai.DinoWitGoals.Fetch(this));
            }
            case PAIR_BOND -> keepsToMate();
            case ELECTRIC_SENSE -> this.goalSelector.addGoal(before(DinoEatGoal.class), new com.ingen.ingengenes.entity.ai.DinoGeneGoals.Bill(this));
            case STAR_NOSE -> this.goalSelector.addGoal(before(DinoEatGoal.class), new com.ingen.ingengenes.entity.ai.DinoGeneGoals.StarNose(this));
            case INNER_COMPASS -> this.goalSelector.addGoal(before(DinoHerdGoal.class, com.ingen.ingengenes.entity.ai.DinoTerritoryGoal.class, com.ingen.ingengenes.entity.ai.DinoPairGoal.class), new com.ingen.ingengenes.entity.ai.DinoGeneGoals.WayHome(this));
            case WALL_CLIMBING -> this.navigation = new net.minecraft.world.entity.ai.navigation.WallClimberNavigation(this, this.level());
            default -> { }
        }
    }

    private boolean devoted;

    /** Has a mate for life, or looks for one (ExtraGene.PAIR_BOND); species that pair by nature have their own way (DinoPairGoal). */
    public void keepsToMate() {
        if (devoted || NewDinos.pairs(speciesId())) return;
        devoted = true;
        this.goalSelector.addGoal(before(DinoHerdGoal.class, com.ingen.ingengenes.entity.ai.DinoTerritoryGoal.class), new com.ingen.ingengenes.entity.ai.DinoGeneGoals.Devotion(this));
    }

    /** One of its kind wants it there (ExtraGene.INFRASOUND, BEE_DANCE); it goes when nothing else matters more. */
    public void callTo(net.minecraft.core.BlockPos where, int ticks) {
        if (!answers) {
            answers = true;
            this.goalSelector.addGoal(before(DinoEatGoal.class), new com.ingen.ingengenes.entity.ai.DinoGeneGoals.Answer(this));
        }
        calledTo = where;
        calledUntil = this.tickCount + ticks;
    }

    @Nullable
    public net.minecraft.core.BlockPos calledTo() { return calledTo != null && calledUntil > this.tickCount ? calledTo : null; }

    void showTrait(int bits) { if (this.entityData.get(DATA_TRAIT) != bits) this.entityData.set(DATA_TRAIT, bits); }
    void showTail(float share) { this.entityData.set(DATA_TAIL, Mth.clamp(share, 0.0F, 1.0F)); }

    /** ExtraTraits.TUCK_*: pulled in under its shell, or rolled up. */
    public int tucked() { return this.entityData.get(DATA_TRAIT) & 3; }
    /** ExtraTraits.MOOD_*. */
    public int traitMood() { return this.entityData.get(DATA_TRAIT) >> 2 & 7; }
    /** Has not moved for a while, so that its skin could take the colours of the place. */
    public boolean sparking() { return (this.entityData.get(DATA_TRAIT) & 512) != 0; }

    public boolean settledIn() { return (this.entityData.get(DATA_TRAIT) & 32) != 0; }
    /** 1 = all of it, 0 = just dropped (ExtraGene.DROP_TAIL). */
    public float tailLeft() { return this.entityData.get(DATA_TAIL); }

    /** Client: how far it is tucked in, how white the winter coat is, how strong each mood shows and how much of the ground is on its skin; 0..1, one step a tick. */
    private final float[] looks = new float[17], looksBefore = new float[17];
    private int groundColour = 0xFFFFFF;
    public static final int LOOK_TUCK = 0, LOOK_WINTER = 1, LOOK_MOOD = 2, LOOK_GROUND = 5, LOOK_BRISTLE = 6, LOOK_SAIL = 7, LOOK_CRAWL = 8, LOOK_CLEAR = 9, LOOK_SLIDE = 10, LOOK_HEAT = 11, LOOK_FROST = 12, LOOK_PUNCH = 13, LOOK_LEAF = 14, LOOK_UV = 15, LOOK_SPENT = 16;

    public float look(int which, float partialTick) { return Mth.lerp(partialTick, looksBefore[which], looks[which]); }
    public int groundColour() { return groundColour; }

    /** Clear skin (ExtraGene.GLASS_BODY); asleep the blood goes into the liver and hardly more than an outline is left. */
    @Override
    public boolean glassy() { return hasGene(com.ingen.ingengenes.genetics.ExtraGene.GLASS_BODY); }

    @Override
    public float solid(float partialTick) { return 1.0F - 0.86F * look(LOOK_CLEAR, partialTick); }

    private void tickLooks() {
        System.arraycopy(looks, 0, looksBefore, 0, looks.length);
        if (tucked() != 0) lastTuck = tucked();
        looks[LOOK_TUCK] = Mth.approach(looks[LOOK_TUCK], tucked() != 0 ? 1.0F : 0.0F, tuckKind() == ExtraTraits.TUCK_EARTH ? 0.05F : 0.12F);
        looks[LOOK_SAIL] = Mth.approach(looks[LOOK_SAIL], ExtraTraits.sails(this) && !this.onGround() && !this.isInWater() && !this.isPassenger() && this.yo - this.getY() > 0.03D ? 1.0F : 0.0F, 0.2F);
        looks[LOOK_BRISTLE] = Mth.approach(looks[LOOK_BRISTLE], traitMood() == ExtraTraits.MOOD_ANGRY || traitMood() == ExtraTraits.MOOD_AFRAID ? 1.0F : 0.0F, 0.14F);
        float flat = hasGene(com.ingen.ingengenes.genetics.ExtraGene.LEGLESS) && !this.isInWater() ? 1.0F : 0.0F;
        looks[LOOK_CLEAR] = Mth.approach(looks[LOOK_CLEAR], isDinoSleeping() && this.isAlive() && glassy() ? 1.0F : 0.0F, isDinoSleeping() ? 0.008F : 0.03F);
        looks[LOOK_SLIDE] = Mth.approach(looks[LOOK_SLIDE], (this.entityData.get(DATA_TRAIT) & 64) != 0 && this.isAlive() ? 1.0F : 0.0F, 0.12F);
        looks[LOOK_SPENT] = Mth.approach(looks[LOOK_SPENT], (this.entityData.get(DATA_TRAIT) & 8192) != 0 ? 1.0F : 0.0F, 0.02F);
        looks[LOOK_UV] = Mth.approach(looks[LOOK_UV], (this.entityData.get(DATA_TRAIT) & 4096) != 0 && this.isAlive() ? 1.0F : 0.0F, 0.06F);
        looks[LOOK_LEAF] = Mth.approach(looks[LOOK_LEAF], (this.entityData.get(DATA_TRAIT) & 2048) != 0 && this.isAlive() ? 1.0F : 0.0F, 0.015F);
        boolean out = (this.entityData.get(DATA_TRAIT) & 1024) != 0;
        looks[LOOK_PUNCH] = Mth.approach(looks[LOOK_PUNCH], out ? 1.0F : 0.0F, out ? 0.6F : 0.09F);
        for (int i = 0; i < 2; i++) {
            float used = (this.entityData.get(DATA_TRAIT) & 128 << i) != 0 ? 1.0F : 0.0F;
            looks[LOOK_HEAT + i] = this.tickCount < 20 ? used : Mth.approach(looks[LOOK_HEAT + i], used, 0.01F);
        }
        looks[LOOK_CRAWL] = Mth.approach(looks[LOOK_CRAWL], flat, 0.08F);
        if (this.tickCount < 5) looks[LOOK_CRAWL] = looksBefore[LOOK_CRAWL] = flat;
        for (int i = 0; i < 3; i++) looks[LOOK_MOOD + i] = Mth.approach(looks[LOOK_MOOD + i], traitMood() == i + 1 ? 1.0F : 0.0F, 0.04F);
        if (this.tickCount % 20 == 1) {
            boolean white = hasGene(com.ingen.ingengenes.genetics.ExtraGene.WINTER_COAT) && ExtraTraits.snowy(this);
            if (this.tickCount < 20) looks[LOOK_WINTER] = looksBefore[LOOK_WINTER] = white ? 1.0F : 0.0F;
            winterNow = white;
        }
        looks[LOOK_WINTER] = Mth.approach(looks[LOOK_WINTER], winterNow ? 1.0F : 0.0F, 0.005F);
        boolean hides = settledIn() && hasGene(com.ingen.ingengenes.genetics.ExtraGene.LIVING_CAMOUFLAGE);
        looks[LOOK_GROUND] = Mth.approach(looks[LOOK_GROUND], hides ? 1.0F : 0.0F, 0.025F);
        if (hides && this.tickCount % 10 == 0) {
            int c = this.level().getBlockState(getOnPos()).getMapColor(this.level(), getOnPos()).col;
            if (c != 0) groundColour = net.minecraft.util.FastColor.ARGB32.lerp(0.18F, 0xFF000000 | c, 0xFFFFFFFF) & 0xFFFFFF;
        }
    }

    private boolean winterNow;
    private int lastTuck;

    /** Under the ground (ExtraGene.TUNNELLER): nobody sees, touches or hurts it. */
    public boolean underGround() { return tucked() == ExtraTraits.TUCK_EARTH; }

    /** Client: which of them it is, also while it opens again. */
    public int tuckKind() { return lastTuck; }

    /** Turns on this one, although its kind would run (ExtraGene.FEARLESS). */
    void standsUp(LivingEntity foe, int ticks) {
        corneredUntil = this.tickCount + ticks;
        alarmTicks = 0;
        if (this.getTarget() == null) setTarget(foe);
    }

    /** A female lays without a mate (ExtraGene.VIRGIN_BIRTH). */
    void layAlone(ServerLevel level) {
        DinoEggData egg = eggOf(level, this, this);
        egg = new DinoEggData(egg.species(), egg.genome(), egg.mother(), "", egg.motherDna(), "", egg.mutations(), egg.mutation(), egg.generation(), Math.min(egg.stress(), 20)).withExtras(egg.extras());
        ItemEntity drop = new ItemEntity(level, getX(), getY() + 0.3D, getZ(), DinoEggItem.create(egg));
        drop.setDefaultPickUpDelay();
        level.addFreshEntity(drop);
        level.playSound(null, this.blockPosition(), SoundEvents.SNIFFER_EGG_PLOP, this.getSoundSource(), 1.0F, 1.0F);
        this.setAge(restAfterEggs());
        this.resetLove();
    }

    void changeSex() {
        float share = this.getHealth() / this.getMaxHealth();
        this.entityData.set(DATA_MALE, !isMale());
        applyDimorphismModifiers(isMale());
        this.setHealth(share * this.getMaxHealth());
        this.refreshDimensions();
    }

    private int restAfterEggs() {
        return traits == null ? BREED_COOLDOWN : (int) (BREED_COOLDOWN * traits.restAfterEggs());
    }

    @Override
    public boolean canFreeze() {
        return (this.entityData.get(DATA_TRAIT) & 256) == 0 && !hasGene(com.ingen.ingengenes.genetics.ExtraGene.ANTIFREEZE) && !hasGene(com.ingen.ingengenes.genetics.ExtraGene.BELLY_SLIDE) && !hasGene(com.ingen.ingengenes.genetics.ExtraGene.BEAR_FAT) && super.canFreeze();
    }

    @Override
    public boolean onClimbable() {
        return hasGene(com.ingen.ingengenes.genetics.ExtraGene.WALL_CLIMBING) && this.horizontalCollision && !isDinoSleeping() || super.onClimbable();
    }

    @Override
    public boolean addEffect(net.minecraft.world.effect.MobEffectInstance effect, @Nullable Entity from) {
        return super.addEffect(traits == null ? effect : traits.weaken(effect), from);
    }

    // ------------------------------------------------------------------ genetics accessors
    public DnaGenome genome() {
        try {
            return new DnaGenome(this.entityData.get(DATA_DNA));
        } catch (IllegalArgumentException e) {
            return DnaGenome.createDefault(getVariant(), new Random(getUUID().getLeastSignificantBits()));
        }
    }

    /** Value 5-100 of a gene (100 size, 110 aggression, 120 skin, 130 speed/race, 140 night vision, 150 regeneration). */
    public int gene(int geneId) {
        return genome().readLocusValue(geneId);
    }

    public DinoMutation getMutation() {
        return DinoMutation.byId(this.entityData.get(DATA_MUTATION));
    }

    /** Parents as synced to the client: [mother, father, motherDna, fatherDna, generation]; empty strings if wild. */
    public String[] lineage() {
        String[] parts = this.entityData.get(DATA_LINEAGE).split("\\|", -1);
        String[] out = {"", "", "", "", "0"};
        for (int i = 0; i < out.length && i < parts.length; i++) out[i] = parts[i];
        return out;
    }

    public int generation() {
        return generation;
    }

    /** Short name written into eggs: the name tag, or "#" + the first hex digits of the UUID. */
    public String lineageName() {
        if (hasCustomName() && getCustomName() != null) return getCustomName().getString();
        return "#" + getUUID().toString().substring(0, 4).toUpperCase(java.util.Locale.ROOT);
    }

    @Override
    public int tint() {
        int tint = getMutation().tint;
        if (!this.isDeadOrDying()) return tint;
        // 2.0.58: an eaten body turns dark red-brown
        float left = this.entityData.get(DATA_MEAT);
        float r = 0.6F + 0.4F * left, gb = 0.3F + 0.7F * left;
        return (int) (((tint >> 16) & 0xFF) * r) << 16 | (int) (((tint >> 8) & 0xFF) * gb) << 8 | (int) ((tint & 0xFF) * gb);
    }

    @Override
    public ResourceLocation getActiveTexture() {
        DinoVariant[] values = DinoVariant.values();
        int idx = Math.max(0, Math.min(values.length - 1, this.entityData.get(DATA_VARIANT)));
        return values[idx].resolveTexture(speciesId(), this.entityData.get(DATA_MALE));
    }

    public DinoVariant getVariant() {
        DinoVariant[] values = DinoVariant.values();
        return values[Math.max(0, Math.min(values.length - 1, this.entityData.get(DATA_VARIANT)))];
    }

    public boolean isMale() {
        return this.entityData.get(DATA_MALE);
    }

    // ------------------------------------------------------------------ growth (2.0.11)
    @Override
    public float growth() {
        return this.entityData.get(DATA_GROWTH);
    }

    public void setGrowth(float value) {
        this.growthServer = Mth.clamp(value, 0.0F, 1.0F);
        this.entityData.set(DATA_GROWTH, this.growthServer);
        this.refreshDimensions();
    }

    /** Ticks from hatchling to adult (DinoSpecies): one Minecraft day for a raptor, about six for a brachiosaurus. */
    public int ticksToAdult() {
        return hasGene(com.ingen.ingengenes.genetics.ExtraGene.FAST_GROWTH) ? Math.max(1, species().ticksToAdult() * 2 / 5) : species().ticksToAdult();
    }

    @Override
    public boolean isBaby() {
        return growth() < 0.5F;
    }

    /** Vanilla calls this for spawn-egg offspring; InGen growth replaces the vanilla baby timer. */
    @Override
    public void setBaby(boolean baby) {
        setGrowth(baby ? 0.0F : 1.0F);
    }

    @Override
    public float getAgeScale() {
        return Mth.lerp(growth(), species().hatchlingScale(), 1.0F);
    }

    /**
     * 2.0.12: jaws, horns and tails reach past the hitbox in proportion to the real body length
     * (a T. rex bites about 3 blocks out, a raptor keeps the vanilla reach).
     */
    @Override
    protected AABB getAttackBoundingBox() {
        double reach = species().attackReach() * getAgeScale() * getScale();
        return this.getBoundingBox().inflate(Math.max(0.8D, reach), 0.0D, Math.max(0.8D, reach));
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (DATA_EXTRAS.equals(key) && this.level().isClientSide) {
            java.util.EnumSet<com.ingen.ingengenes.genetics.ExtraGene> genes = com.ingen.ingengenes.genetics.ExtraGenes.parse(extras());
            traits = genes.isEmpty() ? null : new ExtraTraits(this, genes);
            this.refreshDimensions();
        }
        if (DATA_GROWTH.equals(key)) {
            this.refreshDimensions();
        }
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (NewDinos.hoists(speciesId())) hoist().tick();
        if (NewDinos.mires(speciesId())) wrest().tick();
        if (NewDinos.hooks(speciesId()) && !this.level().isClientSide) hook().tick();
        if (NewDinos.cradles(speciesId()) || NewDinos.snatches(speciesId()) || NewDinos.boosts(speciesId())) tickCradle();
        if (NewDinos.dusts(speciesId())) tickDust();
        if (trims != null && !this.level().isClientSide && this.isAlive()) trims.tick();
        if (splinter != null && !this.level().isClientSide && this.isAlive()) splinter.tick();
        if (nesting != null && !this.level().isClientSide && this.isAlive()) nesting.tick();
        if (volts > 0 && !this.level().isClientSide && this.isAlive()) crackle();
        if (dew > 0 && !this.level().isClientSide && this.isAlive() && this.tickCount % (24 / dew) == 0) drip(ParticleTypes.FALLING_WATER, 1);
        if (this.level().isClientSide && traits != null) tickLooks();
        if (!this.level().isClientSide) clatter();
        else if (NewDinos.cranes(speciesId())) tickCraneAim();
        else if (NewDinos.blushes(speciesId())) tickBlush();
        if (!this.level().isClientSide && this.growthServer < 1.0F && this.isAlive()) {
            this.growthServer = Math.min(1.0F, this.growthServer + 1.0F / ticksToAdult());
            if (this.tickCount % 40 == 0 || this.growthServer >= 1.0F) {
                setGrowth(this.growthServer);
            }
        }
        // 2.0.12: regeneration gene (150) at 70+ heals 1 health every 5 seconds
        if (!this.level().isClientSide && this.tickCount % 100 == 0 && this.isAlive()
                && this.getHealth() < this.getMaxHealth() && gene(DnaGenome.GENE_REGENERATION) >= 70) {
            this.heal(1.0F);
        }
        if (!this.level().isClientSide && this.isAlive()) {
            aberrantBehaviour();
            tickNeeds();
            if (traits != null) traits.tick();
            tickHeld();
            tracks().tick();
            if (NewDinos.treads(speciesId())) tread().tick();
            if (cracker != null) com.ingen.ingengenes.entity.ai.DinoCrackGoal.scare(this);
            if (sower != null) sower.tick();
        }
        if (isDinoSleeping()) {
            this.getNavigation().stop();
        }
        if (this.level().isClientSide && winged()) flightAttitude();
        // 2.0.44: client side, opens the wings while it is really falling (position based: motion is not reliably synced)
        if (this.level().isClientSide && glides()) {
            boolean falling = !this.onGround() && !this.isInWater() && !this.isPassenger() && this.yo - this.getY() > 0.04D;
            this.glideTicks = falling ? 5 : Math.max(0, this.glideTicks - 1);
        }
        // 2.0.11: Microraptor glides on its four feathered wings instead of falling
        if (glides() && this.isAlive() && flight() == FLIGHT_NONE && !this.onGround() && this.getDeltaMovement().y < -0.08D) {
            this.setDeltaMovement(this.getDeltaMovement().multiply(1.0D, 0.6D, 1.0D));
            this.resetFallDistance();
        }
    }

    // ------------------------------------------------------------------ behaviour (2.0.23)
    public DinoTemperament temperament() {
        return DinoTemperament.of(speciesId());
    }

    @Override
    public int dinoAction() {
        return this.entityData.get(DATA_ACTION);
    }

    public void setDinoAction(int action) {
        if (this.entityData.get(DATA_ACTION) != action) this.entityData.set(DATA_ACTION, action);
    }

    public float hunger() { return hunger; }
    public float thirst() { return thirst; }
    public float boredom() { return boredom; }
    public boolean hungry() { return hunger >= 60.0F; }
    public boolean starving() { return hunger >= 90.0F; }
    /** 2.0.57: an adult hunts before it is hungry itself when there are hungry hatchlings of its species around. */
    public boolean huntsForYoung() { return youngHungry; }

    private boolean checkYoung() {
        if (growth() < 1.0F || !temperament().hunts()) return false;
        for (BaseDinoEntity m : DinoSenses.mates(this, 48.0D)) {
            if (m.growth() < 0.5F && m.hunger >= 45.0F) return true;
        }
        return false;
    }

    /** 2.0.57: body mass in kg right now (age, sex and size gene included). */
    public double bodyMass() {
        return species().massKg() * Math.pow(getAgeScale() * getScale(), 3.0D);
    }
    public int alarmTicks() { return alarmTicks; }
    @Nullable
    public net.minecraft.world.phys.Vec3 alarmFrom() { return alarmFrom; }
    public int huntCooldown() { return huntCooldown; }
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoTune tune;

    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoSingGoal song;

    /** The song it is taking part in right now. */
    @Nullable
    public com.ingen.ingengenes.entity.ai.DinoSingGoal song() { return song; }
    public void song(@Nullable com.ingen.ingengenes.entity.ai.DinoSingGoal now) { song = now; }

    /** What it has heard on note blocks; only for species that sing. */
    @Nullable
    public com.ingen.ingengenes.entity.ai.DinoTune tune() {
        if (tune == null && NewDinos.sings(speciesId())) tune = new com.ingen.ingengenes.entity.ai.DinoTune(this);
        return tune;
    }

    @Override
    public void updateDynamicGameEventListener(java.util.function.BiConsumer<net.minecraft.world.level.gameevent.DynamicGameEventListener<?>, net.minecraft.server.level.ServerLevel> to) {
        super.updateDynamicGameEventListener(to);
        if (this.level() instanceof net.minecraft.server.level.ServerLevel server && tune() != null) to.accept(tune().ears(), server);
    }

    public boolean mayBoom() { return this.tickCount >= quietUntil; }
    public void quiet(int ticks) { quietUntil = this.tickCount + ticks; }
    public void setHuntCooldown(int ticks) { huntCooldown = ticks; }
    public int feedTicks() { return feedTicks; }
    public int restAfterMeal() { return restAfterMeal; }
    public int disputeCooldown() { return disputeCooldown; }
    public void setDisputeCooldown(int ticks) { disputeCooldown = ticks; }
    @Nullable
    public BaseDinoEntity socialPartner() {
        if (socialPartner != null && !socialPartner.isAlive()) clearSocial();
        return socialPartner;
    }
    public int socialKind() { return socialKind; }
    public boolean socialChaser() { return socialChaser; }

    public void setSocial(BaseDinoEntity partner, int kind, boolean chaser) {
        this.socialPartner = partner;
        this.socialKind = kind;
        this.socialChaser = chaser;
    }

    public void clearSocial() {
        this.socialPartner = null;
        this.socialKind = SOCIAL_NONE;
        this.socialChaser = false;
    }

    // ------------------------------------------------------------------ carcass, rank and territory (2.0.58)
    /** Edible kilos left on this dead body (0 while alive). */
    private float meat;
    private int carcassTicks;
    @Nullable
    private BaseDinoEntity eatingFrom;
    @Nullable
    private BaseDinoEntity kill;
    /** Won and lost contests move the rank a little, -0.3 to 0.3. */
    private float rank;
    @Nullable
    private net.minecraft.core.BlockPos home;
    private int expelledTicks;
    /** Knocked down and held by a pouncing hunter: lies on its side of the fight, cannot walk or bite. */
    private int heldTicks;
    @Nullable
    private net.minecraft.world.phys.Vec3 expelledFrom;
    private int territoryCooldown;

    public float meat() { return this.isDeadOrDying() ? meat : 0.0F; }

    /**
     * Another animal takes a bite worth so many hunger points: a full stomach is a fifth of its own mass.
     * Returns the hunger points it really got.
     */
    public float eatMeat(BaseDinoEntity eater, float points) {
        if ((hasGene(com.ingen.ingengenes.genetics.ExtraGene.TOXIC_FLESH) || hasGene(com.ingen.ingengenes.genetics.ExtraGene.POISON_SKIN)) && !eater.hasGene(com.ingen.ingengenes.genetics.ExtraGene.VULTURE_STOMACH) && !eater.hasEffect(net.minecraft.world.effect.MobEffects.POISON)) ExtraTraits.poison(eater);
        float kgPerPoint = (float) Math.max(0.001D, eater.bodyMass() * 0.2D / 100.0D);
        float kg = Math.min(meat, points * kgPerPoint);
        meat -= kg;
        if (meat < 0.001F) meat = 0.0F;
        this.entityData.set(DATA_MEAT, (float) Mth.clamp(meat / Math.max(0.01D, edibleMass()), 0.0D, 1.0D));
        return kg / kgPerPoint;
    }

    /** How often a hunter with strong arms tore this body open (DinoRipGoal). */
    private int opened;
    public int timesOpened() { return opened; }

    /** A piece comes off: that share of all it had. */
    public void open(float share) {
        opened++;
        meat = Math.max(0.001F, meat - (float) edibleMass() * share);
        this.entityData.set(DATA_MEAT, (float) Mth.clamp(meat / Math.max(0.01D, edibleMass()), 0.0D, 1.0D));
    }

    /** A bird tears off so many kilos (LivingFlyGoal). */
    public void pickAt(float kg) {
        meat = Math.max(0.0F, meat - kg);
        this.entityData.set(DATA_MEAT, (float) Mth.clamp(meat / Math.max(0.01D, edibleMass()), 0.0D, 1.0D));
    }

    /** How long a body lies before it is gone. */
    private int decay() { return (int) Mth.clamp(6000.0D * Math.pow(bodyMass() / 75.0D, 0.25D), 1200.0D, 24000.0D); }

    /** 2.0.77: a body that has lain for more than half its time is rotten; flies hang over it. */
    public boolean rotten() { return meat() > 0.0F && carcassTicks < decay() / 2; }

    /** Rotten meat: worth half, and now and then it makes the eater weak and slow for half a minute. Not one with the stomach of a vulture. */
    public float rottenMeal(float points) {
        if (hasGene(com.ingen.ingengenes.genetics.ExtraGene.VULTURE_STOMACH)) return points;
        if (this.getRandom().nextInt(4) == 0) {
            this.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.WEAKNESS, 600));
            this.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, 600));
        }
        return points * 0.5F;
    }

    private double edibleMass() { return bodyMass() * 0.6D; }

    @Override
    public void die(DamageSource source) {
        if (traits != null && !this.isRemoved() && !this.dead && traits.startOver(source)) return;
        if (nesting != null && !this.level().isClientSide) nesting.drop();
        dropGift();
        if (splinter != null && !this.level().isClientSide) splinter.drop();
        if (wells != null && this.level() instanceof ServerLevel server) wells.fill(server);
        boolean first = !this.isRemoved() && !this.dead;
        super.die(source);
        if (!first || !this.dead || this.level().isClientSide) return;
        setDinoSleeping(false);
        setFlight(FLIGHT_NONE);
        setDinoAction(DinoAnimations.ACT_NONE);
        this.getNavigation().stop();
        // the /kill command and the void leave nothing behind
        if (source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) return;
        if (grit > 0 && this.level().getGameRules().getBoolean(net.minecraft.world.level.GameRules.RULE_DOMOBLOOT)) this.spawnAtLocation(new ItemStack(net.minecraft.world.item.Items.FLINT, grit));
        grit = 0;
        meat = (float) edibleMass();
        carcassTicks = decay();
    }

    /** The body stays on the ground until it is eaten or rots away: about 2 minutes for a compy, 15 for a T. rex. */
    @Override
    protected void tickDeath() {
        if (this.level().isClientSide) {
            if (this.deathTime < 20) this.deathTime++;
            return;
        }
        if (meat <= 0.0F || --carcassTicks <= 0) {
            super.tickDeath();
            return;
        }
        if (this.deathTime < 19) this.deathTime++;
        if (carcassTicks % 10 == 0 && rotten() && this.level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.MYCELIUM, getX(), getY() + getBbWidth() * 0.6D, getZ(), 3, getBbWidth() * 0.4D, 0.3D, getBbWidth() * 0.4D, 0.0D);
    }

    @Override
    public boolean isPickable() {
        return this.isAlive() && !underGround() && super.isPickable();
    }

    @Nullable
    public BaseDinoEntity eatingFrom() { return eatingFrom; }
    public void setEatingFrom(@Nullable BaseDinoEntity body) { eatingFrom = body; }

    /** The body of the animal it just killed, once. */
    @Nullable
    public BaseDinoEntity takeKill() {
        BaseDinoEntity k = kill;
        kill = null;
        return k != null && !k.isRemoved() && k.meat() > 0.0F ? k : null;
    }

    /** The body it just killed, still to be eaten (null when there is none). */
    @Nullable
    public BaseDinoEntity freshKill() { return kill != null && !kill.isRemoved() && kill.meat() > 0.0F ? kill : null; }
    public void setKill(BaseDinoEntity body) { kill = body; }

    /** Species that hid this dead body (DinoStashGoal), or null. */
    @Nullable
    private String stashedBy;
    public boolean isStashed() { return stashedBy != null; }
    public void stash(String species) { stashedBy = species; }

    /** Other meat eaters only find a hidden body when they come across it. */
    public boolean hiddenFrom(BaseDinoEntity eater) {
        return stashedBy != null && !stashedBy.equals(eater.speciesId()) && this.distanceToSqr(eater) > 49.0D;
    }

    /** Who gives way to whom: body mass first, then aggression gene, contests won and health. */
    public double dominance() {
        return bodyMass() * (0.8D + gene(DnaGenome.GENE_AGGRESSION) * 0.004D + rank) * (0.7D + 0.3D * getHealth() / Math.max(1.0F, getMaxHealth()));
    }

    public void contestResult(boolean won) { rank = Mth.clamp(rank + (won ? 0.1F : -0.1F), -0.3F, 0.3F); }

    /** Middle of the territory; it moves when the animal was taken somewhere else. */
    public net.minecraft.core.BlockPos home() {
        if (traits != null && traits.nest() != null) return traits.nest(); // it never forgets where it hatched
        if (home != null && flight() != FLIGHT_NONE) return home; // 2.0.60: a flyer moves house only by landing
        double far = territoryRadius() * 2.0D;
        if (home == null || this.isLeashed() || this.isPassenger() || home.distSqr(this.blockPosition()) > far * far) settle();
        return home;
    }

    public void settle() { home = this.blockPosition(); }

    /** Compsognathus 23 blocks, Deinonychus 30, T. rex 51. */
    public double territoryRadius() { return 16.0D + 6.0D * Math.pow(species().massKg(), 0.2D); }

    public boolean inTerritory(net.minecraft.world.phys.Vec3 pos) {
        return pos.distanceToSqr(net.minecraft.world.phys.Vec3.atBottomCenterOf(home())) <= territoryRadius() * territoryRadius();
    }

    public int territoryCooldown() { return territoryCooldown; }
    public void setTerritoryCooldown(int ticks) { territoryCooldown = ticks; }
    public int expelledTicks() { return expelledTicks; }
    private int corneredUntil;
    public boolean cornered() { return corneredUntil > this.tickCount; }
    /** A plant-eater that would run turns on this one for so many ticks instead (DinoBond). */
    public void standsUpTo(LivingEntity foe, int ticks) {
        corneredUntil = this.tickCount + ticks;
        setTarget(foe);
    }
    @Nullable
    public net.minecraft.world.phys.Vec3 expelledFrom() { return expelledFrom; }

    /** Driven out of somebody's territory: runs from that spot (DinoTerritoryGoal). */
    /** 2.0.59: a dinosaur that is running away does not turn back for another bite. */
    @Override
    public void setTarget(@Nullable LivingEntity target) {
        if (target != null && traits != null && (traits.spares(target) || traits.tucked())) target = null;
        super.setTarget(expelledTicks > 0 || target != null && (splinter != null && splinter.refuses(target) || carve != null && carve.refuses(this, target) || SkinPoison.refuses(this, target)) ? null : target);
    }

    public void expel(net.minecraft.world.phys.Vec3 from, int ticks) {
        if (hasGene(com.ingen.ingengenes.genetics.ExtraGene.FEARLESS)) return; // goes when it wants to
        expelledFrom = from;
        expelledTicks = ticks;
        super.setTarget(null);
        if (isDinoSleeping()) setDinoSleeping(false);
    }

    /** What lives on spiders is not harmed by their poison (NewDinos.stamps), nor a venomous one by its own venom (NewDinos.envenoms). */
    @Override
    public boolean canBeAffected(net.minecraft.world.effect.MobEffectInstance effect) {
        return (traits == null || traits.takes(effect)) && !(effect.is(net.minecraft.world.effect.MobEffects.POISON) && NewDinos.stamps(speciesId())) && !(NewDinos.envenoms(speciesId()) && effect.getEffect().value() instanceof com.ingen.ingengenes.effect.DrowseEffect) && super.canBeAffected(effect);
    }

    /** Ate something: hunger goes down, it heals a little and soon wants a rest. */
    public void feed(float amount) {
        hunger = Math.max(0.0F, hunger - amount);
        restAfterMeal = 600;
        if (this.getHealth() < this.getMaxHealth()) this.heal(2.0F);
        if (traits != null) traits.ate();
    }

    /** Gave away some of what it had eaten. */
    public void share(float amount) {
        hunger = Math.min(100.0F, hunger + amount);
    }

    /** One of its herd found water: a little thirst is enough to come. */
    public void callToWater() {
        if (thirst >= 15.0F) thirst = Math.max(thirst, 50.0F);
    }

    public void quench() {
        thirst = 0.0F;
    }

    public void amuse(float amount) {
        boredom = Math.max(0.0F, boredom - amount);
    }

    public void playEatSound() {
        this.playEatingSound();
    }

    /** Species call, pitched by body size: a roar for big predators, a honk for duck-bills, chirps for the small. */
    public void callSound() {
        float pitch = Mth.clamp(1.6F - getBbHeight() * 0.25F, 0.5F, 1.8F);
        DinoTemperament temp = temperament();
        net.minecraft.sounds.SoundEvent sound;
        if (NewDinos.booms(speciesId())) { // heard from afar
            this.playSound(SoundEvents.NOTE_BLOCK_DIDGERIDOO.value(), 2.5F, com.ingen.ingengenes.entity.ai.DinoBoomGoal.pitch(this));
            return;
        }
        if (NewDinos.sings(speciesId())) {
            com.ingen.ingengenes.entity.ai.DinoSingGoal.voices(this, com.ingen.ingengenes.entity.ai.DinoSingGoal.pitch(this), 1.0F);
            return;
        }
        if (NewDinos.answers(speciesId())) {
            this.playSound(SoundEvents.NOTE_BLOCK_DIDGERIDOO.value(), 2.5F, com.ingen.ingengenes.entity.ai.DinoAnswerGoal.pitch(this));
            return;
        }
        if ("parasaurolophus".equals(speciesId()) || NewDinos.pairs(speciesId())) {
            sound = SoundEvents.NOTE_BLOCK_DIDGERIDOO.value();
        } else if (temp.hunts() && getBbHeight() >= 2.0F) {
            sound = SoundEvents.RAVAGER_ROAR;
        } else if (getBbHeight() < 1.0F) {
            sound = SoundEvents.PARROT_AMBIENT;
        } else if (temp.diet() == DinoTemperament.Diet.HERBIVORE) {
            sound = SoundEvents.CAMEL_AMBIENT;
        } else {
            sound = SoundEvents.RAVAGER_AMBIENT;
        }
        this.playSound(sound, 1.0F + getBbHeight() * 0.1F, pitch);
    }

    /** Lost a contest or got a scare: walk off away from that spot. */
    public void retreatFrom(net.minecraft.world.phys.Vec3 from) {
        net.minecraft.world.phys.Vec3 away = net.minecraft.world.entity.ai.util.DefaultRandomPos.getPosAway(this, 14, 5, from);
        if (away != null) this.getNavigation().moveTo(away.x, away.y, away.z, DinoSpecies.STROLL_MULT * 2.0D);
    }

    /** A herd/pack mate was attacked: skittish species run, the others face the attacker. */
    public void alarm(net.minecraft.world.phys.Vec3 from, int ticks) {
        if (hasGene(com.ingen.ingengenes.genetics.ExtraGene.FEARLESS) && growth() >= 0.5F) return;
        boolean first = this.alarmTicks <= 0;
        this.alarmFrom = from;
        this.alarmTicks = Math.max(this.alarmTicks, ticks);
        if (isDinoSleeping()) setDinoSleeping(false);
        if (first && traits != null) traits.scared(from, ticks);
    }

    /** True on the nights this herd animal keeps watch (one in about five herd members, re-rolled each day). */
    public boolean isSentinel() {
        if (temperament().social() != DinoTemperament.Social.HERD || growth() < 1.0F) return false;
        long day = this.level().getDayTime() / 24000L;
        if (sentinelChecked != day) {
            sentinelChecked = day;
            sentinelDay = this.random.nextInt(5) == 0 ? day : -1L;
        }
        return sentinelDay == day;
    }

    public boolean isHeld() { return heldTicks > 0; }

    /** The bigger one of its own kind that stands before it (DinoDevourGoal); it has to say so every tick. */
    @Nullable
    private BaseDinoEntity bully;
    private int bulliedUntil;
    private boolean cowersLow;

    @Nullable
    public BaseDinoEntity cowersFrom() { return bully != null && bully.isAlive() && bulliedUntil > this.tickCount ? bully : null; }
    /** Already pressed to the ground, not only watching the other one come. */
    public boolean cowersLow() { return cowersLow; }

    public void cower(@Nullable BaseDinoEntity from, boolean low) {
        bully = from;
        bulliedUntil = this.tickCount + 5;
        cowersLow = low;
    }

    /** A hunter stands on it (DinoHuntGoal, NewDinos.pounces); it gets up again when the hunter lets go or dies. */
    public void hold(int ticks) { if (!hasGene(com.ingen.ingengenes.genetics.ExtraGene.LOOSE_SKIN)) heldTicks = Math.max(heldTicks, ticks); }

    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoHoist hoist;

    /** Lifting prey in its jaws (NewDinos.hoists). */
    public com.ingen.ingengenes.entity.ai.DinoHoist hoist() {
        if (hoist == null) hoist = new com.ingen.ingengenes.entity.ai.DinoHoist(this);
        return hoist;
    }

    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoWrest wrest;

    /** Hauling prey out of the mud (NewDinos.mires). */
    public com.ingen.ingengenes.entity.ai.DinoWrest wrest() {
        if (wrest == null) wrest = new com.ingen.ingengenes.entity.ai.DinoWrest(this);
        return wrest;
    }

    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoHook hook;

    /** Holding on to prey with jaws and claws (NewDinos.hooks). */
    public com.ingen.ingengenes.entity.ai.DinoHook hook() {
        if (hook == null) hook = new com.ingen.ingengenes.entity.ai.DinoHook(this);
        return hook;
    }

    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoWits wits;

    @Nullable
    private com.ingen.ingengenes.nest.DinoNesting nesting;

    /** The eggs it carries and its nest (NewDinos.nests, NewDinos.broods). */
    public com.ingen.ingengenes.nest.DinoNesting nesting() {
        if (nesting == null) nesting = new com.ingen.ingengenes.nest.DinoNesting(this);
        return nesting;
    }

    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoJink jink;
    private int gaggedUntil;

    /** Leaps aside and lets the tail take the bite (NewDinos.jinks). */
    public com.ingen.ingengenes.entity.ai.DinoJink jink() {
        if (jink == null) jink = new com.ingen.ingengenes.entity.ai.DinoJink(this);
        return jink;
    }

    /** Bit into feathers instead of meat: stands and shakes them off for so many ticks (DinoHuntGoal waits). */
    public void gag(int ticks) {
        gaggedUntil = this.tickCount + ticks;
    }

    public boolean gagged() {
        return this.tickCount < gaggedUntil;
    }

    /** What it has learned about its attackers (NewDinos.outwits). */
    public com.ingen.ingengenes.entity.ai.DinoWits wits() {
        if (wits == null) wits = new com.ingen.ingengenes.entity.ai.DinoWits(this);
        return wits;
    }

    private boolean lifting() { return hoist != null && hoist.active() || hook != null && hook.active() || wrest != null && wrest.active() || snatching; }

    /** What hangs in the jaws does not steer. */
    @Override
    @Nullable
    public LivingEntity getControllingPassenger() {
        return NewDinos.hoists(speciesId()) || NewDinos.cradles(speciesId()) || NewDinos.mires(speciesId()) || NewDinos.snatches(speciesId()) || NewDinos.crosses(speciesId()) || NewDinos.boosts(speciesId()) ? null : super.getControllingPassenger();
    }

    /** What it holds in its jaws hangs there crosswise. */
    @Override
    protected void positionRider(net.minecraft.world.entity.Entity rider, net.minecraft.world.entity.Entity.MoveFunction move) {
        if (NewDinos.cradles(speciesId()) && rider instanceof BaseDinoEntity young && young.getType() == this.getType()) {
            net.minecraft.world.phys.Vec3 at = com.ingen.ingengenes.entity.ai.DinoCradleGoal.jaws(this, cradleAge);
            move.accept(rider, at.x, Math.max(this.getY(), at.y - rider.getBbHeight() * 0.6D), at.z);
            young.setYRot(this.yBodyRot + 90.0F);
            young.yBodyRot = young.yHeadRot = young.getYRot();
            return;
        }
        if (NewDinos.boosts(speciesId())) { // on the hump of its nose: a player sits, its young stands
            net.minecraft.world.phys.Vec3 at = com.ingen.ingengenes.entity.ai.DinoBoostGoal.hump(this, cradleAge);
            move.accept(rider, at.x, Math.max(this.getY(), at.y + (rider instanceof Player ? -0.6D : 0.04D)), at.z);
            if (rider instanceof BaseDinoEntity young) {
                young.setYRot(this.yBodyRot);
                young.yBodyRot = young.yHeadRot = young.getYRot();
            }
            return;
        }
        if (NewDinos.crosses(speciesId()) && rider instanceof Player) { // on its shoulders, astride
            double g = getAgeScale() * getScale();
            net.minecraft.world.phys.Vec3 at = this.position().add(net.minecraft.world.phys.Vec3.directionFromRotation(0.0F, this.yBodyRot).scale(0.34D * g));
            move.accept(rider, at.x, at.y + 1.42D * g - 0.6D, at.z);
            return;
        }
        if (NewDinos.snatches(speciesId()) && com.ingen.ingengenes.entity.ai.DinoSnatchGoal.posed(this)) {
            net.minecraft.world.phys.Vec3 at = com.ingen.ingengenes.entity.ai.DinoSnatchGoal.hands(this, cradleAge, rider.getBbWidth());
            move.accept(rider, at.x, Math.max(this.getY(), at.y - rider.getBbHeight() * 0.7D), at.z);
            if (rider instanceof LivingEntity body && !(rider instanceof Player)) {
                body.setYRot(this.yBodyRot + 90.0F);
                body.yBodyRot = body.yHeadRot = body.getYRot();
            }
            return;
        }
        boolean wrests = NewDinos.mires(speciesId()) && com.ingen.ingengenes.entity.ai.DinoWrest.posed(this);
        if (!wrests && (!NewDinos.hoists(speciesId()) || !com.ingen.ingengenes.entity.ai.DinoHoist.posed(this))) {
            super.positionRider(rider, move);
            return;
        }
        net.minecraft.world.phys.Vec3 at = wrests ? wrest().jaws() : hoist().jaws();
        if (wrests) at = at.add(net.minecraft.world.phys.Vec3.directionFromRotation(0.0F, this.yBodyRot).scale(rider.getBbWidth() * 0.35D)).subtract(0.0D, rider.getBbHeight() * 0.1D, 0.0D); // held by the back
        move.accept(rider, at.x, at.y - rider.getBbHeight() * 0.68D, at.z);
        if (rider instanceof LivingEntity body && !(rider instanceof Player)) {
            body.setYRot(this.yBodyRot + 90.0F);
            body.yBodyRot = body.getYRot();
            body.yHeadRot = body.getYRot();
        }
    }

    private int awedUntil;
    private int concealedUntil;

    /** The strip of the meadow it is grazing (DinoMowGoal). */
    @org.jetbrains.annotations.Nullable
    private com.ingen.ingengenes.entity.ai.DinoMowGoal.Lane lane;

    @org.jetbrains.annotations.Nullable
    public com.ingen.ingengenes.entity.ai.DinoMowGoal.Lane lane() { return lane; }

    public void setLane(@org.jetbrains.annotations.Nullable com.ingen.ingengenes.entity.ai.DinoMowGoal.Lane lane) { this.lane = lane; }

    /** The family hunt it takes part in (DinoDriveGoal). */
    @org.jetbrains.annotations.Nullable
    private com.ingen.ingengenes.entity.ai.DinoDriveGoal.Plan drive;

    @org.jetbrains.annotations.Nullable
    public com.ingen.ingengenes.entity.ai.DinoDriveGoal.Plan drive() { return drive; }

    public void setDrive(com.ingen.ingengenes.entity.ai.DinoDriveGoal.Plan plan) { this.drive = plan; }

    /** Crouched, or keeping its distance on purpose: goes unnoticed most of the time. */
    public boolean sneaks() {
        return dinoAction() == com.ingen.ingengenes.entity.anim.DinoAnimations.ACT_STALK && !NewDinos.mows(speciesId()) || drive != null && drive.against(getTarget()) && drive.secret();
    }


    /** The ring this animal stands in while the herd defends itself (DinoRingGoal). */
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoRingGoal.Ring ring;

    @Nullable
    public com.ingen.ingengenes.entity.ai.DinoRingGoal.Ring ring() { return ring; }

    public void setRing(@Nullable com.ingen.ingengenes.entity.ai.DinoRingGoal.Ring ring) { this.ring = ring; }

    /** Its prey looks bigger than expected (DinoLoomGoal, DinoRingGoal): it stands and hesitates for so many ticks. */
    public void awe(int ticks) { awedUntil = this.tickCount + ticks; }

    public boolean isAwed() { return awedUntil > this.tickCount; }

    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoFlagGoal.Decoy decoy;
    private long fooledAt = -24000L;

    /** It runs after a white tail that is no longer there; null = it knows where its prey is (DinoFlagGoal). */
    @Nullable
    public com.ingen.ingengenes.entity.ai.DinoFlagGoal.Decoy decoy() { return decoy != null && level().getGameTime() < decoy.until() + 20L ? decoy : null; } // runs out by itself when the hunt ended some other way

    /** Game time of the last time that happened. */
    public long fooledAt() { return fooledAt; }

    public void lose(@Nullable com.ingen.ingengenes.entity.ai.DinoFlagGoal.Decoy d) {
        decoy = d;
        if (d != null) fooledAt = d.since();
    }

    /** Keeps still in cover (DinoHideGoal). */
    public void conceal(int ticks) { concealedUntil = this.tickCount + ticks; }

    public boolean isConcealed() { return concealedUntil > this.tickCount; }

    /** A hunter does not make it out, unless it stands right beside it or is one of the few with better eyes. */
    public boolean concealedFrom(BaseDinoEntity hunter) {
        if (traits != null && traits.blendsIn(hunter)) return true;
        if (blends && this.distanceToSqr(hunter) > 64.0D && getDeltaMovement().horizontalDistanceSqr() < 0.0004D) return true;
        return isConcealed() && this.distanceToSqr(hunter) > 20.0D && Math.floorMod(hunter.getId() * 31 + this.getId() * 17, 5) != 0;
    }

    /** Its beak is locked on an enemy (DinoClampGoal). */
    public boolean bitesOn() { return dinoAction() == DinoAnimations.ACT_PIN && NewDinos.clamps(speciesId()); }

    /** Head to head with a rival or a hunter (DinoLockGoal). */
    public boolean locksHorns() { return dinoAction() == DinoAnimations.ACT_LOCK || dinoAction() == DinoAnimations.ACT_LOCKB; }

    /** Side on to an enemy, the spine of the shoulder pointed at it (DinoFlankGoal). */
    public boolean flanking() { return dinoAction() == DinoAnimations.ACT_FLANK || dinoAction() == DinoAnimations.ACT_FLANKB; }

    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoStampedeGoal.Run stampede;

    /** The run it shares with its herd; null = none (DinoStampedeGoal). */
    @Nullable
    public com.ingen.ingengenes.entity.ai.DinoStampedeGoal.Run stampede() { return stampede; }

    public void setStampede(@Nullable com.ingen.ingengenes.entity.ai.DinoStampedeGoal.Run run) { stampede = run; }

    @Nullable
    private BaseDinoEntity ward;

    /** The giant this animal keeps company with; null = none (DinoEscortGoal). */
    @Nullable
    public BaseDinoEntity ward() { return ward; }

    public void setWard(@Nullable BaseDinoEntity w) { ward = w; }

    private int baitUntil;

    /** Plays the cripple: a hunter follows it at a trot (DinoFeignGoal). */
    public boolean isBait() { return baitUntil > this.tickCount; }

    public void setBait(int ticks) { baitUntil = this.tickCount + ticks; }

    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoRelayGoal.Relay relay;

    /** The hunt in which it takes turns with its pack; null = none (DinoRelayGoal). */
    @Nullable
    public com.ingen.ingengenes.entity.ai.DinoRelayGoal.Relay relay() { return relay; }

    public void setRelay(@Nullable com.ingen.ingengenes.entity.ai.DinoRelayGoal.Relay r) { relay = r; }

    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoRefugeGoal.Refuge refuge;

    /** The high ground on which it stands out a storm with its herd; null = none (DinoRefugeGoal). */
    @Nullable
    public com.ingen.ingengenes.entity.ai.DinoRefugeGoal.Refuge refuge() { return refuge; }

    public void setRefuge(@Nullable com.ingen.ingengenes.entity.ai.DinoRefugeGoal.Refuge r) { refuge = r; }

    /** Runs with its herd: whoever is behind it gets tired first. */
    public boolean outlasts() { return stampede != null; }

    @Nullable
    private LivingEntity flankFoe;

    /** Whom it keeps away from its young; null = nobody. */
    @Nullable
    public LivingEntity flankFoe() { return flankFoe; }

    public void setFlankFoe(@Nullable LivingEntity foe) { flankFoe = foe; }

    /** The weight on top, or the enemy in its beak, keeps it where it is. */
    @Override
    public void knockback(double strength, double x, double z) {
        if (!isHeld() && !bitesOn() && !hunkered() && !lifting() && !com.ingen.ingengenes.entity.ai.DinoPlugGoal.shut(this) && !locksHorns()) super.knockback(NewDinos.jousts(speciesId()) && growth() >= 0.9F ? strength * 0.15D : strength, x, z); // one that fights duels stands its ground
    }

    /** Warmth of the sun in the hump (DinoBaskGoal), in ticks until it is gone. */
    public static final int WARM_FULL = 6000;
    private int warmth;
    public int warmth() { return warmth; }
    public boolean isWarm() { return warmth > 600; }

    public void warm(int ticks) {
        boolean was = isWarm();
        warmth = Mth.clamp(warmth + ticks, 0, WARM_FULL);
        if (was != isWarm()) applyWarmth();
    }

    /** A fifth faster while warm (the ground speed is the square of the attribute). */
    private void applyWarmth() {
        AttributeInstance speed = this.getAttribute(Attributes.MOVEMENT_SPEED);
        if (speed == null) return;
        if (isWarm()) speed.addOrUpdateTransientModifier(new AttributeModifier(WARM_SPEED_ID, Math.sqrt(1.2D) - 1.0D, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        else speed.removeModifier(WARM_SPEED_ID);
    }

    /** After the goals had their say, so that the lying pose wins. */
    private void tickHeld() {
        if (heldTicks <= 0) return;
        if (isDinoSleeping()) setDinoSleeping(false);
        this.getNavigation().stop();
        setDinoAction(--heldTicks > 0 && isAlive() ? this.getVehicle() instanceof BaseDinoEntity v && com.ingen.ingengenes.entity.ai.DinoBoostGoal.posed(v) ? DinoAnimations.ACT_ALERT : DinoAnimations.ACT_REST : DinoAnimations.ACT_NONE);
    }

    /** Needs grow once a second; sleep slows hunger and thirst and stops boredom. */
    private void tickNeeds() {
        if (alarmTicks > 0) alarmTicks--;
        if (huntCooldown > 0) huntCooldown--;
        if (feedTicks > 0) feedTicks--;
        if (restAfterMeal > 0) restAfterMeal--;
        if (disputeCooldown > 0) disputeCooldown--;
        if (territoryCooldown > 0) territoryCooldown--;
        if (expelledTicks > 0) expelledTicks--;
        if (this.tickCount % 20 != 0) return;
        if (wells != null && this.level() instanceof ServerLevel server) wells.tick(server);
        if (bond != null) bond.tick();
        if (warmth > 0) warm(isInWaterOrRain() ? -120 : -20);
        float rate = isDinoSleeping() ? 0.5F : 1.0F;
        // 2.0.57: 60 = hungry, after DinoSpecies#hungryHours (1 game hour = 50 s); small bodies, so hatchlings, sooner
        double hours = species().hungryHours(temperament().diet()) * Math.max(0.25D, Math.pow(getAgeScale(), 0.75D));
        if (grit > 0) {
            grind();
            rate *= 1.0F - 0.12F * grit;
        }
        hunger = Math.min(100.0F, hunger + rate * (float) (60.0D / (hours * 50.0D) * (traits == null ? 1.0D : traits.hungerRate())));
        if (court != null) hunger = Math.min(hunger, 25.0F); // the tribute feeds it: it leaves the animals there alone
        if (grit > 0) rate = isDinoSleeping() ? 0.5F : 1.0F; // thirst is not spared
        if (this.tickCount % 100 == 0) youngHungry = checkYoung();
        thirst = Math.min(100.0F, thirst + rate * 20.0F / 240.0F * (traits == null ? 1.0F : (float) traits.thirstRate()));
        if (!isDinoSleeping()) {
            float play = temperament().playfulness() / 50.0F;
            boredom = Math.min(100.0F, boredom + 20.0F / 60.0F * play * (growth() < 0.5F ? 2.0F : 1.0F));
        }
        if (this.getNavigation().isInProgress() && (dinoAction() == DinoAnimations.ACT_REST || dinoAction() == DinoAnimations.ACT_EAT
                || dinoAction() == DinoAnimations.ACT_DRINK)) {
            setDinoAction(DinoAnimations.ACT_NONE); // never slide around in a lying / eating pose
        }
    }

    /** Called by the hunt goal when the prey died: eat at the carcass, then the drops (DinoEatGoal). */
    public void onKill(LivingEntity prey) {
        if (cracker != null && com.ingen.ingengenes.entity.ai.DinoCrackGoal.crushes(this, prey)) { // nothing on it but the bones
            cracker.keen();
            return;
        }
        if (prey instanceof BaseDinoEntity body && body.meat() > 0.0F) {
            kill = body; // 2.0.58: it has to eat it (DinoCarcassGoal)
            youngHungry = false;
            return;
        }
        double ratio = (prey.getBbWidth() * prey.getBbHeight()) / Math.max(0.05D, getBbWidth() * getBbHeight());
        feed((float) Mth.clamp(ratio * 120.0D, 20.0D, 80.0D));
        feedTicks = 100;
        // 2.0.57: the hatchlings around eat from the kill too
        for (BaseDinoEntity young : DinoSenses.mates(this, 48.0D)) {
            if (young.growth() < 0.5F) {
                young.feed(60.0F);
                if (young.distanceToSqr(prey) < 100.0D) young.feedTicks = 60;
            }
        }
        youngHungry = false;
    }

    /**
     * Pack and herd mates react to an attack on one of them; any adult defends a hatchling of its species.
     * Skittish species flee together, the rest turn on the attacker.
     */
    private void alertGroup(@Nullable Entity attacker) {
        if (!(attacker instanceof LivingEntity living) || attacker instanceof BaseDinoEntity same && same.getType() == this.getType()) return;
        if (attacker instanceof Player p && (p.isCreative() || p.isSpectator())) return;
        boolean baby = growth() < 0.5F;
        boolean runs = baby || temperament().defense() == DinoTemperament.Defense.FLEE;
        if (runs) alarm(attacker.position(), 100);
        if (!temperament().groupLiving() && !baby) return;
        for (BaseDinoEntity mate : DinoSenses.mates(this, 20.0D)) {
            if (mate.growth() < 0.5F || mate.temperament().defense() == DinoTemperament.Defense.FLEE) {
                mate.alarm(attacker.position(), 100);
            } else if (mate.growth() >= 0.5F && mate.getTarget() == null) {
                if (mate.isDinoSleeping()) mate.setDinoSleeping(false);
                mate.setTarget(living);
            }
        }
        if (!isHeld() && !NewDinos.bristles(speciesId()) && !NewDinos.hunkers(speciesId()) && !NewDinos.blushes(speciesId()) && !NewDinos.stampedes(speciesId())) triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL); // calls without lifting its neck: the spines stay on the enemy
        callSound();
    }

    // ------------------------------------------------------------------ aberrations (2.0.21)
    /** True while the client should shake the model. */
    public boolean isTrembling() {
        return this.entityData.get(DATA_TREMOR);
    }

    /**
     * 2.0.21: adult aberrations now and then have a fit: they stop and tremble (3 s), run in tight circles (4 s),
     * roar at nothing, or (if they fight at all) turn on the nearest animal for a few seconds.
     */
    private void aberrantBehaviour() {
        if (!getMutation().isAberration() || growth() < 0.5F || isDinoSleeping()) {
            if (fitTicks > 0 || isTrembling()) endFit();
            return;
        }
        if (fitTicks <= 0) {
            if (this.random.nextInt(FIT_ONE_IN) != 0) return;
            fitKind = 1 + this.random.nextInt(4);
            fitTicks = switch (fitKind) {
                case 1 -> 60;
                case 2 -> 80;
                case 3 -> 1;
                default -> 120;
            };
            if (fitKind == 1) this.entityData.set(DATA_TREMOR, true);
            if (fitKind == 3) {
                this.playSound(SoundEvents.RAVAGER_ROAR, 1.2F, Mth.clamp(1.4F - getScale() * 0.3F, 0.5F, 1.4F));
            }
            if (fitKind == 4) {
                if ((SKITTISH.contains(speciesId()) || temperament().defense() == DinoTemperament.Defense.FLEE && NewDinos.get(speciesId()) != null)) {
                    fitKind = 2; // skittish species never attack: they circle instead
                    fitTicks = 80;
                } else {
                    List<Animal> near = this.level().getEntitiesOfClass(Animal.class, this.getBoundingBox().inflate(8.0D),
                            a -> a != this && a.isAlive() && !(a instanceof BaseDinoEntity));
                    if (!near.isEmpty()) this.setTarget(near.get(this.random.nextInt(near.size())));
                }
            }
        }
        fitTicks--;
        if (this.level() instanceof ServerLevel server) {
            if (fitKind == 1) {
                this.getNavigation().stop();
                if (this.tickCount % 5 == 0) {
                    server.sendParticles(ParticleTypes.SMOKE, getX(), getY() + getBbHeight() * 0.7D, getZ(), 2,
                            getBbWidth() * 0.3D, 0.1D, getBbWidth() * 0.3D, 0.0D);
                }
            } else if (fitKind == 2) {
                float yaw = this.getYRot() + 24.0F;
                this.setYRot(yaw);
                this.yBodyRot = yaw;
                double r = Math.max(1.5D, getBbWidth() * 1.5D);
                double rad = Math.toRadians(yaw);
                this.getMoveControl().setWantedPosition(getX() - Math.sin(rad) * r, getY(), getZ() + Math.cos(rad) * r, 1.3D);
            } else if (fitKind == 4 && this.tickCount % 10 == 0) {
                server.sendParticles(ParticleTypes.ANGRY_VILLAGER, getX(), getY() + getBbHeight(), getZ(), 1, 0.2D, 0.1D, 0.2D, 0.0D);
            }
        }
        if (fitTicks <= 0) {
            if (fitKind == 4 && this.getTarget() instanceof Animal) this.setTarget(null);
            endFit();
        }
    }

    private void endFit() {
        fitKind = 0;
        fitTicks = 0;
        if (isTrembling()) this.entityData.set(DATA_TREMOR, false);
    }

    // ------------------------------------------------------------------ sleep / combat (2.0.11)
    /** Time to lie down; never for one that knows no sleep (ExtraGene.SLEEPLESS). */
    public boolean bedtime() {
        return !hasGene(com.ingen.ingengenes.genetics.ExtraGene.SLEEPLESS) && temperament().sleepTime(level());
    }

    @Override
    public boolean isDinoSleeping() {
        return this.entityData.get(DATA_SLEEPING);
    }

    public void setDinoSleeping(boolean sleeping) {
        this.entityData.set(DATA_SLEEPING, sleeping);
    }

    /** 2.0.44/2.0.50: the gliders (microraptor, dimorphodon) play "fly" while they are falling. */
    @Override
    public boolean isDinoFlying() {
        return this.glideTicks > 0 || flight() != FLIGHT_NONE;
    }

    // ------------------------------------------------------------------ flight of the pterosaurs (2.0.60)
    public static final int FLIGHT_NONE = 0;
    public static final int FLIGHT_TAKEOFF = 1;
    public static final int FLIGHT_FLAP = 2;
    public static final int FLIGHT_GLIDE = 3;
    public static final int FLIGHT_DIVE = 4;
    public static final int FLIGHT_LAND = 5;
    /** 2.0.77: stands still in the air (LivingHabits.Flight.hovers). */
    public static final int FLIGHT_HOVER = 6;
    private static final EntityDataAccessor<Integer> DATA_FLIGHT = SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.INT);
    private int flightCall;
    /** Client: nose up / down and bank, in degrees, with the value of the last tick. */
    private float flightPitch, flightPitchO, flightRoll, flightRollO;

    public boolean flyer() { return species().clade() == DinoSpecies.Clade.PTEROSAUR; }

    /** The pterosaurs and those that only flutter from the ground to a tree (NewDinos.perches). */
    public boolean winged() { return flyer() || NewDinos.perches(speciesId()); }

    @Override
    public int flight() { return this.entityData.get(DATA_FLIGHT); }

    public void setFlight(int state) { if (flight() != state) this.entityData.set(DATA_FLIGHT, state); }

    /** A herd mate took off: join it within the next two seconds. */
    public void callToFly() { flightCall = this.tickCount + 40; }

    public boolean takeFlightCall() {
        boolean called = flightCall > this.tickCount;
        if (called) flightCall = 0;
        return called;
    }

    /** Whoever can glide walks off a cliff. */
    @Override
    public int getMaxFallDistance() {
        return ExtraTraits.sails(this) ? 24 : super.getMaxFallDistance();
    }

    /** In the air DinoFlyGoal decides the whole velocity: no gravity, no drag. */
    @Override
    public void travel(net.minecraft.world.phys.Vec3 input) {
        if (flight() != FLIGHT_NONE && this.isAlive() && this.isControlledByLocalInstance()) {
            this.move(net.minecraft.world.entity.MoverType.SELF, this.getDeltaMovement());
            this.calculateEntityAnimation(false);
            return;
        }
        super.travel(input);
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source) {
        return !winged() && !ExtraTraits.sails(this) && !hasGene(com.ingen.ingengenes.genetics.ExtraGene.CAT_FALL) && super.causeFallDamage(distance, multiplier, source);
    }

    private void flightAttitude() {
        flightPitchO = flightPitch;
        flightRollO = flightRoll;
        float pitch = 0.0F, roll = 0.0F;
        int f = flight();
        if (f != FLIGHT_NONE && f != FLIGHT_TAKEOFF && f != FLIGHT_LAND && this.isAlive()) {
            double dx = this.getX() - this.xo, dy = this.getY() - this.yo, dz = this.getZ() - this.zo;
            double flat = Math.sqrt(dx * dx + dz * dz);
            if (flat + Math.abs(dy) > 0.02D) pitch = Mth.clamp((float) Math.toDegrees(Math.atan2(dy, flat)), -60.0F, 35.0F);
            roll = Mth.clamp(Mth.wrapDegrees(this.yBodyRot - this.yBodyRotO) * 8.0F, -45.0F, 45.0F);
        }
        flightPitch += (pitch - flightPitch) * 0.2F;
        flightRoll += (roll - flightRoll) * 0.15F;
    }

    public float flightPitch(float partial) { return Mth.lerp(partial, flightPitchO, flightPitch); }
    public float flightRoll(float partial) { return Mth.lerp(partial, flightRollO, flightRoll); }

    /** 2.0.57: real ground speed in blocks per second, smoothed (the vanilla walk animation stops counting at 5). */
    private float groundSpeed;

    @Override
    protected void updateWalkAnimation(float distance) {
        super.updateWalkAnimation(distance);
        this.groundSpeed += (distance * 20.0F - this.groundSpeed) * 0.4F;
    }

    @Override
    public float groundSpeed() {
        return this.groundSpeed;
    }

    @Override
    public boolean isDinoRunning() {
        return this.isAggressive();
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (traits != null && traits.shrinking() && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) return false;
        if (dinoAction() == DinoAnimations.ACT_STAMP && com.ingen.ingengenes.entity.ai.DinoStampGoal.vermin(source.getEntity())) return false; // what lies under the foot cannot bite
        if (!this.level().isClientSide) {
            setDinoSleeping(false);
            if (amount > 0.0F) dropGift();
            if (!isHeld() && !bitesOn() && !hunkered() && !lifting() && !locksHorns() && !flanking() && !com.ingen.ingengenes.entity.ai.DinoPlugGoal.shut(this)) setDinoAction(DinoAnimations.ACT_NONE);
        }
        if (NewDinos.plugs(speciesId()) && this.isAlive() && amount > 0.0F && (amount = com.ingen.ingengenes.entity.ai.DinoPlugGoal.behindLid(this, source, amount)) <= 0.0F) return false;
        if (wits != null && !this.level().isClientSide && this.isAlive() && wits.dodges(source)) return false;
        if (NewDinos.jinks(speciesId()) && !this.level().isClientSide && this.isAlive()) amount = jink().take(source, amount);
        LivingEntity onSpines = biterOnSpines(source);
        if (hunkered() && source.getEntity() != null && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_ARMOR)) amount *= 0.35F; // nothing but plates to bite on
        else if (onSpines != null) amount *= 0.7F;
        if (traits != null) amount = traits.soften(source, amount);
        boolean hurt = super.hurt(source, amount);
        if (hurt && onSpines != null) prick(onSpines, amount);
        if (hurt && dust() > 0.05F && !this.level().isClientSide) puff(source);
        if (hurt && trims != null && !this.level().isClientSide) trims.lose();
        if (hurt && !this.level().isClientSide && this.isAlive()) {
            // 2.0.61: hit while already retreating, by something lighter: cornered, it turns round and fights
            if (expelledTicks > 0 && this.growth() >= 0.5F && source.getEntity() instanceof BaseDinoEntity other && other.bodyMass() < this.bodyMass()) {
                expelledTicks = 0;
                corneredUntil = this.tickCount + 300;
                setTarget(other);
            }
            // 2.0.62: a plant-eater that runs stands its ground against something far smaller, or with its back to a wall
            if (temperament().defense() == DinoTemperament.Defense.FLEE && !temperament().hunts() && this.growth() >= 0.8F && !flyer()
                    && source.getEntity() instanceof BaseDinoEntity biter && (biter.bodyMass() < this.bodyMass() * 0.5D || this.horizontalCollision)) {
                corneredUntil = this.tickCount + 200;
                setTarget(biter);
            }
            if (NewDinos.outwits(speciesId())) wits().struck(source);
            if (bulwark != null && source.getEntity() instanceof Player p) bulwark.grudge(p);
            if (parry != null && source.getEntity() instanceof Player p) parry.grudge(p);
            if (band != null && source.getEntity() == band) com.ingen.ingengenes.entity.ai.DinoBandGoal.scatter(this, band);
            alertGroup(source.getEntity());
            if (traits != null) traits.hurt(source, amount);
            com.ingen.ingengenes.entity.ai.DinoBond.struck(this, source.getEntity());
            if (bond != null) bond.bitten(source.getEntity());
            if (ward() != null) com.ingen.ingengenes.entity.ai.DinoEscortGoal.calledBy(this, source.getEntity());
        }
        return hurt;
    }

    /** Reared up at a tree, fishing at the bank or raking in the water it braces itself: its young running about its feet do not shove it away. */
    /** One that picks berries (DinoPluckGoal, DinoOrchardGoal) knows its way round the thorns; one that chews cactus (DinoPruneGoal) does not feel them; one that nests in hot ground (DinoNestGoal) has the soles for it. */
    @Override
    public boolean isInvulnerableTo(DamageSource source) {
        return hasGene(com.ingen.ingengenes.genetics.ExtraGene.NO_AIR) && GeneAnimalEntity.unfelt(source) || underGround() && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY) || (NewDinos.plucks(speciesId()) || NewDinos.orchards(speciesId())) && source.is(net.minecraft.world.damagesource.DamageTypes.SWEET_BERRY_BUSH)
                || NewDinos.prunes(speciesId()) && source.is(net.minecraft.world.damagesource.DamageTypes.CACTUS)
                || NewDinos.bakes(speciesId()) && (source.is(net.minecraft.world.damagesource.DamageTypes.HOT_FLOOR) || source.is(net.minecraft.world.damagesource.DamageTypes.CAMPFIRE)) || super.isInvulnerableTo(source);
    }

    /** No step leads out of a pit of mud. */
    @Override
    public float maxUpStep() {
        return com.ingen.ingengenes.track.MireBlock.holds(this) ? 0.0F : super.maxUpStep();
    }

    @Override
    public void makeStuckInBlock(net.minecraft.world.level.block.state.BlockState state, net.minecraft.world.phys.Vec3 slow) {
        if (NewDinos.stamps(speciesId()) && state.is(net.minecraft.world.level.block.Blocks.COBWEB)) return; // strong legs tear it
        if (!NewDinos.plucks(speciesId()) && !NewDinos.orchards(speciesId()) || !state.is(net.minecraft.world.level.block.Blocks.SWEET_BERRY_BUSH)) super.makeStuckInBlock(state, slow);
    }

    /** Lies under the wing of its parent (DinoBroodGoal), which must not shove it out. Only on the server, not saved. */
    public boolean sheltered;

    /** Whoever sits in the ring of its tail is not pushed out of it. */
    @Override
    protected void pushEntities() {
        if (dinoAction() != DinoAnimations.ACT_COIL) super.pushEntities();
    }

    @Override
    public boolean isPushable() {
        return !underGround() && !hunkered() && !sheltered && !com.ingen.ingengenes.entity.ai.DinoPlugGoal.shut(this) && dinoAction() != DinoAnimations.ACT_BROOD && dinoAction() != DinoAnimations.ACT_COIL && dinoAction() != DinoAnimations.ACT_PULL && dinoAction() != DinoAnimations.ACT_ANGLE && dinoAction() != DinoAnimations.ACT_DREDGE && !pruning() && super.isPushable();
    }

    /** A living door lets nobody through (DinoPlugGoal). */
    @Override
    public boolean canBeCollidedWith() {
        return com.ingen.ingengenes.entity.ai.DinoPlugGoal.shut(this) && this.isAlive() || super.canBeCollidedWith();
    }

    private boolean pruning() {
        return dinoAction() == DinoAnimations.ACT_CRUNCH || dinoAction() == DinoAnimations.ACT_CROP;
    }

    /**
     * An animal that turns on the spot to threaten somebody. The game only turns the body of a standing mob after its head,
     * so on the screen the body stayed up to 75 degrees behind the real one: here it follows the real one.
     */
    @Override
    protected float tickHeadTurn(float yaw, float distance) {
        if (dinoAction() == DinoAnimations.ACT_CRANE && !isDinoSleeping()) { // the body stands, only the neck turns
            this.yBodyRot = Mth.approachDegrees(this.yBodyRot, this.getYRot(), 5.0F);
            return distance;
        }
        if (this.level().isClientSide && (dinoAction() == DinoAnimations.ACT_DISPLAY || dinoAction() == DinoAnimations.ACT_RAKE || dinoAction() == DinoAnimations.ACT_HEAP || dinoAction() == DinoAnimations.ACT_MILL || dinoAction() == DinoAnimations.ACT_SPIT || dinoAction() == DinoAnimations.ACT_HEARKEN || dinoAction() == DinoAnimations.ACT_PROBE || dinoAction() == DinoAnimations.ACT_FEEL || dinoAction() == DinoAnimations.ACT_EASE || dinoAction() == DinoAnimations.ACT_HEFT || dinoAction() == DinoAnimations.ACT_BATTER || dinoAction() == DinoAnimations.ACT_SCUFF || dinoAction() == DinoAnimations.ACT_MOLT || dinoAction() == DinoAnimations.ACT_PERCHED || dinoAction() == DinoAnimations.ACT_LIFT || dinoAction() == DinoAnimations.ACT_CHALLENGE || dinoAction() == DinoAnimations.ACT_JOUST || dinoAction() == DinoAnimations.ACT_HOMAGE || dinoAction() == DinoAnimations.ACT_GATHER || dinoAction() == DinoAnimations.ACT_DRENCH || dinoAction() == DinoAnimations.ACT_COIL || dinoAction() == DinoAnimations.ACT_DEMAND || dinoAction() == DinoAnimations.ACT_EDICT || dinoAction() == DinoAnimations.ACT_ATTRACT || dinoAction() == DinoAnimations.ACT_DISCHARGE || dinoAction() == DinoAnimations.ACT_ENVENOM || dinoAction() == DinoAnimations.ACT_BIDE || dinoAction() == DinoAnimations.ACT_UNSEAT || dinoAction() == DinoAnimations.ACT_TWEEZE || dinoAction() == DinoAnimations.ACT_SWIM || dinoAction() == DinoAnimations.ACT_SHAKE || dinoAction() == DinoAnimations.ACT_GNAW || dinoAction() == DinoAnimations.ACT_BULWARK || dinoAction() == DinoAnimations.ACT_SWAT || dinoAction() == DinoAnimations.ACT_WALTZ || dinoAction() == DinoAnimations.ACT_BECKON || dinoAction() == DinoAnimations.ACT_HONE || dinoAction() == DinoAnimations.ACT_SHOVE || dinoAction() == DinoAnimations.ACT_SAVOR || dinoAction() == DinoAnimations.ACT_CRACK || dinoAction() == DinoAnimations.ACT_SNIFF && NewDinos.scents(speciesId()) > 0.0D || dinoAction() == DinoAnimations.ACT_HAIL || dinoAction() == DinoAnimations.ACT_SHIELD || dinoAction() == DinoAnimations.ACT_PARRY || dinoAction() == DinoAnimations.ACT_BAIT || dinoAction() == DinoAnimations.ACT_CARVE || dinoAction() == DinoAnimations.ACT_STAMP || dinoAction() == DinoAnimations.ACT_PLUG || dinoAction() == DinoAnimations.ACT_SLAM || dinoAction() == DinoAnimations.ACT_STOOP || dinoAction() == DinoAnimations.ACT_BOOST || dinoAction() == DinoAnimations.ACT_SENSE || dinoAction() == DinoAnimations.ACT_PLANT || dinoAction() == DinoAnimations.ACT_POINT || dinoAction() == DinoAnimations.ACT_BASK || dinoAction() == DinoAnimations.ACT_ANGLE || dinoAction() == DinoAnimations.ACT_PULL || dinoAction() == DinoAnimations.ACT_DREDGE || dinoAction() == DinoAnimations.ACT_BOW || dinoAction() == DinoAnimations.ACT_COWER || dinoAction() == DinoAnimations.ACT_SING || dinoAction() == DinoAnimations.ACT_DIG || dinoAction() == DinoAnimations.ACT_STIR || dinoAction() == DinoAnimations.ACT_BLUSH || dinoAction() == DinoAnimations.ACT_CARESS || dinoAction() == DinoAnimations.ACT_GULP || dinoAction() == DinoAnimations.ACT_FLUSH || dinoAction() == DinoAnimations.ACT_RIP || dinoAction() == DinoAnimations.ACT_DELVE || dinoAction() == DinoAnimations.ACT_WATCH || dinoAction() == DinoAnimations.ACT_DANCE || dinoAction() == DinoAnimations.ACT_MOURN || dinoAction() == DinoAnimations.ACT_DUSTBATH || dinoAction() == DinoAnimations.ACT_GROOM || dinoAction() == DinoAnimations.ACT_TUG || dinoAction() == DinoAnimations.ACT_TOSS || dinoAction() == DinoAnimations.ACT_BROOD || dinoAction() == DinoAnimations.ACT_BALLOON || dinoAction() == DinoAnimations.ACT_SOW || dinoAction() == DinoAnimations.ACT_THICKET || dinoAction() == DinoAnimations.ACT_OFFER || com.ingen.ingengenes.entity.ai.DinoCradleGoal.posed(this) || NewDinos.sweeps(speciesId()) || NewDinos.nests(speciesId()) || pruning() || flanking() || bitesOn()) && !isDinoSleeping()) {
            this.yBodyRot = Mth.approachDegrees(this.yBodyRot, this.getYRot(), 15.0F);
            return distance;
        }
        return super.tickHeadTurn(yaw, distance);
    }

    // ------------------------------------------------------------------ contest of balloons against a goat horn (NewDinos.balloons); only on the server, not saved
    /** The player whose horn it answers (DinoBalloonGoal). */
    @Nullable
    private Player dueling;
    /** The player it goes with after that player has won (DinoBandGoal). */
    @Nullable
    private Player band;
    private int bandUntil;

    @Nullable
    public Player dueling() { return dueling; }

    public void setDueling(@Nullable Player player) { dueling = player; }

    public void joinBand(Player player, int ticks) {
        band = player;
        bandUntil = this.tickCount + ticks;
    }

    public void leaveBand() { band = null; }

    @Nullable
    public Player bandLeader() {
        if (band != null && (this.tickCount > bandUntil || band.isRemoved())) band = null;
        return band;
    }

    public boolean inBand() { return bandLeader() != null; }

    // ------------------------------------------------------------------ neck aimed at what it eats (NewDinos.cranes)
    private float craneAim;
    private float craneAimO;

    @Override
    public float craneAim(float partialTick) {
        float a = Mth.lerp(partialTick, craneAimO, craneAim);
        return a * a * (3.0F - 2.0F * a);
    }

    private void tickCraneAim() {
        craneAimO = craneAim;
        craneAim = Mth.approach(craneAim, dinoAction() == DinoAnimations.ACT_CRANE && !isDinoSleeping() ? 1.0F : 0.0F, 0.08F);
    }

    // ------------------------------------------------------------------ the hatchling in the jaws (NewDinos.cradles) and bites in the face (NewDinos.scars)
    private static final EntityDataAccessor<Integer> DATA_SCARS = SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.INT);
    public static final int MOST_SCARS = 3;
    /** Ticks since the pose it is in began, on both sides. */
    private int cradleAge;
    private int cradlePose;
    @Nullable
    private BaseDinoEntity cradling;

    private void tickCradle() {
        cradleAge = cradlePose == dinoAction() ? cradleAge + 1 : 0;
        cradlePose = dinoAction();
        if (!this.level().isClientSide && this.isVehicle() && cradling == null && !snatching && !com.ingen.ingengenes.entity.ai.DinoBoostGoal.posed(this)) this.ejectPassengers(); // the world was closed in the middle of it
    }

    /** The hatchling it is fetching or carrying. */
    @Nullable
    public BaseDinoEntity cradling() { return cradling; }

    /** It holds stolen prey in its arms (DinoSnatchGoal). */
    private boolean snatching;

    public void setSnatching(boolean on) { snatching = on; }

    public void setCradling(@Nullable BaseDinoEntity young) { cradling = young; }

    /** 0 to 3: how often a rival has left its teeth in this face. */
    public int scars() { return this.entityData.get(DATA_SCARS); }

    public void setScars(int n) { this.entityData.set(DATA_SCARS, Mth.clamp(n, 0, MOST_SCARS)); }

    // ------------------------------------------------------------------ stones in the belly (NewDinos.grinds)
    public static final int MOST_GRIT = 3;
    /** Seconds until a stone is worn away: half a day. */
    private static final int GRIT_LASTS = 600;
    private int grit;
    private int gritWorn;

    /** 0 to 3 stones in its belly (DinoGizzardGoal). */
    public int grit() { return grit; }

    public void setGrit(int n) { grit = Mth.clamp(n, 0, MOST_GRIT); }

    /** Once a second: they rub on each other, to be heard close by after a meal. */
    private void grind() {
        if (restAfterMeal > 0 && !isDinoSleeping() && this.random.nextInt(4) == 0) this.playSound(net.minecraft.sounds.SoundEvents.GRINDSTONE_USE, 0.15F, 0.5F);
        if (++gritWorn < GRIT_LASTS) return;
        gritWorn = 0;
        grit--;
    }

    // ------------------------------------------------------------------ dust on the back (NewDinos.dusts, DinoDustGoal)
    /** Thickness 0 to 100 above the colour of the ground it came from. */
    private static final EntityDataAccessor<Integer> DATA_DUST = SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.INT);
    /** How long it lasts in dry weather, in seconds. */
    private static final float DUST_LASTS = 900.0F;
    private static final float DUST_PUFF = 0.34F;
    private float dust;
    private float dustShown;
    /** Lies in the colour of the ground it stands on. */
    private boolean blends;

    /** 0 = clean, 1 = fresh from the bath. */
    public float dust() { return this.level().isClientSide ? (this.entityData.get(DATA_DUST) >>> 24) / 100.0F : dust; }

    public int dustTone() { return this.entityData.get(DATA_DUST) & 0xFFFFFF; }

    /** For the picture: grows and fades smoothly. */
    public float dustShown() { return dustShown; }

    public void setDust(int tone, float thick) {
        dust = Mth.clamp(thick, 0.0F, 1.0F);
        this.entityData.set(DATA_DUST, Math.round(dust * 100.0F) << 24 | tone & 0xFFFFFF);
    }

    private void tickDust() {
        if (this.level().isClientSide) {
            dustShown = this.tickCount < 5 ? dust() : Mth.approach(dustShown, dust(), 0.025F);
            return;
        }
        if (this.tickCount % 20 != 0 || !this.isAlive()) return;
        if (dust > 0.0F) setDust(dustTone(), dust - (this.isInWater() ? 0.34F : this.level().isRainingAt(this.blockPosition().above()) ? 0.06F : 1.0F / DUST_LASTS));
        blends = false;
        if (dust < 0.25F) return;
        net.minecraft.core.BlockPos ground = net.minecraft.core.BlockPos.containing(getX(), getY() - 0.1D, getZ());
        net.minecraft.world.level.block.state.BlockState loose = com.ingen.ingengenes.entity.ai.DinoDustGoal.loose(this.level().getBlockState(ground));
        blends = loose != null && com.ingen.ingengenes.entity.ai.DinoDustGoal.tone(this.level(), ground, loose) == dustTone();
    }

    /** A bite or a blow knocks the dust off, into the eyes of whoever stands there: a hunter lets go and backs off, a player sees nothing for a moment. */
    private void puff(DamageSource source) {
        if (!(this.level() instanceof net.minecraft.server.level.ServerLevel server) || !(source.getDirectEntity() instanceof LivingEntity biter) || biter != source.getEntity() || biter.getType() == this.getType()) return;
        int tone = dustTone();
        com.ingen.ingengenes.entity.ai.DinoDustGoal.cloud(server, this.position().add(0.0D, getBbHeight() * 0.7D, 0.0D), tone, 30, getBbWidth() * 0.7D, getBbHeight() * 0.3D);
        com.ingen.ingengenes.entity.ai.DinoDustGoal.cloud(server, biter.getEyePosition().add(this.position().subtract(biter.position()).normalize().scale(biter.getBbWidth() * 0.6D)), tone, 16, 0.4D, 0.3D);
        this.playSound(net.minecraft.sounds.SoundEvents.SAND_BREAK, 1.4F, 0.6F);
        setDust(tone, dust - DUST_PUFF);
        if (this.growth() < 0.5F) return; // too little dust on a small one
        if (biter instanceof BaseDinoEntity hunter) {
            hunter.expel(this.position(), 80);
            this.setTarget(null);
        } else if (biter instanceof net.minecraft.world.entity.Mob mob) mob.setTarget(null);
        else if (!(biter instanceof Player p && p.isCreative())) biter.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.BLINDNESS, 60, 0, false, false), this);
    }

    // ------------------------------------------------------------------ blood in the frill (NewDinos.blushes)
    private float blush;
    private float blushO;
    /** How often this hunter has already jumped back from false eyes, and until when it remembers. */
    private int fooledTimes;
    private long fooledUntil;

    /** 0 = pale, 1 = the false eyes burn; only on the client. */
    public float blush(float partialTick) {
        float a = Mth.lerp(partialTick, blushO, blush);
        return a * a * (3.0F - 2.0F * a);
    }

    private void tickBlush() {
        blushO = blush;
        int act = isDinoSleeping() || isDeadOrDying() || growth() < 0.8F ? DinoAnimations.ACT_NONE : dinoAction();
        float full = act == DinoAnimations.ACT_BLUSH ? 1.0F : act == DinoAnimations.ACT_DISPLAY ? 0.7F : 0.0F; // a mere warning brings up less colour
        blush = blush < full ? Math.min(full, blush + 0.09F) : Math.max(full, blush - 0.03F);                  // it shoots in and drains slowly
    }

    public int fooledTimes() {
        return this.level().getGameTime() < fooledUntil ? fooledTimes : 0;
    }

    public void fooledAgain() {
        fooledTimes = fooledTimes() + 1;
        fooledUntil = this.level().getGameTime() + 24000L;
    }

    // ------------------------------------------------------------------ footprints and trail (every dinosaur; NewDinos.tracks reads them)
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoTracks tracks;

    public com.ingen.ingengenes.entity.ai.DinoTracks tracks() {
        if (tracks == null) tracks = new com.ingen.ingengenes.entity.ai.DinoTracks(this);
        return tracks;
    }

    // ------------------------------------------------------------------ the weight of a giant (NewDinos.treads)
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoTread tread;

    public com.ingen.ingengenes.entity.ai.DinoTread tread() {
        if (tread == null) tread = new com.ingen.ingengenes.entity.ai.DinoTread(this);
        return tread;
    }

    // ------------------------------------------------------------------ wells (NewDinos.delves)
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoWells wells;

    public com.ingen.ingengenes.entity.ai.DinoWells wells() {
        if (wells == null) wells = new com.ingen.ingengenes.entity.ai.DinoWells();
        return wells;
    }

    // ------------------------------------------------------------------ the mate for life (NewDinos.pairs)
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoBond bond;

    public com.ingen.ingengenes.entity.ai.DinoBond bond() {
        if (bond == null) bond = new com.ingen.ingengenes.entity.ai.DinoBond(this);
        return bond;
    }

    // ------------------------------------------------------------------ clean necks (NewDinos.grooms, DinoGroomGoal)
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoGroomGoal.State grooming;

    public com.ingen.ingengenes.entity.ai.DinoGroomGoal.State grooming() {
        if (grooming == null) grooming = new com.ingen.ingengenes.entity.ai.DinoGroomGoal.State();
        return grooming;
    }

    // ------------------------------------------------------------------ tug-of-war (NewDinos.tugs, DinoTugGoal)
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoTugGoal.State tugging;

    public com.ingen.ingengenes.entity.ai.DinoTugGoal.State tugging() {
        if (tugging == null) tugging = new com.ingen.ingengenes.entity.ai.DinoTugGoal.State();
        return tugging;
    }

    /** A player with a brush does what a companion would do. */
    private InteractionResult brushed(Player player, InteractionHand hand, ItemStack brush) {
        if (this.level().isClientSide) return InteractionResult.CONSUME;
        if (!com.ingen.ingengenes.entity.ai.DinoGroomGoal.calm(this) || !grooming().brush(this)) return InteractionResult.CONSUME;
        this.heal(2.0F);
        this.playSound(SoundEvents.BRUSH_GENERIC, 0.8F, 1.0F);
        com.ingen.ingengenes.entity.ai.DinoGroomGoal.hearts(this);
        brush.hurtAndBreak(1, player, getSlotForHand(hand));
        return InteractionResult.SUCCESS;
    }

    // ------------------------------------------------------------------ points of tail spikes, broken off or stuck in it (NewDinos.splinters, DinoSplinter)
    private static final EntityDataAccessor<Integer> DATA_SPLINTERS = SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.INT);
    /** Only on the server, null until there is something to remember. */
    @Nullable
    public com.ingen.ingengenes.entity.ai.DinoSplinter splinter;

    public com.ingen.ingengenes.entity.ai.DinoSplinter splinter() {
        if (splinter == null) splinter = new com.ingen.ingengenes.entity.ai.DinoSplinter(this);
        return splinter;
    }

    public int splinters() { return this.entityData.get(DATA_SPLINTERS); }
    public void showSplinters(int bits) { this.entityData.set(DATA_SPLINTERS, bits); }

    // ------------------------------------------------------------------ plants on the horns (NewDinos.adorns, DinoTrims)
    private static final EntityDataAccessor<String> DATA_TRIMS = SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.STRING);
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoTrims trims;
    private String trimsShown = "";

    public com.ingen.ingengenes.entity.ai.DinoTrims trims() {
        if (trims == null) trims = new com.ingen.ingengenes.entity.ai.DinoTrims(this);
        if (this.level().isClientSide && !trimsShown.equals(this.entityData.get(DATA_TRIMS))) {
            trimsShown = this.entityData.get(DATA_TRIMS);
            trims.load(trimsShown);
        }
        return trims;
    }

    public void showTrims(String text) { this.entityData.set(DATA_TRIMS, text); }

    /** A player hangs a flower on the horns, or takes everything off with shears; null when this is about something else. */
    @Nullable
    private InteractionResult adorned(Player player, InteractionHand hand, ItemStack stack) {
        if (NewDinos.adornReach(speciesId()) <= 0.0D || growth() < 0.8F) return null;
        net.minecraft.world.level.block.Block plant = com.ingen.ingengenes.entity.ai.DinoTrims.plant(stack);
        boolean shears = stack.is(net.minecraft.world.item.Items.SHEARS) && trims().count() > 0;
        if (!shears && (plant == null || trims().count() >= com.ingen.ingengenes.entity.ai.DinoTrims.PLACES || isFood(stack) && !player.isSecondaryUseActive())) return null; // food is food, unless the player sneaks
        if (getTarget() != null) return InteractionResult.CONSUME;
        if (this.level().isClientSide) return InteractionResult.SUCCESS;
        if (shears) {
            for (ItemStack s : trims().shear()) this.spawnAtLocation(s, getBbHeight() * 0.7F);
            this.playSound(SoundEvents.SHEEP_SHEAR, 1.0F, 1.0F);
            stack.hurtAndBreak(1, player, getSlotForHand(hand));
            return InteractionResult.SUCCESS;
        }
        trims().hang(plant);
        stack.consume(1, player);
        this.playSound(SoundEvents.AZALEA_LEAVES_PLACE, 1.0F, 1.0F);
        com.ingen.ingengenes.entity.ai.DinoGroomGoal.hearts(this);
        return InteractionResult.SUCCESS;
    }

    // ------------------------------------------------------------------ the way to the water (NewDinos.trails)
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoTrail trail;

    public com.ingen.ingengenes.entity.ai.DinoTrail trail() {
        if (trail == null) trail = new com.ingen.ingengenes.entity.ai.DinoTrail();
        return trail;
    }

    // ------------------------------------------------------------------ spines (NewDinos.bristles)
    private static final int PRICKS_TO_LEAVE = 3;
    private int pricks;
    private int prickedAt;

    /** Is that place ahead of the body, within so many degrees to either side? */
    public boolean inFront(net.minecraft.world.phys.Vec3 pos, float degrees) {
        double dx = pos.x - this.getX(), dz = pos.z - this.getZ();
        float yaw = (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90.0F;
        return Math.abs(Mth.wrapDegrees(yaw - this.yBodyRot)) <= degrees;
    }

    /** Whoever bites or punches this animal from the front gets into the spines of its neck (or from the side into those of its shoulders); arrows and long arms from behind do not. */
    @Nullable
    private LivingEntity biterOnSpines(DamageSource source) {
        if (this.level().isClientSide || !NewDinos.bristles(speciesId()) && !NewDinos.dusts(speciesId()) && !hunkered() && !flanking() && !rattling() || this.growth() < 0.5F || this.isInvulnerableTo(source)
                || source.is(net.minecraft.world.damagesource.DamageTypes.THORNS)) return null;
        if (!(source.getDirectEntity() instanceof LivingEntity biter) || biter != source.getEntity() || biter.getType() == this.getType()) return null;
        if (flanking()) return !inFront(biter.position(), 50.0F) && inFront(biter.position(), 130.0F) ? biter : null; // over the flanks, not at head and tail
        return hunkered() || rattling() || inFront(biter.position(), 60.0F) ? biter : null;
    }

    private void prick(LivingEntity biter, float bite) {
        if (biter instanceof Player p && p.isCreative()) return;
        biter.hurt(this.damageSources().thorns(this), Mth.clamp(bite * 0.35F, 2.0F, 8.0F));
        this.playSound(net.minecraft.sounds.SoundEvents.THORNS_HIT, 1.0F, 0.8F);
        if (biter instanceof BaseDinoEntity hunter) hunter.pricked(this.position());
    }

    /** A predator that keeps getting spines in its mouth lets go. */
    private void pricked(net.minecraft.world.phys.Vec3 from) {
        pricks = this.tickCount - prickedAt > 400 ? 1 : pricks + 1;
        prickedAt = this.tickCount;
        if (pricks >= PRICKS_TO_LEAVE && this.isAlive()) {
            pricks = 0;
            expel(from, 200);
        }
    }

    /** Every bristle on its back is up (DinoRattleGoal). */
    public boolean rattling() {
        return dinoAction() == DinoAnimations.ACT_DISPLAY && NewDinos.rattles(speciesId());
    }

    /** Flat on the ground, armour outside (DinoHunkerGoal, DinoGuardGoal). */
    public boolean hunkered() {
        return dinoAction() == DinoAnimations.ACT_DISPLAY && NewDinos.hunkers(speciesId());
    }

    // ------------------------------------------------------------------ ferns (NewDinos.ferns)
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoSower sower;

    public void ateFern() {
        if (sower == null) sower = new com.ingen.ingengenes.entity.ai.DinoSower(this);
        sower.ate();
    }

    // ------------------------------------------------------------------ seeds in its belly (NewDinos.orchards, DinoOrchardGoal, DinoThicketGoal)
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoOrchard orchard;

    public com.ingen.ingengenes.entity.ai.DinoOrchard orchard() {
        if (orchard == null) orchard = new com.ingen.ingengenes.entity.ai.DinoOrchard(this);
        return orchard;
    }

    /** Lies in the thorns, its armoured back to the enemy. */
    public boolean inThicket() { return dinoAction() == DinoAnimations.ACT_THICKET; }

    /** Swallows what a player holds out to have it sown; true = that was all it wanted of it (as food it also makes the young grow and the grown ones court). */
    private boolean givenSeeds(Player player, InteractionHand hand, ItemStack stack) {
        net.minecraft.world.level.block.Block plant = com.ingen.ingengenes.entity.ai.DinoOrchard.plant(stack);
        if (plant == null || isDinoSleeping() || !this.level().isClientSide && !orchard().room()) return false;
        boolean food = isFood(stack) && (growth() < 1.0F || this.getAge() == 0 && this.canFallInLove());
        if (!this.level().isClientSide) {
            orchard().swallow(plant);
            if (!food) {
                this.usePlayerItem(player, hand, stack);
                feed(20.0F);
                this.playEatingSound();
                if (this.level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.COMPOSTER, getX(), getY() + getBbHeight(), getZ(), 6, getBbWidth() * 0.4D, 0.2D, getBbWidth() * 0.4D, 0.0D);
            }
        }
        return !food;
    }

    // ------------------------------------------------------------------ the wall (NewDinos.bulwarks, DinoBulwarkGoal); only on the server, not saved
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoBulwarkGoal bulwark;

    // ------------------------------------------------------------------ bones (NewDinos.cracks, DinoCrackGoal); only on the server, not saved
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoCrackGoal cracker;

    // ------------------------------------------------------------------ a meal from a living giant (NewDinos.carves, DinoCarveGoal); the plan is only on the server, not saved
    @org.jetbrains.annotations.Nullable
    private com.ingen.ingengenes.entity.ai.DinoCarveGoal.Plan carve;
    /** Game time until which nobody cuts this giant again. */
    private long carvedUntil;

    @org.jetbrains.annotations.Nullable
    public com.ingen.ingengenes.entity.ai.DinoCarveGoal.Plan carve() { return carve; }
    public void setCarve(@org.jetbrains.annotations.Nullable com.ingen.ingengenes.entity.ai.DinoCarveGoal.Plan plan) { carve = plan; }
    public long carvedUntil() { return carvedUntil; }
    public void setCarvedUntil(long time) { carvedUntil = time; }

    // ------------------------------------------------------------------ the shield (NewDinos.parries, DinoParryGoal); only on the server, not saved
    @org.jetbrains.annotations.Nullable
    private com.ingen.ingengenes.entity.ai.DinoParryGoal parry;
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoPlugGoal plug;
    /** Its nose as a lift (NewDinos.boosts); only on the server. */
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoBoostGoal booster;

    /** What hits the frill from the front bounces off; its flanks and its back are open. */
    @Override
    public net.minecraft.world.entity.projectile.ProjectileDeflection deflection(net.minecraft.world.entity.projectile.Projectile shot) {
        return parry != null && !this.level().isClientSide && parry.meets(shot) ? com.ingen.ingengenes.entity.ai.DinoParryGoal.DONE : super.deflection(shot);
    }

    // ------------------------------------------------------------------ the search for fossils (NewDinos.unearths, DinoUnearthGoal); only on the server, not saved
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoUnearthGoal unearth;

    /** A brush is shown, not given: it wears a little. */
    private boolean shownBrush(Player player, InteractionHand hand, ItemStack stack) {
        if (growth() < 0.6F || isDinoSleeping() || !stack.is(net.minecraft.world.item.Items.BRUSH)) return false;
        if (!this.level().isClientSide && unearth != null && unearth.offer(player)) stack.hurtAndBreak(1, player, net.minecraft.world.entity.LivingEntity.getSlotForHand(hand));
        return true;
    }

    // ------------------------------------------------------------------ the way home (NewDinos.homes, DinoHomeGoal); only on the server, not saved
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoHomeGoal homing;

    /** The player keeps the compass. */
    private boolean shownCompass(Player player, ItemStack stack) {
        if (growth() < 0.6F || isDinoSleeping() || !com.ingen.ingengenes.entity.ai.DinoHomeGoal.compass(stack)) return false;
        if (!this.level().isClientSide && homing != null) homing.offer(player, stack);
        return true;
    }

    // ------------------------------------------------------------------ the fine touch (NewDinos.eases, DinoEaseGoal); only on the server, not saved
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoEaseGoal easing;

    /** The player keeps the feather and points with it. */
    private boolean shownFeather(Player player, ItemStack stack) {
        if (growth() < 0.8F || isDinoSleeping() || !stack.is(net.minecraft.world.item.Items.FEATHER)) return false;
        if (!this.level().isClientSide && easing != null) easing.offer(player);
        return true;
    }

    // ------------------------------------------------------------------ the quarry (NewDinos.batters, DinoBatterGoal); only on the server, not saved
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoBatterGoal battering;

    /** The player keeps the pickaxe and points with it. */
    private boolean shownPickaxe(Player player, ItemStack stack) {
        if (growth() < 0.8F || isDinoSleeping() || !stack.is(net.minecraft.tags.ItemTags.PICKAXES)) return false;
        if (!this.level().isClientSide && battering != null) battering.offer(player, stack);
        return true;
    }

    // ------------------------------------------------------------------ shedding its horn (NewDinos.sheds, DinoShedGoal); only on the server, not saved
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoShedGoal shedding;

    private boolean shownArmour(Player player, ItemStack stack) {
        if (growth() < 0.8F || isDinoSleeping() || !com.ingen.ingengenes.entity.ai.DinoShedGoal.worn(stack)) return false;
        if (!this.level().isClientSide && shedding != null) shedding.offer(player);
        return true;
    }

    // ------------------------------------------------------------------ on the back of a player (NewDinos.lends, DinoLendGoal); only on the server, not saved
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoLendGoal lending;

    @Override
    public void rideTick() {
        super.rideTick();
        if (!(getVehicle() instanceof Player player)) return;
        this.setYRot(player.yBodyRot);
        this.yBodyRot = this.yHeadRot = player.yBodyRot;
        if (this.level().isClientSide) com.ingen.ingengenes.entity.ai.DinoLendGoal.steer(this);
    }

    @Override
    public net.minecraft.world.phys.Vec3 getVehicleAttachmentPoint(net.minecraft.world.entity.Entity vehicle) {
        if (!(vehicle instanceof Player player)) return super.getVehicleAttachmentPoint(vehicle);
        return player.getPassengerRidingPosition(this).subtract(player.position()).subtract(com.ingen.ingengenes.entity.ai.DinoLendGoal.seat(this, player));
    }

    /** The game tells everybody who rides on a player, except that player. */
    private static void tellHost(@Nullable net.minecraft.world.entity.Entity host) {
        if (host instanceof net.minecraft.server.level.ServerPlayer player && player.connection != null) player.connection.send(new net.minecraft.network.protocol.game.ClientboundSetPassengersPacket(player));
    }

    @Override
    public boolean startRiding(net.minecraft.world.entity.Entity vehicle, boolean force) {
        boolean done = super.startRiding(vehicle, force);
        if (done) tellHost(vehicle);
        return done;
    }

    @Override
    public void removeVehicle() {
        net.minecraft.world.entity.Entity host = getVehicle();
        super.removeVehicle();
        tellHost(host);
    }

    /** Behind the back of a player who leans on a wall. */
    @Override
    public boolean isInWall() {
        return !com.ingen.ingengenes.entity.ai.DinoLendGoal.carried(this) && super.isInWall();
    }

    /** Beaten in a duel (DinoDethroneGoal): until this tick no monster takes it for an enemy. */
    private int yielded;
    public void yieldFor(int ticks) { yielded = this.tickCount + ticks; }

    @Override
    public boolean canBeSeenAsEnemy() {
        return this.tickCount >= yielded && !(isDinoSleeping() && hasGene(com.ingen.ingengenes.genetics.ExtraGene.GLASS_BODY)) && !underGround() && (traits == null || !traits.reeks()) && super.canBeSeenAsEnemy();
    }

    /** Its snout as a pair of tweezers (NewDinos.tweezes); only on the server. */
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoTweezeGoal tweezer;

    // ------------------------------------------------------------------ venom (NewDinos.envenoms, DinoVenomGoal); only on the server, saved
    private int venomAt;
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoVenomGoal venomer;

    /** Ticks until it has venom again; 0 = ready. */
    public int venomIn() { return Math.max(0, venomAt - this.tickCount); }

    public void spendVenom(int ticks) { venomAt = this.tickCount + ticks; }

    // ------------------------------------------------------------------ lightning in the spines (NewDinos.attracts, DinoAttractGoal); only on the server, saved
    private int volts;

    /** How many bolts it still carries. */
    public int volts() { return volts; }

    public void setVolts(int n) { volts = Mth.clamp(n, 0, com.ingen.ingengenes.entity.ai.DinoAttractGoal.MOST); }

    /** Where the points of the longest spines are. */
    public net.minecraft.world.phys.Vec3 points() {
        boolean up = dinoAction() == DinoAnimations.ACT_ATTRACT;
        return this.position().add(net.minecraft.world.phys.Vec3.directionFromRotation(0.0F, this.yBodyRot).scale((up ? 3.1D : 4.8D) * getScale())).add(0.0D, (up ? 4.6D : 3.5D) * getScale(), 0.0D);
    }

    /** The bolt runs into the spines: no harm to it. */
    public void struck() {
        setVolts(volts + 1);
        this.heal(4.0F);
        this.playSound(net.minecraft.sounds.SoundEvents.TRIDENT_THUNDER.value(), 2.0F, 1.0F);
        if (this.level() instanceof ServerLevel server) {
            net.minecraft.world.phys.Vec3 p = points();
            server.sendParticles(ParticleTypes.ELECTRIC_SPARK, p.x, p.y, p.z, 60, 0.9D, 0.8D, 0.9D, 0.6D);
            for (Player player : server.players()) {
                if (player.distanceToSqr(this) < 24.0D * 24.0D) player.displayClientMessage(net.minecraft.network.chat.Component.translatable("message.ingen_genes.attract.struck", getDisplayName(), volts, com.ingen.ingengenes.entity.ai.DinoAttractGoal.MOST), true);
            }
        }
    }

    private void crackle() {
        if (this.tickCount % (16 / volts) != 0 || !(this.level() instanceof ServerLevel server)) return;
        net.minecraft.world.phys.Vec3 p = points();
        server.sendParticles(ParticleTypes.ELECTRIC_SPARK, p.x, p.y, p.z, 1 + volts, 0.7D, 0.4D, 0.7D, 0.15D);
        if (this.random.nextInt(12) == 0) this.playSound(net.minecraft.sounds.SoundEvents.BEE_STING, 0.25F, 1.9F);
    }

    @Override
    public void thunderHit(ServerLevel level, net.minecraft.world.entity.LightningBolt bolt) {
        if (!NewDinos.attracts(speciesId())) super.thunderHit(level, bolt);
        else if (this.tickCount - boltTick > 20) { // a bolt called by a trident: it touches several times
            boltTick = this.tickCount;
            struck();
        }
    }

    private int boltTick = -100;

    /** Empty bottles held against the spines fill with experience, three for one bolt. */
    private boolean bottled(Player player, ItemStack stack) {
        if (!stack.is(net.minecraft.world.item.Items.GLASS_BOTTLE) || growth() < 0.8F || isDinoSleeping()) return false;
        if (this.level().isClientSide) return true;
        if (volts <= 0) {
            player.displayClientMessage(net.minecraft.network.chat.Component.translatable("message.ingen_genes.attract.empty", getDisplayName()), true);
            return true;
        }
        int n = Math.min(3, stack.getCount());
        stack.consume(n, player);
        ItemStack full = new ItemStack(net.minecraft.world.item.Items.EXPERIENCE_BOTTLE, n);
        if (!player.getInventory().add(full)) player.drop(full, false);
        setVolts(volts - 1);
        this.playSound(net.minecraft.sounds.SoundEvents.BOTTLE_FILL_DRAGONBREATH, 1.0F, 1.3F);
        if (this.level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.ELECTRIC_SPARK, player.getX(), player.getY() + 1.2D, player.getZ(), 14, 0.4D, 0.4D, 0.4D, 0.2D);
        return true;
    }

    // ------------------------------------------------------------------ the mill (NewDinos.mills, DinoMillGoal)
    /** Until this tick it also picks up what is thrown down in front of it. */
    private int millUntil;

    public boolean milling() { return this.tickCount < millUntil; }

    /** Takes a mouthful from the hand of a player; while it is still chewing the player keeps the thing. */
    private boolean milled(Player player, ItemStack stack) {
        if (!com.ingen.ingengenes.entity.ai.DinoMillGoal.grist(stack) || growth() < 0.8F || isDinoSleeping() || getTarget() != null) return false;
        if (this.level().isClientSide || !gift().isEmpty()) return true;
        int n = Math.min(com.ingen.ingengenes.entity.ai.DinoMillGoal.MOST, stack.getCount());
        setGift(stack.copyWithCount(n));
        stack.consume(n, player);
        millUntil = this.tickCount + 6000;
        this.playSound(net.minecraft.sounds.SoundEvents.CAMEL_EAT, 1.5F, 0.7F);
        return true;
    }

    // ------------------------------------------------------------------ water on the plates (NewDinos.dews, DinoDewGoal); only on the server, saved
    private int dew;

    /** How many loads of water it carries. */
    public int dew() { return dew; }

    public void setDew(int n) { dew = Mth.clamp(n, 0, com.ingen.ingengenes.entity.ai.DinoDewGoal.MOST); }

    /** Drops along the two rows of plates. */
    public void drip(net.minecraft.core.particles.ParticleOptions what, int n) {
        if (!(this.level() instanceof ServerLevel server)) return;
        net.minecraft.world.phys.Vec3 way = net.minecraft.world.phys.Vec3.directionFromRotation(0.0F, this.yBodyRot).scale(getScale());
        for (int i = 0; i < n; i++) {
            double along = this.random.nextDouble() * 3.2D - 1.4D, side = (this.random.nextBoolean() ? 0.4D : -0.4D) + this.random.nextGaussian() * 0.1D;
            server.sendParticles(what, getX() + way.x * along - way.z * side, getY() + (2.35D - 0.12D * along * along) * getScale(), getZ() + way.z * along + way.x * side, 1, 0.0D, 0.0D, 0.0D, 0.0D);
        }
    }

    public void sayDew(String what) {
        for (Player player : this.level().players()) {
            if (player.distanceToSqr(this) < 16.0D * 16.0D) player.displayClientMessage(net.minecraft.network.chat.Component.translatable("message.ingen_genes.dew." + what, getDisplayName(), dew, com.ingen.ingengenes.entity.ai.DinoDewGoal.MOST), true);
        }
    }

    /** Glass bottles held against the flank: three for one load. A bucket takes all three loads. */
    private boolean tapped(Player player, ItemStack stack) {
        boolean bucket = stack.is(net.minecraft.world.item.Items.BUCKET);
        if (!bucket && !stack.is(net.minecraft.world.item.Items.GLASS_BOTTLE) || growth() < 0.8F || isDinoSleeping()) return false;
        if (this.level().isClientSide) return true;
        if (dew < (bucket ? com.ingen.ingengenes.entity.ai.DinoDewGoal.MOST : 1)) {
            player.displayClientMessage(net.minecraft.network.chat.Component.translatable("message.ingen_genes.dew." + (dew > 0 ? "bucket" : "empty"), getDisplayName(), dew, com.ingen.ingengenes.entity.ai.DinoDewGoal.MOST), true);
            return true;
        }
        int n = bucket ? 1 : Math.min(3, stack.getCount());
        stack.consume(n, player);
        for (int i = 0; i < n; i++) {
            ItemStack full = bucket ? new ItemStack(net.minecraft.world.item.Items.WATER_BUCKET) : net.minecraft.world.item.alchemy.PotionContents.createItemStack(net.minecraft.world.item.Items.POTION, net.minecraft.world.item.alchemy.Potions.WATER);
            if (!player.getInventory().add(full)) player.drop(full, false);
        }
        setDew(bucket ? 0 : dew - 1);
        this.playSound(bucket ? net.minecraft.sounds.SoundEvents.BUCKET_FILL : net.minecraft.sounds.SoundEvents.BOTTLE_FILL, 1.0F, 1.0F);
        drip(ParticleTypes.SPLASH, 8);
        return true;
    }

    // ------------------------------------------------------------------ the pact (NewDinos.reigns, DinoReignGoal); only on the server, saved
    private long pactUntil;
    @Nullable
    private net.minecraft.core.BlockPos court;
    @Nullable
    private java.util.UUID vassal;

    /** Ticks for which the tribute still lasts; 0 = no pact. */
    public int pactLeft() { return court == null ? 0 : (int) Math.max(0L, pactUntil - this.level().getGameTime()); }
    /** Where the tribute was paid: the place it keeps safe. */
    @Nullable
    public net.minecraft.core.BlockPos court() { return court; }
    /** Who paid last. */
    @Nullable
    public java.util.UUID vassal() { return vassal; }

    /** Nobody paid again: it is its own master and hungry. */
    public void endPact() {
        court = null;
        vassal = null;
        hunger = Math.max(hunger, 65.0F);
    }

    /** A sneaking player pays with meat; as much as it takes at once. Without sneaking the meat is plain food. */
    private int paid(Player player, ItemStack stack) {
        int left = pactLeft(), n = Math.min(stack.getCount(), (com.ingen.ingengenes.entity.ai.DinoReignGoal.MOST - left) / com.ingen.ingengenes.entity.ai.DinoReignGoal.PIECE);
        if (n > 0) {
            if (court == null) {
                court = this.blockPosition();
                settle();
            }
            vassal = player.getUUID();
            pactUntil = this.level().getGameTime() + left + (long) n * com.ingen.ingengenes.entity.ai.DinoReignGoal.PIECE;
            feed(40.0F * n);
            setTarget(null);
            this.playEatingSound();
            this.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            callSound();
        }
        player.displayClientMessage(net.minecraft.network.chat.Component.translatable("message.ingen_genes.reign." + (n > 0 ? "paid" : "enough"), getDisplayName(), pactLeft() / 1200), true);
        return n;
    }

    /** Its torches (NewDinos.lights); only on the server. */
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoLightGoal lighter;

    // ------------------------------------------------------------------ the scent of a plant (NewDinos.scents, DinoScentGoal); only on the server, not saved
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoScentGoal scent;

    /** Food is eaten as ever, unless the player sneaks; every other plant is a scent to follow. */
    private boolean givenScent(Player player, ItemStack stack) {
        if (growth() < 0.8F || isDinoSleeping() || com.ingen.ingengenes.entity.ai.DinoScentGoal.plant(stack) == null || isFood(stack) && !player.isSecondaryUseActive()) return false;
        if (!this.level().isClientSide && scent != null && scent.offer(player, stack)) stack.consume(1, player);
        return true;
    }

    // ------------------------------------------------------------------ leading others to prey (NewDinos.leads, DinoLeadGoal); only on the server, not saved
    private boolean leading;
    private int ledUntil;

    public void leading(boolean on) {
        leading = on;
        ledUntil = this.tickCount + 1200;
    }

    /** Leads somebody, or did so within the last minute: no hunter eats its guide. */
    public boolean guides() {
        return leading || ledUntil > this.tickCount;
    }

    // ------------------------------------------------------------------ a race between two of a herd (NewDinos.races, DinoRaceGoal); only on the server, not saved
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoRaceGoal.Heat heat;

    @Nullable
    public com.ingen.ingengenes.entity.ai.DinoRaceGoal.Heat heat() {
        return heat;
    }

    public void heat(@Nullable com.ingen.ingengenes.entity.ai.DinoRaceGoal.Heat h) {
        heat = h;
    }

    // ------------------------------------------------------------------ felling a tree together (NewDinos.fells, DinoFellGoal); only on the server, not saved
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoFellGoal.Felling felling;
    private long felledAt = Long.MIN_VALUE / 2;

    @Nullable
    public com.ingen.ingengenes.entity.ai.DinoFellGoal.Felling felling() {
        return felling;
    }

    public void fell(@Nullable com.ingen.ingengenes.entity.ai.DinoFellGoal.Felling f) {
        felling = f;
        if (f != null) felledAt = this.level().getGameTime();
    }

    public long felledAt() {
        return felledAt;
    }

    // ------------------------------------------------------------------ over the water (NewDinos.crosses, DinoCrossGoal); only on the server, not saved
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoCrossGoal.Crossing crossing;
    private long crossedAt = Long.MIN_VALUE / 2;
    /** Who has fed it, and until when it lets them sit on its back. */
    @Nullable
    private java.util.UUID feeder;
    private long feederUntil;

    @Nullable
    public com.ingen.ingengenes.entity.ai.DinoCrossGoal.Crossing crossing() {
        return crossing;
    }

    public void cross(@Nullable com.ingen.ingengenes.entity.ai.DinoCrossGoal.Crossing c) {
        crossing = c;
        crossedAt = this.level().getGameTime();
    }

    public long crossedAt() {
        return crossedAt;
    }

    /** Fed from the hand it lets that player sit up for a day; with an empty hand he gets on and the herd sets off for the far shore. */
    @Nullable
    private InteractionResult boards(Player player, InteractionHand hand, ItemStack stack) {
        if (!NewDinos.crosses(speciesId()) || growth() < 0.8F || isDinoSleeping()) return null;
        if (isFood(stack)) {
            boolean love = growth() >= 1.0F && this.getAge() == 0 && this.canFallInLove() && hunger < 20.0F;
            if (!this.level().isClientSide) {
                feeder = player.getUUID();
                feederUntil = this.level().getGameTime() + 24000L;
            }
            if (love) return null; // not hungry: that is courtship
            if (!this.level().isClientSide) {
                this.usePlayerItem(player, hand, stack);
                feed(40.0F);
                this.playEatingSound();
                this.triggerAnim(DinoAnimations.ACTION, DinoAnimations.PLAY);
                com.ingen.ingengenes.entity.ai.DinoGroomGoal.hearts(this);
            }
            return InteractionResult.sidedSuccess(this.level().isClientSide);
        }
        if (!stack.isEmpty() || hand != InteractionHand.MAIN_HAND || player.isSecondaryUseActive() || this.isVehicle()) return null;
        if (this.level().isClientSide) return InteractionResult.SUCCESS;
        if (!player.getUUID().equals(feeder) || this.level().getGameTime() > feederUntil) {
            player.displayClientMessage(net.minecraft.network.chat.Component.translatable("message.ingen_genes.cross.stranger", this.getName()), true);
            return InteractionResult.CONSUME;
        }
        if (!com.ingen.ingengenes.entity.ai.DinoCrossGoal.board(this, player))
            player.displayClientMessage(net.minecraft.network.chat.Component.translatable("message.ingen_genes.cross.no_shore", this.getName()), true);
        return InteractionResult.SUCCESS;
    }

    // ------------------------------------------------------------------ gifts (NewDinos.woos, DinoWooGoal)
    private static final EntityDataAccessor<ItemStack> DATA_GIFT = SynchedEntityData.defineId(BaseDinoEntity.class, EntityDataSerializers.ITEM_STACK);
    @Nullable
    private com.ingen.ingengenes.entity.ai.DinoWoo woo;

    public com.ingen.ingengenes.entity.ai.DinoWoo woo() {
        if (woo == null) woo = new com.ingen.ingengenes.entity.ai.DinoWoo();
        return woo;
    }

    /** What it carries in its mouth for somebody else. */
    public ItemStack gift() { return this.entityData.get(DATA_GIFT); }
    public void setGift(ItemStack stack) { this.entityData.set(DATA_GIFT, stack); }

    /** Its species already has a use for its mouth (GiftLayer). */
    public boolean carriesByNature() {
        String s = speciesId();
        return NewDinos.composts(s) || NewDinos.mills(s) || NewDinos.eases(s) || NewDinos.woos(s) || NewDinos.stamps(s) || NewDinos.carves(s) || NewDinos.lights(s) > 0.0D || NewDinos.cracks(s) > 0.0D;
    }

    public void dropGift() {
        if (this.level().isClientSide || gift().isEmpty()) return;
        this.spawnAtLocation(gift());
        setGift(ItemStack.EMPTY);
    }

    /** A grown male that is not hungry keeps the meat from the hand of a player for a female; with none about he eats it and remembers who gave it. */
    private boolean givenGift(Player player, InteractionHand hand, ItemStack stack) {
        if (!isMale() || !isFood(stack) || isDinoSleeping() || growth() < 1.0F || this.getAge() != 0 || !gift().isEmpty() || this.isInLove()) return false;
        if (this.level().isClientSide) return true;
        long now = this.level().getGameTime();
        boolean bride = hunger < 60.0F && com.ingen.ingengenes.entity.ai.DinoWooGoal.bride(this, 20.0D) != null;
        if (bride) {
            setGift(stack.copyWithCount(1));
            woo().now(now);
            this.playSound(SoundEvents.ITEM_PICKUP, 0.6F, 0.8F);
        } else {
            feed(40.0F);
            this.playEatingSound();
            this.triggerAnim(DinoAnimations.ACTION, DinoAnimations.PLAY);
        }
        woo().befriend(player, now);
        if (bride) woo().now(now);
        this.usePlayerItem(player, hand, stack);
        com.ingen.ingengenes.entity.ai.DinoGroomGoal.hearts(this);
        return true;
    }

    /** The spines knock together while it threatens. */
    private void clatter() {
        if (dinoAction() == DinoAnimations.ACT_DISPLAY && this.tickCount % 5 == 0 && NewDinos.bristles(speciesId())) {
            this.playSound(net.minecraft.sounds.SoundEvents.BONE_BLOCK_HIT, 0.5F, 1.5F + this.random.nextFloat() * 0.4F);
        }
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        if (isHeld()) return false;
        if (com.ingen.ingengenes.entity.ai.DinoCrackGoal.crushes(this, target) && super.doHurtTarget(target)) {
            if (target.isAlive()) com.ingen.ingengenes.entity.ai.DinoCrackGoal.crush(this, (LivingEntity) target);
            return true;
        }
        boolean hit = super.doHurtTarget(target);
        if (hit && traits != null && target instanceof LivingEntity e && e.isAlive()) traits.bit(e);
        return hit; // 2.0.57: DinoHuntGoal starts the animation, the damage comes with the bite
    }

    // ------------------------------------------------------------------ GeckoLib
    @Override
    public String speciesId() {
        // 2.0.12 fix: Mob's constructor runs registerGoals() before this class assigns speciesId, and
        // Set.of(...).contains(null) throws. That exception made every spawn egg (and natural spawn) fail silently.
        if (speciesId == null) {
            speciesId = BuiltInRegistries.ENTITY_TYPE.getKey(this.getType()).getPath();
        }
        return speciesId;
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        DinoAnimations.register(this, controllers);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return geoCache;
    }

    // ------------------------------------------------------------------ save
    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        if (carvedUntil > this.level().getGameTime()) tag.putLong("InGenCarvedUntil", carvedUntil);
        tag.putString("InGenDNA", this.entityData.get(DATA_DNA));
        tag.putBoolean("InGenMale", this.entityData.get(DATA_MALE));
        tag.putInt("InGenVariant", this.entityData.get(DATA_VARIANT));
        tag.putInt("InGenRaceMarkers", 1); // 2.0.25: genome has real race markers M2 / M3
        tag.putFloat("InGenGrowth", this.growthServer);
        tag.putBoolean("InGenSleeping", isDinoSleeping());
        tag.putString("InGenMutation", this.entityData.get(DATA_MUTATION));
        tag.putString("InGenLineage", this.entityData.get(DATA_LINEAGE));
        tag.putInt("InGenGeneration", generation);
        tag.putFloat("InGenHunger", hunger);
        tag.putFloat("InGenThirst", thirst);
        tag.putFloat("InGenBoredom", boredom);
        tag.putFloat("InGenRank", rank);
        if (scars() > 0) tag.putInt("InGenScars", scars());
        if (dust() > 0.0F) {
            tag.putFloat("InGenDust", dust());
            tag.putInt("InGenDustTone", dustTone());
        }
        if (trims != null && trims.count() > 0) tag.putString("InGenTrims", trims.save());
        if (splinter != null) splinter.save(tag);
        if (grit > 0) {
            tag.putInt("InGenGrit", grit);
            tag.putInt("InGenGritWorn", gritWorn);
        }
        if (warmth > 0) tag.putInt("InGenWarmth", warmth);
        if (home != null) tag.putLong("InGenHome", home.asLong());
        if (volts > 0) tag.putInt("InGenVolts", volts);
        if (dew > 0) tag.putInt("InGenDew", dew);
        if (venomIn() > 0) tag.putInt("InGenVenom", venomIn());
        if (court != null) {
            tag.putLong("InGenCourt", court.asLong());
            tag.putLong("InGenPact", pactUntil);
            if (vassal != null) tag.putUUID("InGenVassal", vassal);
        }
        if (wits != null) wits.save(tag);
        if (orchard != null) orchard.save(tag);
        if (woo != null) woo.save(tag);
        if (!gift().isEmpty()) tag.put("InGenGift", gift().save(this.registryAccess()));
        if (fooledTimes() > 0) {
            tag.putInt("InGenFooled", fooledTimes);
            tag.putLong("InGenFooledUntil", fooledUntil);
        }
        if (nesting != null) nesting.save(tag);
        if (traits != null) {
            tag.putString("InGenExtras", extras());
            traits.save(tag);
        }
        if (trail != null) trail.save(tag);
        if (wells != null) wells.save(tag);
        if (bond != null) bond.save(tag);
        if (meat > 0.0F) {
            tag.putFloat("InGenMeat", meat);
            tag.putInt("InGenCarcass", carcassTicks);
            if (opened > 0) tag.putInt("InGenOpened", opened);
            if (stashedBy != null) tag.putString("InGenStashedBy", stashedBy);
        }
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if (tag.contains("InGenDNA")) this.entityData.set(DATA_DNA, tag.getString("InGenDNA"));
        if (tag.contains("InGenMale")) this.entityData.set(DATA_MALE, tag.getBoolean("InGenMale"));
        if (tag.contains("InGenVariant")) this.entityData.set(DATA_VARIANT, tag.getInt("InGenVariant"));
        if (tag.contains("InGenDNA") && !tag.contains("InGenRaceMarkers")) {
            // 2.0.25: a dinosaur from an older version had random letters where markers M2 / M3 now are
            this.entityData.set(DATA_DNA, RaceMarkers.upgradeLegacy(this.entityData.get(DATA_DNA), getVariant()));
        }
        if (tag.contains("InGenExtras") || traits != null) {
            setExtras(tag.getString("InGenExtras"));
            if (traits != null) traits.load(tag);
        }
        carvedUntil = tag.getLong("InGenCarvedUntil");
        setGrowth(tag.contains("InGenGrowth") ? tag.getFloat("InGenGrowth") : 1.0F);
        if (tag.contains("InGenSleeping")) setDinoSleeping(tag.getBoolean("InGenSleeping"));
        if (tag.contains("InGenMutation")) this.entityData.set(DATA_MUTATION, tag.getString("InGenMutation"));
        if (tag.contains("InGenLineage")) this.entityData.set(DATA_LINEAGE, tag.getString("InGenLineage"));
        this.generation = tag.getInt("InGenGeneration");
        setScars(tag.getInt("InGenScars"));
        setDust(tag.getInt("InGenDustTone"), tag.getFloat("InGenDust"));
        setGrit(tag.getInt("InGenGrit"));
        if (tag.contains("InGenSplinter")) splinter().load(tag.getCompound("InGenSplinter"));
        if (tag.contains("InGenTrims")) {
            trims().load(tag.getString("InGenTrims"));
            showTrims(trims().save());
        }
        gritWorn = tag.getInt("InGenGritWorn");
        this.fooledTimes = tag.getInt("InGenFooled");
        this.fooledUntil = tag.getLong("InGenFooledUntil");
        if (tag.contains("InGenHunger")) hunger = tag.getFloat("InGenHunger");
        if (tag.contains("InGenThirst")) thirst = tag.getFloat("InGenThirst");
        if (tag.contains("InGenBoredom")) boredom = tag.getFloat("InGenBoredom");
        rank = tag.getFloat("InGenRank");
        setVolts(tag.getInt("InGenVolts"));
        setDew(tag.getInt("InGenDew"));
        venomAt = this.tickCount + tag.getInt("InGenVenom");
        if (tag.contains("InGenCourt")) {
            court = net.minecraft.core.BlockPos.of(tag.getLong("InGenCourt"));
            pactUntil = tag.getLong("InGenPact");
            vassal = tag.hasUUID("InGenVassal") ? tag.getUUID("InGenVassal") : null;
        }
        if (tag.contains("InGenHome")) home = net.minecraft.core.BlockPos.of(tag.getLong("InGenHome"));
        if (tag.contains("InGenLessons")) wits().load(tag);
        if (tag.contains("InGenSeeds")) orchard().load(tag);
        if (tag.contains("InGenWoo")) woo().load(tag);
        setGift(tag.contains("InGenGift") ? ItemStack.parseOptional(this.registryAccess(), tag.getCompound("InGenGift")) : ItemStack.EMPTY);
        if (NewDinos.nests(speciesId()) || NewDinos.broods(speciesId())) nesting().load(tag);
        if (NewDinos.trails(speciesId())) trail().load(tag);
        if (NewDinos.delves(speciesId())) wells().load(tag, this.registryAccess());
        if (NewDinos.pairs(speciesId()) || tag.hasUUID("InGenMate") || tag.contains("InGenWidowed")) bond().load(tag);
        meat = tag.getFloat("InGenMeat");
        carcassTicks = tag.getInt("InGenCarcass");
        opened = tag.getInt("InGenOpened");
        stashedBy = tag.contains("InGenStashedBy") ? tag.getString("InGenStashedBy") : null;
        applyGenomeTraits();
        warmth = tag.getInt("InGenWarmth");
        applyWarmth();
        // 2.0.57: base attributes are saved with the animal; dinosaurs from older worlds get the new speed and strength
        float health = this.getHealth() / Math.max(1.0F, this.getMaxHealth());
        setBase(Attributes.MAX_HEALTH, species().health());
        setBase(Attributes.ATTACK_DAMAGE, species().damage());
        setBase(Attributes.ARMOR, bonyArmor(speciesId()));
        setBase(Attributes.ARMOR_TOUGHNESS, bonyArmor(speciesId()) * 0.75D);
        setBase(Attributes.MOVEMENT_SPEED, species().baseSpeed());
        setBase(Attributes.WATER_MOVEMENT_EFFICIENCY, wading(speciesId()));
        setBase(Attributes.STEP_HEIGHT, step(speciesId()));
        setBase(Attributes.FOLLOW_RANGE, (temperament().hunts() ? 30.0D : 16.0D) + species().heightM() * 2.0D);
        if (meat > 0.0F) this.entityData.set(DATA_MEAT, (float) Mth.clamp(meat / Math.max(0.01D, edibleMass()), 0.0D, 1.0D));
        if (this.getHealth() > 0.0F) this.setHealth(Math.max(1.0F, health * this.getMaxHealth()));
    }

    private void setBase(net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> attribute, double value) {
        AttributeInstance instance = this.getAttribute(attribute);
        if (instance != null) instance.setBaseValue(value);
    }

    public boolean carnivore() {
        return CARNIVORES.contains(speciesId()) || NewDinos.eats(speciesId(), DinoTemperament.Diet.CARNIVORE);
    }

    /** A grown meat eater with a very high aggression gene goes for players by itself. */
    public boolean huntsPlayers() {
        return carnivore() && !hasGene(com.ingen.ingengenes.genetics.ExtraGene.DOG_TAMENESS) && gene(DnaGenome.GENE_AGGRESSION) >= HUNTS_PLAYERS_FROM && growth() >= 1.0F;
    }

    // ------------------------------------------------------------------ food and breeding (2.0.12)
    private TagKey<net.minecraft.world.item.Item> foodTag() {
        String id = speciesId();
        if ((CARNIVORES.contains(id) || NewDinos.eats(id, DinoTemperament.Diet.CARNIVORE))) return CARNIVORE_FOOD;
        if ((PISCIVORES.contains(id) || NewDinos.eats(id, DinoTemperament.Diet.PISCIVORE))) return PISCIVORE_FOOD;
        if ((OMNIVORES.contains(id) || NewDinos.eats(id, DinoTemperament.Diet.OMNIVORE))) return CARNIVORE_FOOD; // gallimimus also takes plants, see isFood
        return HERBIVORE_FOOD;
    }

    /** Meat for predators, fish for the spinosaurus, plants for herbivores, both for the gallimimus. */
    @Override
    public boolean isFood(ItemStack stack) {
        if (stack.is(net.minecraft.world.item.Items.BAMBOO) && hasGene(com.ingen.ingengenes.genetics.ExtraGene.BAMBOO)) return true;
        if ((OMNIVORES.contains(speciesId()) || NewDinos.eats(speciesId(), DinoTemperament.Diet.OMNIVORE))) return stack.is(CARNIVORE_FOOD) || stack.is(HERBIVORE_FOOD);
        return stack.is(foodTag());
    }

    /**
     * Feeding a hatchling speeds its growth up by 10%. Feeding an adult puts it "in love" (vanilla hearts);
     * a male and a female in love find each other, court, and the female lays a fertile egg.
     */
    @Override
    public InteractionResult mobInteract(Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (stack.getItem() instanceof com.ingen.ingengenes.tablet.DinoTabletItem) return InteractionResult.PASS; // 2.0.72: the tablet only reads it
        if ((splinters() & com.ingen.ingengenes.entity.ai.DinoSplinter.STUCK) != 0 && stack.isEmpty() && hand == InteractionHand.MAIN_HAND) {
            if (!this.level().isClientSide) splinter().pull(player);
            return InteractionResult.sidedSuccess(this.level().isClientSide);
        }
        if (stack.isEmpty() && hand == InteractionHand.MAIN_HAND && com.ingen.ingengenes.entity.ai.DinoPlugGoal.shut(this)) {
            if (!this.level().isClientSide && plug != null) plug.ask();
            return InteractionResult.sidedSuccess(this.level().isClientSide);
        }
        if (stack.isEmpty() && hand == InteractionHand.MAIN_HAND && NewDinos.boosts(speciesId()) && growth() >= 0.9F && !isDinoSleeping() && !player.isSecondaryUseActive() && !player.isPassenger()) {
            if (!this.level().isClientSide && booster != null && !booster.ask(player)) return InteractionResult.CONSUME;
            return InteractionResult.sidedSuccess(this.level().isClientSide);
        }
        if (stack.isEmpty() && hand == InteractionHand.MAIN_HAND && NewDinos.tweezes(speciesId()) && growth() >= 0.8F && !isDinoSleeping() && !player.isSecondaryUseActive() && !player.isPassenger()) {
            if (!this.level().isClientSide && tweezer != null) tweezer.ask(player);
            return InteractionResult.sidedSuccess(this.level().isClientSide);
        }
        InteractionResult adorned = adorned(player, hand, stack);
        if (adorned != null) return adorned;
        if (NewDinos.orchards(speciesId()) && givenSeeds(player, hand, stack)) return InteractionResult.sidedSuccess(this.level().isClientSide);
        if (NewDinos.woos(speciesId()) && givenGift(player, hand, stack)) return InteractionResult.sidedSuccess(this.level().isClientSide);
        if (NewDinos.homes(speciesId()) && shownCompass(player, stack)) return InteractionResult.sidedSuccess(this.level().isClientSide);
        if (!NewDinos.homes(speciesId()) && hasGene(com.ingen.ingengenes.genetics.ExtraGene.INNER_COMPASS) && stack.is(net.minecraft.world.item.Items.COMPASS) && !isDinoSleeping()) {
            if (!this.level().isClientSide) traits.compass(player, stack);
            return InteractionResult.sidedSuccess(this.level().isClientSide);
        }
        if (NewDinos.eases(speciesId()) && shownFeather(player, stack)) return InteractionResult.sidedSuccess(this.level().isClientSide);
        if (NewDinos.batters(speciesId()) && shownPickaxe(player, stack)) return InteractionResult.sidedSuccess(this.level().isClientSide);
        if (NewDinos.sheds(speciesId()) && shownArmour(player, stack)) return InteractionResult.sidedSuccess(this.level().isClientSide);
        if (NewDinos.lends(speciesId()) && stack.is(net.minecraft.world.item.Items.SPIDER_EYE) && growth() >= 0.8F) {
            if (!this.level().isClientSide && lending != null && lending.offer(player)) stack.consume(1, player);
            return InteractionResult.sidedSuccess(this.level().isClientSide);
        }
        if (NewDinos.unearths(speciesId()) > 0.0D && shownBrush(player, hand, stack)) return InteractionResult.sidedSuccess(this.level().isClientSide);
        if (NewDinos.lights(speciesId()) > 0.0D && com.ingen.ingengenes.entity.ai.DinoLightGoal.torch(stack) && growth() >= 0.8F && !isDinoSleeping()) {
            if (!this.level().isClientSide && lighter != null) {
                int taken = lighter.offer(player, stack);
                if (taken > 0) this.playSound(SoundEvents.ITEM_PICKUP, 0.6F, 0.8F);
                stack.consume(taken, player);
            }
            return InteractionResult.sidedSuccess(this.level().isClientSide);
        }
        if (NewDinos.scents(speciesId()) > 0.0D && givenScent(player, stack)) return InteractionResult.sidedSuccess(this.level().isClientSide);
        if (stack.is(net.minecraft.world.item.Items.BONE) && NewDinos.cracks(speciesId()) > 0.0D && growth() >= 0.6F && !isDinoSleeping()) {
            if (!this.level().isClientSide && cracker != null && cracker.offer(player, stack)) stack.consume(1, player);
            return InteractionResult.sidedSuccess(this.level().isClientSide);
        }
        if (NewDinos.envenoms(speciesId()) && com.ingen.ingengenes.entity.ai.DinoVenomGoal.takes(stack) && growth() >= 0.8F && !isDinoSleeping()) {
            if (!this.level().isClientSide && venomer != null) venomer.offer(player, stack);
            return InteractionResult.sidedSuccess(this.level().isClientSide);
        }
        if (NewDinos.mills(speciesId()) && milled(player, stack)) return InteractionResult.sidedSuccess(this.level().isClientSide);
        if (NewDinos.dews(speciesId()) && tapped(player, stack)) return InteractionResult.sidedSuccess(this.level().isClientSide);
        if (NewDinos.attracts(speciesId()) && bottled(player, stack)) return InteractionResult.sidedSuccess(this.level().isClientSide);
        if (NewDinos.reigns(speciesId()) && isFood(stack) && player.isSecondaryUseActive() && growth() >= 0.9F && !isDinoSleeping() && getTarget() != player) {
            if (!this.level().isClientSide) stack.consume(paid(player, stack), player);
            return InteractionResult.sidedSuccess(this.level().isClientSide);
        }
        InteractionResult boarded = boards(player, hand, stack);
        if (boarded != null) return boarded;
        if (isFood(stack) && !isDinoSleeping()) {
            if (traits != null && !this.level().isClientSide) traits.fedBy(player);
            if (growth() < 1.0F) {
                if (!this.level().isClientSide) {
                    float worth = stack.is(net.minecraft.world.item.Items.ROTTEN_FLESH) ? rottenMeal(40.0F) : 40.0F;
                    this.usePlayerItem(player, hand, stack);
                    setGrowth(growth() + 0.1F);
                    feed(worth);
                    this.playEatingSound();
                    if (this.level() instanceof ServerLevel server) {
                        server.sendParticles(ParticleTypes.HAPPY_VILLAGER, getX(), getY() + getBbHeight() * 0.8D, getZ(),
                                5, getBbWidth() * 0.4D, 0.2D, getBbWidth() * 0.4D, 0.0D);
                    }
                }
                return InteractionResult.sidedSuccess(this.level().isClientSide);
            }
            if (this.getAge() == 0 && this.canFallInLove()) {
                if (!this.level().isClientSide) {
                    float worth = stack.is(net.minecraft.world.item.Items.ROTTEN_FLESH) ? rottenMeal(40.0F) : 40.0F;
                    this.usePlayerItem(player, hand, stack);
                    this.setInLove(player);
                    feed(worth);
                    this.playEatingSound();
                }
                return InteractionResult.sidedSuccess(this.level().isClientSide);
            }
            // 2.0.23: a hungry adult that cannot breed right now still takes food from the hand
            if (hunger > 20.0F) {
                if (!this.level().isClientSide) {
                    float worth = stack.is(net.minecraft.world.item.Items.ROTTEN_FLESH) ? rottenMeal(40.0F) : 40.0F;
                    this.usePlayerItem(player, hand, stack);
                    feed(worth);
                    this.playEatingSound();
                    this.triggerAnim(DinoAnimations.ACTION, DinoAnimations.PLAY);
                }
                return InteractionResult.sidedSuccess(this.level().isClientSide);
            }
            return InteractionResult.CONSUME;
        }
        if (stack.is(net.minecraft.world.item.Items.BRUSH) && NewDinos.groomAhead(speciesId()) > 0.0D) return brushed(player, hand, stack);
        if (stack.is(net.minecraft.world.item.Items.BONE) && NewDinos.tugReach(speciesId()) > 0.0D) { // the other end of the bone
            return this.level().isClientSide || !tugging().offer(this, player) ? InteractionResult.CONSUME : InteractionResult.SUCCESS;
        }
        return super.mobInteract(player, hand);
    }

    protected void playEatingSound() {
        this.playSound(SoundEvents.GENERIC_EAT, 1.0F, 0.8F + this.random.nextFloat() * 0.3F);
    }

    /** Same species, one male and one female, both adult, awake and in love. */
    @Override
    public boolean canMate(Animal other) {
        return other != this && other instanceof BaseDinoEntity dino && dino.getType() == this.getType()
                && (bond == null || !bond.refuses(dino)) && dino.isMale() != this.isMale() && this.isInLove() && dino.isInLove()
                && this.growth() >= 1.0F && dino.growth() >= 1.0F && !this.isDinoSleeping() && !dino.isDinoSleeping();
    }

    /**
     * 2.0.12: instead of a live baby, the female lays a fertile egg at her feet. The egg carries the inherited
     * genome ({@link GeneticInheritance}), both parents and their DNA. Both parents rest for {@link #BREED_COOLDOWN}.
     */
    @Override
    public void spawnChildFromBreeding(ServerLevel level, Animal partner) {
        if (!(partner instanceof BaseDinoEntity other)) return;
        BaseDinoEntity mother = this.isMale() ? other : this;
        BaseDinoEntity father = this.isMale() ? this : other;
        // 2.0.21: aberrations are less fertile: half the time the courtship gives no egg
        if ((mother.getMutation().isAberration() || father.getMutation().isAberration())
                && this.random.nextInt(100) < ABERRANT_INFERTILE) {
            this.setAge(restAfterEggs());
            other.setAge(other.restAfterEggs());
            this.resetLove();
            other.resetLove();
            level.sendParticles(ParticleTypes.SMOKE, mother.getX(), mother.getY() + mother.getBbHeight(), mother.getZ(),
                    6, 0.4D, 0.3D, 0.4D, 0.0D);
            return;
        }
        if (NewDinos.nests(speciesId()) || NewDinos.broods(speciesId())) { // two or three eggs (four or five of the small ones of a sauropod; two pairs for a ring), which go into a nest (DinoNestGoal, DinoBroodGoal)
            int more = mother.hasGene(com.ingen.ingengenes.genetics.ExtraGene.TWINS) && level.getRandom().nextFloat() < 0.4F ? -1 : 0;
            for (int i = NewDinos.broods(speciesId()) ? 4 : (NewDinos.bakes(speciesId()) ? 4 : 2) + level.getRandom().nextInt(2); i > more; i--) mother.nesting().clutch.add(eggOf(level, mother, father));
        } else {
            boolean two = mother.hasGene(com.ingen.ingengenes.genetics.ExtraGene.TWINS) && level.getRandom().nextFloat() < 0.4F;
            for (int i = two ? 2 : 1; i > 0; i--) {
                ItemStack stack = DinoEggItem.create(eggOf(level, mother, father));
                ItemEntity drop = new ItemEntity(level, mother.getX(), mother.getY() + 0.3D, mother.getZ(), stack);
                drop.setDefaultPickUpDelay();
                level.addFreshEntity(drop);
            }
            level.playSound(null, mother.blockPosition(), SoundEvents.SNIFFER_EGG_PLOP, mother.getSoundSource(), 1.0F, 1.0F);
        }

        ServerPlayer cause = this.getLoveCause();
        if (cause == null) cause = other.getLoveCause();
        if (cause != null) {
            cause.awardStat(net.minecraft.stats.Stats.ANIMALS_BRED);
            net.minecraft.advancements.CriteriaTriggers.BRED_ANIMALS.trigger(cause, this, other, null);
        }
        com.ingen.ingengenes.entity.ai.DinoBond.join(this, other);
        this.setAge(restAfterEggs());
        other.setAge(other.restAfterEggs());
        this.resetLove();
        other.resetLove();
        level.broadcastEntityEvent(this, (byte) 18);
        if (level.getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT)) {
            level.addFreshEntity(new ExperienceOrb(level, this.getX(), this.getY(), this.getZ(), this.getRandom().nextInt(7) + 1));
        }
        level.sendParticles(ParticleTypes.HEART, mother.getX(), mother.getY() + mother.getBbHeight(), mother.getZ(),
                6, 0.4D, 0.3D, 0.4D, 0.0D);
    }

    /** One egg with its own draw of the parents' genes. */
    private static DinoEggData eggOf(ServerLevel level, BaseDinoEntity mother, BaseDinoEntity father) {
        GeneticInheritance.Result child = GeneticInheritance.inherit(mother.genome(), father.genome(),
                mother.getMutation(), father.getMutation(), level.getRandom());
        // 2.0.21: inbreeding and the parents' mutations stress the egg
        int stress = com.ingen.ingengenes.genetics.GeneticStress.ofBreeding(mother.lineageName(), father.lineageName(),
                mother.lineage(), father.lineage(), mother.getMutation(), father.getMutation());
        if (mother.hasGene(com.ingen.ingengenes.genetics.ExtraGene.PAIR_BOND) && mother.bond().mate() == father) stress -= 10; // a calm pair, a calm egg
        String extras = ExtraTraits.inherited(mother, father); // 2.0.75
        stress -= Math.max(mother.traits != null ? mother.traits.wisdom() : 0, father.traits != null ? father.traits.wisdom() : 0); // the older one counts, never both
        if (child.visible() != DinoMutation.NONE && child.visible() != mother.getMutation() && child.visible() != father.getMutation() // a new fault of the parents' germ cells
                && (mother.hasGene(com.ingen.ingengenes.genetics.ExtraGene.LONG_HEALTH) || father.hasGene(com.ingen.ingengenes.genetics.ExtraGene.LONG_HEALTH)) && level.getRandom().nextInt(4) != 0)
            child = new GeneticInheritance.Result(child.genome(), child.mutations() - 1, DinoMutation.NONE);
        return new DinoEggData(mother.speciesId(), child.genome(), mother.lineageName(), father.lineageName(),
                mother.genome().getSequence(), father.genome().getSequence(), child.mutations(), child.visible().id,
                Math.max(mother.generation(), father.generation()) + 1,
                com.ingen.ingengenes.genetics.GeneticStress.clamp(stress + com.ingen.ingengenes.genetics.ExtraGenes.crowding(com.ingen.ingengenes.genetics.ExtraGenes.parse(extras)))).withExtras(extras);
    }

    /**
     * A spawn egg used on an adult makes a hatchling of the same race (2.0.11). Since 2.0.12 it inherits from the
     * clicked adult as if it were both parents (no mutation chance from a spawn egg).
     */
    @Nullable
    @Override
    public AgeableMob getBreedOffspring(ServerLevel level, AgeableMob partner) {
        Entity child = this.getType().create(level);
        if (child instanceof BaseDinoEntity dino) {
            dino.initGenetics(this.getVariant(), level.getRandom().nextBoolean(), level.getRandom().nextLong());
            dino.entityData.set(DATA_DNA, this.genome().getSequence());
            dino.setExtras(extras());
            dino.applyGenomeTraits();
            dino.setGrowth(0.0F);
            return dino;
        }
        return null;
    }
}
