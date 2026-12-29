package com.ingen.ingengenes.client.vanilla;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.CowModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;

/** Cow and mooshroom. */
public class CowShape<T extends Entity> extends CowModel<T> {
    private final VanillaShape shape;

    public CowShape(VanillaShape shape) {
        super(shape.root());
        this.shape = shape;
    }

    @Override
    public void setupAnim(T entity, float swing, float amount, float age, float yaw, float pitch) {
        super.setupAnim(entity, swing, amount, age, yaw, pitch);
        shape.walk(swing, amount, .85F, .9F, false);
        shape.ears(entity, age, 0);
        shape.sway(entity, age, swing, amount);
        // a cow that has nothing to do lowers its head to the grass for a while. Only for the eye: it eats nothing
        float t = (age + entity.getId() * 211) % 900;
        float graze = entity.onGround() && !entity.isInWater() ? Mth.clamp(Math.min(t - 640, 900 - t) / 22F, 0, 1) * Math.max(0, 1 - amount * 5) : 0;
        graze = graze * graze * (3 - 2 * graze);
        float bob = Mth.cos(swing * .6662F * 2) * .05F * Math.min(amount, 1);
        ModelPart neck = shape.part("neck");
        VanillaShape.reset(neck);
        VanillaShape.reset(head);
        neck.xRot = head.xRot * .3F * (1 - graze) + bob + graze * .85F;
        neck.yRot = yaw * Mth.DEG_TO_RAD * .3F;
        head.yRot = yaw * Mth.DEG_TO_RAD * (1 - graze * .7F);
        head.xRot = pitch * Mth.DEG_TO_RAD * (1 - graze) + bob + graze * (1.0F + Mth.sin(age * .35F) * .05F);
        neck.y += graze * 3;
        head.y += graze * 8.5F;
        head.z -= graze * 1.5F;
        head.x += Mth.sin(neck.yRot) * -3.5F;
    }

    @Override
    public void renderToBuffer(PoseStack pose, VertexConsumer buffer, int light, int overlay, int color) {
        if (!young) {
            super.renderToBuffer(pose, buffer, light, overlay, color);
            return;
        }
        shape.young(pose, .52F, 1.3F, 12, 1.15F, "head", () -> {
            headParts().forEach(p -> p.render(pose, buffer, light, overlay, color));
            bodyParts().forEach(p -> p.render(pose, buffer, light, overlay, color));
        });
    }
}
