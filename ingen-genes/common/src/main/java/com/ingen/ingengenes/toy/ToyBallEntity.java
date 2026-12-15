package com.ingen.ingengenes.toy;

import net.minecraft.core.particles.ItemParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ItemSupplier;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * 2.0.23: a bouncy ball made with slime. It rolls, bounces off walls and the ground and can be pushed by anything
 * that walks into it. Players kick it with a punch and pick it up with a right click; dinosaurs nose, kick and chase it
 * (DinoPlayGoal). Rendered as the item sprite (ThrownItemRenderer), so it needs no model.
 */
public class ToyBallEntity extends Entity implements ItemSupplier {
    private int bounceSoundCooldown;

    public ToyBallEntity(EntityType<? extends ToyBallEntity> type, Level level) {
        super(type, level);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
    }

    @Override
    public ItemStack getItem() {
        return new ItemStack(ToyRegistries.TOY_BALL.get());
    }

    /** Push the ball along a direction; strength in blocks/tick (0.3 is a gentle nudge, 1.0 a hard kick). */
    public void kick(Vec3 direction, double strength) {
        Vec3 dir = new Vec3(direction.x, 0.0D, direction.z);
        if (dir.lengthSqr() < 1.0E-4D) dir = new Vec3(this.random.nextDouble() - 0.5D, 0.0D, this.random.nextDouble() - 0.5D);
        dir = dir.normalize().scale(strength);
        this.setDeltaMovement(this.getDeltaMovement().add(dir.x, 0.18D + strength * 0.25D, dir.z));
        this.hasImpulse = true;
        this.playSound(SoundEvents.SLIME_JUMP_SMALL, 0.6F, 1.1F + this.random.nextFloat() * 0.3F);
    }

    @Override
    public void tick() {
        super.tick();
        if (bounceSoundCooldown > 0) bounceSoundCooldown--;
        Vec3 before = this.getDeltaMovement();
        if (!this.isNoGravity()) {
            this.setDeltaMovement(before.add(0.0D, this.isInWater() ? 0.02D : -0.04D, 0.0D));
        }
        Vec3 wanted = this.getDeltaMovement();
        this.move(MoverType.SELF, wanted);
        Vec3 after = this.getDeltaMovement();
        double x = after.x, y = after.y, z = after.z;
        // bounce off walls
        if (this.horizontalCollision) {
            if (Math.abs(after.x) < 1.0E-4D && Math.abs(wanted.x) > 0.02D) x = -wanted.x * 0.6D;
            if (Math.abs(after.z) < 1.0E-4D && Math.abs(wanted.z) > 0.02D) z = -wanted.z * 0.6D;
            bounceSound();
        }
        // bounce on the ground
        if (this.onGround() && wanted.y < -0.12D) {
            y = -wanted.y * 0.55D;
            bounceSound();
        }
        double friction = this.onGround() ? 0.9D : (this.isInWater() ? 0.85D : 0.98D);
        this.setDeltaMovement(x * friction, y * 0.98D, z * friction);
        if (this.isInWater()) {
            this.setDeltaMovement(this.getDeltaMovement().multiply(1.0D, 0.8D, 1.0D));
        }
        if (this.getY() < this.level().getMinBuildHeight() - 32) this.discard();
    }

    private void bounceSound() {
        if (bounceSoundCooldown == 0 && this.getDeltaMovement().lengthSqr() > 0.004D) {
            this.playSound(SoundEvents.SLIME_SQUISH_SMALL, 0.4F, 1.3F);
            bounceSoundCooldown = 6;
        }
    }

    @Override
    public boolean isPickable() {
        return !this.isRemoved();
    }

    @Override
    public boolean isPushable() {
        return true;
    }

    @Override
    public boolean canBeCollidedWith() {
        return false;
    }

    /** Anything walking into the ball rolls it away. */
    @Override
    public void push(Entity other) {
        if (other instanceof ToyBallEntity) {
            super.push(other);
            return;
        }
        Vec3 away = this.position().subtract(other.position());
        double strength = 0.08D + Math.min(0.25D, other.getDeltaMovement().horizontalDistance() * 0.8D);
        Vec3 dir = new Vec3(away.x, 0.0D, away.z);
        if (dir.lengthSqr() < 1.0E-4D) return;
        dir = dir.normalize().scale(strength);
        this.setDeltaMovement(this.getDeltaMovement().add(dir.x, 0.02D, dir.z));
        this.hasImpulse = true;
    }

    /** A punch kicks the ball instead of hurting it. */
    @Override
    public boolean skipAttackInteraction(Entity attacker) {
        if (!this.level().isClientSide) {
            kick(attacker.getLookAngle(), attacker.isShiftKeyDown() ? 0.35D : 0.85D);
        }
        return true;
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (this.isInvulnerableTo(source)) return false;
        if (source.getEntity() != null && !this.level().isClientSide) {
            kick(this.position().subtract(source.getEntity().position()), 0.6D);
        }
        return false;
    }

    /** Right click picks the ball back up. */
    @Override
    public InteractionResult interact(Player player, InteractionHand hand) {
        if (!this.level().isClientSide) {
            ItemStack stack = getItem();
            if (!player.getInventory().add(stack)) {
                this.spawnAtLocation(stack);
            }
            if (this.level() instanceof ServerLevel server) {
                server.sendParticles(new ItemParticleOption(ParticleTypes.ITEM, getItem()), getX(), getY() + 0.25D, getZ(),
                        4, 0.15D, 0.15D, 0.15D, 0.05D);
            }
            this.playSound(SoundEvents.ITEM_PICKUP, 0.5F, 1.0F);
            this.discard();
        }
        return InteractionResult.sidedSuccess(this.level().isClientSide);
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
    }
}
