package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * 2.0.77: picks up what lies about (LivingHabits.collects), carries it in its bill and brings it to the player who fed it; without one it drops it somewhere else after a while.
 * Food it eats on the spot; one that only pecks (LivingHabits.pecks) takes nothing else, and keeps coming while there is some. The gifts it finds by itself come from GeneAnimalEntity.findGift.
 */
public class LivingCollectGoal extends Goal {
    private static final double FAR = 12.0D;
    /** Ticks into the peck when the bill closes, and when the clip is over. */
    private static final int SHUT = 5, END = 11;
    private final GeneAnimalEntity bird;
    private final double pace;
    /** Food only. */
    private final boolean pecks;
    private ItemEntity thing;
    private Player friend;
    /** The female that gets what he holds in his bill (LivingHabits.feedsMate). */
    private GeneAnimalEntity mate;
    private int wait = 60, ticks, peck, held;

    public LivingCollectGoal(GeneAnimalEntity bird, double pace) {
        this.bird = bird;
        this.pace = pace;
        this.wait = 10;
        this.pecks = !com.ingen.ingengenes.entity.LivingHabits.of(bird.kind()).collects;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    private boolean calm() {
        return !bird.isBaby() && bird.flight() == BaseDinoEntity.FLIGHT_NONE && bird.onGround() && bird.hurtTime == 0 && !bird.isDinoSleeping() && !bird.isLeashed() && !bird.isPassenger();
    }

    private boolean loaded() { return !bird.getMainHandItem().isEmpty(); }

    @Override
    public boolean canUse() {
        if (loaded() && ++held > 2400 && calm()) { // nobody to give it to
            drop(null);
            return false;
        }
        if (--wait > 0) return false;
        wait = pecks ? 8 : 20;
        if (!calm()) return false;
        thing = null;
        friend = bird.friend();
        if (loaded()) return friend != null && bird.distanceToSqr(friend) < 576.0D;
        double best = FAR * FAR;
        int spread = pecks ? 3 : 0; // a flock does not fight for one grain
        for (ItemEntity e : bird.level().getEntitiesOfClass(ItemEntity.class, bird.getBoundingBox().inflate(FAR, 3.0D, FAR), e -> e.isAlive() && e.onGround() && !e.isInWater() && !e.hasPickUpDelay() && !e.getTags().contains("InGenGiven") && (!pecks || bird.isFood(e.getItem())))) {
            double d = bird.distanceToSqr(e) + (spread > 0 ? bird.getRandom().nextInt(spread) : 0);
            if (d < best) {
                best = d;
                thing = e;
            }
        }
        if (thing != null && pecks) bird.trustUntil = Math.max(bird.trustUntil, bird.level().getGameTime() + 200L);
        return thing != null;
    }

    @Override
    public boolean canContinueToUse() {
        return calm() && ticks < 300 && (peck > 0 || thing != null && thing.isAlive() || mate != null && mate.isAlive() && loaded() || friend != null && loaded());
    }

    @Override
    public void start() {
        ticks = peck = 0;
        mate = null;
        bird.setDinoAction(DinoAnimations.ACT_NONE);
    }

    @Override
    public void stop() {
        bird.getNavigation().stop();
        thing = null;
        mate = null;
        if (pecks && loaded()) bird.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY); // swallows it himself
        wait = pecks ? 4 + bird.getRandom().nextInt(8) : 100 + bird.getRandom().nextInt(200);
    }

    @Override
    public void tick() {
        ticks++;
        if (peck > 0) {
            bird.getNavigation().stop();
            if (++peck == SHUT) take();
            if (peck < END) return;
            peck = 0;
            thing = null;
            friend = bird.friend();
            ticks = 0;
            return;
        }
        if (thing != null) {
            bird.getLookControl().setLookAt(thing, 30.0F, 40.0F);
            if (flat(thing.position()) > 0.55D) {
                if (ticks > 5 && bird.getNavigation().isDone() && flat(thing.position()) < 2.5D) bird.getMoveControl().setWantedPosition(thing.getX(), thing.getY(), thing.getZ(), pace); // a path ends one block short
                else if (ticks % 10 == 1) bird.getNavigation().moveTo(thing.getX(), thing.getY(), thing.getZ(), flat(thing.position()) > 2.0D ? pace * 1.8D : pace); // it hurries
                return;
            }
            bird.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
            peck = 1;
        } else if (mate != null) {
            bird.getLookControl().setLookAt(mate, 30.0F, 30.0F);
            if (flat(mate.position()) > bird.getBbWidth() + 0.22D) {
                if (ticks % 10 == 1) bird.getNavigation().moveTo(mate, pace * 1.4D);
                if (bird.getNavigation().isDone()) bird.getMoveControl().setWantedPosition(mate.getX(), mate.getY(), mate.getZ(), pace);
                return;
            }
            give();
        } else if (friend != null) {
            bird.getLookControl().setLookAt(friend, 30.0F, 30.0F);
            if (bird.distanceToSqr(friend) > 4.5D) {
                if (ticks % 10 == 1) bird.getNavigation().moveTo(friend, pace * 1.3D);
                return;
            }
            drop(friend);
            friend = null;
        }
    }

