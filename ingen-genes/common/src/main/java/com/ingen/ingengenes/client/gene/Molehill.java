package com.ingen.ingengenes.client.gene;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.ExtraTraits;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/** 2.0.77: the heap of fresh earth over an animal that is in the ground: a mole at its hole, or a dinosaur with ExtraGene.TUNNELLER. No block, so nothing is left behind. */
public final class Molehill {
    /** Half width, height, turn of each lump, from the bottom up. */
    private static final float[][] LUMPS = {{1.0F, 0.16F, 8.0F}, {0.78F, 0.30F, 38.0F}, {0.52F, 0.42F, 14.0F}, {0.28F, 0.50F, 55.0F}};

    private Molehill() {}

    public static void render(LivingEntity e, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float wide, high;
        double back = 0.0D;
        net.minecraft.world.phys.Vec3 behind = net.minecraft.world.phys.Vec3.ZERO;
        if (e instanceof BaseDinoEntity dino) {
            float in = dino.tuckKind() == ExtraTraits.TUCK_EARTH ? dino.look(BaseDinoEntity.LOOK_TUCK, partialTick) : 0.0F;
            if (in <= 0.05F) return;
            wide = dino.getBbWidth() * 0.62F * Math.min(1.0F, in * 1.6F);
            high = Math.min(0.7F, dino.getBbWidth() * 0.8F) * in;
        } else if (e instanceof GeneAnimalEntity a && (a.dinoAction() == DinoAnimations.ACT_LURK || a.dinoAction() == DinoAnimations.ACT_BURROW) && com.ingen.ingengenes.entity.LivingHabits.of(a.kind()).tunnels) {
            wide = 0.24F * a.getScale() * a.getAgeScale();
            high = wide * 0.75F;
            if (a.dinoAction() == DinoAnimations.ACT_BURROW) { // the turf lifts over its back
                wide *= 0.7F;
                high = wide * (0.42F + 0.06F * net.minecraft.util.Mth.sin((a.tickCount + partialTick) * 0.7F));
            }
        } else if (e instanceof GeneAnimalEntity a && a.dinoAction() == DinoAnimations.ACT_TOSS && com.ingen.ingengenes.entity.LivingHabits.of(a.kind()).colony) { // the mouth of the burrow behind the last of the chain
            wide = 0.15F * a.getScale() * a.getAgeScale();
            high = wide * 0.7F;
            back = 0.21D * a.getScale();
        } else return;
        if (e.isInvisible()) return;
        if (back > 0.0D) {
            net.minecraft.world.phys.Vec3 way = net.minecraft.world.phys.Vec3.directionFromRotation(0.0F, net.minecraft.util.Mth.rotLerp(partialTick, e.yBodyRotO, e.yBodyRot)).scale(-back);
            behind = way;
        }
        BlockState below = e.level().getBlockState(BlockPos.containing(e.getX(), e.getY() - 0.2D, e.getZ()));
        BlockState earth = below.is(BlockTags.SAND) || below.is(Blocks.GRAVEL) || below.is(Blocks.CLAY) || below.is(Blocks.MUD) ? below : Blocks.DIRT.defaultBlockState();
        for (float[] lump : LUMPS) {
            float w = wide * lump[0] * 2.0F;
            pose.pushPose();
            pose.translate(behind.x, 0.0D, behind.z);
            pose.mulPose(Axis.YP.rotationDegrees(lump[2] + e.getId() * 37 % 90));
            pose.scale(w, high * lump[1] * 2.0F, w);
            pose.translate(-0.5F, -0.05F, -0.5F);
            Minecraft.getInstance().getBlockRenderer().renderSingleBlock(earth, pose, buffers, light, OverlayTexture.NO_OVERLAY);
            pose.popPose();
        }
    }
}
