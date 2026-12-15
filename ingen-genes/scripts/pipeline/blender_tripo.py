"""2.0.15 - Runs INSIDE Blender (background):
    blender -b --factory-startup --python blender_tripo.py -- <in.glb> <out_dir> <real_length_m> [flip]

Imports a Tripo GLB, joins it, lays it along +Y (snout toward +Y, ground at Z=0, centred on X), scales it to
the real adult length (1 Blender unit = 1 block = 1 m) and writes:
  <out_dir>/tripo_<view>.png   orthographic renders (front, side, top, q34), solid grey
  <out_dir>/tripo_profile.json lengthwise slices (top/bottom height, half width) + side/top occupancy grids
The game never uses this mesh: the profile only guides the cube sizes in species.py."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
glb, out_dir, real_len = argv[0], Path(argv[1]), float(argv[2])
flip = len(argv) > 3 and argv[3] == "flip"
out_dir.mkdir(parents=True, exist_ok=True)

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=glb)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
ob.parent = None
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = ob.data


def bbox():
    vs = [v.co for v in me.vertices]
    mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    return mn, mx


mn, mx = bbox()
ext = mx - mn
# longest horizontal axis = body length -> make it +Y
if ext.x > ext.y:
    me.transform(Matrix.Rotation(math.radians(90), 4, "Z"))
mn, mx = bbox()
# snout end: the end whose top 15% of the length is higher on average (the head is held higher than the tail tip)
L = mx.y - mn.y


def end_height(lo, hi):
    zs = [v.co.z for v in me.vertices if lo <= v.co.y <= hi]
    return max(zs) if zs else -1e9


auto_flip = end_height(mn.y, mn.y + 0.15 * L) > end_height(mx.y - 0.15 * L, mx.y)
if auto_flip != flip:
    me.transform(Matrix.Rotation(math.radians(180), 4, "Z"))
mn, mx = bbox()
s = real_len / (mx.y - mn.y)
me.transform(Matrix.Scale(s, 4))
mn, mx = bbox()
me.transform(Matrix.Translation(Vector((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z))))
me.update()
mn, mx = bbox()

# ---- profile by ray casting
bvh = BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())
N = 160
H = mx.z
slices = []
for i in range(N):
    y = mn.y + (i + 0.5) * (mx.y - mn.y) / N
    top = bot = None
    hw = 0.0
    # vertical ray from above at the centre line and a few lateral offsets
    for dx in (0.0, 0.02, -0.02, 0.05, -0.05):
        hit = bvh.ray_cast(Vector((dx, y, H + 1)), Vector((0, 0, -1)))
        if hit[0] is not None:
            t = hit[0].z
            top = t if top is None else max(top, t)
        hit = bvh.ray_cast(Vector((dx, y, -1)), Vector((0, 0, 1)))
        if hit[0] is not None:
            b = hit[0].z
            bot = b if bot is None else min(bot, b)
    # width: lateral rays at several heights between bot and top
    if top is not None and bot is not None:
        for k in range(9):
            z = bot + (top - bot) * (k + 0.5) / 9
            hit = bvh.ray_cast(Vector((mx.x + 1, y, z)), Vector((-1, 0, 0)))
            if hit[0] is not None:
                hw = max(hw, hit[0].x)
    slices.append(dict(y=round(y, 4), top=None if top is None else round(top, 4),
                       bottom=None if bot is None else round(bot, 4), half_width=round(hw, 4)))

# side occupancy grid (y along, z up) at 1/32 block
res = 1 / 32.0
side = []
nz = int(math.ceil(H / res)) + 1
ny = int(math.ceil((mx.y - mn.y) / res)) + 1
for iz in range(nz):
    row = ""
    z = (nz - 1 - iz) * res + res / 2
    for iy in range(ny):
        y = mn.y + iy * res + res / 2
        hit = bvh.ray_cast(Vector((mx.x + 1, y, z)), Vector((-1, 0, 0)))
        row += "#" if hit[0] is not None else "."
    side.append(row)
top_grid = []
nx = int(math.ceil((mx.x - mn.x) / res)) + 1
for ix in range(nx):
    row = ""
    x = mx.x - ix * res - res / 2
    for iy in range(ny):
        y = mn.y + iy * res + res / 2
        hit = bvh.ray_cast(Vector((x, y, H + 1)), Vector((0, 0, -1)))
        row += "#" if hit[0] is not None else "."
    top_grid.append(row)

json.dump(dict(length=round(mx.y - mn.y, 4), height=round(mx.z, 4), width=round(mx.x - mn.x, 4),
               verts=len(me.vertices), faces=len(me.polygons), snout="+y", res=res,
               slices=slices, side=side, top=top_grid),
          open(out_dir / "tripo_profile.json", "w"), indent=1)

# ---- renders
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "SINGLE"
sc.display.shading.single_color = (0.62, 0.58, 0.52)
sc.display.shading.show_cavity = True
sc.render.resolution_x, sc.render.resolution_y = 840, 600
sc.display.shading.background_type = "VIEWPORT"
sc.display.shading.background_color = (0.11, 0.12, 0.15)
sc.render.image_settings.file_format = "PNG"
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.001))
pl = bpy.context.active_object
pl.scale = (mx.x - mn.x + 1, mx.y - mn.y + 1, 1)
cam_d = bpy.data.cameras.new("cam")
cam_d.type = "ORTHO"
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
ctr = Vector((0, 0, mx.z / 2))
size = max(mx.y - mn.y, mx.z, mx.x - mn.x) * 1.15
VIEWS = {"front": Vector((0, 1, 0.0001)), "side": Vector((1, 0, 0.0001)),
         "top": Vector((0.0001, 0.0001, 1)), "q34": Vector((0.75, 0.75, 0.55))}
for name, d in VIEWS.items():
    d = d.normalized()
    cam.location = ctr + d * 20
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam_d.ortho_scale = size
    sc.render.filepath = str(out_dir / f"tripo_{name}.png")
    bpy.ops.render.render(write_still=True)
print("TRIPO_OK", json.dumps(dict(length=mx.y - mn.y, height=mx.z, width=mx.x - mn.x, faces=len(me.polygons))))
