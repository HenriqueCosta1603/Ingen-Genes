package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.monster.Endermite;
import net.minecraft.world.entity.monster.Silverfish;
import net.minecraft.world.entity.monster.Spider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.InfestedBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Keeps the ground free of vermin (Anzu, NewDinos.stamps). Spiders, silverfish and endermites near it are run down, held under the foot and killed with three
 * stamps, one foot after the other; then the beak picks the thing up and it goes down whole. Whoever is after a player comes first. It hears silverfish in
 * the stone: a kick, and the insect is out while the stone stays whole. After a spider it also kicks down the webs around. Poison does nothing to it.
 * Fact: jaws and limbs of a fast omnivore (Lamanna et al. 2014). Guess: the stamping, after secretary birds, which kill snakes with kicks five times their own weight.
 */
public class DinoStampGoal extends Goal {
    /** Length of the stamp clip in ticks, the ticks at which a foot comes down, the beak closes and it swallows. The clip starts after a short blend. */
    private static final int LENGTH = DinoAnimations.BLEND + 66, PICK = DinoAnimations.BLEND + 43, SWALLOW = DinoAnimations.BLEND + 56;
    private static final int[] HITS = {DinoAnimations.BLEND + 10, DinoAnimations.BLEND + 20, DinoAnimations.BLEND + 30};
    /** From the middle of a grown one to where the foot comes down and the beak reaches the ground, measured on the model. */
    private static final double REACH = 1.2D;
    private static final int RANGE = 16, STONE_RANGE = 7;

    private final BaseDinoEntity dino;
    @Nullable
    private LivingEntity prey;
    @Nullable
    private BlockPos spot;
    private Vec3 held = Vec3.ZERO;
    private ItemStack morsel = ItemStack.EMPTY;
    private int ticks = -1, walked, nextLook, looks, websUntil;
    private boolean over;

    public DinoStampGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    public static boolean vermin(@Nullable Entity e) {
        return e instanceof Spider || e instanceof Silverfish || e instanceof Endermite;
    }

