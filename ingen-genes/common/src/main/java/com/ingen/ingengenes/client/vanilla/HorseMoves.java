package com.ingen.ingengenes.client.vanilla;

import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.animal.horse.AbstractHorse;

/** What the horse, the donkey, the mule and the horse armour add to the movement of the game's horse. */
final class HorseMoves {
    private HorseMoves() {
    }

    /** after the game has set the bones: folds the knees, moves the jaw and brings the tail to where it grows on the new body */
    static void prepare(VanillaShape shape, AbstractHorse horse, float swing, float amount, float partial) {
        float stand = horse.getStandAnim(partial);
        float free = 1 - stand;
        float p = (horse.isInWater() ? .2F : 1) * swing * .6662F + Mth.PI;
        float a = Math.min(amount, 1);
        fold(shape, "left_front", Mth.sin(p) * a * free, stand * 1.15F);
        fold(shape, "right_front", -Mth.sin(p) * a * free, stand * 1.15F);
        fold(shape, "left_hind", -Mth.sin(p) * a * free, 0);
        fold(shape, "right_hind", Mth.sin(p) * a * free, 0);
        ModelPart tail = shape.part("tail");
        tail.y -= 2;
        tail.z += 2;
        tail.xRot = .38F + Math.min(amount, 1) * .6F;
        shape.part("tail2").xRot = -.17F - Math.min(amount, 1) * .25F;
        float eat = horse.getEatAnim(partial);
        shape.part("jaw").xRot = horse.getMouthAnim(partial) * .35F + eat * (.12F + .1F * Mth.sin((horse.tickCount + partial) * .5F));
        for (String leg : new String[] {"left_front_leg", "right_front_leg", "left_hind_leg", "right_hind_leg"}) shape.part(leg).visible = true;
    }

    private static void fold(VanillaShape shape, String leg, float lift, float more) {
        float bend = Math.max(0, lift) * 1.25F + more;
        shape.part(leg + "_knee").xRot = bend;
        shape.part(leg + "_foot").xRot = bend * .45F;
    }

    static void idle(VanillaShape shape, AbstractHorse horse, float swing, float amount, float age) {
        shape.ears(horse, age, horse.isStanding() ? .5F : 0);
        shape.sway(horse, age, swing, amount);
    }
}
