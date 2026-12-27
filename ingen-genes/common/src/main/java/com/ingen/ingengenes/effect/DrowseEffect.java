package com.ingen.ingengenes.effect;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.registry.ModRegistries;
import dev.architectury.event.events.common.LifecycleEvent;
import dev.architectury.event.events.common.TickEvent;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.tags.EntityTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.animal.AbstractGolem;
import net.minecraft.world.entity.boss.enderdragon.EnderDragon;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.entity.monster.warden.Warden;
import net.minecraft.world.entity.player.Player;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;

/**
 * Venom that does not kill (Sinornithosaurus, NewDinos.envenoms): the bitten one gets slower and slower, then falls over and sleeps until the venom is used up. The bigger it is, the longer
 * it stays on its feet. A blow wakes it after a second, unless the blow comes from the animal the venom belongs to. Players only get slow and weak. Undead, golems, the Warden and the
 * Ender Dragon do not notice it; milk cures it.
 */
public class DrowseEffect extends MobEffect {
    /** Ticks a full dose lasts. */
    public static final int DOSE = 700;
    /** Ticks between the blow and the moment it is on its feet again. */
    private static final int WAKING = 20;

    /** Marks a mob whose mind this effect has switched off; saved with it, so it is switched on again even after the world was closed. */
    private static final String STILLED = "ingen_genes.drowse";

    /** Everybody with the venom in its blood, on the server. A mob that is unloaded leaves the list and comes back with its effect. */
    private static final Map<LivingEntity, State> DOSED = new HashMap<>();

    private static final class State {
        private int ticks, onset, wakeIn = -1;
        private boolean asleep;
    }

    public DrowseEffect() {
        super(MobEffectCategory.HARMFUL, 0xD6B646);
    }

    public static Holder<MobEffect> holder() {
        return BuiltInRegistries.MOB_EFFECT.wrapAsHolder(ModRegistries.DROWSE.get());
    }

    public static boolean affects(LivingEntity e) {
        return !e.getType().is(EntityTypeTags.UNDEAD) && !(e instanceof AbstractGolem) && !(e instanceof ArmorStand) && !(e instanceof Warden) && !(e instanceof EnderDragon)
                && !(e instanceof BaseDinoEntity d && NewDinos.envenoms(d.speciesId()));
    }

    /** Down and out, not merely slow. */
    public static boolean asleep(LivingEntity e) {
        State s = DOSED.get(e);
        return s != null && s.asleep;
    }

    /** Ticks until this one falls asleep. */
    private static int onset(LivingEntity e) {
        return Mth.clamp(50 + (int) (e.getMaxHealth() * 2.0F), 70, 300);
    }

    @Override
    public boolean shouldApplyEffectTickThisTick(int duration, int amplifier) {
        return true;
    }

    @Override
    public boolean applyEffectTick(LivingEntity entity, int amplifier) {
        if (entity.level().isClientSide) return true;
        if (!affects(entity)) return false;
        DOSED.computeIfAbsent(entity, e -> {
            State s = new State();
            MobEffectInstance dose = e.getEffect(holder());
            s.onset = Math.min(onset(e), dose == null ? DOSE : dose.getDuration() / 2); // a splash from afar: soon asleep, soon awake
            s.asleep = e.getTags().contains(STILLED); // the world was saved while it slept
            return s;
        });
        return true;
    }

    public static void registerEvents() {
        TickEvent.SERVER_POST.register(server -> tick());
        LifecycleEvent.SERVER_STOPPED.register(server -> DOSED.clear());
    }

    private static void tick() {
        if (DOSED.isEmpty()) return;
        for (Iterator<Map.Entry<LivingEntity, State>> it = DOSED.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<LivingEntity, State> entry = it.next();
            LivingEntity e = entry.getKey();
            State s = entry.getValue();
            if (e.isRemoved()) it.remove();
            else if (!e.isAlive() || !e.hasEffect(holder())) {
                it.remove();
                wake(e, s);
            } else if (step(e, s)) {
                it.remove();
                wake(e, s);
                e.removeEffect(holder());
            }
        }
    }

    /** Returns true when it wakes before the venom is used up. */
    private static boolean step(LivingEntity e, State s) {
        int onset = Math.max(1, s.onset);
        s.ticks++;
        if (e instanceof Player) {
            if (s.ticks % 40 == 1) {
                e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 2, false, false));
                e.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 60, 0, false, false));
            }
            return false;
        }
        if (!s.asleep) {
            if (e instanceof Mob m) dizzy(m);
            if (s.ticks % 10 == 1) e.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 30, Mth.clamp(1 + s.ticks * 4 / onset, 1, 5), false, false));
            if (s.ticks >= onset && (e.onGround() || e.isInWater() || s.ticks > onset + 200) && !e.isPassenger()) {
                s.asleep = true;
                e.playSound(net.minecraft.sounds.SoundEvents.PLAYER_BREATH, 0.7F, 0.5F);
            }
            return false;
        }
        lie(e, s);
        if (s.wakeIn < 0 && e.hurtTime > 0 && !(e.getLastHurtByMob() instanceof BaseDinoEntity d && NewDinos.envenoms(d.speciesId()))) s.wakeIn = WAKING;
        return s.wakeIn >= 0 && s.wakeIn-- == 0;
    }

    /** Still on its feet, but it cannot find the one that bit it, and a creeper cannot keep its fuse burning. */
    private static void dizzy(Mob m) {
        if (m.getTarget() instanceof BaseDinoEntity d && NewDinos.envenoms(d.speciesId())) {
            m.setTarget(null);
            m.setLastHurtByMob(null);
        }
        if (m instanceof Creeper c) c.setSwellDir(-1);
    }

    private static void lie(LivingEntity e, State s) {
        if (e instanceof BaseDinoEntity d) { // it has a lying pose of its own
            d.hold(3);
            if (d.getTarget() != null) d.setTarget(null);
            return;
        }
        if (e.getPose() != Pose.SLEEPING) e.setPose(Pose.SLEEPING);
        if (!(e instanceof Mob m)) return;
        if (m.getTarget() != null) m.setTarget(null);
        if (m instanceof Creeper c) c.setSwellDir(-1);
        if (!m.isNoAi()) {
            m.getNavigation().stop();
            m.setNoAi(true);
            m.addTag(STILLED);
        }
    }

    private static void wake(LivingEntity e, State s) {
        if (e.removeTag(STILLED) && e instanceof Mob m) m.setNoAi(false);
        if (!s.asleep || e instanceof BaseDinoEntity) return;
        if (e.getPose() == Pose.SLEEPING) e.setPose(Pose.STANDING);
    }
}
