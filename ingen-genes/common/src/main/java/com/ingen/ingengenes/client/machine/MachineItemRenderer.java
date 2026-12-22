package com.ingen.ingengenes.client.machine;

import com.ingen.ingengenes.block.machine.MachineBlock;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;

import java.util.ArrayList;
import java.util.List;

/** 2.0.68: the machine itself, shrunk to one block, as the picture of its item. */
public final class MachineItemRenderer {
    private MachineItemRenderer() {}

    public static void render(ItemStack stack, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
        if (!(stack.getItem() instanceof BlockItem item) || !(item.getBlock() instanceof MachineBlock block)) return;
        MachineModel model = MachineModel.get(block.bodyId());
        // the centrifuge ends with its lid open, which would not fit the slot
        model.pose(0.0F, block.bodyId().equals("centrifuge") ? 0.5F : 1.0F);
        model.finish();
        float scale = 1.0F / Math.max(model.width * 16.0F, model.top);
        pose.pushPose();
        // centred in the unit cube, front to the north like every block item
        pose.translate(0.5F, 0.5F - model.top * scale / 2.0F, 0.5F);
        pose.mulPose(Axis.YP.rotationDegrees(180.0F));
        pose.scale(scale, scale, scale);
        MachineDrawer.draw(model, pose, buffers, light, overlay, 1.0F, slot -> new int[]{-1, 0xFFEDE4CF, 0xFFA8794E});
        MachineDrawer.glass(model, pose, buffers, light, overlay);
        pose.popPose();
    }

    /** Items drawn by this class. */
    public static List<Item> items() {
        List<Item> list = new ArrayList<>();
        for (Block block : net.minecraft.core.registries.BuiltInRegistries.BLOCK) {
            if (block instanceof MachineBlock) list.add(block.asItem());
        }
        return list;
    }
}
