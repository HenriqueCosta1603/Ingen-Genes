"""
Gerador de UVs alinhadas a pixel e pintor procedural de texturas baseado em Direção Visual.
Zero dependências externas obrigatórias: inclui leitor/escritor PNG puro em Python (zlib + struct)
e integração direta com Blender (bpy / bmesh).
"""

from __future__ import annotations

import math
import os
import struct
import zlib
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

try:
    import bpy
    import bmesh
    from mathutils import Vector
except ImportError:
    bpy = None  # type: ignore
    bmesh = None  # type: ignore


# ---------------------------------------------------------------------------
# Utilitários de Cor e Hue-Shifting (sem dependências externas)
# ---------------------------------------------------------------------------

def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hsv(r: int, g: int, b: int) -> Tuple[float, float, float]:
    rf, gf, bf = r / 255.0, g / 255.0, b / 255.0
    mx, mn = max(rf, gf, bf), min(rf, gf, bf)
    df = mx - mn
    if df == 0:
        h = 0.0
    elif mx == rf:
        h = ((gf - bf) / df) % 6.0
    elif mx == gf:
        h = (bf - rf) / df + 2.0
    else:
        h = (rf - gf) / df + 4.0
    h /= 6.0
    s = 0.0 if mx == 0 else df / mx
    return h, s, mx


def hsv_to_rgb(h: float, s: float, v: float) -> Tuple[int, int, int]:
    h = h % 1.0
    s = max(0.0, min(1.0, s))
    v = max(0.0, min(1.0, v))
    i = int(h * 6.0)
    f = h * 6.0 - i
    p = v * (1.0 - s)
    q = v * (1.0 - f * s)
    t = v * (1.0 - (1.0 - f) * s)
    i %= 6
    if i == 0:
        rf, gf, bf = v, t, p
    elif i == 1:
        rf, gf, bf = q, v, p
    elif i == 2:
        rf, gf, bf = p, v, t
    elif i == 3:
        rf, gf, bf = p, q, v
    elif i == 4:
        rf, gf, bf = t, p, v
    else:
        rf, gf, bf = v, p, q
    return int(round(rf * 255)), int(round(gf * 255)), int(round(bf * 255))


def hue_shift_shade(rgb: Tuple[int, int, int], amount: float) -> Tuple[int, int, int]:
    """
    Ajusta luminosidade com deslocamento de matiz (hue-shifting):
    amount < 0 -> sombra mais fria (desloca rumo a azul/roxo, +saturação)
    amount > 0 -> luz mais quente (desloca rumo a amarelo/creme, -saturação leve)
    """
    h, s, v = rgb_to_hsv(*rgb)
    # Em HSV, azul/violeta ~ 0.65, amarelo quente ~ 0.14
    target_h = 0.14 if amount > 0 else 0.66
    # Menor caminho angular no círculo de matiz
    diff = ((target_h - h + 0.5) % 1.0) - 0.5
    h_new = (h + diff * min(0.22, abs(amount) * 0.35)) % 1.0
    if amount < 0:
        s_new = min(1.0, s * (1.0 + abs(amount) * 0.25))
    else:
        s_new = max(0.0, s * (1.0 - amount * 0.18))
    v_new = max(0.04, min(0.98, v + amount))
    return hsv_to_rgb(h_new, s_new, v_new)


def lerp_rgb(c1: Tuple[int, int, int], c2: Tuple[int, int, int], t: float) -> Tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(round(c1[0] + (c2[0] - c1[0]) * t)),
        int(round(c1[1] + (c2[1] - c1[1]) * t)),
        int(round(c1[2] + (c2[2] - c1[2]) * t)),
    )


# ---------------------------------------------------------------------------
# Escritor PNG Puro em Python (RGBA 8-bit)
# ---------------------------------------------------------------------------

def write_png_rgba(filepath: str, width: int, height: int, pixels: bytearray) -> None:
    """Grava buffer RGBA (width * height * 4 bytes, topo->base) em arquivo PNG válido."""
    def _chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    raw_rows = bytearray()
    stride = width * 4
    for y in range(height):
        raw_rows.append(0)  # filter type 0
        start = y * stride
        raw_rows.extend(pixels[start : start + stride])

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows), level=6)
    png_bytes = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    with open(filepath, "wb") as f:
        f.write(png_bytes)


