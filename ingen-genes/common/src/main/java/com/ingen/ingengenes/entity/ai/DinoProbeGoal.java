package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.monster.Endermite;
import net.minecraft.world.entity.monster.Silverfish;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.InfestedBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.HashSet;
import java.util.Set;

/**
 * Draws small prey out of holes (Buitreraptor, NewDinos.probes). It hears silverfish in the stone around it, listens until it is sure of the place, pushes its snout in and pulls the insect out: the stone stays behind,
 * clean, and the other silverfish do not wake. Loose silverfish and endermites it picks up in passing. With nothing of the kind about it probes soft ground now and then; there it sometimes turns up flint, clay or string.
 * Fact: a very long thin snout with many tiny hooked teeth, and rocks full of small burrowing beak-heads, lizards and snakes around its bones. That it hunted in this way is a guess.
 */
public class DinoProbeGoal extends Goal {
    /** Blocks: how far it hears insects in the stone, and loose ones. */
    private static final int HEAR = 10, SEE = 8;
    /** Blocks from its middle to the hole; the snout is half a block ahead of it. */
    private static final double REACH = 1.15D;
    /** Ticks: listening, the moment the prey comes out, length of the clip, time in which the prey is in the air. */
    private static final int LISTEN = DinoAnimations.BLEND + 48, OUT = DinoAnimations.BLEND + 34, CLIP = DinoAnimations.BLEND + 52, TOSS = 6;
    private static final int PAUSE = 1800;

    private enum Part { GO, LISTEN, PROBE, SNAP }

    private final BaseDinoEntity dino;
    private Part part = Part.GO;
    @Nullable
    private BlockPos hole;
    /** A loose insect, or the one that it has just flung into the air. */
    @Nullable
    private LivingEntity prey;
    /** Stones that it could not get to; it tries them again after a while. */
    private final Set<Long> beyond = new HashSet<>();
    private int ticks, next, nextTry, forget;
    private boolean over;

    public DinoProbeGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.next = 300 + dino.getRandom().nextInt(PAUSE);
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    // ------------------------------------------------------------------ when
    private boolean fit() {
        return dino.isAlive() && dino.growth() >= 0.4F && !dino.isHeld() && !dino.isInWater() && !dino.isPassenger() && !dino.isDinoSleeping()
                && (dino.getTarget() == null || vermin(dino.getTarget())) && dino.alarmTicks() <= 0 && !dino.isInLove();
    }

    private static boolean vermin(LivingEntity e) {
        return e instanceof Silverfish || e instanceof Endermite;
    }

