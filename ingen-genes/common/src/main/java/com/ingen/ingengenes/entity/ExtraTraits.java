package com.ingen.ingengenes.entity;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.effect.BleedingEffect;
import com.ingen.ingengenes.entity.ai.DinoGeneGoals;
import com.ingen.ingengenes.entity.ai.DinoSenses;
import com.ingen.ingengenes.entity.ai.DinoTemperament;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.genetics.ExtraGene;
import com.ingen.ingengenes.genetics.ExtraGenes;
import com.ingen.ingengenes.registry.ModRegistries;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.LongArrayTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BiomeTags;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.tags.EntityTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.Parrot;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * 2.0.75: what the genes of other animals ({@link ExtraGene}) do in the body of one dinosaur. A dinosaur without such genes has none of these.
 * Each effect is kept in one place here; the longer behaviours are goals ({@link DinoGeneGoals}) and the looks are drawn by {@code client.gene}.
 */
public final class ExtraTraits {
    // ---- what the client has to know, packed into one synched number (BaseDinoEntity.DATA_TRAIT)
    public static final int TUCK_NONE = 0, TUCK_SHELL = 1, TUCK_BALL = 2, TUCK_EARTH = 3;
    public static final int MOOD_CALM = 0, MOOD_ANGRY = 1, MOOD_AFRAID = 2, MOOD_COURTING = 3;

    /** Ticks until a dropped tail has grown back: three days. */
    private static final int TAIL_GROWS = 72000;
    private static final long REMEMBERS = 24000L * 30L;

    private final BaseDinoEntity dino;
    private final EnumSet<ExtraGene> genes;

    private int tuck;
    private int tuckTicks;
    /** Since it went into the ground (ExtraGene.TUNNELLER). */
    private int underTicks;
    private int tuckAgain;
    private float tuckYaw;
    private int mood;
    private int stillTicks;
    @Nullable
    private Stench stench;
    private int burst;
    private int burstAgain;
    private int gripAgain;
    private int stunAgain;
    /** Ticks its skin still sparks, and until the organs are charged again (ExtraGene.ELECTRIC_SHOCK). */
    private int sparks, chargeAgain;
    /** Ticks its clubs are still out, and until the next blow (ExtraGene.CLUB_STRIKE); where glass or ice stands in its way. */
    private int punch, punchAgain;
    /** Its heart was nearly torn (ExtraGene.HEART_REGROWTH); grows back once it is left in peace, once a day. */
    private boolean torn;
    private int struckAt = -1000;
    private long heartAgain;
    /** Ticks a dropped tail still needs. */
    private int tailless;
    /** Everybody it saw in the water a second ago (ExtraGene.WATER_SENSE). */
    private Set<Integer> wet = new HashSet<>();
    /** Players who hurt it, and when (ExtraGene.ELEPHANT_MEMORY). */
    private final Map<UUID, Long> grudges = new HashMap<>();
    @Nullable
    private UUID friend;
    private long friendUntil;
    private int lonelyChecks;
    /** Winter sleep (ExtraGene.HIBERNATION): lasts until this game time, and the next one not before the other. */
    private long winterUntil;
    private long winterAgain;
    /** How far it has got used to the heat (1) or the frost (-1) of the place (ExtraGene.RNA_EDITING); a day from the mild middle to either end. */
    private float climate;
    private int courting;
    /** Where it hatched, or was given the gene (ExtraGene.INNER_COMPASS). */
    @Nullable
    private BlockPos nest;
    /** Cobwebs it has spun; they fall apart again. */
    private final Map<BlockPos, Long> webs = new HashMap<>();
    @Nullable
    private Vec3 before;

    ExtraTraits(BaseDinoEntity dino, EnumSet<ExtraGene> genes) {
        this.dino = dino;
        this.genes = genes;
    }

    public Set<ExtraGene> genes() {
        return genes;
    }

    public boolean has(ExtraGene gene) {
        return genes.contains(gene);
    }

    // ------------------------------------------------------------------ the body

