package com.ingen.ingengenes.client.renderer;

import com.ingen.ingengenes.InGenGenes;
import com.ingen.ingengenes.client.mesh.MeshModel;
import com.ingen.ingengenes.client.model.DinoGeoModel;
import com.ingen.ingengenes.client.model.DinoRenderDefs;
import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.DinoSpecies;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;
import software.bernie.geckolib.util.Color;

import java.util.Map;

/** 2.0.11: GeckoLib renderer for every InGen species (geometry, animations and texture set per species). */
public class DinoEntityRenderer<T extends LivingEntity & DinoAnimations.Animated> extends GeoEntityRenderer<T> {
    /**
     * 2.0.18: species drawn with a Tripo 3D mesh (assets/ingen_genes/meshes/<species>.ingm) instead of the GeckoLib
     * cubes. The value is the base scale that makes the mesh (built at real size, 1 unit = 1 block) as long as the
     * 2.0.17 GeckoLib model in game: geo length / 16 * renderScale * stretch / mesh length.
     */
    private static final Map<String, Float> MESH_SCALE = Map.of();   // 2.0.30: empty - every species is GeckoLib cubes now
    // 2.0.26: tyrannosaurus left the mesh list - it is GeckoLib cubes again, "Fossils and Archeology Revival" style
    // (scripts/pipeline/s26/trex_far26.py, docs/direcao-visual-far.md); 2.0.29: velociraptor (raptor_far29.py); 2.0.30: deinonychus (deino_far30.py)

    private final String species;
    private final float baseShadow;
    /** 2.0.12: size of a fresh hatchling relative to the adult, from the real hatchling length (DinoSpecies). */
    private final float hatchlingScale;
    private final float meshScale;
    private final RenderType meshRenderType;
    /** Set if the mesh failed once: the species stays on GeckoLib for the rest of the session. */
    private boolean meshBroken;

