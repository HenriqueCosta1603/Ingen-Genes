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
        float in = dino.extraGenes().isEmpty() ? 0.0F : (float) Mth.smoothstep(dino.look(BaseDinoEntity.LOOK_TUCK, partialTick));
        if (in <= 0.001F) return;
        List<GeoBone> bones = new ArrayList<>();
        for (GeoBone b : model.topLevelBones()) GeneShape.collect(b, bones);
        GeneShape shape = GeneShape.of(model);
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