    private double reach() {
        return REACH * dino.getAgeScale() * dino.getScale();
    }

    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.6F && (dino.getTarget() == null || vermin(dino.getTarget())) && dino.expelledTicks() <= 0 && !dino.isDinoSleeping()
                && !dino.isHeld() && !dino.isPassenger() && !dino.isInLove() && !dino.isInWater();
    }

    private boolean wanted(LivingEntity e) {
        return vermin(e) && e.isAlive() && !e.hasCustomName() && !e.isPassenger() && !e.isInvulnerable();
    }

    @Override
    public boolean canUse() {
        if (!dino.gift().isEmpty() && dino.dinoAction() != DinoAnimations.ACT_STAMP) dino.setGift(ItemStack.EMPTY); // the world was saved while it had something in its beak
        if (!fit() || dino.tickCount < nextLook) return false;
        nextLook = dino.tickCount + 10 + dino.getRandom().nextInt(10);
        prey = nearest();
        spot = null;
        if (prey == null && ++looks % 4 == 0 && dino.alarmTicks() <= 0 && dino.level().getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) spot = nest();
        return prey != null || spot != null;
    }

    @Nullable
    private LivingEntity nearest() {
        LivingEntity best = null;
        double least = Double.MAX_VALUE;
        for (LivingEntity e : dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(RANGE, 4.0D, RANGE), this::wanted)) {
            double d = dino.distanceToSqr(e) - (e instanceof Mob m && m.getTarget() instanceof Player ? 400.0D : 0.0D);
            if (d < least && dino.getSensing().hasLineOfSight(e)) {
                least = d;
                best = e;
            }
        }
        return best;
    }

    /** Stone with a silverfish in it, with a free side that it can stand in front of; webs only for a while after it killed a spider. */
    @Nullable
    private BlockPos nest() {
        BlockPos home = dino.blockPosition(), best = null;
        boolean webs = dino.tickCount < websUntil;
        double least = Double.MAX_VALUE;
        for (BlockPos p : BlockPos.betweenClosed(home.offset(-STONE_RANGE, -1, -STONE_RANGE), home.offset(STONE_RANGE, 1, STONE_RANGE))) {
            BlockState s = dino.level().getBlockState(p);
            if (!(s.getBlock() instanceof InfestedBlock) && !(webs && s.is(Blocks.COBWEB))) continue;
            double d = p.distSqr(home);
            if (d < least && open(p)) {
                least = d;
                best = p.immutable();
            }
        }
        return best;
    }

    private boolean open(BlockPos p) {
        if (dino.level().getBlockState(p.above()).isAir() && p.getY() < dino.getBlockY()) return true; // in the floor
        for (Direction d : Direction.Plane.HORIZONTAL) {
            BlockPos q = p.relative(d);
            if (dino.level().getBlockState(q).getCollisionShape(dino.level(), q).isEmpty() && dino.level().getBlockState(q.relative(d)).getCollisionShape(dino.level(), q.relative(d)).isEmpty()) return true;
        }
        return false;
    }

    private boolean there() {
        if (prey != null) return ticks >= HITS[0] || wanted(prey);
        if (spot == null) return false;
        if (ticks >= HITS[0]) return true;
        BlockState s = dino.level().getBlockState(spot);
        return s.getBlock() instanceof InfestedBlock || s.is(Blocks.COBWEB);
    }

    @Override
    public boolean canContinueToUse() {
        return !over && fit() && there();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        ticks = -1;
        walked = 0;
        over = false;
        morsel = ItemStack.EMPTY;
        dino.setTarget(null);
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_STAMP) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setAggressive(false);
        dino.getNavigation().stop();
        dino.setGift(ItemStack.EMPTY);
        prey = null;
        spot = null;
        nextLook = dino.tickCount + 5;
    }

    @Override
    public void tick() {
        if (dino.getTarget() != null) dino.setTarget(null); // one that bites back is dealt with here
        if (ticks < 0) approach();
        else stamp();
    }

    private void approach() {
        double x = prey != null ? prey.getX() : spot.getX() + 0.5D, y = prey != null ? prey.getY() : spot.getY(), z = prey != null ? prey.getZ() : spot.getZ() + 0.5D;
        double dx = x - dino.getX(), dz = z - dino.getZ(), d = Math.sqrt(dx * dx + dz * dz), reach = reach();
        dino.setAggressive(prey != null && d > 3.0D); // the run
        double speed = prey != null ? (d > 3.0D ? 1.0D : DinoSpecies.STROLL_MULT * 2.0D) : DinoSpecies.STROLL_MULT * 1.4D;
        if (++walked > (prey != null ? 240 : 160)) {
            over = true;
            nextLook = dino.tickCount + 100;
            return;
        }
        double slack = prey != null ? 0.3D + prey.getBbWidth() * 0.25D : 0.4D;
        if (d < reach + slack && Math.abs(y - dino.getY()) < 1.6D) {
            face(x, z, 25.0F);
            float yaw = (float) (Mth.atan2(dz, dx) * Mth.RAD_TO_DEG) - 90.0F;
            if (d < reach - slack && walked % 40 < 25 && prey == null) { // too close to the wall: a step back
                dino.getMoveControl().setWantedPosition(x - dx / Math.max(d, 0.05D) * reach, dino.getY(), z - dz / Math.max(d, 0.05D) * reach, DinoSpecies.STROLL_MULT);
                return;
            }
            dino.getNavigation().stop();
            if (Math.abs(Mth.wrapDegrees(yaw - dino.getYRot())) < 15.0F) begin(dx, dz, d);
            return;
        }
        if (d < reach + 3.0D && Math.abs(y - dino.getY()) < 1.0D && !dino.horizontalCollision) dino.getMoveControl().setWantedPosition(x - dx / d * reach * 0.8D, dino.getY(), z - dz / d * reach * 0.8D, speed);
        else if (walked % 6 == 1) dino.getNavigation().moveTo(x, y, z, speed);
    }

    private void begin(double dx, double dz, double d) {
        ticks = 0;
        dino.setAggressive(false);
        if (prey == null) return;
        double k = Math.max(d, 0.05D), r = reach();
        held = new Vec3(dino.getX() + dx / k * r, prey.getY(), dino.getZ() + dz / k * r); // where the foot will hold it
    }

    /** Pressed to the ground: it slides under the foot and gets no further. */
    private void hold() {
        if (prey == null || prey.isRemoved()) return;
        if (prey instanceof Mob m) {
            m.getNavigation().stop();
            m.setTarget(null);
            m.setLastHurtByMob(null); // under the foot it cannot bite
        }
        Vec3 to = held.subtract(prey.position()).multiply(1.0D, 0.0D, 1.0D);
        if (to.lengthSqr() > 0.0025D) prey.move(net.minecraft.world.entity.MoverType.SELF, to.scale(0.35D));
        prey.setDeltaMovement(0.0D, Math.min(0.0D, prey.getDeltaMovement().y), 0.0D);
        prey.hasImpulse = true;
    }

    private void stamp() {
        ticks++;
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_STAMP);
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        if (prey != null && ticks <= PICK) hold();
        for (int i = 0; i < HITS.length; i++) if (ticks == HITS[i]) hit(i == HITS.length - 1);
        if (over) return;
        if (ticks == PICK && prey != null && !morsel.isEmpty()) {
            if (!prey.isRemoved()) prey.discard();
            dino.setGift(morsel);
            dino.playSound(SoundEvents.ITEM_PICKUP, 0.4F, 0.6F);
        }
        if (ticks == SWALLOW && !dino.gift().isEmpty()) {
            Vec3 at = dino.position().add(dino.getForward().scale(reach() * 0.9D)).add(0.0D, dino.getBbHeight() * 0.95D, 0.0D);
            if (dino.level() instanceof ServerLevel level) level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, dino.gift()), at.x, at.y, at.z, 6, 0.06D, 0.06D, 0.06D, 0.03D);
            dino.setGift(ItemStack.EMPTY);
            dino.playEatSound();
            dino.feed(15.0F);
        }
        if (ticks >= LENGTH) over = true;
    }

    private void hit(boolean last) {
        if (!(dino.level() instanceof ServerLevel level)) return;
        if (prey == null) {
            kick(level);
            return;
        }
        if (!prey.isAlive()) return;
        dino.playSound(SoundEvents.PLAYER_ATTACK_STRONG, 0.9F, 0.7F);
        BlockState floor = level.getBlockState(prey.getOnPos());
        if (!floor.isAir()) level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, floor), prey.getX(), prey.getY() + 0.1D, prey.getZ(), 10, 0.3D, 0.05D, 0.3D, 0.1D);
        prey.invulnerableTime = 0;
        morsel = morsel(prey);
        boolean spider = prey instanceof Spider;
        // the first two leave a little life, so that every one of them dies under the third
        float power = last ? Float.MAX_VALUE : Math.min(prey.getMaxHealth() * 0.4F, prey.getHealth() - 1.0F);
        if (power > 0.0F) prey.hurt(dino.damageSources().mobAttack(dino), last ? prey.getMaxHealth() * 4.0F : power);
        if (last && !prey.isAlive() && spider) websUntil = dino.tickCount + 1200;
        if (last && prey.isAlive()) morsel = ItemStack.EMPTY; // somebody else protects it
    }

    private static ItemStack morsel(LivingEntity e) {
        return new ItemStack(e instanceof Spider ? Items.SPIDER_EYE : e instanceof Endermite ? Items.POPPED_CHORUS_FRUIT : Items.CLAY_BALL);
    }

    /** One kick is enough: the stone stays, the silverfish is out. A web comes down with its string. */
    private void kick(ServerLevel level) {
        over = true;
        if (spot == null) return;
        BlockState s = level.getBlockState(spot);
        dino.playSound(SoundEvents.PLAYER_ATTACK_KNOCKBACK, 0.8F, 0.8F);
        if (s.is(Blocks.COBWEB)) {
            level.destroyBlock(spot, false, dino);
            net.minecraft.world.level.block.Block.popResource(level, spot, new ItemStack(Items.STRING));
            return;
        }
        if (!(s.getBlock() instanceof InfestedBlock infested)) return;
        level.levelEvent(2001, spot, net.minecraft.world.level.block.Block.getId(s));
        level.setBlockAndUpdate(spot, infested.hostStateByInfested(s));
        Silverfish fish = EntityType.SILVERFISH.create(level);
        if (fish == null) return;
        Vec3 c = Vec3.atBottomCenterOf(spot), to = dino.position().subtract(c).multiply(1.0D, 0.0D, 1.0D);
        to = to.lengthSqr() < 0.01D ? dino.getForward().scale(-1.0D) : to.normalize();
        boolean floor = spot.getY() < dino.getBlockY();
        Vec3 at = floor ? c.add(0.0D, 1.0D, 0.0D) : c.add(Math.abs(to.x) >= Math.abs(to.z) ? Math.signum(to.x) * 0.8D : 0.0D, 0.0D, Math.abs(to.x) < Math.abs(to.z) ? Math.signum(to.z) * 0.8D : 0.0D);
        fish.moveTo(at.x, at.y, at.z, dino.getYRot(), 0.0F);
        level.addFreshEntity(fish);
        fish.spawnAnim();
        nextLook = 0;
    }

    private void face(double x, double z, float step) {
        float yaw = (float) (Mth.atan2(z - dino.getZ(), x - dino.getX()) * Mth.RAD_TO_DEG) - 90.0F;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), yaw, step));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
    }
}