    public DinoEntityRenderer(EntityRendererProvider.Context context, String species) {
        super(context, new DinoGeoModel<>(species));
        this.species = species;
        // 2.0.19: gene-donor animals are not dinosaur species: their size comes from GeneAnimal
        com.ingen.ingengenes.lab.GeneAnimal animal = com.ingen.ingengenes.lab.GeneAnimal.byId(species);
        if (animal != null) {
            this.baseShadow = Math.min(4.0F, animal.width * (com.ingen.ingengenes.entity.LivingHabits.of(animal).moods || animal == com.ingen.ingengenes.lab.GeneAnimal.HUMMINGBIRD || animal == com.ingen.ingengenes.lab.GeneAnimal.DART_FROG || animal == com.ingen.ingengenes.lab.GeneAnimal.GLASS_FROG ? 0.3F : 0.6F)); // narrow as a leaf
            this.hatchlingScale = animal.babyScale;
        } else {
            DinoSpecies spec = DinoSpecies.get(species);
            this.baseShadow = Math.min(4.0F, spec.width() * 0.6F);
            this.hatchlingScale = spec.hatchlingScale();
        }
        if (animal != null && com.ingen.ingengenes.entity.LivingHabits.of(animal).moods) addRenderLayer(new MoodLayer<>(this));
        if (animal != null && com.ingen.ingengenes.entity.LivingHabits.of(animal).dive != null && com.ingen.ingengenes.entity.LivingHabits.of(animal).dive.glows) addRenderLayer(new GlowLayer<>(this));
        if (animal == null || animal == com.ingen.ingengenes.lab.GeneAnimal.HUMMINGBIRD || animal == com.ingen.ingengenes.lab.GeneAnimal.DUCK) addRenderLayer(new com.ingen.ingengenes.client.gene.SheenLayer<>(this));
        if (animal == null || animal == com.ingen.ingengenes.lab.GeneAnimal.ELECTRIC_EEL) addRenderLayer(new com.ingen.ingengenes.client.gene.GeneSparkLayer<>(this));
        if (com.ingen.ingengenes.entity.NewDinos.blushes(species)) addRenderLayer(new BlushLayer<>(this));
        if (com.ingen.ingengenes.entity.NewDinos.scars(species)) addRenderLayer(new ScarLayer<>(this));
        if (com.ingen.ingengenes.entity.NewDinos.dusts(species)) addRenderLayer(new DustLayer<>(this));
        if (com.ingen.ingengenes.entity.NewDinos.adornReach(species) > 0.0D) addRenderLayer(new AdornLayer<>(this));
        if (com.ingen.ingengenes.entity.NewDinos.composts(species)) addRenderLayer(new GiftLayer<>(this, 0.8F));
        if (com.ingen.ingengenes.entity.NewDinos.mills(species)) addRenderLayer(new GiftLayer<>(this, 1.5F));
        if (com.ingen.ingengenes.entity.NewDinos.eases(species)) addRenderLayer(new GiftLayer<>(this, 2.0F));
        if (com.ingen.ingengenes.entity.NewDinos.woos(species)) addRenderLayer(new GiftLayer<>(this, 1.05F));
        if (com.ingen.ingengenes.entity.NewDinos.stamps(species)) addRenderLayer(new GiftLayer<>(this, 0.6F));
        if (com.ingen.ingengenes.entity.NewDinos.carves(species)) addRenderLayer(new GiftLayer<>(this, 1.3F));
        if (com.ingen.ingengenes.entity.NewDinos.lights(species) > 0.0D) addRenderLayer(new GiftLayer<>(this, 0.9F));
        if (com.ingen.ingengenes.entity.NewDinos.cracks(species) > 0.0D) addRenderLayer(new GiftLayer<>(this, 0.62F));
        if (animal == null || com.ingen.ingengenes.entity.LivingHabits.of(animal).collects || com.ingen.ingengenes.entity.LivingHabits.of(animal).feedsMate) addRenderLayer(new BillLayer<>(this));
        if (animal == null) { // 2.0.75
            addRenderLayer(new com.ingen.ingengenes.client.gene.GeneCoatLayer<>(this));
            addRenderLayer(new com.ingen.ingengenes.client.gene.GeneArmourLayer<>(this));
            addRenderLayer(new com.ingen.ingengenes.client.gene.GeneQuillLayer<>(this));
            addRenderLayer(new com.ingen.ingengenes.client.gene.GeneEyeLayer<>(this));
            addRenderLayer(new com.ingen.ingengenes.client.gene.GeneCrestLayer<>(this));
            addRenderLayer(new com.ingen.ingengenes.client.gene.GeneWebLayer<>(this));
            addRenderLayer(new com.ingen.ingengenes.client.gene.GeneGlideLayer<>(this));
            addRenderLayer(new com.ingen.ingengenes.client.gene.GeneStarLayer<>(this));
            addRenderLayer(new com.ingen.ingengenes.client.gene.GeneBillLayer<>(this));
            addRenderLayer(new com.ingen.ingengenes.client.gene.GeneFinLayer<>(this));
            addRenderLayer(new com.ingen.ingengenes.client.gene.GeneToothLayer<>(this));
            addRenderLayer(new com.ingen.ingengenes.client.gene.GeneClubLayer<>(this));
            addRenderLayer(new com.ingen.ingengenes.client.gene.GeneLeafLayer<>(this));
            addRenderLayer(new com.ingen.ingengenes.client.gene.GeneBellLayer<>(this));
        }
        addRenderLayer(new SplinterLayer<>(this, species));
        this.shadowRadius = baseShadow;
        // 2.0.12: real height; horizontal stretch towards the real length (see DinoRenderDefs.stretch)
        float scale = DinoRenderDefs.renderScale(species);
        withScale(scale * DinoRenderDefs.stretch(species), scale);
        Float ms = MESH_SCALE.get(species);
        this.meshScale = ms == null ? 0.0F : ms;
        this.meshRenderType = ms == null ? null : RenderType.entityCutoutNoCull(
                ResourceLocation.fromNamespaceAndPath(InGenGenes.MOD_ID, "textures/entity/mesh/" + species + ".png"));
    }

