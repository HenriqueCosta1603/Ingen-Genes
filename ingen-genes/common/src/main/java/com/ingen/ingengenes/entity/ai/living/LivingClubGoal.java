package com.ingen.ingengenes.entity.ai.living;

import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.LivingHabits;
import com.ingen.ingengenes.entity.Smash;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;
import java.util.HashMap;
import java.util.Map;

/**
 * 2.0.78: the life of a mantis shrimp (LivingHabits.Dive.clubs). It digs a burrow in sand or gravel and looks out of it, goes out by day to feel for shells, hammers them open, and stuns small fish with a blow.
 * Whoever comes near sees the spots on its arms, then feels the clubs, through the glass of a tank as well. Two of a kind settle a quarrel by blows on the rolled-up tail; nobody is hurt, and the loser leaves its burrow.
 */
public class LivingClubGoal extends LivingSeabedGoal {
    private enum Act { STILL, ROAM, DIGGING, HOLE, FORAGE, HAMMER, CHASE, SMASH, THREAT, DASH, PAIR, SPAR }

    /** Ticks from the start of the clip until the first club lands. */
    private static final int LANDS = 6;
    private Act act = Act.STILL;
    private int ticks, last = 60, calmUntil, lookHole, together, blows;
    private Vec3 aim;
    private LivingEntity other;
    private BlockPos dug;
    private boolean deep, atPane;
    private ItemStack food = new ItemStack(Items.NAUTILUS_SHELL);
    private final Map<BlockPos, Integer> cracks = new HashMap<>();

    public LivingClubGoal(GeneAnimalEntity animal, LivingHabits.Dive how) {
        super(animal, how);
    }

    @Override
    public void start() {
        animal.getNavigation().stop();
        animal.diving = true;
        turn(Act.STILL, 40);
    }

    private void turn(Act to, int time) {
        act = to;
        ticks = 0;
        last = time;
        animal.setDinoSleeping(false);
        animal.setDinoAction(switch (to) {
            case DIGGING -> DinoAnimations.ACT_DIG;
            case HAMMER -> DinoAnimations.ACT_EAT;
            case THREAT -> DinoAnimations.ACT_DISPLAY;
            case DASH -> DinoAnimations.ACT_DIVE;
            default -> DinoAnimations.ACT_NONE;
        });
    }

    @Override
    public void tick() {
        ticks++;
        if (!(animal.level() instanceof ServerLevel level)) return;
        long now = level.getGameTime();
        if (animal.clutch != null && now >= animal.hatchAt) {
            animal.hatch(level);
            animal.fedUntil = 0L;
        }
        if (animal.opponent != null && act != Act.SPAR) turn(Act.SPAR, 400);
        else if (animal.frightened() && act != Act.DASH && act != Act.SMASH) hit(level, animal.getLastHurtByMob());
        else if ((act == Act.STILL || act == Act.ROAM || act == Act.FORAGE || act == Act.HAMMER || act == Act.CHASE) && ticks % 5 == 0 && animal.tickCount > calmUntil && !animal.isBaby()) {
            LivingEntity foe = foe(3.0D);
            if (foe != null) {
                other = foe;
                turn(Act.THREAT, 50);
                calmUntil = animal.tickCount + 160;
                animal.playSound(SoundEvents.GUARDIAN_AMBIENT_LAND, 0.35F, 0.5F); // the rumble
            }
        }
        switch (act) {
            case STILL -> {
                settle();
                if (ticks > 20 && ticks % 10 == 0 && !busy(level) && ticks > last) next(level);
            }
            case ROAM -> {
                if (ticks % 10 == 0 && busy(level) && act != Act.ROAM) return;
                if (aim == null || ticks > last || near(0.12D)) arrive(level);
                else walk(aim, how.cruise);
            }
            case DIGGING -> dig(level);
            case HOLE -> hole(level);
            case FORAGE -> forage(level);
            case HAMMER -> hammer(level);
            case CHASE -> chase();
            case SMASH -> smash(level);
            case THREAT -> threaten(level);
            case DASH -> dash(level);
            case PAIR -> pair(level);
            case SPAR -> spar(level);
        }
    }

