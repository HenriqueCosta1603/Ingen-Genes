package com.ingen.ingengenes.client.gene;

import com.ingen.ingengenes.entity.BaseDinoEntity;
import com.ingen.ingengenes.entity.GeneAnimalEntity;
import com.ingen.ingengenes.entity.anim.DinoAnimations;
import com.ingen.ingengenes.genetics.ExtraGene;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FastColor;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import org.jetbrains.annotations.Nullable;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;

/**
 * 2.0.77: iridescence. The colour is no pigment but light thrown back by thin layers in the feathers, so each face shines only while it looks at the viewer, and its hue moves with the angle.
 * The hummingbird has its own texture for it (sheen/&lt;sex&gt;_&lt;race&gt;.png, only the feathers that shine); a dinosaur with ExtraGene.IRIDESCENCE wears it all over, from violet at the edges to green in the middle.
 */
public class SheenLayer<T extends LivingEntity & DinoAnimations.Animated> extends GeoRenderLayer<T> {
    /** From the edge (seen at a flat angle) to the middle (seen straight on). */
    private static final int[] BIRD = {0xB8A0FF, 0xFFFFFF, 0xFFFFFF, 0xFFF4D8}, GENE = {0x9A2BE8, 0x7038FF, 0x2E62FF, 0x12C4E0, 0x24E884};

    public SheenLayer(GeoRenderer<T> renderer) {
        super(renderer);
    }

    @Override
    public void render(PoseStack pose, T animatable, BakedGeoModel model, @Nullable RenderType type, MultiBufferSource buffers, @Nullable VertexConsumer buffer,
                       float partialTick, int packedLight, int packedOverlay) {
        if (animatable.isInvisible()) return;
        if (animatable instanceof GeneAnimalEntity bird) {
            if (bird.isBaby()) return; // the first plumage is dull
            ResourceLocation skin = bird.getActiveTexture();
            shine(skin.withPath(p -> p.substring(0, p.lastIndexOf('/')) + "/sheen" + p.substring(p.lastIndexOf('/'))), BIRD, 1.0F, pose, animatable, model, buffers, partialTick, packedLight, packedOverlay);
        } else if (animatable instanceof BaseDinoEntity dino && dino.hasGene(ExtraGene.IRIDESCENCE)) {
            shine(GeneSkins.over(dino.getActiveTexture(), getGeoModel().getModelResource(animatable), GeneSkins.Kind.GREY), GENE, 0.78F, pose, animatable, model, buffers, partialTick, packedLight, packedOverlay);
        }
    }

    private void shine(ResourceLocation skin, int[] hues, float full, PoseStack pose, T animatable, BakedGeoModel model, MultiBufferSource buffers, float partialTick, int light, int overlay) {
        RenderType over = RenderType.entityTranslucent(skin);
        getRenderer().reRender(model, pose, buffers, animatable, over, new Facing(buffers.getBuffer(over), hues, full), partialTick, light, overlay, 0xFFFFFFFF);
    }

    /** Colours every corner by the angle between its face and the line of sight. Positions are relative to the camera, so the way to the eye is the opposite of the position. */
    private record Facing(VertexConsumer to, int[] hues, float full) implements VertexConsumer {
        @Override
        public void addVertex(float x, float y, float z, int color, float u, float v, int overlay, int light, float nx, float ny, float nz) {
            float far = Mth.sqrt(x * x + y * y + z * z), facing = far < 1.0E-4F ? 1.0F : Math.abs(x * nx + y * ny + z * nz) / far;
            float at = Mth.clamp(facing * facing, 0.0F, 0.999F) * (hues.length - 1);
            int i = (int) at, hue = FastColor.ARGB32.lerp(at - i, 0xFF000000 | hues[i], 0xFF000000 | hues[i + 1]);
            float strong = Mth.clamp((facing - 0.05F) / 0.7F, 0.0F, 1.0F);
            to.addVertex(x, y, z, (int) (full * strong * strong * (3.0F - 2.0F * strong) * 255.0F) << 24 | hue & 0xFFFFFF, u, v, overlay, light, nx, ny, nz);
        }

        @Override public VertexConsumer addVertex(float x, float y, float z) { to.addVertex(x, y, z); return this; }
        @Override public VertexConsumer setColor(int r, int g, int b, int a) { to.setColor(r, g, b, a); return this; }
        @Override public VertexConsumer setUv(float u, float v) { to.setUv(u, v); return this; }
        @Override public VertexConsumer setUv1(int u, int v) { to.setUv1(u, v); return this; }
        @Override public VertexConsumer setUv2(int u, int v) { to.setUv2(u, v); return this; }
        @Override public VertexConsumer setNormal(float x, float y, float z) { to.setNormal(x, y, z); return this; }
    }
}
