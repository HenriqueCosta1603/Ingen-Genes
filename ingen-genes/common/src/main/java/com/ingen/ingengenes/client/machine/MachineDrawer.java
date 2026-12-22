package com.ingen.ingengenes.client.machine;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FastColor;
import net.minecraft.util.Mth;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** Sends a posed {@link MachineModel} to the buffers. The pose stack must already be in model pixels. */
final class MachineDrawer {
    private static final ResourceLocation WHITE = ResourceLocation.withDefaultNamespace("textures/misc/white.png");
    private static final int[] NO_TINT = {-1, -1, -1};

    /** Colours of an egg slot: {unused, shell, spots}. */
    interface EggTint {
        int[] of(int slot);
    }

    private MachineDrawer() {}

    /** @param glow 0..1 brightness of screens, lamps and liquids */
    static void draw(MachineModel model, PoseStack pose, MultiBufferSource buffers, int light, int overlay, float glow, EggTint eggs) {
        layer(model, MachineModel.SOLID, pose, buffers.getBuffer(RenderType.entityCutout(model.texture)), light, overlay, 1.0F, eggs);
        if (glow > 0.01F) {
            layer(model, MachineModel.GLOW, pose, buffers.getBuffer(RenderType.eyes(model.glowTexture)),
                    LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, glow, eggs);
        }
    }

    /** Last, after everything that is inside the machine: glass hides whatever is drawn behind it later. */
    static void glass(MachineModel model, PoseStack pose, MultiBufferSource buffers, int light, int overlay) {
        layer(model, MachineModel.GLASS, pose, buffers.getBuffer(RenderType.entityTranslucentCull(model.texture)), light, overlay, 1.0F, null);
    }

    private static void layer(MachineModel model, int layer, PoseStack pose, VertexConsumer out, int light, int overlay, float glow, EggTint eggs) {
        // the glow layer adds its colour to what is below, so its strength is in the colour, not in the alpha
        int white = FastColor.ARGB32.colorFromFloat(1.0F, glow, glow, glow);
        Matrix4f m = new Matrix4f();
        Matrix3f n = new Matrix3f();
        Vector3f v = new Vector3f();
        for (MachineModel.Bone bone : model.bones) {
            if (!bone.visible) continue;
            for (int tint = 0; tint < 3; tint++) {
                float[] q = bone.quads[layer][tint];
                if (q == null) continue;
                int[] tints = bone.egg >= 0 && eggs != null ? eggs.of(bone.egg) : NO_TINT;
                int color = tint == 0 ? white : tints[tint];
                m.set(pose.last().pose()).mul(bone.matrix);
                n.set(pose.last().normal()).mul(new Matrix3f(bone.matrix).normal());
                for (int i = 0; i < q.length; i += MachineModel.STRIDE) {
                    n.transform(q[i + 5], q[i + 6], q[i + 7], v).normalize();
                    float nx = v.x, ny = v.y, nz = v.z;
                    m.transformPosition(q[i], q[i + 1], q[i + 2], v);
                    out.addVertex(v.x, v.y, v.z, color, q[i + 3], q[i + 4], overlay, light, nx, ny, nz);
                }
            }
        }
    }

    /** Dust, sparks, steam and bubbles of the machine at {@code progress}. */
    static void particles(MachineModel model, PoseStack pose, MultiBufferSource buffers, int light, float seconds, float progress, float strength) {
        VertexConsumer out = null;
        Vector3f v = new Vector3f();
        for (MachineModel.Emitter e : model.emitters) {
            if (progress < e.from() || progress > e.to()) continue;
            if (out == null) out = buffers.getBuffer(RenderType.entityTranslucentCull(WHITE));
            for (int i = 0; i < e.count(); i++) {
                float a = Mth.frac(seconds * e.rate() + i / (float) e.count());
                float s = e.size() * (1 + e.grow() * a) * strength * 0.5F;
                float x = e.pos()[0] + Mth.sin(i * 2.4F) * e.spread() + e.vel()[0] * a;
                float y = e.pos()[1] + e.vel()[1] * a;
                float z = e.pos()[2] + Mth.cos(i * 3.7F) * e.spread() + e.vel()[2] * a;
                float alpha = e.alpha() < 1 ? e.alpha() * (1 - a) : 1.0F;
                cube(out, pose.last(), v, x, y, z, s, FastColor.ARGB32.color(Mth.floor(alpha * 255), e.colors()[i % e.colors().length]), light);
            }
        }
    }

    private static final float[][] CUBE = {
            {-1, 1, 1, -1, -1, 1, 1, -1, 1, 1, 1, 1, 0, 0, 1}, {1, 1, -1, 1, -1, -1, -1, -1, -1, -1, 1, -1, 0, 0, -1},
            {1, 1, 1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1, 0, 0}, {-1, 1, -1, -1, -1, -1, -1, -1, 1, -1, 1, 1, -1, 0, 0},
            {-1, 1, -1, -1, 1, 1, 1, 1, 1, 1, 1, -1, 0, 1, 0}, {-1, -1, 1, -1, -1, -1, 1, -1, -1, 1, -1, 1, 0, -1, 0}};

    private static void cube(VertexConsumer out, PoseStack.Pose pose, Vector3f v, float x, float y, float z, float s, int color, int light) {
        for (float[] f : CUBE) {
            pose.transformNormal(f[12], f[13], f[14], v);
            float nx = v.x, ny = v.y, nz = v.z;
            for (int i = 0; i < 4; i++) {
                pose.pose().transformPosition(x + f[i * 3] * s, y + f[i * 3 + 1] * s, z + f[i * 3 + 2] * s, v);
                out.addVertex(v.x, v.y, v.z, color, i > 1 ? 1 : 0, i == 1 || i == 2 ? 1 : 0, OverlayTexture.NO_OVERLAY, light, nx, ny, nz);
            }
        }
    }
}
