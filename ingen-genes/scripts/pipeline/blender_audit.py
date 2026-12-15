#!/usr/bin/env python3
"""InGen Genes 2.0.14 - Blender audit of a species, straight from the pipeline spec.

  py -3 scripts/pipeline/blender_audit.py <species> [tag]

1. Builds the model from species.py, exports it as textured OBJ files (rest pose + one frame of every
   GeckoLib animation, sampled from assets/.../animations/entity/<species>.animation.json), in blocks
   (1 Blender unit = 1 block = 1 m, render scale and length stretch applied).
2. Runs Blender in background (scripts/pipeline/blender_render.py) to render front / side / top / 3-4 of the
   rest pose and a side view of each animation pose, nearest-filtered texture, 1-block reference pillar.
3. Glues the renders into docs/audit/<species>_<tag>.png and prints a numeric audit
   (lowest point per pose, parts under the ground, stretched UV, part count).
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import species as S          # noqa: E402
import paint as P            # noqa: E402
import build_geo as BG       # noqa: E402

ROOT = HERE.parent.parent
ASSETS = ROOT / "common" / "src" / "main" / "resources" / "assets" / "ingen_genes"
OUT = ROOT / "docs" / "audit"
BLENDER = os.environ.get("BLENDER_EXE", r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe")

FACE_CORNERS = P.FACE_CORNERS
POSE_TIMES = {"idle": 0.25, "walk": 0.25, "run": 0.25, "attack": 0.15, "sleep": 0.0, "fly": 0.2}


def _rot(rx, ry, rz):
    return S.Model._rot(rx, ry, rz) if hasattr(S, "Model") else None


def sample(chan, t):
    keys = sorted((float(k), v) for k, v in chan.items())
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            f = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return [v0[i] * (1 - f) + v1[i] * f for i in range(3)]
    return keys[-1][1]


def pose_from_anim(anim, t):
    rot, pos = {}, {}
    for bone, chans in anim["bones"].items():
        if "rotation" in chans:
            rot[bone] = sample(chans["rotation"], t)
        if "position" in chans:
            pos[bone] = sample(chans["position"], t)
    return rot, pos


def world(m, name, rot, pos):
    from model_dsl import Model
    chain = []
    n = name
    while n:
        chain.append(n)
        n = m.parts[n].parent
    R = np.eye(3)
    t = np.zeros(3)
    rp = pos.get("root", [0, 0, 0])
    t = t + np.array([rp[0], -rp[1], rp[2]])       # like GeckoLib: -z is forward
    for n in reversed(chain):
        p = m.parts[n]
        off = np.array([p.pivot[0], -p.pivot[1], -p.pivot[2]])
        if n in pos:
            dp = pos[n]
            off = off + np.array([dp[0], -dp[1], dp[2]])
        t = t + R @ off
        rx, ry, rz = p.rot
        if n in rot:
            dx, dy, dz = rot[n]
            rx, ry, rz = rx + dx, ry + dy, rz + dz
        R = R @ Model._rot(rx, ry, rz)
    if name in getattr(m, "bone_scale", {}):
        R = R @ np.diag(m.bone_scale[name])
    return R, t


def corners(m, part, c, rot, pos):
    R, t = world(m, part, rot, pos)
    x0, x1 = c.x - c.inflate, c.x + c.w + c.inflate
    ym0, ym1 = -(c.y + c.h) - c.inflate, -c.y + c.inflate
    zm0, zm1 = -(c.z + c.d) - c.inflate, -c.z + c.inflate
    pts = {}
    for ix, X in enumerate((x0, x1)):
        for iy, Y in enumerate((ym0, ym1)):
            for iz, Z in enumerate((zm0, zm1)):
                pts[(ix, iy, iz)] = R @ np.array([X, Y, Z]) + t
    return pts


def export_obj(m, tex_name, path, rot, pos, k_xy, k_z):
    """model space (x, y-down, z-back, pixels) -> Blender (X=x, Y=z_back, Z=-y), blocks."""
    W, H = m.tex_w, m.tex_h
    v_lines, vt_lines, f_lines = [], [], []
    vi = vti = 1
    ymin = 1e9
    for n in m.order:
        for c in m.parts[n].cubes:
            pts = corners(m, n, c, rot, pos)
            rects = P.face_rects(c.w, c.h, c.d)
            for face, cs in FACE_CORNERS.items():
                src = face
                flip = False
                if c.mirror:
                    flip = True
                    src = {"east": "west", "west": "east"}.get(face, face)
                ru, rv, rw, rh = rects[src]
                if rw == 0 or rh == 0:
                    continue
                u0 = (c.uv[0] + ru) / W
                u1 = (c.uv[0] + ru + rw) / W
                vv0 = 1 - (c.uv[1] + rv) / H
                vv1 = 1 - (c.uv[1] + rv + rh) / H
                if flip:
                    u0, u1 = u1, u0
                uvs = [(u0, vv0), (u1, vv0), (u0, vv1), (u1, vv1)]   # TL TR BL BR
                for k in cs:
                    p = pts[k]
                    bx, by, bz = p[0] / 16 * k_xy, p[2] / 16 * k_xy * k_z, -p[1] / 16 * k_xy
                    ymin = min(ymin, bz)
                    v_lines.append(f"v {bx:.5f} {by:.5f} {bz:.5f}")
                for uv in uvs:
                    vt_lines.append(f"vt {uv[0]:.6f} {uv[1]:.6f}")
                # TL TR BR BL
                a, b, cc, d = vi, vi + 1, vi + 3, vi + 2
                ta, tb, tc, td = vti, vti + 1, vti + 3, vti + 2
                f_lines.append(f"f {a}/{ta} {d}/{td} {cc}/{tc} {b}/{tb}")
                vi += 4
                vti += 4
    mtl = path.with_suffix(".mtl")
    mtl.write_text(f"newmtl dino\nKd 1 1 1\nmap_Kd {tex_name}\n", encoding="utf-8")
    path.write_text(f"mtllib {mtl.name}\nusemtl dino\n" + "\n".join(v_lines + vt_lines + f_lines) + "\n",
                    encoding="utf-8")
    return ymin


def numeric_audit(m, anims):
    rep = []
    sc = m.scale / 16
    for name, anim in anims.items():
        L = anim["animation_length"]
        lows = []
        for k in range(9):
            t = L * k / 8
            rot, pos = pose_from_anim(anim, t)
            y = min(-p[1] for n in m.order for c in m.parts[n].cubes for p in corners(m, n, c, rot, pos).values())
            lows.append(y * sc)
        rep.append(f"{name.split('.')[-1]:7s} lowest point min/max = {min(lows):+.2f} / {max(lows):+.2f} blocks")
    return rep


def main(sid, tag):
    fn = {f.__name__: f for f in S.ALL}[sid]
    m = fn().finalize()
    k_z = BG.stretch(m)
    k_xy = m.scale
    work = OUT / "_work" / sid
    work.mkdir(parents=True, exist_ok=True)
    tex = P.Painter(m.id, "forest", True).paint(m)
    tex_path = work / "tex.png"
    tex.save(tex_path)
    jobs = [{"name": "rest", "obj": str(work / "rest.obj")}]
    export_obj(m, "tex.png", work / "rest.obj", {}, {}, k_xy, k_z)
    anim_file = ASSETS / "animations" / "entity" / f"{sid}.animation.json"
    anims = json.loads(anim_file.read_text(encoding="utf-8"))["animations"] if anim_file.exists() else {}
    for full, anim in anims.items():
        short = full.split(".")[-1]
        t = POSE_TIMES.get(short, 0.2) * anim["animation_length"]
        rot, pos = pose_from_anim(anim, t)
        p = work / f"{short}.obj"
        export_obj(m, "tex.png", p, rot, pos, k_xy, k_z)
        jobs.append({"name": short, "obj": str(p)})
    cfg = {"jobs": jobs, "out": str(work), "height": m.target_h}
    (work / "jobs.json").write_text(json.dumps(cfg), encoding="utf-8")
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", str(HERE / "blender_render.py"), "--",
                        str(work / "jobs.json")], capture_output=True, text=True)
    if "RENDER_DONE" not in r.stdout:
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit("blender render failed")
    # sheet: row 1 = front, side, top, 3/4 (rest) ; row 2 = poses (side)
    views = [Image.open(work / f"rest_{v}.png") for v in ("front", "side", "top", "q34")]
    poses = [(j["name"], Image.open(work / f"{j['name']}_side.png")) for j in jobs[1:]]
    cw, ch = 420, 300
    cols = max(4, len(poses))
    sheet = Image.new("RGB", (cw * cols, ch * 2 + 60), (28, 30, 36))
    d = ImageDraw.Draw(sheet)
    d.text((8, 4), f"{sid} [{tag}]  h={m.target_h} blocks  stretch z={k_z:.2f}  parts={len(m.order)}  atlas={m.tex_w}x{m.tex_h}",
           fill=(230, 230, 230))
    for i, (lbl, im) in enumerate(zip(("front", "side", "top", "3/4"), views)):
        im.thumbnail((cw, ch))
        sheet.paste(im, (i * cw + (cw - im.width) // 2, 24))
        d.text((i * cw + 6, 26), lbl, fill=(255, 220, 120))
    for i, (lbl, im) in enumerate(poses):
        im.thumbnail((cw, ch))
        sheet.paste(im, (i * cw + (cw - im.width) // 2, ch + 50))
        d.text((i * cw + 6, ch + 52), lbl, fill=(255, 220, 120))
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{sid}_{tag}.png"
    sheet.save(out)
    Image.open(work / "rest_q34.png").save(OUT / f"{sid}_{tag}_q34.png")
    Image.open(work / "rest_side.png").save(OUT / f"{sid}_{tag}_side.png")
    print("sheet:", out)
    for line in numeric_audit(m, anims):
        print("  ", line)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "audit")
