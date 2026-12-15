"""InGen Genes 2.0.18 (test) - T. rex texture, numpy only (runs inside Blender), skill blender-mc-texturing:

  * 32 px / block: every voxel face gets 2 x 2 texels (1 voxel = 1 Minecraft pixel = 1/16 block);
  * per-face atlas, only the visible faces, 2 px gutters dilated (anti mip-bleed), square power of two;
  * colours designed per VOXEL in 3D (dark saddle running down the flanks, banded tail, cream belly, throat folds,
    head mask, lips), so patterns never break between bones;
  * baked light: voxel ambient occlusion per texel corner (like Minecraft smooth lighting), down faces in shadow,
    1-texel highlight on the top edge of every exposed step, brighter tops, 2x2 grain; every light / shadow shift is
    hue-shifted (shadows cooler, lights warmer), never pure black or white;
  * eye: dark orbit, amber iris, slit pupil and a 1-texel glint; teeth cream with darker roots; claws dark with a
    lighter tip; open mouth: palate and tongue."""
import colorsys

import numpy as np

import vox18 as V

TREX = dict(cream="#dcbf9c", tan="#c0966c", caramel="#a2683e", brown="#7a5440", dark="#4e382c", deep="#35271f",
            foot="#33261f", claw="#2a211c", claw_tip="#7d6a58", tooth="#ece2c8", tooth_root="#b9a487",
            palate="#9c3e38", tongue="#b4554e", iris="#eca82a", pupil="#1a1210", glint="#f6eed8", lip="#3e2c24")
TPX = 2                                   # texels per voxel edge (32 px / block)