    /** Everything that is a plain number. The modifiers are saved with the animal, so they are written again every time. */
    void apply() {
        double health = sum(ExtraGene.DOUBLE_MUSCLE, 0.40D) + sum(ExtraGene.MINI, -0.50D) + sum(ExtraGene.BEAR_FAT, 0.10D) + sum(ExtraGene.LONG_LIFE, 0.20D) + sum(ExtraGene.LONG_HEALTH, 0.02D * Math.min(10, days()));
        double damage = sum(ExtraGene.DOUBLE_MUSCLE, 0.35D) + sum(ExtraGene.MINI, -0.50D) + sum(ExtraGene.CROCODILE_BITE, 0.30D);
        double speed = sum(ExtraGene.BONE_PLATES, -0.06D) + sum(ExtraGene.KERATIN_SCALES, -0.06D) + sum(ExtraGene.DOUBLE_MUSCLE, -0.05D) + sum(ExtraGene.SHELL, -0.08D) + sum(ExtraGene.HUMMINGBIRD_ENGINE, 0.35D) + sum(ExtraGene.LEGLESS, -0.40D);
        set(Attributes.MAX_HEALTH, "health", health, AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        set(Attributes.ATTACK_DAMAGE, "damage", damage, AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        set(Attributes.MOVEMENT_SPEED, "speed", pace(1.0D + speed), AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        set(Attributes.ARMOR, "armor", sum(ExtraGene.BONE_PLATES, 6.0D) + sum(ExtraGene.KERATIN_SCALES, 3.0D) + sum(ExtraGene.THICK_HIDE, 2.0D) + sum(ExtraGene.SHELL, 3.0D), AttributeModifier.Operation.ADD_VALUE);
        set(Attributes.ARMOR_TOUGHNESS, "toughness", sum(ExtraGene.BONE_PLATES, 2.0D), AttributeModifier.Operation.ADD_VALUE);
        set(Attributes.SCALE, "scale", sum(ExtraGene.MINI, -0.50D) + sum(ExtraGene.FAST_GROWTH, 0.08D), AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        set(Attributes.KNOCKBACK_RESISTANCE, "steady", sum(ExtraGene.GIRAFFE_HEART, 1.0D), AttributeModifier.Operation.ADD_VALUE);
        set(Attributes.ATTACK_KNOCKBACK, "ram", sum(ExtraGene.RAM, 1.5D), AttributeModifier.Operation.ADD_VALUE);
        set(Attributes.STEP_HEIGHT, "hop", sum(ExtraGene.FROG_LEAP, 1.0D) + sum(ExtraGene.KANGAROO_HOP, 1.0D), AttributeModifier.Operation.ADD_VALUE);
        set(Attributes.SAFE_FALL_DISTANCE, "landing", sum(ExtraGene.FROG_LEAP, 7.0D) + sum(ExtraGene.KANGAROO_HOP, 7.0D), AttributeModifier.Operation.ADD_VALUE);
        set(Attributes.OXYGEN_BONUS, "breath", Math.max(sum(ExtraGene.DIVING_BREATH, 40.0D), sum(ExtraGene.NO_AIR, 71.0D)), AttributeModifier.Operation.ADD_VALUE); // 15 seconds become ten minutes, or 18
        set(Attributes.WATER_MOVEMENT_EFFICIENCY, "swim", sum(ExtraGene.DIVING_BREATH, 0.6D) + sum(ExtraGene.WEBBED_FEET, 1.0D) + sum(ExtraGene.LEGLESS, 0.8D) + sum(ExtraGene.BELLY_SLIDE, 0.8D), AttributeModifier.Operation.ADD_VALUE);
        set(Attributes.FOLLOW_RANGE, "ears", sum(ExtraGene.OWL_HEARING, 0.4D), AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
    }

    /** Small enough for its skin to bear it (ExtraGene.GLIDING_SKIN): a small species, or a hatchling. */
    public static boolean sails(BaseDinoEntity dino) {
        return dino.hasGene(ExtraGene.GLIDING_SKIN) && dino.getBbHeight() <= 1.25F && dino.getBbWidth() <= 1.15F && !dino.flyer();
    }

    /** Down on a slope, about two blocks ahead for each block it loses, where its head points. */
    private void glide() {
        if (dino.onGround() || dino.isInWater() || dino.isPassenger() || dino.flight() != BaseDinoEntity.FLIGHT_NONE || dino.isNoGravity() || dino.getDeltaMovement().y > -0.12D && dino.fallDistance < 0.6F || !sails(dino)) return;
        if (dino.horizontalCollision) dino.setYRot(dino.getYRot() + 100.0F);
        Vec3 v = dino.getDeltaMovement(), way = Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(0.31D);
        dino.yBodyRot = dino.getYRot();
        dino.setDeltaMovement(Mth.lerp(0.2D, v.x, way.x), Math.max(v.y, Mth.lerp(0.35D, v.y, -0.08D)), Mth.lerp(0.2D, v.z, way.z)); // gravity pulls it down to about -0.15 again
        dino.resetFallDistance();
    }

    /** Light enough for the water to bear its steps (ExtraGene.WATER_RUN): a small species, or a hatchling. */
    public static boolean skims(BaseDinoEntity dino) {
        return dino.hasGene(ExtraGene.WATER_RUN) && dino.getBbHeight() <= 1.25F && dino.getBbWidth() <= 1.15F;
    }

    /** Ticks it has been running on water without a rest on land. */
    private int waded;

    /** Over the water as long as it runs somewhere: about 25 blocks, then its legs are tired and it swims. */
    private void overWater() {
        boolean light = skims(dino);
        if (dino.tickCount % 20 == 0) {
            float cost = light ? 0.0F : 8.0F; // rivers are no obstacle any more; grown too heavy, they are again
            if (dino.getPathfindingMalus(net.minecraft.world.level.pathfinder.PathType.WATER) != cost && !has(ExtraGene.WEBBED_FEET)) {
                dino.setPathfindingMalus(net.minecraft.world.level.pathfinder.PathType.WATER, cost);
                dino.setPathfindingMalus(net.minecraft.world.level.pathfinder.PathType.WATER_BORDER, cost);
            }
        }
        if (!dino.isInWater()) {
            if (dino.onGround()) waded = 0;
            return;
        }
        if (!light || waded > 130 || dino.isPassenger() || dino.isVehicle() || dino.flight() != BaseDinoEntity.FLIGHT_NONE || !dino.getNavigation().isInProgress()) return;
        double top = com.ingen.ingengenes.entity.ai.WaterRun.surface(dino.level(), dino.getX(), dino.getY(), dino.getZ());
        net.minecraft.world.level.pathfinder.Path path = dino.getNavigation().getPath();
        if (Double.isNaN(top) || path == null || path.isDone()) return;
        Vec3 way = path.getNextEntityPos(dino).subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        if (way.lengthSqr() < 0.0025D) return;
        waded++;
        double v = Mth.clamp(Math.pow(dino.getAttributeValue(Attributes.MOVEMENT_SPEED), 2) * 2.4D, 0.16D, 0.32D);
        way = way.normalize().scale(v);
        Vec3 old = dino.getDeltaMovement();
        dino.setYRot(Mth.rotLerp(0.4F, dino.getYRot(), (float) Math.toDegrees(Math.atan2(-way.x, way.z))));
        dino.yBodyRot = dino.getYRot();
        com.ingen.ingengenes.entity.ai.WaterRun.stride(dino, top, Mth.lerp(0.35D, old.x, way.x), Mth.lerp(0.35D, old.z, way.z));
    }

    /** On its belly over snow or ice (ExtraGene.BELLY_SLIDE), and since how many looks without either. */
    private boolean sliding;
    private int bare;

    /** With some way to go over snow or ice it drops on its belly and is twice as fast; cold water carries it too, where others only paddle. */
    private void slide(ServerLevel level) {
        boolean wet = dino.isInWater(), cold = wet && biome().getBaseTemperature() < 0.3F;
        bare = com.ingen.ingengenes.entity.ai.living.LivingSlideGoal.slick(dino) ? 0 : bare + 1;
        net.minecraft.world.level.pathfinder.Path path = dino.getNavigation().getPath();
        boolean far = path != null && !path.isDone() && path.getNodeCount() - path.getNextNodeIndex() > (sliding ? 1 : 4);
        boolean was = sliding;
        sliding = far && bare < 4 && !wet && !dino.isDinoSleeping() && !dino.isPassenger() && !dino.isVehicle() && !dino.isHeld() && tuckTicks == 0 && dino.flight() == BaseDinoEntity.FLIGHT_NONE;
        set(Attributes.MOVEMENT_SPEED, "belly", sliding ? pace(2.0D) : wet ? pace(cold ? 2.0D : 1.25D) : 0.0D, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        if (dino.tickCount % 20 == 0) {
            float cost = cold || biome().getBaseTemperature() < 0.3F ? 0.0F : 8.0F;
            if (dino.getPathfindingMalus(net.minecraft.world.level.pathfinder.PathType.WATER) != cost && !has(ExtraGene.WEBBED_FEET) && !has(ExtraGene.WATER_RUN)) {
                dino.setPathfindingMalus(net.minecraft.world.level.pathfinder.PathType.WATER, cost);
                dino.setPathfindingMalus(net.minecraft.world.level.pathfinder.PathType.WATER_BORDER, cost);
            }
        }
        if (sliding && !was) dino.playSound(SoundEvents.SNOW_PLACE, 1.0F, 0.6F);
        if (sliding && dino.getDeltaMovement().horizontalDistanceSqr() > 0.002D) {
            double w = dino.getBbWidth() * 0.35D;
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.SNOW_BLOCK.defaultBlockState()), dino.getX(), dino.getY() + 0.08D, dino.getZ(), 4 + (int) (w * 10.0D), w, 0.05D, w, 0.05D);
            if (dino.tickCount % 15 == 0) dino.playSound(SoundEvents.SNOW_STEP, 0.7F, 0.6F);
        }
    }

    /** Webs push against the water, and flap on the ground. */
    private void paddle() {
        boolean wet = dino.isInWater();
        set(Attributes.MOVEMENT_SPEED, "webs", pace(wet ? 1.3D : 0.95D), AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        if (dino.getPathfindingMalus(net.minecraft.world.level.pathfinder.PathType.WATER) != 0.0F) { // no way round a lake any more
            dino.setPathfindingMalus(net.minecraft.world.level.pathfinder.PathType.WATER, 0.0F);
            dino.setPathfindingMalus(net.minecraft.world.level.pathfinder.PathType.WATER_BORDER, 0.0F);
        }
    }

    /** Seconds it has lived with ExtraGene.LONG_HEALTH: it does not wear out, it gets better. */
    private int lived;

    private int days() {
        return lived / 1200;
    }

    /** Genetic stress its eggs are spared: one point for each day it has lived, up to ten. */
    int wisdom() {
        return has(ExtraGene.LONG_HEALTH) ? Math.min(10, days()) : 0;
    }

    /** Head under water or in a wall for a while (ExtraGene.NO_AIR): the heart beats four times slower, and so goes everything else. */
    private boolean breathless() {
        return has(ExtraGene.NO_AIR) && dino.getAirSupply() < dino.getMaxAirSupply();
    }

    private double sum(ExtraGene gene, double value) {
        return has(gene) ? value : 0.0D;
    }

    /** The speed on the ground is the square of the attribute. */
    private static double pace(double factor) {
        return Math.sqrt(factor) - 1.0D;
    }

    private void set(Holder<Attribute> attribute, String name, double value, AttributeModifier.Operation how) {
        AttributeInstance instance = dino.getAttribute(attribute);
        if (instance == null) return;
        ResourceLocation id = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "extra_" + name);
        AttributeModifier old = instance.getModifier(id);
        if (value == 0.0D) {
            if (old != null) instance.removeModifier(id);
        } else if (old == null || old.amount() != value) instance.addOrReplacePermanentModifier(new AttributeModifier(id, value, how));
    }

    /** ExtraGene.STOLEN_SUN: bright daylight on its wings, which feeds it. */
    private boolean sunny;
    /** ExtraGene.STARTS_OVER: done, once in its life; and the shrinking while it is being done. */
    private boolean startedOver;
    private int shrinking;
    private float shrinksFrom;
    private static final int SHRINKS = 50;

    /** Nothing can hurt it while it shrinks. */
    boolean shrinking() { return shrinking > 0; }

    /** Instead of dying, once: it is a hatchling again, with all it has learned. */
    boolean startOver(DamageSource source) {
        if (startedOver || !has(ExtraGene.STARTS_OVER) || source.is(DamageTypeTags.BYPASSES_INVULNERABILITY) || !(dino.level() instanceof ServerLevel level)) return false;
        startedOver = true;
        shrinking = SHRINKS;
        shrinksFrom = dino.growth();
        lived = 0;
        dino.setHealth(dino.getMaxHealth());
        dino.removeAllEffects();
        dino.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.FIRE_RESISTANCE, 300, 0, false, false));
        dino.clearFire();
        dino.setAirSupply(dino.getMaxAirSupply());
        dino.ejectPassengers();
        dino.stopRiding();
        dino.setTarget(null);
        dino.getNavigation().stop();
        for (Mob m : level.getEntitiesOfClass(Mob.class, dino.getBoundingBox().inflate(24.0D), m -> m.getTarget() == dino)) {
            m.setTarget(null);
            m.setLastHurtByMob(null);
            if (m instanceof BaseDinoEntity d) d.setHuntCooldown(1200);
        }
        dino.playSound(SoundEvents.SLIME_SQUISH, 1.2F, 0.6F);
        dino.playSound(SoundEvents.CONDUIT_ACTIVATE, 0.8F, 1.5F);
        for (net.minecraft.server.level.ServerPlayer p : level.getEntitiesOfClass(net.minecraft.server.level.ServerPlayer.class, dino.getBoundingBox().inflate(32.0D))) p.displayClientMessage(net.minecraft.network.chat.Component.translatable("message.ingen_genes.started_over", dino.getDisplayName()), true);
        return true;
    }

    private void shrink(ServerLevel level) {
        float t = --shrinking / (float) SHRINKS;
        dino.setGrowth(shrinksFrom * t * t * (3.0F - 2.0F * t));
        dino.getNavigation().stop();
        dino.setTarget(null);
        double w = dino.getBbWidth() * 0.4D, h = dino.getBbHeight() * 0.5D;
        level.sendParticles(ParticleTypes.ITEM_SLIME, dino.getX(), dino.getY() + h, dino.getZ(), 5, w, h * 0.6D, w, 0.02D);
        level.sendParticles(new net.minecraft.core.particles.DustParticleOptions(new org.joml.Vector3f(0.90F, 0.16F, 0.10F), 1.0F), dino.getX(), dino.getY() + h, dino.getZ(), 4, w, h * 0.6D, w, 0.0D);
        if (shrinking == 0) {
            dino.setHealth(dino.getMaxHealth());
            dino.playSound(SoundEvents.SNIFFER_EGG_HATCH, 0.8F, 1.3F);
        }
    }

    /** ExtraGene.GREEN_GLOW: in the light of an ultraviolet lamp. */
    private boolean fluoresces;

    private boolean inSun() {
        long t = dino.level().getDayTime() % 24000L;
        return has(ExtraGene.STOLEN_SUN) && dino.isAlive() && t < 12500L && !dino.level().isRaining() && dino.level().dimensionType().hasSkyLight() && dino.level().canSeeSky(BlockPos.containing(dino.getX(), dino.getY() + dino.getBbHeight() * 0.8D, dino.getZ()));
    }

    double hungerRate() {
        if (winterSleep() && dino.isDinoSleeping()) return 0.0D;
        // burns sugar three times as fast, and lets the fire nearly go out at night, as the bird does (torpor)
        double engine = !has(ExtraGene.HUMMINGBIRD_ENGINE) ? 1.0D : dino.isDinoSleeping() ? 0.1D : 3.0D;
        return engine * (sunny ? 0.35D : 1.0D) * (breathless() ? 0.25D : 1.0D) * (has(ExtraGene.DOUBLE_MUSCLE) ? 1.5D : 1.0D) * (has(ExtraGene.MINI) ? 0.5D : 1.0D) * (has(ExtraGene.BEAR_FAT) ? 0.65D : 1.0D) * (has(ExtraGene.FAST_GROWTH) ? 1.3D : 1.0D);
    }

    double thirstRate() {
        if (winterSleep() && dino.isDinoSleeping()) return 0.0D;
        boolean hot = biome().getBaseTemperature() >= 1.0F;
        return (has(ExtraGene.WATER_SAVING) ? 0.2D : 1.0D) * (climate >= 1.0F ? 0.5D : 1.0D) * (has(ExtraGene.NAKED_NECK) && hot ? 0.5D : 1.0D) * (has(ExtraGene.BEAR_FAT) && hot ? 1.5D : 1.0D);
    }

    private Biome biome() {
        return dino.level().getBiome(dino.blockPosition()).value();
    }

    /** In the middle of its winter sleep: day or night, hungry or not. */
    public boolean winterSleep() {
        return winterUntil > 0L && has(ExtraGene.HIBERNATION) && dino.level().getGameTime() < winterUntil;
    }

    /** Where it snows it lies down for half a day when it is badly hurt, and now and then anyway; it neither eats nor drinks, and its wounds close. */
    private void winter() {
        long now = dino.level().getGameTime();
        boolean cold = biome().coldEnoughToSnow(dino.blockPosition());
        if (now < winterUntil) {
            if (!cold) winterUntil = now;
            else if (dino.isDinoSleeping()) {
                dino.heal(Math.max(0.5F, dino.getMaxHealth() * 0.005F));
                List.copyOf(dino.getActiveEffects()).forEach(e -> {
                    if (!e.getEffect().value().isBeneficial()) dino.removeEffect(e.getEffect());
                });
            }
        } else if (cold && now >= winterAgain && dino.getTarget() == null && dino.alarmTicks() <= 0 && (dino.getHealth() < dino.getMaxHealth() * 0.6F || dino.getRandom().nextInt(1200) == 0)) {
            winterUntil = now + 12000L;
            winterAgain = now + 36000L;
        }
    }

    /** The nerves are written anew for the place, as an octopus of the polar sea does it: after a day in a desert or in the snow it is at home there, with the colours of the place. */
    private void acclimatize(ServerLevel level) {
        Biome here = biome();
        float to = here.coldEnoughToSnow(dino.blockPosition()) ? -1.0F : here.getBaseTemperature() >= 1.5F ? 1.0F : 0.0F, before = climate;
        climate = climate < to ? Math.min(to, climate + 20.0F / 24000.0F) : Math.max(to, climate - 20.0F / 24000.0F);
        if (Math.abs(climate) > 0.9995F) climate = Math.signum(climate);
        boolean used = Math.abs(climate) >= 1.0F;
        if (used && Math.abs(before) < 1.0F) level.sendParticles(ParticleTypes.HAPPY_VILLAGER, dino.getX(), dino.getY() + dino.getBbHeight(), dino.getZ(), 10, dino.getBbWidth() * 0.5D, 0.3D, dino.getBbWidth() * 0.5D, 0.0D);
        set(Attributes.MOVEMENT_SPEED, "climate", used ? pace(1.15D) : 0.0D, AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        if (used && dino.tickCount % 200 < 20 && dino.getHealth() < dino.getMaxHealth()) dino.heal(Math.max(1.0F, dino.getMaxHealth() * 0.01F));
    }

    /** Rest between two broods, as a share of the usual one. */
    double restAfterEggs() {
        return (has(ExtraGene.YEAR_ROUND_EGGS) ? 0.33D : 1.0D) * (has(ExtraGene.LONG_LIFE) ? 0.7D : 1.0D);
    }

    // ------------------------------------------------------------------ every tick (server)

    void tick() {
        ServerLevel level = (ServerLevel) dino.level();
        if (shrinking > 0) shrink(level);
        if (tuckAgain > 0) tuckAgain--;
        if (gripAgain > 0) gripAgain--;
        if (stunAgain > 0) stunAgain--;
        if (sparks > 0) sparks--;
        if (punch > 0) punch--;
        if (punchAgain > 0) punchAgain--;
        if (chargeAgain > 0) chargeAgain--;
        if (tuckTicks > 0) {
            dino.getNavigation().stop();
            dino.setDinoAction(DinoAnimations.ACT_NONE);
            dino.setYRot(tuckYaw);
            dino.yBodyRot = dino.yHeadRot = tuckYaw;
            --tuckTicks;
            if (tuck == TUCK_EARTH) under(level);
            if (tuckTicks == 0) tuck(TUCK_NONE, 0);
        }
        if (tailless > 0 && --tailless % 200 == 0) dino.showTail(1.0F - tailless / (float) TAIL_GROWS);
        if (has(ExtraGene.CLUB_STRIKE) && punchAgain == 0 && dino.tickCount % 5 == 0) breakOut(level);
        if (has(ExtraGene.HORSE_SPRINT) || has(ExtraGene.CHEETAH_BURST)) sprint();
        if (has(ExtraGene.FROG_LEAP) || has(ExtraGene.KANGAROO_HOP)) hop();
        if (!webs.isEmpty()) unravel(level);
        if (has(ExtraGene.WEBBED_FEET) && dino.tickCount % 5 == 0) paddle();
        if (has(ExtraGene.GLIDING_SKIN)) glide();
        if (has(ExtraGene.BELLY_SLIDE) && dino.tickCount % 5 == 0) slide(level);
        if (has(ExtraGene.WATER_RUN)) overWater();
        if (has(ExtraGene.POISON_SKIN) && dino.tickCount % 10 == 0) SkinPoison.brush(dino, 1, net.minecraft.world.entity.EquipmentSlot.CHEST);
        if (stench != null) stench.tick();
        moves();
        if (has(ExtraGene.CROW_WIT)) tricks(level);
        if (has(ExtraGene.AXOLOTL_HEALING)) heal();
        if (has(ExtraGene.MIMICRY) && dino.getRandom().nextInt(500) == 0 && !dino.isDinoSleeping()) Parrot.imitateNearbyMobs(level, dino);
        if ((dino.tickCount + dino.getId()) % 20 == 0) {
            sunny = inSun();
            fluoresces = has(ExtraGene.GREEN_GLOW) && dino.isAlive() && com.ingen.ingengenes.block.UvLampBlock.near(level, BlockPos.containing(dino.getX(), dino.getY() + dino.getBbHeight() * 0.5D, dino.getZ()));
            second(level);
        }
        dino.showTrait(tuck | mood << 2 | (stillTicks > 60 ? 1 << 5 : 0) | (sliding ? 1 << 6 : 0) | (climate >= 1.0F ? 1 << 7 : climate <= -1.0F ? 1 << 8 : 0) | (sparks > 0 ? 1 << 9 : 0) | (punch > 0 ? 1 << 10 : 0) | (sunny ? 1 << 11 : 0) | (fluoresces ? 1 << 12 : 0) | (startedOver ? 1 << 13 : 0));
    }

    // ------------------------------------------------------------------ into the ground (ExtraGene.TUNNELLER)

    private static final int DIGS = 20;

    /** Earth, sand or gravel under all of it. */
    private boolean diggable() {
        if (!dino.onGround() || dino.isInWater() || dino.isPassenger() || dino.isVehicle() || dino.isHeld()) return false;
        double r = dino.getBbWidth() * 0.35D;
        for (int i = 0; i < 4; i++) if (!soft(dino.level().getBlockState(BlockPos.containing(dino.getX() + (i < 2 ? r : -r), dino.getY() - 0.2D, dino.getZ() + (i % 2 == 0 ? r : -r))))) return false;
        return true;
    }

    public static boolean soft(BlockState s) {
        return s.is(net.minecraft.tags.BlockTags.DIRT) || s.is(net.minecraft.tags.BlockTags.SAND) || s.is(Blocks.GRAVEL) || s.is(Blocks.CLAY);
    }

    private boolean night() {
        return !dino.level().isDay();
    }

    /** Down there its wounds close; it comes up when nobody is waiting for it, or in the morning. */
    private void under(ServerLevel level) {
        int t = ++underTicks;
        if (t < DIGS && t % 2 == 0) earth(level, 8);
        if (t % 40 == 0) dino.heal(Math.max(1.0F, dino.getMaxHealth() * 0.02F));
        if (t % 20 == 0 && !soft(level.getBlockState(BlockPos.containing(dino.getX(), dino.getY() - 0.2D, dino.getZ())))) tuckTicks = 0; // somebody took the ground away
        else if (tuckTicks == 0 && t < 2400 && (dino.isDinoSleeping() && night() || !level.getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(10.0D, 5.0D, 10.0D), this::waits).isEmpty())) tuckTicks = 60;
        else if (tuckTicks == 0 && dino.isDinoSleeping() && night()) tuckTicks = 200;
        if (tuckTicks == 0) earth(level, 24);
    }

    private boolean waits(LivingEntity e) {
        if (e == dino || !e.isAlive()) return false;
        if (e == dino.getLastHurtByMob()) return !(e instanceof Player p) || matters(p);
        return e instanceof net.minecraft.world.entity.monster.Monster || e instanceof BaseDinoEntity o && o.temperament().hunts() && o.getType() != dino.getType() && o.bodyMass() > dino.bodyMass() * 0.5D && !o.isDinoSleeping();
    }

    private void earth(ServerLevel level, int grains) {
        double w = dino.getBbWidth() * 0.4D;
        BlockState ground = level.getBlockState(BlockPos.containing(dino.getX(), dino.getY() - 0.2D, dino.getZ()));
        if (ground.isAir()) return;
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), dino.getX(), dino.getY() + 0.1D, dino.getZ(), (int) (grains * (1.0D + w)), w, 0.05D, w, 0.1D);
        dino.playSound(ground.getSoundType().getBreakSound(), 0.7F, 0.8F);
    }

