package com.ingen.ingengenes.client.vanilla;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.SheepModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.animal.Sheep;

/** The sheep, and its wool, which is a second shape on the same bones. */
public class SheepShape extends SheepModel<Sheep> {
    private final VanillaShape shape;
    private float eat;
    private float eatAngle;

    public SheepShape(VanillaShape shape) {
        super(shape.root());
        this.shape = shape;
    }

    @Override
    public void prepareMobModel(Sheep sheep, float swing, float amount, float partial) {
        super.prepareMobModel(sheep, swing, amount, partial);
        eat = sheep.getHeadEatPositionScale(partial);
        eatAngle = sheep.getHeadEatAngleScale(partial);
    }

    @Override
    public void setupAnim(Sheep sheep, float swing, float amount, float age, float yaw, float pitch) {
        super.setupAnim(sheep, swing, amount, age, yaw, pitch);
        shape.walk(swing, amount, .9F, .9F, false);
        shape.ears(sheep, age, 0);
        shape.sway(sheep, age * 1.6F, swing, amount);
        ModelPart neck = shape.part("neck");
        VanillaShape.reset(neck);
        VanillaShape.reset(head);
        float bob = Mth.cos(swing * .6662F * 2) * .05F * Math.min(amount, 1);
        head.xRot = eatAngle + bob;
        head.yRot = yaw * Mth.DEG_TO_RAD * (1 - eat * .7F);
        neck.xRot = (eatAngle * .3F + bob) * (1 - eat) + eat * .95F;
        neck.yRot = head.yRot * .3F;
        neck.y += eat * 2.5F;
        head.y += eat * 8;
        head.z -= eat * 1.5F;
        head.x += Mth.sin(neck.yRot) * -2.5F;
    }

    @Override
    public void renderToBuffer(PoseStack pose, VertexConsumer buffer, int light, int overlay, int color) {
        if (!young) {
            super.renderToBuffer(pose, buffer, light, overlay, color);
            return;
        }
        shape.young(pose, .52F, 1.3F, 11.5F, 1.15F, "head", () -> {
            headParts().forEach(p -> p.render(pose, buffer, light, overlay, color));
            bodyParts().forEach(p -> p.render(pose, buffer, light, overlay, color));
        });
    }
}
