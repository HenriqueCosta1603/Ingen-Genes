package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.List;

/**
 * The race (Ornithomimus, NewDinos.races). A grown one that sees somebody run by, on foot or mounted, comes alongside, matches the pace and races
 * for twelve seconds with its wings half open, now a little ahead, now a little behind. If it leads at the end, it cuts across in front of the one it
 * has beaten and dances with its wings up; if the player leads, it sheds a feather and the player runs with a tail wind for a minute.
 * It fits its pace to the rival: a walker who only sprints loses, one who also jumps can win, and so can a fast horse.
 * Now and then two of a herd race each other to a place some way off and back, twice.
 * Fact: pronghorns run along with cars, and the one that has passed the other crosses in front of it, "emphasizing its victory" (Outside Bozeman, "Born to Run");
 * ostriches steer and brake with their wings (Schaller 2010); only grown Ornithomimus had wings. That Ornithomimus raced is a guess.
 */
public class DinoRaceGoal extends Goal {
    private static final double SEE = 22.0D;
    private static final int LENGTH = 240;
    private static final int REST = 2400;
    /** Metres per second of a rival that counts as running, and the pace set against one on foot or mounted. A sprint is 5.6, with jumps 7.1; a horse 4.9 to 14.5. */
    private static final double RUNNING = 4.6D, FOOT = 6.05D, MOUNTED = 11.0D;
    private static final double LANE = 3.4D;
    private static final int DANCE = 120;

    private enum Part { JOIN, RACE, CROSS, PULL_UP, DANCE, LOST }

    /** Two of a herd, the place where they turn, and the start, where they finish. */
    public static final class Heat {
        private final BaseDinoEntity one, two;
        private final Vec3 turn, finish;
        @Nullable
        private BaseDinoEntity winner;

        private Heat(BaseDinoEntity one, BaseDinoEntity two, Vec3 turn) {
            this.one = one;
            this.two = two;
            this.turn = turn;
            this.finish = one.position();
        }
    }

    private final BaseDinoEntity dino;
    @Nullable
    private Player rival;
    private Vec3 seen = Vec3.ZERO;
    private int seenAt;
    private Part part = Part.JOIN;
    private int ticks;
    private int readyAt;
    private int nextHeat;
    private int slow;
    private boolean first;
    private int legs;
    private double side = 1.0D;
    private double wave;
    /** Where the rival is heading, and how fast, both smoothed. */
    private Vec3 heading = Vec3.ZERO;
    private double pace;
    private Vec3 last = Vec3.ZERO;
    private Vec3 goal = Vec3.ZERO;

    public DinoRaceGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.nextHeat = 1200 + dino.getRandom().nextInt(4800);
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private static boolean fit(BaseDinoEntity d) {
        return d.isAlive() && d.growth() >= 0.8F && d.getTarget() == null && d.alarmTicks() <= 0 && d.expelledTicks() <= 0 && !d.isDinoSleeping() && !d.isHeld()
                && !d.isInWater() && !d.isPassenger() && !d.isVehicle() && !d.isLeashed() && !d.isInLove() && d.hurtTime == 0;
    }

    /** What carries the player, or the player. */
    private static Entity mover(Player p) {
        return p.getRootVehicle();
    }

    private static boolean canRace(Player p) {
        return p.isAlive() && !p.isSpectator() && !p.isFallFlying() && !p.getAbilities().flying && !p.isInWater();
    }

    // ------------------------------------------------------------------ goal
    @Override
    public boolean canUse() {
        if (!fit(dino) || !dino.level().isDay()) {
            rival = null;
            return false;
        }
        if (dino.heat() != null) return true; // the other one has asked
        if (dino.hunger() < 85.0F && dino.thirst() < 85.0F) {
            if (dino.tickCount >= readyAt && spot()) return true;
            if (dino.tickCount >= nextHeat) {
                nextHeat = dino.tickCount + 2400 + dino.getRandom().nextInt(4800);
                return ask();
            }
        }
        return false;
    }

