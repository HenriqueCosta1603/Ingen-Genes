"""Runs INSIDE Blender 5.2 (background):  blender -b --factory-startup --python blender_sil.py -- in.obj out.png
Orthographic side view (camera on -X, animal facing right like the reference panels), flat white on black:
the silhouette used for the IoU against the reference mask."""
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
obj_path, out = argv[0], argv[1]
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.wm.obj_import(filepath=obj_path, forward_axis="Y", up_axis="Z")
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "FLAT"
sc.display.shading.color_type = "SINGLE"
sc.display.shading.single_color = (1, 1, 1)
sc.display.shading.background_type = "VIEWPORT"
sc.display.shading.background_color = (0, 0, 0)
sc.view_settings.view_transform = "Standard"
sc.render.film_transparent = False
mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
for o in sc.objects:
    if o.type == "MESH":
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
size_y, size_z = mx.y - mn.y, mx.z - mn.z
W = 1600
H = int(W * size_z / size_y) + 8
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = 100
cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = max(size_y, size_z * W / H) * 1.02
cam = bpy.data.objects.new("cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
c = (mn + mx) / 2
cam.location = Vector((mn.x - 10, c.y, c.z))
cam.rotation_euler = Vector((1, 0, 0)).to_track_quat("-Z", "Y").to_euler()
cam_data.clip_end = 1000
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("SIL_DONE", W, H)
