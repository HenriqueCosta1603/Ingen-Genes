package com.ingen.ingengenes.client.renderer;

import com.ingen.ingengenes.block.IncubatorBlock;
import com.ingen.ingengenes.block.entity.IncubatorBlockEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

/**
 * 2.0.12: draws the eggs inside the incubator hood, lying on the warm tray. Eggs close to hatching wobble,
 * faster as they get closer.
 */
public class IncubatorRenderer implements BlockEntityRenderer<IncubatorBlockEntity> {
    private static final float[] OFFSET = {-0.27F, 0.0F, 0.27F};
    private final ItemRenderer items;

    public IncubatorRenderer(BlockEntityRendererProvider.Context context) {
        this.items = context.getItemRenderer();
    }

    @Override
    public void render(IncubatorBlockEntity be, float partialTick, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
        Direction facing = be.getBlockState().getValue(IncubatorBlock.FACING);
        float scale = switch (be.size()) {
            case SMALL -> 0.42F;
            case MEDIUM -> 0.5F;
            case LARGE -> 0.6F;
        };
        float spread = be.size() == DinoSpecies.EggSize.SMALL ? 0.75F : be.size() == DinoSpecies.EggSize.MEDIUM ? 0.9F : 1.0F;
        long time = be.getLevel() != null ? be.getLevel().getGameTime() : 0L;
        for (int i = 0; i < IncubatorBlockEntity.SLOTS; i++) {
            ItemStack egg = be.getItem(i);
            if (egg.isEmpty()) continue;
            pose.pushPose();
            pose.translate(0.5F, 1.0F + scale * 0.32F, 0.5F);
            pose.mulPose(Axis.YP.rotationDegrees(-facing.toYRot()));
            pose.translate(OFFSET[i] * spread, 0.0F, 0.0F);
            float progress = be.progressOf(i);
            if (progress > 0.75F) {
                float amount = (progress - 0.75F) * 4.0F;
                float wobble = Mth.sin((time + partialTick) * (0.25F + amount * 0.5F) + i * 1.7F) * 12.0F * amount;
                pose.mulPose(Axis.ZP.rotationDegrees(wobble));
            }
            pose.scale(scale, scale, scale);
            items.renderStatic(egg, ItemDisplayContext.FIXED, light, overlay, pose, buffers, be.getLevel(), (int) be.getBlockPos().asLong() + i);
            pose.popPose();
        }
    }
}