    public static <E extends LivingEntity & DinoAnimations.Animated> EntityRendererProvider<E> of(String species) {
        return context -> new DinoEntityRenderer<E>(context, species);
    }

    private float growthScale(DinoAnimations.Animated entity) {
        return Mth.lerp(Mth.clamp(entity.growth(), 0.0F, 1.0F), hatchlingScale, 1.0F);
    }

    /** 2.0.77: glass is drawn with see-through colours. */
    @Override
    public RenderType getRenderType(T animatable, ResourceLocation texture, @org.jetbrains.annotations.Nullable MultiBufferSource buffers, float partialTick) {
        RenderType usual = super.getRenderType(animatable, texture, buffers, partialTick);
        return usual == null || animatable.isInvisible() || !animatable.glassy() ? usual : RenderType.entityTranslucent(texture);
    }

    /** What grows on it fades with the body. */
    @Override
    public void applyRenderLayers(PoseStack poseStack, T animatable, BakedGeoModel model, @org.jetbrains.annotations.Nullable RenderType type, MultiBufferSource buffers,
                                  @org.jetbrains.annotations.Nullable com.mojang.blaze3d.vertex.VertexConsumer buffer, float partialTick, int light, int overlay) {
        if (animatable.glassy() && animatable.solid(partialTick) < 0.55F) return;
        super.applyRenderLayers(poseStack, animatable, model, type, buffers, buffer, partialTick, light, overlay);
    }

    /** 2.0.12: visible mutations tint the skin / feathers. */
    @Override
    public Color getRenderColor(T animatable, float partialTick, int packedLight) {
        Color base = super.getRenderColor(animatable, partialTick, packedLight);
        int tint = animatable.tint();
        float solid = animatable.glassy() ? animatable.solid(partialTick) : 1.0F;
        if (tint == 0xFFFFFF && solid >= 1.0F) return base;
        return Color.ofARGB((int) (base.getAlpha() * solid), (tint >> 16) & 0xFF, (tint >> 8) & 0xFF, tint & 0xFF);
    }

    @Override
    public void scaleModelForRender(float widthScale, float heightScale, PoseStack poseStack, T animatable,
                                    BakedGeoModel model, boolean isReRender, float partialTick, int packedLight, int packedOverlay) {
        float g = growthScale(animatable);
        this.shadowRadius = buried(animatable) ? 0.0F : baseShadow * g;
        this.shadowStrength = animatable.glassy() ? animatable.solid(partialTick) * 0.8F : 1.0F;
        super.scaleModelForRender(widthScale * g, heightScale * g, poseStack, animatable, model, isReRender, partialTick, packedLight, packedOverlay);
    }

