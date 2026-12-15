"""InGen Genes 2.0.18 (TEST, the mod is not touched) - the 1-pixel voxel T. rex built, textured, inspected and exported
inside Blender with the minecraft-blender-3d plugin skills:

  blender-mc-modeling     bone Empties at the joints (create_empty_bone), cubes as meshes in metres (1 m = 1 block =
                          16 px), scale 1, front -Y, up +Z, ground Z = 0, Steve 1.8 m reference (add_steve_scale_reference)
  blender-mc-texturing    32 px / block atlas (power of two, 2 px padding + dilation), hue-shifted ramp, voxel AO,
                          top-edge highlight, 2x2 grain (paint18.bake), Closest material (apply_pixel_material)
  blender-mc-lookdev      studio turnaround sheet (render_turnaround_sheet), Minecraft-like light, joint test
                          (head +-25, jaw +30, thigh +-35, tail_1 +-20)
  blender-mc-mod-export   GeckoLib .geo.json 1.12.0 with per-face UV read back from this scene, .animation.json,
                          plus a Blockbench .bbmodel and the .blend

Run (Windows):
  "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b -P scripts\\pipeline\\s18\\blender_trex18.py
  options after "--":  --no-render   --engine CYCLES
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
for p in (HERE / "plugin", HERE.parent, HERE):
    sys.path.insert(0, str(p))
import numpy as np                       # noqa: E402  (bundled with Blender)
import trex18 as T                       # noqa: E402
import paint18 as P18                    # noqa: E402
import model18 as M18                    # noqa: E402
import export18 as E                     # noqa: E402
import geckolib_export as GE             # noqa: E402
import mc_model_utils as MU              # noqa: E402  plugin: blender-mc-modeling
import mc_texture_painter as MT          # noqa: E402  plugin: blender-mc-texturing
import render_turnaround_qa as RQ        # noqa: E402  plugin: blender-mc-lookdev-assembly

NAME = "tyrannosaurus_voxel18"
OUT = ROOT / "models_src" / "blender_s18"
QA = ROOT / "docs" / "audit" / "s18" / "blender"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

# painter face -> outward normal in Blender space (design x -> X, design Y (up) -> Z, design Z (front) -> -Y)
FACE_N = {"east": (1, 0, 0), "west": (-1, 0, 0), "top": (0, 0, 1), "bottom": (0, 0, -1),
          "front": (0, -1, 0), "back": (0, 1, 0)}


def log(*a):
    print("[trex18]", *a, flush=True)


def to_blender(x, Y, Z):
    """design px (x lateral, Y up, Z forward) -> Blender metres"""
    return Vector((MU.px(x), MU.px(-Z), MU.px(Y)))


# ---------------------------------------------------------------------------------------------- build
def build_data():
    t = time.time()
    g = T.build_grid()
    bx = T.boxes(g)
    spec = dict(eye=T.EYE, mouth=(T.PAL, T.JAW, 21.5))
    img, rects = P18.bake(g, bx, spec)
    log(f"grid + greedy + bake {time.time() - t:.1f}s, atlas {img.shape[1]}x{img.shape[0]}")
    return g, bx, img, rects


def build_scene(g, bx, img, rects, png_path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    col = MU.ensure_collection("asset_tyrannosaurus")
    H, W = img.shape[:2]
    vs = g.vs
    o = np.array([g.ox, g.oy, g.oz], float) / vs

    root = MU.create_empty_bone("root", (0, 0, 0), collection=col)
    empties, pivots = {}, {}
    for name, parent, (x, Z, Y) in T.all_bones():
        pv = to_blender(x / vs, Y / vs, Z / vs)
        pivots[name] = pv
        empties[name] = MU.create_empty_bone(name, pv, parent=empties.get(parent, root), collection=col)

    meshes = []
    for name, lst in bx.items():
        pv = pivots[name]
        for i, (lo, hi, vis) in enumerate(lst):
            fr = rects.get((name, i), {})
            if not fr:
                continue
            corners = {}
            verts = []
            for ix in (0, 1):
                for iy in (0, 1):
                    for iz in (0, 1):
                        gx = (lo[0], hi[0])[ix]
                        gy = (lo[1], hi[1])[iy]
                        gz = (lo[2], hi[2])[iz]
                        corners[(gx, gy, gz)] = len(verts)
                        verts.append(to_blender(o[0] + gx, o[1] + gy, o[2] + gz) - pv)
            faces, uvs = [], []
            for face, (U, Vv, rw, rh) in fr.items():
                tl, tr, bl, br = (V18.box_corner(lo, hi, c) for c in V18.FACE_CORNERS[face])
                quad = [corners[tuple(int(v) for v in c)] for c in (tl, bl, br, tr)]
                quv = [(U, Vv), (U, Vv + rh), (U + rw, Vv + rh), (U + rw, Vv)]
                a, b, d = (verts[k] for k in (quad[0], quad[1], quad[3]))
                if (b - a).cross(d - a).dot(Vector(FACE_N[face])) < 0:
                    quad.reverse()
                    quv.reverse()
                faces.append(quad)
                uvs += [(u / W, 1.0 - v / H) for u, v in quv]
            me = bpy.data.meshes.new(f"{name}_{i}")
            me.from_pydata([tuple(v) for v in verts], [], faces)
            uvl = me.uv_layers.new(name="UVMap")
            uvl.data.foreach_set("uv", [c for uv in uvs for c in uv])
            me.update()
            ob = bpy.data.objects.new(f"{name}_{i}", me)
            ob.parent = empties[name]
            col.objects.link(ob)
            tag = g.tags[int(g.tag[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]].ravel()[0])]
            ob["mc_role"] = M18.ROLE.get(tag, "torso")
            ob["mc_tag"] = tag
            ob["mc_box_px"] = [int(hi[k] - lo[k]) for k in range(3)]
            meshes.append(ob)
    MT.write_png_rgba(str(png_path), W, H, bytearray(np.ascontiguousarray(img).tobytes()))
    mat = MT.apply_pixel_material(meshes, str(png_path), material_name="trex18_atlas", roughness=0.82,
                                  specular=0.30)
    mat.node_tree.nodes["Image Texture"].image.pack()
    MU.add_steve_scale_reference(location=(0.0, -4.1, 0.0))
    for part, rgb in (("legs", (0.16, 0.16, 0.42)), ("torso", (0.0, 0.42, 0.45)), ("head", (0.62, 0.42, 0.30))):
        sm = bpy.data.materials.new(f"ref_steve_{part}")
        sm.diffuse_color = rgb + (1.0,)
        sm.use_nodes = True
        sm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgb + (1.0,)
        bpy.data.objects[f"ref_steve_{part}"].data.materials.append(sm)
    bpy.context.view_layer.update()
    log(f"scene: {len(empties)} bones, {len(meshes)} cube meshes, {sum(len(m.data.polygons) for m in meshes)} faces")
    return root, empties, meshes


def validate(meshes):
    """blender-mc-modeling checks, without touching the normals (the cubes are open shells on purpose)"""
    rep = dict(mesh_count=len(meshes), non_unit_scale=[], degenerate_faces=0, min_z=1e9, max_z=-1e9,
               wrong_normals=0)
    for ob in meshes:
        if any(abs(s - 1.0) > 1e-6 for s in ob.matrix_world.to_scale()):
            rep["non_unit_scale"].append(ob.name)
        mw = ob.matrix_world
        mid = sum((mw @ Vector(v) for v in ob.bound_box), Vector()) / 8
        for p in ob.data.polygons:
            if p.area < 1e-8:
                rep["degenerate_faces"] += 1
            if ((mw @ p.center) - mid).dot(mw.to_3x3() @ p.normal) < -1e-6:
                rep["wrong_normals"] += 1
        zs = [(mw @ v.co).z for v in ob.data.vertices]
        rep["min_z"] = min(rep["min_z"], min(zs))
        rep["max_z"] = max(rep["max_z"], max(zs))
    rep["min_z"], rep["max_z"] = round(rep["min_z"], 5), round(rep["max_z"], 5)
    return rep


# --------------------------------------------------------------------------------------------- export
DIRS = {"east": Vector((1, 0, 0)), "west": Vector((-1, 0, 0)), "top": Vector((0, 0, 1)),
        "bottom": Vector((0, 0, -1)), "front": Vector((0, -1, 0)), "back": Vector((0, 1, 0))}


def scene_bones(empties, W, H):
    """reads the rest pose back from the Blender scene -> export18 neutral bone list (GeckoLib px, texels)"""
    bpy.context.view_layer.update()
    out = []
    for name, parent, _ in T.all_bones():
        e = empties[name]
        pw = e.matrix_world.translation
        b = dict(name=name, parent=parent, pivot=[round(pw.x * 16, 4), round(pw.z * 16, 4), round(pw.y * 16, 4)],
                 cubes=[])
        kids = sorted((c for c in e.children if c.type == "MESH"), key=lambda c: int(c.name.rsplit("_", 1)[1]))
        for ob in kids:
            mw = ob.matrix_world
            pts = [mw @ v.co for v in ob.data.vertices]
            mn = [min(p[k] for p in pts) for k in range(3)]
            mx = [max(p[k] for p in pts) for k in range(3)]
            uvd = ob.data.uv_layers.active.data
            faces = {}
            for poly in ob.data.polygons:
                f = max(DIRS, key=lambda k: poly.normal.dot(DIRS[k]))
                us = [uvd[li].uv[0] * W for li in poly.loop_indices]
                vv = [(1.0 - uvd[li].uv[1]) * H for li in poly.loop_indices]
                U, V0 = round(min(us)), round(min(vv))
                faces[f] = (U, V0, round(max(us)) - U, round(max(vv)) - V0)
            b["cubes"].append(dict(origin=[round(mn[0] * 16, 4), round(mn[2] * 16, 4), round(mn[1] * 16, 4)],
                                   size=[round((mx[0] - mn[0]) * 16, 4), round((mx[2] - mn[2]) * 16, 4),
                                         round((mx[1] - mn[1]) * 16, 4)], faces=faces))
        out.append(b)
    return out


def export_all(g, bx, img, rects, empties, png_path):
    H, W = img.shape[:2]
    bones = scene_bones(empties, W, H)
    ref = E.bones_from_grid(g, T.all_bones(), bx, rects)               # same data straight from the grid
    mism = 0
    for a, b in zip(bones, ref):
        ca = [(c["origin"], c["size"], sorted(c["faces"].items())) for c in a["cubes"]]
        cb = [(c["origin"], c["size"], sorted((f, tuple(r)) for f, r in c["faces"].items())) for c in b["cubes"]
              if c["faces"]]
        mism += sum(1 for x, y in zip(ca, cb) if x != y) + abs(len(ca) - len(cb))
    m = M18.build("tyrannosaurus", g, T.all_bones(), bx, rects, 4.0, 1.5, T.REQUIRED)
    anims = GE.make_animations(m)
    geo = E.geo_json("tyrannosaurus", bones, W, H)
    (OUT / f"{NAME}.geo.json").write_text(json.dumps(geo) + "\n", encoding="utf-8")
    (OUT / f"{NAME}.animation.json").write_text(json.dumps(anims, indent=1) + "\n", encoding="utf-8")
    bb = E.bbmodel(NAME, bones, Path(png_path).read_bytes(), W, H, anims)
    (OUT / f"{NAME}.bbmodel").write_text(json.dumps(bb, ensure_ascii=False), encoding="utf-8")
    n_c = sum(len(b["cubes"]) for b in bones)
    n_f = sum(len(c["faces"]) for b in bones for c in b["cubes"])
    log(f"export: {len(bones)} bones, {n_c} cubes, {n_f} faces, scene vs grid mismatches {mism}")
    return dict(bones=len(bones), cubes=n_c, faces=n_f, scene_vs_grid_mismatch=mism,
                animations=list(anims["animations"].keys()))


# --------------------------------------------------------------------------------------------- lookdev
def look_at(cam, pos, target):
    cam.location = pos
    cam.rotation_euler = (target - pos).to_track_quat("-Z", "Y").to_euler()


def setup_engine(scene):
    want = next((a for a in ARGS if a.startswith("--engine")), None)
    if want and "CYCLES" in ARGS[ARGS.index(want) + 1:ARGS.index(want) + 2]:
        scene.render.engine = "CYCLES"
        scene.cycles.samples = 48
    else:
        RQ._select_render_engine(scene)
        try:
            scene.eevee.taa_render_samples = 32
        except AttributeError:
            pass
    if "--quick" in ARGS:                                   # framing check only
        scene.render.resolution_percentage = 30
        if scene.render.engine == "CYCLES":
            scene.cycles.samples = 8
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    log("engine", scene.render.engine)


def mc_light(scene, qa_col):
    """Minecraft-like: soft top-down sun + bright uniform sky, light grass ground with a 1-block checker"""
    w = scene.world or bpy.data.worlds.new("mc_world")
    scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.62, 0.74, 0.92, 1.0)
    bg.inputs[1].default_value = 0.85
    sun_d = bpy.data.lights.new("mc_sun", "SUN")
    sun_d.energy = 2.6
    sun_d.angle = math.radians(25)
    sun = bpy.data.objects.new("mc_sun", sun_d)
    sun.rotation_euler = (math.radians(20), math.radians(-12), math.radians(30))
    qa_col.objects.link(sun)
    me = bpy.data.meshes.new("ground")
    s = 14.0
    me.from_pydata([(-s, -s - 2, -0.002), (s, -s - 2, -0.002), (s, s - 2, -0.002), (-s, s - 2, -0.002)], [],
                   [(0, 1, 2, 3)])
    gr = bpy.data.objects.new("ref_ground", me)
    mat = bpy.data.materials.new("ground_mat")
    mat.use_nodes = True
    nt = mat.node_tree
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 1.0
    ck.inputs["Color1"].default_value = (0.30, 0.47, 0.20, 1)
    ck.inputs["Color2"].default_value = (0.34, 0.52, 0.23, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], ck.inputs["Vector"])
    bsdf = nt.nodes["Principled BSDF"]
    nt.links.new(ck.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.95
    me.materials.append(mat)
    qa_col.objects.link(gr)
    return [sun, gr]


def render(scene, cam, path, res, pos, target, ortho=None, lens=50):
    look_at(cam, pos, target)
    if ortho:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 30 if "--quick" in ARGS else 100
    scene.render.filepath = str(path)
    t = time.time()
    bpy.ops.render.render(write_still=True)
    log(f"render {Path(path).name} {time.time() - t:.1f}s")
    return str(path)


def pose(empties, rot):
    for name, e in empties.items():
        r = rot.get(name, (0, 0, 0))
        e.rotation_euler = tuple(math.radians(a) for a in r)
    bpy.context.view_layer.update()


def lookdev(empties, meshes):
    scene = bpy.context.scene
    setup_engine(scene)
    QA.mkdir(parents=True, exist_ok=True)
    out = {}
    ref = bpy.data.collections["ref_scale"]
    ref.hide_render = True
    t = time.time()
    scene.view_settings.exposure = 1.6                 # the plugin's studio rig is tuned dark for this size
    out["turnaround"] = RQ.render_turnaround_sheet(objects=meshes, output_dir=str(QA), sheet_filename="qa_turnaround.png",
                                                   view_res=768)
    log(f"turnaround {time.time() - t:.1f}s")
    scene.view_settings.exposure = 0.0
    ref.hide_render = False
    qa_col = MU.ensure_collection("qa_lookdev")
    mc_light(scene, qa_col)
    cam = bpy.data.objects.new("qa_cam_mc", bpy.data.cameras.new("qa_cam_mc"))
    qa_col.objects.link(cam)
    scene.camera = cam
    mn, mx = RQ._compute_bounds(meshes)
    c = (mn + mx) * 0.5
    c_scale = Vector((c.x, (mn.y - 1.2 + mx.y) * 0.5, c.z))                 # frame Steve too (in front)
    span = (mx.y - mn.y) + 1.6
    out["mc_side"] = render(scene, cam, QA / "mc_side.png", (1800, 900), c_scale + Vector((-30, 0, 0)), c_scale,
                            ortho=span * 1.08)
    hero_t = c + Vector((0, -0.6, -0.4))
    out["mc_hero"] = render(scene, cam, QA / "mc_hero.png", (1800, 1100),
                            hero_t + Vector((-9.5, -9.0, 4.2)), hero_t, lens=50)
    out["mc_back"] = render(scene, cam, QA / "mc_back34.png", (1400, 900),
                            hero_t + Vector((8.5, 9.5, 4.8)), hero_t, lens=50)
    head = empties["head"].matrix_world.translation + Vector((0, -0.75, 0.1))
    ref.hide_render = True
    out["mc_head"] = render(scene, cam, QA / "mc_head.png", (1400, 1000), head + Vector((-3.3, -2.9, 0.8)), head,
                            lens=50)
    out["mc_head_side"] = render(scene, cam, QA / "mc_head_side.png", (1400, 900), head + Vector((-3.2, 0, 0.1)),
                                 head, ortho=2.6)
    # joint test (blender-mc-lookdev-assembly): head +-25, jaw +30, thigh +-35, tail_1 +-20
    pa = {"head": (-25, 0, 0), "jaw": (30, 0, 0), "l_thigh": (-35, 0, 0), "r_thigh": (35, 0, 0),
          "tail_1": (0, 0, 20)}
    pb = {"head": (25, 0, 0), "l_thigh": (35, 0, 0), "r_thigh": (-35, 0, 0), "tail_1": (0, 0, -20)}
    for k, p in (("joint_a", pa), ("joint_b", pb)):
        pose(empties, p)
        out[k] = render(scene, cam, QA / f"{k}.png", (1400, 900), hero_t + Vector((-9.5, -8.0, 3.5)), hero_t, lens=50)
    pose(empties, {})
    ref.hide_render = False
    return out


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    png = OUT / f"{NAME}.png"
    g, bx, img, rects = build_data()
    root, empties, meshes = build_scene(g, bx, img, rects, png)
    rep = dict(name=NAME, voxels=int(g.filled().sum()), atlas=[int(img.shape[1]), int(img.shape[0])],
               texel_density_px_per_block=16 * P18.TPX, validation=validate(meshes))
    rep["export"] = export_all(g, bx, img, rects, empties, png)
    if "--no-render" not in ARGS:
        rep["renders"] = lookdev(empties, meshes)
    blend = OUT / f"{NAME}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
    rep["blend"] = str(blend)
    rep["seconds"] = round(time.time() - t0, 1)
    (QA / "report.json").parent.mkdir(parents=True, exist_ok=True)
    (QA / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    log("done", json.dumps(rep))


import vox18 as V18                      # noqa: E402

if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        sys.stdout.flush()
        sys.exit(1)
