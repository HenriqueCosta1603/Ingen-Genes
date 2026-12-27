package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import org.jetbrains.annotations.Nullable;

import java.util.UUID;

/** What an animal that courts with gifts (DinoWooGoal) keeps about it: when it may bring the next one, whom it owes some, and who stands before it with one now. */
public final class DinoWoo {
    private static final long REMEMBERS = 72000L;
    private static final int MOST = 3;

    /** Game time from which it brings a gift again. */
    long readyAt;
    /** The player who fed it last, and how many gifts it still has in mind for them. */
    @Nullable
    private UUID friend;
    private long friendUntil;
    int owes;
    /** Of the one that is wooed: who does it, and the gift once it lies on the ground. Not saved. */
    @Nullable
    BaseDinoEntity suitor;
    @Nullable
    ItemEntity laid;

    /** A player has fed it. */
    public void befriend(Player player, long now) {
        if (!player.getUUID().equals(friend) || now > friendUntil) owes = 0;
        friend = player.getUUID();
        friendUntil = now + REMEMBERS;
        owes = Math.min(MOST, owes + 1);
        readyAt = Math.min(readyAt, now + 900L);
    }

    @Nullable
    Player friend(BaseDinoEntity dino, double radius) {
        if (friend == null || owes <= 0 || dino.level().getGameTime() > friendUntil) return null;
        Player p = dino.level().getPlayerByUUID(friend);
        return p != null && p.isAlive() && !p.isSpectator() && dino.distanceToSqr(p) < radius * radius ? p : null;
    }

    /** Has a gift from the hand of a player to pass on: at once. */
    public void now(long now) {
        readyAt = now;
    }

    public void save(CompoundTag tag) {
        CompoundTag t = new CompoundTag();
        t.putLong("Ready", readyAt);
        if (friend != null) {
            t.putUUID("Friend", friend);
            t.putLong("Until", friendUntil);
            t.putInt("Owes", owes);
        }
        tag.put("InGenWoo", t);
    }

    public void load(CompoundTag tag) {
        CompoundTag t = tag.getCompound("InGenWoo");
        readyAt = t.getLong("Ready");
        if (!t.hasUUID("Friend")) return;
        friend = t.getUUID("Friend");
        friendUntil = t.getLong("Until");
        owes = t.getInt("Owes");
    }
}