    /** Somebody who has kept running for a second. */
    private boolean spot() {
        if (rival != null) {
            int dt = dino.tickCount - seenAt;
            if (dt < 20) return false;
            Vec3 way = rival.position().subtract(seen).multiply(1.0D, 0.0D, 1.0D);
            Player p = rival;
            rival = null;
            if (!canRace(p) || p.distanceToSqr(dino) > SEE * SEE * 1.6D || way.length() / dt * 20.0D < RUNNING) return false;
            int others = 0;
            for (BaseDinoEntity m : DinoSenses.mates(dino, 32.0D)) if (m.dinoAction() == DinoAnimations.ACT_RACE || m.dinoAction() == DinoAnimations.ACT_WALTZ) others++;
            if (others > 0) return false; // one at a time
            rival = p;
            heading = way.normalize();
            pace = way.length() / dt;
            return true;
        }
        Player p = dino.level().getNearestPlayer(dino, SEE);
        if (p == null || !canRace(p) || p == dino.getLastHurtByMob() || !dino.getSensing().hasLineOfSight(p)) return false;
        rival = p;
        seen = p.position();
        seenAt = dino.tickCount;
        return false;
    }

    /** Two of the herd: a place 13 to 17 blocks off that can be reached. No farther: it finds no path beyond its FOLLOW_RANGE, about 19. */
    private boolean ask() {
        List<BaseDinoEntity> herd = DinoSenses.mates(dino, 12.0D);
        herd.removeIf(d -> d.heat() != null || !fit(d) || d.hungry());
        if (herd.isEmpty()) return false;
        BaseDinoEntity other = herd.get(dino.getRandom().nextInt(herd.size()));
        for (int i = 0; i < 8; i++) {
            double a = dino.getRandom().nextDouble() * Math.PI * 2.0D, r = 13.0D + dino.getRandom().nextInt(5);
            BlockPos to = dino.level().getHeightmapPos(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, BlockPos.containing(dino.getX() + Math.cos(a) * r, dino.getY(), dino.getZ() + Math.sin(a) * r));
            if (Math.abs(to.getY() - dino.getY()) > 4 || !DinoSenses.firm(dino.level(), to)) continue;
            var path = dino.getNavigation().createPath(to, 2);
            if (path == null || !path.canReach()) continue;
            Heat h = new Heat(dino, other, Vec3.atBottomCenterOf(to));
            dino.heat(h);
            other.heat(h);
            dino.callSound();
            return true;
        }
        return false;
    }

    @Override
    public boolean canContinueToUse() {
        if (!fit(dino)) return false;
        if (part == Part.DANCE) return ticks < DANCE;
        if (part == Part.LOST) return ticks < 60;
        if (dino.heat() != null) return ticks < 400;
        return rival != null && rival.isAlive() && rival.level() == dino.level() && ticks < 600;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        next(Part.JOIN);
        slow = 0;
        legs = 0;
        wave = dino.getRandom().nextDouble() * Math.PI * 2.0D;
        if (dino.heat() != null || rival == null) return;
        last = mover(rival).position();
        side = dino.position().subtract(last).dot(across()) >= 0.0D ? 1.0D : -1.0D;
        dino.callSound();
    }

    @Override
    public void stop() {
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.setAggressive(false);
        dino.getNavigation().stop();
        dino.heat(null);
        rival = null;
        readyAt = dino.tickCount + REST;
    }

    private void next(Part p) {
        part = p;
        ticks = 0;
        dino.setDinoAction(p == Part.DANCE ? DinoAnimations.ACT_WALTZ : p == Part.LOST ? DinoAnimations.ACT_NONE : DinoAnimations.ACT_RACE);
        if (p == Part.DANCE || p == Part.LOST) dino.getNavigation().stop();
    }

