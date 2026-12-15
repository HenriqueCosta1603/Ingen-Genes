"""2.0.15 - Runs INSIDE Blender (background):
    blender -b --factory-startup --python blender_model.py -- <species...>

Assembles each species in Blender from the pipeline (species.py + detail_2_0_15 + sculpt_2_0_15) with its
real bone hierarchy: one Empty per GeckoLib bone (same names, pivots and rest rotations), the bone's cubes as
one mesh parented to it, textured with textures/entity/<sp>/male_forest.png (nearest filter).
Saves models_src/blender/<species>.blend (open it in Blender to inspect or pose the model: rotating an Empty
moves its whole chain exactly like the game does) and renders docs/showcase/<species>.png in the style of the
reference sheet. 1 Blender unit = 1 block = 1 m (render scale and length stretch applied)."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import numpy as np            # noqa: E402  (bundled with Blender)
import species as S           # noqa: E402
import detail_2_0_15 as D     # noqa: E402
from model_dsl import Model   # noqa: E402

D.ACTIVE = set(D.PASSES)
D.SCULPT = set(getattr(D, "SCULPT", set())) | set(D.PASSES)
ASSETS = ROOT / "common" / "src" / "main" / "resources" / "assets" / "ingen_genes"
REAL_LENGTH, MAX_STRETCH = S.REAL_LENGTH, S.MAX_STRETCH

FACE_CORNERS = {
    "front": ((0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0)),
    "back": ((1, 0, 1), (0, 0, 1), (1, 1, 1), (0, 1, 1)),
    "east": ((1, 0, 0), (1, 0, 1), (1, 1, 0), (1, 1, 1)),
    "west": ((0, 0, 1), (0, 0, 0), (0, 1, 1), (0, 1, 0)),
    "top": ((0, 0, 1), (1, 0, 1), (0, 0, 0), (1, 0, 0)),
    "bottom": ((0, 1, 1), (1, 1, 1), (0, 1, 0), (1, 1, 0)),
}


def face_rects(w, h, d):
    return {"top": (d, 0, w, d), "bottom": (d + w, 0, w, d), "west": (0, d, d, h),
            "front": (d, d, w, h), "east": (d + w, d, d, h), "back": (2 * d + w, d, w, h)}


def stretch(m):
    real = REAL_LENGTH.get(m.id)
    if not real:
        return 1.0
    z0, z1 = m.bbox["z"]
    length = (z1 - z0) * m.scale / 16.0
    return max(1.0 / MAX_STRETCH, min(MAX_STRETCH, real / length))


def to_blender(p, k_xy, k_z):
    """model space (x, y-down, z-back, px) -> Blender (X=x, Y=z_back, Z=up), blocks."""
    return Vector((p[0] / 16 * k_xy, p[2] / 16 * k_xy * k_z, -p[1] / 16 * k_xy))


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights, bpy.data.cameras):
        for x in list(coll):
            coll.remove(x)


def tex_material(sp):
    png = ASSETS / "textures" / "entity" / sp / "male_forest.png"
    mat = bpy.data.materials.new(f"{sp}_male_forest")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.85
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.2
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(png))
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    if hasattr(mat, "surface_render_method"):        # 2.0.17: HD texture cut-outs (teeth, claws, wing edges)
        mat.surface_render_method = "DITHERED"
    elif hasattr(mat, "blend_method"):
        mat.blend_method = "CLIP"
    return mat


def build(sp):
    fn = {f.__name__: f for f in S.ALL}[sp]
    m = fn().finalize()
    k_xy, k_z = m.scale, stretch(m)
    W, H = m.tex_w, m.tex_h
    mat = tex_material(sp)
    coll = bpy.data.collections.new(sp)
    bpy.context.scene.collection.children.link(coll)
    empties = {}
    root = bpy.data.objects.new("root", None)
    root.empty_display_type = "ARROWS"
    root.empty_display_size = 0.2
    coll.objects.link(root)
    ncubes = 0
    for n in m.order:
        R, t = m.world(n)
        Rb = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))       # model (x, y-down, z-back) -> Blender axes
        Rm = Matrix([list(r) for r in R])
        rot = Rb @ Rm @ Rb.inverted()
        loc = to_blender(t, k_xy, k_z)
        e = bpy.data.objects.new(n, None)
        e.empty_display_type = "PLAIN_AXES"
        e.empty_display_size = 0.05
        coll.objects.link(e)
        e.matrix_world = Matrix.Translation(loc) @ rot.to_4x4()
        # GeckoLib cubes of the bone, in world space, then parented keeping the transform
        verts, faces, uvs = [], [], []
        for c in m.parts[n].cubes:
            pts = m.cube_corners(n, c)
            rects = face_rects(c.w, c.h, c.d)
            for face, cs in FACE_CORNERS.items():
                src, flip = face, False
                if c.mirror:
                    flip = True
                    src = {"east": "west", "west": "east"}.get(face, face)
                ru, rv, rw, rh = rects[src]
                if rw == 0 or rh == 0:
                    continue
                u0, u1 = (c.uv[0] + ru) / W, (c.uv[0] + ru + rw) / W
                v0, v1 = 1 - (c.uv[1] + rv) / H, 1 - (c.uv[1] + rv + rh) / H
                if flip:
                    u0, u1 = u1, u0
                base = len(verts)
                for k in cs:
                    verts.append(to_blender(pts[k], k_xy, k_z))
                faces.append((base, base + 2, base + 3, base + 1))          # TL BL BR TR
                uvs.append(((u0, v0), (u0, v1), (u1, v1), (u1, v0)))
            ncubes += 1
        if verts:
            me = bpy.data.meshes.new(n + "_cubes")
            me.from_pydata([tuple(v) for v in verts], [], faces)
            uvl = me.uv_layers.new(name="UV")
            for poly, fuv in zip(me.polygons, uvs):
                for li, uv in zip(poly.loop_indices, fuv):
                    uvl.data[li].uv = uv
            me.materials.append(mat)
            ob = bpy.data.objects.new(n + "_cubes", me)
            coll.objects.link(ob)
            ob.parent = e
            ob.matrix_parent_inverse = e.matrix_world.inverted()
        empties[n] = e
    for n in m.order:
        e = empties[n]
        par = empties.get(m.parts[n].parent, root)
        mw = e.matrix_world.copy()
        e.parent = par
        e.matrix_parent_inverse = par.matrix_world.inverted()
        e.matrix_world = mw
    return m, ncubes


def showcase(sp, out_png):
    sc = bpy.context.scene
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError:
        sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x, sc.render.resolution_y = 960, 640
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.get("w") or bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.035, 0.035, 0.04, 1)
    bg.inputs[1].default_value = 0.6
    bpy.context.view_layer.update()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in sc.objects:
        if o.type == "MESH":
            for v in o.data.vertices:
                w = o.matrix_world @ v.co
                mn = Vector(map(min, mn, w))
                mx = Vector(map(max, mx, w))
    size = mx - mn
    L = max(size.x, size.y)

    def slab(name, rgb, scale, z):
        bpy.ops.mesh.primitive_cube_add(size=1, location=((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, z))
        o = bpy.context.object
        o.name = name
        o.scale = scale
        mt = bpy.data.materials.new(name)
        mt.use_nodes = True
        mt.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*rgb, 1)
        mt.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.95
        o.data.materials.append(mt)
    slab("base_dirt", (0.13, 0.1, 0.08), (size.x + L * 0.25, size.y + L * 0.15, L * 0.06), -L * 0.03)
    slab("base_grass", (0.12, 0.2, 0.07), (size.x + L * 0.22, size.y + L * 0.12, L * 0.006), -L * 0.002)
    for name, loc, energy, col in (("key", (-1.2, -1.0, 1.4), 4.0, (1.0, 0.92, 0.8)),
                                   ("rim", (1.0, 1.4, 0.9), 2.5, (0.7, 0.8, 1.0)),
                                   ("fill", (1.4, -1.2, 0.4), 0.8, (1.0, 1.0, 1.0))):
        ld = bpy.data.lights.new(name, "SUN")
        ld.energy, ld.color, ld.angle = energy, col, math.radians(8)
        lo = bpy.data.objects.new(name, ld)
        sc.collection.objects.link(lo)
        lo.rotation_euler = (-Vector(loc).normalized()).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("cam")
    cd.lens = 70
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    d = Vector((-1.0, -0.55, 0.32)).normalized()
    dist = size.length * 2.15
    cam.location = (mn + mx) / 2 + d * dist
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cd.clip_end = dist * 4
    sc.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)


argv = sys.argv[sys.argv.index("--") + 1:]
(ROOT / "models_src" / "blender").mkdir(parents=True, exist_ok=True)
(ROOT / "docs" / "showcase").mkdir(parents=True, exist_ok=True)
for sp in argv:
    clear()
    m, n = build(sp)
    showcase(sp, ROOT / "docs" / "showcase" / f"{sp}.png")
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "models_src" / "blender" / f"{sp}.blend"))
    print("BLEND_OK", sp, len(m.order), "bones", n, "cubes")
