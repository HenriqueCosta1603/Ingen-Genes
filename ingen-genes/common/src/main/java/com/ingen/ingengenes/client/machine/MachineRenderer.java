package com.ingen.ingengenes.client.machine;

import com.ingen.ingengenes.block.entity.IncubatorBlockEntity;
import com.ingen.ingengenes.block.machine.MachineAnim;
import com.ingen.ingengenes.block.machine.MachineBlock;
import com.ingen.ingengenes.block.machine.MachineBody;
import com.ingen.ingengenes.block.machine.MachineEntity;
import com.ingen.ingengenes.client.DinoEggColors;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

/** 2.0.68: draws every lab machine, storage and incubator, with moving parts that follow the recipe. */
public class MachineRenderer<T extends BlockEntity & MachineEntity> implements BlockEntityRenderer<T> {
    /** Beyond this the small moving dust is not worth drawing. */
    private static final double PARTICLE_DISTANCE = 24 * 24;

    private final ItemRenderer items;

    public MachineRenderer(BlockEntityRendererProvider.Context context) {
        this.items = context.getItemRenderer();
    }

    @Override
    public void render(T be, float partialTick, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
        BlockState state = be.getBlockState();
        if (!(state.getBlock() instanceof MachineBlock block)) return;
        MachineModel model = MachineModel.get(block.bodyId());
        MachineAnim anim = be.machineAnim();
        Direction facing = state.getValue(MachineBlock.FACING);
        ItemStack product = be.machineProduct();

        float seconds = anim.time(partialTick);
        float speed = anim.speed(partialTick);
        float open = anim.open(partialTick);
        float progress;
        if (be.machineOpens()) progress = open * open * (3 - 2 * open) * 0.5F;
        else if (be.machineWorking()) progress = be.machineProgress(partialTick);
        else progress = product.isEmpty() ? 0.0F : 1.0F;

        model.pose(seconds, progress);
        IncubatorBlockEntity incubator = be instanceof IncubatorBlockEntity i ? i : null;
        long time = be.getLevel() != null ? be.getLevel().getGameTime() : 0L;
        for (MachineModel.Bone bone : model.bones) {
            if (bone.condition != 0) bone.visible = be.machineHas(bone.condition);
            if (bone.egg >= 0) {
                bone.visible = incubator != null && !incubator.getItem(bone.egg).isEmpty();
                bone.ry = 0;
                // eggs close to hatching wobble, faster as they get closer
                float amount = incubator == null ? 0 : Math.max(0, incubator.progressOf(bone.egg) - 0.75F) * 4.0F;
                bone.rz = Mth.sin((time + partialTick) * (0.25F + amount * 0.5F) + bone.egg * 1.7F) * 12.0F * amount;
            }
        }
        model.finish();

        pose.pushPose();
        pose.translate(0.5F, 0.0F, 0.5F);
        pose.mulPose(Axis.YP.rotationDegrees(-facing.toYRot()));
        if (state.getValue(MachineBlock.FORMED)) {
            pose.translate((model.width - 1) / 2.0F, 0.0F, 0.0F);
        } else {
            float scale = block.body().compactScale();
            pose.scale(scale, scale, scale);
        }
        pose.scale(0.0625F, 0.0625F, 0.0625F);

        float glow = be.machineOpens() ? 1.0F : 0.4F + 0.6F * speed;
        MachineDrawer.draw(model, pose, buffers, light, overlay, glow, incubator == null ? null : slot -> {
            ItemStack egg = incubator.getItem(slot);
            return new int[]{-1, DinoEggColors.nestColor(egg), DinoEggColors.color(egg, 1)};
        });

        float dust = be.machineOpens() ? open : speed;
        if (dust > 0.05F && model.emitters.length > 0 && near(be.getBlockPos())) {
            MachineDrawer.particles(model, pose, buffers, light, be.machineOpens() ? (time % 24000 + partialTick) / 20.0F : seconds, progress, dust);
        }

        if (model.product != null && !product.isEmpty()) {
            pose.pushPose();
            pose.translate(model.product.x, model.product.y + Mth.sin((time + partialTick) * 0.08F) * 0.4F, model.product.z);
            pose.mulPose(Axis.YP.rotationDegrees((time % 360 + partialTick) * 2.0F));
            pose.scale(13.0F, 13.0F, 13.0F);
            items.renderStatic(product, ItemDisplayContext.GROUND, light, overlay, pose, buffers, be.getLevel(), (int) be.getBlockPos().asLong());
            pose.popPose();
        }
        MachineDrawer.glass(model, pose, buffers, light, overlay);
        pose.popPose();
    }

    private static boolean near(BlockPos pos) {
        return net.minecraft.client.Minecraft.getInstance().gameRenderer.getMainCamera().getPosition()
                .distanceToSqr(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5) < PARTICLE_DISTANCE;
    }

    /** The body reaches into other chunk sections, which may be visible while the base block's is not. */
    @Override
    public boolean shouldRenderOffScreen(T be) {
        return true;
    }

    /**
     * NeoForge only (it overrides IBlockEntityRendererExtension there, so there is no {@code @Override} in common code):
     * the box checked against the camera must cover the whole machine, not just the base block.
     */
    public AABB getRenderBoundingBox(T be) {
        BlockPos pos = be.getBlockPos();
        BlockState state = be.getBlockState();
        if (!(state.getBlock() instanceof MachineBlock block)) return new AABB(pos);
        MachineBody body = block.body();
        return AABB.encapsulatingFullBlocks(pos, MachineBody.cell(pos, state.getValue(MachineBlock.FACING), body.width - 1, body.height - 1))
                .inflate(0.75);
    }
}
