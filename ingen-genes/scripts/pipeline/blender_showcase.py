"""2.0.15 - Runs INSIDE Blender (background). Showcase render of every species, laid out like the reference
sheet (3/4 view, dark studio, small ground slab, warm key light):
    blender -b --factory-startup --python blender_showcase.py -- <audit_work_dir> <out_dir> <species...>
Uses the rest-pose OBJ that blender_audit.py writes to docs/audit/_work/<species>/rest.obj (textured, nearest)."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
work, out = Path(argv[0]).resolve(), Path(argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene
try:
    sc.render.engine = "BLENDER_EEVEE"
except TypeError:
    sc.render.engine = "BLENDER_EEVEE_NEXT"
sc.render.resolution_x, sc.render.resolution_y = 960, 640
sc.render.film_transparent = False
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.035, 0.035, 0.04, 1)
bg.inputs[1].default_value = 0.6


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def mat(name, rgb, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m


for sp in argv[2:]:
    clear()
    obj = work / sp / "rest.obj"
    if not obj.exists():
        print("SKIP", sp)
        continue
    bpy.ops.wm.obj_import(filepath=str(obj), forward_axis="Y", up_axis="Z")
    objs = [o for o in sc.objects if o.type == "MESH"]
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE":
                    n.interpolation = "Closest"
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Roughness"].default_value = 0.85
                    if "Specular IOR Level" in n.inputs:
                        n.inputs["Specular IOR Level"].default_value = 0.2
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    size = mx - mn
    L = max(size.x, size.y)
    # ground slab (dirt + grass top) like the sheet's display bases
    bpy.ops.mesh.primitive_cube_add(size=1, location=((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, -L * 0.03))
    g = bpy.context.object
    g.scale = (size.x + L * 0.25, size.y + L * 0.15, L * 0.06)
    g.data.materials.append(mat("dirt", (0.16, 0.13, 0.1)))
    bpy.ops.mesh.primitive_cube_add(size=1, location=((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, -L * 0.002))
    gt = bpy.context.object
    gt.scale = (size.x + L * 0.22, size.y + L * 0.12, L * 0.006)
    gt.data.materials.append(mat("grass", (0.16, 0.24, 0.1)))
    ctr = (mn + mx) / 2
    # lights: warm key from front-left-top, cool rim from behind
    for name, loc, energy, col in (("key", (-1.2, -1.0, 1.4), 4.0, (1.0, 0.92, 0.8)),
                                   ("rim", (1.0, 1.4, 0.9), 2.5, (0.7, 0.8, 1.0)),
                                   ("fill", (1.4, -1.2, 0.4), 0.8, (1.0, 1.0, 1.0))):
        ld = bpy.data.lights.new(name, "SUN")
        ld.energy = energy
        ld.color = col
        ld.angle = math.radians(8)
        lo = bpy.data.objects.new(name, ld)
        sc.collection.objects.link(lo)
        d = Vector(loc).normalized()
        lo.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("cam")
    cd.lens = 70
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    # the model's snout points to -Y in the audit OBJ (forward_axis Y import): camera from the front-left side
    d = Vector((-1.0, -0.55, 0.32)).normalized()
    diag = size.length
    dist = diag * 2.15
    cam.location = ctr + d * dist
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cd.clip_end = dist * 4
    sc.render.filepath = str(out / f"{sp}.png")
    bpy.ops.render.render(write_still=True)
    print("SHOWCASE", sp)
print("SHOWCASE_DONE")
