"""InGen Genes 2.0.19 (TEST, the mod is not touched) - the continuous-MESH T. rex rebuilt from the NEW reference
(catalog19: mesh19 + paint_mesh19), assembled,
inspected and saved in Blender with the minecraft-blender-3d plugin skills:
bone Empties at the joints, one mesh per bone (flat-shaded low poly, scale 1, front -Y, ground Z = 0), pixel-art
skin atlas with Closest filtering, Steve 1.8 m reference, studio turnaround sheet, Minecraft-like light, joint test.

  "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b --factory-startup -P scripts\\pipeline\\s19\\blender_mesh19.py
  options after "--":  --no-render   --engine CYCLES   --quick
"""
import json
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
S18 = HERE.parent / "s18"
for p in (S18 / "plugin", S18, HERE):
    sys.path.insert(0, str(p))
import numpy as np                       # noqa: E402
import blender_trex18 as BT              # noqa: E402  (lookdev helpers shared with the voxel test)
import mesh19 as MS                      # noqa: E402
import paint_mesh19 as PM                # noqa: E402
import trex19 as T                       # noqa: E402
import mc_model_utils as MU              # noqa: E402
import mc_texture_painter as MT          # noqa: E402

NAME = "tyrannosaurus_mesh19"
OUT = BT.ROOT / "models_src" / "blender_s19"
QA = BT.ROOT / "docs" / "audit" / "s19" / "mesh"


def log(*a):
    print("[mesh19]", *a, flush=True)


def to_bl(p):
    return Vector((MU.px(p[0]), MU.px(-p[2]), MU.px(p[1])))


def build_scene(M, img, png):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    col = MU.ensure_collection("asset_tyrannosaurus")
    W, H = M.atlas
    root = MU.create_empty_bone("root", (0, 0, 0), collection=col)
    empties, piv = {}, {}
    for name, parent, (x, Z, Y) in T.all_bones():
        piv[name] = to_bl((x, Y, Z))
        empties[name] = MU.create_empty_bone(name, piv[name], parent=empties.get(parent, root), collection=col)
    meshes = []
    for bone, pr in M.parts.items():
        pv = piv[bone]
        verts = [tuple(to_bl(p) - pv) for p in pr["v"]]
        faces = [list(f[0]) for f in pr["f"]]
        me = bpy.data.meshes.new(f"{bone}_mesh")
        me.from_pydata(verts, [], faces)
        uvl = me.uv_layers.new(name="UVMap")
        flat = []
        for poly, uv in zip(me.polygons, M.uv[bone]):
            flat += [c for u, v in uv for c in (u / W, 1.0 - v / H)]
        uvl.data.foreach_set("uv", flat)
        me.update()
        ob = bpy.data.objects.new(f"{bone}_mesh", me)
        ob.parent = empties[bone]
        ob["mc_bone"] = bone
        col.objects.link(ob)
        meshes.append(ob)
    MT.write_png_rgba(str(png), W, H, bytearray(np.ascontiguousarray(img).tobytes()))
    mat = MT.apply_pixel_material(meshes, str(png), material_name="trex_mesh19_skin", roughness=0.82, specular=0.30)
    mat.node_tree.nodes["Image Texture"].image.pack()
    MU.add_steve_scale_reference(location=(0.0, -4.1, 0.0))
    for part, rgb in (("legs", (0.16, 0.16, 0.42)), ("torso", (0.0, 0.42, 0.45)), ("head", (0.62, 0.42, 0.30))):
        sm = bpy.data.materials.new(f"ref_steve_{part}")
        sm.use_nodes = True
        sm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgb + (1.0,)
        bpy.data.objects[f"ref_steve_{part}"].data.materials.append(sm)
    bpy.context.view_layer.update()
    return empties, meshes


def set_viewports(meshes):
    """the saved .blend opens framed on the animal, in Material Preview (texture visible, Closest pixels)"""
    mn = Vector((min((o.matrix_world @ Vector(c)).x for o in meshes for c in o.bound_box),
                 min((o.matrix_world @ Vector(c)).y for o in meshes for c in o.bound_box),
                 min((o.matrix_world @ Vector(c)).z for o in meshes for c in o.bound_box)))
    mx = Vector((max((o.matrix_world @ Vector(c)).x for o in meshes for c in o.bound_box),
                 max((o.matrix_world @ Vector(c)).y for o in meshes for c in o.bound_box),
                 max((o.matrix_world @ Vector(c)).z for o in meshes for c in o.bound_box)))
    c = (mn + mx) / 2
    pos = c + Vector((-8.5, -8.0, 3.6))
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type != "VIEW_3D":
                continue
            sp = area.spaces.active
            sp.shading.type = "MATERIAL"
            sp.clip_end = 500
            r3 = sp.region_3d
            r3.view_perspective = "PERSP"
            r3.view_location = c
            r3.view_distance = (pos - c).length
            r3.view_rotation = (c - pos).to_track_quat("-Z", "Y")