    private double flat(Vec3 p) { return p.subtract(bird.position()).horizontalDistance(); }

    private void take() {
        if (thing == null || !thing.isAlive() || flat(thing.position()) > 1.2D) return;
        ItemStack one = thing.getItem().split(1);
        if (thing.getItem().isEmpty()) thing.discard();
        if (bird.isFood(one)) {
            mate = pecks ? bride() : null;
            if (mate != null) {
                bird.setItemSlot(EquipmentSlot.MAINHAND, one);
                return;
            }
            bird.playSound(SoundEvents.PARROT_EAT, 0.5F, 1.0F);
            bird.heal(2.0F);
            if (pecks) bird.trustUntil = Math.max(bird.trustUntil, bird.level().getGameTime() + 400L); // whoever throws grain may stand close
            return;
        }
        bird.setItemSlot(EquipmentSlot.MAINHAND, one);
        bird.setGuaranteedDrop(EquipmentSlot.MAINHAND);
        bird.playSound(SoundEvents.ITEM_PICKUP, 0.4F, 1.5F);
        held = 0;
    }

    private GeneAnimalEntity bride() {
        if (!com.ingen.ingengenes.entity.LivingHabits.of(bird.kind()).feedsMate || !bird.isMale() || bird.getRandom().nextBoolean()) return null;
        GeneAnimalEntity best = null;
        for (GeneAnimalEntity o : bird.level().getEntitiesOfClass(GeneAnimalEntity.class, bird.getBoundingBox().inflate(10.0D, 2.0D, 10.0D), o -> o.kind() == bird.kind() && !o.isMale() && !o.isBaby() && o.onGround() && !o.isDinoSleeping() && !o.isDinoFlying()))
            if (best == null || bird.distanceToSqr(o) < bird.distanceToSqr(best)) best = o;
        return best;
    }

    /** Beak to beak; now and then a pair comes of it. */
    private void give() {
        bird.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
        bird.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        mate.getLookControl().setLookAt(bird, 60.0F, 60.0F);
        mate.playSound(SoundEvents.PARROT_EAT, 0.5F, 1.2F);
        mate.heal(2.0F);
        if (bird.level() instanceof net.minecraft.server.level.ServerLevel level) level.sendParticles(net.minecraft.core.particles.ParticleTypes.HEART, (bird.getX() + mate.getX()) * 0.5D, mate.getY() + 0.5D, (bird.getZ() + mate.getZ()) * 0.5D, 1, 0.05D, 0.05D, 0.05D, 0.0D);
        if (bird.getAge() == 0 && mate.getAge() == 0 && bird.getRandom().nextInt(4) == 0 && bird.level().getEntitiesOfClass(GeneAnimalEntity.class, bird.getBoundingBox().inflate(24.0D), o -> o.kind() == bird.kind()).size() < 6) {
            bird.setInLove(null);
            mate.setInLove(null);
        }
        mate = null;
    }

    /** Lays it down, before the feet of a friend. */
    private void drop(Player to) {
        ItemStack stack = bird.getMainHandItem();
        bird.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
        held = 0;
        ItemEntity e = bird.spawnAtLocation(stack, bird.getBbHeight() * 0.6F);
        if (e == null) return;
        e.addTag("InGenGiven"); // not picked up again
        if (to == null) return;
        e.setDeltaMovement(to.position().subtract(bird.position()).normalize().scale(0.12D).add(0.0D, 0.12D, 0.0D));
        bird.callOut();
    }
}
