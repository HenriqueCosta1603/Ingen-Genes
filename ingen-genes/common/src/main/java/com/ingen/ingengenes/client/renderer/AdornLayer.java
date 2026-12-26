package com.ingen.ingengenes.client.renderer;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.VineBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;
import software.bernie.geckolib.util.RenderUtil;

/** The plants on the horns (NewDinos.adorns, DinoTrims): each is drawn small on its own bone; those on the horns hang, the one on the forehead stands. */
class AdornLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    private static final String[] BONES = {"l_trim0", "r_trim0", "trim", "r_trim1", "l_trim1"};
    /** Leans of the five, so that they do not look alike. */
    private static final float[] LEAN = {168.0F, 196.0F, 12.0F, 172.0F, 190.0F};

    AdornLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void renderForBone(PoseStack pose, T animatable, GeoBone bone, RenderType type, MultiBufferSource buffers, VertexConsumer buffer, float partialTick, int packedLight, int packedOverlay) {
        if (!bone.getName().contains("trim") || !(animatable instanceof BaseDinoEntity dino) || dino.isInvisible()) return;
        int place = java.util.Arrays.asList(BONES).indexOf(bone.getName());
        Block plant = place < 0 ? null : dino.trims().worn(place);
        if (plant == null) return;
        BlockState state = shown(plant);
        boolean cube = plant instanceof LeavesBlock;
        float size = cube ? 0.34F : plant instanceof VineBlock ? 0.62F : 0.58F;
        pose.pushPose();
        RenderUtil.translateAndRotateMatrixForBone(pose, bone);
        pose.mulPose(Axis.ZP.rotationDegrees(LEAN[place]));
        pose.mulPose(Axis.YP.rotationDegrees(37.0F * place));
        pose.scale(size, size, size);
        pose.translate(-0.5F, cube ? -0.5F : -0.12F, plant instanceof VineBlock ? -0.05F : -0.5F);
        Minecraft.getInstance().getBlockRenderer().renderSingleBlock(state, pose, buffers, packedLight, OverlayTexture.NO_OVERLAY);
        pose.popPose();
        buffers.getBuffer(type); // back to the animal
    }

    /** The upper half of a tall plant carries the flower; a vine needs a wall. */
    private static BlockState shown(Block plant) {
        BlockState s = plant.defaultBlockState();
        if (s.hasProperty(BlockStateProperties.DOUBLE_BLOCK_HALF)) s = s.setValue(BlockStateProperties.DOUBLE_BLOCK_HALF, DoubleBlockHalf.UPPER);
        return plant instanceof VineBlock ? s.setValue(VineBlock.NORTH, true) : s;
    }
}
