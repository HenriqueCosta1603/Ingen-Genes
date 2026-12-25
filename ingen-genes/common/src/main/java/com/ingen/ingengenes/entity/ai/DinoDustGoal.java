package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;
import org.joml.Vector3f;

import java.util.EnumSet;

/**
 * Dust bath (Sauropelta, NewDinos.dusts): lies down on loose ground, scrapes with its fore feet, rolls its flanks into the dust, throws it over its
 * back with the tail, stands up and shakes (the "dustbath" animation). The dust stays on it for most of a day in the colour of that ground: standing
 * still on the same ground it is hard to make out from afar, and whoever bites it gets a cloud into the eyes (BaseDinoEntity.puff). Rain and water
 * wash it off. When one begins, the others of the herd come and bathe too, and the bare patch they leave is used again.
 * Elephants, bison and many birds bathe in dust; no trace of it is known for this animal, so this is a guess.
 */
public class DinoDustGoal extends Goal {
    private static final int CLIP = DinoAnimations.BLEND + 160;
    private static final int LIES = DinoAnimations.BLEND + 24;
    private static final int RISES = DinoAnimations.BLEND + 120;
    private static final int SHAKES = DinoAnimations.BLEND + 139;
    private static final int WALK = 300;
    private static final int RANGE = 10;

    private final BaseDinoEntity dino;
    @Nullable
    private Vec3 spot;
    private int walking;
    private int ticks;
    private int readyAt;

