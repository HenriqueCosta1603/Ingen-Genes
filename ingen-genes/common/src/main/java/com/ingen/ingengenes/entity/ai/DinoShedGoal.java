package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;

/**
 * Rubs the old horn off its armour on a log (Scelidosaurus, NewDinos.sheds). It does so by itself every now and then and leaves an armadillo scute behind. A player who shows it a worn piece of armour sends it to
 * the nearest log, a post of one block will do; as long as they stay close, every stroke mends the piece in the hand, or else the most worn piece they have on, by a twenty-fifth. Then the horn has to grow again:
 * half a day, which is not saved with the world.
 * Fact: a layer of horny skin lay over the bones of the armour (Martill, Batten & Loydell 2000; Norman 2020). Inferred: that it grew in layers and wore off, as on turtles and crocodiles. That the flakes mend armour is made up.
 */
public class DinoShedGoal extends Goal {
    private static final int RANGE = 16, REST = 12000;
    /** Clip "scuff" with the two hard pulls in it, and clip "molt" with the ticks in which the flakes fly. */
    private static final int ROUND = 40, PULL = 10, MOLT = DinoAnimations.BLEND + 34, FLY = DinoAnimations.BLEND + 8, FLOWN = DinoAnimations.BLEND + 26;
    private static final int ROUNDS = 5, ROUNDS_ALONE = 3;
    private static final double NEAR = 8.0D, SHARE = 0.04D;

    /** Where it stands, which way it looks, and the log at its left flank. */
    private record Place(Vec3 stand, float yaw, BlockPos log) {}

    private final BaseDinoEntity dino;
    private int nextOwn, grown, walking, rubbing, molting;
    @Nullable
    private Place place;
    @Nullable
    private Player asker;

    public DinoShedGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.nextOwn = 1200 + dino.getRandom().nextInt(REST);
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    public static boolean worn(ItemStack stack) {
        return stack.getItem() instanceof ArmorItem && stack.isDamaged();
    }

    /** The armour is shown. */
    public void offer(Player player) {
        if (place != null) {
            asker = player; // at it already: it goes on for them
            return;
        }
        if (dino.tickCount < grown) {
            player.displayClientMessage(Component.translatable("message.ingen_genes.shed.growing", dino.getDisplayName(), 1 + (grown - dino.tickCount) / 1200), true);
            return;
        }
        place = look();
        if (place != null) asker = player;
        player.displayClientMessage(Component.translatable(place == null ? "message.ingen_genes.shed.no_log" : "message.ingen_genes.shed.start", dino.getDisplayName()), true);
    }

    /** The nearest log with room beside it. */
    @Nullable
    private Place look() {
        Level level = dino.level();
        BlockPos o = dino.blockPosition();
        List<BlockPos> logs = new ArrayList<>();
        for (BlockPos p : BlockPos.betweenClosed(o.offset(-RANGE, -2, -RANGE), o.offset(RANGE, 2, RANGE)))
            if (level.getBlockState(p).is(BlockTags.LOGS) && level.getBlockState(p.below()).isFaceSturdy(level, p.below(), Direction.UP)) logs.add(p.immutable());
        logs.sort((a, b) -> Double.compare(a.distSqr(o), b.distSqr(o)));
        int tried = 0;
        double aside = 0.52D + dino.getBbWidth() / 2.0D;
        for (BlockPos log : logs) {
            if (++tried > 12) break;
            Place best = null;
            for (Direction d : Direction.Plane.HORIZONTAL) {
                Vec3 at = Vec3.atBottomCenterOf(log).subtract(Vec3.atLowerCornerOf(d.getCounterClockWise().getNormal()).scale(aside));
                if (!DinoSenses.firm(level, BlockPos.containing(at)) || !level.noCollision(dino, dino.getBoundingBox().move(at.x - dino.getX(), at.y + 0.05D - dino.getY(), at.z - dino.getZ()))) continue;
                if (best == null || at.distanceToSqr(dino.position()) < best.stand.distanceToSqr(dino.position())) best = new Place(at, d.toYRot(), log);
            }
            if (best == null) continue;
            Path path = dino.getNavigation().createPath(best.stand.x, best.stand.y, best.stand.z, 1);
            if (path != null && path.canReach()) return best;
        }
        return null;
    }

    @Override
    public boolean canUse() {
        if (place != null) return able(); // sent by a player
        if (dino.tickCount < nextOwn || dino.tickCount < grown || dino.growth() < 0.8F || !DinoGroomGoal.calm(dino) || dino.hunger() > 70.0F || dino.thirst() > 70.0F || !dino.level().isDay()) return false;
        nextOwn = dino.tickCount + 400 + dino.getRandom().nextInt(400);
        place = look();
        return place != null;
    }

    private boolean able() {
        boolean fit = dino.isAlive() && !dino.isInWater() && !dino.isPassenger() && !dino.isHeld() && !dino.isDinoSleeping() && dino.getTarget() == null && dino.alarmTicks() <= 0 && place != null && dino.level().getBlockState(place.log).is(BlockTags.LOGS);
        if (!fit) place = null;
        return fit;
    }

    @Override
    public boolean canContinueToUse() {
        return able() && walking < 600 && molting < MOLT;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        walking = rubbing = molting = 0;
    }

