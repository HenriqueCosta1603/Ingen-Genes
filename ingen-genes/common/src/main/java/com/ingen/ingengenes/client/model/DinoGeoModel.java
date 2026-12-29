package com.ingen.ingengenes.client.model;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.NewDinos;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.genetics.DinoVariant;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import software.bernie.geckolib.animation.AnimationState;
import software.bernie.geckolib.constant.DataTickets;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.model.data.EntityModelData;

/** 2.0.11: one GeckoLib model class for every species; files are picked by species id. */
public class DinoGeoModel<T extends LivingEntity & DinoAnimations.Animated> extends GeoModel<T> {
    private final String species;
    private final ResourceLocation geo;
    private final ResourceLocation anim;

    public DinoGeoModel(String species) {
        this.species = species;
        this.geo = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "geo/entity/" + species + ".geo.json");
        this.anim = ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "animations/entity/" + species + ".animation.json");
    }

    @Override
    public ResourceLocation getModelResource(T animatable) {
        return geo;
    }

    @Override
    public ResourceLocation getTextureResource(T animatable) {
        if (animatable instanceof DinoAnimations.Textured textured) {
            if (animatable instanceof BaseDinoEntity dino && !dino.extraGenes().isEmpty()) return com.ingen.ingengenes.client.gene.GeneSkins.coat(dino.getActiveTexture(), geo, dino.extraGenes()); // 2.0.75
            return textured.getActiveTexture();
        }
        boolean male = (animatable.getUUID().hashCode() & 1) == 0;
        return DinoVariant.FOREST_130001.resolveTexture(species, male);
    }

    @Override
    public ResourceLocation getAnimationResource(T animatable) {
        return anim;
    }

    @Override
    public void setCustomAnimations(T animatable, long instanceId, AnimationState<T> state) {
        super.setCustomAnimations(animatable, instanceId, state);
        // juveniles: bigger head and shorter neck/tail read as "baby" at any size
        float young = 1.0F - Mth.clamp(animatable.growth(), 0.0F, 1.0F);
        // 2.0.21: deformed skull aberration draws a much bigger head
        float skull = animatable instanceof BaseDinoEntity dino ? dino.getMutation().headScale() : 1.0F;
        if (young > 0.01F || skull != 1.0F) {
            float head = (1.0F + 0.45F * young) * skull;
            getBone("head").ifPresent(b -> {
                b.setScaleX(head);
                b.setScaleY(head);
                b.setScaleZ(head);
            });
        }
        if (NewDinos.answers(species) || NewDinos.nests(species) || NewDinos.sings(species)) {
            // Lambeosaurus, Maiasaura, Tsintaosaurus: the crest comes late, a hatchling has only a low bump (set for every age: they all share this model)
            float crest = Mth.clamp(0.25F + 0.75F * animatable.growth() * animatable.growth(), 0.25F, 1.0F);
            getBone("crest").ifPresent(b -> {
                b.setScaleY(crest);
                b.setScaleZ(0.4F + 0.6F * crest);
            });
        }
        if (NewDinos.fells(species) > 0.0D) {
            // Zuniceratops: the horns over the eyes were still short in the young (Wolfe & Kirkland 1998)
            float horns = Mth.clamp(0.25F + 0.75F * animatable.growth(), 0.25F, 1.0F);
            getBone("horns").ifPresent(b -> {
                b.setScaleX(0.5F + 0.5F * horns);
                b.setScaleY(horns);
                b.setScaleZ(horns);
            });
        }
        if (NewDinos.feigns(species) || NewDinos.races(species)) {
            // only the grown ones have wings, as in Ornithomimus (Zelenitsky et al. 2012); the tail plumes come with them
            float wing = Mth.clamp((animatable.growth() - 0.5F) / 0.4F, 0.0F, 1.0F);
            for (String side : new String[]{"l_wing", "r_wing", "train_2", "train_3", "train_4"}) getBone(side).ifPresent(b -> {
                b.setScaleX(wing);
                b.setScaleY(wing);
                b.setScaleZ(wing);
            });
        }
        if (NewDinos.flushes(species)) {
            // Caudipteryx: the large feathers of hands and tail grow with age
            float vane = Mth.clamp(0.30F + 0.85F * animatable.growth(), 0.30F, 1.0F);
            for (String side : new String[]{"l_", "r_"}) {
                for (int i = 0; i < 7; i++) getBone(side + "pf" + i).ifPresent(b -> b.setScaleZ(vane));
                for (int i = 0; i < 6; i++) getBone(side + "fan" + i).ifPresent(b -> b.setScaleZ(vane));
            }
        }
        // 2.0.74: calves are born without tusks (one model for all ages, so it is set every time)
        getBone("tusks").ifPresent(b -> b.setHidden(animatable.growth() < 0.3F));
        getBone("joey").ifPresent(b -> b.setHidden(!(animatable instanceof com.ingen.ingengenes.entity.GeneAnimalEntity g && g.carriesYoung() && !g.rolledUp())));
        if (animatable instanceof com.ingen.ingengenes.entity.GeneAnimalEntity g && com.ingen.ingengenes.entity.LivingHabits.of(g.kind()).hangs)
            getBone("heart").ifPresent(b -> b.setHidden(g.solid(state.getPartialTick()) < 0.62F)); // glass frog asleep: nearly all of its blood waits in the liver
        if (animatable instanceof com.ingen.ingengenes.entity.GeneAnimalEntity g && com.ingen.ingengenes.entity.LivingHabits.of(g.kind()).squeezes != null) {
            // python: the last meal is a bulge behind the middle; what follows is made small again by as much (set for every one: they share this model)
            boolean full = g.gorged();
            swell("tail_1", full ? 1.35F : 1.0F);
            swell("tail_2", full ? 1.28F : 1.0F);
            swell("tail_4", full ? 1.0F / 1.28F : 1.0F);
            swell("tail_5", full ? 1.0F / 1.35F : 1.0F);
        }
        if (animatable instanceof BaseDinoEntity dino) com.ingen.ingengenes.client.gene.GenePose.apply(dino, geo, state.getPartialTick()); // 2.0.75
        if (animatable.isDinoSleeping()) {
            return;
        }
        EntityModelData data = state.getData(DataTickets.ENTITY_MODEL_DATA);
        if (data == null) {
            return;
        }
        // EntityModelData already carries yaw/pitch negated into GeckoLib's bone convention.
        // Every animation keys the head bone, so it is reset each frame and adding here never accumulates.
        float yaw = Mth.clamp(data.netHeadYaw(), -70.0F, 70.0F) * Mth.DEG_TO_RAD;
        float pitch = Mth.clamp(data.headPitch(), -45.0F, 45.0F) * Mth.DEG_TO_RAD;
        float aim = animatable.craneAim(state.getPartialTick());
        float rest = 1.0F - aim;
        getBone("head").ifPresent(b -> {
            b.setRotX(b.getRotX() + pitch * 0.6F * rest);
            b.setRotY(b.getRotY() + yaw * 0.55F * rest);
        });
        getBone("neck_1").ifPresent(b -> b.setRotY(b.getRotY() + yaw * 0.15F * rest));
        if (aim > 0.0F) aimNeck(pitch * aim, yaw * aim);
        int act = animatable.dinoAction();
        if (act == DinoAnimations.ACT_FEEL || act == DinoAnimations.ACT_EASE) {
            // Neovenator: trunk and neck go along, so that the lips come to the block, on the ground or over its head
            getBone("body").ifPresent(b -> b.setRotX(b.getRotX() + pitch * 0.6F));
            getBone("neck_1").ifPresent(b -> b.setRotX(b.getRotX() + pitch * 0.5F));
            getBone("neck_2").ifPresent(b -> b.setRotX(b.getRotX() + pitch * 0.3F));
        }
        getBone("neck").ifPresent(b -> b.setRotY(b.getRotY() + yaw * 0.15F));
    }

    private void swell(String bone, float to) {
        getBone(bone).ifPresent(b -> {
            b.setScaleX(to);
            b.setScaleY(to);
            b.setScaleZ(to);
        });
    }

    // shares of the angle each joint takes, so that the line from the first joint to the mouth turns by just that angle
    private static final float[] AIM_PITCH = {0.5F, 0.4F, 0.22F};
    private static final float[] AIM_YAW = {0.435F, 0.326F, 0.217F, 0.163F, 0.163F};

    /** Points the whole neck of the "crane" clip, which holds it level: every joint turns about the true vertical, however far the ones before it are bent. */
    private void aimNeck(float pitch, float yaw) {
        float bent = 0.0F;
        for (int i = 0; i < AIM_YAW.length; i++) {
            var bone = getBone("neck_" + (i + 1)).orElse(null);
            if (bone == null) return;
            float turn = yaw * AIM_YAW[i];
            bone.setRotY(bone.getRotY() + turn * Mth.cos(bent));
            bone.setRotZ(bone.getRotZ() - turn * Mth.sin(bent));
            if (i < AIM_PITCH.length) bone.setRotX(bone.getRotX() + pitch * AIM_PITCH[i]);
            bent += bone.getRotX();
        }
    }
}
