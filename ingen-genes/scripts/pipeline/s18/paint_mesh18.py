"""InGen Genes 2.0.18 (test) - pixel-art skin for the mesh T. rex (mesh18), painted per texel from its 3D position
(blender-mc-texturing step 2: projection in 3D space, so the pattern runs across seams and bones).

Base colours come from the approved voxel paint (paint18.voxel_colours on the trex18 grid: countershading, saddle,
tail bands, throat folds, head mask, lips, limbs), sampled at the voxel under each texel, so the pattern keeps its
1-px pixel-art blocks.  On top: hue-shifted shading (skill ramp: shadows cooler, lights warmer) quantised in steps,
painted AO from the voxel occupancy (armpits, under the jaw, between the legs), the eye (socket, amber iris, slit
pupil, glint), nostril, red palate / tongue, and gradient patches for teeth, claws and scutes.  numpy only."""
import numpy as np

import trex18 as T
import paint18 as P18

SKIN_TAGS = ("body", "tail", "neck", "scute", "head", "brow", "jaw", "thigh", "shin", "foot", "toe", "arm", "hand")


def colour_volume(g, spec, grow=4):
    col = P18.voxel_colours(g, spec)
    tags = np.array(g.tags)
    f = g.filled() & np.isin(tags[g.tag], SKIN_TAGS)
    have = f.copy()
    for _ in range(grow):                                   # spread colours a few voxels outwards
        add = np.zeros_like(have)
        for ax in range(3):
            for d in (1, -1):
                sh = np.roll(have, d, ax)
                sc = np.roll(col, d, ax)
                m = sh & ~have & ~add
                col[m] = sc[m]
                add |= m
        have |= add
    return col, have


def box_occupancy(g, r=2):
    occ = g.filled().astype(np.float32)
    p = np.pad(occ, r + 1)
    S = p.cumsum(0).cumsum(1).cumsum(2)
    k = 2 * r + 1
    n = occ.shape
    def s(a, b, c):
        return S[a:a + n[0], b:b + n[1], c:c + n[2]]
    tot = (s(k, k, k) - s(0, k, k) - s(k, 0, k) - s(k, k, 0) + s(0, 0, k) + s(0, k, 0) + s(k, 0, 0) - s(0, 0, 0))
    return tot / float(k ** 3)


def raster(M):
    """texel samples of every face (mirrored parts share the left islands and are skipped)"""
    U, Vv, Pp, Nn, tg, bn = [], [], [], [], [], []
    for b, pr in M.parts.items():
        if b in M.mirror:
            continue
        verts = pr["v"]
        for (idx, isl, st, tag, _), uv in zip(pr["f"], M.uv[b]):
            if M.islands[isl]["fixed"]:
                continue
            pts = np.array([verts[i] for i in idx])
            uvs = np.array(uv)
            nrm = np.zeros(3)
            for i in range(len(pts)):
                a, c = pts[i], pts[(i + 1) % len(pts)]
                nrm += np.array([(a[1] - c[1]) * (a[2] + c[2]), (a[2] - c[2]) * (a[0] + c[0]),
                                 (a[0] - c[0]) * (a[1] + c[1])])
            nrm /= np.linalg.norm(nrm) + 1e-12
            for t in range(1, len(pts) - 1):
                tri = [0, t, t + 1]
                A = uvs[tri]
                x0, y0 = np.floor(A.min(0)).astype(int)
                x1, y1 = np.ceil(A.max(0)).astype(int)
                xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                xs, ys = xs.ravel(), ys.ravel()
                (ax, ay), (bx, by), (cx, cy) = A
                den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
                if abs(den) < 1e-9:
                    continue
                w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
                w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
                w2 = 1 - w0 - w1
                ins = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
                if not ins.any():
                    continue
                Pt = pts[tri]
                pos = w0[ins, None] * Pt[0] + w1[ins, None] * Pt[1] + w2[ins, None] * Pt[2]
                U.append(np.floor(xs[ins]).astype(int))
                Vv.append(np.floor(ys[ins]).astype(int))
                Pp.append(pos)
                Nn.append(np.repeat(nrm[None], ins.sum(), 0))
                tg += [tag] * int(ins.sum())
                bn += [b] * int(ins.sum())
    return (np.concatenate(U), np.concatenate(Vv), np.concatenate(Pp), np.concatenate(Nn), np.array(tg),
            np.array(bn))


