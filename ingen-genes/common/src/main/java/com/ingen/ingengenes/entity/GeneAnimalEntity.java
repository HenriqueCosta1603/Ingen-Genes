package com.ingen.ingengenes.entity;

import com.ingen.ingengenes.InGenGenes;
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
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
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
    private static final ResourceLocation SEX_SCALE_ID = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "sexual_dimorphism_scale");

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private GeneAnimal kind;

    public GeneAnimalEntity(EntityType<? extends Animal> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder attributesFor(GeneAnimal animal) {
        return Animal.createMobAttributes()
                .add(Attributes.MAX_HEALTH, animal.health)
                .add(Attributes.MOVEMENT_SPEED, animal.speed)
                .add(Attributes.ATTACK_DAMAGE, Math.max(1.0D, animal.damage))
                .add(Attributes.FOLLOW_RANGE, 16.0D)
                .add(Attributes.SCALE, 1.0D);
    }

    /** Natural spawn rule: solid ground and daylight (works on sand, grass, podzol, mud...). */
    public static boolean checkSpawnRules(EntityType<? extends Animal> type, LevelAccessor level, MobSpawnType reason,
                                          BlockPos pos, RandomSource random) {
        BlockPos below = pos.below();
        return level.getBlockState(below).isValidSpawn(level, below, type) && level.getRawBrightness(pos, 0) > 8;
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
    }

    private TagKey<Item> food() {
        return TagKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, kind().foodTag));
    }

    @Override
    protected void registerGoals() {
        GeneAnimal a = kind();
        List<Goal> goals = new ArrayList<>();
        // 2.0.67: the two smallest animals move at a pace their short legs can follow (the feet slid before)
        double pace = a == GeneAnimal.GECKO ? 0.37D : a == GeneAnimal.OWL ? 0.55D : 1.0D;
        double flee = a == GeneAnimal.GECKO ? 0.85D : a == GeneAnimal.OWL ? 1.1D : 1.6D;
        goals.add(new FloatGoal(this));
        if (a.skittish || a.damage <= 0) {
            goals.add(new PanicGoal(this, flee));
        } else {
            goals.add(new MeleeAttackGoal(this, 1.4D, false));
        }
        goals.add(new BreedGoal(this, pace));
        goals.add(new TemptGoal(this, 1.1D * pace, Ingredient.of(food()), false));
        goals.add(new FollowParentGoal(this, 1.1D * pace));
        goals.add(new WaterAvoidingRandomStrollGoal(this, pace));
        goals.add(new LookAtPlayerGoal(this, Player.class, 6.0F));
        goals.add(new RandomLookAroundGoal(this));
        for (int i = 0; i < goals.size(); i++) {
            this.goalSelector.addGoal(i, goals.get(i));
        }
        if (!a.skittish && a.damage > 0) {
            this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        }
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, MobSpawnType spawnType,
                                        @Nullable SpawnGroupData spawnData) {
        setLook(level.getRandom().nextBoolean(), kind().raceFor(level.getBiome(this.blockPosition())));
        return super.finalizeSpawn(level, difficulty, spawnType, spawnData);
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
        double value = (1.0D + (isMale() ? Math.max(0.0D, bonus) : Math.max(0.0D, -bonus))) * kind().raceScale(getVariant()) - 1.0D;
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
        return getVariant().resolveTexture(speciesId(), isMale());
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
            return baby;
        }
        return null;
    }

    @Override
    public boolean canMate(Animal other) {
        return super.canMate(other) && other instanceof GeneAnimalEntity g && g.isMale() != this.isMale();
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
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if (tag.contains("InGenMale")) this.entityData.set(DATA_MALE, tag.getBoolean("InGenMale"));
        if (tag.contains("InGenVariant")) this.entityData.set(DATA_VARIANT, tag.getInt("InGenVariant"));
        applyDimorphism(); // sizes may have changed since the world was saved
    }
}