    private Vec3 across() {
        return new Vec3(-heading.z, 0.0D, heading.x);
    }

    /** Runs there at so many metres per second. */
    private void run(Vec3 to, double speed) {
        double mult = Math.sqrt(speed / 43.17D) / Math.max(0.01D, dino.getAttributeValue(Attributes.MOVEMENT_SPEED)); // see DinoSpecies.SPEED_FACTOR
        dino.setAggressive(true);
        if (ticks % 4 == 1 || dino.getNavigation().isDone()) dino.getNavigation().moveTo(to.x, to.y, to.z, mult);
        else dino.getNavigation().setSpeedModifier(mult);
    }

    private double top() {
        double s = dino.getAttributeValue(Attributes.MOVEMENT_SPEED) * 2.0D;
        return 43.17D * s * s;
    }

    @Override
    public void tick() {
        ticks++;
        if (part == Part.DANCE) {
            dance();
            return;
        }
        if (part == Part.LOST) {
            if (rival != null) dino.getLookControl().setLookAt(rival, 30.0F, 30.0F);
            return;
        }
        if (dino.heat() != null) {
            heat(dino.heat());
            return;
        }
        if (rival == null) return;
        Entity body = mover(rival);
        Vec3 moved = body.position().subtract(last).multiply(1.0D, 0.0D, 1.0D);
        last = body.position();
        if (moved.lengthSqr() > 0.0025D && moved.lengthSqr() < 4.0D) heading = heading.scale(0.86D).add(moved.normalize().scale(0.14D)).normalize();
        pace += (Math.min(1.0D, moved.length()) - pace) * 0.12D;
        double his = pace * 20.0D;
        Vec3 off = dino.position().subtract(body.position());
        double lead = off.dot(heading), gap = Math.max(LANE, body.getBbWidth() * 0.5D + 2.4D);
        dino.getLookControl().setLookAt(rival, 20.0F, 20.0F);
        slow = his < 2.6D ? slow + 1 : 0;
        switch (part) {
            case JOIN -> {
                if (slow > 30 || ticks > 240 || !canRace(rival)) {
                    rival = null;
                    return;
                }
                run(body.position().add(heading.scale(Math.max(0.0D, lead) + 6.0D)).add(across().scale(side * gap)), Math.min(top(), lead > 1.0D ? Math.max(2.5D, his - 0.5D * lead) : Math.max(his, 5.0D) + 3.5D));
                if (Math.abs(lead) < 3.0D && off.horizontalDistanceSqr() < 49.0D && ticks > 5) {
                    next(Part.RACE);
                    dino.callSound();
                    rival.displayClientMessage(Component.translatable("message.ingen_genes.race.start", dino.getDisplayName()), true);
                }
            }
            case RACE -> {
                if (slow > 40 || !canRace(rival) || off.horizontalDistanceSqr() > 900.0D) { // gave up
                    rival = null;
                    return;
                }
                double own = (rival.isPassenger() ? MOUNTED : FOOT) * (1.0D + 0.10D * Math.sin(ticks * 0.045D + wave));
                if (lead > 6.0D) own = Math.min(own, his * 0.92D); // no fun without a rival beside it
                if (lead < -7.0D) own = Math.max(own, his + 0.4D);
                run(body.position().add(heading.scale(Math.max(0.0D, lead) + 7.0D)).add(across().scale(side * gap)), Math.min(top(), own));
                if (ticks % 20 == 0 && dino.level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.CLOUD, dino.getX(), dino.getY() + 0.1D, dino.getZ(), 2, 0.2D, 0.0D, 0.2D, 0.01D);
                if (ticks < LENGTH) return;
                first = lead > 0.0D;
                if (first) {
                    rival.displayClientMessage(Component.translatable("message.ingen_genes.race.lost", dino.getDisplayName()), true);
                    next(Part.CROSS);
                } else {
                    won(rival, body);
                    goal = dino.position().add(heading.scale(5.0D)).add(across().scale(side * 2.0D));
                    next(Part.PULL_UP);
                }
            }
            case CROSS -> { // over to the other side, close in front of the beaten one
                run(body.position().add(heading.scale(9.0D)).add(across().scale(-side * (gap + 1.0D))), Math.min(top(), Math.max(his, 5.0D) + 4.0D));
                if (off.dot(across()) * side < -1.5D || ticks > 80) {
                    goal = dino.position().add(heading.scale(7.0D)).add(across().scale(-side * 7.0D));
                    next(Part.PULL_UP);
                }
            }
            case PULL_UP -> {
                run(goal, 4.0D);
                if (dino.position().subtract(goal).horizontalDistanceSqr() < 4.0D || ticks > 50) next(first ? Part.DANCE : Part.LOST);
            }
            default -> { }
        }
    }