def paint(M, g, spec, seed=1234):
    W, H = M.atlas
    img = np.zeros((H, W, 4), np.uint8)
    c = {k: P18.C(v) for k, v in P18.TREX.items()}
    U, Vv, pos, nrm, tag, bone = raster(M)
    vol, have = colour_volume(g, spec)
    occ = box_occupancy(g)
    o = np.array([g.ox, g.oy, g.oz])
    lim = np.array(vol.shape[:3]) - 1

    def vidx(p):
        return np.clip(np.floor((p - o) / g.vs).astype(int), 0, lim)

    i = vidx(pos - nrm * 0.7)
    base = vol[i[:, 0], i[:, 1], i[:, 2]].astype(float)
    miss = ~have[i[:, 0], i[:, 1], i[:, 2]]
    base[miss] = c["tan"]
    j = vidx(pos + nrm * 1.6)
    ao = np.clip((occ[j[:, 0], j[:, 1], j[:, 2]] - 0.22) / 0.30, 0, 1)
    up = nrm[:, 1]
    sh = 0.07 * np.clip(up, 0, 1) - 0.15 * np.clip(-up, 0, 1) - 0.03 * (1 - np.abs(up)) - 0.17 * ao
    X, Y, Z = pos[:, 0], pos[:, 1], pos[:, 2]

    # eye: dark socket, amber iris (lower half a touch darker), slit pupil, one-texel glint; nostril
    ez, ey = T.EYE
    hd = (bone == "head") & (np.abs(nrm[:, 0]) > 0.3) & (tag == "skin")
    de = np.hypot(Z - ez, (Y - ey) * 1.1)
    base[hd & (de < 2.0)] = c["deep"]
    iris = hd & (de < 1.15)
    base[iris] = np.where((Y[iris] < ey - 0.25)[:, None], c["iris"] * 0.82, c["iris"])
    base[iris & (np.abs(Z - ez) < 0.28) & (np.abs(Y - ey) < 0.95)] = c["pupil"]
    base[iris & (np.hypot(Z - (ez + 0.5), Y - (ey + 0.45)) < 0.32)] = c["glint"]
    sh[iris] = 0.0
    nz, ny = T.NOSTRIL
    base[hd & (np.hypot(Z - nz, Y - ny) < 0.75)] = c["deep"]

    # mouth: palate with ridges, gum / tongue block, lips
    pa = tag == "palate"
    base[pa] = np.where(((Z[pa] * 0.7) % 1.0 < 0.3)[:, None], c["palate"] * 0.82, c["palate"])
    sh[pa] = -0.08
    mo = tag == "mouth"
    base[mo] = np.where((nrm[mo, 1] > 0.5)[:, None], c["tongue"], c["palate"] * 0.78)
    sh[mo] = np.where(nrm[mo, 1] > 0.5, -0.02, -0.10)
    base[tag == "lip"] = c["lip"]

    sh = np.round(sh / 0.045) * 0.045
    rgb = P18.hue_shift(base, sh)
    img[Vv, U, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    img[Vv, U, 3] = 255

    # gradient patches (base -> tip along U)
    for key, a, b in (("patch_tooth", c["tooth_root"], c["tooth"]), ("patch_claw", c["claw"], c["claw_tip"]),
                      ("patch_scute", c["deep"], c["dark"] * 1.15)):
        if key not in M.place:
            continue
        (U0, V0), (w, h) = M.place[key]
        tt = (np.arange(w) + 0.5) / w
        row = a[None] * (1 - tt[:, None]) + b[None] * tt[:, None]
        img[V0:V0 + h, U0:U0 + w, :3] = np.clip(row[None], 0, 255).astype(np.uint8)
        img[V0:V0 + h, U0:U0 + w, 3] = 255
    P18.dilate(img, 3)
    return img
