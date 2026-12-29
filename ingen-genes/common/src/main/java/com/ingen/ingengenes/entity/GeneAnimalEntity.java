package com.ingen.ingengenes.entity;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.ai.living.LivingBurrowGoal;
import com.ingen.ingengenes.entity.ai.living.LivingChargeGoal;
import com.ingen.ingengenes.entity.ai.living.LivingHuntGoal;
import com.ingen.ingengenes.entity.ai.living.LivingPastimeGoal;
import com.ingen.ingengenes.entity.ai.living.LivingSleepGoal;
import com.ingen.ingengenes.entity.ai.living.LivingSparGoal;
import com.ingen.ingengenes.entity.ai.living.LivingStrikeGoal;
import com.ingen.ingengenes.entity.ai.living.LivingWarnGoal;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.genetics.DinoVariant;
import com.ingen.ingengenes.lab.GeneAnimal;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.TagKey;
import net.minecraft.util.RandomSource;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.entity.AgeableMob;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.BreedGoal;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.FollowParentGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.PanicGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.TemptGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.ServerLevelAccessor;
import org.jetbrains.annotations.Nullable;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.AnimatableManager;
import software.bernie.geckolib.util.GeckoLibUtil;

import java.util.ArrayList;
import java.util.List;

/**
 * 2.0.19: living gene-donor animals (ostrich, crocodile, komodo dragon, giant tortoise, owl, gecko).
 * Same look rules as the dinosaurs: sex (male / female texture + size dimorphism) and regional race
 * (only races that exist in real life, see {@link GeneAnimal#raceFor}), synced to clients with SynchedEntityData.
 * They breed like vanilla animals (live young that inherit the race of the parent).
 * <p>The goals are only built from {@link #kind()}, which reads the entity type, never a field set after
 * {@code super()} (Mob's constructor calls registerGoals() first).
 */