    private boolean near(double sq) { return animal.position().subtract(aim).horizontalDistanceSqr() < sq && Math.abs(animal.getY() - aim.y) < 0.9D; }

    // ---- by itself
    private void arrive(ServerLevel level) {
        if (animal.home == null || aim == null || animal.home.distToCenterSqr(animal.position()) > 0.8D) {
            turn(Act.STILL, 60 + animal.getRandom().nextInt(120));
            return;
        }
        if (animal.home.equals(dug)) turn(Act.HOLE, stay());
        else turn(Act.DIGGING, 120);
    }

    private int stay() { return animal.clutch != null ? 400 : 500 + animal.getRandom().nextInt(900); }

    private void next(ServerLevel level) {
        if (animal.home != null && (animal.home.distSqr(animal.blockPosition()) > 1600.0D || !loose(animal.home) && !nook(animal.home))) animal.home = null;
        if (animal.home == null && --lookHole <= 0) {
            lookHole = 3;
            animal.home = place();
        }
        boolean in = animal.clutch != null || !level.isDay() || animal.isBaby();
        if (animal.home != null && (in || animal.getRandom().nextInt(3) == 0)) {
            aim = Vec3.atBottomCenterOf(animal.home);
            turn(Act.ROAM, 400);
            return;
        }
        if (animal.getRandom().nextInt(4) == 0) {
            turn(Act.STILL, 70);
            animal.setDinoAction(DinoAnimations.ACT_ALERT);
            return;
        }
        boolean hungry = level.getGameTime() >= animal.fedUntil && !animal.isBaby();
        for (int i = 0; i < 16; i++) {
            double a = animal.getRandom().nextDouble() * Math.PI * 2.0D, r = 1.5D + animal.getRandom().nextDouble() * 4.5D;
            BlockPos p = bottom(BlockPos.containing(animal.getX() + Math.cos(a) * r, animal.getY() + 1.2D, animal.getZ() + Math.sin(a) * r));
            if (p == null || animal.home != null && p.distSqr(animal.home) > 150.0D) continue;
            aim = Vec3.atBottomCenterOf(p);
            turn(hungry && loose(p) ? Act.FORAGE : Act.ROAM, 320);
            return;
        }
        turn(Act.STILL, 100);
    }

    /** Loose ground, two blocks of it. */
    private boolean loose(BlockPos p) { return water(p) && soft(p.below()) && (soft(p.below(2)) || solid(p.below(2))); }

    private boolean soft(BlockPos p) {
        BlockState s = animal.level().getBlockState(p);
        return s.is(BlockTags.SAND) || s.is(Blocks.GRAVEL) || s.is(Blocks.CLAY) || s.is(Blocks.MUD) || s.is(BlockTags.DIRT);
    }

    /** Not where another one lives already. */
    private BlockPos place() {
        BlockPos best = null, at = animal.blockPosition();
        double least = 1.0E9D;
        for (BlockPos p : BlockPos.betweenClosed(at.offset(-6, -3, -6), at.offset(6, 2, 6))) {
            if (!loose(p)) continue;
            double d = p.distSqr(at) + animal.getRandom().nextInt(16);
            for (net.minecraft.core.Direction side : net.minecraft.core.Direction.Plane.HORIZONTAL) if (solid(p.relative(side))) d -= 6.0D; // against a stone or a coral
            if (d >= least || !free(p)) continue;
            least = d;
            best = p.immutable();
        }
        return best != null ? best : findDen();
    }

    private boolean free(BlockPos p) {
        return animal.level().getEntitiesOfClass(GeneAnimalEntity.class, new net.minecraft.world.phys.AABB(p).inflate(3.0D), g -> g != animal && g.kind() == animal.kind() && g.home != null && g.home.distSqr(p) < 5.0D).isEmpty();
    }

