package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

/**
 * Tug-of-war (Tarbosaurus, NewDinos.tugs). Two adults take a body between them, lock their jaws on either side and haul in turn until
 * it tears; each throws its piece up and swallows it, and what falls down feeds the young and small hunters. A torn body is eaten
 * faster by everyone (DinoCarcassGoal). A player who holds out a bone can take the other end: walk backwards to win, crouch to brace.
 * Known is the lock in the lower jaw, a ridge of the angular that fits into the dentary, so that it did not bend when pulled lengthwise
 * (Hurum and Sabath 2003). That two of them pulled at one body is a guess after crocodiles and hyenas.
 */
public class DinoTugGoal extends Goal {
    /** Clip "tug" in ticks: one haul and one haul given back. The second animal starts half a clip later, so they pull in turn. */
    private static final int CLIP = 40;
    private static final int HALF = CLIP / 2;
    private static final int HAULS = 4;
    private static final int TEARS = DinoAnimations.BLEND + HALF + CLIP * HAULS;
    /** Clip "toss": the piece leaves the jaws, is caught again, the end. */
    private static final int TOSS = 48;
    private static final int THROWN = 15;
    private static final int CAUGHT = 24;
    /** How far the snout goes back with each haul, in metres (measured on the clip). */
    private static final double HAUL = 0.31D;
    private static final int PULLS = 2;
    private static final float PIECE = 0.05F;
    /** Lightest body worth the trouble, in parts of its own mass. */
    private static final double WORTH_IT = 0.08D;
    /** Height of the middle of the trunk above the ground, in parts of the height of the living animal. */
    private static final double TRUNK = 0.6D;
    private static final double SEARCH = 24.0D;
    /** The game with a player: hauled so far apart or together wins it; longest time. */
    private static final int SCORE = 40;
    private static final int GAME = 300;

    /** One contest over a body; both hold the same. */
    private static final class Contest {
        final BaseDinoEntity a, b, body;
        final Vec3 atA, atB, ahead;
        final long until;
        boolean readyA, readyB, over;
        /** Game time of the first haul, 0 while they still find their places. */
        long begin;
        double shift;

        Contest(BaseDinoEntity a, BaseDinoEntity b, BaseDinoEntity body, Vec3 atA, Vec3 atB, Vec3 ahead) {
            this.a = a;
            this.b = b;
            this.body = body;
            this.atA = atA;
            this.atB = atB;
            this.ahead = ahead;
            this.until = a.level().getGameTime() + 500L;
        }
    }

    /** What an animal keeps about it between two contests. */
    public static final class State {
        @Nullable
        private Contest contest;
        @Nullable
        private Player player;
        private long restUntil;
        /** What it tore off and has yet to swallow. */
        private ItemStack won = ItemStack.EMPTY;

        /** A player holds out a bone; false if it does not care now. */
        public boolean offer(BaseDinoEntity dino, Player with) {
            if (contest != null || player != null || dino.growth() < 0.8F || dino.level().getGameTime() < restUntil || !calm(dino)) return false;
            player = with;
            return true;
        }
    }

    private final BaseDinoEntity dino;
    private int ticks;
    /** Game with a player: ticks since it bit, who is ahead (above 0 the player), ticks since the end of it. */
    private int played;
    private int score;
    private int tossing;
    private ItemStack prize = ItemStack.EMPTY;
    @Nullable
    private ItemEntity piece;