public class GeneAnimalEntity extends Animal implements DinoAnimations.Animated, DinoAnimations.Textured {
    private static final EntityDataAccessor<Boolean> DATA_MALE =
            SynchedEntityData.defineId(GeneAnimalEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Integer> DATA_VARIANT =
            SynchedEntityData.defineId(GeneAnimalEntity.class, EntityDataSerializers.INT);
    /** 2.0.74: looping pose (DinoAnimations.ACT_*) and sleep. */
    private static final EntityDataAccessor<Integer> DATA_ACTION =
            SynchedEntityData.defineId(GeneAnimalEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> DATA_ASLEEP =
            SynchedEntityData.defineId(GeneAnimalEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Integer> DATA_MOOD =
            SynchedEntityData.defineId(GeneAnimalEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> DATA_POUCH =
            SynchedEntityData.defineId(GeneAnimalEntity.class, EntityDataSerializers.BOOLEAN);
    /** 2.0.77: BaseDinoEntity.FLIGHT_* of a bird. */
    private static final EntityDataAccessor<Integer> DATA_FLIGHT =
            SynchedEntityData.defineId(GeneAnimalEntity.class, EntityDataSerializers.INT);
    private static final ResourceLocation SEX_SCALE_ID = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "sexual_dimorphism_scale");

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private GeneAnimal kind;
    /** 2.0.74: who hurt it or its herd (LivingHabits.remembers), and how much is still to be made good. */
    private final java.util.Map<java.util.UUID, Integer> grudges = new java.util.LinkedHashMap<>();

    public GeneAnimalEntity(EntityType<? extends Animal> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder attributesFor(GeneAnimal animal) {
        LivingHabits habits = LivingHabits.of(animal);
        return Animal.createMobAttributes()
                .add(Attributes.MAX_HEALTH, animal.health)
                .add(Attributes.MOVEMENT_SPEED, animal.speed)
                .add(Attributes.ATTACK_DAMAGE, Math.max(1.0D, animal.damage))
                .add(Attributes.FOLLOW_RANGE, habits.prey != null ? 32.0D : 16.0D)
                .add(Attributes.ARMOR, habits.hide)
                .add(Attributes.STEP_HEIGHT, habits.stepHeight)
                .add(Attributes.WATER_MOVEMENT_EFFICIENCY, habits.swims > 0.0D ? 1.0D : 0.0D)
                .add(Attributes.ATTACK_KNOCKBACK, habits.knockback)
                .add(Attributes.KNOCKBACK_RESISTANCE, habits.steadiness)
                .add(Attributes.OXYGEN_BONUS, habits.airless ? 71.0D : habits.dive != null ? 23.0D : habits.skims > 0.0D ? 119.0D : 0.0D) // 15 seconds become 18 minutes, or half an hour
                .add(Attributes.SCALE, 1.0D);
    }

    /** Natural spawn rule: solid ground and daylight (works on sand, grass, podzol, mud...). */
    public static boolean checkSpawnRules(EntityType<? extends Animal> type, LevelAccessor level, MobSpawnType reason,
                                          BlockPos pos, RandomSource random) {
        BlockPos below = pos.below();
        GeneAnimal animal = GeneAnimal.byId(BuiltInRegistries.ENTITY_TYPE.getKey(type).getPath());
        if ((animal == GeneAnimal.ELECTRIC_EEL || animal == GeneAnimal.ZEBRAFISH) && level.getBiome(pos).value().getBaseTemperature() < 0.4F) return false; // no frozen rivers
        if (animal == GeneAnimal.CAVEFISH && animal.raceFor(level.getBiome(pos)) == DinoVariant.FOREST_130001) return level.getFluidState(pos).is(net.minecraft.tags.FluidTags.WATER) && !level.canSeeSky(pos) && level.getBrightness(net.minecraft.world.level.LightLayer.SKY, pos) == 0; // lakes under the ground
        if (animal != null && animal.aquatic()) return level.getFluidState(pos).is(net.minecraft.tags.FluidTags.WATER) && level.getFluidState(pos.above()).is(net.minecraft.tags.FluidTags.WATER) && pos.getY() > level.getSeaLevel() - 45;
        if (animal != null && LivingHabits.of(animal).swims > 0.0D && !waterNear(level, pos)) return false;
        if (animal == GeneAnimal.BASILISK && level.getBiome(pos).value().getBaseTemperature() < 0.4F) return false; // not on a frozen river
        return level.getBlockState(below).isValidSpawn(level, below, type) && level.getRawBrightness(pos, 0) > 8;
    }

    private static boolean waterNear(LevelAccessor level, BlockPos pos, int range) {
        for (BlockPos p : BlockPos.betweenClosed(pos.offset(-range, -1, -range), pos.offset(range, 0, range))) if (level.getFluidState(p).is(net.minecraft.tags.FluidTags.WATER)) return true;
        return false;
    }

    private static boolean waterNear(LevelAccessor level, BlockPos pos) {
        for (int dx = -6; dx <= 6; dx += 2)
            for (int dz = -6; dz <= 6; dz += 2)
                for (int dy = -2; dy <= 0; dy++) if (level.getFluidState(pos.offset(dx, dy, dz)).is(net.minecraft.tags.FluidTags.WATER)) return true;
        return false;
    }

    /** The animal this entity is, read from its entity type (safe inside Mob's constructor). */
    public GeneAnimal kind() {
        if (kind == null) {
            GeneAnimal a = GeneAnimal.byId(BuiltInRegistries.ENTITY_TYPE.getKey(this.getType()).getPath());
            kind = a != null ? a : GeneAnimal.OSTRICH;
        }
        return kind;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(DATA_MALE, true);
        builder.define(DATA_VARIANT, 0);
        builder.define(DATA_ACTION, DinoAnimations.ACT_NONE);
        builder.define(DATA_ASLEEP, false);
        builder.define(DATA_MOOD, 0);
        builder.define(DATA_POUCH, false);
        builder.define(DATA_FLIGHT, BaseDinoEntity.FLIGHT_NONE);
    }

    private TagKey<Item> food() {
        return TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, kind().foodTag));
    }

    @Override
    protected void registerGoals() {
        GeneAnimal a = kind();
        List<Goal> goals = new ArrayList<>();
        // 2.0.67: the two smallest animals move at a pace their short legs can follow (the feet slid before)
        double pace = a == GeneAnimal.GECKO ? 0.37D : a == GeneAnimal.OWL ? 0.55D : LivingHabits.of(a).pace;
        LivingHabits habits = LivingHabits.of(a);
        double flee = a == GeneAnimal.GECKO ? 0.85D : a == GeneAnimal.OWL ? 1.1D : habits.flee;
        if (a.aquatic()) {
            getNavigation().setCanFloat(true);
            setPathfindingMalus(net.minecraft.world.level.pathfinder.PathType.WATER, 0.0F);
            setPathfindingMalus(net.minecraft.world.level.pathfinder.PathType.WATER_BORDER, 0.0F);
            this.goalSelector.addGoal(0, habits.dive.drifts ? new com.ingen.ingengenes.entity.ai.living.LivingDriftGoal(this, habits.dive) : habits.dive.leaf ? new com.ingen.ingengenes.entity.ai.living.LivingLeafSlugGoal(this, habits.dive) : habits.dive.clubs ? new com.ingen.ingengenes.entity.ai.living.LivingClubGoal(this, habits.dive) : habits.dive.seabed ? new com.ingen.ingengenes.entity.ai.living.LivingSeabedGoal(this, habits.dive) : new com.ingen.ingengenes.entity.ai.living.LivingFinGoal(this, habits.dive));
            if (habits.dive.seabed) this.goalSelector.addGoal(1, new com.ingen.ingengenes.entity.ai.living.LivingBeachedGoal(this, 1.0D));
            return;
        }
        if (habits.swims > 0.0D) {
            getNavigation().setCanFloat(true); // it floats by itself (float())
            setPathfindingMalus(net.minecraft.world.level.pathfinder.PathType.WATER, 0.0F);
            setPathfindingMalus(net.minecraft.world.level.pathfinder.PathType.WATER_BORDER, 0.0F);
        } else goals.add(new FloatGoal(this));
        if (habits.dive != null) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingDiveGoal(this, habits.dive));
        if (habits.hangs) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingLeafGoal(this, habits));
        if (habits.broods) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingBroodGoal(this, habits));
        if (habits.flight != null) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingFlyGoal(this, habits.flight));
        if (habits.glides > 0.0D) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingGlideGoal(this, habits));
        if (habits.hides) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingHideGoal(this, flee));
        if (habits.climbs) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingTrunkGoal(this, pace));
        if (habits.skims > 0.0D) goals.add(goals.size() - (habits.climbs ? 1 : 0), new com.ingen.ingengenes.entity.ai.living.LivingSkimGoal(this, habits));
        if (habits.burrows) goals.add(new LivingBurrowGoal(this, habits));
        if (habits.tunnels) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingTunnelGoal(this, pace));
        if (habits.rollsUp) {
            goals.add(new com.ingen.ingengenes.entity.ai.living.LivingCurlGoal(this));
        } else if (a.skittish || a.damage <= 0) {
            goals.add(new PanicGoal(this, flee));
        } else {
            if (habits.rams) goals.add(new LivingChargeGoal(this, habits.charge));
            if (habits.spits > 0.0D) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingSpitGoal(this, habits));
            if (habits.sprays > 0.0D) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingSprayGoal(this, habits));
            if (habits.quills > 0.0D) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingQuillGoal(this, habits));
            goals.add(new LivingStrikeGoal(this, habits.charge, habits.hitTicks));
            if (habits.timid) goals.add(new PanicGoal(this, flee) {
                @Override
                protected boolean shouldPanic() {
                    return getTarget() == null && super.shouldPanic();
                }

                @Override
                protected boolean findRandomPosition() {
                    BlockPos water = habits.swims > 0.0D && !isInWater() ? com.ingen.ingengenes.entity.ai.living.LivingSwimGoal.water(GeneAnimalEntity.this, 18, true) : null;
                    if (water == null) return super.findRandomPosition();
                    posX = water.getX() + 0.5D;
                    posY = water.getY();
                    posZ = water.getZ() + 0.5D;
                    return true;
                }
            });
        }
        if (Math.max(habits.warnRange, habits.warnRangeYoung) > 0.0D) goals.add(new LivingWarnGoal(this, habits));
        goals.add(new BreedGoal(this, pace));
        if (habits.tongue > 0.0D) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingTongueGoal(this, habits));
        double follow = habits.hops > 0.0D ? habits.hops : 1.1D * pace;
        if (habits.pecks) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingCollectGoal(this, pace)); // rather what lies there than what a hand holds
        if (habits.gleans) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingGleanGoal(this, pace));
        goals.add(new TemptGoal(this, follow, Ingredient.of(food()), false));
        if (habits.collects) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingCollectGoal(this, pace));
        if (habits.prey != null) goals.add(new LivingHuntGoal(this, habits));
        if (habits.swallows != null) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingSwallowGoal(this, habits));
        if (habits.squeezes != null) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingSqueezeGoal(this, habits));
        if (habits.raidsHives) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingRaidGoal(this));
        if (habits.fishes > 0.0D) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingFishGoal(this, habits, pace));
        if (habits.rubs) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingRubGoal(this, pace));
        if (habits.gnaws > 0.0D) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingGnawGoal(this, pace));
        goals.add(habits.trails ? new com.ingen.ingengenes.entity.ai.living.LivingTrailGoal(this, follow) : new FollowParentGoal(this, follow));
        if (habits.pairs) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingPairGoal(this, pace));
        if (habits.colony) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingColonyGoal(this, pace));
        if (habits.sleeps) goals.add(new LivingSleepGoal(this));
        if (habits.pebbles) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingPebbleGoal(this, pace));
        if (habits.slides > 0.0D) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingSlideGoal(this, habits.slides));
        if (habits.fightsMirror) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingMirrorGoal(this, pace));
        if (habits.courts) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingCourtGoal(this, pace));
        if (habits.spar != LivingHabits.Spar.NONE) goals.add(new LivingSparGoal(this, habits));
        if (!habits.pastimes.isEmpty()) goals.add(new LivingPastimeGoal(this, habits));
        if (habits.swims > 0.0D) goals.add(new com.ingen.ingengenes.entity.ai.living.LivingSwimGoal(this, pace));
        if (habits.hops > 0.0D) goals.add(new net.minecraft.world.entity.ai.goal.RandomStrollGoal(this, habits.hops, 500));
        goals.add(habits.flight == null ? new WaterAvoidingRandomStrollGoal(this, pace) : new WaterAvoidingRandomStrollGoal(this, pace) {
            @Override
            public boolean canUse() {
                return !perched() && super.canUse(); // does not walk off its branch
            }
        });
        goals.add(new LookAtPlayerGoal(this, Player.class, 6.0F));
        goals.add(new RandomLookAroundGoal(this));
        for (int i = 0; i < goals.size(); i++) {
            this.goalSelector.addGoal(i, goals.get(i));
        }
        if (habits.mobs != null) {
            this.targetSelector.addGoal(1, new net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal<>(this, net.minecraft.world.entity.LivingEntity.class, 10, true, false, habits.mobs));
        }
        if (!a.skittish && a.damage > 0 && !habits.burrows) {
            HurtByTargetGoal revenge = !habits.timid ? new HurtByTargetGoal(this) : new HurtByTargetGoal(this) {
                @Override
                public boolean canUse() {
                    return super.canUse() && getLastHurtByMob() != null && distanceTo(getLastHurtByMob()) < getBbWidth() * 0.5F + 2.6F;
                }

                @Override
                public boolean canContinueToUse() {
                    return getTarget() != null && super.canContinueToUse(); // the vanilla goal would name the target again after the one kick
                }
            };
            this.targetSelector.addGoal(1, habits.herdDefends ? revenge.setAlertOthers() : revenge);
        }
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, MobSpawnType spawnType,
                                        @Nullable SpawnGroupData spawnData) {
        DinoVariant race = kind().raceFor(level.getBiome(this.blockPosition()));
        if (kind() == GeneAnimal.DART_FROG || kind() == GeneAnimal.GLASS_FROG) race = regionOf(this.blockPosition()) % 3 == 0 ? DinoVariant.DESERT_130002 : DinoVariant.FOREST_130001;
        setLook(level.getRandom().nextBoolean(), race);
        wild = kind().aquatic() && (spawnType == MobSpawnType.NATURAL || spawnType == MobSpawnType.CHUNK_GENERATION);
        return super.finalizeSpawn(level, difficulty, spawnType, spawnData);
    }

    /** The stretch of forest it lives in, 96 blocks wide: each has frogs of one colour. */
    private static int regionOf(BlockPos at) {
        long h = Math.floorDiv(at.getX(), 96) * 341873128712L + Math.floorDiv(at.getZ(), 96) * 132897987541L + 7L;
        return (int) ((h ^ h >>> 29) * 0x9E3779B97F4A7C15L >>> 40);
    }

    private void setLook(boolean male, DinoVariant variant) {
        this.entityData.set(DATA_MALE, male);
        this.entityData.set(DATA_VARIANT, variant.ordinal());
        applyDimorphism();
    }

    /** Size difference between the sexes (male ostriches and tortoises are bigger, female owls are). */
    private void applyDimorphism() {
        AttributeInstance scale = this.getAttribute(Attributes.SCALE);
        if (scale == null) return;
        double bonus = kind().maleBigger;
        double value = (1.0D + (isMale() ? Math.max(0.0D, bonus) : Math.max(0.0D, -bonus))) * kind().raceScale(getVariant()) * (queen ? 1.35D : 1.0D) - 1.0D;
        scale.removeModifier(SEX_SCALE_ID);
        if (value != 0.0D) {
            scale.addPermanentModifier(new AttributeModifier(SEX_SCALE_ID, value, AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
        }
    }

    public boolean isMale() {
        return this.entityData.get(DATA_MALE);
    }

    public DinoVariant getVariant() {
        DinoVariant[] values = DinoVariant.values();
        return kind().realRace(values[Math.max(0, Math.min(values.length - 1, this.entityData.get(DATA_VARIANT)))]);
    }

    @Override
    public ResourceLocation getActiveTexture() {
        ResourceLocation skin = getVariant().resolveTexture(speciesId(), isMale());
        return isBaby() && (kind() == GeneAnimal.DUCK || kind() == GeneAnimal.PENGUIN || kind() == GeneAnimal.SHARK || kind() == GeneAnimal.ELECTRIC_EEL || kind() == GeneAnimal.ZEBRAFISH || kind() == GeneAnimal.CAVEFISH) ? skin.withPath(p -> p.substring(0, p.lastIndexOf('/')) + "/baby" + p.substring(p.lastIndexOf('/'))) : skin; // yellow down
    }

    @Override
    public boolean isFood(ItemStack stack) {
        return stack.is(food());
    }

    @Nullable
    @Override
    public AgeableMob getBreedOffspring(ServerLevel level, AgeableMob partner) {
        Entity child = this.getType().create(level);
        if (child instanceof GeneAnimalEntity baby) {
            DinoVariant race = level.getRandom().nextBoolean() || !(partner instanceof GeneAnimalEntity other)
                    ? this.getVariant() : other.getVariant();
            baby.setLook(level.getRandom().nextBoolean(), race);
            baby.toxic = false;
            if (LivingHabits.of(kind()).pairs && partner instanceof GeneAnimalEntity p && mate == null && p.mate == null) joinWith(p);
            return baby;
        }
        return null;
    }

    @Override
    public boolean canMate(Animal other) {
        if (polyp() || other instanceof GeneAnimalEntity o && o.polyp()) return false;
        return super.canMate(other) && other instanceof GeneAnimalEntity g && (g.isMale() != this.isMale() || kind() == GeneAnimal.SEA_SLUG) && (mate() == null || mate() == g) && (g.mate() == null || g.mate() == this);
    }

    // ------------------------------------------------------------------ 2.0.77: a mate for life (LivingHabits.pairs, LivingPairGoal)
    @Nullable
    public java.util.UUID mate;
    /** Its mate is dead; it takes no other until somebody feeds it. */
    public boolean widowed;
    @Nullable
    public com.ingen.ingengenes.entity.ai.living.LivingPairGoal.Nest nest;
    @Nullable
    public net.minecraft.world.phys.Vec3 mournAt;
    public int mournTicks;
    private int upsetUntil;

    /** The living mate, when it is anywhere near. */
    @Nullable
    public GeneAnimalEntity mate() {
        return mate != null && level() instanceof ServerLevel s && s.getEntity(mate) instanceof GeneAnimalEntity g && g.isAlive() ? g : null;
    }

    public void joinWith(GeneAnimalEntity other) {
        mate = other.getUUID();
        other.mate = getUUID();
        widowed = other.widowed = false;
    }

    /** Hurt or frightened not long ago: its mate comes and combs its fur. */
    public boolean needsComfort() {
        return tickCount < upsetUntil;
    }

    public void comforted() {
        upsetUntil = 0;
    }

    /** Runs from another of its kind that has just nipped it. */
    public void drivenOff(GeneAnimalEntity by) {
        if (nest != null) nest.over = true;
        frighten(40);
        net.minecraft.world.phys.Vec3 away = net.minecraft.world.entity.ai.util.DefaultRandomPos.getPosAway(this, 10, 4, by.position());
        if (away != null) getNavigation().moveTo(away.x, away.y, away.z, LivingHabits.of(kind()).flee);
    }

    /** Lying against its mate it is not pushed away. */
    @Override
    public void push(Entity other) {
        if (other instanceof GeneAnimalEntity g && (nest != null && g.nest == nest || gang != null && g.gang == gang || kind() == GeneAnimal.SEA_SLUG && g.kind() == GeneAnimal.SEA_SLUG)) return;
        super.push(other);
    }

    // ------------------------------------------------------------------ 2.0.77: a colony with one queen (LivingHabits.colony, LivingColonyGoal)
    @Nullable
    public com.ingen.ingengenes.entity.ai.living.LivingColonyGoal.Gang gang;
    /** The only female of the colony that has young; she is larger than the others. */
    public boolean queen;

    public void crown(boolean on) {
        queen = on;
        applyDimorphism();
        if (on && level() instanceof ServerLevel s && tickCount > 100) s.sendParticles(net.minecraft.core.particles.ParticleTypes.HAPPY_VILLAGER, getX(), getY() + 0.3D, getZ(), 6, 0.15D, 0.1D, 0.15D, 0.0D);
    }

    /** A colony without a queen gets one; of two queens the younger one steps down. */
    private void succession() {
        if (isMale() || isBaby()) return;
        GeneAnimalEntity other = queenNearby();
        if (!queen && other == null) crown(true);
        else if (queen && other != null && other.getId() < getId()) {
            crown(false);
            drivenOff(other);
        }
    }

    /** Another one of its colony that is the queen. */
    @Nullable
    public GeneAnimalEntity queenNearby() {
        for (GeneAnimalEntity o : level().getEntitiesOfClass(GeneAnimalEntity.class, getBoundingBox().inflate(24.0D, 8.0D, 24.0D), o -> o != this && o.kind() == kind() && o.getVariant() == getVariant() && o.queen && o.isAlive())) return o;
        return null;
    }

    /** The workers have no young as long as the queen lives. */
    @Override
    public boolean canFallInLove() {
        return super.canFallInLove() && !(LivingHabits.of(kind()).colony && !isMale() && !queen && !level().isClientSide && queenNearby() != null);
    }

    // ------------------------------------------------------------------ 2.0.77: a clutch and its mother (LivingHabits.broods, LivingBroodGoal)
    /** The young in her eggs, and when they hatch (game time). */
    @Nullable
    public net.minecraft.nbt.ListTag clutch;
    public long hatchAt;

    private void layClutch(ServerLevel level, Animal partner) {
        net.minecraft.nbt.ListTag eggs = new net.minecraft.nbt.ListTag();
        for (int i = 3 + random.nextInt(3); i > 0; i--) if (getBreedOffspring(level, partner) instanceof GeneAnimalEntity baby) {
            baby.setBaby(true);
            CompoundTag egg = new CompoundTag();
            egg.putBoolean("Male", baby.isMale());
            egg.putInt("Variant", baby.entityData.get(DATA_VARIANT));
            eggs.add(egg);
            baby.discard();
        }
        finalizeSpawnChildFromBreeding(level, partner, null);
        GeneAnimalEntity mother = isMale() != LivingHabits.of(kind()).hangs && partner instanceof GeneAnimalEntity g ? g : this; // a glass frog leaves them to the father
        mother.clutch = eggs;
        mother.hatchAt = level.getGameTime() + com.ingen.ingengenes.entity.ai.living.LivingBroodGoal.WARMS;
        mother.playSound(net.minecraft.sounds.SoundEvents.SNIFFER_EGG_PLOP, 0.8F, 1.3F);
    }

    /** The young come out of the coils, all of them at once. */
    public void hatch(ServerLevel level) {
        if (clutch == null) return;
        for (net.minecraft.nbt.Tag t : clutch) if (t instanceof CompoundTag egg && getType().create(level) instanceof GeneAnimalEntity baby) {
            baby.setLook(egg.getBoolean("Male"), DinoVariant.values()[net.minecraft.util.Mth.clamp(egg.getInt("Variant"), 0, DinoVariant.values().length - 1)]);
            baby.setBaby(true);
            double a = random.nextDouble() * Math.PI * 2.0D;
            baby.moveTo(getX() + Math.cos(a) * 0.35D, getY() + (LivingHabits.of(kind()).hangs ? -0.12D : 0.1D), getZ() + Math.sin(a) * 0.35D, random.nextFloat() * 360.0F, 0.0F);
            level.addFreshEntityWithPassengers(baby);
        }
        clutch = null;
        if (LivingHabits.of(kind()).hangs) {
            this.entityData.set(DATA_POUCH, false);
            level.sendParticles(net.minecraft.core.particles.ParticleTypes.SPLASH, getX(), getY(), getZ(), 12, 0.12D, 0.03D, 0.12D, 0.0D);
            playSound(net.minecraft.sounds.SoundEvents.FROGSPAWN_HATCH, 0.8F, 1.2F);
            return;
        }
        level.sendParticles(new net.minecraft.core.particles.ItemParticleOption(net.minecraft.core.particles.ParticleTypes.ITEM, new ItemStack(net.minecraft.world.item.Items.EGG)), getX(), getY() + 0.25D, getZ(), 16, 0.2D, 0.08D, 0.2D, 0.03D);
        playSound(net.minecraft.sounds.SoundEvents.TURTLE_EGG_HATCH, 1.0F, 0.9F);
    }

    /** A large meal still lies in its belly (LivingHabits.squeezes). */
    public boolean gorged() {
        return LivingHabits.of(kind()).squeezes != null && this.entityData.get(DATA_MOOD) == 1;
    }

    /** The body of a large snake is many times longer than its box. */
    @Override
    public net.minecraft.world.phys.AABB getBoundingBoxForCulling() {
        return LivingHabits.of(kind()).squeezes != null ? getBoundingBox().inflate(2.6D * getScale() * (isBaby() ? 0.3D : 1.0D)) : super.getBoundingBoxForCulling();
    }

    /** A queen has many at once. */
    @Override
    public void spawnChildFromBreeding(ServerLevel level, Animal partner) {
        if (LivingHabits.of(kind()).broods || LivingHabits.of(kind()).hangs) {
            layClutch(level, partner);
            return;
        }
        super.spawnChildFromBreeding(level, partner);
        if (!LivingHabits.of(kind()).colony && kind() != GeneAnimal.ZEBRAFISH && kind() != GeneAnimal.CAVEFISH && kind() != GeneAnimal.SEA_SLUG && kind() != GeneAnimal.CRYSTAL_JELLY && kind() != GeneAnimal.IMMORTAL_JELLY) return;
        for (int i = 2 + random.nextInt(3); i > 0; i--) if (getBreedOffspring(level, partner) instanceof GeneAnimalEntity baby) {
            baby.setBaby(true);
            baby.moveTo(getX() + (random.nextDouble() - 0.5D) * 0.3D, getY(), getZ() + (random.nextDouble() - 0.5D) * 0.3D, random.nextFloat() * 360.0F, 0.0F);
            level.addFreshEntityWithPassengers(baby);
        }
    }

    /** The second kind has a name of its own: it is anything but naked. */
    @Override
    protected net.minecraft.network.chat.Component getTypeName() {
        if (kind() == GeneAnimal.IMMORTAL_JELLY) return net.minecraft.network.chat.Component.translatable(getVariant() == DinoVariant.DESERT_130002 ? "entity.ingen_genes.immortal_jelly.rubra" : "entity.ingen_genes.immortal_jelly");
        if (kind() == GeneAnimal.CRYSTAL_JELLY) return net.minecraft.network.chat.Component.translatable(getVariant() == DinoVariant.DESERT_130002 ? "entity.ingen_genes.crystal_jelly.belt" : "entity.ingen_genes.crystal_jelly");
        if (kind() == GeneAnimal.SEA_SLUG) return net.minecraft.network.chat.Component.translatable(getVariant() == DinoVariant.DESERT_130002 ? "entity.ingen_genes.sea_slug.lettuce" : "entity.ingen_genes.sea_slug");
        if (kind() == GeneAnimal.MANTIS_SHRIMP) return net.minecraft.network.chat.Component.translatable(getVariant() == DinoVariant.DESERT_130002 ? "entity.ingen_genes.mantis_shrimp.smithii" : "entity.ingen_genes.mantis_shrimp");
        if (kind() == GeneAnimal.CAVEFISH) return net.minecraft.network.chat.Component.translatable(getVariant() == DinoVariant.DESERT_130002 ? "entity.ingen_genes.cavefish.river" : "entity.ingen_genes.cavefish");
        if (kind() == GeneAnimal.ZEBRAFISH) return net.minecraft.network.chat.Component.translatable(getVariant() == DinoVariant.DESERT_130002 ? "entity.ingen_genes.zebrafish.kyathit" : "entity.ingen_genes.zebrafish");
        if (kind() == GeneAnimal.ELECTRIC_EEL) return net.minecraft.network.chat.Component.translatable(getVariant() == DinoVariant.DESERT_130002 ? "entity.ingen_genes.electric_eel.volta" : "entity.ingen_genes.electric_eel");
        if (kind() == GeneAnimal.SHARK) return net.minecraft.network.chat.Component.translatable(getVariant() == DinoVariant.DESERT_130002 ? "entity.ingen_genes.shark.tiger" : "entity.ingen_genes.shark.white");
        return kind() == GeneAnimal.NAKED_MOLE_RAT && getVariant() == DinoVariant.DESERT_130002 ? net.minecraft.network.chat.Component.translatable("entity.ingen_genes.naked_mole_rat.damaraland") : super.getTypeName();
    }

    /** What an animal without air and without pain does not mind (LivingHabits.airless, ExtraGene.NO_AIR). */
    public static boolean unfelt(net.minecraft.world.damagesource.DamageSource s) {
        return s.is(net.minecraft.world.damagesource.DamageTypes.IN_WALL) || s.is(net.minecraft.world.damagesource.DamageTypes.CACTUS) || s.is(net.minecraft.world.damagesource.DamageTypes.SWEET_BERRY_BUSH) || s.is(net.minecraft.world.damagesource.DamageTypes.THORNS)
                || s.is(net.minecraft.world.damagesource.DamageTypes.STING) || s.is(net.minecraft.world.damagesource.DamageTypes.CAMPFIRE);
    }

    // ------------------------------------------------------------------ 2.0.74: habits
    @Override
    public int dinoAction() {
        return this.entityData.get(DATA_ACTION);
    }

    public void setDinoAction(int action) {
        this.entityData.set(DATA_ACTION, action);
    }

    @Override
    public boolean isDinoSleeping() {
        return this.entityData.get(DATA_ASLEEP);
    }

    public void setDinoSleeping(boolean asleep) {
        this.entityData.set(DATA_ASLEEP, asleep);
    }

    private int songAt = -1, sungAt = -1000;

    /** Now and then a song, the males far more often; one of its kind that hears it answers. */
    private void sing() {
        if (songAt < 0) songAt = tickCount + (isMale() ? 200 : 900) + random.nextInt(isMale() ? 700 : 2400);
        if (tickCount < songAt) return;
        songAt = -1;
        if (LivingHabits.of(kind()).croaks) {
            if (!isMale() || isBaby() || isDinoSleeping() || hurtTime > 0 || isInWater() || dinoAction() != DinoAnimations.ACT_NONE && dinoAction() != DinoAnimations.ACT_HANG || level().isDay() == LivingHabits.of(kind()).nocturnal) return;
        } else if (isBaby() || isDinoSleeping() || isDinoFlying() || hurtTime > 0 || !level().isDay() && !(LivingHabits.of(kind()).singsByLamp && level().getBrightness(net.minecraft.world.level.LightLayer.BLOCK, blockPosition()) >= 9) || level().isRaining()) return;
        sungAt = tickCount;
        callOut();
        for (GeneAnimalEntity o : level().getEntitiesOfClass(GeneAnimalEntity.class, getBoundingBox().inflate(32.0D, 16.0D, 32.0D), o -> o != this && o.kind() == kind() && o.tickCount - o.sungAt > 300))
            if (random.nextInt(3) != 0) o.songAt = o.tickCount + 40 + random.nextInt(50);
    }

    /** The voice of a pigeon, without the clip. */
    public void coo() {
        this.playSound(com.ingen.ingengenes.registry.ModSounds.PIGEON.get(), 0.6F, (isBaby() ? 1.4F : 1.0F) * (0.94F + this.random.nextFloat() * 0.12F));
    }

    /** Its loud call, with the clip. */
    public void callOut() {
        triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
        if (kind() == GeneAnimal.GIRAFFE) this.playSound(net.minecraft.sounds.SoundEvents.HORSE_BREATHE, 1.0F, 0.7F);
        if (kind() == GeneAnimal.CHEETAH) this.playSound(net.minecraft.sounds.SoundEvents.CAT_STRAY_AMBIENT, 0.8F, isBaby() ? 2.0F : 1.7F); // chirps like a bird
        if (kind() == GeneAnimal.SPITTING_COBRA) this.playSound(net.minecraft.sounds.SoundEvents.CAT_HISS, 0.8F, isBaby() ? 1.3F : 0.7F);
        if (kind() == GeneAnimal.RATTLESNAKE) rattle();
        if (kind() == GeneAnimal.KANGAROO) this.playSound(net.minecraft.sounds.SoundEvents.GENERIC_BIG_FALL, 0.9F, isBaby() ? 1.0F : 0.6F); // no voice: the feet strike the ground
        if (kind() == GeneAnimal.PANGOLIN) hiss();
        if (kind() == GeneAnimal.CHAMELEON) this.playSound(net.minecraft.sounds.SoundEvents.CAT_HISS, 0.25F, isBaby() ? 2.0F : 1.7F);
        if (kind() == GeneAnimal.HONEY_BADGER) this.playSound(net.minecraft.sounds.SoundEvents.POLAR_BEAR_WARNING, 0.8F, isBaby() ? 2.0F : 1.7F);
        if (kind() == GeneAnimal.BROWN_BEAR) this.playSound(net.minecraft.sounds.SoundEvents.POLAR_BEAR_WARNING, 1.2F, isBaby() ? 1.4F : 0.75F);
        if (kind() == GeneAnimal.BEAVER) slapAt = tickCount + 8; // no voice: the tail comes down
        if (kind() == GeneAnimal.SKUNK) { // stamps with the fore feet and hisses
            this.playSound(net.minecraft.sounds.SoundEvents.CAT_HISS, 0.5F, isBaby() ? 2.0F : 1.5F);
            this.playSound(net.minecraft.sounds.SoundEvents.GRASS_STEP, 1.0F, 0.6F);
        }
        if (kind() == GeneAnimal.GOLDEN_EAGLE) this.playSound(com.ingen.ingengenes.registry.ModSounds.EAGLE.get(), 1.0F, (isBaby() ? 1.35F : 1.0F) * (0.96F + this.random.nextFloat() * 0.08F));
        if (kind() == GeneAnimal.CROW) this.playSound(com.ingen.ingengenes.registry.ModSounds.CROW.get(), 0.9F, (isBaby() ? 1.3F : 1.0F) * (0.94F + this.random.nextFloat() * 0.12F));
        if (kind() == GeneAnimal.BLACK_VULTURE) this.playSound(com.ingen.ingengenes.registry.ModSounds.VULTURE.get(), 0.8F, (isBaby() ? 1.3F : 1.0F) * (0.94F + this.random.nextFloat() * 0.12F)); // no voice: it hisses
        if (kind() == GeneAnimal.PIGEON) coo();
        if (kind() == GeneAnimal.ROBIN) this.playSound(com.ingen.ingengenes.registry.ModSounds.ROBIN.get(), 0.8F, (isBaby() ? 1.3F : 1.0F) * (0.96F + this.random.nextFloat() * 0.08F));
        if (kind() == GeneAnimal.HUMMINGBIRD) this.playSound(com.ingen.ingengenes.registry.ModSounds.HUMMINGBIRD.get(), 0.6F, (isBaby() ? 1.2F : 1.0F) * (0.94F + this.random.nextFloat() * 0.12F));
        if (kind() == GeneAnimal.DUCK) { // the wild muscovy has hardly any voice, the drake of the mallard only a low one
            if (getVariant() == DinoVariant.DESERT_130002 && !isBaby()) this.playSound(net.minecraft.sounds.SoundEvents.CAT_HISS, 0.25F, 0.8F);
            else this.playSound(com.ingen.ingengenes.registry.ModSounds.DUCK.get(), isBaby() ? 0.35F : isMale() ? 0.45F : 0.9F, (isBaby() ? 1.9F : isMale() ? 0.82F : 1.0F) * (0.95F + this.random.nextFloat() * 0.1F));
        }
        if (kind() == GeneAnimal.PLATYPUS) this.playSound(net.minecraft.sounds.SoundEvents.FOX_AGGRO, 0.35F, isBaby() ? 1.7F : 0.75F); // a low growl
        if (kind() == GeneAnimal.PENGUIN) this.playSound(com.ingen.ingengenes.registry.ModSounds.PENGUIN.get(), 0.7F, (isBaby() ? 1.8F : getVariant() == DinoVariant.ARCTIC_130003 ? 1.15F : 0.95F) * (0.94F + this.random.nextFloat() * 0.12F)); // brays
        if (kind() == GeneAnimal.CARDINAL) this.playSound(com.ingen.ingengenes.registry.ModSounds.CARDINAL.get(), 1.0F, (isBaby() ? 1.3F : getVariant() == DinoVariant.DESERT_130002 ? 0.9F : 1.0F) * (0.96F + this.random.nextFloat() * 0.08F));
        if (kind() == GeneAnimal.GLIDER) this.playSound(net.minecraft.sounds.SoundEvents.WOLF_AMBIENT, 0.6F, (isBaby() ? 2.0F : getVariant() == DinoVariant.DESERT_130002 ? 1.6F : 1.9F)); // barks like a tiny dog
        if (kind() == GeneAnimal.STAR_NOSED_MOLE) this.playSound(net.minecraft.sounds.SoundEvents.RABBIT_AMBIENT, 0.35F, isBaby() ? 2.0F : 1.7F); // a thin squeak
        if (kind() == GeneAnimal.PRAIRIE_VOLE) this.playSound(net.minecraft.sounds.SoundEvents.RABBIT_HURT, 0.25F, isBaby() ? 2.0F : 1.8F); // a short squeak
        if (kind() == GeneAnimal.NAKED_MOLE_RAT) this.playSound(net.minecraft.sounds.SoundEvents.CHICKEN_AMBIENT, 0.18F, isBaby() ? 2.0F : queen ? 1.7F : 1.9F); // chirps like a chick
        if (kind() == GeneAnimal.BASILISK) this.playSound(net.minecraft.sounds.SoundEvents.CAT_HISS, 0.18F, isBaby() ? 2.0F : 1.9F); // hardly a voice: a thin hiss
        if (kind() == GeneAnimal.DART_FROG) { // the blue one buzzes softly, the golden one trills
            boolean golden = getVariant() == DinoVariant.DESERT_130002;
            this.playSound((golden ? com.ingen.ingengenes.registry.ModSounds.FROG_TRILL : com.ingen.ingengenes.registry.ModSounds.FROG_BUZZ).get(), golden ? 0.7F : 0.45F, 0.95F + this.random.nextFloat() * 0.1F);
        }
        if (kind() == GeneAnimal.GLASS_FROG) this.playSound(com.ingen.ingengenes.registry.ModSounds.FROG_PEEP.get(), 0.6F, (getVariant() == DinoVariant.DESERT_130002 ? 0.92F : 1.0F) * (0.96F + this.random.nextFloat() * 0.08F)); // one high peep
        if (kind() == GeneAnimal.PYTHON) this.playSound(net.minecraft.sounds.SoundEvents.CAT_HISS, 0.9F, isBaby() ? 1.4F : 0.5F); // a long, deep hiss
        if (kind() == GeneAnimal.PORCUPINE) rattle(); // the hollow quills of the tail, or the teeth
        if (kind() == GeneAnimal.MEERKAT) this.playSound(net.minecraft.sounds.SoundEvents.FOX_AMBIENT, 0.9F, isBaby() ? 2.0F : 1.8F);
        if (kind() == GeneAnimal.RHINOCEROS) this.playSound(net.minecraft.sounds.SoundEvents.HOGLIN_ANGRY, 1.0F, isBaby() ? 1.5F : 0.7F);
        if (kind() == GeneAnimal.ELEPHANT) this.playSound(net.minecraft.sounds.SoundEvents.RAVAGER_ROAR, 1.2F, isBaby() ? 1.9F : 1.55F);
    }

    /** One second of its rattle (LivingWarnGoal calls it again as long as it lasts). */
    public void rattle() {
        this.playSound(com.ingen.ingengenes.registry.ModSounds.RATTLE.get(), 0.9F, (isBaby() ? 1.35F : 1.0F) * (0.97F + this.random.nextFloat() * 0.06F));
    }

    // ---- colours that change (LivingHabits.moods)
    /** The coats that lie over the calm one: bright (rival, partner), dark (hurt, beaten, cold), and the shade of what it sits on. */
    public static final String[] MOODS = {"show", "dark", "plain"};
    private final float[] mood = new float[MOODS.length];
    private final float[] moodBefore = new float[MOODS.length];
    private int shade = 0xFFFFFF;
    private int sulkUntil;
    private int still;

    /** Beaten by a rival: drab for a while. */
    public void sulk(int ticks) {
        sulkUntil = tickCount + ticks;
    }

    /** Immortal jelly: ticks left on the ground as ball and polyps, 0 = swims; and how long it has lived as a jelly since. */
    public int polypTicks, medusaTicks;
    /** How long it lies there, and at what age it does so without any harm (8 days). */
    public static final int POLYP = 2400, OLD = 192000;

    /** Ball or colony (known on both sides). */
    public boolean polyp() { return dinoAction() == DinoAnimations.ACT_REGRESS || dinoAction() == DinoAnimations.ACT_COLONY || dinoAction() == DinoAnimations.ACT_BUD; }

    /** Hurt to death in the water it does not die: it goes back to where it began. The colony itself can be destroyed. */
    private boolean startOver(net.minecraft.world.damagesource.DamageSource source) {
        if (level().isClientSide || LivingHabits.of(kind()).dive == null || !LivingHabits.of(kind()).dive.restarts || polypTicks > 0 || !isInWater() || source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) return false;
        setHealth(getMaxHealth());
        regress();
        return true;
    }

    public void regress() {
        polypTicks = POLYP;
        medusaTicks = 0;
        resetLove();
        invulnerableTime = 40;
    }

    /** The colony lets go of its buds: all of them are the same animal, of the same sex. */
    public void budOff(ServerLevel level) {
        polypTicks = 0;
        medusaTicks = 0;
        setAge(-24000);
        int near = level.getEntitiesOfClass(GeneAnimalEntity.class, getBoundingBox().inflate(16.0D), g -> g.kind() == kind()).size();
        for (int i = Math.min(2, 8 - near); i > 0; i--) if (getType().create(level) instanceof GeneAnimalEntity twin) {
            twin.setLook(isMale(), getVariant());
            twin.toxic = false;
            twin.wild = wild;
            twin.setAge(-24000);
            twin.moveTo(getX() + (random.nextDouble() - 0.5D) * 0.5D, getY() + 0.1D, getZ() + (random.nextDouble() - 0.5D) * 0.5D, random.nextFloat() * 360.0F, 0.0F);
            level.addFreshEntity(twin);
        }
        playSound(net.minecraft.sounds.SoundEvents.BUBBLE_COLUMN_BUBBLE_POP, 0.6F, 1.6F);
    }

    /** Client: how strongly its light shows (jellyfish). */
    private float shine, shineBefore;
    private boolean inUv;
    private int flashUntil;

    public float shine(float partialTick) {
        float beat = this.entityData.get(DATA_MOOD) == 2 ? 0.75F + 0.25F * net.minecraft.util.Mth.sin((tickCount + partialTick) * 0.7F) : 1.0F;
        return net.minecraft.util.Mth.lerp(partialTick, shineBefore, shine) * beat;
    }

    /** Aequorin flashes at a touch; green fluorescent protein needs ultraviolet light and shines as long as it has it. */
    private void mindGlow() {
        if (tickCount % 20 == 0) inUv = com.ingen.ingengenes.block.UvLampBlock.near(level(), blockPosition());
        if (tickCount % 4 == 0 && tickCount > flashUntil + 60 && (hurtTime > 0 || !level().getEntitiesOfClass(net.minecraft.world.entity.LivingEntity.class, getBoundingBox().inflate(0.15D), e -> e != this && !e.isSpectator() && !(e instanceof GeneAnimalEntity g && g.kind() == kind()) && e.getDeltaMovement().lengthSqr() > 1.0E-4D).isEmpty())) flashUntil = tickCount + 50;
        this.entityData.set(DATA_MOOD, tickCount < flashUntil ? 2 : inUv ? 1 : 0);
    }

    /** Leaf slug: the eastern emerald elysia keeps the green of its algae for months, its cousin of the reef for weeks. */
    public boolean longGreen() {
        return getVariant() != DinoVariant.DESERT_130002;
    }

    /** 0 = calm, otherwise 1 + index in MOODS. */
    private int feel() {
        int act = dinoAction();
        if (kind() == GeneAnimal.SEA_SLUG) return level().getGameTime() < fedUntil ? 0 : 2; // green only as long as it has the green of an alga in it
        if (kind() == GeneAnimal.OCTOPUS) { // every state has its colours, and asleep they run through all of them
            if (isDinoSleeping()) return tickCount / 50 % 5 == 0 ? 0 : new java.util.Random(getId() * 31L + tickCount / 50).nextInt(4);
            if (act == DinoAnimations.ACT_DISPLAY) return 1;
            if (isInLove() || act == DinoAnimations.ACT_EAT || getLastHurtByMob() != null && tickCount - getLastHurtByMobTimestamp() < 100) return 2;
            return act != DinoAnimations.ACT_DIVE && (still > 30 || act == DinoAnimations.ACT_STALK) ? 3 : 0;
        }
        if (isInLove() || act == DinoAnimations.ACT_SPAR || act == DinoAnimations.ACT_DISPLAY) return 1;
        if (tickCount < sulkUntil || getLastHurtByMob() != null && tickCount - getLastHurtByMobTimestamp() < 200) return 2;
        if (isDinoSleeping()) return 0;
        long t = level().getDayTime() % 24000L;
        if (act == DinoAnimations.ACT_BASK || t > 23000L || t < 1500L && level().canSeeSky(blockPosition())) return 2; // takes up the warmth of the morning
        return still > 120 ? 3 : 0;
    }

    @Override
    public void aiStep() {
        super.aiStep();
        LivingHabits habits = LivingHabits.of(kind());
        if (level().isClientSide && habits.hangs) {
            solidBefore = solid;
            solid = net.minecraft.util.Mth.approach(solid, isDinoSleeping() ? 0.42F : 1.0F, isDinoSleeping() ? 0.006F : 0.02F);
        }
        if (!level().isClientSide && habits.dive != null && habits.dive.mends && tickCount % 200 == 0 && isAlive()) heal(0.5F);
        if (!level().isClientSide) {
            if (stench != null) stench.tick();
            if (habits.dive != null && habits.dive.glows) mindGlow();
            if (habits.sings) sing();
            if (habits.skinPoison && tickCount % 10 == 0) mindPoison();
            if (habits.squeezes != null && tickCount % 20 == 0) this.entityData.set(DATA_MOOD, level().getGameTime() < fedUntil ? 1 : 0);
            if (habits.pouch && tickCount % 20 == 0) mindPouch();
            if (habits.hangs && tickCount % 20 == 0) mindSpawn();
            if (habits.colony && (tickCount + getId()) % 40 == 0) succession();
            if (spurred != null) spur();
            if (tickCount == slapAt || tickCount == slapAt + 7) slap();
            if (tickCount == barkAt) setDinoAction(DinoAnimations.ACT_EAT);
            if (tickCount == barkAt + 200) {
                if (dinoAction() == DinoAnimations.ACT_EAT) setDinoAction(DinoAnimations.ACT_NONE);
                heal(4.0F);
            }
            if (boltFrom != null && tickCount >= boltAt) {
                if (boltFrom.isAlive()) runFrom(boltFrom);
                if (!boltFrom.isAlive() || getNavigation().isInProgress() || tickCount > boltAt + 60) boltFrom = null; // there is not always a way out at the first try
            }
        }
        if (habits.swims > 0.0D) floatAbout(habits.swims);
        if ((habits.climbs || habits.glides > 0.0D && !isDinoFlying()) && !level().isClientSide && isNoGravity() && dinoAction() != DinoAnimations.ACT_CLING && dinoAction() != DinoAnimations.ACT_CLAMBER) setNoGravity(false);
        if (!habits.moods) return;
        if (!level().isClientSide) {
            if (kind() == GeneAnimal.SEA_SLUG && fedUntil == 0L) fedUntil = isBaby() ? 1L : level().getGameTime() + 24000L + random.nextInt(48000); // a young one has not found its alga yet
            still = getDeltaMovement().horizontalDistanceSqr() < 1.0E-5D && dinoAction() != DinoAnimations.ACT_CLAMBER ? still + 1 : 0;
            if (tickCount % 10 == 0) this.entityData.set(DATA_MOOD, feel());
            return;
        }
        int now = this.entityData.get(DATA_MOOD);
        for (int i = 0; i < mood.length; i++) {
            moodBefore[i] = mood[i];
            mood[i] = net.minecraft.util.Mth.approach(mood[i], now == i + 1 ? 1.0F : 0.0F, kind() == GeneAnimal.OCTOPUS ? 0.09F : now == 1 ? 0.05F : 0.02F);
        }
        if (now == 3 && tickCount % 10 == 0) {
            BlockPos on = dinoAction() == DinoAnimations.ACT_CLING ? BlockPos.containing(position().add(net.minecraft.world.phys.Vec3.directionFromRotation(0.0F, this.yBodyRot).scale(0.5D))) : getOnPos();
            int c = level().getBlockState(on).getMapColor(level(), on).col;
            if (c != 0) shade = net.minecraft.util.FastColor.ARGB32.lerp(0.18F, 0xFF000000 | c, 0xFFFFFFFF) & 0xFFFFFF;
        }
    }

    // ---- in the air (LivingHabits.flight)
    /** Where something frightening is (LivingFlyGoal takes it up at once), and the one of its flock that it follows. */
    @Nullable
    public net.minecraft.world.phys.Vec3 scare;
    @Nullable
    public GeneAnimalEntity joins;
    /** Where it lives, and flies back to (PigeonFlocks); null = anywhere. */
    @Nullable
    public BlockPos home;
    /** Fresh earth that somebody has just turned over, until when it is worth a look, and who did it (LivingGleanGoal). */
    @Nullable
    public BlockPos dug;
    public int dugUntil;
    @Nullable
    public Player digger;
    /** Has just barked at something, or heard it, until when (game time); ticks until it leaps after another of its family (LivingGlideGoal). */
    public long barkAgain;
    public int follow;
    /** Fed by a player not long ago: lets people come near until then (game time). */
    public long trustUntil;
    private final FlightAttitude attitude = new FlightAttitude();

    @Override
    public int flight() {
        return this.entityData.get(DATA_FLIGHT);
    }

    public void setFlight(int state) {
        if (flight() != state) this.entityData.set(DATA_FLIGHT, state);
    }

    @Override
    public boolean isDinoFlying() {
        return flight() != BaseDinoEntity.FLIGHT_NONE;
    }

    public FlightAttitude attitude() {
        return attitude;
    }

    /** On a tree, or on something else that stands out from its surroundings. */
    public boolean perched() {
        BlockPos on = getOnPos();
        net.minecraft.world.level.block.state.BlockState s = level().getBlockState(on);
        if (s.is(net.minecraft.tags.BlockTags.LEAVES) || s.is(net.minecraft.tags.BlockTags.LOGS) || s.is(net.minecraft.tags.BlockTags.FENCES) || s.is(net.minecraft.tags.BlockTags.WALLS)) return true;
        int open = 0;
        for (net.minecraft.core.Direction d : net.minecraft.core.Direction.Plane.HORIZONTAL) if (level().getBlockState(on.relative(d)).getCollisionShape(level(), on.relative(d)).isEmpty() && level().getBlockState(on.relative(d).below()).getCollisionShape(level(), on.relative(d).below()).isEmpty()) open++;
        return open >= 2;
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide && (LivingHabits.of(kind()).flight != null || LivingHabits.of(kind()).glides > 0.0D)) attitude.tick(this, flight());
        if (level().isClientSide && LivingHabits.of(kind()).dive != null && LivingHabits.of(kind()).dive.drifts) {
            attitude.drift(this, dinoAction() == DinoAnimations.ACT_DIVE || dinoAction() == DinoAnimations.ACT_RUSH);
            shineBefore = shine;
            int now = this.entityData.get(DATA_MOOD);
            shine = net.minecraft.util.Mth.approach(shine, now == 0 ? 0.0F : 1.0F, now == 2 ? 0.25F : 0.05F);
        } else if (level().isClientSide && LivingHabits.of(kind()).dive != null) attitude.swim(this, dinoAction() == DinoAnimations.ACT_DIVE || dinoAction() == DinoAnimations.ACT_RUSH);
    }

    /** In flight only its own speed moves it, not the fall. */
    @Override
    public void travel(net.minecraft.world.phys.Vec3 input) {
        if ((isDinoFlying() || skimming || diving || kind().aquatic() && isInWater()) && this.isAlive() && this.isControlledByLocalInstance()) {
            this.move(net.minecraft.world.entity.MoverType.SELF, this.getDeltaMovement());
            this.calculateEntityAnimation(false);
            return;
        }
        super.travel(input);
    }

    // ---- 2.0.78: in the water and nowhere else (GeneAnimal.aquatic)
    /** Came with the world and was never fed: goes when nobody is near, as fish do, or the seas would fill up. */
    private boolean wild;
    private int dryTicks, inkAgain;

    @Override
    public boolean removeWhenFarAway(double distance) {
        return wild && kind().aquatic() && !hasCustomName() && clutch == null;
    }

    @Override
    public boolean isPushedByFluid() {
        return !kind().aquatic() && super.isPushedByFluid();
    }

    @Override
    public boolean checkSpawnObstruction(net.minecraft.world.level.LevelReader level) {
        return kind().aquatic() ? level.isUnobstructed(this) : super.checkSpawnObstruction(level);
    }

    @Override
    public float getWalkTargetValue(BlockPos pos, net.minecraft.world.level.LevelReader level) {
        return kind().aquatic() ? 0.0F : super.getWalkTargetValue(pos, level);
    }

    /** A fish in the water: every action of its own replaces the swimming clip (DinoAnimations). */
    public boolean swimsFree() {
        return kind().aquatic() && !LivingHabits.of(kind()).dive.seabed;
    }

    /** 2.0.78, mantis shrimps that fight for a burrow (LivingClubGoal): the other one, since when, whether this one struck first, whether it will give in. */
    @Nullable
    public GeneAnimalEntity opponent;
    public long rivalSince;
    public boolean firstBlow, yields;

    /** One of its kind has found this one (LivingFinGoal, a pack of eels). */
    @Nullable
    public net.minecraft.world.entity.LivingEntity packPrey;

    /** A cavefish out of the dark: no eyes, no sleep, no school. */
    public boolean blind() {
        return kind() == GeneAnimal.CAVEFISH && getVariant() == DinoVariant.FOREST_130001;
    }

    /** What the school flees from; null = nobody knows (LivingFinGoal). */
    @Nullable
    public net.minecraft.world.entity.Entity scaredBy;

    /** Out of the skin of a hurt danio comes a substance that all its kind can smell. */
    public void alarmSchool(@Nullable net.minecraft.world.entity.Entity from) {
        for (GeneAnimalEntity g : level().getEntitiesOfClass(GeneAnimalEntity.class, getBoundingBox().inflate(10.0D), g -> g.kind() == kind() && g.isInWater() && (g == this || !g.blind() && !blind()))) {
            g.scaredBy = from == null ? this : from;
            g.frighten(g == this ? 60 : 40 + random.nextInt(20));
        }
    }

    /** Discharges now? (client: arcs over its skin) */
    public boolean sparking() {
        return kind() == GeneAnimal.ELECTRIC_EEL && (dinoAction() == DinoAnimations.ACT_ZAP || dinoAction() == DinoAnimations.ACT_COIL || dinoAction() == DinoAnimations.ACT_LUNGE);
    }

    /** Out of the water it dries out, sooner or later (LivingHabits.Dive.dry). */
    @Override
    public void baseTick() {
        int air = getAirSupply();
        super.baseTick();
        if (level().isClientSide || !kind().aquatic() || !isAlive()) return;
        if (isInWaterRainOrBubble()) {
            setAirSupply(getMaxAirSupply());
            return;
        }
        if (++dryTicks % Math.max(1, LivingHabits.of(kind()).dive.dry) == 0) air--;
        setAirSupply(air);
        if (air <= -20) {
            setAirSupply(0);
            hurt(damageSources().dryOut(), 2.0F);
        }
    }

    /** A cloud of ink between itself and whoever hurt it: that one sees nothing for a while, and a hunter loses it. */
    private void ink(@Nullable Entity by) {
        if (!(level() instanceof ServerLevel server) || !isInWater()) return;
        frighten(30);
        if (tickCount < inkAgain) return;
        inkAgain = tickCount + 600;
        server.sendParticles(net.minecraft.core.particles.ParticleTypes.SQUID_INK, getX(), getY() + 0.3D, getZ(), 70, 0.45D, 0.35D, 0.45D, 0.03D);
        playSound(net.minecraft.sounds.SoundEvents.SQUID_SQUIRT, 0.8F, isBaby() ? 1.5F : 1.0F);
        for (net.minecraft.world.entity.LivingEntity e : level().getEntitiesOfClass(net.minecraft.world.entity.LivingEntity.class, getBoundingBox().inflate(3.0D), e -> e != this && !(e instanceof GeneAnimalEntity g && g.kind() == kind()))) {
            if (e instanceof Player p && (p.isCreative() || p.isSpectator())) continue;
            e.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.BLINDNESS, 100), this);
            if (e instanceof net.minecraft.world.entity.Mob m) loseInterest(m);
        }
    }

    // ---- in the water (LivingHabits.swims)
    private int slapAt = -100, barkAt = -1000;

    /** Upon the water, or lying on the bottom (LivingSkimGoal). */
    public boolean skimming, under;
    /** Swims under water by its own strength (LivingDiveGoal). */
    public boolean diving;
    /** Something with an electric sense has dug it out (DinoGeneGoals.Bill): out of the ground with it. */
    public boolean dugOut;
    /** Until then it cannot dig itself in again. */
    public int digAgain;
    /** Where the one before it slides to, and when it follows (LivingSlideGoal). */
    @Nullable
    public net.minecraft.world.phys.Vec3 slideTo;
    public int slideAt;

    /** Lies in the water at its own depth, without bobbing up and down as others do. */
    private void floatAbout(double deep) {
        if (isDinoFlying() || skimming || under || diving || dinoAction() == DinoAnimations.ACT_DIVE) return;
        double depth = getFluidHeight(net.minecraft.tags.FluidTags.WATER), want = deep * getScale() * getAgeScale();
        boolean afloat = isInWater() && depth > want * 0.8D;
        if (afloat && !horizontalCollision) {
            net.minecraft.world.phys.Vec3 v = getDeltaMovement();
            setDeltaMovement(v.x, net.minecraft.util.Mth.lerp(0.4D, v.y, net.minecraft.util.Mth.clamp((depth - want) * 0.3D, -0.08D, 0.12D)), v.z);
        }
        if (level().isClientSide) return;
        if (afloat && LivingHabits.of(kind()).bubbles && tickCount % 5 == 0 && level() instanceof ServerLevel server) { // smells under water: blows bubbles over things and draws them in again
            net.minecraft.world.phys.Vec3 nose = position().add(net.minecraft.world.phys.Vec3.directionFromRotation(0.0F, this.yBodyRot).scale(0.2D * getScale() * getAgeScale()));
            server.sendParticles(net.minecraft.core.particles.ParticleTypes.BUBBLE_POP, nose.x, getY() + depth + 0.02D, nose.z, 1, 0.03D, 0.0D, 0.03D, 0.01D);
            server.sendParticles(net.minecraft.core.particles.ParticleTypes.BUBBLE, nose.x, getY() + depth - 0.15D, nose.z, 2, 0.05D, 0.03D, 0.05D, 0.02D);
        }
        if (afloat && dinoAction() != DinoAnimations.ACT_SWIM && dinoAction() != DinoAnimations.ACT_DABBLE) setDinoAction(DinoAnimations.ACT_SWIM);
        else if (!isInWater() && (dinoAction() == DinoAnimations.ACT_SWIM || dinoAction() == DinoAnimations.ACT_DABBLE)) setDinoAction(DinoAnimations.ACT_NONE);
    }

    /** The flat tail on the water, or on the ground. */
    private void slap() {
        net.minecraft.world.phys.Vec3 back = position().subtract(net.minecraft.world.phys.Vec3.directionFromRotation(0.0F, this.yBodyRot).scale(0.6D * getScale() * getAgeScale()));
        if (isInWater() && level() instanceof ServerLevel server) {
            double top = getY() + getFluidHeight(net.minecraft.tags.FluidTags.WATER);
            server.sendParticles(net.minecraft.core.particles.ParticleTypes.SPLASH, back.x, top, back.z, 40, 0.3D, 0.1D, 0.3D, 0.2D);
            playSound(net.minecraft.sounds.SoundEvents.GENERIC_SPLASH, 1.0F, isBaby() ? 1.6F : 1.2F);
        }
        playSound(net.minecraft.sounds.SoundEvents.PLAYER_ATTACK_STRONG, 1.2F, isBaby() ? 0.9F : 0.6F);
    }

    /** On its way to a trunk, or at work on it (LivingGnawGoal). */
    public boolean gnawing() {
        return goalSelector.getAvailableGoals().stream().anyMatch(g -> g.isRunning() && g.getGoal() instanceof com.ingen.ingengenes.entity.ai.TreeGnawGoal);
    }

    /** Something is down: there is fresh bark to eat, now and not again for a while (LivingGnawGoal). */
    public void eatBark() {
        if (isInWater() || getTarget() != null || isDinoSleeping()) return;
        getNavigation().stop();
        barkAt = tickCount + 1 + random.nextInt(20);
        goalSelector.getAvailableGoals().forEach(g -> {
            if (g.getGoal() instanceof com.ingen.ingengenes.entity.ai.TreeGnawGoal t) t.rest();
        });
    }

    // ---- poison in the skin (LivingHabits.skinPoison)
    /** It has eaten the wild ants and beetles that its poison comes from. */
    public boolean toxic = true;
    private long dartsAgain;

    private int venomous() {
        return !toxic || !LivingHabits.of(kind()).skinPoison ? 0 : getVariant() == DinoVariant.DESERT_130002 ? 2 : 1;
    }

    private void mindPoison() {
        if (toxic) SkinPoison.brush(this, venomous(), net.minecraft.world.entity.EquipmentSlot.FEET); // boots are enough against such a small one
        else if (dinoAction() == DinoAnimations.ACT_EAT && random.nextInt(60) == 0 && level().getBiome(blockPosition()).is(net.minecraft.tags.BiomeTags.IS_JUNGLE)) toxic = true;
    }

    /** Darts rubbed on its back, as the Embera do with the golden one: the frog is not harmed, but it has to rest before the next time. */
    private boolean dipArrows(Player player, ItemStack arrows) {
        if (!(level() instanceof ServerLevel server)) return true;
        if (venomous() == 0 || isBaby() || server.getGameTime() < dartsAgain) {
            server.sendParticles(net.minecraft.core.particles.ParticleTypes.SMOKE, getX(), getY() + 0.2D, getZ(), 3, 0.05D, 0.03D, 0.05D, 0.01D);
            return true;
        }
        dartsAgain = server.getGameTime() + 2400L;
        int n = Math.min(arrows.getCount(), venomous() > 1 ? 8 : 4);
        ItemStack dipped = net.minecraft.world.item.alchemy.PotionContents.createItemStack(net.minecraft.world.item.Items.TIPPED_ARROW, venomous() > 1 ? net.minecraft.world.item.alchemy.Potions.STRONG_POISON : net.minecraft.world.item.alchemy.Potions.POISON);
        dipped.setCount(n);
        arrows.consume(n, player);
        if (!player.addItem(dipped)) player.drop(dipped, false);
        server.sendParticles(net.minecraft.core.particles.ParticleTypes.ITEM_SLIME, getX(), getY() + 0.15D, getZ(), 6, 0.06D, 0.03D, 0.06D, 0.02D);
        playSound(net.minecraft.sounds.SoundEvents.HONEY_BLOCK_SLIDE, 0.6F, 1.6F);
        return true;
    }

    @Override
    public void setTarget(@Nullable net.minecraft.world.entity.LivingEntity target) {
        super.setTarget(SkinPoison.refuses(this, target) ? null : target);
    }

    // ---- the pouch (LivingHabits.pouch)
    /** The young one inside, as it is saved; it is no entity as long as it is there. */
    @Nullable
    private CompoundTag young;
    private long youngSince;
    private int outUntil;

    /** Ages (ticks before it is grown): younger than the first it lives in the pouch, up to the second it still flees into it. */
    private static final int NEWBORN = -14000;
    private static final int TOO_BIG = -5000;

    public boolean carriesYoung() {
        return this.entityData.get(DATA_POUCH) && (!LivingHabits.of(kind()).hangs || dinoAction() == DinoAnimations.ACT_HANG);
    }

    private int scaredUntil, limpUntil;

    /** Turned on its back, and out of its senses for a while (LivingHabits.Dive.limps). */
    public boolean limp() {
        return tickCount < limpUntil;
    }


    /** Hurt, or warned by another, not long ago. */
    public boolean frightened() {
        return tickCount < scaredUntil;
    }

    public void frighten(int ticks) {
        if (limp()) return;
        scaredUntil = Math.max(scaredUntil, tickCount + ticks);
        if (LivingHabits.of(kind()).pairs) upsetUntil = tickCount + ticks + 600;
    }

    /** In a ball, scales outwards; this is also how it sleeps. */
    public boolean rolledUp() {
        return LivingHabits.of(kind()).rollsUp && (dinoAction() == DinoAnimations.ACT_CURL || isDinoSleeping());
    }

    /** A hunter that finds no hold goes away. */
    public void loseInterest(net.minecraft.world.entity.Mob hunter) {
        if (hunter instanceof net.minecraft.world.entity.NeutralMob n) n.stopBeingAngry();
        hunter.setLastHurtByMob(null);
        hunter.setTarget(null);
        if (hunter instanceof net.minecraft.world.entity.PathfinderMob p) {
            net.minecraft.world.phys.Vec3 away = net.minecraft.world.entity.ai.util.DefaultRandomPos.getPosAway(p, 12, 5, position());
            if (away != null) p.getNavigation().moveTo(away.x, away.y, away.z, 1.0D);
        }
    }

    @Override
    public void knockback(double strength, double x, double z) {
        super.knockback(rolledUp() ? strength * 0.4D : strength, x, z);
    }

    /** Lets the air out between its scales. */
    public void hiss() {
        this.playSound(net.minecraft.sounds.SoundEvents.CAT_HISS, 0.4F, isBaby() ? 1.2F : 0.6F);
    }

    /** Once a second: takes its young in when it is tiny, at night and in danger, and lets it out to play when all is quiet. */
    private void mindPouch() {
        LivingHabits habits = LivingHabits.of(kind());
        if (isMale() != habits.fatherCarries || isBaby()) return;
        boolean fear = frightened() || rolledUp(), night = !level().isDay() && !habits.ridesTail;
        if (young != null) {
            int age = young.getInt("Age") + (int) Math.min(24000L, level().getGameTime() - youngSince);
            if (habits.fatherCarries && age <= TOO_BIG && !waterNear(level(), blockPosition(), 2)) { // tadpoles need water: he brings them there
                if (!fear && !isDinoSleeping() && level().getGameTime() - youngSince > 300L && getNavigation().isDone() && dinoAction() == DinoAnimations.ACT_NONE) {
                    BlockPos pool = com.ingen.ingengenes.entity.ai.living.LivingSwimGoal.water(this, 18, true);
                    if (pool != null) getNavigation().moveTo(pool.getX() + 0.5D, pool.getY(), pool.getZ() + 0.5D, habits.hops);
                }
                return;
            }
            if (age > TOO_BIG || !fear && !night && !isDinoSleeping() && onGround() && dinoAction() != DinoAnimations.ACT_REST && level().getGameTime() - youngSince > 600L && random.nextInt(age < NEWBORN ? 90 : 25) == 0) letOut();
            return;
        }
        for (GeneAnimalEntity b : level().getEntitiesOfClass(GeneAnimalEntity.class, getBoundingBox().inflate(10.0D, 3.0D, 10.0D), o -> o.kind() == kind() && o.isBaby() && o.getAge() < TOO_BIG)) {
            if (!(fear || night || habits.ridesTail && tickCount > outUntil || b.frightened() || b.getAge() < NEWBORN && tickCount > outUntil)) continue;
            if (distanceTo(b) < 1.6F) {
                takeIn(b);
                return;
            }
            b.getNavigation().moveTo(this, habits.hops > 0.0D ? habits.hops : habits.flee);
        }
    }

    private void takeIn(GeneAnimalEntity baby) {
        CompoundTag tag = new CompoundTag();
        if (baby.isLeashed() || baby.isPassenger() || !baby.saveAsPassenger(tag)) return;
        young = tag;
        youngSince = level().getGameTime();
        baby.discard();
        this.entityData.set(DATA_POUCH, true);
        playSound(net.minecraft.sounds.SoundEvents.ARMOR_EQUIP_LEATHER.value(), 0.6F, 1.3F);
    }

    /** Puts the young one down before its feet, older by the time it spent inside. */
    private void letOut() {
        if (young == null || !(level() instanceof ServerLevel server)) return;
        CompoundTag tag = young;
        young = null;
        this.entityData.set(DATA_POUCH, false);
        outUntil = tickCount + 1200;
        EntityType.create(tag, server).ifPresent(e -> {
            net.minecraft.world.phys.Vec3 f = net.minecraft.world.phys.Vec3.directionFromRotation(0.0F, this.yBodyRot).scale(LivingHabits.of(kind()).fatherCarries ? 0.25D : LivingHabits.of(kind()).ridesTail ? -0.6D : 0.7D);
            if (!server.noCollision(e.getType().getSpawnAABB(getX() + f.x, getY(), getZ() + f.z))) f = net.minecraft.world.phys.Vec3.ZERO;
            e.moveTo(getX() + f.x, getY(), getZ() + f.z, this.yBodyRot, 0.0F);
            if (e instanceof AgeableMob a) a.setAge(Math.min(0, a.getAge() + (int) Math.min(24000L, level().getGameTime() - youngSince)));
            server.addFreshEntity(e);
        });
        playSound(net.minecraft.sounds.SoundEvents.ARMOR_EQUIP_LEATHER.value(), 0.6F, 1.6F);
    }

    @Override
    public void die(net.minecraft.world.damagesource.DamageSource source) {
        if (startOver(source)) return;
        letOut();
        GeneAnimalEntity left = mate();
        if (left != null) {
            left.mate = null;
            left.widowed = true;
            left.mournAt = position();
            left.mournTicks = 1200;
        }
        super.die(source);
    }

    // ---- the alarm (LivingHabits.stamps)
    @Nullable
    private Entity boltFrom;
    private int boltAt;

    /** The nearest one stamps with both feet; the others are off at once, it follows a second later. */
    private void alarm(Entity from) {
        scaredUntil = tickCount + 300;
        List<GeneAnimalEntity> mob = level().getEntitiesOfClass(GeneAnimalEntity.class, getBoundingBox().inflate(16.0D, 6.0D, 16.0D), o -> o != this && o.kind() == kind() && o.isAlive() && o.boltFrom == null);
        mob.sort(java.util.Comparator.comparingDouble(o -> (o.isBaby() ? 1000.0D : 0.0D) + distanceToSqr(o)));
        for (int i = 0; i < mob.size(); i++) {
            GeneAnimalEntity o = mob.get(i);
            o.setDinoSleeping(false);
            o.scaredUntil = o.tickCount + 300;
            o.boltFrom = from;
            o.boltAt = o.tickCount + (i == 0 ? 24 : 4 + o.random.nextInt(8));
            if (i == 0) o.callOut();
        }
    }

    /** How strongly this coat covers the calm one (client). */
    public float mood(int i, float partialTick) {
        return net.minecraft.util.Mth.lerp(partialTick, moodBefore[i], mood[i]);
    }

    /** Colour of what it sits on (client). */
    public int shade() {
        return shade;
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, net.minecraft.world.damagesource.DamageSource source) {
        return !LivingHabits.of(kind()).climbs && !LivingHabits.of(kind()).hangs && LivingHabits.of(kind()).flight == null && super.causeFallDamage(LivingHabits.of(kind()).hops > 0.0D ? distance - 4.0F : distance, multiplier, source);
    }

    /** Goes under the ground until this game time (LivingBurrowGoal). Server only. */
    public long alarmUntil;

    /** Once a second: the eggs of a glass frog hatch wherever the father is; now and then he wets them. */
    private void mindSpawn() {
        this.entityData.set(DATA_POUCH, clutch != null);
        if (clutch == null || !(level() instanceof ServerLevel level)) return;
        if (level.getGameTime() >= hatchAt) hatch(level);
        else if (random.nextInt(8) == 0 && dinoAction() == DinoAnimations.ACT_HANG) level.sendParticles(net.minecraft.core.particles.ParticleTypes.FALLING_WATER, getX(), getY() + getBbHeight() - 0.03D, getZ(), 2, 0.08D, 0.0D, 0.08D, 0.0D);
    }

    /** Client: how much of its blood goes round (glass frog); 1 = awake. */
    private float solid = 1.0F, solidBefore = 1.0F;

    @Override
    public boolean glassy() {
        return LivingHabits.of(kind()).hangs || LivingHabits.of(kind()).dive != null && LivingHabits.of(kind()).dive.drifts || kind() == GeneAnimal.ZEBRAFISH && isBaby(); // clear as glass while it is young
    }

    @Override
    public float solid(float partialTick) {
        return net.minecraft.util.Mth.lerp(partialTick, solidBefore, solid);
    }

    /** Under the ground: nobody sees, touches or hurts it. */
    public boolean underGround() {
        return dinoAction() == DinoAnimations.ACT_BURROW;
    }

    @Override
    public boolean isInvulnerableTo(net.minecraft.world.damagesource.DamageSource source) {
        return super.isInvulnerableTo(source) || source.is(net.minecraft.world.damagesource.DamageTypes.STING) && LivingHabits.of(kind()).raidsHives || LivingHabits.of(kind()).airless && unfelt(source) || underGround() && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY);
    }

    @Override
    public boolean canBeSeenAsEnemy() {
        return super.canBeSeenAsEnemy() && !underGround() && !(LivingHabits.of(kind()).hangs && isDinoSleeping()) && !(LivingHabits.of(kind()).hides && dinoAction() == DinoAnimations.ACT_COWER) && (stench == null || !stench.unwanted());
    }

    @Override
    public boolean isPickable() {
        return super.isPickable() && !underGround();
    }

    @Override
    public boolean isPushable() {
        if (LivingHabits.of(kind()).squeezes != null && (dinoAction() == DinoAnimations.ACT_CURL || dinoAction() == DinoAnimations.ACT_COIL)) return false; // coiled round her eggs, or round its prey
        return super.isPushable() && !underGround();
    }

    @Override
    public boolean canBeAffected(net.minecraft.world.effect.MobEffectInstance effect) {
        return !(LivingHabits.of(kind()).venomProof && effect.is(net.minecraft.world.effect.MobEffects.POISON)) && super.canBeAffected(effect);
    }

    // ---- friends (LivingHabits.collects)
    @Nullable
    private java.util.UUID friend;
    private long friendUntil, giftAt;

    /** The player who fed it in the last three days, if near by. */
    @Nullable
    public Player friend() {
        if (friend == null || level().getGameTime() > friendUntil) return null;
        Player p = level().getPlayerByUUID(friend);
        return p != null && p.isAlive() && !p.isSpectator() && distanceToSqr(p) < 1024.0D ? p : null;
    }

    /** Comes back from a flight with something it found, for its friend (LivingFlyGoal). */
    public void findGift() {
        long now = level().getGameTime();
        if (!LivingHabits.of(kind()).collects || isBaby() || !getMainHandItem().isEmpty() || now < giftAt || friend() == null) return;
        giftAt = now + 9000L + random.nextInt(6000);
        net.minecraft.world.item.Item[] found = {net.minecraft.world.item.Items.IRON_NUGGET, net.minecraft.world.item.Items.GOLD_NUGGET, net.minecraft.world.item.Items.FEATHER, net.minecraft.world.item.Items.STICK,
                net.minecraft.world.item.Items.FLINT, net.minecraft.world.item.Items.STRING, net.minecraft.world.item.Items.SWEET_BERRIES, net.minecraft.world.item.Items.LAPIS_LAZULI, net.minecraft.world.item.Items.GLASS_BOTTLE};
        setItemSlot(net.minecraft.world.entity.EquipmentSlot.MAINHAND, new ItemStack(random.nextInt(24) == 0 ? net.minecraft.world.item.Items.EMERALD : found[random.nextInt(found.length)]));
        setGuaranteedDrop(net.minecraft.world.entity.EquipmentSlot.MAINHAND);
    }

    /** Not hungry until this game time (LivingHuntGoal). */
    public long fedUntil;

    /** The other one of a friendly fight (LivingSparGoal), null when there is none. Server only. */
    @Nullable
    public GeneAnimalEntity rival;

    /** Starts the clip of the one that was waiting (LivingSparGoal). */
    public void beginSpar() {
        goalSelector.getAvailableGoals().forEach(g -> {
            if (g.isRunning() && g.getGoal() instanceof LivingSparGoal s) s.begin();
        });
    }

    /** Heads for a place away from somebody, at the pace of its flight. */
    public void runFrom(Entity other) {
        BlockPos water = LivingHabits.of(kind()).swims > 0.0D && !isInWater() ? com.ingen.ingengenes.entity.ai.living.LivingSwimGoal.water(this, 18, true) : null;
        if (water != null) {
            getNavigation().moveTo(water.getX() + 0.5D, water.getY(), water.getZ() + 0.5D, LivingHabits.of(kind()).flee);
            return;
        }
        net.minecraft.world.phys.Vec3 away = net.minecraft.world.entity.ai.util.DefaultRandomPos.getPosAway(this, 16, 7, other.position());
        if (away != null) getNavigation().moveTo(away.x, away.y, away.z, LivingHabits.of(kind()).flee);
    }

    /** Turns body and head towards somebody while standing. */
    public void faceSlowly(Entity other, float step) {
        turnTo((float) (net.minecraft.util.Mth.atan2(other.getZ() - getZ(), other.getX() - getX()) * net.minecraft.util.Mth.RAD_TO_DEG) - 90.0F, step);
    }

    /** Heading that shows this one the rear. */
    public float away(Entity other) {
        return (float) (net.minecraft.util.Mth.atan2(other.getZ() - getZ(), other.getX() - getX()) * net.minecraft.util.Mth.RAD_TO_DEG) + 90.0F;
    }

    public void turnTo(float want, float step) {
        setYRot(net.minecraft.util.Mth.approachDegrees(getYRot(), want, step));
        this.yBodyRot = getYRot();
    }

    public boolean remembers(Entity other) {
        return grudges.containsKey(other.getUUID());
    }

    private void resent(java.util.UUID who) {
        grudges.merge(who, 3, (a, b) -> Math.min(9, a + b));
        while (grudges.size() > 16) grudges.remove(grudges.keySet().iterator().next());
    }

    /** Snakes leave poison in the bite. */
    @Override
    public boolean doHurtTarget(Entity target) {
        boolean hit = super.doHurtTarget(target);
        int venom = LivingHabits.of(kind()).venom, spur = isMale() && !isBaby() ? LivingHabits.of(kind()).spur : 0;
        if (hit && spur > 0 && target instanceof net.minecraft.world.entity.LivingEntity e) { // no danger to life for anything big, but the pain lasts
            e.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.WEAKNESS, spur, 1), this);
            e.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, spur, 0), this);
            e.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.POISON, e.getMaxHealth() <= 12.0F ? 300 : 60, 0), this);
        }
        if (hit && venom > 0 && !isBaby() && target instanceof net.minecraft.world.entity.LivingEntity e) {
            e.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.POISON, venom, 1), this);
        }
        if (hit && LivingHabits.of(kind()).squeezes != null && !isBaby() && target instanceof net.minecraft.world.entity.LivingEntity e) { // throws a coil round the leg
            e.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, 50, 3), this);
        }
        return hit;
    }

    /** A snake makes no steps. */
    @Override
    protected void playStepSound(BlockPos pos, net.minecraft.world.level.block.state.BlockState state) {
        if (LivingHabits.of(kind()).venom <= 0 && LivingHabits.of(kind()).squeezes == null) super.playStepSound(pos, state);
    }

    private int stinkAgain;
    @Nullable
    private Stench stench;

    /** Its musk (LivingHabits.sprays). */
    public Stench stench() {
        if (stench == null) stench = new Stench(this, 400);
        return stench;
    }

    /** The liquid of the anal pouch, once in half a minute. */
    private void stink() {
        if (!(level() instanceof ServerLevel server) || tickCount < stinkAgain || !isAlive()) return;
        stinkAgain = tickCount + 600;
        server.sendParticles(net.minecraft.core.particles.ParticleTypes.SNEEZE, getX(), getY() + 0.4D, getZ(), 60, 1.2D, 0.4D, 1.2D, 0.02D);
        playSound(net.minecraft.sounds.SoundEvents.PANDA_SNEEZE, 1.0F, 0.6F);
        for (net.minecraft.world.entity.LivingEntity e : level().getEntitiesOfClass(net.minecraft.world.entity.LivingEntity.class, getBoundingBox().inflate(4.0D, 2.0D, 4.0D),
                o -> o != this && !(o instanceof GeneAnimalEntity g && g.kind() == kind()))) {
            if (e instanceof Player p && (p.isCreative() || p.isSpectator())) continue;
            e.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.CONFUSION, 200, 0), this);
            e.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.WEAKNESS, 200, 0), this);
            if (e instanceof net.minecraft.world.entity.PathfinderMob m) {
                m.setTarget(null);
                net.minecraft.world.phys.Vec3 away = net.minecraft.world.entity.ai.util.DefaultRandomPos.getPosAway(m, 12, 5, position());
                if (away != null) m.getNavigation().moveTo(away.x, away.y, away.z, 1.3D);
            }
        }
    }

    @Override
    public boolean hurt(net.minecraft.world.damagesource.DamageSource source, float amount) {
        if (rolledUp() && !level().isClientSide && source.getEntity() != null && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_ARMOR)) {
            amount *= 0.15F;
            playSound(net.minecraft.sounds.SoundEvents.ARMADILLO_HURT_REDUCED, 1.0F, isBaby() ? 1.3F : 0.9F);
            if (source.getDirectEntity() instanceof net.minecraft.world.entity.LivingEntity e && e != this && e.isAlive()) {
                e.hurt(damageSources().thorns(this), 1.5F); // cuts itself on the edges
                if (e instanceof net.minecraft.world.entity.Mob m) loseInterest(m);
            }
        }
        if (kind() == GeneAnimal.ELECTRIC_EEL && Shock.is(source)) return false;
        boolean hit = super.hurt(source, amount);
        if (hit) limpUntil = 0;
        if (hit && !level().isClientSide && kind().aquatic() && LivingHabits.of(kind()).dive.alarm) alarmSchool(source.getEntity());
        if (hit && kind().aquatic() && LivingHabits.of(kind()).dive.inks && source.getEntity() != null) ink(source.getEntity());
        if (hit && !level().isClientSide && venomous() > 0) SkinPoison.struck(this, source, venomous());
        if (hit && !level().isClientSide && LivingHabits.of(kind()).pairs && source.getEntity() != null) frighten(100);
        if (hit && !level().isClientSide && LivingHabits.of(kind()).quills > 0.0D && !isBaby() && source.getDirectEntity() instanceof net.minecraft.world.entity.LivingEntity e && e == source.getEntity() && !source.is(net.minecraft.world.damagesource.DamageTypes.THORNS) && Quills.touches(e)) Quills.prick(this, e, 3.0F);
        if (hit && LivingHabits.of(kind()).stinks && getHealth() < getMaxHealth() * 0.4F) stink();
        if (hit && !level().isClientSide && LivingHabits.of(kind()).stamps && source.getEntity() != null) alarm(source.getEntity());
        if (hit && !level().isClientSide && LivingHabits.of(kind()).remembers && source.getEntity() instanceof Player p && !p.isCreative()) {
            for (GeneAnimalEntity e : level().getEntitiesOfClass(GeneAnimalEntity.class, getBoundingBox().inflate(24.0D, 8.0D, 24.0D), o -> o.kind() == kind())) e.resent(p.getUUID());
        }
        if (hit && !level().isClientSide && LivingHabits.of(kind()).spur > 0 && isMale() && !isBaby() && spurred == null && tickCount > spurAt + 40 && source.getDirectEntity() instanceof net.minecraft.world.entity.LivingEntity e && e != this && distanceTo(e) < 3.0F
                && !(e instanceof Player p && p.isCreative())) {
            spurred = e;
            spurAt = tickCount + LivingHabits.of(kind()).hitTicks + 2;
        }
        if (hit && LivingHabits.of(kind()).vomits && !isBaby() && source.getEntity() instanceof net.minecraft.world.entity.LivingEntity e && distanceToSqr(e) < 16.0D) vomit(e);
        return hit;
    }

    private int spurAt = -100;
    @Nullable
    private net.minecraft.world.entity.LivingEntity spurred;

    /** Whoever lays hands on a male platypus: he whirls round and drives both spurs in. */
    private void spur() {
        net.minecraft.world.entity.LivingEntity e = spurred;
        if (e == null || !e.isAlive()) return;
        if (tickCount == spurAt - LivingHabits.of(kind()).hitTicks) triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        if (tickCount < spurAt) {
            getNavigation().stop();
            faceSlowly(e, 30.0F);
            if (distanceTo(e) > getBbWidth() + 0.7F && onGround()) setDeltaMovement(getDeltaMovement().add(e.position().subtract(position()).multiply(1.0D, 0.0D, 1.0D).normalize().scale(0.12D)));
        } else if (tickCount == spurAt) {
            if (distanceTo(e) < getBbWidth() + 1.6F) doHurtTarget(e);
            spurred = null;
        }
    }

    private int vomitAgain;

    /** The last meal, over whoever hurt it: sour and stinking. It weakens monsters and turns the stomach of a player; the bird is lighter for the flight. */
    private void vomit(net.minecraft.world.entity.LivingEntity at) {
        if (!(level() instanceof ServerLevel server) || tickCount < vomitAgain) return;
        vomitAgain = tickCount + 1200;
        playSound(com.ingen.ingengenes.registry.ModSounds.VULTURE.get(), 1.0F, 0.8F);
        net.minecraft.world.phys.Vec3 way = at.getEyePosition().subtract(getEyePosition()).normalize();
        for (int i = 0; i < 14; i++) {
            net.minecraft.world.phys.Vec3 p = getEyePosition().add(way.scale(0.25D + i * 0.1D));
            server.sendParticles(new net.minecraft.core.particles.ItemParticleOption(net.minecraft.core.particles.ParticleTypes.ITEM, new ItemStack(net.minecraft.world.item.Items.ROTTEN_FLESH)), p.x, p.y, p.z, 1, 0.08D, 0.08D, 0.08D, 0.02D);
        }
        at.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.CONFUSION, 160));
        at.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.WEAKNESS, 160));
    }

    @Override
    public net.minecraft.world.InteractionResult mobInteract(Player player, net.minecraft.world.InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (isFood(stack) && remembers(player)) {
            if (level() instanceof ServerLevel server) {
                int left = grudges.get(player.getUUID()) - 1;
                if (left > 0) grudges.put(player.getUUID(), left);
                else grudges.remove(player.getUUID());
                usePlayerItem(player, hand, stack);
                setTarget(null);
                setLastHurtByMob(null);
                server.sendParticles(left > 0 ? net.minecraft.core.particles.ParticleTypes.SMOKE : net.minecraft.core.particles.ParticleTypes.HEART,
                        getX(), getY() + getBbHeight(), getZ(), 6, 0.5D, 0.3D, 0.5D, 0.02D);
            }
            return net.minecraft.world.InteractionResult.sidedSuccess(level().isClientSide);
        }
        if (kind().aquatic() && LivingHabits.of(kind()).dive.limps && stack.isEmpty() && player.isShiftKeyDown() && isInWater() && !limp()) { // a calm hand on the snout: it rolls over
            if (!level().isClientSide) {
                limpUntil = tickCount + 400;
                setLastHurtByMob(null);
                player.swing(hand, true);
                playSound(net.minecraft.sounds.SoundEvents.DOLPHIN_SPLASH, 0.6F, 0.7F);
            }
            return net.minecraft.world.InteractionResult.sidedSuccess(level().isClientSide);
        }
        if (kind().aquatic() && isFood(stack)) {
            wild = false;
            trustUntil = level().getGameTime() + 24000L;
            if (LivingHabits.of(kind()).dive.leaf) fedUntil = level().getGameTime() + (longGreen() ? com.ingen.ingengenes.entity.ai.living.LivingLeafSlugGoal.LONG : com.ingen.ingengenes.entity.ai.living.LivingLeafSlugGoal.LASTS);
        }
        if (LivingHabits.of(kind()).skinPoison && stack.is(net.minecraft.world.item.Items.ARROW)) {
            dipArrows(player, stack);
            return net.minecraft.world.InteractionResult.sidedSuccess(level().isClientSide);
        }
        if (LivingHabits.of(kind()).flight != null && isFood(stack)) trustUntil = level().getGameTime() + 6000L;
        if (LivingHabits.of(kind()).collects && isFood(stack) && !level().isClientSide) {
            friend = player.getUUID();
            friendUntil = level().getGameTime() + 72000L;
            if (getAge() != 0 || isInLove()) return super.mobInteract(player, hand);
        }
        return super.mobInteract(player, hand);
    }

    // ------------------------------------------------------------------ Animated (GeckoLib)
    @Override
    public String speciesId() {
        return kind().id;
    }

    @Override
    public float growth() {
        return this.isBaby() ? 0.0F : 1.0F;
    }

    /** 2.0.67: real ground speed in blocks per second, smoothed, so that the legs follow it (as in BaseDinoEntity). */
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
        return this.isAggressive() || (this.getLastHurtByMob() != null && this.tickCount - this.getLastHurtByMobTimestamp() < 100);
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
        tag.putBoolean("InGenMale", isMale());
        tag.putInt("InGenVariant", this.entityData.get(DATA_VARIANT));
        if (!toxic) tag.putBoolean("InGenHarmless", true);
        if (wild) tag.putBoolean("InGenWild", true);
        if (young != null) {
            tag.put("InGenYoung", young);
            tag.putLong("InGenYoungSince", youngSince);
        }
        if (mate != null) tag.putUUID("InGenMate", mate);
        if (widowed) tag.putBoolean("InGenWidowed", true);
        if (queen) tag.putBoolean("InGenQueen", true);
        if (home != null) tag.putLong("InGenHome", home.asLong());
        if (fedUntil > 0L) tag.putLong("InGenFedUntil", fedUntil);
        if (polypTicks > 0) tag.putInt("InGenPolyp", polypTicks);
        if (medusaTicks > 0) tag.putInt("InGenMedusa", medusaTicks);
        if (clutch != null) {
            tag.put("InGenClutch", clutch);
            tag.putLong("InGenHatchAt", hatchAt);
        }
        if (friend != null) {
            tag.putUUID("InGenFriend", friend);
            tag.putLong("InGenFriendUntil", friendUntil);
            tag.putLong("InGenGiftAt", giftAt);
        }
        if (!grudges.isEmpty()) {
            net.minecraft.nbt.ListTag list = new net.minecraft.nbt.ListTag();
            grudges.forEach((who, n) -> {
                CompoundTag t = new CompoundTag();
                t.putUUID("Who", who);
                t.putInt("N", n);
                list.add(t);
            });
            tag.put("InGenGrudges", list);
        }
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if (tag.contains("InGenMale")) this.entityData.set(DATA_MALE, tag.getBoolean("InGenMale"));
        if (tag.contains("InGenVariant")) this.entityData.set(DATA_VARIANT, tag.getInt("InGenVariant"));
        toxic = !tag.getBoolean("InGenHarmless");
        wild = tag.getBoolean("InGenWild");
        young = tag.contains("InGenYoung") ? tag.getCompound("InGenYoung") : null;
        youngSince = tag.getLong("InGenYoungSince");
        this.entityData.set(DATA_POUCH, young != null);
        mate = tag.hasUUID("InGenMate") ? tag.getUUID("InGenMate") : null;
        widowed = tag.getBoolean("InGenWidowed");
        if (queen != tag.getBoolean("InGenQueen")) {
            queen = !queen;
            applyDimorphism();
        }
        home = tag.contains("InGenHome") ? BlockPos.of(tag.getLong("InGenHome")) : null;
        fedUntil = tag.getLong("InGenFedUntil");
        polypTicks = tag.getInt("InGenPolyp");
        medusaTicks = tag.getInt("InGenMedusa");
        if (LivingHabits.of(kind()).hangs) this.entityData.set(DATA_POUCH, tag.contains("InGenClutch"));
        clutch = tag.contains("InGenClutch") ? tag.getList("InGenClutch", net.minecraft.nbt.Tag.TAG_COMPOUND) : null;
        hatchAt = tag.getLong("InGenHatchAt");
        if (tag.hasUUID("InGenFriend")) {
            friend = tag.getUUID("InGenFriend");
            friendUntil = tag.getLong("InGenFriendUntil");
            giftAt = tag.getLong("InGenGiftAt");
        }
        grudges.clear();
        for (net.minecraft.nbt.Tag t : tag.getList("InGenGrudges", net.minecraft.nbt.Tag.TAG_COMPOUND)) {
            if (t instanceof CompoundTag c && c.hasUUID("Who")) grudges.put(c.getUUID("Who"), Math.max(1, c.getInt("N")));
        }
        applyDimorphism(); // sizes may have changed since the world was saved
    }
}
