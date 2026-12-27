package com.ingen.ingengenes.entity.ai;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.toy.ToyRegistries;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.UUID;

/**
 * The points of the tail spikes (NewDinos.splinters). For the owner: which of its four points are broken off; they grow back one by one, faster when it
 * scrapes them on a tree (DinoHoneGoal). For the hunter that was hit: the point that is stuck in its flank. With it the hunter limps and hunts nobody;
 * after five minutes it falls out. A player who pulls it out with an empty hand keeps the point, and the hunter leaves that player in peace for three days.
 * Fact: of 51 spikes of Stegosaurus one in ten had lost its point, and some had healed (McWhinney, Rothschild and Carpenter 2001); a tail bone of an Allosaurus has a
 * hole into which such a spike fits (Carpenter et al. 2005). That the point stayed in the wound is a guess; that a hunter is grateful is a tale, that of Androcles and the lion.
 */
public final class DinoSplinter {
    /** Bits of the value the client gets: 0 to 3 the broken points, 4 a point in its own flank. */
    public static final int POINTS = 4, STUCK = 1 << POINTS;
    private static final int REGROWS = 12000;
    private static final int LASTS = 6000;
    private static final int SPARES = 72000;
    /** Lighter ones are thrown aside before anything can break. */
    private static final double LEAST = 120.0D;
    private static final float ODDS = 0.4F;

    private final BaseDinoEntity dino;
    private int broken;
    private int regrow;
    private int stuck;
    @Nullable
    private UUID friend;
    private int friendFor;

    public DinoSplinter(BaseDinoEntity dino) {
        this.dino = dino;
    }

    // ------------------------------------------------------------------ the owner of the spikes
    public int broken() { return Integer.bitCount(broken); }

    /** Does the spike stay in this one? */
    boolean catches(LivingEntity e) {
        return NewDinos.splinters(dino.speciesId()) && dino.growth() >= 0.9F && broken() < POINTS && e instanceof BaseDinoEntity o && o.isAlive() && o.bodyMass() >= LEAST
                && !o.flyer() && !o.isPassenger() && !(o.splinter != null && o.splinter.stuck()) && dino.getRandom().nextFloat() < ODDS;
    }

    /** The point breaks and stays in the hunter, who has had enough. */
    void snap(BaseDinoEntity hunter) {
        int i;
        do i = dino.getRandom().nextInt(POINTS); while ((broken & 1 << i) != 0);
        broken |= 1 << i;
        regrow = REGROWS;
        sync();
        dino.playSound(SoundEvents.BONE_BLOCK_BREAK, 1.4F, 0.7F);
        chips(hunter);
        hunter.splinter().stick();
        hunter.expel(dino.position(), 200);
        hunter.callSound();
    }

    /** One point more, from the root or after scraping. */
    void mend() {
        if (broken == 0) return;
        broken &= broken - 1;
        regrow = REGROWS;
        sync();
    }

    // ------------------------------------------------------------------ the hunter
    public boolean stuck() { return stuck > 0; }

    void stick() {
        stuck = LASTS;
        sync();
    }

    /** No target for it: nobody while the point hurts, unless it is attacked; never the one who pulled it out. */
    public boolean refuses(LivingEntity target) {
        boolean attacked = dino.getLastHurtByMob() == target && dino.tickCount - dino.getLastHurtByMobTimestamp() < 200;
        if (friendFor > 0 && target.getUUID().equals(friend)) {
            if (attacked) friendFor = 0; // so much for friendship
            return !attacked;
        }
        return stuck > 0 && !attacked;
    }

    /** Pulled out with the bare hand. */
    public void pull(Player player) {
        if (stuck <= 0) return;
        stuck = 0;
        sync();
        dino.removeEffect(MobEffects.MOVEMENT_SLOWDOWN);
        friend = player.getUUID();
        friendFor = SPARES;
        dino.setLastHurtByMob(null);
        dino.setTarget(null);
        dino.playSound(SoundEvents.TRIDENT_HIT, 0.8F, 0.7F);
        chips(dino);
        if (dino.level() instanceof ServerLevel server) server.sendParticles(ParticleTypes.HEART, dino.getX(), dino.getY() + dino.getBbHeight(), dino.getZ(), 6, dino.getBbWidth() * 0.4D, 0.3D, dino.getBbWidth() * 0.4D, 0.0D);
        ItemStack point = new ItemStack(ToyRegistries.SPIKE_TIP.get());
        if (!player.getInventory().add(point)) player.drop(point, false);
        player.displayClientMessage(Component.translatable("message.ingen_genes.splinter.pulled", dino.getDisplayName()), true);
    }

    /** It falls to the ground, by itself or with the body. */
    public void drop() {
        if (stuck <= 0) return;
        stuck = 0;
        sync();
        dino.spawnAtLocation(new ItemStack(ToyRegistries.SPIKE_TIP.get()), dino.getBbHeight() * 0.6F);
    }

    private static void chips(BaseDinoEntity at) {
        if (!(at.level() instanceof ServerLevel server)) return;
        Vec3 p = at.position().add(0.0D, at.getBbHeight() * 0.6D, 0.0D);
        server.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.BONE_BLOCK.defaultBlockState()), p.x, p.y, p.z, 14, at.getBbWidth() * 0.4D, 0.2D, at.getBbWidth() * 0.4D, 0.1D);
    }

    // ------------------------------------------------------------------ both
    public void tick() {
        if (broken != 0 && --regrow <= 0) mend();
        if (friendFor > 0) friendFor--;
        if (stuck <= 0) return;
        if (stuck == 1) drop();
        else stuck--;
        if (stuck % 40 == 0 && stuck > 0) dino.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 0, false, false));
    }

    private void sync() { dino.showSplinters(broken | (stuck > 0 ? STUCK : 0)); }

    public void save(CompoundTag tag) {
        if (broken == 0 && stuck <= 0 && friendFor <= 0) return;
        CompoundTag t = new CompoundTag();
        t.putInt("Broken", broken);
        t.putInt("Regrow", regrow);
        t.putInt("Stuck", stuck);
        t.putInt("FriendFor", friendFor);
        if (friend != null) t.putUUID("Friend", friend);
        tag.put("InGenSplinter", t);
    }

    public void load(CompoundTag t) {
        broken = t.getInt("Broken") & STUCK - 1;
        regrow = t.getInt("Regrow");
        stuck = t.getInt("Stuck");
        friendFor = t.getInt("FriendFor");
        friend = t.hasUUID("Friend") ? t.getUUID("Friend") : null;
        sync();
    }
}
