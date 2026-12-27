package com.ingen.ingengenes.client.renderer;

import com.ingen.ingengenes.entity.FallingTree;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.ItemBlockRenderTypes;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.block.BlockRenderDispatcher;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;

/** Draws the blocks of the tree, turned as one piece about the edge of the stump on the side it falls to. */
public class FallingTreeRenderer extends EntityRenderer<FallingTree> {
    private final BlockRenderDispatcher blocks = Minecraft.getInstance().getBlockRenderer();

    public FallingTreeRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.shadowRadius = 0.0F;
    }

    @Override
    public void render(FallingTree tree, float yaw, float partial, PoseStack pose, MultiBufferSource buffers, int light) {
        Direction way = tree.way();
        float lean = tree.lean(partial);
        // light of the open air over the stump: the tree itself no longer shades anything
        int bright = LevelRenderer.getLightColor(tree.level(), BlockPos.containing(tree.position()).above(2));
        BlockPos stump = tree.blockPosition();
        pose.pushPose();
        pose.translate(way.getStepX() * 0.5D, 0.0D, way.getStepZ() * 0.5D);
        pose.mulPose(way.getAxis() == Direction.Axis.X ? Axis.ZP.rotationDegrees(-lean * way.getStepX()) : Axis.XP.rotationDegrees(lean * way.getStepZ()));
        pose.translate(-way.getStepX() * 0.5D - 0.5D, 0.0D, -way.getStepZ() * 0.5D - 0.5D);
        for (FallingTree.Part part : tree.parts()) {
            pose.pushPose();
            pose.translate(part.at().getX(), part.at().getY(), part.at().getZ());
            int tint = Minecraft.getInstance().getBlockColors().getColor(part.state(), tree.level(), stump, 0); // the green of this biome, not the plain one of an item
            blocks.getModelRenderer().renderModel(pose.last(), buffers.getBuffer(ItemBlockRenderTypes.getRenderType(part.state(), false)), part.state(), blocks.getBlockModel(part.state()),
                    (tint >> 16 & 255) / 255.0F, (tint >> 8 & 255) / 255.0F, (tint & 255) / 255.0F, bright, OverlayTexture.NO_OVERLAY);
            pose.popPose();
        }
        pose.popPose();
        super.render(tree, yaw, partial, pose, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(FallingTree tree) {
        return TextureAtlas.LOCATION_BLOCKS;
    }
}
