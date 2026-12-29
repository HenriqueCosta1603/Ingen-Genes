package com.ingen.ingengenes.client.gene;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.ExtraTraits;
import com.ingen.ingengenes.genetics.ExtraGene;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import software.bernie.geckolib.cache.GeckoLibCache;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;

import java.util.ArrayList;
import java.util.List;

/** 2.0.75: the body when a gene pulls it together: rolled up as an armadillo, drawn in under a shell, or without the end of its tail. Added to whatever the clips do. */
public final class GenePose {
    private static final String[][] LIMBS = {{"*_arm", "*_forearm", "*_hand"}, {"*_thigh", "*_shin", "*_foot", "*_toe"}, {"f*_upper", "f*_lower", "f*_foot"}, {"b*_upper", "b*_lower", "b*_foot", "b*_toe"}};

    private GenePose() {}

    public static void apply(BaseDinoEntity dino, ResourceLocation geo, float partialTick) {
        BakedGeoModel model = GeckoLibCache.getBakedModels().get(geo);
        if (model == null) return;
        // one model serves all of a species, so what is hidden has to be set for everyone
        boolean stump = dino.hasGene(ExtraGene.DROP_TAIL) && dino.tailLeft() < 0.98F;
        GeoBone second = model.getBone("tail_2").orElse(null);
        if (second != null) {
            boolean gone = stump && dino.tailLeft() < 0.04F;
            if (second.isHidden() != gone) second.setHidden(gone);
            if (stump) scale(second, 0.25F + 0.75F * dino.tailLeft());
        }
        float spread = dino.hasGene(ExtraGene.GLIDING_SKIN) ? (float) Mth.smoothstep(dino.look(BaseDinoEntity.LOOK_SAIL, partialTick)) : 0.0F;
        if (spread > 0.001F) for (String side : new String[]{"l", "r"}) for (String[] limb : LIMBS) { // held out straight like the corners of a kite
            GeoBone b = model.getBone(limb[0].replace("*", side)).orElse(null);
            if (b == null) continue;
            boolean front = limb[0].endsWith("arm") || limb[0].startsWith("f");
            b.setRotX(Mth.lerp(spread, b.getRotX(), front ? 0.35F : -0.45F));
            b.setRotY(b.getRotY() * (1.0F - spread));
            b.setRotZ(Mth.lerp(spread, b.getRotZ(), -Math.signum(b.getPivotX()) * 1.4F));
            b.resetStateChanges();
            for (int i = 1; i < limb.length; i++) {
                GeoBone c = model.getBone(limb[i].replace("*", side)).orElse(null);
                if (c == null) continue;
                c.setRotX(c.getRotX() * (1.0F - 0.92F * spread));
                c.resetStateChanges();
            }
        }
        if (dino.hasGene(ExtraGene.LEGLESS)) crawl(dino, model, partialTick);
        else if (dino.hasGene(ExtraGene.BELLY_SLIDE)) slide(dino, model, (float) Mth.smoothstep(dino.look(BaseDinoEntity.LOOK_SLIDE, partialTick)), partialTick);
        float in = dino.extraGenes().isEmpty() ? 0.0F : (float) Mth.smoothstep(dino.look(BaseDinoEntity.LOOK_TUCK, partialTick));
        if (in <= 0.001F) return;
        List<GeoBone> bones = new ArrayList<>();
        for (GeoBone b : model.topLevelBones()) GeneShape.collect(b, bones);
        GeneShape shape = GeneShape.of(model);
        if (dino.tuckKind() == ExtraTraits.TUCK_EARTH) { // sinks into the ground head first (ExtraGene.TUNNELLER)
            GeoBone root = model.getBone("root").orElse(null);
            if (root == null) return;
            root.setPosY(root.getPosY() - in * (shape.top + 0.25F) * 16.0F);
            root.setRotX(root.getRotX() - 0.55F * Mth.sin(in * Mth.PI));
            root.resetStateChanges();
            return;
        }
        boolean ball = dino.tuckKind() == ExtraTraits.TUCK_BALL;
        float neck = Math.min(1.1F, 2.0F / Math.max(1, shape.neck)), tail = Math.min(0.9F, 3.2F / Math.max(1, shape.tail));
        for (GeoBone b : bones) {
            String name = b.getName();
            boolean leg = name.matches("(l|r)_thigh|(fl|fr|bl|br)_upper"), arm = name.matches("(l|r)_(arm|wing)");
            if (name.equals("root")) {
                b.setPosY(b.getPosY() - in * shape.bodyBottom * 16.0F * (ball ? 0.86F : 0.97F));
                b.resetStateChanges();
            } else if (ball) {
                if (name.matches("neck(_\\d+)?")) turn(b, neck * in);
                else if (name.equals("head")) turn(b, (shape.neck == 0 ? 1.2F : 0.5F) * in);
                else if (name.matches("tail(_\\d+)?")) turn(b, -tail * in);
                else if (leg || arm) scale(b, 1.0F - 0.62F * in);
            } else if (leg || arm) scale(b, 1.0F - 0.94F * in);
            else if (name.equals("neck_1") || name.equals("neck") || name.equals("tail_1") || name.equals("tail") || shape.neck == 0 && name.equals("head")) scale(b, 1.0F - 0.90F * in);
        }
    }