    /** Is it running for something, or from something? */
    private boolean running() {
        return !dino.isDinoSleeping() && dino.getNavigation().isInProgress() && (dino.isAggressive() || dino.alarmTicks() > 0 || dino.expelledTicks() > 0);
    }

    private void sprint() {
        boolean cheetah = has(ExtraGene.CHEETAH_BURST);
        if (burstAgain > 0) burstAgain--;
        if (burst > 0) burst--;
        else if (burstAgain == 0 && running()) {
            burst = cheetah ? 80 : 100;
            burstAgain = cheetah ? 700 : 400;
        }
        boolean spent = cheetah && burst == 0 && burstAgain > 420; // ten seconds out of breath
        set(Attributes.MOVEMENT_SPEED, "burst", burst > 0 ? pace(cheetah ? 1.9D : 1.45D) : spent ? pace(0.75D) : 0.0D, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
    }

    private void hop() {
        if (!dino.onGround() || dino.isInWater() || !running() || dino.isHeld()) return;
        boolean kangaroo = has(ExtraGene.KANGAROO_HOP);
        if (!kangaroo && dino.tickCount % 30 != 0) return;
        var path = dino.getNavigation().getPath();
        if (path == null || path.isDone()) return;
        int near = path.getNextNodeIndex(); // it has flown past some of the way
        for (int i = near + 1; i < path.getNodeCount(); i++) if (path.getEntityPosAtNode(dino, i).distanceToSqr(dino.position()) <= path.getEntityPosAtNode(dino, near).distanceToSqr(dino.position())) near = i;
        if (near > path.getNextNodeIndex()) path.setNextNodeIndex(near);
        Vec3 way = path.getNextEntityPos(dino).subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D); // along the path: in the air it cannot steer
        for (int i = path.getNextNodeIndex() + 1; i < path.getNodeCount() && way.lengthSqr() < 16.0D; i++) way = path.getEntityPosAtNode(dino, i).subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        if (way.lengthSqr() < 4.0D) return;
        way = way.normalize();
        double run = 2.15D * dino.getSpeed() * dino.getSpeed(); // blocks a tick on the ground
        double flat = Mth.clamp(run * (kangaroo ? 1.9D : 2.3D), 0.3D, 1.5D);
        dino.setYRot((float) Math.toDegrees(Math.atan2(-way.x, way.z)));
        dino.setDeltaMovement(way.x * flat, kangaroo ? 0.38D : 0.55D, way.z * flat);
        dino.hasImpulse = true;
        if (!kangaroo) dino.playSound(SoundEvents.FROG_LONG_JUMP, 0.6F, 0.8F);
    }

