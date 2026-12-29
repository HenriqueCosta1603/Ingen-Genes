package com.ingen.ingengenes.client.vanilla;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.HorseModel;
import net.minecraft.world.entity.animal.horse.Horse;

/** The horse, and its armour, which is a second shape on the same bones. */
public class HorseShape extends HorseModel<Horse> {
    private final VanillaShape shape;

    public HorseShape(VanillaShape shape) {
        super(shape.root());
        this.shape = shape;
    }

    @Override
    public void prepareMobModel(Horse horse, float swing, float amount, float partial) {
        super.prepareMobModel(horse, swing, amount, partial);
        HorseMoves.prepare(shape, horse, swing, amount, partial);
    }

    @Override
    public void setupAnim(Horse horse, float swing, float amount, float age, float yaw, float pitch) {
        super.setupAnim(horse, swing, amount, age, yaw, pitch);
        HorseMoves.idle(shape, horse, swing, amount, age);
    }

    @Override
    public void renderToBuffer(PoseStack pose, VertexConsumer buffer, int light, int overlay, int color) {
        if (!young) {
            super.renderToBuffer(pose, buffer, light, overlay, color);
            return;
        }
        shape.young(pose, .5F, 1.15F, 10, 1.4F, "head", () -> {
            headParts().forEach(p -> p.render(pose, buffer, light, overlay, color));
            bodyParts().forEach(p -> p.render(pose, buffer, light, overlay, color));
        });
    }
}