def C(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


# ----------------------------------------------------------------------------------------------- colour helpers
def hue_shift(rgb, amount):
    """skill blender-mc-texturing hue_shift_shade, vectorised: amount < 0 = cooler darker, > 0 = warmer lighter"""
    rgb = np.asarray(rgb, float) / 255.0
    amount = np.asarray(amount, float)
    mx, mn = rgb.max(-1), rgb.min(-1)
    df = mx - mn
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.zeros_like(mx)
    nz = df > 1e-9
    hr = ((g - b) / np.where(nz, df, 1)) % 6.0
    hg = (b - r) / np.where(nz, df, 1) + 2.0
    hb = (r - g) / np.where(nz, df, 1) + 4.0
    h = np.where(mx == r, hr, np.where(mx == g, hg, hb))
    h = np.where(nz, h / 6.0, 0.0)
    s = np.where(mx > 0, df / np.where(mx > 0, mx, 1), 0.0)
    v = mx
    target = np.where(amount > 0, 0.14, 0.66)
    diff = ((target - h + 0.5) % 1.0) - 0.5
    h = (h + diff * np.minimum(0.22, np.abs(amount) * 0.35)) % 1.0
    s = np.where(amount < 0, np.minimum(1.0, s * (1.0 + np.abs(amount) * 0.25)), np.maximum(0.0, s * (1.0 - amount * 0.18)))
    v = np.clip(v + amount, 0.04, 0.98)
    i = np.floor(h * 6.0).astype(int) % 6
    f = h * 6.0 - np.floor(h * 6.0)
    p, q, t = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    out = np.select([i[..., None] == k for k in range(6)],
                    [np.stack(c, -1) for c in ((v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q))])
    return out * 255.0


# ----------------------------------------------------------------------------------------------- voxel colours
def voxel_colours(g, spec, seed=1234):
    """one base colour per filled voxel (array nx, ny, nz, 3); the T. rex pattern of the sheet"""
    c = {k: C(v) for k, v in TREX.items()}
    f = g.filled()
    I = np.argwhere(f)
    X = g.ox + (I[:, 0] + 0.5) * g.vs
    Y = g.oy + (I[:, 1] + 0.5) * g.vs
    Z = g.oz + (I[:, 2] + 0.5) * g.vs
    tag = np.array(g.tags)[g.tag[f]]
    v = g.v[f].astype(float)
    u = g.u[f].astype(float)
    s_ = g.s[f].astype(float)
    A = np.stack([X, Y, Z * 0.8], -1)
    n1 = V.fbm(A, 5.0, seed + 1)
    n2 = V.fbm(A, 2.2, seed + 2)
    n3 = V.fbm(A, 4.0, seed + 3)
    n4 = V.fbm(A, 7.5, seed + 4)
    hcell = V.cellhash(I[:, 0] * 5 + I[:, 1] * 11, I[:, 2] * 3 + I[:, 1], seed + 21)
    out = np.zeros((len(I), 3))

    # ---- trunk: countershading, saddle, back windows, tail bands, throat folds, grain
    trunk = np.isin(tag, ("body", "tail", "neck", "scute"))
    vb = v + (n2 - 0.5) * 0.35
    base = np.where((vb > 0.02)[:, None], c["tan"], c["cream"])
    base = np.where(((vb > 0.02) & (vb <= 0.16))[:, None], c["tan"] * 0.6 + c["cream"] * 0.4, base)
    thr = 0.30 - (n4 - 0.5) * 3.4
    sad = (tag != "tail") | (Z > -34.0 + (n4 - 0.5) * 8.0)
    base = np.where((sad & (vb > thr - 0.14) & (vb > -0.1))[:, None], c["caramel"], base)
    base = np.where((sad & (vb > thr) & (vb > -0.05))[:, None], c["dark"], base)
    bk = vb > 0.5
    base = np.where((bk & (n3 > 0.63))[:, None], c["caramel"], base)
    base = np.where((bk & (n3 > 0.69))[:, None], c["tan"], base)
    tl = tag == "tail"
    ph = (Z * 0.42 + Y * 0.22 + (n2 - 0.5) * 1.6) % 2.6
    bw = 1.4 * np.clip((vb + 0.3) / 0.9, 0.3, 1.0)
    tb = np.where(((ph >= bw) & (ph < bw + 0.35) & (vb > 0.0))[:, None], c["caramel"], base)
    base = np.where(tl[:, None], tb, base)
    base = np.where((tl & (ph < bw) & (vb > -0.2))[:, None], c["dark"], base)
    base = np.where((tl & (vb > 0.72))[:, None], c["dark"], base)
    nk = np.isin(tag, ("neck", "body")) & (vb < 0.35) & (Z > 2)
    fold = (((Y * 0.9 + Z * 0.35 + n2 * 0.6) % 3.0) < 0.95) & (n3 > 0.45)
    base = np.where((nk & fold)[:, None], c["brown"], base)
    base = np.where(((vb < 0.4) & (hcell < 0.05))[:, None], base * 0.88, base)
    base = np.where((tag == "scute")[:, None], c["deep"], base)
    out[trunk] = base[trunk]

    # ---- head and jaw
    hd = np.isin(tag, ("head", "brow"))
    jw = tag == "jaw"
    top = (vb > 0.56 - (n4 - 0.5) * 1.4) | (Y > 60.4)
    hc = np.where(top[:, None], c["dark"], c["tan"])
    hc = np.where((~top & (Y < 54.5 + (n2 - 0.5) * 1.2))[:, None], c["cream"] * 0.96 + c["tan"] * 0.04, hc)
    hc = np.where((top & (n3 > 0.6))[:, None], c["caramel"], hc)
    hc = np.where((~top & (n1 > 0.58) & (Z < 41))[:, None], c["dark"], hc)
    hc = np.where((Z > 43.5)[:, None] & ~top[:, None], hc * 0.88 + c["caramel"] * 0.12, hc)
    hc = np.where((tag == "brow")[:, None], c["deep"], hc)
    ez, ey = spec["eye"]
    de = np.sqrt((Z - ez) ** 2 + (Y - ey) ** 2)
    hc = np.where(((np.abs(u) > 0.6) & (de < 2.3))[:, None], c["deep"], hc)          # dark mask around the orbit
    out[hd] = hc[hd]
    jc = np.where((Y < 44.0 + (n2 - 0.5))[:, None], c["cream"], c["tan"])
    jc = np.where(((n1 > 0.6) & (Y > 43.5))[:, None], c["brown"], jc)
    out[jw] = jc[jw]
    PAL, JAW, z0 = spec["mouth"]
    lip_u = hd & (Z >= z0 - 0.5) & (Y < PAL(Z) + 1.0)
    lip_j = jw & (Z >= z0 - 0.5) & (Y > JAW(Z) - 1.0)
    out[lip_u | lip_j] = c["lip"]
    out[tag == "eye"] = c["iris"]

    # ---- limbs
    th = tag == "thigh"
    lc = np.where((np.abs(X) < 9.0)[:, None], c["cream"], c["tan"])
    lc = np.where((n1 > 0.56)[:, None], c["dark"], lc)
    lc = np.where(((n1 > 0.53) & (n1 <= 0.56))[:, None], c["caramel"], lc)
    out[th] = lc[th]
    sh = tag == "shin"
    sc = np.where((Y < 13 + (n2 - 0.5) * 2)[:, None], c["brown"], c["tan"])
    sc = np.where((n1 > 0.6)[:, None], c["dark"], sc)
    out[sh] = sc[sh]
    out[np.isin(tag, ("foot", "toe"))] = c["foot"]
    out[(tag == "toe") & (Y > 1.8)] = c["brown"] * 0.8 + c["foot"] * 0.2
    cl = tag == "claw"
    t = np.clip(s_ / 2.4, 0, 1)[:, None]
    out[cl] = (c["claw"] * (1 - t) + c["claw_tip"] * t)[cl]
    ar = tag == "arm"
    out[ar] = np.where((n1 > 0.58)[:, None], c["brown"], c["tan"])[ar]
    out[tag == "hand"] = c["brown"]
    to = tag == "tooth"
    out[to] = c["tooth"]
    out[tag == "mouthin"] = c["palate"] * 0.8

    # voxel jitter: each block a touch lighter / darker, like hand-placed blocks
    h = V.cellhash(I[:, 0] * 7 + I[:, 2] * 13, I[:, 1] * 3 + I[:, 2], seed + 9)
    out *= (0.95 + 0.10 * h)[:, None]
    full = np.zeros(f.shape + (3,), np.float32)
    full[f] = out
    return full


# ----------------------------------------------------------------------------------------------- bake
def face_texels(lo, hi, face):
    """texel centres of one face in grid coordinates (x, Y, Z) for a TPX x TPX grid per voxel; (Hd, Wd, 3)"""
    w, h, d = (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
    rw, rh = V.face_dims(w, h, d)[face]
    Wd, Hd = rw * TPX, rh * TPX
    TL, TR, BL, BR = (np.array(V.box_corner(lo, hi, k), float) for k in V.FACE_CORNERS[face])
    uu = (np.arange(Wd) + 0.5) / Wd
    vv = (np.arange(Hd) + 0.5) / Hd
    top = TL[None, :] * (1 - uu)[:, None] + TR[None, :] * uu[:, None]
    bot = BL[None, :] * (1 - uu)[:, None] + BR[None, :] * uu[:, None]
    return top[None] * (1 - vv)[:, None, None] + bot[None] * vv[:, None, None]


def bake(g, bx, spec, seed=1234, padding=2):
    """atlas RGBA uint8 + per cube face rects {(bone, i): {face: (U, V, w, h)}} in texels"""
    col = voxel_colours(g, spec, seed)
    filled = np.pad(g.filled(), 1, constant_values=False)            # index +1 everywhere below
    tags = np.array(g.tags)
    c = {k: C(v) for k, v in TREX.items()}
    items = []
    for bone, lst in bx.items():
        for i, (lo, hi, vis) in enumerate(lst):
            dims = V.face_dims(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
            for face in V.FACE_AX:
                if vis[face]:
                    rw, rh = dims[face]
                    items.append((bone, i, face, (rw * TPX, rh * TPX)))
    (SW, SH), pos = V.shelf_pack([it[3] for it in items], padding)
    img = np.zeros((SH, SW, 4), np.uint8)
    rects = {}
    PAL, JAW, z0 = spec["mouth"]
    ez, ey = spec["eye"]
    for (bone, i, face, (Wd, Hd)), (U, Vv) in zip(items, pos):
        lo, hi, _ = bx[bone][i]
        ax, sg = V.FACE_AX[face]
        G = face_texels(lo, hi, face)
        n = np.zeros(3)
        n[ax] = sg
        P = np.floor(G - n * 0.25).astype(int)                          # voxel behind each texel
        for k, nn in enumerate((g.nx, g.ny, g.nz)):
            P[..., k] = P[..., k].clip(0, nn - 1)
        base = col[P[..., 0], P[..., 1], P[..., 2]].astype(float)
        tg = tags[g.tag[P[..., 0], P[..., 1], P[..., 2]]]
        Q = P + n.astype(int)                                           # voxel in front of the face
        fr = G - np.floor(G)                                            # 0.25 / 0.75 inside the voxel
        t1, t2 = [a for a in range(3) if a != ax]
        s1 = np.where(fr[..., t1] > 0.5, 1, -1)
        s2 = np.where(fr[..., t2] > 0.5, 1, -1)

        def occ(dx):
            idx = Q + 1 + dx
            return filled[idx[..., 0].clip(0, filled.shape[0] - 1), idx[..., 1].clip(0, filled.shape[1] - 1),
                          idx[..., 2].clip(0, filled.shape[2] - 1)]

        e1 = np.zeros(G.shape, int)
        e1[..., t1] = s1
        e2 = np.zeros(G.shape, int)
        e2[..., t2] = s2
        a1, a2, a3 = occ(e1), occ(e2), occ(e1 + e2)
        ao = np.where(a1 & a2, 3, a1.astype(int) + a2 + a3)
        delta = -np.array([0.0, 0.07, 0.13, 0.20])[ao]
        if ax == 1 and sg < 0:
            delta -= 0.18                                               # faces looking down: in shadow
        elif ax == 1 and sg > 0:
            delta += 0.065                                              # tops catch the sky
            for e in (e1, e2):                                          # rim of an exposed step
                side = np.zeros(G.shape, int)
                side[..., :] = e
                idx = P + 1 + side
                open_ = ~filled[idx[..., 0], idx[..., 1], idx[..., 2]]
                delta += 0.035 * open_
        else:
            up = np.zeros(G.shape, int)
            up[..., 1] = 1
            upper = fr[..., 1] > 0.5
            idx_a = P + 1 + up
            idx_b = Q + 1 + up
            edge = upper & ~filled[idx_a[..., 0], idx_a[..., 1], idx_a[..., 2]] & \
                ~filled[idx_b[..., 0], idx_b[..., 1], idx_b[..., 2]]
            delta += 0.10 * edge                                        # 1-texel top-edge highlight
        # grain: 2x2 clusters (one per voxel face) + a finer texel jitter
        gc = V.cellhash(P[..., 0] * 3 + P[..., 2] * 7 + ax * 11, P[..., 1] * 5 + P[..., 2] + sg * 13, seed + 77)
        gt = V.cellhash(G[..., 0] * 2 + G[..., 2] * 5, G[..., 1] * 2 + G[..., 2] * 3, seed + 78)
        delta += (gc - 0.5) * 0.06 + (gt - 0.5) * 0.03

        Xw = g.ox + G[..., 0] * g.vs
        Yw = g.oy + G[..., 1] * g.vs
        Zw = g.oz + G[..., 2] * g.vs
        # open mouth: palate under the skull, tongue on the jaw
        if face == "bottom" and bone == "head":
            m = (Zw >= z0) & (np.abs(Yw - PAL(Zw)) < 0.8) & (tg != "tooth")
            base[m] = c["palate"]
        if face == "top" and bone == "jaw":
            m = (Zw >= z0) & (np.abs(Yw - JAW(Zw)) < 0.8) & (tg != "tooth")
            base[m] = c["tongue"]
        # teeth: darker roots next to the gum
        to = tg == "tooth"
        if to.any():
            gum_u = (bone == "head") & (Yw > PAL(Zw) - 0.5)
            gum_l = (bone == "jaw") & (Yw < JAW(Zw) + 0.5)
            base[to & (gum_u | gum_l)] = c["tooth_root"]
            delta = np.where(to, np.maximum(delta, -0.08), delta)
        # eye: slit pupil + glint on the faces that look out of the orbit
        ey_ = (tg == "eye") & (ax == 0)
        if ey_.any():
            pupil = ey_ & (np.abs(Zw - (np.floor(ez) + 0.25)) < 0.2) & (np.abs(Yw - ey) < 0.9)
            ring = ey_ & ((np.abs(Zw - ez) > 0.7) | (np.abs(Yw - ey) > 0.7))
            base[ring] = base[ring] * 0.82
            base[pupil] = c["pupil"]
            glint = ey_ & (Zw > ez + 0.4) & (Yw > ey + 0.4)
            base[glint] = c["glint"]
            delta = np.where(ey_, 0.0, delta)
        rgb = hue_shift(base, delta)
        img[Vv:Vv + Hd, U:U + Wd, :3] = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
        img[Vv:Vv + Hd, U:U + Wd, 3] = 255
        rects.setdefault((bone, i), {})[face] = (U, Vv, Wd, Hd)
    dilate(img, padding)
    img[img[..., 3] == 0] = np.array(list(C(TREX["deep"]).astype(np.uint8)) + [255], np.uint8)
    return img, rects


def dilate(img, it=2):
    """skill dilate_uv_gutters, vectorised: grow opaque islands into the transparent gutters"""
    for _ in range(it):
        a = img[..., 3] > 0
        acc = np.zeros(img.shape[:2] + (3,), float)
        cnt = np.zeros(img.shape[:2], float)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                sa = np.roll(np.roll(a, dy, 0), dx, 1)
                sc = np.roll(np.roll(img[..., :3].astype(float), dy, 0), dx, 1)
                acc += sc * sa[..., None]
                cnt += sa
        grow = (~a) & (cnt > 0)
        img[grow, :3] = (acc[grow] / cnt[grow][:, None]).astype(np.uint8)
        img[grow, 3] = 255
