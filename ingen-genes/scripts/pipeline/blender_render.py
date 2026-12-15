"""Runs INSIDE Blender (background):  blender -b --factory-startup --python blender_render.py -- jobs.json
Imports each OBJ written by blender_audit.py and renders orthographic views with the Workbench engine
(textured, nearest filtering). Rest pose: front / side / top / q34. Other poses: side only."""
import json
import math
import sys

import bpy
from mathutils import Vector

cfg = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
out = cfg["out"]
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "TEXTURE"
sc.display.shading.show_cavity = False
sc.render.resolution_x, sc.render.resolution_y = 840, 600
sc.render.film_transparent = False
sc.world = bpy.data.worlds.new("w") if sc.world is None else sc.world
sc.display.shading.background_type = "VIEWPORT"
sc.display.shading.background_color = (0.11, 0.12, 0.15)
sc.render.image_settings.file_format = "PNG"


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def flat_mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    return m


def setup_nearest():
    """pixel-exact texture lookups; 2.0.17: the texture alpha drives the cut-outs (teeth, claws, feather tips,
    serrated wing edges), like GeckoLib's entityCutoutNoCull in game"""
    for mat in bpy.data.materials:
        if mat.use_nodes:
            nt = mat.node_tree
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            for n in nt.nodes:
                if n.type == "TEX_IMAGE":
                    n.interpolation = "Closest"
                    if bsdf is not None and not bsdf.inputs["Alpha"].is_linked:
                        nt.links.new(n.outputs["Alpha"], bsdf.inputs["Alpha"])
            if hasattr(mat, "surface_render_method"):
                mat.surface_render_method = "DITHERED"
            elif hasattr(mat, "blend_method"):
                mat.blend_method = "CLIP"


VIEWS = {
    "front": Vector((0, -1, 0.0001)),
    "side": Vector((-1, 0, 0.0001)),
    "top": Vector((0.0001, 0.0001, 1)),
    "q34": Vector((-0.75, -0.75, 0.55)),
}


def render(name, views):
    clear()
    bpy.ops.wm.obj_import(filepath=next(j["obj"] for j in cfg["jobs"] if j["name"] == name),
                          forward_axis="Y", up_axis="Z")
    setup_nearest()
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    # ground slab + 1-block reference pillar (2 blocks, ~player height) behind the tail
    bpy.ops.mesh.primitive_cube_add(size=1, location=((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, -0.03))
    g = bpy.context.object
    g.scale = (mx.x - mn.x + 2, mx.y - mn.y + 4, 0.06)
    g.data.materials.append(flat_mat("ground", (0.25, 0.3, 0.22)))
    for k in range(2):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(mx.x + 0.9, mx.y + 1.0, 0.5 + k))
        bpy.context.object.data.materials.append(flat_mat(f"ref{k}", (0.75, 0.75, 0.8) if k == 0 else (0.55, 0.55, 0.62)))
    refs = [o for o in bpy.context.scene.objects if o.name.startswith("Cube") and o is not g]
    mn0, mx0 = mn.copy(), mx.copy()
    mxr = Vector((mx.x + 1.4, mx.y + 1.6, max(mx.z, 2.0)))
    cam_data = bpy.data.cameras.new("cam")
    cam_data.type = "ORTHO"
    cam = bpy.data.objects.new("cam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    for v in views:
        with_ref = v == "q34"
        for o in refs:
            o.hide_render = not with_ref
        mn, mx = mn0, (mxr if with_ref else mx0)
        center = (mn + mx) / 2
        diag = (mx - mn).length
        d = VIEWS[v].normalized()
        cam.location = center + d * diag * 2
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        # ortho scale = largest projected extent
        right = (-d).cross(Vector((0, 0, 1)) if v != "top" else Vector((0, 1, 0))).normalized()
        up = right.cross(-d).normalized()
        corners = [Vector((x, y, z)) for x in (mn.x, mx.x) for y in (mn.y, mx.y) for z in (mn.z, mx.z)]
        ws = max(abs((c - center).dot(right)) for c in corners) * 2
        hs = max(abs((c - center).dot(up)) for c in corners) * 2
        cam_data.ortho_scale = max(ws, hs * sc.render.resolution_x / sc.render.resolution_y) * 1.08
        cam_data.clip_end = diag * 5
        sc.render.filepath = f"{out}/{name}_{v}.png"
        bpy.ops.render.render(write_still=True)


render("rest", ["front", "side", "top", "q34"])
for j in cfg["jobs"][1:]:
    render(j["name"], ["side"])
print("RENDER_DONE")