    public DinoTugGoal(BaseDinoEntity dino) {
        this.dino = dino;
        this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    private long now() {
        return dino.level().getGameTime();
    }

    private static boolean calm(BaseDinoEntity d) {
        return DinoGroomGoal.calm(d) && d.expelledTicks() <= 0;
    }

    private static boolean ready(BaseDinoEntity d) {
        State s = d.tugging();
        return d.growth() >= 0.8F && s.contest == null && s.player == null && calm(d) && d.level().getGameTime() >= s.restUntil;
    }

    private boolean worthIt(BaseDinoEntity b) {
        return !b.isRemoved() && b.meat() > 0.0F && b.timesOpened() < PULLS && !b.isInWater() && b.bodyMass() >= dino.bodyMass() * WORTH_IT;
    }

    private static double size(BaseDinoEntity d) {
        return d.getAgeScale() * d.getScale();
    }

    private static double spot(BaseDinoEntity d, BaseDinoEntity body) {
        return NewDinos.tugReach(d.speciesId()) * size(d) + body.getBbWidth() * 0.25D;
    }

    /** The middle of the trunk of a dead body: it lies on its left side, beside the place where it stood. */
    private static Vec3 trunk(BaseDinoEntity body) {
        return body.position().add(Vec3.directionFromRotation(0.0F, body.yBodyRot - 90.0F).scale(body.getBbHeight() * TRUNK));
    }

    @Nullable
    private Contest propose() {
        BaseDinoEntity body = dino.freshKill();
        if (body == null && dino.hunger() >= 30.0F) body = DinoSenses.findCarcass(dino, 32.0D);
        if (body == null || !worthIt(body)) return null;
        BaseDinoEntity with = null;
        for (BaseDinoEntity o : DinoSenses.mates(dino, SEARCH)) {
            if (o.hunger() >= 20.0F && ready(o) && (with == null || o.distanceToSqr(body) < with.distanceToSqr(body))) with = o;
        }
        if (with == null) return null;
        for (BaseDinoEntity o : dino.level().getEntitiesOfClass(BaseDinoEntity.class, body.getBoundingBox().inflate(10.0D), BaseDinoEntity::isAlive)) {
            if (o.getType() != dino.getType() && o.eatingFrom() == body && o.dominance() > dino.dominance()) return null; // somebody stronger feeds there
        }
        Vec3 mid = trunk(body), way = Vec3.directionFromRotation(0.0F, body.yBodyRot + 90.0F); // one at its back, one at its belly
        if (dino.position().subtract(mid).dot(way) > 0.0D) way = way.reverse();
        for (int i = 0; i < 12; i++) { // turns the line until both have room
            Vec3 w = way.yRot((i + 1) / 2 * (i % 2 == 0 ? 1 : -1) * 0.5F);
            Vec3 a = DinoPairGoal.floor(dino, mid.subtract(w.scale(spot(dino, body)))), b = DinoPairGoal.floor(with, mid.add(w.scale(spot(with, body))));
            if (a != null && b != null && Math.abs(a.y - b.y) <= 1.0D) return new Contest(dino, with, body, a, b, w);
        }
        return null;
    }

    @Override
    public boolean canUse() {
        State s = dino.tugging();
        if (s.contest != null && s.contest.over) s.contest = null;
        if (!calm(dino)) {
            s.player = null;
            return false;
        }
        if (s.player != null || s.contest != null) return true;
        if (dino.getRandom().nextInt(reducedTickDelay(20)) == 0 && ready(dino)) {
            Contest c = propose();
            if (c != null) c.a.tugging().contest = c.b.tugging().contest = c;
        }
        return s.contest != null;
    }

    @Override
    public boolean canContinueToUse() {
        State s = dino.tugging();
        return calm(dino) && (tossing > 0 || !s.won.isEmpty() || s.player != null || s.contest != null && !s.contest.over);
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        ticks = played = score = tossing = 0;
        dino.tugging().won = ItemStack.EMPTY;
        dino.setEatingFrom(null);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
        dino.getNavigation().stop();
    }

    @Override
    public void tick() {
        if (!(dino.level() instanceof ServerLevel level)) return;
        ticks++;
        State s = dino.tugging();
        if (!s.won.isEmpty()) {
            begin(s.won);
            s.won = ItemStack.EMPTY;
        }
        if (tossing > 0) toss(level);
        else if (s.player != null) play(level, s.player);
        else if (s.contest != null && !s.contest.over) contest(level, s.contest); // the goal ends up to a tick later
    }

    // ------------------------------------------------------------------ two and a body
    private void contest(ServerLevel level, Contest c) {
        boolean first = c.a == dino;
        BaseDinoEntity other = first ? c.b : c.a;
        if (!calm(other) || other.tugging().contest != c || c.body.isRemoved() || c.body.meat() <= 0.0F || c.begin == 0L && now() > c.until) {
            c.over = true;
            return;
        }
        Vec3 ahead = first ? c.ahead : c.ahead.reverse();
        boolean there = DinoGroomGoal.settle(dino, first ? c.atA : c.atB, ahead, ticks, DinoAnimations.ACT_TUG);
        dino.setEatingFrom(c.body); // the others wait for their turn
        if (c.begin == 0L) {
            if (first) c.readyA = there; else c.readyB = there;
            if (c.readyA && c.readyB) c.begin = now() + 2L;
            return;
        }
        int t = (int) (now() - c.begin), own = first ? t : t - HALF;
        if (own < 0) return;
        dino.setDinoAction(DinoAnimations.ACT_TUG);
        if (own == DinoAnimations.BLEND) dino.playSound(SoundEvents.EVOKER_FANGS_ATTACK, 1.1F, 0.6F);
        strain(level, own - DinoAnimations.BLEND, new ItemStack(Items.BEEF));
        if (first) shift(c, t - DinoAnimations.BLEND);
        if (t >= TEARS) tear(level, c);
    }

    /** The body follows the jaws of whoever hauls. */
    private void shift(Contest c, int t) {
        double to = t < 0 ? 0.0D : -HAUL * size(c.a) * pull(t);
        Vec3 step = c.ahead.scale(to - c.shift);
        c.shift = to;
        c.body.move(MoverType.SELF, step);
    }

    /** 0 at the front end of the clip, 1 when it has hauled all the way back. */
    private static double pull(int t) {
        return 0.5D - 0.5D * Math.cos(t * Math.PI * 2.0D / CLIP);
    }

    /** Dust under the feet and shreds at the jaws while it hauls. */
    private void strain(ServerLevel level, int t, ItemStack held) {
        if (t < 0) return;
        int beat = t % CLIP;
        if (beat == 4) dino.playSound(SoundEvents.RAVAGER_AMBIENT, 0.7F, 0.6F + dino.getRandom().nextFloat() * 0.15F);
        if (beat < 3 || beat > 17 || beat % 3 != 0) return;
        BlockState ground = level.getBlockState(dino.getOnPos());
        Vec3 f = Vec3.directionFromRotation(0.0F, dino.getYRot()).scale(0.8D * size(dino)).add(dino.position());
        if (!ground.isAir()) level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, ground), f.x, f.y + 0.1D, f.z, 6, 0.5D, 0.05D, 0.5D, 0.08D);
        if (beat % 6 != 0) return;
        Vec3 m = jaws(0.0D, 1.1D);
        level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, held), m.x, m.y, m.z, 4, 0.2D, 0.15D, 0.2D, 0.05D);
        dino.playSound(SoundEvents.LEASH_KNOT_PLACE, 1.0F, 0.5F);
    }

    private Vec3 jaws(double more, double up) {
        double k = size(dino);
        return dino.position().add(Vec3.directionFromRotation(0.0F, dino.getYRot()).scale((NewDinos.tugReach(dino.speciesId()) + more) * k)).add(0.0D, up * k, 0.0D);
    }

    private void tear(ServerLevel level, Contest c) {
        c.over = true;
        c.body.open(PIECE);
        c.body.playSound(SoundEvents.TURTLE_EGG_BREAK, 1.5F, 0.4F);
        c.body.playSound(SoundEvents.SLIME_BLOCK_BREAK, 1.2F, 0.5F);
        Vec3 m = trunk(c.body).add(0.0D, 1.0D, 0.0D);
        level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, new ItemStack(Items.BEEF)), m.x, m.y, m.z, 24, 0.5D, 0.3D, 0.5D, 0.12D);
        int n = Mth.clamp((int) (c.body.bodyMass() / 1500.0D) + 1, 1, 3);
        for (int i = 0; i < n; i++) { // what falls down between them
            Vec3 v = Vec3.directionFromRotation(0.0F, dino.getRandom().nextFloat() * 360.0F).scale(0.2D);
            ItemEntity e = new ItemEntity(level, m.x, m.y, m.z, new ItemStack(Items.BEEF), v.x, 0.2D, v.z);
            e.setPickUpDelay(20);
            level.addFreshEntity(e);
        }
        boolean mine = c.a.dominance() > c.b.dominance() || c.a.dominance() == c.b.dominance() && c.a.getRandom().nextBoolean();
        won(level, c, c.a, mine);
        won(level, c, c.b, !mine);
    }

    /** Each has something between its teeth; the stronger one more. */
    private static void won(ServerLevel level, Contest c, BaseDinoEntity d, boolean most) {
        State s = d.tugging();
        s.restUntil = level.getGameTime() + 160L;
        d.feed(c.body.eatMeat(d, most ? 24.0F : 14.0F));
        d.amuse(40.0F);
        if (d.hunger() > 2.0F) d.setKill(c.body); // then it eats (DinoCarcassGoal)
        s.won = new ItemStack(Items.BEEF, most ? 2 : 1);
    }

    private void begin(ItemStack what) {
        tossing = 1;
        prize = what;
    }

    // ------------------------------------------------------------------ throws it up and swallows it
    private void toss(ServerLevel level) {
        dino.getNavigation().stop();
        dino.setDinoAction(DinoAnimations.ACT_TOSS);
        int t = tossing++ - DinoAnimations.BLEND / 2;
        if (tossing == 2) hold(level, prize, jaws(0.0D, 1.0D));
        if (piece != null && t >= 0) { // follows the snout, then a short flight above it
            double up = t < THROWN ? Mth.clampedLerp(1.0D, 4.0D, t / 12.0D) : 4.0D + 1.3D * Math.sin(Math.PI * (t - THROWN) / (CAUGHT - THROWN));
            Vec3 m = jaws(0.15D, up);
            piece.setPos(m.x, m.y, m.z);
            piece.setDeltaMovement(Vec3.ZERO);
        }
        if (t == CAUGHT) {
            Vec3 m = jaws(0.0D, 4.1D);
            level.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, prize), m.x, m.y, m.z, 10, 0.2D, 0.2D, 0.2D, 0.06D);
            dino.playSound(prize.is(Items.BONE) ? SoundEvents.BONE_BLOCK_BREAK : SoundEvents.GENERIC_EAT, 1.2F, 0.6F);
            drop();
        } else if (t == CAUGHT + 9) {
            dino.playSound(SoundEvents.PLAYER_BURP, 0.6F, 0.5F);
            if (prize.is(Items.BONE)) { // cracked: splinters fall down
                Vec3 m = jaws(0.0D, 3.0D);
                level.addFreshEntity(new ItemEntity(level, m.x, m.y, m.z, new ItemStack(Items.BONE_MEAL, 3)));
            }
        }
        if (t >= TOSS) {
            tossing = 0;
            dino.setDinoAction(DinoAnimations.ACT_NONE);
        }
    }

    /** Shows what it has between its teeth. */
    private void hold(ServerLevel level, ItemStack what, Vec3 at) {
        drop();
        piece = new ItemEntity(level, at.x, at.y, at.z, what.copy(), 0.0D, 0.0D, 0.0D);
        piece.setNoGravity(true);
        piece.setNeverPickUp();
        level.addFreshEntity(piece);
    }

    private void drop() {
        if (piece != null) piece.discard();
        piece = null;
    }

    // ------------------------------------------------------------------ a player at the other end
    private void play(ServerLevel level, Player player) {
        State s = dino.tugging();
        InteractionHand hand = player.getMainHandItem().is(Items.BONE) ? InteractionHand.MAIN_HAND : player.getOffhandItem().is(Items.BONE) ? InteractionHand.OFF_HAND : null;
        double want = NewDinos.tugReach(dino.speciesId()) * size(dino) + 2.2D, far = player.position().subtract(dino.position()).horizontalDistance();
        if (hand == null || !player.isAlive() || player.isSpectator() || player.isPassenger() || player.level() != level || far > want + 4.0D || Math.abs(player.getY() - dino.getY()) > 2.5D || played == 0 && ticks > 200) {
            end(false); // the bone is gone
            return;
        }
        boolean faces = DinoPairGoal.turn(dino, player.position(), played > 0 ? 3.0F : 6.0F);
        dino.getNavigation().stop();
        if (played == 0) { // a few steps to the right distance
            Vec3 way = player.position().subtract(dino.position()).multiply(1.0D, 0.0D, 1.0D);
            double off = far - want;
            if (Math.abs(off) > 0.2D && far > 0.01D) {
                dino.setDeltaMovement(way.scale(Mth.clamp(off * 0.2D, -0.07D, 0.07D) / far).add(0.0D, dino.getDeltaMovement().y, 0.0D));
                return;
            }
            if (!faces) return;
        }
        played++;
        dino.setDinoAction(DinoAnimations.ACT_TUG);
        if (played == 1) hold(level, new ItemStack(Items.BONE), jaws(0.6D, 1.0D));
        if (piece != null) {
            Vec3 m = jaws(0.6D, 1.0D);
            piece.setPos(m.x, m.y, m.z);
            piece.setDeltaMovement(Vec3.ZERO);
        }
        int t = played - 1 - DinoAnimations.BLEND, beat = Math.floorMod(t, CLIP);
        if (t < 0) return;
        strain(level, t, new ItemStack(Items.BONE));
        Vec3 to = dino.position().subtract(player.position()).multiply(1.0D, 0.0D, 1.0D).normalize();
        double force = beat < HALF ? 0.055D * Math.sin(Math.PI * beat / HALF) : 0.0D; // hauls, then gives a little
        if (player.isShiftKeyDown()) force *= 0.45D;
        if (far > want + 0.7D) force += 0.12D; // neither lets go
        if (far < want - 0.8D) force = 0.0D;
        if (force > 0.0D) {
            player.push(to.x * force * 1.6D, 0.0D, to.z * force * 1.6D);
            player.hurtMarked = true;
        }
        if (far > want + 0.25D) score++;
        else if (far < want - 0.25D) score--;
        if (Math.abs(score) < SCORE && played < GAME) return;
        if (score > 0) {
            DinoGroomGoal.hearts(dino);
            dino.playSound(SoundEvents.RAVAGER_CELEBRATE, 0.7F, 0.7F);
            player.playNotifySound(SoundEvents.PLAYER_LEVELUP, player.getSoundSource(), 0.4F, 1.4F);
            dino.amuse(80.0F);
            end(true);
        } else {
            if (!player.getAbilities().instabuild) player.getItemInHand(hand).shrink(1);
            dino.amuse(60.0F);
            end(true);
            begin(new ItemStack(Items.BONE));
        }
    }

    private void end(boolean finished) {
        State s = dino.tugging();
        drop();
        s.player = null;
        s.restUntil = now() + (finished ? 200L : 40L);
        dino.setDinoAction(DinoAnimations.ACT_NONE);
    }

    @Override
    public void stop() {
        drop();
        int a = dino.dinoAction();
        if (a == DinoAnimations.ACT_TUG || a == DinoAnimations.ACT_TOSS) dino.setDinoAction(DinoAnimations.ACT_NONE);
        State s = dino.tugging();
        if (s.contest != null) {
            if (tossing == 0) s.restUntil = Math.max(s.restUntil, now() + 200L); // disturbed: later
            s.contest.over = true;
            s.contest = null;
        }
        s.player = null;
        s.won = ItemStack.EMPTY;
        tossing = 0;
        dino.setEatingFrom(null);
        dino.getNavigation().stop();
    }
}