    /** The player was faster: a feather, and wind in the back. */
    private void won(Player p, Entity body) {
        p.displayClientMessage(Component.translatable("message.ingen_genes.race.won", dino.getDisplayName()), true);
        dino.playSound(SoundEvents.PARROT_AMBIENT, 1.0F, 0.5F);
        dino.level().playSound(null, p.blockPosition(), SoundEvents.PLAYER_LEVELUP, dino.getSoundSource(), 0.6F, 1.4F);
        ItemStack feather = new ItemStack(Items.FEATHER); // straight into the hand: at this speed nobody turns back for it
        if (!p.getInventory().add(feather)) p.drop(feather, false);
        if (dino.level() instanceof ServerLevel server) server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.FEATHER)), dino.getX(), dino.getY() + dino.getBbHeight() * 0.6D, dino.getZ(), 12, 0.3D, 0.3D, 0.3D, 0.08D);
        MobEffectInstance wind = new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 1200, 0);
        p.addEffect(wind);
        if (body instanceof LivingEntity mount && mount != p) mount.addEffect(new MobEffectInstance(wind));
    }

    private void heat(Heat h) {
        BaseDinoEntity other = h.one == dino ? h.two : h.one;
        if (h.winner == null && (!other.isAlive() || other.heat() != h)) {
            dino.heat(null);
            return;
        }
        if (h.winner != null) {
            dino.heat(null);
            rival = null;
            next(h.winner == dino ? Part.DANCE : Part.LOST);
            return;
        }
        if (ticks < 20) { // side by side first
            dino.getLookControl().setLookAt(other, 30.0F, 30.0F);
            dino.setDinoAction(DinoAnimations.ACT_ALERT);
            return;
        }
        if (dino.dinoAction() != DinoAnimations.ACT_RACE) dino.setDinoAction(DinoAnimations.ACT_RACE);
        Vec3 to = legs % 2 == 1 ? h.finish : h.turn;
        if (h.two == dino) { // each in its own lane
            Vec3 way = h.finish.subtract(h.turn).normalize();
            to = to.add(-way.z * 2.5D, 0.0D, way.x * 2.5D);
        }
        run(to, top() * (0.62D + 0.10D * Math.sin(ticks * 0.06D + wave)));
        if (dino.position().subtract(to).horizontalDistanceSqr() > 9.0D) return;
        if (++legs >= 4) h.winner = dino;
    }

    /** Turns once in three seconds, stepping high. */
    private void dance() {
        dino.getNavigation().stop();
        dino.setAggressive(false);
        if (ticks <= DinoAnimations.BLEND) return;
        float yaw = Mth.wrapDegrees(dino.getYRot() + 6.0F * (float) side);
        dino.setYRot(yaw);
        dino.yBodyRot = yaw;
        dino.yHeadRot = yaw;
        if (ticks % 30 == 10) dino.callSound();
        if (ticks % 15 == 5) dino.playSound(SoundEvents.PARROT_FLY, 0.7F, 0.6F);
    }
}