    public DinoDustGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld() && !dino.isInWater()
                && !dino.isPassenger() && !dino.isLeashed() && !dino.isInLove() && dino.hurtTime == 0 && !dino.level().isRainingAt(dino.blockPosition().above());
    }

    /** Ground that comes off as dust; grass has earth below it. Null for anything else. */
    @Nullable
    public static BlockState loose(BlockState ground) {
        if (ground.is(Blocks.GRASS_BLOCK)) return Blocks.DIRT.defaultBlockState();
        return ground.is(Blocks.DIRT) || ground.is(Blocks.COARSE_DIRT) || ground.is(Blocks.ROOTED_DIRT) || ground.is(Blocks.PODZOL) || ground.is(BlockTags.SAND) || ground.is(BlockTags.TERRACOTTA)
                || ground.is(Blocks.SNOW_BLOCK) ? ground : null;
    }

    /** Its colour, 0xRRGGBB. */
    public static int tone(Level level, BlockPos at, BlockState loose) {
        return loose.is(Blocks.COARSE_DIRT) || loose.is(Blocks.ROOTED_DIRT) || loose.is(Blocks.PODZOL) ? Blocks.DIRT.defaultBlockState().getMapColor(level, at).col : loose.getMapColor(level, at).col;
    }

    /** Grass and flowers do not matter: they get crushed. */
    private boolean bed(BlockPos ground) {
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                BlockPos at = ground.offset(dx, 0, dz);
                if (loose(dino.level().getBlockState(at)) == null) return false;
                BlockState over = dino.level().getBlockState(at.above());
                if (!over.getCollisionShape(dino.level(), at.above()).isEmpty() || !over.getFluidState().isEmpty()) return false;
            }
        }
        return true;
    }

    private boolean used(BlockPos ground) {
        BlockState s = dino.level().getBlockState(ground);
        return !s.is(Blocks.GRASS_BLOCK) && !s.is(Blocks.DIRT) && !s.is(Blocks.PODZOL);
    }

    @Override
    public boolean canUse() {
        if (dino.growth() < 0.15F || dino.dust() > 0.2F || dino.hunger() > 80.0F || dino.thirst() > 80.0F || !dino.onGround() || !calm()) return false;
        boolean together = false;
        for (BaseDinoEntity o : herd()) together |= o.dinoAction() == DinoAnimations.ACT_DUSTBATH;
        if (dino.tickCount < (together ? Math.min(readyAt, dino.tickCount) : readyAt) || dino.getRandom().nextInt(reducedTickDelay(together ? 20 : 200)) != 0) return false;
        spot = null;
        double best = Double.MAX_VALUE;
        for (int i = 0; i < 24; i++) {
            int dx = i == 0 ? 0 : dino.getRandom().nextInt(2 * RANGE + 1) - RANGE, dz = i == 0 ? 0 : dino.getRandom().nextInt(2 * RANGE + 1) - RANGE;
            for (int dy = 0; dy >= -2; dy--) {
                BlockPos at = dino.getBlockPosBelowThatAffectsMyMovement().offset(dx, dy + 1, dz);
                if (!bed(at) || !dino.level().canSeeSky(at.above())) continue;
                Vec3 to = new Vec3(at.getX() + 0.5D, at.getY() + 1.0D, at.getZ() + 0.5D);
                double cost = to.distanceTo(dino.position()) + (used(at) ? 0.0D : 12.0D);
                if (cost < best && room(to)) {
                    best = cost;
                    spot = to;
                }
                break;
            }
        }
        if (spot == null) readyAt = dino.tickCount + 200;
        return spot != null;
    }

    private java.util.List<BaseDinoEntity> herd() {
        return dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(16.0D, 4.0D, 16.0D), o -> o != dino && o.isAlive() && o.getType() == dino.getType());
    }

    /** Nobody lies there: the spines need space. */
    private boolean room(Vec3 at) {
        for (BaseDinoEntity o : herd()) {
            if (o.position().distanceTo(at) < (dino.getBbWidth() + o.getBbWidth()) * (o.dinoAction() == DinoAnimations.ACT_DUSTBATH ? 1.25D : 0.8D)) return false;
        }
        return true;
    }

    @Override
    public void start() {
        walking = 0;
        ticks = 0;
    }

    @Override
    public boolean canContinueToUse() {
        return spot != null && calm() && walking < WALK && ticks < CLIP;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (spot == null) return;
        if (ticks == 0) {
            walking++;
            double off = dino.position().subtract(spot).horizontalDistance();
            if (off > 0.9D) {
                if (off < 2.0D) {
                    dino.getNavigation().stop();
                    dino.getMoveControl().setWantedPosition(spot.x, spot.y, spot.z, DinoSpecies.STROLL_MULT);
                } else if (walking % 20 == 1 && (!room(spot) || !dino.getNavigation().moveTo(spot.x, spot.y, spot.z, DinoSpecies.STROLL_MULT))) {
                    walking = WALK;
                }
                return;
            }
        }
        dino.getNavigation().stop();
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        dino.setDinoAction(DinoAnimations.ACT_DUSTBATH);
        ticks++;
        if (!(dino.level() instanceof ServerLevel server)) return;
        BlockPos ground = BlockPos.containing(dino.getX(), dino.getY() - 0.1D, dino.getZ());
        BlockState loose = loose(server.getBlockState(ground));
        if (loose == null) {
            if (ticks < RISES) walking = WALK; // the bed is gone
            return;
        }
        int tone = tone(server, ground, loose);
        if (ticks == LIES) dino.playSound(SoundEvents.SAND_FALL, 1.4F, 0.5F);
        if (ticks > LIES && ticks < RISES) {
            if (ticks % 3 == 0) scrape(server, loose, tone);
            if (ticks % 14 == 0) dino.playSound(SoundEvents.BRUSH_SAND, 1.0F, 0.6F + dino.getRandom().nextFloat() * 0.2F);
            if (ticks % 8 == 0) dino.setDust(tone, Math.max(dino.dust(), Math.min(1.0F, (ticks - LIES) / (float) (RISES - LIES - 10))));
            if (ticks == LIES + 50) bare(server, ground);
        }
        if (ticks == SHAKES) {
            dino.setDust(tone, 1.0F);
            dino.playSound(SoundEvents.SAND_BREAK, 1.3F, 0.5F);
            readyAt = dino.tickCount + 2400;
        }
        if (ticks >= SHAKES && ticks < CLIP - 2) cloud(server, dino.position().add(0.0D, dino.getBbHeight() * 0.7D, 0.0D), tone, 5, dino.getBbWidth() * 0.6D, dino.getBbHeight() * 0.25D);
    }

    /** The fore feet throw it back, the tail throws it over the back. */
    private void scrape(ServerLevel server, BlockState loose, int tone) {
        Vec3 f = Vec3.directionFromRotation(0.0F, dino.yBodyRot), l = new Vec3(f.z, 0.0D, -f.x);
        double s = dino.getAgeScale() * dino.getScale(), side = ticks / 6 % 2 == 0 ? 0.75D : -0.75D;
        Vec3 foot = dino.position().add(f.scale(0.9D * s)).add(l.scale(side * s));
        BlockParticleOption bits = new BlockParticleOption(ParticleTypes.BLOCK, loose);
        server.sendParticles(bits, foot.x, foot.y + 0.1D, foot.z, 6, 0.2D * s, 0.05D, 0.2D * s, 0.1D);
        Vec3 tail = dino.position().add(f.scale(-1.9D * s)).add(l.scale(-side * 0.9D * s));
        server.sendParticles(bits, tail.x, tail.y + 0.15D, tail.z, 4, 0.3D * s, 0.05D, 0.3D * s, 0.15D);
        cloud(server, dino.position().add(f.scale(-0.8D * s)).add(0.0D, 0.9D * s, 0.0D), tone, 3, 0.8D * s, 0.35D * s);
    }

    public static void cloud(ServerLevel server, Vec3 at, int tone, int n, double wide, double high) {
        Vector3f c = new Vector3f((tone >> 16 & 255) / 255.0F, (tone >> 8 & 255) / 255.0F, (tone & 255) / 255.0F);
        server.sendParticles(new DustParticleOptions(c, 2.6F), at.x, at.y, at.z, n, wide, high, wide, 0.02D);
    }

    /** Nothing grows on a bath that is used: grass goes first, then the earth. */
    private void bare(ServerLevel server, BlockPos ground) {
        if (dino.growth() < 0.6F || !server.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) return;
        for (BlockPos at : BlockPos.betweenClosed(ground.offset(-1, 0, -1), ground.offset(1, 0, 1))) {
            boolean middle = at.distManhattan(ground) < 2;
            BlockState s = server.getBlockState(at), over = server.getBlockState(at.above());
            if (!s.is(Blocks.GRASS_BLOCK) && !s.is(Blocks.DIRT) || !middle && server.random.nextInt(2) == 0) continue;
            if (over.is(BlockTags.FLOWERS) || over.is(BlockTags.REPLACEABLE) && !over.isAir() && over.getFluidState().isEmpty()) server.destroyBlock(at.above(), false);
            if (server.getBlockState(at.above()).isAir()) server.setBlockAndUpdate(at, (s.is(Blocks.GRASS_BLOCK) ? Blocks.DIRT : Blocks.COARSE_DIRT).defaultBlockState());
        }
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_DUSTBATH) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        if (ticks < SHAKES) readyAt = dino.tickCount + (ticks > 0 ? 300 : 40); // somebody else took the place: looks for another
        spot = null;
    }
}
