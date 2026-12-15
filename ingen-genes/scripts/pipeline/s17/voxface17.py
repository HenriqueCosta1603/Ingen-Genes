"""InGen Genes - voxel model with PER-FACE UV (test for the "Dinossauros Voxel" sheet look).

voxel17 turns every bone's voxels into boxes (greedy meshing). Box UV gives every box all 6 faces, most of them buried
inside the animal. Here every box keeps only the faces that can be seen: a face is dropped when the whole layer of
voxels in front of it belongs to the SAME bone (between two bones the faces stay, so a joint that opens when the
animal moves never shows a hole). GeckoLib builds no quad for a face without UV, Blockbench hides a face whose texture
is null. Only the kept faces get space in the texture (one texel per voxel face), packed in shelves.

Left and right limbs are built from the grid itself (no mirrored cubes: GeckoLib swaps the up/down quads of a mirrored
cube with face UV).

Face names: the painter's faces (top/bottom/front/back/east/west, east = +x = the animal's left) map to the
Blockbench / Bedrock names exactly like Blockbench lays out box UV (east <- west, north <- front, west <- east,
south <- back, up <- top, down <- bottom; up is stored flipped in both axes and down flipped in u), so a texture
painted for box UV looks the same with these face UVs. Bedrock JSON stores up / down flipped once more (Blockbench's
bedrock codec does the same on export and undoes it on import)."""
import base64
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "s16"))
from sculptor import Sculptor           # noqa: E402
import species16 as S16                 # noqa: E402
import voxel17 as V                     # noqa: E402
import geckolib_export as GE            # noqa: E402
import paint as P                       # noqa: E402

# painter face -> (grid axis, sign): grid axes are (x, Y, Z)
FACE_AX = {"east": (0, 1), "west": (0, -1), "top": (1, 1), "bottom": (1, -1), "front": (2, 1), "back": (2, -1)}
BB_FACE = {"front": "north", "back": "south", "west": "east", "east": "west", "top": "up", "bottom": "down"}


def mirror_bones(bones):
    """add r_ copies (x negated, parents renamed) after the list"""
    out = [b for b in bones if not b[0].startswith("r_")]
    have = {b[0] for b in out}
    for name, parent, (x, Z, Y) in list(out):
        if name.startswith("l_"):
            r = "r_" + name[2:]
            if r in have:
                continue
            rp = "r_" + parent[2:] if parent and parent.startswith("l_") else parent
            out.append((r, rp, (-x, Z, Y)))
    return out


def visible_faces(owner, bid, lo, hi):
    vis = {}
    for face, (ax, sgn) in FACE_AX.items():
        k = hi[ax] if sgn > 0 else lo[ax] - 1
        if k < 0 or k >= owner.shape[ax]:
            vis[face] = True
            continue
        sl = [slice(lo[i], hi[i]) for i in range(3)]
        sl[ax] = slice(k, k + 1)
        vis[face] = not bool((owner[tuple(sl)] == bid).all())
    return vis


def build_model(sp, grid, bones, target_h, shadow, required=()):
    """bones: (name, parent, pivot (x, Z, Y) design); r_ bones are added from l_ ones when missing."""
    vs = grid.vs
    S = Sculptor(sp, target_h, shadow, k=1.0, x0=0.0, ground=0.0, mask=np.zeros((2, 2), bool))
    S.natural = True
    piv = {}
    full = mirror_bones(bones)
    for name, parent, (x, Z, Y) in full:
        S.bone(name, parent, (Z / vs, Y / vs), 0.0, x / vs)
        piv[name] = (x / vs, Y / vs, Z / vs)
    gx0, gy0, gz0 = grid.ox / vs, grid.oy / vs, grid.oz / vs
    stats = {}
    for name, parent, _ in full:
        if name not in grid.bones:
            continue
        bid = grid.bones.index(name)
        mask = grid.owner == bid
        if not mask.any():
            continue
        boxes = V.best_greedy(mask)
        px, py, pz = piv[name]
        nq = 0
        for lo, hi in boxes:
            t = np.bincount(grid.tag[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]].ravel()).argmax()
            role = V.ROLE.get(grid.tags[t], "torso")
            c = S.add_cube(name, gx0 + lo[0] - px, gy0 + lo[1] - py, gz0 + lo[2] - pz,
                           hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], role, tag="v")
            c.vis = visible_faces(grid.owner, bid, lo, hi)
            nq += sum(c.vis.values())
        stats[name] = (int(mask.sum()), len(boxes), nq)
    S16.ensure(S, required)
    m = S.finish()
    m.vox = grid
    m.vox_stats = stats
    return m


