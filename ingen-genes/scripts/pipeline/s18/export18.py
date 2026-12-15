"""InGen Genes 2.0.18 (test) - GeckoLib .geo.json and Blockbench .bbmodel writers for per-face UV voxel models.

Pure python (runs inside Blender or plain CPython).  Input is a neutral bone list, normally read back from the Blender
scene by blender_trex18.scene_bones():
    [dict(name, parent, pivot=[x, y, z], cubes=[dict(origin=[x, y, z], size=[w, h, d],
                                                    faces={painter_face: (U, V, w, h)})])]
in GeckoLib / Bedrock coordinates (pixels, +Y up, front = -Z) and texture texels.  Painter faces are the ones of
vox18.FACE_AX (east = +x); Blockbench's Bedrock codec mirrors X, so its face names are swapped (vox18.BB_FACE).
Validated layout from the 2.0.17 voxel test (s17/voxface17.py)."""
import base64
import uuid

ROOT_BONE = "root"
BB_FACE = {"front": "north", "back": "south", "west": "east", "east": "west", "top": "up", "bottom": "down"}


def _r(v, nd=4):
    v = round(float(v), nd)
    return 0.0 if v == 0 else v


def uid(*parts):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "ingen_genes/" + "/".join(parts)))


def bb_uv(face, U, V, w, h):
    if face == "top":
        return [U + w, V + h, U, V]
    if face == "bottom":
        return [U + w, V, U, V + h]
    return [U, V, U + w, V + h]


def bedrock_uv(face, U, V, w, h):
    u0, v0, u1, v1 = bb_uv(face, U, V, w, h)
    uv, size = [u0, v0], [u1 - u0, v1 - v0]
    if face in ("top", "bottom"):                        # Blockbench's bedrock codec flips up / down on export
        uv = [uv[0] + size[0], uv[1] + size[1]]
        size = [-size[0], -size[1]]
    return dict(uv=uv, uv_size=size)


def bounds(bones):
    lo, hi = [1e9] * 3, [-1e9] * 3
    for b in bones:
        for c in b["cubes"]:
            for k in range(3):
                lo[k] = min(lo[k], c["origin"][k])
                hi[k] = max(hi[k], c["origin"][k] + c["size"][k])
    return lo, hi


def geo_json(ident, bones, tex_w, tex_h):
    out = [dict(name=ROOT_BONE, pivot=[0, 0, 0])]
    for b in bones:
        bone = dict(name=b["name"], parent=b["parent"] or ROOT_BONE, pivot=[_r(v) for v in b["pivot"]])
        cubes = []
        for c in b["cubes"]:
            if not c["faces"]:
                continue
            cubes.append(dict(origin=[_r(v) for v in c["origin"]], size=[_r(v) for v in c["size"]],
                              uv={BB_FACE[f]: bedrock_uv(f, *r) for f, r in c["faces"].items()}))
        if cubes:
            bone["cubes"] = cubes
        out.append(bone)
    lo, hi = bounds(bones)
    width = max(hi[0] - lo[0], hi[2] - lo[2]) / 16.0 + 1
    height = (hi[1] - min(0, lo[1])) / 16.0 + 1
    return {"format_version": "1.12.0", "minecraft:geometry": [{
        "description": {"identifier": f"geometry.ingen_genes.{ident}", "texture_width": tex_w,
                        "texture_height": tex_h, "visible_bounds_width": round(width, 2),
                        "visible_bounds_height": round(height, 2), "visible_bounds_offset": [0, round(height / 2, 2), 0]},
        "bones": out}]}


def bb_animations(ident, bone_names, anims):
    out = []
    for aname, a in anims["animations"].items():
        animators = {}
        for bone, chans in a.get("bones", {}).items():
            if bone != ROOT_BONE and bone not in bone_names:
                continue
            kfs = []
            for ch, keys in chans.items():
                if isinstance(keys, list):
                    keys = {"0": keys}
                for t, v in keys.items():
                    if isinstance(v, dict):
                        v = v.get("post") or v.get("vector") or v.get("pre")
                    kfs.append(dict(channel=ch, data_points=[dict(x=v[0], y=v[1], z=v[2])],
                                    uuid=uid(ident, aname, bone, ch, str(t)), time=float(t), color=-1,
                                    interpolation="linear"))
            animators[uid(ident, bone)] = dict(name=bone, type="bone", keyframes=kfs)
        out.append(dict(uuid=uid(ident, "anim", aname), name=aname, loop="loop" if a.get("loop") else "once",
                        override=False, length=float(a.get("animation_length", 1.0)), snapping=24, selected=False,
                        anim_time_update="", blend_weight="", start_delay="", loop_delay="", animators=animators))
    return out