def _hash3(ix: int, iy: int, iz: int, seed: int = 1337) -> float:
    n = ix * 374761393 + iy * 668265263 + iz * 2147483647 + seed * 1597334677
    n = (n ^ (n >> 13)) * 1274126177
    n = n ^ (n >> 16)
    return (n & 0xFFFFFF) / float(0xFFFFFF)


def value_noise_3d(x: float, y: float, z: float, seed: int = 1337) -> float:
    """Ruído 3D suave determinístico em Python puro [0..1]."""
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = x - ix, y - iy, z - iz
    ux = fx * fx * (3.0 - 2.0 * fx)
    uy = fy * fy * (3.0 - 2.0 * fy)
    uz = fz * fz * (3.0 - 2.0 * fz)

    c000 = _hash3(ix, iy, iz, seed)
    c100 = _hash3(ix + 1, iy, iz, seed)
    c010 = _hash3(ix, iy + 1, iz, seed)
    c110 = _hash3(ix + 1, iy + 1, iz, seed)
    c001 = _hash3(ix, iy, iz + 1, seed)
    c101 = _hash3(ix + 1, iy, iz + 1, seed)
    c011 = _hash3(ix, iy + 1, iz + 1, seed)
    c111 = _hash3(ix + 1, iy + 1, iz + 1, seed)

    x00 = c000 + (c100 - c000) * ux
    x10 = c010 + (c110 - c010) * ux
    x01 = c001 + (c101 - c001) * ux
    x11 = c011 + (c111 - c011) * ux
    xy0 = x00 + (x10 - x00) * uy
    xy1 = x01 + (x11 - x01) * uy
    return xy0 + (xy1 - xy0) * uz


@dataclass
class FaceUVRecord:
    obj_name: str
    role: str
    rect_px: Tuple[int, int, int, int]  # (x, y, w, h) em pixels (topo->base)
    p00: Tuple[float, float, float]     # canto UV (0, 0) no espaço do modelo
    p10: Tuple[float, float, float]     # canto UV (1, 0) no espaço do modelo
    p01: Tuple[float, float, float]     # canto UV (0, 1) no espaço do modelo
    p11: Tuple[float, float, float]     # canto UV (1, 1) no espaço do modelo
    normal: Tuple[float, float, float]


def infer_role_from_name(name: str) -> str:
    low = name.lower()
    if any(k in low for k in ("eye", "pupil", "iris")):
        return "eye"
    if any(k in low for k in ("claw", "horn", "tooth", "teeth", "beak", "nail")):
        return "claw"
    if any(k in low for k in ("sail", "frill", "crest", "plate", "accent", "spike")):
        return "accent"
    if any(k in low for k in ("feather", "wing", "plume")):
        return "feather"
    if any(k in low for k in ("ventral", "belly", "jaw_under", "throat")):
        return "belly"
    if any(k in low for k in ("metal", "iron", "steel", "rim", "hinge", "bolt")):
        return "metal"
    if any(k in low for k in ("stone", "rock", "brick", "cobble")):
        return "stone"
    if any(k in low for k in ("wood", "plank", "log", "handle")):
        return "wood"
    return "body"


def _shelf_pack(rects: List[Tuple[int, int]], padding: int, max_size: int) -> Optional[List[Tuple[int, int]]]:
    """Empacotador shelf determinístico com padding entre ilhas."""
    order = sorted(range(len(rects)), key=lambda i: (-rects[i][1], -rects[i][0]))
    positions: List[Optional[Tuple[int, int]]] = [None] * len(rects)
    cx, cy, row_h = padding, padding, 0

    for idx in order:
        w, h = rects[idx]
        if w + 2 * padding > max_size or h + 2 * padding > max_size:
            return None
        if cx + w + padding > max_size:
            cx = padding
            cy += row_h + padding
            row_h = 0
        if cy + h + padding > max_size:
            return None
        positions[idx] = (cx, cy)
        cx += w + padding
        row_h = max(row_h, h)

    return [p for p in positions if p is not None]