    @Override
    public boolean canUse() {
        if ((dino.tickCount + dino.getId()) % 10 != 0 || !fit()) return false;
        hole = null;
        prey = loose();
        if (prey != null) return true;
        if (dino.tickCount < nextTry) return false;
        boolean dig = dino.level().getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING);
        if (dino.tickCount >= forget) {
            forget = dino.tickCount + 2400;
            beyond.clear();
        }
        if (dig) hole = infested();
        if (hole == null && dino.tickCount >= next && dino.level().isDay() && !dino.isLeashed()) {
            next = dino.tickCount + PAUSE / 2 + dino.getRandom().nextInt(PAUSE);
            hole = soft();
        }
        if (hole == null) nextTry = dino.tickCount + 40;
        return hole != null;
    }

    @Override
    public boolean canContinueToUse() {
        return !over && fit();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        over = false;
        next(Part.GO);
    }

    @Override
    public void stop() {
        if (part == Part.PROBE && prey != null && prey.isAlive()) swallow();
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        hole = null;
        prey = null;
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(p == Part.LISTEN ? DinoAnimations.ACT_HEARKEN : p == Part.PROBE ? DinoAnimations.ACT_PROBE : DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }

    // ------------------------------------------------------------------ what there is to find
    @Nullable
    private LivingEntity loose() {
        LivingEntity best = null;
        double least = Double.MAX_VALUE;
        for (LivingEntity e : dino.level().getEntitiesOfClass(LivingEntity.class, dino.getBoundingBox().inflate(SEE, 2.0D, SEE), e -> e.isAlive() && vermin(e) && dino.getSensing().hasLineOfSight(e))) {
            double d = e.distanceToSqr(dino);
            if (d < least) {
                least = d;
                best = e;
            }
        }
        return best;
    }

    /** The nearest stone with a silverfish in it that it can get at: in the floor or in the foot of a wall. */
    @Nullable
    private BlockPos infested() {
        BlockPos b = dino.blockPosition(), best = null;
        double least = Double.MAX_VALUE;
        for (BlockPos p : BlockPos.betweenClosed(b.offset(-HEAR, -3, -HEAR), b.offset(HEAR, 0, HEAR))) {
            double d = p.distToCenterSqr(dino.position());
            if (d < least && dino.level().getBlockState(p).getBlock() instanceof InfestedBlock && !beyond.contains(p.asLong()) && open(p)) {
                least = d;
                best = p.immutable();
            }
        }
        return best;
    }

    private boolean open(BlockPos p) {
        if (dino.level().getBlockState(p.above()).isAir()) return true;
        for (Direction d : Direction.Plane.HORIZONTAL) if (dino.level().getBlockState(p.relative(d)).isAir() && dino.level().getBlockState(p.relative(d).below()).isSolid()) return true;
        return false;
    }

    private static boolean soft(BlockState s) {
        return s.is(BlockTags.DIRT) || s.is(BlockTags.SAND) || s.is(Blocks.GRAVEL) || s.is(Blocks.CLAY);
    }

    @Nullable
    private BlockPos soft() {
        for (int i = 0; i < 16; i++) {
            BlockPos p = dino.blockPosition().offset(dino.getRandom().nextInt(11) - 5, 0, dino.getRandom().nextInt(11) - 5);
            for (int y = 1; y >= -2; y--) if (soft(dino.level().getBlockState(p.above(y - 1))) && dino.level().getBlockState(p.above(y)).canBeReplaced() && dino.level().getFluidState(p.above(y)).isEmpty()) return p.above(y - 1);
        }
        return null;
    }

    // ------------------------------------------------------------------ what it does
    @Override
    public void tick() {
        ticks++;
        if (!(dino.level() instanceof ServerLevel level)) return;
        switch (part) {
            case GO -> {
                if (hole == null && (prey == null || !prey.isAlive()) || ticks > 160) {
                    if (hole != null) beyond.add(hole.asLong());
                    nextTry = dino.tickCount + (hole != null ? 20 : 100);
                    over = true;
                    return;
                }
                Vec3 to = hole != null ? Vec3.atCenterOf(hole) : prey.position();
                dino.getLookControl().setLookAt(to.x, to.y, to.z);
                double far = Math.hypot(to.x - dino.getX(), to.z - dino.getZ());
                if (far < REACH && Math.abs(to.y - dino.getY()) < 1.4D) {
                    next(hole != null ? Part.LISTEN : Part.SNAP);
                    return;
                }
                double speed = hole != null ? DinoSpecies.STROLL_MULT * 1.2D : 1.0D;
                if (far < 2.2D && dino.getNavigation().isDone()) dino.getMoveControl().setWantedPosition(to.x, dino.getY(), to.z, speed);
                else if (ticks % 8 == 1) dino.getNavigation().moveTo(to.x, hole != null ? hole.getY() + 1 : to.y, to.z, hole != null ? 0 : 1, speed);
            }
            case LISTEN -> {
                face(Vec3.atCenterOf(hole));
                if (level.getBlockState(hole).getBlock() instanceof InfestedBlock && ticks % 16 == 10) level.playSound(null, hole, SoundEvents.SILVERFISH_AMBIENT, dino.getSoundSource(), 0.25F, 1.5F);
                if (ticks >= LISTEN) next(Part.PROBE);
            }
            case PROBE -> {
                Vec3 at = Vec3.atCenterOf(hole);
                face(at);
                BlockState s = level.getBlockState(hole);
                if (ticks < OUT && ticks > DinoAnimations.BLEND + 10 && ticks % 5 == 0 && !s.isAir()) {
                    level.playSound(null, hole, s.getSoundType().getHitSound(), dino.getSoundSource(), 0.6F, 1.3F);
                    Vec3 m = snout();
                    level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s), m.x, m.y + 0.1D, m.z, 5, 0.08D, 0.05D, 0.08D, 0.02D);
                }
                if (ticks == OUT) out(level, s);
                if (prey != null && prey.isAlive()) {
                    if (ticks >= OUT + TOSS) swallow();
                }
                if (ticks >= CLIP) over = true;
            }
            case SNAP -> { // a loose one: one quick bite
                if (prey == null || !prey.isAlive()) {
                    over = true;
                    return;
                }
                face(prey.position());
                if (ticks == 1) dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
                if (ticks == 4) {
                    if (prey.distanceTo(dino) < REACH + 1.0D) swallow();
                    else next(Part.GO);
                }
                if (ticks > 14) over = true;
            }
        }
    }

    /** The prey leaves the hole; the stone is only stone from now on. */
    private void out(ServerLevel level, BlockState s) {
        Vec3 m = snout();
        if (s.getBlock() instanceof InfestedBlock stone) {
            level.setBlockAndUpdate(hole, stone.hostStateByInfested(s));
            Silverfish e = EntityType.SILVERFISH.create(level);
            if (e == null) return;
            Vec3 way = Vec3.directionFromRotation(0.0F, dino.getYRot());
            e.moveTo(m.x, dino.getY() + 0.2D, m.z, dino.getYRot() + 180.0F, 0.0F);
            AttributeInstance size = e.getAttribute(Attributes.SCALE);
            if (size != null) size.setBaseValue(0.5D); // a young one, no longer than the snout
            e.setDeltaMovement(way.x * 0.02D, 0.2D, way.z * 0.02D);
            level.addFreshEntity(e);
            prey = e;
            dino.playSound(SoundEvents.SILVERFISH_HURT, 0.8F, 1.4F);
            return;
        }
        if (!soft(s)) return;
        dino.feed(3.0F);
        dino.playSound(SoundEvents.FOX_EAT, 0.6F, 1.5F);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s), m.x, m.y + 0.2D, m.z, 10, 0.1D, 0.1D, 0.1D, 0.05D);
        if (dino.getRandom().nextInt(3) == 0) Block.popResource(level, BlockPos.containing(m.x, dino.getY() + 0.2D, m.z), new ItemStack(s.is(Blocks.GRAVEL) ? Items.FLINT : s.is(Blocks.CLAY) || s.is(Blocks.MUD) ? Items.CLAY_BALL : Items.STRING));
    }

    /** One bite; it leaves the insect no time to call the others. */
    private void swallow() {
        if (prey == null) return;
        dino.playSound(SoundEvents.FOX_BITE, 0.8F, 1.3F);
        if (dino.level() instanceof ServerLevel level) level.sendParticles(ParticleTypes.CRIT, prey.getX(), prey.getY() + 0.1D, prey.getZ(), 4, 0.05D, 0.05D, 0.05D, 0.05D);
        if (part == Part.PROBE) prey.discard(); // gone down whole
        else prey.kill();
        dino.feed(6.0F);
        prey = null;
    }

    private Vec3 snout() {
        return dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(0.5D * dino.getScale() * dino.getAgeScale()));
    }

    private void face(Vec3 to) {
        double x = to.x - dino.getX(), z = to.z - dino.getZ();
        if (Math.hypot(x, z) < 0.3D) return;
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), (float) (Mth.atan2(z, x) * Mth.RAD_TO_DEG) - 90.0F, 12.0F));
        dino.yBodyRot = dino.getYRot();
    }
}
