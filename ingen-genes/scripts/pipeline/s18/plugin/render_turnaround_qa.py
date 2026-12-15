"""
Gera folha de inspeção visual (Hero 3/4 + Lateral, Frontal, Traseira, Topo)
no Blender com iluminação de estúdio neutra para comparar com a direção visual.
Compatível com Blender 3.6, 4.x e 5.x (sem dependências externas).
"""

from __future__ import annotations

import math
import os
import struct
import zlib
from typing import Iterable, Optional, Sequence, Tuple

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None  # type: ignore


def _write_png_rgba(filepath: str, width: int, height: int, pixels: bytearray) -> None:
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
        raw_rows.append(0)
        start = y * stride
        raw_rows.extend(pixels[start : start + stride])

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows), level=6)
    png_bytes = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    with open(filepath, "wb") as f:
        f.write(png_bytes)


def _select_render_engine(scene) -> str:
    available = {item.identifier for item in scene.bl_rna.properties["render"].fixed_type.properties["engine"].enum_items}
    for candidate in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES", "BLENDER_WORKBENCH"):
        if candidate in available:
            scene.render.engine = candidate
            return candidate
    return scene.render.engine


def _compute_bounds(objects: Sequence) -> Tuple[Vector, Vector]:
    mn = Vector((float("inf"), float("inf"), float("inf")))
    mx = Vector((float("-inf"), float("-inf"), float("-inf")))
    for obj in objects:
        if obj.type != "MESH":
            continue
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            mn.x, mn.y, mn.z = min(mn.x, wc.x), min(mn.y, wc.y), min(mn.z, wc.z)
            mx.x, mx.y, mx.z = max(mx.x, wc.x), max(mx.y, wc.y), max(mx.z, wc.z)
    if mn.x == float("inf"):
        return Vector((-0.5, -0.5, 0.0)), Vector((0.5, 0.5, 1.0))
    return mn, mx


def setup_studio_lighting(center: Vector, radius: float) -> list:
    """Cria iluminação 3 pontos + fundo escuro neutro (#1A1B1E)."""
    scene = bpy.context.scene
    if scene.world is None:
        scene.world = bpy.data.worlds.new("QA_World")
    scene.world.use_nodes = True
    nt = scene.world.node_tree
    bg = nt.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.022, 0.024, 0.028, 1.0)
        bg.inputs[1].default_value = 0.7

    lights = []
    specs = [
        ("qa_key_light", "AREA", (center.x + radius * 2.2, center.y - radius * 2.0, center.z + radius * 2.2), 160.0 * radius, (1.0, 0.96, 0.90), radius * 1.4),
        ("qa_fill_light", "AREA", (center.x - radius * 2.4, center.y - radius * 1.6, center.z + radius * 1.1), 55.0 * radius, (0.78, 0.88, 1.0), radius * 2.0),
        ("qa_rim_light", "AREA", (center.x - radius * 0.8, center.y + radius * 2.5, center.z + radius * 2.0), 190.0 * radius, (0.95, 0.98, 1.0), radius * 1.2),
    ]
    for name, ltype, loc, energy, color, size in specs:
        ldata = bpy.data.lights.new(name, type=ltype)
        ldata.energy = energy
        ldata.color = color
        if hasattr(ldata, "size"):
            ldata.size = size
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = loc
        direction = center - Vector(loc)
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(lobj)
        lights.append(lobj)
    return lights


def _render_view(cam_obj, target: Vector, cam_pos: Vector, ortho_scale: Optional[float], out_path: str, res: int):
    scene = bpy.context.scene
    cam_obj.location = cam_pos
    direction = target - cam_pos
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = 50.0
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)


def _blit_blender_image(src_path: str, dst_buf: bytearray, dst_w: int, dst_h: int, ox: int, oy: int, box_w: int, box_h: int):
    img = bpy.data.images.load(os.path.abspath(src_path), check_existing=False)
    sw, sh = img.size[0], img.size[1]
    pix = list(img.pixels[:])
    bpy.data.images.remove(img)

    for y in range(box_h):
        sy = int((1.0 - (y + 0.5) / box_h) * (sh - 1))  # Blender pixels são base->topo
        for x in range(box_w):
            sx = int(((x + 0.5) / box_w) * (sw - 1))
            sidx = (sy * sw + sx) * 4
            didx = ((oy + y) * dst_w + (ox + x)) * 4
            dst_buf[didx] = max(0, min(255, int(pix[sidx] * 255)))
            dst_buf[didx + 1] = max(0, min(255, int(pix[sidx + 1] * 255)))
            dst_buf[didx + 2] = max(0, min(255, int(pix[sidx + 2] * 255)))
            dst_buf[didx + 3] = 255


def render_turnaround_sheet(
    objects: Optional[Iterable] = None,
    output_dir: str = "./qa_renders",
    sheet_filename: str = "qa_turnaround.png",
    view_res: int = 512,
) -> str:
    """
    Renderiza Hero 3/4 + Side + Front + Back + Top e compõe uma prancha única para inspeção visual.
    """
    scene = bpy.context.scene
    _select_render_engine(scene)
    os.makedirs(output_dir, exist_ok=True)

    if objects is None:
        objects = [o for o in scene.objects if o.type == "MESH" and not o.name.startswith("ref_")]
    else:
        objects = list(objects)

    mn, mx = _compute_bounds(objects)
    center = (mn + mx) * 0.5
    ext = mx - mn
    max_span = max(ext.x, ext.y, ext.z, 0.5)
    radius = max_span * 0.75

    lights = setup_studio_lighting(center, radius)
    cam_data = bpy.data.cameras.new("qa_cam")
    cam_obj = bpy.data.objects.new("qa_cam", cam_data)
    scene.collection.objects.link(cam_obj)
    prev_cam = scene.camera
    scene.camera = cam_obj

    dist = max_span * 2.4
    ortho_s = max_span * 1.25
    views = {
        "hero": (center + Vector((dist * 0.85, -dist * 0.85, dist * 0.45)), None),
        "side": (center + Vector((dist, 0.0, 0.0)), ortho_s),
        "front": (center + Vector((0.0, -dist, 0.0)), ortho_s),
        "back": (center + Vector((0.0, dist, 0.0)), ortho_s),
        "top": (center + Vector((0.0, -0.001, dist)), ortho_s),
    }

    paths = {}
    for vname, (pos, oscale) in views.items():
        p = os.path.join(output_dir, f"qa_{vname}.png")
        _render_view(cam_obj, center, pos, oscale, p, view_res)
        paths[vname] = p

    # Compõe prancha 1280x960: Hero grande no topo + 4 vistas ortográficas na base
    sheet_w, sheet_h = 1280, 960
    buf = bytearray(sheet_w * sheet_h * 4)
    for i in range(0, len(buf), 4):
        buf[i], buf[i + 1], buf[i + 2], buf[i + 3] = 26, 27, 30, 255

    _blit_blender_image(paths["hero"], buf, sheet_w, sheet_h, 340, 20, 600, 600)
    ortho_w = 300
    for idx, k in enumerate(("side", "front", "back", "top")):
        _blit_blender_image(paths[k], buf, sheet_w, sheet_h, 20 + idx * 313, 640, ortho_w, ortho_w)

    sheet_path = os.path.join(output_dir, sheet_filename)
    _write_png_rgba(sheet_path, sheet_w, sheet_h, buf)

    # Limpeza temporária de câmera e luzes de QA
    scene.camera = prev_cam
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    for lobj in lights:
        ld = lobj.data
        bpy.data.objects.remove(lobj, do_unlink=True)
        bpy.data.lights.remove(ld)

    return sheet_path
