package com.ingen.ingengenes.client.vanilla;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.WolfModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.FastColor;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.animal.Wolf;

/** The wolf, its collar and its armour: three shapes on the same bones. */
public class WolfShape extends WolfModel<Wolf> {
    private final VanillaShape shape;
    private int wet = -1;

    public WolfShape(VanillaShape shape) {
        super(shape.root());
        this.shape = shape;
    }

    @Override
    public void setColor(int color) {
        super.setColor(color);
        wet = color;
    }

    @Override
    public void setupAnim(Wolf wolf, float swing, float amount, float age, float yaw, float pitch) {
        super.setupAnim(wolf, swing, amount, age, yaw, pitch);
        boolean angry = wolf.isAngry();
        if (wolf.isInSittingPose()) sit();
        else shape.walk(swing, amount, 1.05F, 1.1F, true);
        shape.ears(wolf, age, angry ? .55F : wolf.isInterested() ? -.12F : 0);
        ModelPart tail = shape.part("tail");
        if (!angry && wolf.isInterested()) tail.yRot += Mth.sin(age * .9F) * .4F;
        else if (!angry && wolf.isTame()) tail.yRot += Mth.sin(age * .35F) * .12F;
        shape.part("tail2").yRot = tail.yRot * .6F;
        shape.part("tail2").xRot = -.17F - tail.xRot * .12F;
        float pant = wolf.isTame() && !angry ? .10F + .05F * Mth.sin(age * .8F) : 0;
        shape.part("jaw").xRot = angry ? .30F + .04F * Mth.sin(age * .5F) : wolf.isInterested() ? .2F : pant;
    }

    /** on its haunches: the feet flat on the ground, the hocks behind them */
    private void sit() {
        for (String side : new String[] {"left", "right"}) {
            ModelPart hip = shape.part(side + "_hind_leg");
            hip.y = 20.5F;
            hip.z = 5;
            hip.xRot = -1.25F;
            shape.part(side + "_hind_knee").xRot = -.32F;
            shape.part(side + "_hind_paw").xRot = 1.57F;
            shape.part(side + "_front_knee").xRot = 0;
            shape.part(side + "_front_paw").xRot = .47F;
        }
        shape.part("body").y = 17;
        shape.part("tail").y = 20.5F;
        shape.part("tail").z = 6.5F;
    }

    @Override
    public void renderToBuffer(PoseStack pose, VertexConsumer buffer, int light, int overlay, int color) {
        if (!young) {
            super.renderToBuffer(pose, buffer, light, overlay, color);
            return;
        }
        int tint = FastColor.ARGB32.multiply(color, wet);
        shape.young(pose, .55F, 1.3F, 8, 1.05F, "real_head", () -> {
            headParts().forEach(p -> p.render(pose, buffer, light, overlay, tint));
            bodyParts().forEach(p -> p.render(pose, buffer, light, overlay, tint));
        });
    }
}