def catalog_view(meshes):
    """the catalog's look: dark studio background, warm key, cool rim, 3/4 front view with the head on the right"""
    import math
    scene = bpy.context.scene
    bg = scene.world.node_tree.nodes.get("Background")
    old = tuple(bg.inputs[0].default_value), bg.inputs[1].default_value
    bg.inputs[0].default_value = (0.022, 0.022, 0.026, 1.0)
    bg.inputs[1].default_value = 1.0
    hidden = [o for o in bpy.data.objects if o.name.startswith(("ref_ground", "ref_steve"))]
    for o in hidden:
        o.hide_render = True
    col = MU.ensure_collection("qa_lookdev")
    lights = []
    for name, kind, energy, rot, colr in (("cat_key", "SUN", 3.2, (50, -10, -60), (1.0, 0.93, 0.84)),
                                          ("cat_rim", "SUN", 2.2, (-60, 0, 150), (0.80, 0.86, 1.0)),
                                          ("cat_fill", "SUN", 0.7, (70, 0, 60), (0.85, 0.88, 1.0))):
        d = bpy.data.lights.new(name, kind)
        d.energy, d.color = energy, colr
        o = bpy.data.objects.new(name, d)
        o.rotation_euler = tuple(math.radians(a) for a in rot)
        col.objects.link(o)
        lights.append(o)
    sun = bpy.data.objects.get("mc_sun")
    if sun:
        sun.hide_render = True
    mn, mx = BT.RQ._compute_bounds(meshes)
    c = (mn + mx) * 0.5 + Vector((0, -0.5, -0.25))
    cam = scene.camera
    out = BT.render(scene, cam, QA / "catalog_view.png", (1600, 1000), c + Vector((-10.5, -7.0, 2.4)), c, lens=50)
    for o in lights:
        o.hide_render = True
    for o in hidden:
        o.hide_render = False
    if sun:
        sun.hide_render = False
    bg.inputs[0].default_value, bg.inputs[1].default_value = old
    return out


def validate(meshes):
    rep = dict(objects=len(meshes), faces=0, tris=0, verts=0, degenerate=0, non_unit_scale=0, min_z=1e9, max_z=-1e9,
               non_manifold_edges=0)
    for ob in meshes:
        me = ob.data
        rep["faces"] += len(me.polygons)
        rep["tris"] += sum(len(p.vertices) - 2 for p in me.polygons)
        rep["verts"] += len(me.vertices)
        rep["degenerate"] += sum(1 for p in me.polygons if p.area < 1e-9)
        rep["non_unit_scale"] += int(any(abs(s - 1) > 1e-6 for s in ob.matrix_world.to_scale()))
        zs = [(ob.matrix_world @ v.co).z for v in me.vertices]
        rep["min_z"], rep["max_z"] = min(rep["min_z"], min(zs)), max(rep["max_z"], max(zs))
        cnt = {}
        for p in me.polygons:
            for e in p.edge_keys:
                cnt[e] = cnt.get(e, 0) + 1
        rep["non_manifold_edges"] += sum(1 for v in cnt.values() if v != 2)
    rep["min_z"], rep["max_z"] = round(rep["min_z"], 5), round(rep["max_z"], 5)
    return rep


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    M = MS.build()
    img = PM.paint(M)
    log(f"mesh + paint {time.time() - t0:.1f}s", MS.stats(M))
    png = OUT / f"{NAME}.png"
    empties, meshes = build_scene(M, img, png)
    rep = dict(name=NAME, stats=MS.stats(M), texel_density_px_per_block=16 * MS.TPX, validation=validate(meshes))
    log("validation", rep["validation"])
    if "--preview" in BT.ARGS:                     # quick look while iterating: 3 views only
        BT.QA = QA
        scene = bpy.context.scene
        BT.setup_engine(scene)
        qa_col = MU.ensure_collection("qa_lookdev")
        BT.mc_light(scene, qa_col)
        cam = bpy.data.objects.new("qa_cam_mc", bpy.data.cameras.new("qa_cam_mc"))
        qa_col.objects.link(cam)
        scene.camera = cam
        head = empties["head"].matrix_world.translation + Vector((0, -0.75, 0.1))
        BT.render(scene, cam, QA / "pv_head.png", (1400, 1000), head + Vector((-3.3, -2.9, 0.8)), head, lens=50)
        mn, mx = BT.RQ._compute_bounds(meshes)
        c = (mn + mx) * 0.5
        BT.render(scene, cam, QA / "pv_side.png", (1800, 900), c + Vector((-30, 0, 0)), c, ortho=(mx.y - mn.y) * 1.1)
        catalog_view(meshes)
        return
    if "--no-render" not in BT.ARGS:
        BT.QA = QA
        rep["renders"] = BT.lookdev(empties, meshes)
        rep["renders"]["catalog_view"] = catalog_view(meshes)
    set_viewports(meshes)
    blend = OUT / f"{NAME}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
    rep["blend"] = str(blend)
    rep["seconds"] = round(time.time() - t0, 1)
    (QA / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    log("done", json.dumps(rep))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        sys.stdout.flush()
        sys.exit(1)
