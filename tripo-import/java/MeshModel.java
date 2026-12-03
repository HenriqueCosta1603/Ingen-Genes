package com.ingen.ingengenes.client.mesh;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;

import java.io.DataInputStream;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;

/**
 * Malha triangulada carregada de assets/ingen_genes/meshes/<especie>.ingm
 * Formato (big-endian): "INGM", int versao(1), int nVerts, int nTris,
 * nVerts x 8 floats (x,y,z em blocos, u,v 0..1 com origem no topo, nx,ny,nz),
 * nTris x 3 ints (indices).
 * Espaco do modelo: Y pra cima, origem no centro dos pes (y=0), cabeca para -Z
 * (mesmo padrao dos modelos Blockbench/GeckoLib).
 */
public final class MeshModel {
    private static final Map<String, MeshModel> CACHE = new HashMap<>();

    public final float[] verts; // stride 8
    public final int[] tris;
    public final float minY, maxY, minZ, maxZ;

    private MeshModel(float[] verts, int[] tris) {
        this.verts = verts;
        this.tris = tris;
        float a = Float.MAX_VALUE, b = -Float.MAX_VALUE, c = Float.MAX_VALUE, d = -Float.MAX_VALUE;
        for (int i = 0; i < verts.length; i += 8) {
            a = Math.min(a, verts[i + 1]); b = Math.max(b, verts[i + 1]);
            c = Math.min(c, verts[i + 2]); d = Math.max(d, verts[i + 2]);
        }
        minY = a; maxY = b; minZ = c; maxZ = d;
    }

    /** Retorna null se o arquivo nao existir ou estiver corrompido (o renderer cai no GeckoLib). */
    public static synchronized MeshModel get(String species) {
        if (CACHE.containsKey(species)) return CACHE.get(species);
        MeshModel m = null;
        ResourceLocation loc = ResourceLocation.fromNamespaceAndPath("ingen_genes", "meshes/" + species + ".ingm");
        try {
            var res = Minecraft.getInstance().getResourceManager().getResource(loc);
            if (res.isPresent()) {
                try (InputStream in = res.get().open(); DataInputStream din = new DataInputStream(in)) {
                    byte[] magic = new byte[4];
                    din.readFully(magic);
                    if (magic[0] == 'I' && magic[1] == 'N' && magic[2] == 'G' && magic[3] == 'M' && din.readInt() == 1) {
                        int nv = din.readInt(), nt = din.readInt();
                        float[] v = new float[nv * 8];
                        for (int i = 0; i < v.length; i++) v[i] = din.readFloat();
                        int[] t = new int[nt * 3];
                        for (int i = 0; i < t.length; i++) t[i] = din.readInt();
                        m = new MeshModel(v, t);
                    }
                }
            }
        } catch (Exception e) {
            com.ingen.ingengenes.IngenGenes.LOGGER.error("[InGen] Falha ao ler malha {}", loc, e);
            m = null;
        }
        CACHE.put(species, m);
        return m;
    }

    /** Limpa o cache (chamar em reload de resource pack, opcional). */
    public static synchronized void clear() { CACHE.clear(); }

    /**
     * Desenha a malha. RenderTypes de entidade usam QUADS, entao cada triangulo
     * vira um quad degenerado (v0,v1,v2,v2).
     */
    public void render(PoseStack pose, VertexConsumer vc, int light, int overlay, int argb) {
        PoseStack.Pose p = pose.last();
        float[] v = verts;
        for (int i = 0; i < tris.length; i += 3) {
            emit(p, vc, v, tris[i] * 8, light, overlay, argb);
            emit(p, vc, v, tris[i + 1] * 8, light, overlay, argb);
            emit(p, vc, v, tris[i + 2] * 8, light, overlay, argb);
            emit(p, vc, v, tris[i + 2] * 8, light, overlay, argb);
        }
    }

    private static void emit(PoseStack.Pose p, VertexConsumer vc, float[] v, int o, int light, int overlay, int argb) {
        vc.addVertex(p, v[o], v[o + 1], v[o + 2])
          .setColor(argb)
          .setUv(v[o + 3], v[o + 4])
          .setOverlay(overlay)
          .setLight(light)
          .setNormal(p, v[o + 5], v[o + 6], v[o + 7]);
    }
}
