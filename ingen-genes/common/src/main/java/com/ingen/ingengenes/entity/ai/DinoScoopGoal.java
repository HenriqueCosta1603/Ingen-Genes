package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.animal.Dolphin;
import net.minecraft.world.entity.animal.WaterAnimal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.Comparator;
import java.util.EnumSet;
import java.util.List;

/**
 * Fishes the way a pelican does (Irritator, NewDinos.scoops): the halves of its lower jaw bow outwards when it opens and stretch the skin
 * between them into a landing net. It wades into shallow water, holds the snout slanting down just over it (ACT_WATCH), lets the fish gather,
 * and lunges through them ("scoop" animation): everything small in front of the snout ends in the bag. Alone it swallows the catch;
 * with hungry young about it carries the fish to them and brings them up again ("disgorge" animation).
 */
public class DinoScoopGoal extends Goal {
    private static final int WALK = 600;
    private static final int PATIENCE = 2400;
    /** Ticks into the "scoop" animation: jaws shut, catch swallowed, end. */
    private static final int SHUT = 14;
    private static final int SWALLOW = 29;
    private static final int END = 39;
    /** Ticks into the "disgorge" animation: the fish fall out, end. */
    private static final int DROP = 19;
    private static final int GIVEN = 49;
    /** As many fish fit into the bag. */
    private static final int BAG = 4;
    private static final float MEAL = 20.0F;
    /** How far from the water it looks for its young, in blocks. */
    private static final double NURSERY = 24.0D;

    private enum Phase { WADE, WATCH, SCOOP, CARRY, GIVE }

    private final BaseDinoEntity dino;
    private Phase phase = Phase.WADE;
    @Nullable
    private Vec3 stand;
    /** Dry ground where the young can eat; null if there is none close by. */
    @Nullable
    private Vec3 bank;
    @Nullable
    private BaseDinoEntity young;
    private float yaw;
    private int ticks;
    private int total;
    private int tries;
    private int nextTry;
    private int bag;
    private int readyAt;

    public DinoScoopGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private boolean calm() {
        return dino.getTarget() == null && dino.alarmTicks() <= 0 && dino.expelledTicks() <= 0 && !dino.isDinoSleeping() && !dino.isHeld()
                && !dino.isPassenger() && !dino.isLeashed() && dino.hurtTime == 0;
    }

    private double reach() {
        return NewDinos.get(dino.speciesId()).scoopAhead * dino.getAgeScale() * dino.getScale();
    }

