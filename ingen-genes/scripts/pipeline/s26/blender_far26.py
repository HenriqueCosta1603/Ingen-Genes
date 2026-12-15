"""InGen Genes 2.0.26 - hero render of the F&A-style T. rex (runs INSIDE Blender):
  blender -b --factory-startup --python blender_far26.py -- <rest.obj> <out.png>
Grass block ground, sun + sky light, perspective 3/4 view, nearest-filtered texture."""
import math
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
obj_path, out = args[:2]
mode = args[2] if len(args) > 2 else "hero"
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in
                                                                    bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
sc.view_settings.view_transform = "Standard"

bpy.ops.wm.obj_import(filepath=obj_path, forward_axis="Y", up_axis="Z")
dino = [o for o in sc.objects if o.type == "MESH"]
for mat in bpy.data.materials:
    if mat.use_nodes:
        for n in mat.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                n.interpolation = "Closest"
            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Roughness"].default_value = 0.85
                for t in mat.node_tree.nodes:            # cutout texture: transparent texels are invisible
                    if t.type == "TEX_IMAGE":
                        mat.node_tree.links.new(t.outputs["Alpha"], n.inputs["Alpha"])
                if "Specular IOR Level" in n.inputs:
                    n.inputs["Specular IOR Level"].default_value = 0.1
mn = Vector((1e9,) * 3)
mx = Vector((-1e9,) * 3)
for o in dino:
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        mn = Vector(map(min, mn, w))
        mx = Vector(map(max, mx, w))
center = (mn + mx) / 2

# ground: a grid of grass blocks (1 block = 1 unit)
gm = bpy.data.materials.new("grass")
gm.use_nodes = True
bs = gm.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = (0.20, 0.42, 0.12, 1)
bs.inputs["Roughness"].default_value = 1.0
dm = bpy.data.materials.new("dirt")
dm.diffuse_color = (0.35, 0.22, 0.12, 1)
import random
random.seed(4)
for ix in range(int(mn.x) - 6, int(mx.x) + 7):
    for iy in range(int(mn.y) - 6, int(mx.y) + 7):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(ix + 0.5, iy + 0.5, -0.5))
        c = bpy.context.object
        m = gm.copy()
        k = 0.85 + 0.3 * random.random()
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.20 * k, 0.42 * k, 0.12 * k, 1)
        c.data.materials.append(m)

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 4.0
sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35))
sc.collection.objects.link(sun)
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.55, 0.72, 0.95, 1)
bg.inputs["Strength"].default_value = 0.9

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.lens = 42
sc.collection.objects.link(cam)
sc.camera = cam
d = Vector((-0.92, -0.38, 0.26)).normalized()
cam.location = center + d * (mx - mn).length * 1.55
HEAD_K = 3.4 / max(1e-6, (mx - mn).y) if (mx - mn).y > 8 else 0.22
if mode == "head":     # close-up of the head (the head is the -Y end of the model)
    hv = [o.matrix_world @ v.co for o in dino for v in o.data.vertices if (o.matrix_world @ v.co).y < mn.y + HEAD_K * (mx - mn).y]
    hmn = Vector((min(v.x for v in hv), min(v.y for v in hv), min(v.z for v in hv)))
    hmx = Vector((max(v.x for v in hv), max(v.y for v in hv), max(v.z for v in hv)))
    center = (hmn + hmx) / 2 + Vector((0, 0, 0.3))
    d = Vector((-0.85, -0.45, 0.12)).normalized()
    cam.location = center + d * max(2.2, 6.5 * (hmx - hmn).length / 5.0) if HEAD_K < 0.3 else center + d * 6.5
if mode == "at":       # close-up: blender ... <obj> <png> at <y> <z> <radius>   (far_kit.py gives the head box)
    center = Vector((0, float(args[3]), float(args[4])))
    cam.location = center + Vector((-0.85, -0.45, float(args[6]) if len(args) > 6 else 0.14)).normalized() * float(args[5]) * 2.9
down = min(0.3, 0.15 * float(args[5])) if mode == "at" else 0.3     # small animals: do not aim below them
cam.rotation_euler = (center + Vector((0, 0, -down)) - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("HERO_DONE")