    private void moves() {
        Vec3 now = dino.position();
        boolean still = before != null && now.distanceToSqr(before) < 1.0E-4D && dino.hurtTime == 0;
        before = now;
        stillTicks = still ? stillTicks + 1 : 0;
    }

    private void heal() {
        if (dino.tickCount % 40 == 0 && dino.getHealth() < dino.getMaxHealth()) dino.heal(Math.max(1.0F, dino.getMaxHealth() * 0.01F));
        if (dino.tickCount % 12000 == 0 && dino.scars() > 0) dino.setScars(dino.scars() - 1);
    }

    // ------------------------------------------------------------------ once a second

    private void second(ServerLevel level) {
        mood = !has(ExtraGene.MOOD_COLOURS) && !has(ExtraGene.LOOSE_QUILLS) && !has(ExtraGene.FEATHER_CREST) ? MOOD_CALM : dino.isInLove() ? MOOD_COURTING : dino.getTarget() != null ? MOOD_ANGRY : dino.alarmTicks() > 0 || dino.expelledTicks() > 0 || dino.hurtTime > 0 ? MOOD_AFRAID : MOOD_CALM;
        boolean day = level.isDay();
        if (has(ExtraGene.LONG_HEALTH) && ++lived % 1200 == 0 && days() <= 10) {
            float share = dino.getHealth() / dino.getMaxHealth();
            apply();
            dino.setHealth(share * dino.getMaxHealth());
        }
        if (has(ExtraGene.NO_AIR)) set(Attributes.MOVEMENT_SPEED, "torpor", breathless() ? pace(0.6D) : 0.0D, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
        if (has(ExtraGene.ALBINISM)) set(Attributes.FOLLOW_RANGE, "glare", day && level.canSeeSky(dino.blockPosition()) ? -0.5D : 0.0D, AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        if (has(ExtraGene.HEAT_SIGHT)) set(Attributes.FOLLOW_RANGE, "heat", day ? 0.0D : 0.5D, AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        if (has(ExtraGene.EAGLE_EYE)) set(Attributes.FOLLOW_RANGE, "eagle", day ? 1.0D : -0.2D, AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        if (has(ExtraGene.MOUNTAIN_BLOOD)) set(Attributes.MOVEMENT_SPEED, "height", dino.getY() >= 110.0D ? pace(1.25D) : 0.0D, AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        if (has(ExtraGene.HALF_SLEEP) && dino.isDinoSleeping()) openEye(level);
        if (has(ExtraGene.ELEPHANT_MEMORY) && !grudges.isEmpty()) remember(level);
        if (has(ExtraGene.TUNNELLER) && tuck == TUCK_NONE && tuckAgain == 0 && dino.isDinoSleeping() && night() && diggable()) tuck(TUCK_EARTH, 400); // the night in its burrow
        if (has(ExtraGene.PAIR_BOND)) set(Attributes.ATTACK_DAMAGE, "mate", dino.cornered() && dino.bond().mate() != null ? 0.4D : 0.0D, AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        if (has(ExtraGene.SENTINEL)) watch();
        if (has(ExtraGene.WIDE_SIGHT)) behind(level);
        if (has(ExtraGene.WATER_SENSE)) ripples(level);
        if (has(ExtraGene.ECHOLOCATION) || has(ExtraGene.OWL_HEARING) || has(ExtraGene.HEAT_SIGHT)) sense(level);
        if (day && has(ExtraGene.EAGLE_EYE) && dino.tickCount % 40 < 20) farSight(level);
        if (has(ExtraGene.INFRASOUND) && dino.tickCount % 2400 < 20 && dino.temperament().groupLiving() && dino.growth() >= 0.8F && !dino.isDinoSleeping() && DinoSenses.mates(dino, 24.0D).isEmpty()) rumble();
        if (has(ExtraGene.HIBERNATION)) winter();
        if (has(ExtraGene.RNA_EDITING)) acclimatize(level);
        if (has(ExtraGene.UNBEARABLE_SMELL) && dino.level().getEntitiesOfClass(Mob.class, dino.getBoundingBox().inflate(4.0D, 2.0D, 4.0D), m -> m.getTarget() == dino && m != dino.getTarget()).stream().anyMatch(Stench::smells)) reek();
        if (torn) regrow(level);
        if (has(ExtraGene.VIRGIN_BIRTH)) alone(level);
        if (has(ExtraGene.FEATHER_CREST)) charm(level);
        if (has(ExtraGene.INNER_COMPASS) && nest == null && dino.onGround()) nest = dino.blockPosition();
        if (has(ExtraGene.SEX_CHANGE) && dino.tickCount % 1200 < 20) change(level);
    }

    /** New heart muscle, without a scar: ten seconds after the last blow it begins, and in forty the animal is whole again. */
    private void regrow(ServerLevel level) {
        if (!dino.isAlive() || dino.tickCount - struckAt < 200 || level.getGameTime() < heartAgain) return;
        dino.heal(dino.getMaxHealth() * 0.025F);
        level.sendParticles(ParticleTypes.HEART, dino.getX(), dino.getY() + dino.getBbHeight() * 0.7D, dino.getZ(), 2, dino.getBbWidth() * 0.4D, dino.getBbHeight() * 0.2D, dino.getBbWidth() * 0.4D, 0.0D);
        if (dino.tickCount % 40 < 20) dino.playSound(net.minecraft.sounds.SoundEvents.WARDEN_HEARTBEAT, 0.5F, 1.4F);
        if (dino.getHealth() < dino.getMaxHealth()) return;
        torn = false;
        heartAgain = level.getGameTime() + 24000L;
        dino.setScars(0);
    }

    /** One half of the brain is awake: it hears whoever comes close. */
    private void openEye(ServerLevel level) {
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(12.0D, 6.0D, 12.0D), e -> e != dino && e.isAlive() && (matters(e) || DinoSenses.predators(dino, 12.0D).contains(e)))) {
            dino.setDinoSleeping(false);
            dino.getLookControl().setLookAt(e, 60.0F, 60.0F);
            if (e instanceof BaseDinoEntity) dino.alarm(e.position(), 60);
            return;
        }
    }

    private static boolean matters(LivingEntity e) {
        return e instanceof Player p && !p.isCreative() && !p.isSpectator();
    }

    private void remember(ServerLevel level) {
        long now = level.getGameTime();
        grudges.values().removeIf(t -> now - t > REMEMBERS);
        if (dino.isDinoSleeping() || dino.getTarget() != null || dino.growth() < 0.5F) return;
        for (Player p : level.getEntitiesOfClass(Player.class, dino.getBoundingBox().inflate(20.0D, 8.0D, 20.0D), p -> matters(p) && grudges.containsKey(p.getUUID()) && dino.hasLineOfSight(p))) {
            if (dino.temperament().defense() == DinoTemperament.Defense.FLEE && !has(ExtraGene.FEARLESS)) dino.alarm(p.position(), 60);
            else {
                dino.setLastHurtByMob(p); // it goes for them as if they had just struck: resting from the last fight holds nobody back
                dino.setTarget(p);
            }
            return;
        }
    }

    /** Stands guard for the others: whoever hunts one of them is called out long before they see it. */
    private void watch() {
        if (dino.isDinoSleeping() || dino.getTarget() != null || dino.growth() < 0.5F) return;
        List<BaseDinoEntity> group = DinoSenses.mates(dino, 24.0D);
        if (group.isEmpty()) return;
        for (BaseDinoEntity hunter : DinoSenses.predators(dino, 40.0D)) {
            if (hunter.getTarget() == null || !dino.getSensing().hasLineOfSight(hunter)) continue;
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            dino.callSound();
            dino.alarm(hunter.position(), 80);
            for (BaseDinoEntity mate : group) mate.alarm(hunter.position(), 80);
            return;
        }
    }

    /** Eyes on the sides of the head: nobody comes from behind unseen. */
    private void behind(ServerLevel level) {
        for (Mob m : level.getEntitiesOfClass(Mob.class, dino.getBoundingBox().inflate(24.0D, 8.0D, 24.0D), m -> m.getTarget() == dino && m.isAlive())) {
            notice(m);
            return;
        }
    }

    /** It knows of an enemy: runs, or turns round to it. */
    private void notice(LivingEntity e) {
        if (dino.isDinoSleeping()) dino.setDinoSleeping(false);
        dino.getLookControl().setLookAt(e, 60.0F, 60.0F);
        if (dino.temperament().defense() == DinoTemperament.Defense.FLEE && !has(ExtraGene.FEARLESS) || dino.growth() < 0.5F) dino.alarm(e.position(), 60);
        else if (dino.getTarget() == null) dino.setTarget(e);
    }

    /** Pressure organs along the jaw: whoever steps into the water close by is noticed at once. */
    private void ripples(ServerLevel level) {
        Set<Integer> now = new HashSet<>();
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(18.0D, 8.0D, 18.0D), e -> e != dino && e.isAlive() && e.isInWater())) {
            now.add(e.getId());
            if (!wet.contains(e.getId())) found(e);
        }
        wet = now;
    }

    /** Ears, echoes and the warmth of a body need no light, and the first two no open view either. */
    private void sense(ServerLevel level) {
        if (dino.isDinoSleeping() || dino.getTarget() != null) return;
        boolean dark = level.getMaxLocalRawBrightness(dino.blockPosition()) < 8;
        boolean echo = has(ExtraGene.ECHOLOCATION) && dark, ears = has(ExtraGene.OWL_HEARING), heat = has(ExtraGene.HEAT_SIGHT);
        LivingEntity best = null;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(28.0D, 10.0D, 28.0D), e -> e != dino && e.isAlive() && e.getType() != dino.getType() && !e.isSpectator())) {
            boolean heard = ears && !e.isSteppingCarefully() && e.getKnownMovement().horizontalDistanceSqr() > 1.0E-3D;
            boolean warm = heat && !e.getType().is(EntityTypeTags.UNDEAD) && dino.distanceToSqr(e) < 576.0D && dino.hasLineOfSight(e);
            if (!(echo || heard || warm)) continue;
            if (best == null || dino.distanceToSqr(e) < dino.distanceToSqr(best)) if (interests(e)) best = e;
        }
        if (best != null) found(best);
    }

