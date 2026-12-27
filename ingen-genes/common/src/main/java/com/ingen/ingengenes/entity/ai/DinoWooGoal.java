package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.LootTable;
import net.minecraft.world.level.storage.loot.parameters.LootContextParamSets;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * Courts with a gift (Guanlong, NewDinos.woos). The male takes a piece of meat, from the ground, from a body or out of the hand of a player, carries it
 * to a female, shows her his crest from both sides, bows and lays it down before her (the "offer" animation). She eats it and they are a pair, or she
 * does not care for it and he swallows it himself. A player who has fed him gets gifts too: something he scratches out of the ground.
 * Known is that the crest was good for nothing but showing (Xu et al. 2006); the gifts are a guess after hawks, kingfishers and shrikes.
 */
public class DinoWooGoal extends Goal {
    private static final ResourceKey<LootTable> FINDS = ResourceKey.create(Registries.LOOT_TABLE, ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "gameplay/woo_gift"));
    /** The clip in ticks, and the ticks at which he shows one side, then the other, and lets go. */
    private static final int LENGTH = 100;
    private static final int LEFT = 18, RIGHT = 38, LAID = 68;
    /** From the middle of the grown animal to the snout when it bows or eats, in metres (measured on the clips). */
    private static final double REACH = 1.24D;
    private static final int EATS = 44;
    private static final int SCRATCHES = 56;
    private static final double SIGHT = 20.0D;
    /** With so many of its kind around there are gifts, but no more eggs. */
    private static final int CROWD = 6;
    private static final float SATED = 60.0F;

    private enum Step { FETCH, SEARCH, BRING, OFFER, AWAIT, RECEIVE, TASTE, REFUSE }

    private final BaseDinoEntity dino;
    private Step step = Step.BRING;
    private int ticks;
    private int total;
    private boolean done;
    @Nullable
    private BaseDinoEntity bride;
    @Nullable
    private Player friend;
    @Nullable
    private ItemEntity item;
    @Nullable
    private BaseDinoEntity body;
    @Nullable
    private Vec3 spot;

    public DinoWooGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private long now() {
        return dino.level().getGameTime();
    }

    private static double size(BaseDinoEntity d) {
        return d.getAgeScale() * d.getScale();
    }

    private static boolean single(BaseDinoEntity d) {
        return d.growth() >= 1.0F && d.getAge() == 0 && DinoGroomGoal.calm(d);
    }

    /** The nearest female that has nothing better to do. */
    @Nullable
    public static BaseDinoEntity bride(BaseDinoEntity male, double radius) {
        BaseDinoEntity best = null;
        for (BaseDinoEntity o : DinoSenses.mates(male, radius)) {
            if (o.isMale() || !single(o) || o.woo().suitor != null && o.woo().suitor != male) continue;
            if (best == null || male.distanceToSqr(o) < male.distanceToSqr(best)) best = o;
        }
        return best;
    }

    @Override
    public boolean canUse() {
        DinoWoo woo = dino.woo();
        if (!dino.isMale()) {
            if (woo.suitor != null && (!courted() || !DinoGroomGoal.calm(dino))) forget(dino);
            if (woo.suitor == null) return false;
            enter(Step.RECEIVE);
            return true;
        }
        if (!single(dino) || dino.getRandom().nextInt(reducedTickDelay(10)) != 0) return false;
        bride = null;
        friend = null;
        if (!dino.gift().isEmpty()) {
            boolean food = dino.isFood(dino.gift());
            if (food) bride = bride(dino, SIGHT);
            if (bride == null) friend = woo.friend(dino, SIGHT);
            if (bride == null && friend == null) {
                if (now() > woo.readyAt + 1200L) keep(food); // nobody to give it to
                return false;
            }
            enter(Step.BRING);
            return true;
        }
        if (now() < woo.readyAt || dino.hunger() > SATED || !dino.onGround()) return false;
        bride = bride(dino, SIGHT);
        if (bride != null && source()) {
            enter(Step.FETCH);
            return true;
        }
        bride = null;
        friend = woo.friend(dino, SIGHT);
        if (friend == null) return false;
        spot = DefaultRandomPos.getPos(dino, 6, 2);
        enter(Step.SEARCH);
        return spot != null;
    }

    /** Meat on the ground, or a body. */
    private boolean source() {
        item = null;
        List<ItemEntity> near = dino.level().getEntitiesOfClass(ItemEntity.class, dino.getBoundingBox().inflate(14.0D, 4.0D, 14.0D), e -> e.isAlive() && dino.isFood(e.getItem()));
        for (ItemEntity e : near) if (item == null || dino.distanceToSqr(e) < dino.distanceToSqr(item)) item = e;
        body = item == null ? DinoSenses.findCarcass(dino, 24.0D) : null;
        return item != null || body != null;
    }

    /** Whether he that brings the gift is still at it. */
    private boolean courted() {
        BaseDinoEntity s = dino.woo().suitor;
        return s != null && s.isAlive() && !s.isRemoved() && s.distanceToSqr(dino) < 625.0D && s.woo().suitor == dino;
    }

    private static void forget(BaseDinoEntity d) {
        d.woo().suitor = null;
        d.woo().laid = null;
    }

    private void enter(Step next) {
        step = next;
        ticks = 0;
    }

    @Override
    public void start() {
        total = 0;
        done = false;
        dino.setEatingFrom(null);
        dino.getNavigation().stop();
    }

    @Override
    public boolean canContinueToUse() {
        if (done || total > 1200 || !DinoGroomGoal.calm(dino)) return false;
        if (!dino.isMale()) return step == Step.REFUSE || step == Step.TASTE || courted();
        return switch (step) {
            case FETCH -> bride != null && bride.isAlive() && (item != null ? item.isAlive() : body != null && body.meat() > 0.0F);
            case SEARCH -> friend != null && friend.isAlive();
            case BRING -> bride != null ? bride.isAlive() && single(bride) : friend != null && friend.isAlive() && dino.distanceToSqr(friend) < 900.0D;
            default -> true;
        };
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (done || !(dino.level() instanceof ServerLevel level)) return;
        ticks++;
        total++;
        switch (step) {
            case FETCH -> fetch(level);
            case SEARCH -> search(level);
            case BRING -> bring();
            case OFFER -> offer(level);
            case AWAIT -> await(level);
            case RECEIVE -> receive();
            case TASTE -> taste(level);
            case REFUSE -> refuse();
        }
    }

    // ------------------------------------------------------------------ he finds something
    private void fetch(ServerLevel level) {
        Vec3 to = item != null ? item.position() : body.position();
        double reach = REACH * size(dino) + (body != null ? body.getBbWidth() * 0.5D : 0.1D);
        double far = Math.sqrt(dino.position().subtract(to).horizontalDistanceSqr());
        if (dino.dinoAction() != DinoAnimations.ACT_EAT && far > reach) {
            dino.getLookControl().setLookAt(to.x, to.y, to.z);
            if (ticks % 10 == 1) dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 1.6D);
            if (ticks > 300) end(1200);
            return;
        }
        dino.getNavigation().stop();
        if (!DinoPairGoal.turn(dino, to, 10.0F) && dino.dinoAction() != DinoAnimations.ACT_EAT && far > 0.5D) return;
        if (dino.dinoAction() != DinoAnimations.ACT_EAT) ticks = 0;
        dino.setDinoAction(DinoAnimations.ACT_EAT);
        if (ticks < 14) return;
        if (item != null) {
            dino.setGift(item.getItem().copyWithCount(1));
            item.getItem().shrink(1);
            if (item.getItem().isEmpty()) item.discard();
            else item.setItem(item.getItem().copy());
        } else {
            body.eatMeat(dino, 6.0F);
            dino.setGift(new ItemStack(Items.BEEF));
        }
        dino.playSound(SoundEvents.GENERIC_EAT, 0.6F, 1.3F);
        crumbs(level, dino, dino.gift(), 6);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        enter(Step.BRING);
    }

    /** For a player: scratches about on the ground until something turns up. */
    private void search(ServerLevel level) {
        if (dino.dinoAction() != DinoAnimations.ACT_SNIFF && dino.position().subtract(spot).horizontalDistanceSqr() > 2.0D && ticks < 160) {
            if (ticks % 10 == 1) dino.getNavigation().moveTo(spot.x, spot.y, spot.z, DinoSpecies.STROLL_MULT * 1.4D);
            return;
        }
        dino.getNavigation().stop();
        if (dino.dinoAction() != DinoAnimations.ACT_SNIFF) ticks = 200;
        dino.setDinoAction(DinoAnimations.ACT_SNIFF);
        int t = ticks - 200;
        BlockState ground = level.getBlockState(dino.getOnPos());
        if (t % 8 == 4 && !ground.isAir()) {
            Vec3 s = snout(dino);
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), s.x, s.y + 0.1D, s.z, 7, 0.15D, 0.05D, 0.15D, 0.06D);
            dino.playSound(ground.getSoundType().getHitSound(), 0.5F, 1.1F);
        }
        if (t < SCRATCHES) return;
        LootParams params = new LootParams.Builder(level).withParameter(LootContextParams.ORIGIN, dino.position()).withParameter(LootContextParams.THIS_ENTITY, dino).create(LootContextParamSets.GIFT);
        List<ItemStack> found = level.getServer().reloadableRegistries().getLootTable(FINDS).getRandomItems(params);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (found.isEmpty()) {
            end(1200);
            return;
        }
        dino.setGift(found.get(0));
        dino.playSound(SoundEvents.ITEM_PICKUP, 0.5F, 0.8F);
        enter(Step.BRING);
    }

    // ------------------------------------------------------------------ and brings it
    private void bring() {
        if (dino.gift().isEmpty()) {
            end(600);
            return;
        }
        if (bride != null) {
            bride.woo().suitor = dino;
            dino.woo().suitor = bride;
        }
        Vec3 to = bride != null ? bride.position() : friend.position();
        Vec3 away = dino.position().subtract(to).multiply(1.0D, 0.0D, 1.0D);
        double far = away.length(), apart = bride != null ? REACH * (size(dino) + size(bride)) + 0.25D : REACH * size(dino) + 1.1D;
        away = far < 0.05D ? new Vec3(1.0D, 0.0D, 0.0D) : away.scale(1.0D / far);
        if (far > 5.0D) {
            dino.getLookControl().setLookAt(to.x, to.y + 1.0D, to.z);
            if (ticks % 10 == 1) dino.getNavigation().moveTo(to.x, to.y, to.z, DinoSpecies.STROLL_MULT * 1.5D);
            return;
        }
        if (DinoGroomGoal.settle(dino, to.add(away.scale(apart)), away.reverse(), ticks, DinoAnimations.ACT_OFFER)) {
            enter(Step.OFFER);
        } else if (ticks > 400) {
            end(1200);
        }
    }

    private void offer(ServerLevel level) {
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_OFFER);
        if (ticks < LEFT) DinoPairGoal.turn(dino, bride != null ? bride.position() : friend.position(), 6.0F);
        if (ticks == LEFT || ticks == RIGHT) {
            dino.callSound();
            level.sendParticles(ParticleTypes.NOTE, dino.getX(), dino.getY() + dino.getBbHeight() + 0.5D, dino.getZ(), 1, 0.2D, 0.1D, 0.2D, 1.0D);
        }
        if (ticks == LAID && !dino.gift().isEmpty()) {
            Vec3 s = snout(dino);
            ItemEntity e = new ItemEntity(level, s.x, s.y + 0.1D, s.z, dino.gift(), 0.0D, 0.0D, 0.0D);
            e.setPickUpDelay(bride != null ? 30 : 5);
            if (friend != null && bride == null) e.setTarget(friend.getUUID()); // for nobody else
            level.addFreshEntity(e);
            dino.setGift(ItemStack.EMPTY);
            dino.playSound(SoundEvents.ITEM_FRAME_REMOVE_ITEM, 0.8F, 0.8F);
            item = e;
            if (bride != null) {
                bride.woo().laid = e;
            } else {
                DinoGroomGoal.hearts(dino);
                dino.woo().owes--;
            }
        }
        if (ticks < LENGTH) return;
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (bride == null) end(1800 + dino.getRandom().nextInt(1800));
        else enter(Step.AWAIT);
    }

    /** Stays before her until she has made up her mind. */
    private void await(ServerLevel level) {
        if (bride == null || !bride.isAlive()) {
            end(1200);
            return;
        }
        dino.getLookControl().setLookAt(bride, 30.0F, 30.0F);
        if (bride.woo().suitor == dino && ticks < 160) return;
        if (item != null && item.isAlive() && dino.getAge() == 0) { // she left it lying
            crumbs(level, dino, item.getItem(), 8);
            dino.feed(20.0F);
            dino.playEatSound();
            item.discard();
        }
        end(3600 + dino.getRandom().nextInt(3600));
    }

    // ------------------------------------------------------------------ her part
    private void receive() {
        BaseDinoEntity he = dino.woo().suitor;
        if (he == null) return;
        dino.getNavigation().stop();
        if (he.distanceToSqr(dino) < 64.0D) DinoPairGoal.turn(dino, he.position(), 6.0F);
        else dino.getLookControl().setLookAt(he, 20.0F, 20.0F);
        ItemEntity gift = dino.woo().laid;
        if (gift == null) {
            ticks = 0;
            return;
        }
        if (!gift.isAlive()) { // somebody took it
            level(ParticleTypes.ANGRY_VILLAGER, dino);
            level(ParticleTypes.ANGRY_VILLAGER, he);
            he.triggerAnim(DinoAnimations.ACTION, DinoAnimations.CALL);
            he.callSound();
            forget(dino);
            done = true;
            return;
        }
        if (ticks < 14) return;
        boolean poor = gift.getItem().is(Items.ROTTEN_FLESH) || dino.getRandom().nextInt(8) == 0;
        enter(poor ? Step.REFUSE : Step.TASTE);
    }

    private void taste(ServerLevel level) {
        ItemEntity gift = dino.woo().laid;
        BaseDinoEntity he = dino.woo().suitor;
        if (gift == null || !gift.isAlive()) {
            forget(dino);
            done = true;
            return;
        }
        dino.getNavigation().stop();
        DinoPairGoal.turn(dino, gift.position(), 6.0F);
        dino.setDinoAction(DinoAnimations.ACT_EAT);
        if (ticks % 11 == 8) {
            dino.playEatSound();
            crumbs(level, dino, gift.getItem(), 5);
        }
        if (ticks < EATS) return;
        gift.discard();
        dino.feed(40.0F);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        DinoGroomGoal.hearts(dino);
        forget(dino);
        done = true;
        if (he == null || !he.isAlive()) return;
        DinoGroomGoal.hearts(he);
        if (he.getAge() == 0 && dino.getAge() == 0 && DinoSenses.mates(dino, 32.0D).size() < CROWD) dino.spawnChildFromBreeding(level, he);
    }

    /** Lifts her head, looks aside and walks off. */
    private void refuse() {
        BaseDinoEntity he = dino.woo().suitor;
        if (ticks == 1) {
            level(ParticleTypes.SMOKE, dino);
            dino.callSound();
            Vec3 away = he == null ? null : DefaultRandomPos.getPosAway(dino, 9, 3, he.position());
            if (away != null) dino.getNavigation().moveTo(away.x, away.y, away.z, DinoSpecies.STROLL_MULT * 1.3D);
            dino.woo().suitor = null;
            dino.woo().laid = null;
        }
        if (ticks > 60) done = true;
    }

    // ------------------------------------------------------------------
    private static Vec3 snout(BaseDinoEntity d) {
        return d.position().add(Vec3.directionFromRotation(0.0F, d.getYRot()).scale(REACH * size(d)));
    }

    private static void crumbs(ServerLevel level, BaseDinoEntity d, ItemStack of, int n) {
        Vec3 s = snout(d);
        level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, of.copy()), s.x, s.y + 0.25D, s.z, n, 0.1D, 0.1D, 0.1D, 0.05D);
    }

    private static void level(net.minecraft.core.particles.SimpleParticleType kind, BaseDinoEntity d) {
        if (d.level() instanceof ServerLevel level) level.sendParticles(kind, d.getX(), d.getY() + d.getBbHeight() + 0.2D, d.getZ(), 4, 0.3D, 0.2D, 0.3D, 0.01D);
    }

    /** Nobody wants it: food he swallows, anything else he drops. */
    private void keep(boolean food) {
        if (food) {
            dino.feed(20.0F);
            dino.playEatSound();
        } else {
            dino.spawnAtLocation(dino.gift());
        }
        dino.setGift(ItemStack.EMPTY);
        dino.woo().readyAt = now() + 2400L;
    }

    private void end(int rest) {
        done = true;
        dino.woo().readyAt = now() + rest;
    }

    @Override
    public void stop() {
        int a = dino.dinoAction();
        if (a == DinoAnimations.ACT_OFFER || a == DinoAnimations.ACT_EAT || a == DinoAnimations.ACT_SNIFF) dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (dino.isMale()) {
            if (bride != null && bride.woo().suitor == dino && bride.woo().laid == null) bride.woo().suitor = null;
            dino.woo().suitor = null;
        } else if (!done) {
            forget(dino);
        }
        bride = null;
        friend = null;
        item = null;
        body = null;
        dino.getNavigation().stop();
    }
}
