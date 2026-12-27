package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.animal.WaterAnimal;
import net.minecraft.world.entity.animal.horse.AbstractHorse;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.MaceItem;
import net.minecraft.world.item.ProjectileWeaponItem;
import net.minecraft.world.item.TridentItem;
import net.minecraft.world.level.pathfinder.Path;
import org.jetbrains.annotations.Nullable;

import java.util.Comparator;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Leads a stronger hunter to prey for a share of it (Rugops, NewDinos.leads). A hungry grown one that knows of an animal it cannot bring down itself
 * looks for somebody who can: a player with a weapon in hand, or a hungry hunter at least half as heavy again. It calls, walks ahead, waits and calls
 * again when the other one falls behind, and stops a few steps before the prey with its muzzle pointing at it.
 * Whoever leaves it nothing of the kill is not led again for a day. That memory is not saved with the world.
 * Fact: the honeyguide leads people to wild bees in this way and eats the wax they leave (Spottiswoode, Begg and Begg 2016); the story that it takes
 * revenge on the greedy is folklore. The skull of Rugops was thin, with small teeth: Sereno (2004) took it for an eater of the dead. That it led others is a guess.
 */
public class DinoLeadGoal extends Goal {
    private static final float HUNGRY = 35.0F;
    /** How hungry a big hunter has to be to follow. */
    static final float FOLLOWS = 40.0F;
    private static final double SEE = 16.0D, SEE_HUNTER = 24.0D;
    /** Blocks: how far off it knows prey, and what is so near to the other one that it needs no guide. */
    private static final double KNOWS = 30.0D, NEAR = 12.0D;
    /** Blocks between the two at which it stops and waits, and at which it goes on. */
    private static final double BEHIND = 10.0D, CLOSE = 7.0D;
    private static final double SHOW = 9.5D;
    /** Length of the beckon clip in ticks. */
    private static final int CALL = 72;
    private static final int DAY = 24000;
    /** Ticks the other one has to leave it something. */
    private static final int PATIENCE = 1200;
    private static final float SHARE = 6.0F;

    private enum Part { CALL, GO, POINT }

    private final BaseDinoEntity dino;
    @Nullable
    private LivingEntity follower;
    @Nullable
    private LivingEntity quarry;
    private Part part = Part.CALL;
    private int ticks, total, waited;
    private int readyAt;
    private boolean told;
    /** The kill it still waits to have a share of. */
    @Nullable
    private UUID debtor;
    private int debtUntil;
    private float hungerThen;
    private final Map<UUID, Integer> greedy = new HashMap<>();

