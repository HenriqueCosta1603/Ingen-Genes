"""InGen Genes 2.0.17 - fast software render (orthographic, z-buffer, Minecraft-like face shading) of a model with
an HD texture, for quick checks without Blender:  render(m, tex, yaw, pitch, ppu, stretch)."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import paint as P            # noqa: E402

SHADE = {"top": 1.0, "bottom": 0.5, "east": 0.6, "west": 0.6, "front": 0.8, "back": 0.8}


def camera(yaw, pitch):
    """yaw 0 = looking at the animal's right side (snout to the right of the image), 90 = from the front. Returns basis
    (right, up, toward-viewer) in model space (x, y-down, z-back)."""
    y, p = math.radians(yaw), math.radians(pitch)
    # direction from model to viewer, intuitive space (x lat, y up, z fwd)
    d = np.array([-math.cos(y) * math.cos(p), math.sin(p), math.sin(y) * math.cos(p)])
    up = np.array([0.0, 1.0, 0.0])
    right = np.cross(up, d)
    right /= np.linalg.norm(right)
    up2 = np.cross(d, right)
    to_model = np.array([1.0, -1.0, -1.0])            # intuitive -> model space
    return right * to_model, up2 * to_model, d * to_model


def _posed(m, rot, pos):
    """bone -> (R, t) with rotation AND position deltas (GeckoLib keys; 'root' position moves everything)"""
    out = {}
    rp = (pos or {}).get("root", [0, 0, 0])
    for n in m.order:
        p = m.parts[n]
        R, t = (np.eye(3), np.array([rp[0], -rp[1], -rp[2]], float)) if p.parent is None else out[p.parent]
        off = np.array([p.pivot[0], -p.pivot[1], -p.pivot[2]], float)
        if pos and n in pos:
            off = off + np.array([pos[n][0], -pos[n][1], -pos[n][2]])
        t = t + R @ off
        rx, ry, rz = p.rot
        if rot and n in rot:
            rx, ry, rz = rx + rot[n][0], ry + rot[n][1], rz + rot[n][2]
        out[n] = (R @ m._rot(rx, ry, rz), t)
    return out


def _corners(c, R, t):
    pts = {}
    for ix, X in enumerate((c.x, c.x + c.w)):
        for iy, Y in enumerate((-(c.y + c.h), -c.y)):
            for iz, Z in enumerate((-(c.z + c.d), -c.z)):
                pts[(ix, iy, iz)] = R @ np.array([X, Y, Z]) + t
    return pts


def render(m, tex, yaw=0.0, pitch=10.0, ppu=8.0, stretch=1.0, bg=(30, 32, 38), pose=None, size=None, pos=None,
           ground=False):
    tex = np.asarray(tex.convert("RGBA"))
    W_ = _posed(m, pose, pos)
    TH, TW = tex.shape[:2]
    F = TW / m.tex_w
    R_, U_, D_ = camera(yaw, pitch)
    S = np.diag([stretch, 1.0, stretch])
    faces = []
    allpts = []
    for n in m.order:
        Rw, tw = W_[n]
        for c in m.parts[n].cubes:
            pts = _corners(c, Rw, tw)
            pts = {k: S @ v for k, v in pts.items()}
            rects = P.face_rects(c.w, c.h, c.d)
            for face, cs in P.FACE_CORNERS.items():
                nrm = S @ (Rw @ np.array(P.NORMALS[face], float))
                if nrm @ D_ <= 1e-6:
                    continue
                fu = getattr(c, "fuv", None)          # voxel test: per-face UV, hidden faces have no entry
                if fu is not None:
                    if face not in fu:
                        continue
                    U, V, rw, rh = fu[face]
                    TL, TR, BL, BR = (pts[k] for k in cs)
                    faces.append((TL, TR, BL, U * F, V * F, rw * F, rh * F, False, SHADE[face]))
                    allpts += [TL, TR, BL, BR]
                    continue
                src, flip = face, False
                if c.mirror:
                    flip = True
                    src = {"east": "west", "west": "east"}.get(face, face)
                ru, rv, rw, rh = rects[src]
                if rw <= 0 or rh <= 0:
                    continue
                TL, TR, BL, BR = (pts[k] for k in cs)
                faces.append((TL, TR, BL, (c.uv[0] + ru) * F, (c.uv[1] + rv) * F, rw * F, rh * F, flip, SHADE[face]))
                allpts += [TL, TR, BL, BR]
    A = np.array(allpts)
    if ground:
        zs = A[:, 2]
        gl = [np.array([0.0, 0.0, zs.min()]), np.array([0.0, 0.0, zs.max()])]
        A = np.vstack([A] + gl)
    sx, sy = A @ R_, -(A @ U_)
    x0, y0 = sx.min(), sy.min()
    W, H = int((sx.max() - x0) * ppu) + 8, int((sy.max() - y0) * ppu) + 8
    img = np.zeros((H, W, 3), float)
    img[:] = bg
    zb = np.full((H, W), -1e18)
    for TL, TR, BL, u0, v0, rw, rh, flip, sh in faces:
        P0 = np.array([(TL @ R_ - x0) * ppu + 4, (-(TL @ U_) - y0) * ppu + 4])
        ex = np.array([(TR - TL) @ R_, -((TR - TL) @ U_)]) * ppu
        ey = np.array([(BL - TL) @ R_, -((BL - TL) @ U_)]) * ppu
        M = np.array([ex, ey]).T
        det = np.linalg.det(M)
        if abs(det) < 1e-9:
            continue
        Mi = np.linalg.inv(M)
        corners = [P0, P0 + ex, P0 + ey, P0 + ex + ey]
        bx0 = max(0, int(min(p[0] for p in corners)))
        bx1 = min(W - 1, int(max(p[0] for p in corners)) + 1)
        by0 = max(0, int(min(p[1] for p in corners)))
        by1 = min(H - 1, int(max(p[1] for p in corners)) + 1)
        if bx1 < bx0 or by1 < by0:
            continue
        xs, ys = np.meshgrid(np.arange(bx0, bx1 + 1) + 0.5, np.arange(by0, by1 + 1) + 0.5)
        q = np.stack([xs - P0[0], ys - P0[1]], -1) @ Mi.T
        u, v = q[..., 0], q[..., 1]
        inside = (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
        if not inside.any():
            continue
        depth = (TL @ D_) + u * ((TR - TL) @ D_) + v * ((BL - TL) @ D_)
        uu = np.clip((u * rw).astype(int), 0, int(rw) - 1)
        if flip:
            uu = int(rw) - 1 - uu
        vv = np.clip((v * rh).astype(int), 0, int(rh) - 1)
        tx = (int(u0) + uu).clip(0, TW - 1)
        ty = (int(v0) + vv).clip(0, TH - 1)
        col = tex[ty, tx]
        ok = inside & (col[..., 3] > 25)
        sub_z = zb[by0:by1 + 1, bx0:bx1 + 1]
        win = ok & (depth > sub_z)
        sub_z[win] = depth[win]
        sub = img[by0:by1 + 1, bx0:bx1 + 1]
        sub[win] = col[..., :3][win] * sh
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    if ground:
        from PIL import ImageDraw
        g = [((q @ R_ - x0) * ppu + 4, (-(q @ U_) - y0) * ppu + 4) for q in gl]
        ImageDraw.Draw(out).line(g, fill=(90, 200, 90), width=1)
    if size:
        out.thumbnail(size, Image.LANCZOS)
    return out