    /** The eyes of an eagle: by day it makes out prey, or a hunter on the prowl, 80 blocks away. Nothing may stand in between, and it sees worse than others at night. */
    private void farSight(ServerLevel level) {
        if (dino.isDinoSleeping() || dino.getTarget() != null) return;
        List<BaseDinoEntity> hunters = DinoSenses.predators(dino, 80.0D);
        LivingEntity best = null;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(80.0D, 32.0D, 80.0D), e -> e != dino && e.isAlive() && e.getType() != dino.getType() && !e.isSpectator()))
            if ((best == null || dino.distanceToSqr(e) < dino.distanceToSqr(best)) && (prey(e) || e instanceof BaseDinoEntity o && o.getTarget() != null && hunters.contains(o)) && dino.hasLineOfSight(e)) best = e;
        if (best == null) return;
        if (prey(best)) dino.setTarget(best);
        else if (dino.distanceToSqr(best) < 1600.0D) notice((BaseDinoEntity) best);
        else dino.getLookControl().setLookAt(best, 40.0F, 40.0F);
    }

    private boolean prey(LivingEntity e) {
        return dino.temperament().hunts() && dino.growth() >= 0.35F && dino.huntCooldown() <= 0 && (dino.hungry() || dino.huntsForYoung()) && DinoSenses.isPrey(dino, e);
    }

    private boolean interests(LivingEntity e) {
        return prey(e) || e instanceof BaseDinoEntity o && o.getTarget() != null && DinoSenses.predators(dino, 28.0D).contains(o);
    }

    private void found(LivingEntity e) {
        if (prey(e)) {
            if (dino.getTarget() == null && !dino.isDinoSleeping()) dino.setTarget(e);
        } else if (e instanceof BaseDinoEntity o && o.getTarget() != null && DinoSenses.predators(dino, 28.0D).contains(o)) notice(o);
        else if (!dino.isDinoSleeping()) dino.getLookControl().setLookAt(e, 40.0F, 40.0F);
    }

    /** A call too low for us, but the herd hears it far away and comes. */
    private void rumble() {
        dino.playSound(SoundEvents.WARDEN_HEARTBEAT, 2.0F, 0.5F);
        dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
        for (BaseDinoEntity mate : DinoSenses.mates(dino, 160.0D)) if (mate.getTarget() == null && mate.growth() >= 0.5F && mate.alarmTicks() <= 0) mate.callTo(dino.blockPosition(), 1200);
    }

    @Nullable
    public BlockPos nest() { return has(ExtraGene.INNER_COMPASS) ? nest : null; }

    /** Shown a compass: the needle now points to its nest. Sneaking: its nest is here from now on. */
    void compass(net.minecraft.world.entity.player.Player player, net.minecraft.world.item.ItemStack stack) {
        if (nest == null || player.isSecondaryUseActive()) {
            nest = dino.blockPosition();
            dino.level().playSound(null, nest, SoundEvents.LODESTONE_COMPASS_LOCK, dino.getSoundSource(), 1.0F, 0.8F);
            player.displayClientMessage(net.minecraft.network.chat.Component.translatable("message.ingen_genes.compass.nest", dino.getDisplayName()), true);
            return;
        }
        net.minecraft.world.item.ItemStack one = new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.COMPASS);
        one.set(net.minecraft.core.component.DataComponents.LODESTONE_TRACKER, new net.minecraft.world.item.component.LodestoneTracker(java.util.Optional.of(net.minecraft.core.GlobalPos.of(dino.level().dimension(), nest)), false));
        one.set(net.minecraft.core.component.DataComponents.CUSTOM_NAME, net.minecraft.network.chat.Component.translatable("message.ingen_genes.compass.name", dino.getDisplayName()).withStyle(s -> s.withItalic(false)));
        stack.shrink(1);
        if (!player.getInventory().add(one)) player.drop(one, false);
        dino.level().playSound(null, player.blockPosition(), SoundEvents.LODESTONE_COMPASS_LOCK, dino.getSoundSource(), 1.0F, 1.2F);
        player.displayClientMessage(net.minecraft.network.chat.Component.translatable("message.ingen_genes.compass.points", dino.getDisplayName(), (int) Math.sqrt(nest.distSqr(dino.blockPosition()))), true);
    }

    private long charmAgain;

    /** In love and nobody there: after a while the egg does without a father. Only males come out of it. */
    private void alone(ServerLevel level) {
        if (dino.isMale() || dino.growth() < 1.0F || !dino.isInLove() || DinoSenses.mates(dino, 32.0D).stream().anyMatch(BaseDinoEntity::isMale)) {
            courting = 0;
            return;
        }
        if (++courting < 20) return;
        courting = 0;
        dino.layAlone(level);
    }

    /** With the crest of a pigeon it finds a mate by itself, once a day, without anybody feeding the two; not while the herd is large. */
    private void charm(ServerLevel level) {
        if (level.getGameTime() < charmAgain || dino.hunger() > 60.0F || !free(dino) || dino.getRandom().nextInt(10) != 0) return;
        List<BaseDinoEntity> herd = DinoSenses.mates(dino, 24.0D);
        if (herd.size() >= 7) return;
        for (BaseDinoEntity m : herd) {
            if (m.isMale() == dino.isMale() || !free(m)) continue;
            charmAgain = level.getGameTime() + 24000L;
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            dino.setInLove(null);
            m.setInLove(null);
            return;
        }
    }

    private static boolean free(BaseDinoEntity d) {
        return d.growth() >= 1.0F && d.getAge() == 0 && !d.isInLove() && !d.isDinoSleeping() && d.getTarget() == null && d.alarmTicks() <= 0;
    }

    /** The biggest one of a group that lacks one sex becomes it, as the clownfish do. */
    private void change(ServerLevel level) {
        List<BaseDinoEntity> group = DinoSenses.mates(dino, 48.0D);
        group.removeIf(m -> m.growth() < 1.0F);
        boolean needed = dino.growth() >= 1.0F && !group.isEmpty() && group.stream().allMatch(m -> m.isMale() == dino.isMale() && m.dominance() <= dino.dominance());
        lonelyChecks = needed ? lonelyChecks + 1 : 0;
        if (lonelyChecks < 5) return;
        lonelyChecks = 0;
        dino.changeSex();
        level.sendParticles(ParticleTypes.HAPPY_VILLAGER, dino.getX(), dino.getY() + dino.getBbHeight() * 0.7D, dino.getZ(), 16, dino.getBbWidth() * 0.5D, 0.4D, dino.getBbWidth() * 0.5D, 0.0D);
    }

    // ------------------------------------------------------------------ being hurt

    private boolean physical(DamageSource source) {
        return source.getEntity() != null && !source.is(DamageTypeTags.BYPASSES_ARMOR);
    }

    /** What is left of a blow. */
    float soften(DamageSource source, float amount) {
        if (has(ExtraGene.ELECTRIC_SHOCK) && (Shock.is(source) || source.is(DamageTypeTags.IS_LIGHTNING))) { // fills its organs
            chargeAgain = 0;
            sparks = 20;
            return 0.0F;
        }
        if (!physical(source)) return amount;
        boolean shot = source.is(DamageTypeTags.IS_PROJECTILE);
        if (tuck == TUCK_BALL) amount *= 0.12F;
        else if (tuck == TUCK_SHELL) amount *= 0.2F;
        if (has(ExtraGene.THICK_HIDE)) {
            if (shot) amount *= 0.5F;
            else if (mass(source.getEntity()) < dino.bodyMass() * 0.25D) amount *= 0.6F;
        }
        if (has(ExtraGene.KERATIN_SCALES) && !shot) amount *= 0.75F;
        return amount;
    }

    private static double mass(Entity e) {
        return e instanceof BaseDinoEntity d ? d.bodyMass() : 130.0D * e.getBbWidth() * e.getBbWidth() * e.getBbHeight();
    }

    void hurt(DamageSource source, float amount) {
        LivingEntity by = source.getEntity() instanceof LivingEntity e ? e : null;
        float left = dino.getHealth() / Math.max(1.0F, dino.getMaxHealth());
        struckAt = dino.tickCount;
        if (has(ExtraGene.HEART_REGROWTH) && dino.isAlive() && left <= 0.2F) torn = true;
        if (by == null) return;
        if (by instanceof Player p && matters(p)) {
            if (has(ExtraGene.ELEPHANT_MEMORY)) grudges.put(p.getUUID(), dino.level().getGameTime());
            if (p.getUUID().equals(friend)) friend = null;
        }
        if (has(ExtraGene.ELECTRIC_SHOCK) && chargeAgain == 0 && dino.isAlive() && dino.distanceTo(by) < dino.getBbWidth() + by.getBbWidth() + (dino.isInWater() ? 7.0D : 2.5D)) discharge(by);
        boolean bitten = source.getDirectEntity() == by && !(by instanceof Player);
        if (bitten && has(ExtraGene.TOXIC_FLESH)) poison(by);
        if (has(ExtraGene.POISON_SKIN)) SkinPoison.struck(dino, source, 1);
        if (has(ExtraGene.LOOSE_QUILLS) && dino.growth() >= 0.3F && source.getDirectEntity() == by && !source.is(net.minecraft.world.damagesource.DamageTypes.THORNS) && Quills.touches(by)) Quills.prick(dino, by, Mth.clamp(amount * 0.4F, 2.0F, 10.0F));
        boolean chasing = dino.temperament().hunts() && dino.getTarget() == by && left > 0.4F;
        if (tuckAgain == 0 && dino.onGround() && !dino.isHeld()) {
            if (has(ExtraGene.TUNNELLER) && left < 0.7F && !chasing && dino.isAlive() && diggable()) tuck(TUCK_EARTH, 200);
            else
            if (has(ExtraGene.BALL) && left < 0.5F) tuck(TUCK_BALL, 140);
            else if (has(ExtraGene.SHELL) && left < 0.8F) tuck(TUCK_SHELL, 80);
        }
        if (has(ExtraGene.DROP_TAIL) && tailless == 0 && left < 0.35F && dino.isAlive()) dropTail(by);
        if (has(ExtraGene.INFRASOUND) && dino.tickCount % 3 == 0) rumble();
        boolean winning = dino.temperament().hunts() && dino.getTarget() == by && left > 0.5F; // no hunter drives away its own prey
        if (has(ExtraGene.UNBEARABLE_SMELL) && !winning && Stench.smells(by) && !(by instanceof Player p && !matters(p))) reek();
        if (has(ExtraGene.FEARLESS) && dino.growth() >= 0.5F && !(by instanceof Player p && !matters(p))) dino.standsUp(by, 400);
    }

    /** The hunters that had it as a target have just lost it. */
    boolean reeks() {
        return stench != null && stench.unwanted();
    }

    /** The musk of the skunk, from the root of the tail: a cloud as wide as the animal is big. Hunters lose their appetite and leave. */
    private void reek() {
        if (stench == null) stench = new Stench(dino, 600);
        if (!stench.ready() || dino.growth() < 0.2F || !dino.isAlive()) return;
        dino.setDinoSleeping(false);
        double w = dino.getBbWidth();
        stench.spray(dino.position().add(0.0D, dino.getBbHeight() * 0.5D, 0.0D), null, 4.0D + w * 1.2D);
        if (dino.getTarget() != null && !dino.temperament().hunts()) dino.setTarget(null);
    }

    /** Whoever eats of it, or bites it, has the poison of the pufferfish in its mouth. */
    public static void poison(LivingEntity e) {
        e.addEffect(new MobEffectInstance(MobEffects.POISON, 140, 1));
        e.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 140, 0));
    }

    private void tuck(int how, int ticks) {
        tuck = how;
        underTicks = 0;
        tuckTicks = ticks;
        if (how == TUCK_NONE) {
            tuckAgain = 300;
            return;
        }
        tuckYaw = dino.yBodyRot;
        dino.getNavigation().stop();
        dino.setTarget(null);
        dino.playSound(how == TUCK_BALL ? SoundEvents.ARMADILLO_ROLL : how == TUCK_EARTH ? SoundEvents.ROOTED_DIRT_BREAK : SoundEvents.TURTLE_EGG_CRACK, 1.0F, 0.7F);
        for (Mob m : dino.level().getEntitiesOfClass(Mob.class, dino.getBoundingBox().inflate(12.0D), m -> m.getTarget() == dino)) { // nothing to bite on
            if (how != TUCK_SHELL || m.getRandom().nextInt(3) == 0) {
                m.setTarget(null);
                m.setLastHurtByMob(null);
                if (m instanceof BaseDinoEntity d) d.setHuntCooldown(300);
            }
        }
    }

    public boolean tucked() {
        return tuck != TUCK_NONE;
    }

    /** The tail stays behind and wriggles, and the hunter looks at the wrong end. */
    private void dropTail(LivingEntity by) {
        tailless = TAIL_GROWS;
        dino.showTail(0.0F);
        dino.playSound(SoundEvents.SLIME_SQUISH, 1.0F, 0.7F);
        if (dino.level() instanceof ServerLevel level) {
            Vec3 tail = dino.position().subtract(Vec3.directionFromRotation(0.0F, dino.yBodyRot).scale(dino.getBbWidth())).add(0.0D, dino.getBbHeight() * 0.4D, 0.0D);
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.REDSTONE_BLOCK.defaultBlockState()), tail.x, tail.y, tail.z, 24, 0.3D, 0.2D, 0.3D, 0.1D);
            if (level.getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT)) level.addFreshEntity(new ItemEntity(level, tail.x, tail.y, tail.z, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.BEEF, Mth.clamp((int) (dino.getBbWidth() * 1.5D), 1, 6))));
        }
        if (by instanceof Mob m) {
            m.setTarget(null);
            m.setLastHurtByMob(null);
            m.getNavigation().stop();
            if (m instanceof BaseDinoEntity d) {
                d.setHuntCooldown(600);
                d.feed(20.0F);
            }
        }
        dino.setTarget(null);
        dino.expel(by.position(), 200);
        dino.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 200, 0, false, false));
    }

    /** False for what this body does not take in at all. */
    boolean takes(MobEffectInstance effect) {
        if (has(ExtraGene.SLEEPLESS) && (effect.is(MobEffects.BLINDNESS) || effect.is(MobEffects.DARKNESS))) return false; // it does not go by its eyes
        if (has(ExtraGene.SHARK_TEETH) && effect.is(MobEffects.WEAKNESS)) return false; // nothing takes the edge off its bite
        return !(has(ExtraGene.BAT_IMMUNITY) && (effect.is(MobEffects.POISON) || effect.is(MobEffects.WITHER) || effect.is(MobEffects.HUNGER) || effect.is(MobEffects.CONFUSION)));
    }

    /** Loose skin and a tough blood: poisons are over sooner. */
    MobEffectInstance weaken(MobEffectInstance effect) {
        if (!has(ExtraGene.LOOSE_SKIN) || effect.getEffect().value().isBeneficial()) return effect;
        return new MobEffectInstance(effect.getEffect(), Math.max(1, effect.getDuration() / 3), effect.getAmplifier(), effect.isAmbient(), effect.isVisible(), effect.showIcon());
    }

    // ------------------------------------------------------------------ its own bite

    void bit(LivingEntity target) {
        if (has(ExtraGene.RAM) && stunAgain == 0) {
            stunAgain = 100;
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 30, 5, false, false), dino);
            dino.playSound(SoundEvents.GOAT_RAM_IMPACT, 1.0F, 0.9F);
        }
        if (has(ExtraGene.BLEEDING_BITE)) bleed(target, 200);
        if (has(ExtraGene.ELECTRIC_SHOCK) && chargeAgain == 0) discharge(target);
        if (has(ExtraGene.CLUB_STRIKE) && punchAgain == 0) club(target);
        if (has(ExtraGene.SHARK_TEETH)) teeth(target);
        if (has(ExtraGene.BLOOD_VENOM)) {
            bleed(target, 400);
            target.addEffect(new MobEffectInstance(MobEffects.POISON, 100, 0), dino);
        }
        if (has(ExtraGene.NUMBING_VENOM)) {
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 140, 2), dino);
            target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 140, 1), dino);
        }
        if (has(ExtraGene.LEGLESS) && gripAgain == 0) { // a coil round the prey
            gripAgain = 100;
            grip(target, 45);
        }
        if (has(ExtraGene.CROCODILE_BITE) && gripAgain == 0) {
            gripAgain = 120;
            grip(target, 30);
        }
    }

    /** All its electric organs at once: on land it runs through whoever touches it, in the water through everybody around. */
    private void discharge(LivingEntity target) {
        if (dino.growth() < 0.15F || target instanceof Player p && !matters(p)) return;
        chargeAgain = 160;
        sparks = 16;
        float w = dino.getBbWidth();
        Shock.discharge(dino, target, 4.0D + w * 1.5D, Math.min(10.0F, 2.0F + w * 2.0F), 40, e -> e instanceof BaseDinoEntity d && d.speciesId().equals(dino.speciesId()) || e instanceof Player && e != target);
    }

    /** Both clubs at once, right after its bite: a second wound, and whoever is not much heavier than it reels for two seconds. */
    private void club(LivingEntity target) {
        if (dino.growth() < 0.15F) return;
        punch = 5;
        punchAgain = 60;
        double heavy = mass(target) / Math.max(1.0D, dino.bodyMass());
        Smash.blow(dino, target, (float) dino.getAttributeValue(Attributes.ATTACK_DAMAGE) * 0.35F, heavy > 4.0D ? 0 : heavy > 1.5D ? 20 : 45);
    }

    /** Glass or ice between it and its enemy, or in front of its rider: one blow and the way is free. At peace it leaves its pen alone. */
    private void breakOut(ServerLevel level) {
        LivingEntity foe = dino.getTarget();
        boolean ridden = dino.getControllingPassenger() instanceof Player;
        if (!ridden && (foe == null || !foe.isAlive()) || dino.growth() < 0.3F || dino.isDinoSleeping() || !dino.horizontalCollision && (ridden || dino.hasLineOfSight(foe))) return;
        if (!level.getGameRules().getBoolean(net.minecraft.world.level.GameRules.RULE_MOBGRIEFING)) return;
        net.minecraft.world.phys.Vec3 way = ridden ? net.minecraft.world.phys.Vec3.directionFromRotation(0.0F, dino.getYRot()) : foe.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D).normalize();
        net.minecraft.world.phys.AABB front = dino.getBoundingBox().deflate(0.1D).expandTowards(way.scale(1.3D));
        int n = 0;
        for (net.minecraft.core.BlockPos p : net.minecraft.core.BlockPos.betweenClosed(net.minecraft.core.BlockPos.containing(front.minX, front.minY + 0.2D, front.minZ), net.minecraft.core.BlockPos.containing(front.maxX, front.maxY, front.maxZ))) {
            if (!level.getBlockState(p).is(Smash.BRITTLE)) continue;
            if (n++ == 0) Smash.burst(level, p.getCenter(), dino.isInWater(), 0.4D);
            Smash.shatter(level, p.immutable(), dino);
        }
        if (n == 0) return;
        punch = 5;
        punchAgain = 25;
    }

    /** Always sharp: armour takes only half as much off the bite. One time in four a tooth breaks and stays in the wound; the next one has moved up before the next bite. */
    private void teeth(LivingEntity target) {
        double full = dino.getAttributeValue(Attributes.ATTACK_DAMAGE), armour = Math.min(20.0D, target.getArmorValue());
        float more = (float) (full * armour / 25.0D * 0.5D);
        boolean stuck = dino.getRandom().nextInt(4) == 0;
        if (stuck) {
            more += (float) (full * 0.15D);
            bleed(target, 160);
            if (dino.level() instanceof ServerLevel level) level.sendParticles(new net.minecraft.core.particles.ItemParticleOption(net.minecraft.core.particles.ParticleTypes.ITEM, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.BONE_MEAL)), target.getX(), target.getY() + target.getBbHeight() * 0.6D, target.getZ(), 6, 0.2D, 0.2D, 0.2D, 0.05D);
            dino.playSound(SoundEvents.TURTLE_EGG_CRACK, 0.7F, 1.5F);
        }
        if (more < 0.5F || !target.isAlive()) return;
        target.invulnerableTime = 0;
        target.hurt(dino.damageSources().magic(), more);
    }

    private void bleed(LivingEntity target, int ticks) {
        if (BleedingEffect.canBleed(target)) target.addEffect(new MobEffectInstance(BuiltInRegistries.MOB_EFFECT.wrapAsHolder(ModRegistries.BLEEDING.get()), ticks, 0), dino);
    }

    /** Held for a moment: by the jaws, or in a web. One with a loose skin (ExtraGene.LOOSE_SKIN) turns out of it. */
    private void grip(LivingEntity target, int ticks) {
        if (target instanceof BaseDinoEntity d) {
            if (d.hasGene(ExtraGene.LOOSE_SKIN)) return;
            if (d.bodyMass() < dino.bodyMass() * 1.5D) d.hold(ticks);
        }
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, ticks, 6, false, false), dino);
        target.setDeltaMovement(Vec3.ZERO);
        target.hurtMarked = true;
    }

    /** A ball of silk hits the target: it sticks, and where there is room a web is left for a while (DinoGeneGoals.Shoot). */
    public void web(LivingEntity target) {
        grip(target, 80);
        if (!(dino.level() instanceof ServerLevel level) || !level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return;
        BlockPos at = target.blockPosition();
        if (level.getBlockState(at).canBeReplaced() && level.getFluidState(at).isEmpty()) {
            level.setBlockAndUpdate(at, Blocks.COBWEB.defaultBlockState());
            webs.put(at.immutable(), level.getGameTime() + 160L);
        }
    }

    private void unravel(ServerLevel level) {
        webs.entrySet().removeIf(e -> {
            if (level.getGameTime() < e.getValue()) return false;
            if (level.isLoaded(e.getKey()) && level.getBlockState(e.getKey()).is(Blocks.COBWEB)) level.destroyBlock(e.getKey(), false);
            return true;
        });
    }

    // ------------------------------------------------------------------ mind

    /** Fed by hand: a tame one goes with that player for a while, and an old quarrel is forgotten. */
    void fedBy(Player player) {
        grudges.remove(player.getUUID());
        if (has(ExtraGene.CROW_WIT)) lessons = Math.min(9, lessons + 1);
        if (!has(ExtraGene.DOG_TAMENESS) && !has(ExtraGene.CROW_WIT)) return;
        friend = player.getUUID();
        friendUntil = dino.level().getGameTime() + 6000L;
        dino.level().broadcastEntityEvent(dino, (byte) 18);
    }

    /** The player it trusts, while it is around. */
    @Nullable
    public Player friend() {
        if (friend == null || dino.level().getGameTime() > friendUntil) return null;
        Player p = dino.level().getPlayerByUUID(friend);
        return p != null && p.isAlive() && dino.distanceToSqr(p) < 1024.0D ? p : null;
    }

    /** Hand feedings it learned from: each third one adds a trick. */
    private int lessons;
    private int trickAgain, trickEnds, nextTrick;
    private boolean asked;

    /** A player with its food in the hand sneaks once: it does the next of the tricks it knows (call, lie down, dance). */
    private void tricks(ServerLevel level) {
        if (trickEnds > 0 && --trickEnds == 0 && dino.dinoAction() == DinoAnimations.ACT_REST) dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (trickEnds > 0) dino.getNavigation().stop();
        if (trickAgain > 0) trickAgain--;
        Player p = dino.tickCount % 2 != 0 ? null : level.getNearestPlayer(dino, 6.0D + dino.getBbWidth());
        if (dino.tickCount % 2 != 0) return;
        boolean asks = p != null && p.isShiftKeyDown() && (dino.isFood(p.getMainHandItem()) || dino.isFood(p.getOffhandItem()));
        boolean now = asks && !asked;
        asked = asks;
        if (!now || trickAgain > 0 || lessons == 0 || dino.isDinoSleeping() || dino.getTarget() != null || dino.alarmTicks() > 0) return;
        int known = 1 + Math.min(2, lessons / 3);
        trickAgain = 40;
        dino.getNavigation().stop();
        dino.getLookControl().setLookAt(p, 60.0F, 40.0F);
        switch (nextTrick++ % known) {
            case 0 -> {
                dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
                dino.playAmbientSound();
            }
            case 1 -> {
                dino.setDinoAction(DinoAnimations.ACT_REST);
                trickEnds = 80;
            }
            default -> dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.PLAY);
        }
        level.sendParticles(ParticleTypes.HAPPY_VILLAGER, dino.getX(), dino.getY() + dino.getBbHeight(), dino.getZ(), 8, dino.getBbWidth() * 0.4D, 0.3D, dino.getBbWidth() * 0.4D, 0.0D);
    }

    /** It never goes for that one, whatever happened. */
    boolean spares(LivingEntity target) {
        return has(ExtraGene.DOG_TAMENESS) && target instanceof Player p && (p.getUUID().equals(friend) || dino.getLastHurtByMob() != p);
    }

    /** Tells the others where the food is, as a bee does. */
    void ate() {
        if (!has(ExtraGene.BEE_DANCE) || !(dino.level() instanceof ServerLevel level)) return;
        boolean told = false;
        for (BaseDinoEntity mate : DinoSenses.mates(dino, 48.0D)) {
            if (mate.hunger() < 30.0F || mate.getTarget() != null || mate.distanceToSqr(dino) < 64.0D) continue;
            mate.callTo(dino.blockPosition(), 400);
            told = true;
        }
        if (!told) return;
        dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.PLAY);
        level.sendParticles(ParticleTypes.NOTE, dino.getX(), dino.getY() + dino.getBbHeight() + 0.3D, dino.getZ(), 5, 0.4D, 0.2D, 0.4D, 1.0D);
    }

    /** A scare runs through the whole group at once. */
    void scared(Vec3 from, int ticks) {
        if (!has(ExtraGene.HERD_INSTINCT)) return;
        for (BaseDinoEntity mate : DinoSenses.mates(dino, 32.0D)) if (mate.alarmTicks() < ticks - 10) mate.alarm(from, ticks);
    }

    // ------------------------------------------------------------------ not being seen

    /** The coat fits the place: a hunter has to come close, unless it goes by the nose, the ears or the warmth. */
    boolean blendsIn(BaseDinoEntity hunter) {
        if (hunter.hasGene(ExtraGene.HEAT_SIGHT) || hunter.hasGene(ExtraGene.ECHOLOCATION) || hunter.hasGene(ExtraGene.DRAGON_NOSE)) return false;
        double d = dino.distanceToSqr(hunter);
        if (d < 36.0D || dino.isAggressive()) return false;
        if (has(ExtraGene.LIVING_CAMOUFLAGE) && stillTicks > 60) return true;
        if (has(ExtraGene.GLASS_BODY) && (dino.isDinoSleeping() || stillTicks > 60)) return true;
        if (has(ExtraGene.LEGLESS)) return true; // flat on the ground it is hardly to be seen from more than six blocks away
        if (d < 144.0D) return false;
        Holder<Biome> biome = dino.level().getBiome(dino.blockPosition());
        return has(ExtraGene.ROSETTES) && (biome.is(BiomeTags.IS_FOREST) || biome.is(BiomeTags.IS_JUNGLE) || biome.is(BiomeTags.IS_TAIGA))
                || has(ExtraGene.STRIPES) && (biome.is(BiomeTags.IS_JUNGLE) || biome.is(BiomeTags.IS_SAVANNA))
                || has(ExtraGene.WINTER_COAT) && snowy(dino);
    }

    /** Snow under the feet, or a place where it snows: there the winter coat is white. */
    public static boolean snowy(BaseDinoEntity dino) {
        Level level = dino.level();
        BlockPos pos = dino.blockPosition();
        BlockState ground = level.getBlockState(pos), below = level.getBlockState(pos.below());
        return ground.is(Blocks.SNOW) || below.is(Blocks.SNOW_BLOCK) || below.is(Blocks.SNOW) || level.getBiome(pos).value().coldEnoughToSnow(pos) && level.getBrightness(LightLayer.SKY, pos) > 0;
    }

    // ------------------------------------------------------------------ saved

    void save(CompoundTag tag) {
        CompoundTag t = new CompoundTag();
        if (tailless > 0) t.putInt("Tailless", tailless);
        if (winterAgain > 0L) {
            t.putLong("WinterUntil", winterUntil);
            t.putLong("WinterAgain", winterAgain);
        }
        if (lessons > 0) t.putInt("Lessons", lessons);
        if (torn) t.putBoolean("Torn", true);
        if (startedOver) t.putBoolean("StartedOver", true);
        if (heartAgain > 0L) t.putLong("HeartAgain", heartAgain);
        if (climate != 0.0F) t.putFloat("Climate", climate);
        if (lived > 0) t.putInt("Lived", lived);
        if (nest != null) t.putLong("Nest", nest.asLong());
        if (friend != null) {
            t.putUUID("Friend", friend);
            t.putLong("FriendUntil", friendUntil);
        }
        if (!grudges.isEmpty()) {
            CompoundTag g = new CompoundTag();
            grudges.forEach((id, when) -> g.putLong(id.toString(), when));
            t.put("Grudges", g);
        }
        if (!webs.isEmpty()) t.put("Webs", new LongArrayTag(webs.keySet().stream().mapToLong(BlockPos::asLong).toArray()));
        if (!t.isEmpty()) tag.put("InGenTraits", t);
    }

    void load(CompoundTag tag) {
        CompoundTag t = tag.getCompound("InGenTraits");
        tailless = t.getInt("Tailless");
        dino.showTail(1.0F - tailless / (float) TAIL_GROWS);
        lessons = t.getInt("Lessons");
        climate = t.getFloat("Climate");
        startedOver = t.getBoolean("StartedOver");
        torn = t.getBoolean("Torn") && has(ExtraGene.HEART_REGROWTH);
        heartAgain = t.getLong("HeartAgain");
        lived = t.getInt("Lived");
        if (lived >= 1200) apply();
        if (t.contains("Nest")) nest = BlockPos.of(t.getLong("Nest"));
        winterUntil = t.getLong("WinterUntil");
        winterAgain = t.getLong("WinterAgain");
        if (t.hasUUID("Friend")) {
            friend = t.getUUID("Friend");
            friendUntil = t.getLong("FriendUntil");
        }
        CompoundTag g = t.getCompound("Grudges");
        for (String id : g.getAllKeys()) {
            try {
                grudges.put(UUID.fromString(id), g.getLong(id));
            } catch (IllegalArgumentException ignored) {
                // not one of ours
            }
        }
        if (t.contains("Webs", Tag.TAG_LONG_ARRAY)) for (long l : t.getLongArray("Webs")) webs.put(BlockPos.of(l), 0L);
    }

    /** The genes of an egg this animal lays, with those of its partner. */
    static String inherited(BaseDinoEntity mother, BaseDinoEntity father) {
        return ExtraGenes.encode(ExtraGenes.inherit(mother.extraGenes(), father.extraGenes(), mother.getRandom()));
    }
}
