package com.ingen.ingengenes.entity;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.control.FlyingMoveControl;
import net.minecraft.world.entity.animal.FlyingAnimal;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.level.Level;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.AnimatableManager;
import software.bernie.geckolib.util.GeckoLibUtil;

/**
 * Extends PathfinderMob + implements FlyingAnimal directly (not BaseDinoEntity)
 * to support native 3D aerial pathfinding in MC 1.21.1.
 */
public class PteranodonEntity extends PathfinderMob implements FlyingAnimal, DinoAnimations.Animated {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);

    public PteranodonEntity(EntityType<? extends PathfinderMob> entityType, Level level) {
        super(entityType, level);
        this.moveControl = new FlyingMoveControl(this, 20, true);
    }

    public static AttributeSupplier.Builder createPteranodonAttributes() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 24.0D)
                .add(Attributes.FLYING_SPEED, 0.65D)
                .add(Attributes.MOVEMENT_SPEED, 0.25D)
                .add(Attributes.ATTACK_DAMAGE, 4.0D);
    }

    @Override
    public boolean isFlying() {
        return !this.onGround();
    }

    // ------------------------------------------------------------------ GeckoLib (2.0.11)
    @Override
    public String speciesId() {
        return "pteranodon";
    }

    @Override
    public boolean isDinoFlying() {
        return isFlying();
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        DinoAnimations.register(this, controllers);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return geoCache;
    }
}