def pack_faces(m, widths=(256, 512, 1024)):
    """shelf-pack the visible faces; sets c.fuv = {painter face: (U, V, w, h)}, m.tex_w / m.tex_h"""
    items = []
    for n in m.order:
        for ci, c in enumerate(m.parts[n].cubes):
            vis = getattr(c, "vis", None)
            rects = P.face_rects(c.w, c.h, c.d)
            for face in FACE_AX:
                if vis is not None and not vis[face]:
                    continue
                _, _, rw, rh = rects[face]
                if rw > 0 and rh > 0:
                    items.append((rh, rw, n, ci, face))
    items.sort(key=lambda t: (-t[0], -t[1]))
    best = None
    for W in widths:
        x = y = shelf = 0
        pos = []
        ok = True
        for rh, rw, n, ci, face in items:
            if rw > W:
                ok = False
                break
            if x + rw > W:
                x, y, shelf = 0, y + shelf, 0
            pos.append((x, y))
            x += rw
            shelf = max(shelf, rh)
        if not ok:
            continue
        H = y + shelf
        Hp = 16
        while Hp < H:
            Hp *= 2
        if best is None or W * Hp < best[0] or (W * Hp == best[0] and abs(W - Hp) < abs(best[1] - best[2])):
            best = (W * Hp, W, Hp, pos)
    _, W, H, pos = best
    for n in m.order:
        for c in m.parts[n].cubes:
            c.fuv = {}
    for (rh, rw, n, ci, face), (x, y) in zip(items, pos):
        m.parts[n].cubes[ci].fuv[face] = (x, y, rw, rh)
    m.tex_w, m.tex_h = W, H
    m.face_count = len(items)
    m.texels_used = sum(it[0] * it[1] for it in items)
    return W, H


# ------------------------------------------------------------------------------------------------ export
def _bb_uv(face, U, V, w, h):
    if face == "top":
        return [U + w, V + h, U, V]
    if face == "bottom":
        return [U + w, V, U, V + h]
    return [U, V, U + w, V + h]


def _bedrock_uv(face, U, V, w, h):
    u0, v0, u1, v1 = _bb_uv(face, U, V, w, h)
    uv, size = [u0, v0], [u1 - u0, v1 - v0]
    if face in ("top", "bottom"):                        # Blockbench's bedrock codec flips up / down on export
        uv = [uv[0] + size[0], uv[1] + size[1]]
        size = [-size[0], -size[1]]
    return dict(uv=uv, uv_size=size)