    /**
     * 2.0.21: aberrations. Asymmetric bodies are drawn wider than long (after the body rotation, so the distortion
     * turns with the animal); a trembling aberration shakes a little.
     */
    @Override
    protected void applyRotations(T animatable, PoseStack poseStack, float ageInTicks, float rotationYaw,
                                  float partialTick, float nativeScale) {
        if (animatable.deathTime > 0 && animatable instanceof BaseDinoEntity) {
            // 2.0.58: the body stays: lay it on the ground, not half way into it
            float fall = Math.min(1.0F, Mth.sqrt((animatable.deathTime + partialTick - 1.0F) / 20.0F * 1.6F));
            poseStack.translate(0.0F, fall * com.ingen.ingengenes.entity.anim.DinoGait.halfWidth(species), 0.0F);
        }
        if (animatable.getVehicle() instanceof BaseDinoEntity parent && com.ingen.ingengenes.entity.NewDinos.cradles(parent.speciesId()) && animatable.getType() == parent.getType()) {
            // a rider's body is turned towards its mount before it is drawn; a hatchling in the jaws lies across them (BaseDinoEntity.positionRider)
            rotationYaw = Mth.rotLerp(partialTick, parent.yBodyRotO, parent.yBodyRot) + 90.0F;
        }
        super.applyRotations(animatable, poseStack, ageInTicks, rotationYaw, partialTick, nativeScale);
        boolean ptero = animatable instanceof BaseDinoEntity d && d.winged();
        if (ptero || animatable instanceof com.ingen.ingengenes.entity.GeneAnimalEntity) {
            // 2.0.60: the nose follows the path and the body leans into the curve, around its middle
            LivingEntity dino = animatable;
            float pitch = ptero ? ((BaseDinoEntity) dino).flightPitch(partialTick) : ((com.ingen.ingengenes.entity.GeneAnimalEntity) dino).attitude().pitch(partialTick);
            float roll = ptero ? ((BaseDinoEntity) dino).flightRoll(partialTick) : ((com.ingen.ingengenes.entity.GeneAnimalEntity) dino).attitude().roll(partialTick);
            if (Math.abs(pitch) + Math.abs(roll) > 0.1F) {
                float mid = dino.getBbHeight() * 0.5F / Math.max(0.01F, nativeScale);
                poseStack.translate(0.0F, mid, 0.0F);
                poseStack.mulPose(Axis.XP.rotationDegrees(pitch));
                poseStack.mulPose(Axis.ZP.rotationDegrees(-roll));
                poseStack.translate(0.0F, -mid, 0.0F);
            }
        }
        applyAberration(animatable, poseStack, ageInTicks);
    }

    private static void applyAberration(LivingEntity entity, PoseStack poseStack, float ageInTicks) {
        if (!(entity instanceof BaseDinoEntity dino)) return;
        float[] xz = dino.getMutation().bodyScaleXZ();
        if (xz[0] != 1.0F || xz[1] != 1.0F) poseStack.scale(xz[0], 1.0F, xz[1]);
        if (dino.hasGene(com.ingen.ingengenes.genetics.ExtraGene.DOUBLE_MUSCLE)) poseStack.scale(1.26F, 1.05F, 1.04F);
        if (dino.isTrembling() && entity.deathTime <= 0) {
            poseStack.mulPose(Axis.ZP.rotationDegrees(Mth.sin(ageInTicks * 2.7F) * 3.0F));
            poseStack.mulPose(Axis.XP.rotationDegrees(Mth.cos(ageInTicks * 3.1F) * 2.0F));
        }
    }

    /** 2.0.58: only a flash of red when it dies; the body keeps its own colours. */
    @Override
    public int getPackedOverlay(T animatable, float u, float partialTick) {
        if (animatable.isDeadOrDying() && animatable.deathTime > 10) return net.minecraft.client.renderer.texture.OverlayTexture.NO_OVERLAY;
        return super.getPackedOverlay(animatable, u, partialTick);
    }

    // ------------------------------------------------------------------ 2.0.18: Tripo mesh

    @Override
    public void render(T entity, float entityYaw, float partialTick, PoseStack poseStack, MultiBufferSource bufferSource, int packedLight) {
        com.ingen.ingengenes.client.gene.Molehill.render(entity, partialTick, poseStack, bufferSource, packedLight);
        MeshModel mesh = (meshRenderType == null || meshBroken) ? null : MeshModel.get(species);
        if (mesh == null) {
            super.render(entity, entityYaw, partialTick, poseStack, bufferSource, packedLight);
            return;
        }
        boolean pushed = false;
        try {
            if (!entity.isInvisible()) {
                poseStack.pushPose();
                pushed = true;
                renderMesh(mesh, entity, partialTick, poseStack, bufferSource, packedLight);
                poseStack.popPose();
                pushed = false;
            }
        } catch (RuntimeException e) {
            if (pushed) poseStack.popPose();
            meshBroken = true;
            InGenGenes.LOGGER.error("[InGen] Mesh render failed for {}, falling back to GeckoLib", species, e);
            super.render(entity, entityYaw, partialTick, poseStack, bufferSource, packedLight);
            return;
        }
        // name tag (EntityRenderer.render) and leash, exactly as GeckoLib does after the model
        renderFinal(poseStack, entity, null, bufferSource, null, partialTick, packedLight,
                getPackedOverlay(entity, 0.0F, partialTick), 0xFFFFFFFF);
    }