def bbmodel(name, bones, png_bytes, tex_w, tex_h, anims=None):
    """Blockbench 'Bedrock Entity' project (opens without the GeckoLib plugin); hidden faces get texture null"""
    root = dict(name=ROOT_BONE, origin=[0, 0, 0], rotation=[0, 0, 0], uuid=uid(name, ROOT_BONE), export=True,
                isOpen=True, visibility=True, children=[])
    groups = {ROOT_BONE: root}
    elements = []
    for b in bones:
        px, py, pz = b["pivot"]
        g = dict(name=b["name"], origin=[-_r(px), _r(py), _r(pz)], rotation=[0, 0, 0], uuid=uid(name, b["name"]),
                 export=True, isOpen=False, visibility=True, children=[])
        groups[b["name"]] = g
        groups[b["parent"] or ROOT_BONE]["children"].append(g)
        for k, c in enumerate(b["cubes"]):
            if not c["faces"]:
                continue
            (ox, oy, oz), (w, h, d) = c["origin"], c["size"]
            frm = [-(ox + w), oy, oz]
            faces = {}
            for f, bbf in BB_FACE.items():
                if f in c["faces"]:
                    faces[bbf] = {"uv": bb_uv(f, *c["faces"][f]), "texture": 0}
                else:
                    faces[bbf] = {"uv": [0, 0, 0, 0], "texture": None}
            eid = uid(name, b["name"], str(k))
            el = dict(name=f"{b['name']}_{k}", box_uv=False, rescale=False, locked=False, render_order="default",
                      allow_mirror_modeling=True, autouv=0, color=k % 8, inflate=0, origin=[-_r(px), _r(py), _r(pz)],
                      uv_offset=[0, 0], faces=faces, type="cube", uuid=eid)
            el["from"] = [_r(v) for v in frm]
            el["to"] = [_r(frm[0] + w), _r(oy + h), _r(oz + d)]
            elements.append(el)
            g["children"].append(eid)
    src = "data:image/png;base64," + base64.b64encode(png_bytes).decode("ascii")
    out = {
        "meta": {"format_version": "4.10", "model_format": "bedrock", "box_uv": False},
        "name": name, "model_identifier": name, "visible_box": [8, 6, 2], "variable_placeholders": "",
        "variable_placeholder_buttons": [], "timeline_setups": [], "unhandled_root_fields": {},
        "resolution": {"width": tex_w, "height": tex_h},
        "elements": elements, "outliner": [root],
        "textures": [{
            "path": "", "name": f"{name}.png", "folder": "", "namespace": "", "id": "0",
            "width": tex_w, "height": tex_h, "uv_width": tex_w, "uv_height": tex_h,
            "particle": False, "use_as_default": True, "layers_enabled": False, "render_mode": "default",
            "render_sides": "auto", "frame_time": 1, "frame_order_type": "loop", "frame_order": "",
            "frame_interpolate": False, "visible": True, "internal": True, "saved": True,
            "uuid": uid(name, "texture"), "source": src}],
    }
    if anims:
        out["animations"] = bb_animations(name, {b["name"] for b in bones}, anims)
    return out


def bones_from_grid(g, bone_list, bx, rects):
    """the same neutral bone list straight from the voxel grid (CPython checks; Blender reads its own scene)"""
    vs = g.vs
    out, idx = [], {}
    for name, parent, (x, Z, Y) in bone_list:
        if name not in bx and not any(n == name for n, _, _ in bone_list):
            continue
        b = dict(name=name, parent=parent, pivot=[x, Y, -Z], cubes=[])
        for i, (lo, hi, vis) in enumerate(bx.get(name, [])):
            x0, y0, z1 = g.ox / vs + lo[0], g.oy / vs + lo[1], g.oz / vs + hi[2]
            b["cubes"].append(dict(origin=[x0, y0, -z1], size=[hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]],
                                   faces=dict(rects.get((name, i), {}))))
        idx[name] = b
        out.append(b)
    return out