def geo_json(m):
    piv = GE._abs_pivots(m)
    bones = [dict(name=GE.ROOT_BONE, pivot=[0, 0, 0])]
    for n in m.order:
        p = m.parts[n]
        px, py, pz = piv[n]
        bone = dict(name=n, parent=p.parent or GE.ROOT_BONE, pivot=[GE._r(px), GE._r(py), GE._r(pz)])
        cubes = []
        for c in p.cubes:
            uv = {BB_FACE[f]: _bedrock_uv(f, *r) for f, r in c.fuv.items()}
            if not uv:
                continue
            cubes.append(dict(origin=[GE._r(px + c.x), GE._r(py + c.y), GE._r(pz - (c.z + c.d))],
                              size=[c.w, c.h, c.d], uv=uv))
        if cubes:
            bone["cubes"] = cubes
        bones.append(bone)
    (x0, x1), (y0, y1), (z0, z1) = m.bbox["x"], m.bbox["y"], m.bbox["z"]
    width = max(x1 - x0, z1 - z0) / 16.0 + 1
    height = (y1 - min(0, y0)) / 16.0 + 1
    return {"format_version": "1.12.0", "minecraft:geometry": [{
        "description": {"identifier": f"geometry.ingen_genes.{m.id}", "texture_width": m.tex_w,
                        "texture_height": m.tex_h, "visible_bounds_width": round(width, 2),
                        "visible_bounds_height": round(height, 2), "visible_bounds_offset": [0, round(height / 2, 2), 0]},
        "bones": bones}]}


def bbmodel(m, texture_png: Path, name):
    piv = GE._abs_pivots(m)
    elements = []
    root = dict(name=GE.ROOT_BONE, origin=[0, 0, 0], rotation=[0, 0, 0], uuid=GE._uid(m.id, GE.ROOT_BONE),
                export=True, isOpen=True, visibility=True, children=[])
    groups = {GE.ROOT_BONE: root}
    for n in m.order:
        p = m.parts[n]
        px, py, pz = piv[n]
        g = dict(name=n, origin=[-GE._r(px), GE._r(py), GE._r(pz)], rotation=[0, 0, 0], uuid=GE._uid(m.id, n),
                 export=True, isOpen=False, visibility=True, children=[])
        groups[n] = g
        groups[p.parent or GE.ROOT_BONE]["children"].append(g)
        for k, c in enumerate(p.cubes):
            if not c.fuv:
                continue
            ox, oy, oz = px + c.x, py + c.y, pz - (c.z + c.d)
            frm = [-(ox + c.w), oy, oz]
            faces = {}
            for f, bb in BB_FACE.items():
                if f in c.fuv:
                    faces[bb] = {"uv": _bb_uv(f, *c.fuv[f]), "texture": 0}
                else:
                    faces[bb] = {"uv": [0, 0, 0, 0], "texture": None}
            eid = GE._uid(m.id, n, str(k), c.key)
            el = dict(name=f"{n}_{k}", box_uv=False, rescale=False, locked=False, render_order="default",
                      allow_mirror_modeling=True, autouv=0, color=k % 8, inflate=0,
                      origin=[-GE._r(px), GE._r(py), GE._r(pz)], uv_offset=[0, 0], faces=faces, type="cube",
                      uuid=eid)
            el["from"] = [GE._r(v) for v in frm]
            el["to"] = [GE._r(frm[0] + c.w), GE._r(oy + c.h), GE._r(oz + c.d)]
            elements.append(el)
            g["children"].append(eid)
    src = "data:image/png;base64," + base64.b64encode(texture_png.read_bytes()).decode("ascii")
    return {
        "meta": {"format_version": "4.10", "model_format": "bedrock", "box_uv": False},
        "name": name, "model_identifier": name, "visible_box": [8, 6, 2], "variable_placeholders": "",
        "variable_placeholder_buttons": [], "timeline_setups": [], "unhandled_root_fields": {},
        "resolution": {"width": m.tex_w, "height": m.tex_h},
        "elements": elements, "outliner": [root],
        "textures": [{
            "path": "", "name": texture_png.name, "folder": "", "namespace": "", "id": "0",
            "width": m.tex_w, "height": m.tex_h, "uv_width": m.tex_w, "uv_height": m.tex_h,
            "particle": False, "use_as_default": True, "layers_enabled": False, "render_mode": "default",
            "render_sides": "auto", "frame_time": 1, "frame_order_type": "loop", "frame_order": "",
            "frame_interpolate": False, "visible": True, "internal": True, "saved": True,
            "uuid": GE._uid(m.id, "texture"), "source": src}],
    }
