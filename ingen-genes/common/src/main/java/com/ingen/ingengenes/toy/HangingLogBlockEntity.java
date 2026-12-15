package com.ingen.ingengenes.toy;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** 2.0.23: client-side pendulum state of a Hanging Log (angle in degrees). */
public class HangingLogBlockEntity extends BlockEntity {
    public float swing;
    public float prevSwing;
    private float velocity;

    public HangingLogBlockEntity(BlockPos pos, BlockState state) {
        super(ToyRegistries.HANGING_LOG_BE.get(), pos, state);
    }

    @Override
    public boolean triggerEvent(int id, int param) {
        if (id == HangingLogBlock.EVENT_SWING) {
            velocity += param * 0.6F;
            return true;
        }
        return super.triggerEvent(id, param);
    }

    public static void clientTick(Level level, BlockPos pos, BlockState state, HangingLogBlockEntity be) {
        be.prevSwing = be.swing;
        be.velocity += -be.swing * 0.08F;  // pendulum pull back to the middle
        be.velocity *= 0.95F;               // friction
        be.swing += be.velocity;
        if (be.swing > 70.0F) { be.swing = 70.0F; be.velocity = -be.velocity * 0.5F; }
        if (be.swing < -70.0F) { be.swing = -70.0F; be.velocity = -be.velocity * 0.5F; }
        if (Math.abs(be.swing) < 0.05F && Math.abs(be.velocity) < 0.05F) {
            be.swing = 0.0F;
            be.velocity = 0.0F;
        }
    }
}