def pack_box_uvs_pixel_snapped(
    objects: Sequence,
    texel_density: int = 32,
    padding_px: int = 2,
    min_atlas_size: int = 64,
    max_atlas_size: int = 1024,
) -> Tuple[int, List[FaceUVRecord]]:
    """
    Abre UVs por face para todos os objetos mesh da lista mantendo texel density fixa,
    alinhando cada ilha exatamente às bordas de pixel e retornando (atlas_size, FaceUVRecords).
    """
    bpy.context.view_layer.update()
    pending_faces = []
    rects: List[Tuple[int, int]] = []

    for obj in objects:
        if obj.type != "MESH":
            continue
        mesh = obj.data
        if not mesh.uv_layers:
            mesh.uv_layers.new(name="UVMap")
        uv_layer = mesh.uv_layers.active
        role = str(obj.get("mc_role", infer_role_from_name(obj.name)))

        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.faces.ensure_lookup_table()
        uv_lay = bm.loops.layers.uv.verify()
        mat_w = obj.matrix_world

        for face in bm.faces:
            if len(face.loops) < 3:
                continue
            verts_w = [mat_w @ l.vert.co for l in face.loops]
            normal_w = (mat_w.to_3x3() @ face.normal).normalized()

            # Base ortogonal local da face
            e_u = (verts_w[1] - verts_w[0])
            if e_u.length < 1e-6:
                continue
            u_axis = e_u.normalized()
            v_axis = normal_w.cross(u_axis).normalized()

            proj = [((v - verts_w[0]).dot(u_axis), (v - verts_w[0]).dot(v_axis)) for v in verts_w]
            min_u = min(p[0] for p in proj)
            max_u = max(p[0] for p in proj)
            min_v = min(p[1] for p in proj)
            max_v = max(p[1] for p in proj)

            span_u = max(1e-4, max_u - min_u)
            span_v = max(1e-4, max_v - min_v)
            pw = max(1, int(round(span_u * texel_density)))
            ph = max(1, int(round(span_v * texel_density)))

            rects.append((pw, ph))
            pending_faces.append(
                (obj, role, face.index, proj, (min_u, span_u, min_v, span_v), verts_w[0], u_axis, v_axis, normal_w)
            )
        bm.free()

    atlas_size = min_atlas_size
    positions = None
    while atlas_size <= max_atlas_size:
        positions = _shelf_pack(rects, padding_px, atlas_size)
        if positions is not None:
            break
        atlas_size *= 2
    if positions is None:
        raise RuntimeError("Atlas excedeu max_atlas_size; reduza texel_density ou aumente max_atlas_size.")

    records: List[FaceUVRecord] = []
    # Agrupa edições de UV por objeto
    by_obj: Dict[str, List[int]] = {}
    for idx, item in enumerate(pending_faces):
        by_obj.setdefault(item[0].name, []).append(idx)

    for obj in objects:
        if obj.type != "MESH" or obj.name not in by_obj:
            continue
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.faces.ensure_lookup_table()
        uv_lay = bm.loops.layers.uv.verify()

        for rec_idx in by_obj[obj.name]:
            _, role, face_idx, proj, bounds, v0, u_axis, v_axis, normal_w = pending_faces[rec_idx]
            min_u, span_u, min_v, span_v = bounds
            max_u = min_u + span_u
            max_v = min_v + span_v
            px_x, px_y = positions[rec_idx]
            pw, ph = rects[rec_idx]
            face = bm.faces[face_idx]

            # Inset mínimo de 0.02 px evita sangramento de amostra exatamente na borda
            eps = 0.02 / atlas_size
            u0 = px_x / atlas_size + eps
            u1 = (px_x + pw) / atlas_size - eps
            # No PNG: y=0 é topo; no UV do Blender: v=1 é topo
            v_top = 1.0 - (px_y / atlas_size) - eps
            v_bot = 1.0 - ((px_y + ph) / atlas_size) + eps

            for loop, (pu, pv) in zip(face.loops, proj):
                nu = (pu - min_u) / span_u
                nv = (pv - min_v) / span_v
                loop[uv_lay].uv = (u0 + nu * (u1 - u0), v_bot + nv * (v_top - v_bot))

            p00 = v0 + u_axis * min_u + v_axis * max_v  # topo-esquerda no PNG (px_y)
            p10 = v0 + u_axis * max_u + v_axis * max_v  # topo-direita no PNG
            p01 = v0 + u_axis * min_u + v_axis * min_v  # base-esquerda no PNG
            p11 = v0 + u_axis * max_u + v_axis * min_v
            records.append(
                FaceUVRecord(
                    obj_name=obj.name,
                    role=role,
                    rect_px=(px_x, px_y, pw, ph),
                    p00=tuple(p00),
                    p10=tuple(p10),
                    p01=tuple(p01),
                    p11=tuple(p11),
                    normal=tuple(normal_w),
                )
            )

        bm.to_mesh(obj.data)
        bm.free()

    return atlas_size, records