    private void renderMesh(MeshModel mesh, T entity, float partialTick, PoseStack poseStack,
                            MultiBufferSource bufferSource, int packedLight) {
        float g = growthScale(entity);
        this.shadowRadius = buried(entity) ? 0.0F : baseShadow * g;
        float s = meshScale * g * entity.getScale();

        float bodyYaw = Mth.rotLerp(partialTick, entity.yBodyRotO, entity.yBodyRot);
        poseStack.mulPose(Axis.YP.rotationDegrees(180.0F - bodyYaw));

        // death: same fall to the side as GeckoLib / LivingEntityRenderer
        if (entity.deathTime > 0) {
            float f = Mth.sqrt((entity.deathTime + partialTick - 1.0F) / 20.0F * 1.6F);
            poseStack.mulPose(Axis.ZP.rotationDegrees(Math.min(f, 1.0F) * getDeathMaxRotation(entity)));
        } else if (!entity.isDinoSleeping()) {
            // simple procedural gait: the mesh has no bones, so it bobs and rolls with the walk cycle
            float pos = entity.walkAnimation.position(partialTick);
            float speed = Math.min(1.0F, entity.walkAnimation.speed(partialTick));
            float height = mesh.maxY * s;
            poseStack.translate(0.0F, Math.abs(Mth.sin(pos * 0.6F)) * 0.03F * height * speed, 0.0F);
            poseStack.mulPose(Axis.ZP.rotationDegrees(Mth.sin(pos * 0.3F) * 2.0F * speed));
        }
        applyAberration(entity, poseStack, entity.tickCount + partialTick);
        poseStack.scale(s, s, s);

        int overlay = getPackedOverlay(entity, 0.0F, partialTick);
        mesh.render(poseStack, bufferSource.getBuffer(meshRenderType), packedLight, overlay, meshColor(entity));
    }

    /** Race (forest / desert / arctic) and sex as a tint over the single mesh texture, times the mutation tint. */
    private static int meshColor(LivingEntity entity) {
        float r = 1.0F, gr = 1.0F, b = 1.0F;
        if (entity instanceof BaseDinoEntity dino) {
            switch (dino.getVariant()) {
                case DESERT_130002 -> { gr = 0xEB / 255.0F; b = 0xC8 / 255.0F; }
                case ARCTIC_130003 -> { r = 0xE1 / 255.0F; gr = 0xE6 / 255.0F; b = 0xF0 / 255.0F; }
                default -> { }
            }
            if (!dino.isMale()) { r *= 0.92F; gr *= 0.92F; b *= 0.92F; }
            int tint = dino.tint();
            if (tint != 0xFFFFFF) {
                r *= ((tint >> 16) & 0xFF) / 255.0F;
                gr *= ((tint >> 8) & 0xFF) / 255.0F;
                b *= (tint & 0xFF) / 255.0F;
            }
        }
        return 0xFF000000 | (Math.round(r * 255.0F) << 16) | (Math.round(gr * 255.0F) << 8) | Math.round(b * 255.0F);
    }

    /** In the ground: no shadow. */
    private static boolean buried(LivingEntity e) {
        return e instanceof com.ingen.ingengenes.entity.GeneAnimalEntity a && a.underGround() || e instanceof BaseDinoEntity d && d.underGround();
    }
}