    public DinoLeadGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    /** Hungry and grown: a big hunter is no danger now but a chance. */
    public static boolean hopes(BaseDinoEntity d) {
        return d.hunger() >= HUNGRY && d.growth() >= 0.8F;
    }

    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.8F && dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping()
                && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isVehicle() && !dino.isLeashed() && !dino.isInLove() && dino.hurtTime == 0;
    }

    public static boolean armed(Player p) {
        return weapon(p.getMainHandItem()) || weapon(p.getOffhandItem());
    }

    private static boolean weapon(ItemStack s) {
        return s.is(ItemTags.SWORDS) || s.is(ItemTags.AXES) || s.getItem() instanceof ProjectileWeaponItem || s.getItem() instanceof TridentItem || s.getItem() instanceof MaceItem;
    }

    // ------------------------------------------------------------------ whom, and to what
    @Override
    public boolean canUse() {
        settle();
        if (debtor != null || dino.tickCount < readyAt || dino.hunger() < HUNGRY || !fit() || dino.getRandom().nextInt(reducedTickDelay(20)) != 0) return false;
        follower = null;
        quarry = null;
        Player p = dino.level().getNearestPlayer(dino, SEE);
        if (p != null && !p.isSpectator() && armed(p) && p != dino.getLastHurtByMob() && greedy.getOrDefault(p.getUUID(), 0) <= dino.tickCount && dino.getSensing().hasLineOfSight(p)) {
            quarry = find(p);
            if (quarry != null) follower = p;
        }
        if (follower == null) {
            List<BaseDinoEntity> hunters = dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(SEE_HUNTER, 8.0D, SEE_HUNTER), this::strong);
            hunters.sort(Comparator.comparingDouble(dino::distanceToSqr));
            for (BaseDinoEntity h : hunters) {
                quarry = find(h);
                if (quarry == null) continue;
                follower = h;
                break;
            }
        }
        if (follower == null) readyAt = dino.tickCount + 100; // looks round again in five seconds
        return follower != null;
    }

    /** A hungry hunter of another kind, much heavier than itself, with nothing on its mind. */
    private boolean strong(BaseDinoEntity h) {
        return h != dino && h.isAlive() && h.getType() != dino.getType() && h.temperament().hunts() && h.growth() >= 0.8F && h.bodyMass() >= dino.bodyMass() * 1.5D && h.hunger() >= FOLLOWS
                && h.getTarget() == null && h.huntCooldown() <= 0 && h.eatingFrom() == null && h.alarmTicks() <= 0 && h.expelledTicks() <= 0 && !h.isDinoSleeping();
    }

    /** The nearest prey that the other one can bring down and that is worth a walk; it has to be on foot's reach, so nothing behind a fence. */
    @Nullable
    private LivingEntity find(LivingEntity hunter) {
        List<LivingEntity> all = dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(KNOWS, 10.0D, KNOWS), e -> prey(e, hunter));
        all.sort(Comparator.comparingDouble(dino::distanceToSqr));
        int tries = 0;
        for (LivingEntity e : all) {
            if (++tries > 4) break;
            Path path = dino.getNavigation().createPath(e, 1);
            if (path != null && path.canReach()) return e;
        }
        return null;
    }

    private boolean prey(LivingEntity e, LivingEntity hunter) {
        double d = dino.distanceToSqr(e);
        if (!e.isAlive() || e.isBaby() || e.isInWater() || e.hasCustomName() || e.getType() == dino.getType() || e.getType() == hunter.getType()) return false;
        if (d > KNOWS * KNOWS || d < SHOW * SHOW || hunter.distanceToSqr(e) < NEAR * NEAR) return false;
        if (hunter instanceof BaseDinoEntity h) return DinoSenses.isPrey(h, e);
        if (e instanceof Mob m && m.isLeashed()) return false;
        if (e instanceof BaseDinoEntity o) return !o.temperament().hunts() && o.growth() >= 0.5F && o.bodyMass() >= 40.0D && o.bodyMass() <= 2000.0D;
        return e instanceof Animal && !(e instanceof WaterAnimal || e instanceof TamableAnimal || e instanceof AbstractHorse || e instanceof GeneAnimalEntity) && e.getBbWidth() >= 0.8F;
    }

    // ------------------------------------------------------------------ the way there
    @Override
    public boolean canContinueToUse() {
        if (!fit() || follower == null || quarry == null || !follower.isAlive() || follower.isRemoved() || follower.level() != dino.level() || total > 2400) return false;
        if (!quarry.isAlive() || quarry.isRemoved()) return false;
        if (follower instanceof Player p && p.isSpectator() || follower.distanceToSqr(dino) > 40.0D * 40.0D) return false;
        return part == Part.POINT ? ticks < 900 : waited < 400;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        total = 0;
        waited = 0;
        told = false;
        dino.leading(true);
        next(Part.CALL);
        tell("start");
    }

    @Override
    public void stop() {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        dino.leading(false);
        readyAt = dino.tickCount + 1200;
        if (quarry != null && quarry.isDeadOrDying() && follower instanceof Player p && quarry.getKillCredit() == p) {
            debtor = p.getUUID();
            debtUntil = dino.tickCount + PATIENCE;
            hungerThen = dino.hunger();
        }
        follower = null;
        quarry = null;
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(p == Part.CALL ? DinoAnimations.ACT_BECKON : p == Part.POINT ? DinoAnimations.ACT_POINT : DinoAnimations.ACT_NONE);
        if (p != Part.GO) dino.getNavigation().stop();
        if (p == Part.CALL) dino.callSound();
    }

    @Override
    public void tick() {
        ticks++;
        total++;
        if (follower == null || quarry == null) return;
        double back = dino.distanceTo(follower), ahead = dino.distanceTo(quarry) - quarry.getBbWidth() * 0.5D;
        if (follower instanceof BaseDinoEntity h) bring(h, back);
        switch (part) {
            case CALL -> {
                face(quarry); // the clip looks back over the shoulder
                if (back > CLOSE) waited++;
                if (ticks >= CALL) next(back > BEHIND ? Part.CALL : Part.GO);
            }
            case GO -> {
                if (ahead < SHOW) {
                    next(Part.POINT);
                    return;
                }
                if (back > BEHIND && follower.distanceToSqr(quarry) > dino.distanceToSqr(quarry)) { // too far behind; whoever has run past it needs no waiting for
                    next(Part.CALL);
                    return;
                }
                waited = Math.max(0, waited - 1);
                dino.getLookControl().setLookAt(ticks % 60 < 14 ? follower : quarry, 30.0F, 30.0F);
                if (ticks % 10 == 1) dino.getNavigation().moveTo(quarry, mult(follower instanceof Player ? back < CLOSE ? 4.2D : 3.0D : 2.4D));
            }
            case POINT -> {
                face(quarry);
                if (!told && back < BEHIND + 4.0D) {
                    told = true;
                    tell("show");
                    if (follower instanceof Player) quarry.addEffect(new MobEffectInstance(MobEffects.GLOWING, 200, 0, false, false), dino);
                }
                if (follower instanceof BaseDinoEntity h && h.getTarget() == null && back < BEHIND + 6.0D && h.huntCooldown() <= 0 && DinoSenses.isPrey(h, quarry)) h.setTarget(quarry);
                if (ahead > SHOW * 2.0D && quarry.hurtTime == 0 && follower.distanceToSqr(quarry) > SHOW * SHOW) next(Part.GO); // the prey has wandered on
            }
        }
    }

    /** The big one trots after it. */
    private void bring(BaseDinoEntity h, double back) {
        if (h.getTarget() != null || h.isDinoSleeping()) return;
        h.getLookControl().setLookAt(dino, 20.0F, 20.0F);
        if (total % 10 != 3) return;
        if (back > CLOSE - 1.0D) h.getNavigation().moveTo(dino, DinoSpecies.STROLL_MULT * 1.35D);
        else h.getNavigation().stop();
    }

    private void face(LivingEntity e) {
        float yaw = (float) (Mth.atan2(e.getZ() - dino.getZ(), e.getX() - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, 9.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
    }

    private double mult(double speed) {
        return Math.sqrt(speed / 43.17D) / Math.max(0.01D, dino.getAttributeValue(Attributes.MOVEMENT_SPEED)); // see DinoSpecies.SPEED_FACTOR
    }

    private void tell(String what) {
        if (follower instanceof Player p) p.displayClientMessage(Component.translatable("message.ingen_genes.lead." + what, dino.getDisplayName()), true);
    }

    // ------------------------------------------------------------------ its share
    /** Has it eaten since the kill? Then the two are quits; otherwise it remembers. */
    private void settle() {
        if (debtor == null) return;
        boolean paid = dino.hunger() <= hungerThen - SHARE;
        if (!paid && dino.tickCount < debtUntil) return;
        Player p = dino.level().getPlayerByUUID(debtor);
        if (paid) {
            greedy.remove(debtor);
            if (dino.level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.HEART, dino.getX(), dino.getY() + dino.getBbHeight() + 0.3D, dino.getZ(), 4, 0.4D, 0.2D, 0.4D, 0.0D);
        } else {
            greedy.put(debtor, dino.tickCount + DAY);
            dino.callSound();
        }
        if (p != null && p.distanceToSqr(dino) < 64.0D * 64.0D) p.displayClientMessage(Component.translatable("message.ingen_genes.lead." + (paid ? "paid" : "greedy"), dino.getDisplayName()), true);
        debtor = null;
        readyAt = dino.tickCount + 1200;
    }
}