def dilate_uv_gutters(pixels: bytearray, size: int, iterations: int = 2) -> None:
    """Estende pixels opacos para os gutters transparentes vizinhos (anti-bleed de mipmap)."""
    for _ in range(iterations):
        src = bytes(pixels)
        for y in range(size):
            for x in range(size):
                idx = (y * size + x) * 4
                if src[idx + 3] > 0:
                    continue
                r_sum = g_sum = b_sum = count = 0
                for dy in (-1, 0, 1):
                    ny = y + dy
                    if ny < 0 or ny >= size:
                        continue
                    for dx in (-1, 0, 1):
                        nx = x + dx
                        if nx < 0 or nx >= size:
                            continue
                        nidx = (ny * size + nx) * 4
                        if src[nidx + 3] > 0:
                            r_sum += src[nidx]
                            g_sum += src[nidx + 1]
                            b_sum += src[nidx + 2]
                            count += 1
                if count > 0:
                    pixels[idx] = r_sum // count
                    pixels[idx + 1] = g_sum // count
                    pixels[idx + 2] = b_sum // count
                    pixels[idx + 3] = 255


def paint_atlas_from_visual_direction(
    records: Sequence[FaceUVRecord],
    atlas_size: int,
    palette: Dict[str, str],
    output_png: str,
    pattern_style: str = "camo_stripes",
    pattern_scale: float = 3.6,
    ao_strength: float = 0.20,
    edge_highlight: float = 0.10,
    grain_amount: float = 0.05,
    gutter_dilation_px: int = 2,
) -> str:
    """
    Pinta o atlas PNG projetando padrão contínuo em 3D sobre cada texel do modelo,
    aplicando countershading, hue-shifted shadows/highlights, AO de cavidade e bevel pintado.
    """
    c_base = hex_to_rgb(palette.get("base", "#6E6548"))
    c_pat = hex_to_rgb(palette.get("pattern", "#3C3626"))
    c_belly = hex_to_rgb(palette.get("belly", "#C7B28B"))
    c_crev = hex_to_rgb(palette.get("crevice", "#241F1B"))
    c_acc = hex_to_rgb(palette.get("accent", "#B84A27"))
    c_eye = hex_to_rgb(palette.get("eye", "#E09A2B"))

    # Extensão vertical do modelo inteiro para normalizar countershading
    all_z = [pt[2] for r in records for pt in (r.p00, r.p10, r.p01, r.p11)]
    min_z = min(all_z) if all_z else 0.0
    max_z = max(all_z) if all_z else 1.0
    span_z = max(0.05, max_z - min_z)

    buf = bytearray(atlas_size * atlas_size * 4)  # alpha=0 para dilatação posterior

    for rec in records:
        rx, ry, rw, rh = rec.rect_px
        nx, ny, nz = rec.normal

        for ly in range(rh):
            ty = (ly + 0.5) / rh
            for lx in range(rw):
                tx = (lx + 0.5) / rw

                # Interpola posição 3D exata desse texel no modelo
                wx = (1 - tx) * (1 - ty) * rec.p00[0] + tx * (1 - ty) * rec.p10[0] + (1 - tx) * ty * rec.p01[0] + tx * ty * rec.p11[0]
                wy = (1 - tx) * (1 - ty) * rec.p00[1] + tx * (1 - ty) * rec.p10[1] + (1 - tx) * ty * rec.p01[1] + tx * ty * rec.p11[1]
                wz = (1 - tx) * (1 - ty) * rec.p00[2] + tx * (1 - ty) * rec.p10[2] + (1 - tx) * ty * rec.p01[2] + tx * ty * rec.p11[2]

                z_norm = (wz - min_z) / span_z

                if rec.role == "eye":
                    rgb = c_eye if (0.25 <= tx <= 0.75 and 0.25 <= ty <= 0.75) else c_crev
                    shade = 0.08 if (lx == 0 and ly == 0) else 0.0
                    col = hue_shift_shade(rgb, shade)
                elif rec.role == "claw":
                    tip_t = ty
                    col = lerp_rgb(c_crev, c_belly, 0.35 * (1.0 - tip_t))
                elif rec.role == "accent":
                    grad = 1.0 - ty
                    col = lerp_rgb(c_pat, c_acc, min(1.0, 0.35 + 0.65 * grad))
                elif rec.role == "feather":
                    barb = 0.06 if ((lx + ly) % 2 == 0) else -0.04
                    tip_blend = max(0.0, (ty - 0.65) / 0.35)
                    base_f = lerp_rgb(c_pat, c_belly, tip_blend * 0.7)
                    col = hue_shift_shade(base_f, barb)
                elif rec.role == "belly":
                    col = c_belly
                elif rec.role in ("metal", "stone", "wood"):
                    n1 = value_noise_3d(wx * pattern_scale * 2.5, wy * pattern_scale * 2.5, wz * pattern_scale * 2.5)
                    col = hue_shift_shade(c_base, (n1 - 0.5) * 0.14)
                else:
                    # Corpo orgânico: Countershading + Camuflagem contínua em espaço 3D
                    belly_factor = max(0.0, min(1.0, (-nz * 0.65) + (0.45 - z_norm) * 1.1))
                    n_macro = value_noise_3d(wx * pattern_scale, wy * pattern_scale * 0.6, wz * pattern_scale)
                    if pattern_style == "camo_stripes":
                        wave = math.sin(wy * pattern_scale * 4.2 + (n_macro - 0.5) * 3.2)
                        pat_mask = 1.0 if wave > 0.22 else 0.0
                    elif pattern_style == "spots":
                        pat_mask = 1.0 if n_macro > 0.60 else 0.0
                    else:
                        pat_mask = 0.45 if n_macro > 0.55 else 0.0

                    dorsal_col = lerp_rgb(c_base, c_pat, pat_mask * (1.0 - belly_factor * 0.85))
                    col = lerp_rgb(dorsal_col, c_belly, belly_factor * 0.88)

                # Micro-grão sutil
                n_micro = _hash3(int(wx * 64), int(wy * 64), int(wz * 64), seed=42)
                delta = (n_micro - 0.5) * 2.0 * grain_amount

                # AO embutido nas faces voltadas para baixo + base da ilha
                if nz < -0.25:
                    delta -= ao_strength * min(1.0, abs(nz))
                elif nz > 0.45 and rec.role not in ("eye", "claw"):
                    delta += edge_highlight * 0.65

                # Bevel pintado na borda superior da ilha (1 px)
                if ly == 0 and nz > -0.3 and rh >= 3:
                    delta += edge_highlight
                elif ly == rh - 1 and nz < 0.5 and rh >= 3:
                    delta -= ao_strength * 0.55

                final_rgb = hue_shift_shade(col, delta)
                px_x = rx + lx
                px_y = ry + ly
                if 0 <= px_x < atlas_size and 0 <= px_y < atlas_size:
                    idx = (px_y * atlas_size + px_x) * 4
                    buf[idx] = final_rgb[0]
                    buf[idx + 1] = final_rgb[1]
                    buf[idx + 2] = final_rgb[2]
                    buf[idx + 3] = 255

    if gutter_dilation_px > 0:
        dilate_uv_gutters(buf, atlas_size, iterations=gutter_dilation_px)

    # Preenche eventuais pixels restantes do fundo com a cor crevice opaca (seguro para modelos sem alpha)
    for p in range(0, len(buf), 4):
        if buf[p + 3] == 0:
            buf[p] = c_crev[0]
            buf[p + 1] = c_crev[1]
            buf[p + 2] = c_crev[2]
            buf[p + 3] = 255

    write_png_rgba(output_png, atlas_size, atlas_size, buf)
    return output_png


def apply_pixel_material(
    objects: Sequence,
    image_path: str,
    material_name: str = "mc_atlas_mat",
    roughness: float = 0.82,
    specular: float = 0.30,
    alpha_clip: bool = False,
):
    """
    Cria ou atualiza um material Principled BSDF configurado para pixel-art nítida (Closest)
    e aplica a todos os objetos mesh fornecidos.
    """
    mat = bpy.data.materials.get(material_name)
    if mat is None:
        mat = bpy.data.materials.new(name=material_name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (320, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    if "Roughness" in bsdf.inputs:
        bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.location = (-320, 0)
    tex.interpolation = "Closest"
    tex.image = bpy.data.images.load(os.path.abspath(image_path), check_existing=True)
    tex.image.reload()

    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if alpha_clip:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        if hasattr(mat, "blend_method"):
            mat.blend_method = "CLIP"
        if hasattr(mat, "alpha_threshold"):
            mat.alpha_threshold = 0.5
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    for obj in objects:
        if obj.type != "MESH":
            continue
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    return mat