    private void dust(ServerLevel level, int n) {
        BlockState s = level.getBlockState(BlockPos.containing(animal.getX(), animal.getY() - 0.4D, animal.getZ()));
        if (!s.isAir() && s.getFluidState().isEmpty()) level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, s), animal.getX(), animal.getY() + 0.08D, animal.getZ(), n, 0.18D, 0.04D, 0.18D, 0.05D);
    }

    private void dig(ServerLevel level) {
        settle();
        centre();
        if (animal.home == null) {
            turn(Act.STILL, 20);
            return;
        }
        if (!loose(animal.home)) last = 1; // a crack between stones is there already
        if (ticks % 5 == 0) dust(level, 6);
        if (ticks % 14 == 0) animal.playSound(SoundEvents.SAND_BREAK, 0.3F, 0.8F);
        if (ticks > last) {
            dug = animal.home;
            turn(Act.HOLE, stay());
        }
    }

    private void centre() {
        if (animal.home == null) return;
        Vec3 c = Vec3.atBottomCenterOf(animal.home).subtract(animal.position());
        if (c.horizontalDistanceSqr() > 0.004D) animal.setDeltaMovement(animal.getDeltaMovement().add(c.x * 0.03D, 0.0D, c.z * 0.03D));
    }

    /** In its burrow: both eyes and the clubs out; right down when something large passes, and by night. */
    private void hole(ServerLevel level) {
        settle();
        centre();
        if (animal.home == null || animal.home.distToCenterSqr(animal.position()) > 1.5D) {
            turn(Act.STILL, 10);
            return;
        }
        boolean sand = loose(animal.home);
        if (ticks % 5 == 1) {
            LivingEntity foe = foe(5.0D);
            boolean down = foe != null && (animal.distanceTo(foe) < 1.9F || animal.isBaby()) || !level.isDay() && foe == null && animal.clutch == null;
            if (down != deep) {
                deep = down;
                dust(level, 8);
            }
            if (sand) animal.setDinoAction(deep ? DinoAnimations.ACT_HIDE : DinoAnimations.ACT_LURK);
            else {
                animal.setDinoAction(DinoAnimations.ACT_REST);
                animal.setDinoSleeping(!level.isDay() && foe == null);
            }
            LivingEntity look = foe != null ? foe : level.getNearestPlayer(animal, 6.0D);
            if (look != null && !deep) aim = look.position();
        }
        if (aim != null && !deep) face(aim.subtract(animal.position()), 3.0F);
        if (animal.clutch != null && ticks % 30 == 0) level.sendParticles(ParticleTypes.BUBBLE, animal.getX(), animal.getY() + 0.2D, animal.getZ(), 3, 0.1D, 0.05D, 0.1D, 0.01D);
        if (ticks % 20 == 0 && !deep && busy(level)) return;
        if (ticks > last) turn(level.isDay() ? Act.STILL : Act.HOLE, level.isDay() ? 21 : stay());
    }

    /** Feels over the ground with its antennae; more often than not there is a shell. */
    private void forage(ServerLevel level) {
        if (animal.dinoAction() != DinoAnimations.ACT_SNIFF) {
            if (aim == null || ticks > last) {
                turn(Act.STILL, 40);
                return;
            }
            if (!near(0.15D)) {
                walk(aim, how.cruise);
                return;
            }
            animal.setDinoAction(DinoAnimations.ACT_SNIFF);
            ticks = 0;
            last = 90;
        }
        settle();
        if (ticks % 12 == 0) dust(level, 3);
        if (ticks <= last) return;
        if (animal.getRandom().nextInt(3) == 0) turn(Act.STILL, 30);
        else {
            food = new ItemStack(Items.NAUTILUS_SHELL);
            blows = 0;
            turn(Act.HAMMER, 160);
        }
    }

    /** Two blows a turn in the clip (ticks 7 and 27 of 80), then it picks out the meat. */
    private void hammer(ServerLevel level) {
        settle();
        int t = ticks % 80;
        boolean shell = food.is(Items.NAUTILUS_SHELL);
        if (t == 7 || t == 27) {
            Vec3 at = animal.position().add(Vec3.directionFromRotation(0.0F, animal.yBodyRot).scale(0.3D * animal.getScale()));
            level.sendParticles(ParticleTypes.BUBBLE, at.x, at.y + 0.05D, at.z, 6, 0.04D, 0.03D, 0.04D, 0.05D);
            if (shell) animal.playSound(SoundEvents.BONE_BLOCK_BREAK, 0.6F, 1.7F);
        }
        if (t > 44 && t % 9 == 0 || shell && (t == 7 || t == 27)) crumbs(level, food);
        if (ticks > last) {
            animal.heal(3.0F);
            animal.fedUntil = Math.max(animal.fedUntil, level.getGameTime() + 5000L + animal.getRandom().nextInt(4000));
            turn(Act.STILL, 80);
        }
    }

    // ---- love, food, quarrels
    private boolean busy(ServerLevel level) {
        if (animal.clutch != null || animal.isBaby() && act == Act.HOLE) return false;
        if (animal.isInLove()) {
            for (GeneAnimalEntity g : level.getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(12.0D), g -> g != animal && animal.canMate(g))) {
                other = g;
                together = 0;
                turn(Act.PAIR, 400);
                return true;
            }
        }
        for (ItemEntity i : level.getEntitiesOfClass(ItemEntity.class, animal.getBoundingBox().inflate(7.0D, 3.0D, 7.0D), i -> i.isInWater() && animal.isFood(i.getItem()))) {
            if (animal.distanceTo(i) < 0.9F) {
                food = i.getItem().copyWithCount(1);
                i.getItem().shrink(1);
                if (i.getItem().isEmpty()) i.discard();
                animal.fedUntil = level.getGameTime() + 6000L;
                turn(Act.HAMMER, 80);
            } else {
                aim = i.position();
                if (act != Act.ROAM) turn(Act.ROAM, 160);
            }
            return true;
        }
        Player p = level.getNearestPlayer(animal, 7.0D);
        if (p != null && !p.isSpectator() && p.isInWater() && (animal.isFood(p.getMainHandItem()) || animal.isFood(p.getOffhandItem()))) {
            if (animal.distanceTo(p) < 1.5F) {
                if (act != Act.STILL) turn(Act.STILL, 20);
                face(p.position().subtract(animal.position()), 12.0F);
            } else {
                aim = p.position();
                if (act != Act.ROAM) turn(Act.ROAM, 160);
            }
            return true;
        }
        if (animal.isBaby()) return false;
        if (level.isDay() && animal.tickCount > calmUntil && animal.getRandom().nextInt(4) == 0) {
            for (GeneAnimalEntity g : level.getEntitiesOfClass(GeneAnimalEntity.class, animal.getBoundingBox().inflate(4.0D, 1.5D, 4.0D), g -> g != animal && g.kind() == animal.kind() && g.isAlive() && !g.isBaby() && !g.isInLove() && g.clutch == null && g.opponent == null && g.isInWater())) {
                quarrel(g);
                return true;
            }
        }
        if (how.prey != null && level.getGameTime() >= animal.fedUntil) {
            LivingEntity fish = level.getEntitiesOfClass(LivingEntity.class, animal.getBoundingBox().inflate(5.0D, 1.5D, 5.0D), e -> e.isInWater() && !e.hasCustomName() && how.prey.test(e) && animal.hasLineOfSight(e)).stream()
                    .min(Comparator.comparingDouble(animal::distanceToSqr)).orElse(null);
            if (fish != null) {
                other = fish;
                blows = 0;
                turn(Act.CHASE, 200);
                return true;
            }
        }
        return false;
    }

    private void chase() {
        if (other == null || !other.isAlive() || !other.isInWater() || ticks > last || animal.distanceToSqr(other) > 60.0D) {
            animal.fedUntil = Math.max(animal.fedUntil, animal.level().getGameTime() + 600L); // it got away
            turn(Act.STILL, 40);
            return;
        }
        Vec3 way = other.position().subtract(animal.position());
        if (way.length() < reach(other) + 0.35D) {
            swing(other);
            return;
        }
        walk(other.position(), how.cruise * 3.0D);
        if (way.y > 0.4D) animal.setDeltaMovement(animal.getDeltaMovement().add(0.0D, 0.06D, 0.0D));
    }

    // ---- the blow
    private double reach(LivingEntity e) { return 0.45D * animal.getScale() + (animal.getBbWidth() + e.getBbWidth()) * 0.5D; }

    private void swing(LivingEntity at) {
        other = at;
        atPane = false;
        turn(Act.SMASH, 20);
        animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
    }

    private void smash(ServerLevel level) {
        if (other != null && ticks <= LANDS) {
            Vec3 way = other.position().subtract(animal.position());
            face(way, 40.0F);
            if (ticks < LANDS && way.horizontalDistance() > reach(other) * 0.8D) animal.setDeltaMovement(way.normalize().scale(0.09D));
            else settle();
        } else settle();
        if (ticks == LANDS && other != null && other.isAlive()) land(level);
        if (ticks <= last) return;
        if (atPane && other != null && other.isAlive()) { // the pane holds: once more
            turn(Act.THREAT, 50);
            return;
        }
        boolean food = other != null && how.prey != null && how.prey.test(other);
        if (food && !other.isAlive()) {
            this.food = new ItemStack(Items.TROPICAL_FISH);
            animal.fedUntil = level.getGameTime() + 6000L + animal.getRandom().nextInt(4000);
            turn(Act.HAMMER, 80);
        } else if (food && ++blows < 5) turn(Act.CHASE, 100);
        else if (other != null && other.isAlive() && animal.distanceTo(other) < 4.0F && !food) dashFrom(other);
        else turn(Act.STILL, 60);
    }

    private void land(ServerLevel level) {
        Vec3 from = animal.position().add(0.0D, animal.getBbHeight() * 0.5D, 0.0D);
        BlockHitResult wall = level.clip(new ClipContext(from, other.position().add(0.0D, Math.min(0.3D, other.getBbHeight() * 0.4D), 0.0D), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, animal));
        if (wall.getType() != HitResult.Type.MISS) {
            if (wall.getLocation().distanceTo(from) > 0.9D) return;
            Smash.burst(level, wall.getLocation().lerp(from, 0.15D), true, 0.12D);
            BlockPos p = wall.getBlockPos();
            if (level.getBlockState(p).is(Smash.BRITTLE)) crack(level, p);
            return;
        }
        if (animal.position().distanceTo(other.position()) > reach(other) + 0.5D) return;
        float hurt = (float) animal.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE) * animal.getScale();
        Smash.blow(animal, other, hurt, 40);
        if (!other.isAlive()) crumbs(level, new ItemStack(Items.TROPICAL_FISH));
    }

    /** Four blows and the pane of the aquarium gives way (never without mobGriefing). */
    private void crack(ServerLevel level, BlockPos p) {
        int n = cracks.merge(p.immutable(), 1, Integer::sum);
        animal.playSound(SoundEvents.GLASS_HIT, 1.0F, 1.2F);
        if (n >= 4 && level.getGameRules().getBoolean(GameRules.RULE_MOBGRIEFING)) {
            cracks.remove(p);
            level.destroyBlockProgress(animal.getId(), p, -1);
            Smash.shatter(level, p, animal);
        } else level.destroyBlockProgress(animal.getId(), p, Math.min(8, n * 3 - 1));
        atPane = n < 4;
    }

    // ---- enemies
    private void hit(ServerLevel level, LivingEntity by) {
        if (by != null && by.isAlive() && !animal.isBaby() && animal.distanceTo(by) < reach(by) + 0.8D && animal.getHealth() > animal.getMaxHealth() * 0.4F) swing(by);
        else dashFrom(by);
    }

    private void threaten(ServerLevel level) {
        settle();
        if (other == null || !other.isAlive()) {
            turn(Act.STILL, 30);
            return;
        }
        face(other.position().subtract(animal.position()), 14.0F);
        if (ticks <= 25) return;
        double d = animal.distanceTo(other);
        boolean pane = d < 3.4D && glass(level);
        if (d < reach(other) + 0.45D) swing(other);
        else if (pane) { // up to the glass, and at it
            walk(other.position(), how.cruise * 2.0D);
            if (ticks > last + 60 || animal.horizontalCollision && ticks > 30) {
                calmUntil = animal.tickCount + 60;
                swing(other);
            }
        } else if (ticks > last) {
            if (d < 3.4D) dashFrom(other);
            else turn(Act.STILL, 40);
        }
    }

    private boolean glass(ServerLevel level) {
        BlockHitResult w = level.clip(new ClipContext(animal.position().add(0.0D, 0.15D, 0.0D), other.position().add(0.0D, 0.3D, 0.0D), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, animal));
        return w.getType() != HitResult.Type.MISS && level.getBlockState(w.getBlockPos()).is(Smash.BRITTLE);
    }

    /** Home if there is one and the enemy is not in the way, otherwise anywhere; paddles and tail, close over the ground. */
    private void dashFrom(LivingEntity from) {
        Vec3 here = animal.position(), away = from == null ? Vec3.directionFromRotation(0.0F, animal.yBodyRot).reverse() : here.subtract(from.position()).multiply(1.0D, 0.0D, 1.0D).normalize();
        aim = null;
        if (animal.home != null && animal.home.equals(dug)) {
            Vec3 h = Vec3.atBottomCenterOf(animal.home);
            if (h.distanceToSqr(here) < 400.0D && (from == null || h.subtract(here).normalize().dot(away) > -0.5D || h.distanceToSqr(here) < 1.0D)) aim = h;
        }
        double far = 0.0D;
        for (int i = 0; i < 20 && aim == null || i < 20 && far > 0.0D; i++) {
            Vec3 way = away.yRot((animal.getRandom().nextFloat() - 0.5F) * (i < 10 ? 1.6F : 5.0F)).scale(3.0D + animal.getRandom().nextDouble() * 4.0D);
            BlockPos p = bottom(BlockPos.containing(here.add(way).add(0.0D, 1.0D, 0.0D)));
            if (p == null || blocked(here, p) || p.distToCenterSqr(here) <= far) continue;
            far = p.distToCenterSqr(here);
            aim = Vec3.atBottomCenterOf(p);
        }
        if (aim == null) aim = here.add(away.scale(2.0D));
        turn(Act.DASH, 70);
        calmUntil = animal.tickCount + 160;
        animal.playSound(SoundEvents.PLAYER_SPLASH, 0.15F, 1.8F);
    }

    /** Something solid on the way there. */
    private boolean blocked(Vec3 from, BlockPos to) {
        return animal.level().clip(new ClipContext(from.add(0.0D, 0.4D, 0.0D), Vec3.atCenterOf(to), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, animal)).getType() != HitResult.Type.MISS;
    }

    private void dash(ServerLevel level) {
        Vec3 way = aim.subtract(animal.position());
        double flat = way.horizontalDistance();
        double y = animal.horizontalCollision ? 0.12D : flat > 1.2D && ticks < 40 ? Mth.clamp(way.y + 0.35D, -0.1D, 0.1D) : -0.12D;
        Vec3 v = animal.getDeltaMovement(), go = way.multiply(1.0D, 0.0D, 1.0D).normalize().scale(Math.min(how.burst, flat * 0.35D));
        animal.setDeltaMovement(Mth.lerp(0.4D, v.x, go.x), y, Mth.lerp(0.4D, v.z, go.z));
        face(way, 45.0F);
        if (ticks % 3 == 0) level.sendParticles(ParticleTypes.BUBBLE, animal.getX(), animal.getY() + 0.1D, animal.getZ(), 3, 0.1D, 0.05D, 0.1D, 0.02D);
        if (ticks <= last && flat > 0.35D) return;
        if (animal.home != null && animal.home.equals(dug) && animal.home.distToCenterSqr(animal.position()) < 1.5D) {
            turn(Act.HOLE, stay());
            deep = true;
            animal.setDinoAction(DinoAnimations.ACT_HIDE);
        } else turn(Act.STILL, 100);
    }

    // ---- its own kind
    private void quarrel(GeneAnimalEntity g) {
        boolean lose = animal.getRandom().nextBoolean();
        long now = animal.level().getGameTime();
        animal.opponent = g;
        g.opponent = animal;
        animal.rivalSince = g.rivalSince = now;
        animal.firstBlow = true;
        g.firstBlow = false;
        animal.yields = lose;
        g.yields = !lose;
        turn(Act.SPAR, 400);
    }

    /** Show the arms, then blow for blow, 40 ticks each: one rolls up behind its tail, the other strikes it. Whoever gives in goes and leaves its burrow. */
    private void spar(ServerLevel level) {
        GeneAnimalEntity g = animal.opponent;
        long t = level.getGameTime() - animal.rivalSince;
        if (g == null || !g.isAlive() || g.opponent != animal && t < 385L || t > 420L || animal.frightened()) {
            animal.opponent = null;
            turn(Act.STILL, 60);
            return;
        }
        Vec3 way = g.position().subtract(animal.position());
        double close = (animal.getBbWidth() + g.getBbWidth()) * 0.5D + 0.30D * animal.getScale();
        if (t < 60L) {
            settle();
            face(way, 12.0F);
            animal.setDinoAction(DinoAnimations.ACT_DISPLAY);
            return;
        }
        if (t < 150L && way.horizontalDistance() > close) {
            animal.setDinoAction(DinoAnimations.ACT_NONE);
            walk(g.position(), how.cruise * 1.5D);
            if (animal.firstBlow) animal.rivalSince = g.rivalSince = level.getGameTime() - Math.min(t, 149L);
            return;
        }
        settle();
        face(way, 12.0F);
        if (t < 150L) return;
        int turn = (int) ((t - 150L) / 40L), at = (int) ((t - 150L) % 40L);
        if (turn >= 6) {
            animal.opponent = null;
            calmUntil = animal.tickCount + 1200;
            if (animal.yields) {
                if (g.home != null && animal.home != null && g.home.distSqr(animal.home) < 9.0D) animal.home = null;
                dashFrom(g);
            } else {
                turn(Act.STILL, 60);
                animal.setDinoAction(DinoAnimations.ACT_DISPLAY);
            }
            return;
        }
        boolean strikes = (turn % 2 == 0) == animal.firstBlow;
        animal.setDinoAction(strikes ? DinoAnimations.ACT_NONE : DinoAnimations.ACT_COIL);
        if (!strikes) return;
        if (at == 12) animal.triggerAnim(DinoAnimations.ACTION, DinoAnimations.ATTACK);
        if (at == 12 + LANDS) {
            Smash.burst(level, animal.position().lerp(g.position(), 0.6D).add(0.0D, 0.15D, 0.0D), true, 0.08D);
            animal.playSound(SoundEvents.BONE_BLOCK_HIT, 0.9F, 1.6F);
        }
    }

    private void pair(ServerLevel level) {
        if (!(other instanceof GeneAnimalEntity g) || !g.isAlive() || !animal.isInLove() || !g.isInLove() || ticks > last) {
            turn(Act.STILL, 60);
            return;
        }
        if (animal.distanceTo(g) > 0.9F) {
            animal.setDinoAction(DinoAnimations.ACT_NONE);
            walk(g.position(), how.cruise * 1.4D);
            return;
        }
        settle();
        face(g.position().subtract(animal.position()), 10.0F);
        if (animal.isMale()) { // shows her what he has
            animal.setDinoAction(DinoAnimations.ACT_DISPLAY);
            if (++together > 80) animal.spawnChildFromBreeding(level, g);
        }
    }
}
