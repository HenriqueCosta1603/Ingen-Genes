"""Blender: blender -b --factory-startup --python render67.py -- jobs.json      jobs: [{obj, out, cam:[from],target:[..],lens|ortho, res:[w,h]}]
One light and one ground for every job."""
import bpy, json, math, os, sys
from mathutils import Vector
J = json.load(open(sys.argv[sys.argv.index("--") + 1]))
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
if os.environ.get("INGEN_CYCLES"): sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces, sc.cycles.transparent_max_bounces = "CYCLES", J.get("samples", 24), True, 3, 48          # no graphics card (cloud)
sc.view_settings.view_transform = "Standard"
try: sc.eevee.taa_render_samples = J.get("samples", 24)
except Exception: pass
gm = []
for k in (.9, 1.0, 1.1):
    g = bpy.data.materials.new("g"); g.use_nodes = True; b = g.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (.20 * k, .40 * k, .12 * k, 1); b.inputs["Roughness"].default_value = 1; gm.append(g)
import random; random.seed(4)
me = bpy.data.meshes.new("ground"); vs, fs, mi = [], [], []
for x in range(-14, 14):
    for y in range(-14, 14):
        i = len(vs); vs += [(x, y, 0), (x + 1, y, 0), (x + 1, y + 1, 0), (x, y + 1, 0)]; fs.append((i, i + 1, i + 2, i + 3)); mi.append(random.randrange(3))
me.from_pydata(vs, [], fs)
for g in gm: me.materials.append(g)
for p, i in zip(me.polygons, mi): p.material_index = i
go = bpy.data.objects.new("ground", me); sc.collection.objects.link(go)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3.6; sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(48), math.radians(8), math.radians(-38)); sc.collection.objects.link(sun)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (.55, .72, .95, 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = .95
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
last, cur = None, []
for j in J["jobs"]:
    if j["obj"] != last:
        for o in cur: bpy.data.objects.remove(o, do_unlink=True)
        before = set(sc.objects); bpy.ops.wm.obj_import(filepath=j["obj"], forward_axis="Y", up_axis="Z"); cur = [o for o in sc.objects if o not in before]; last = j["obj"]
        for o in cur:
            for s in o.material_slots:
                nt = s.material.node_tree; bs = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]; bs.inputs["Roughness"].default_value = .9; bs.inputs["Specular IOR Level"].default_value = .05
                for t in nt.nodes:
                    if t.type == "TEX_IMAGE": t.interpolation = "Closest"; nt.links.new(t.outputs["Alpha"], bs.inputs["Alpha"])
    go.hide_render = bool(j.get("noground"))
    t = Vector(j["target"]); cam.location = Vector(j["cam"]); cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    if "roll" in j: cam.rotation_euler = (0, 0, math.radians(j["roll"]))
    if "ortho" in j: cam.data.type = "ORTHO"; cam.data.ortho_scale = j["ortho"]
    else: cam.data.type = "PERSP"; cam.data.lens = j.get("lens", 42)
    sc.render.resolution_x, sc.render.resolution_y = j["res"]; sc.render.filepath = j["out"]
    bpy.ops.render.render(write_still=True)
print("ALL_DONE")