    @Override
    public void stop() {
        if (dino.dinoAction() == DinoAnimations.ACT_SCUFF || dino.dinoAction() == DinoAnimations.ACT_MOLT) dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
        if (rubbing > 0) grown = dino.tickCount + REST;
        nextOwn = dino.tickCount + (rubbing > 0 ? REST + dino.getRandom().nextInt(REST) : 600);
        place = null;
        asker = null;
    }

    @Override
    public void tick() {
        if (place == null) return;
        Vec3 off = place.stand.subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
        if (rubbing == 0 && off.lengthSqr() > 0.02D) {
            walking++;
            if (off.lengthSqr() < 4.0D || walking > 40 && dino.getNavigation().isDone()) {
                dino.getNavigation().stop();
                dino.getMoveControl().setWantedPosition(place.stand.x, place.stand.y, place.stand.z, DinoSpecies.STROLL_MULT);
            } else if (walking % 20 == 1) dino.getNavigation().moveTo(place.stand.x, place.stand.y, place.stand.z, DinoSpecies.STROLL_MULT * 1.5D);
            return;
        }
        dino.getNavigation().stop();
        float yaw = Mth.approachDegrees(dino.getYRot(), place.yaw, 6.0F);
        dino.setYRot(yaw);
        dino.yBodyRot = dino.yHeadRot = yaw;
        Vec3 dir = Vec3.directionFromRotation(0.0F, place.yaw);
        if (rubbing == 0 && Math.abs(Mth.degreesDifference(yaw, place.yaw)) > 2.0F) {
            walking++;
            dino.setDeltaMovement(dino.getDeltaMovement().multiply(0.3D, 1.0D, 0.3D));
            return;
        }
        if (molting > 0 || rubbing >= DinoAnimations.BLEND + ROUND * (asker != null ? ROUNDS : ROUNDS_ALONE)) {
            dino.setDeltaMovement(dino.getDeltaMovement().multiply(0.3D, 1.0D, 0.3D));
            molt();
            return;
        }
        dino.setDinoAction(DinoAnimations.ACT_SCUFF);
        int t = ++rubbing - DinoAnimations.BLEND;
        // forth and back along the log, a hand's breadth, in time with the clip
        double along = t <= 0 ? 0.0D : 0.16D * Math.sin(t * Math.PI / 10.0D);
        Vec3 to = off.add(dir.scale(along));
        dino.setDeltaMovement(to.x * 0.5D, dino.getDeltaMovement().y, to.z * 0.5D);
        if (t > 0 && t % (ROUND / 2) == PULL) stroke();
    }

    private void flakes(ServerLevel level, Vec3 at, int count, double spread, double speed) {
        level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.ARMADILLO_SCUTE)), at.x, at.y, at.z, count, spread, spread * 0.6D, spread, speed);
    }

    private void stroke() {
        if (!(dino.level() instanceof ServerLevel level) || place == null) return;
        dino.playSound(SoundEvents.ARMADILLO_BRUSH, 1.0F, 0.7F + dino.getRandom().nextFloat() * 0.2F);
        Vec3 log = Vec3.atCenterOf(place.log), touch = log.add(dino.position().subtract(log).multiply(1.0D, 0.0D, 1.0D).normalize().scale(0.6D));
        BlockState bark = level.getBlockState(place.log);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, bark), touch.x, touch.y, touch.z, 5, 0.15D, 0.2D, 0.15D, 0.03D);
        flakes(level, touch, 6, 0.2D, 0.06D);
        if (asker == null || !asker.isAlive() || asker.level() != level || asker.distanceTo(dino) > NEAR) return;
        ItemStack piece = piece(asker);
        if (piece.isEmpty()) return;
        piece.setDamageValue(piece.getDamageValue() - Math.max(1, (int) Math.round(piece.getMaxDamage() * SHARE)));
        level.sendParticles(ParticleTypes.HAPPY_VILLAGER, asker.getX(), asker.getY() + 1.1D, asker.getZ(), 4, 0.3D, 0.3D, 0.3D, 0.0D);
        level.playSound(null, asker.blockPosition(), SoundEvents.WOLF_ARMOR_REPAIR, asker.getSoundSource(), 0.7F, 1.0F);
        asker.displayClientMessage(Component.translatable("message.ingen_genes.shed.mended", piece.getHoverName(), 100 - 100 * piece.getDamageValue() / piece.getMaxDamage()), true);
    }

    /** In the hand, or else the most worn one on the body. */
    private static ItemStack piece(Player player) {
        if (worn(player.getMainHandItem())) return player.getMainHandItem();
        if (worn(player.getOffhandItem())) return player.getOffhandItem();
        ItemStack worst = ItemStack.EMPTY;
        for (ItemStack s : player.getArmorSlots())
            if (worn(s) && (worst.isEmpty() || s.getDamageValue() * worst.getMaxDamage() > worst.getDamageValue() * s.getMaxDamage())) worst = s;
        return worst;
    }

    private void molt() {
        dino.setDinoAction(DinoAnimations.ACT_MOLT);
        if (!(dino.level() instanceof ServerLevel level)) return;
        molting++;
        Vec3 back = dino.position().add(0.0D, dino.getBbHeight() * 0.8D, 0.0D);
        if (molting == FLY) {
            dino.playSound(SoundEvents.WOLF_SHAKE, 0.8F, 0.7F);
            dino.spawnAtLocation(new ItemStack(Items.ARMADILLO_SCUTE, asker != null ? 2 : 1), 0.4F);
        }
        if (molting >= FLY && molting <= FLOWN && molting % 3 == 0) flakes(level, back, 7, 0.45D, 0.12D);
    }
}