    private Vec3 ahead(double blocks) {
        return dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(blocks));
    }

    @Override
    public boolean canUse() {
        if (dino.tickCount < readyAt || !calm()) return false;
        if (dino.getRandom().nextInt(reducedTickDelay(40)) != 0) return false;
        return (dino.hunger() >= 35.0F || hungryYoung() != null) && findPlace(18, 80);
    }

    /** The nearest of the places tried where it can stand in the water with open water under its snout. */
    private boolean findPlace(int range, int tried) {
        Vec3 from = dino.position(), found = null;
        double best = Double.MAX_VALUE;
        for (int i = 0; i < tried; i++) {
            BlockPos at = dino.blockPosition().offset(dino.getRandom().nextInt(range * 2 + 1) - range, 0, dino.getRandom().nextInt(range * 2 + 1) - range);
            for (int dy = 2; dy >= -4; dy--) {
                BlockPos top = at.above(dy);
                if (!isWater(top) || !dino.level().getBlockState(top.above()).isAir()) continue;
                BlockPos floor = top;
                while (isWater(floor.below()) && top.getY() - floor.getY() < 2) floor = floor.below();
                Vec3 s = Vec3.atBottomCenterOf(floor);
                double d = from.distanceToSqr(s);
                if (d < best && d > 2.0D && DinoWadeGoal.stands(dino, top.getY() - floor.getY() + 0.9D) && footing(floor)) {
                    int first = dino.getRandom().nextInt(8);
                    for (int k = 0; k < 8; k++) {
                        float turn = (first + k) * 45.0F;
                        Vec3 snout = s.add(Vec3.directionFromRotation(0.0F, turn).scale(reach()));
                        if (!isWater(BlockPos.containing(snout.x, top.getY() + 0.5D, snout.z)) || !isWater(BlockPos.containing(s.lerp(snout, 0.5D)).atY(top.getY()))) continue;
                        best = d;
                        found = s;
                        yaw = turn;
                        break;
                    }
                }
                break;
            }
        }
        if (found == null) return false;
        stand = found;
        return true;
    }

    /** Firm bottom, and water all round it, or it would come to rest on the edge of the bank. */
    private boolean footing(BlockPos floor) {
        int r = Mth.ceil(dino.getBbWidth() * 0.5D - 0.5D);
        for (BlockPos p : BlockPos.betweenClosed(floor.offset(-r, 0, -r), floor.offset(r, 0, r))) if (!isWater(p)) return false;
        return dino.level().getBlockState(floor.below()).isFaceSturdy(dino.level(), floor.below(), Direction.UP);
    }

    private boolean isWater(BlockPos pos) {
        return dino.level().getFluidState(pos).is(FluidTags.WATER) && dino.level().getBlockState(pos).getCollisionShape(dino.level(), pos).isEmpty();
    }

    /** The hungriest young one of its kind that it would feed. */
    @Nullable
    private BaseDinoEntity hungryYoung() {
        if (dino.growth() < 0.9F) return null;
        return brood(dino.position(), NURSERY).stream().min(Comparator.comparingDouble(o -> -o.hunger())).orElse(null);
    }

    private List<BaseDinoEntity> brood(Vec3 at, double r) {
        return dino.level().getEntitiesOfClass(BaseDinoEntity.class, new AABB(at, at).inflate(r, 6.0D, r),
                o -> o != dino && o.getType() == dino.getType() && o.isAlive() && o.growth() < 0.6F && o.hunger() >= 30.0F && !o.isDinoSleeping());
    }

    @Override
    public void start() {
        total = 0;
        tries = 0;
        bag = 0;
        young = null;
        enter(Phase.WADE);
    }

    private void enter(Phase next) {
        phase = next;
        ticks = 0;
        if (next == Phase.WATCH) nextTry = 90 + dino.getRandom().nextInt(110);
        dino.setDinoAction(next == Phase.WATCH || next == Phase.SCOOP ? DinoAnimations.ACT_WATCH : DinoAnimations.ACT_NONE);
    }

    @Override
    public boolean canContinueToUse() {
        if (stand == null || !calm() || total > PATIENCE) return false;
        return switch (phase) {
            case WADE, CARRY -> ticks <= WALK;
            case SCOOP, GIVE -> true;
            case WATCH -> {
                Player near = dino.level().getNearestPlayer(dino, 7.0D);
                yield (near == null || near.isSpectator() || !near.isSprinting()) && (dino.hunger() >= 10.0F || hungryYoung() != null) && dino.isInWater();
            }
        };
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void tick() {
        if (stand == null || !(dino.level() instanceof ServerLevel server)) return;
        total++;
        ticks++;
        switch (phase) {
            case WADE -> wade(stand);
            case WATCH -> watch();
            case SCOOP -> scoop(server);
            case CARRY -> carry();
            case GIVE -> give(server);
        }
    }

    private void wade(Vec3 to) {
        double off = dino.position().subtract(to).horizontalDistanceSqr();
        if (off > 0.15D) {
            boolean wet = dino.isInWater(); // slow steps, so that the fish do not hear it coming
            dino.setDinoAction(wet ? DinoAnimations.ACT_STALK : DinoAnimations.ACT_NONE);
            double pace = DinoSpecies.STROLL_MULT * (wet ? 0.9D : 1.3D);
            if (off < 6.0D) { // the path ends some way short of the place: the last steps go straight
                dino.getNavigation().stop();
                dino.getMoveControl().setWantedPosition(to.x, to.y, to.z, pace);
            } else if (ticks % 20 == 1 && !dino.getNavigation().moveTo(to.x, to.y, to.z, pace)) ticks = WALK + 1;
            else dino.getNavigation().setSpeedModifier(pace);
            return;
        }
        if (dino.dinoAction() == DinoAnimations.ACT_STALK) dino.setDinoAction(DinoAnimations.ACT_NONE);
        if (faces(yaw)) enter(Phase.WATCH);
    }

    /** Stands still and turns; true once it looks that way. */
    private boolean faces(float turn) {
        dino.getNavigation().stop();
        dino.setYRot(Mth.approachDegrees(dino.getYRot(), turn, 4.0F));
        dino.yBodyRot = dino.getYRot();
        dino.yHeadRot = dino.getYRot();
        dino.setXRot(0.0F);
        return Math.abs(Mth.degreesDifference(dino.getYRot(), turn)) <= 5.0F;
    }

    private void watch() {
        faces(yaw);
        if (tries >= 3) { // nothing more here: a few steps on
            tries = 0;
            if (findPlace(6, 40)) enter(Phase.WADE);
            else enter(Phase.WATCH);
            return;
        }
        if (ticks < 30) return;
        int near = fish().size();
        if (near >= 2 || near == 1 && ticks > 70 || ticks >= nextTry) { // better a shoal than one fish
            enter(Phase.SCOOP);
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.SCOOP);
        }
    }

    private void scoop(ServerLevel server) {
        faces(yaw);
        Vec3 at = ahead(reach());
        if (ticks == SHUT) {
            for (WaterAnimal fish : fish()) {
                if (bag >= BAG) break;
                fish.discard();
                bag++;
            }
            if (bag == 0 && dino.getRandom().nextFloat() < 0.5F) bag = 1; // too small to be seen from the bank
            double top = surface(at);
            server.sendParticles(ParticleTypes.SPLASH, at.x, top + 0.1D, at.z, 60, 0.6D, 0.1D, 0.6D, 0.15D);
            server.sendParticles(ParticleTypes.BUBBLE, at.x, top - 0.4D, at.z, 20, 0.5D, 0.2D, 0.5D, 0.05D);
            dino.playSound(SoundEvents.FISHING_BOBBER_SPLASH, 0.8F, 0.7F + dino.getRandom().nextFloat() * 0.2F);
        } else if (ticks > SHUT && ticks < SWALLOW && ticks % 2 == 0) { // the water runs out between the teeth
            double up = Mth.clamp((ticks - SHUT) / 10.0D, 0.2D, 1.0D) * dino.getBbHeight() * 0.8D;
            Vec3 bill = ahead(reach() * 0.85D);
            server.sendParticles(ParticleTypes.FALLING_WATER, bill.x, bill.y + 0.6D + up, bill.z, 5, 0.25D, 0.1D, 0.25D, 0.0D);
        } else if (ticks == SWALLOW && bag > 0) {
            young = hungryYoung();
            if (young == null) swallow(server);
        } else if (ticks > END) {
            tries++;
            enter(bag > 0 ? Phase.CARRY : Phase.WATCH);
        }
    }

    private void swallow(ServerLevel server) {
        Vec3 mouth = ahead(reach() * 0.8D).add(0.0D, dino.getBbHeight() * 1.1D, 0.0D);
        server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.COD)), mouth.x, mouth.y, mouth.z, 8, 0.15D, 0.15D, 0.15D, 0.04D);
        dino.playSound(SoundEvents.GENERIC_EAT, 0.7F, 0.7F);
        dino.feed(MEAL * bag);
        bag = 0;
    }

    /** Walks to the young one with the bag full; if it has gone or has eaten meanwhile, the catch is its own. */
    private void carry() {
        if (young == null || !young.isAlive() || young.hunger() < 20.0F) young = hungryYoung();
        if (young == null) {
            if (dino.level() instanceof ServerLevel server) swallow(server);
            enter(Phase.WADE);
            return;
        }
        if (ticks == 1) bank = findBank(young.position());
        if (bank != null && ticks < 200 && dino.position().subtract(bank).horizontalDistanceSqr() > 1.5D) {
            if (ticks % 10 == 1 && !dino.getNavigation().moveTo(bank.x, bank.y, bank.z, DinoSpecies.STROLL_MULT * 1.5D)) bank = null;
            return;
        }
        bank = null;
        Vec3 to = young.position().subtract(dino.position());
        if (to.horizontalDistance() > reach() * 1.2D) {
            if (ticks % 10 == 1) dino.getNavigation().moveTo(young, DinoSpecies.STROLL_MULT * 1.5D);
            return;
        }
        beg();
        // one that already hugs its legs comes round to the snout by itself
        if (to.horizontalDistance() < reach() * 0.5D ? faces(dino.getYRot()) : faces((float) (Mth.atan2(to.z, to.x) * Mth.RAD_TO_DEG) - 90.0F)) {
            enter(Phase.GIVE);
            dino.triggerAnim(DinoAnimations.ACTION, DinoAnimations.DISGORGE);
        }
    }

    /** Fish is handed over on land: the driest place near both, or null if it stands on land already or finds none. */
    @Nullable
    private Vec3 findBank(Vec3 near) {
        if (!dino.isInWater()) return null;
        Vec3 found = null;
        double best = Double.MAX_VALUE;
        int room = Mth.ceil(reach());
        for (int i = 0; i < 120; i++) {
            BlockPos at = dino.blockPosition().offset(dino.getRandom().nextInt(33) - 16, 3, dino.getRandom().nextInt(33) - 16);
            for (int k = 0; k < 6 && dino.level().getBlockState(at.below()).getCollisionShape(dino.level(), at.below()).isEmpty() && !isWater(at.below()); k++) at = at.below();
            if (!dry(at) || !dry(at.offset(room, 0, 0)) || !dry(at.offset(-room, 0, 0)) || !dry(at.offset(0, 0, room)) || !dry(at.offset(0, 0, -room))) continue;
            Vec3 p = Vec3.atBottomCenterOf(at);
            double d = p.distanceToSqr(dino.position()) + p.distanceToSqr(near);
            if (d < best) {
                best = d;
                found = p;
            }
        }
        return found;
    }

    private boolean dry(BlockPos at) {
        return dino.level().getFluidState(at).isEmpty() && dino.level().getBlockState(at).getCollisionShape(dino.level(), at).isEmpty()
                && dino.level().getBlockState(at.below()).isFaceSturdy(dino.level(), at.below(), Direction.UP);
    }

    /** The young come running to the snout. */
    private void beg() {
        if (ticks % 5 != 1) return;
        Vec3 snout = ahead(reach() * 1.1D);
        for (BaseDinoEntity o : dino.level().getEntitiesOfClass(BaseDinoEntity.class, dino.getBoundingBox().inflate(reach() * 1.5D),
                o -> o != dino && o.getType() == dino.getType() && o.isAlive() && o.growth() < 0.6F && !o.isDinoSleeping())) {
            o.getLookControl().setLookAt(dino);
            if (o.position().subtract(snout).horizontalDistanceSqr() < 0.6D) o.getNavigation().stop();
            else o.getNavigation().moveTo(snout.x, snout.y, snout.z, DinoSpecies.RUN_MULT * 0.8D);
        }
    }

    private void give(ServerLevel server) {
        dino.getNavigation().stop();
        dino.yBodyRot = dino.yHeadRot = dino.getYRot();
        if (ticks < GIVEN - 10) beg();
        if (ticks == DROP) {
            Vec3 at = ahead(reach());
            server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.COD)), at.x, at.y + 0.5D, at.z, 8 * bag, 0.3D, 0.2D, 0.3D, 0.05D);
            server.sendParticles(ParticleTypes.SPLASH, at.x, at.y + 0.3D, at.z, 12, 0.3D, 0.1D, 0.3D, 0.05D);
            dino.playSound(SoundEvents.SLIME_SQUISH, 0.9F, 0.7F);
            List<BaseDinoEntity> brood = brood(at, reach() * 1.2D);
            int left = bag;
            while (left > 0 && !brood.isEmpty()) {
                for (BaseDinoEntity o : brood) {
                    if (left-- <= 0) break;
                    o.feed(MEAL * 1.5F);
                    o.playSound(SoundEvents.GENERIC_EAT, 0.7F, 1.4F);
                }
                brood.removeIf(o -> o.hunger() < 5.0F);
            }
            if (left > 0 && server.getGameRules().getBoolean(GameRules.RULE_DOMOBLOOT)) { // what the young do not want stays on the ground
                ItemEntity item = new ItemEntity(server, at.x, at.y + 0.4D, at.z, new ItemStack(Items.COD, left), 0.0D, 0.1D, 0.0D);
                item.setDefaultPickUpDelay();
                server.addFreshEntity(item);
            }
            bag = 0;
        }
        if (ticks > GIVEN) enter(Phase.WADE);
    }

    private double surface(Vec3 at) {
        BlockPos p = BlockPos.containing(at);
        for (int i = 0; i < 3 && isWater(p.above()); i++) p = p.above();
        return p.getY() + 0.9D;
    }

    private boolean edible(WaterAnimal e) {
        return e.isAlive() && e.isInWater() && !e.hasCustomName() && !(e instanceof Dolphin) && e.getBbWidth() * e.getBbWidth() * e.getBbHeight() < 0.6D;
    }

    /** Whatever swims where the open jaws come down. */
    private List<WaterAnimal> fish() {
        Vec3 at = ahead(reach());
        return dino.level().getEntitiesOfClass(WaterAnimal.class, new AABB(at, at).inflate(1.5D, 1.5D, 1.5D), this::edible);
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_WATCH || dino.dinoAction() == DinoAnimations.ACT_STALK) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        readyAt = dino.tickCount + (tries > 0 || total > 200 ? 400 : 100);
        stand = null;
        young = null;
        bag = 0;
    }
}
