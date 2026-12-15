"""InGen Genes 2.0.18 (TEST, the mod is not touched) - the continuous-MESH T. rex (mesh18 + paint_mesh18) assembled,
inspected and saved in Blender with the minecraft-blender-3d plugin skills:
bone Empties at the joints, one mesh per bone (flat-shaded low poly, scale 1, front -Y, ground Z = 0), pixel-art
skin atlas with Closest filtering, Steve 1.8 m reference, studio turnaround sheet, Minecraft-like light, joint test.

  "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b --factory-startup -P scripts\\pipeline\\s18\\blender_mesh18.py
  options after "--":  --no-render   --engine CYCLES   --quick
"""
import json
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
for p in (HERE / "plugin", HERE.parent, HERE):
    sys.path.insert(0, str(p))
import numpy as np                       # noqa: E402
import blender_trex18 as BT              # noqa: E402  (lookdev helpers shared with the voxel test)
import mesh18 as MS                      # noqa: E402
import paint_mesh18 as PM                # noqa: E402
import trex18 as T                       # noqa: E402
import mc_model_utils as MU              # noqa: E402
import mc_texture_painter as MT          # noqa: E402

NAME = "tyrannosaurus_mesh18"
OUT = BT.ROOT / "models_src" / "blender_s18"
QA = BT.ROOT / "docs" / "audit" / "s18" / "mesh"


def log(*a):
    print("[mesh18]", *a, flush=True)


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
    mat = MT.apply_pixel_material(meshes, str(png), material_name="trex_mesh18_skin", roughness=0.82, specular=0.30)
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
    g = T.build_grid()
    M = MS.build()
    spec = dict(eye=T.EYE, mouth=(T.PAL, T.JAW, 21.5))
    img = PM.paint(M, g, spec)
    log(f"mesh + paint {time.time() - t0:.1f}s", MS.stats(M))
    png = OUT / f"{NAME}.png"
    empties, meshes = build_scene(M, img, png)
    rep = dict(name=NAME, stats=MS.stats(M), texel_density_px_per_block=16 * MS.TPX, validation=validate(meshes))
    log("validation", rep["validation"])
    if "--no-render" not in BT.ARGS:
        BT.QA = QA
        rep["renders"] = BT.lookdev(empties, meshes)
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
