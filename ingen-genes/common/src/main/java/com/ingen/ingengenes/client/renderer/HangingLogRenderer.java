package com.ingen.ingengenes.client.renderer;

import com.ingen.ingengenes.toy.HangingLogBlock;
import com.ingen.ingengenes.toy.HangingLogBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.block.BlockRenderDispatcher;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockState;

/** 2.0.23: draws the chain and a thin oak log, rotated by the pendulum angle around the hook. */
public class HangingLogRenderer implements BlockEntityRenderer<HangingLogBlockEntity> {
    private final BlockRenderDispatcher blocks;

    public HangingLogRenderer(BlockEntityRendererProvider.Context context) {
        this.blocks = context.getBlockRenderDispatcher();
    }

    @Override
    public void render(HangingLogBlockEntity be, float partialTick, PoseStack pose, MultiBufferSource buffers,
                       int light, int overlay) {
        BlockState state = be.getBlockState();
        if (!(state.getBlock() instanceof HangingLogBlock)) return;
        Direction.Axis axis = state.getValue(HangingLogBlock.AXIS);
        float angle = Mth.lerp(partialTick, be.prevSwing, be.swing);
        pose.pushPose();
        pose.translate(0.5D, 1.0D, 0.5D);
        pose.mulPose(axis == Direction.Axis.X ? Axis.XP.rotationDegrees(angle) : Axis.ZP.rotationDegrees(angle));
        pose.translate(-0.5D, -1.0D, -0.5D);

        pose.pushPose();
        pose.translate(0.0D, 0.5D, 0.0D);
        pose.scale(1.0F, 0.5F, 1.0F);
        blocks.renderSingleBlock(Blocks.CHAIN.defaultBlockState(), pose, buffers, light, overlay);
        pose.popPose();

        pose.pushPose();
        if (axis == Direction.Axis.X) {
            pose.translate(0.0D, 0.0625D, 0.25D);
            pose.scale(1.0F, 0.5F, 0.5F);
        } else {
            pose.translate(0.25D, 0.0625D, 0.0D);
            pose.scale(0.5F, 0.5F, 1.0F);
        }
        blocks.renderSingleBlock(Blocks.OAK_LOG.defaultBlockState().setValue(RotatedPillarBlock.AXIS, axis), pose, buffers,
                light, overlay);
        pose.popPose();
        pose.popPose();
    }
}