    /** Flat on its belly like a penguin (ExtraGene.BELLY_SLIDE): the legs trail behind, soles up, and paddle a little; arms along the flanks. */
    private static void slide(BaseDinoEntity dino, BakedGeoModel model, float in, float partialTick) {
        if (in <= 0.001F) return;
        GeneShape shape = GeneShape.of(model);
        GeoBone root = model.getBone("root").orElse(null);
        if (root != null) {
            root.setPosY(Mth.lerp(in, root.getPosY(), -shape.bodyBottom * 16.0F * 0.97F));
            root.resetStateChanges();
        }
        model.getBone("body").ifPresent(b -> {
            b.setRotX(Mth.lerp(in, b.getRotX(), b.getInitialSnapshot().getRotX()));
            b.resetStateChanges();
        });
        float kick = 0.16F * Mth.sin((dino.tickCount + partialTick) * 0.45F);
        for (String side : new String[]{"l", "r"}) for (String[] limb : LIMBS) {
            boolean arm = limb[0].endsWith("arm");
            for (int i = 0; i < limb.length; i++) {
                GeoBone b = model.getBone(limb[i].replace("*", side)).orElse(null);
                if (b == null) continue;
                float to = i == 0 ? arm ? -0.9F : -1.45F + (side.equals("l") ? kick : -kick) : i == limb.length - 1 && !arm ? -1.35F : 0.0F;
                b.setRotX(Mth.lerp(in, b.getRotX(), to));
                b.resetStateChanges();
            }
        }
    }

    /** Born without legs (ExtraGene.LEGLESS): the belly lies on the ground, the tail behind it, and a wave runs from the head to the tip. Two spurs are left of the hind legs, as in a python. */
    private static void crawl(BaseDinoEntity dino, BakedGeoModel model, float partialTick) {
        float down = (float) Mth.smoothstep(dino.look(BaseDinoEntity.LOOK_CRAWL, partialTick));
        GeneShape shape = GeneShape.of(model);
        List<GeoBone> bones = new ArrayList<>();
        for (GeoBone b : model.topLevelBones()) GeneShape.collect(b, bones);
        float low = shape.bodyBottom * 16.0F * 0.98F * down, go = Math.min(1.0F, dino.walkAnimation.speed(partialTick) * 1.6F), at = dino.walkAnimation.position(partialTick) * 0.75F;
        if (dino.isInWater()) go = Math.max(go, 0.5F);
        float droop = shape.tail == 0 ? 0.0F : down * tailDroop(model, shape);
        float tail = Math.min(0.55F, 2.3F / Math.max(1, shape.tail)) * go, neck = Math.min(0.20F, 0.6F / Math.max(1, shape.neck)) * go;
        for (GeoBone b : bones) {
            String name = b.getName();
            if (name.matches("(l|r)_thigh|(bl|br)_upper")) scale(b, 0.10F);
            else if (name.matches("(l|r)_(arm|wing)|(fl|fr)_upper")) scale(b, 0.02F);
            else if (name.equals("root")) {
                b.setPosY(Math.min(b.getPosY(), -low));
                b.resetStateChanges();
            } else if (name.equals("body")) sway(b, 0.20F * go * Mth.sin(at));
            else if (name.equals("head")) sway(b, -0.22F * go * Mth.sin(at + 0.5F));
            else if (name.matches("neck(_\\d+)?")) sway(b, neck * Mth.sin(at + 0.5F + 2.2F * order(name) / Math.max(1, shape.neck)));
            else if (name.matches("tail(_\\d+)?")) {
                int i = order(name);
                sway(b, -tail * Mth.sin(at - 4.6F * i / Math.max(1, shape.tail)));
                if (i == 1) b.setRotX(b.getRotX() + droop);
            }
        }
    }

    private static int order(String name) {
        int i = name.indexOf('_');
        return i < 0 ? 1 : Integer.parseInt(name.substring(i + 1));
    }

    private static void sway(GeoBone b, float by) {
        b.setRotY(b.getRotY() + by);
        b.resetStateChanges();
    }

    /** How far the tail has to sink at its root for its tip to touch the ground the belly lies on. */
    private static float tailDroop(BakedGeoModel model, GeneShape shape) {
        GeoBone root = model.getBone("tail_1").or(() -> model.getBone("tail")).orElse(null), tip = model.getBone("tail_" + shape.tail).orElse(root);
        if (root == null) return 0.0F;
        var from = GeneShape.atRest(root).transformPosition(new org.joml.Vector3f(root.getPivotX(), root.getPivotY(), root.getPivotZ()).div(16.0F));
        var to = GeneShape.atRest(tip).transformPosition(new org.joml.Vector3f(tip.getPivotX(), tip.getPivotY(), tip.getPivotZ()).div(16.0F));
        float back = Math.max(0.2F, to.z - from.z), high = to.y - shape.bodyBottom - 0.06F;
        return Mth.clamp((float) Math.atan2(high, back), -0.2F, 0.7F);
    }

    /** Head and tail come round the same side, along the ground, until they meet. */
    private static void turn(GeoBone b, float by) {
        b.setRotX(b.getRotX() * (1.0F - Math.min(1.0F, Math.abs(by) * 3.0F)));
        b.setRotY(b.getRotY() + by);
        b.resetStateChanges();
    }

    private static void scale(GeoBone b, float to) {
        b.setScaleX(b.getScaleX() * to);
        b.setScaleY(b.getScaleY() * to);
        b.setScaleZ(b.getScaleZ() * to);
        b.resetStateChanges();
    }
}
