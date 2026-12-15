"""InGen Genes 2.0.19 (test) - pixel-art skin for the mesh T. rex (mesh19), designed from the NEW reference (catalog19).

Skill blender-mc-texturing, mesh-native (no voxel grid from the old model):
  * pattern in 1 px pixel blocks: every 2 x 2 texel cell (= 1 design px on the surface, 32 px / block atlas) takes
    ONE colour, chosen from the cell's 3D position, so patterns run across seams and bones and stay crisp;
  * catalog look: dark brown back with ragged caramel / ochre blotches, pale pinkish belly and throat with dark
    horizontal skin folds, caramel bands across the tail, tan thighs with dark patches, dark brown shins and feet,
    boxy head dark on top with a dark mask through the eye, pale band along the upper jaw, pale lower jaw, dark lips,
    yellow eye with slit pupil and glint, red mouth, white teeth, pale claws;
  * baked light per cell: tops lighter, undersides darker, ambient occlusion from the model's own solid (armpits,
    under the jaw, between the legs), every shift hue-shifted (shadows cooler, lights warmer) and quantised;
  * gradient patches for teeth and claws; 3-px gutter dilation.  numpy only (runs inside Blender)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "s18"))
import paint_mesh18 as PM                 # noqa: E402  (UV rasteriser)
import paint18 as P18                     # noqa: E402  (hue shift, dilation)
import vox18 as V                         # noqa: E402  (noise)
import trex19 as T                        # noqa: E402

PAL19 = dict(deep="#2d1f1a", dark="#583b2d", brown="#6f4c3a", caramel="#9c6440", ochre="#bd8a58", tan="#a98166",
             light="#c9a28a", cream="#dcc1a9", fold="#8f6c5a", leg="#4b3328", leg_hi="#77543f", foot="#392922",
             claw="#8d7765", claw_tip="#efe4cf", tooth="#f2ead8", tooth_root="#c4ae92", palate="#8f2d27",
             tongue="#ad4b43", gum="#7a2622", iris="#f2b832", pupil="#1a1210", glint="#fcf4e0", lip="#3a2620")


def C(h):
    return P18.C(h)


def solid_occupancy(pos, bones, pad=4):
    """1-px solid of the model from the texel samples (shell + inside, both sides), for the painted AO"""
    allp = [pos]
    left = np.array([b.startswith("l_") for b in bones])
    if left.any():
        allp.append(pos[left] * np.array([-1.0, 1.0, 1.0]))
    A = np.concatenate(allp)
    o = np.floor(A.min(0)) - pad
    n = (np.ceil(A.max(0)) + pad - o).astype(int) + 1
    shell = np.zeros(n, bool)
    i = np.floor(A - o).astype(int)
    shell[i[:, 0], i[:, 1], i[:, 2]] = True
    bar = shell.copy()                                        # close sampling gaps before the flood fill
    for ax in range(3):
        bar |= np.roll(shell, 1, ax) & np.roll(shell, -1, ax)
    out = np.zeros(n, bool)
    out[0], out[-1], out[:, 0], out[:, -1], out[:, :, 0], out[:, :, -1] = (True,) * 6
    out &= ~bar
    while True:
        g = out.copy()
        for ax in range(3):
            g |= np.roll(out, 1, ax) | np.roll(out, -1, ax)
        g &= ~bar
        if g.sum() == out.sum():
            break
        out = g
    return ~out, o


def box_mean(occ, r=2):
    occ = occ.astype(np.float32)
    p = np.pad(occ, r + 1)
    S = p.cumsum(0).cumsum(1).cumsum(2)
    k = 2 * r + 1
    n = occ.shape

    def s(a, b, c):
        return S[a:a + n[0], b:b + n[1], c:c + n[2]]
    tot = (s(k, k, k) - s(0, k, k) - s(k, 0, k) - s(k, k, 0) + s(0, 0, k) + s(0, k, 0) + s(k, 0, 0) - s(0, 0, 0))
    return tot / float(k ** 3)


def cell_colours(c, X, Y, Z, n, bone, tag, seed):
    """one base colour per cell (pixel block) from its 3D position"""
    A = np.stack([X, Y, Z * 0.85], -1)
    nb = V.fbm(A, 5.5, seed + 1, q=0)          # big blotches
    nm = V.fbm(A, 2.6, seed + 2, q=0)          # ragged edges
    ns = V.fbm(A, 1.3, seed + 3, q=0)          # specks
    nw = V.fbm(A * np.array([0.5, 1.0, 0.5]), 3.0, seed + 4, q=0)
    tb, bb = T.TOP(Z), T.BOT(Z)
    v = (Y - (tb + bb) / 2) / np.maximum((tb - bb) / 2, 0.5)
    out = np.zeros(X.shape + (3,))
    trunk = np.isin(bone, ("body", "neck_1", "neck_2", "tail_1", "tail_2", "tail_3", "tail_4"))
    tail = np.char.startswith(bone.astype(str), "tail")

    # ---- trunk: countershading with a ragged edge, folds on the belly / throat, blotched back, banded tail
    vb = -0.20 + (nm - 0.5) * 0.55 + np.where(tail, 0.12, 0.0)
    col = np.where((v > vb)[:, None], c["dark"], c["light"])
    edge = (v > vb) & (v < vb + 0.30)
    col = np.where((edge & (nm > 0.45))[:, None], c["caramel"], col)
    col = np.where((edge & (nm <= 0.45) & (v < vb + 0.12))[:, None], c["tan"], col)
    back = v > vb + 0.25
    col = np.where((back & (nb > 0.60))[:, None], c["caramel"], col)
    col = np.where((back & (nb > 0.60) & (ns > 0.64))[:, None], c["ochre"], col)
    col = np.where((back & (nb < 0.36) & (ns < 0.42))[:, None], c["deep"], col)
    col = np.where((back & (nb >= 0.36) & (nb <= 0.57) & (ns > 0.74))[:, None], c["brown"], col)
    belly = v <= vb
    fold = (((Y + 0.7 * np.sin(Z * 0.33)) % 2.7) < 0.75) & (nw > 0.38) & (Z > -26)
    col = np.where((belly & fold & (v < vb - 0.08))[:, None], c["fold"], col)
    col = np.where((belly & (v < -0.75) & ~fold)[:, None], c["cream"], col)
    col = np.where((belly & tail & (v > -0.6))[:, None], c["tan"], col)
    ph = (Z * 0.20 + v * 0.30 + (nm - 0.5) * 0.55) % 1.0
    band = tail & (v > vb + 0.05) & (ph < 0.36)
    col = np.where(band[:, None], c["caramel"], col)
    col = np.where((band & (ph > 0.06) & (ph < 0.20) & (v > 0.2))[:, None], c["ochre"], col)
    col = np.where((tail & (v > 0.86))[:, None], c["dark"], col)
    out[trunk] = col[trunk]

    # ---- head: dark crown with caramel patches, dark mask through the eye, pale upper-jaw band, pale lower jaw
    hd = bone == "head"
    ez, ey = T.EYE
    pal = T.PAL(np.maximum(Z, T.MOUTH_Z0))
    band_top = 54.2 + (nm - 0.5) * 1.4 - np.clip(Z - 42, 0, 10) * 0.10
    hc = np.where((Y > band_top)[:, None], c["dark"], c["light"])
    hc = np.where(((Y > band_top) & (nb > 0.58))[:, None], c["caramel"], hc)
    hc = np.where(((Y > band_top) & (nb > 0.58) & (ns > 0.62))[:, None], c["ochre"], hc)
    hc = np.where(((Y <= band_top) & (Y > band_top - 1.2) & (nm > 0.5))[:, None], c["tan"], hc)
    stripe = (np.abs(Y - (ey - 0.3)) < 1.2 + (nm - 0.5) * 0.8) & (Z > ez - 6.5) & (Z < ez - 1.0)
    hc = np.where((stripe & (np.abs(n[:, 0]) > 0.35))[:, None], c["deep"] * 0.5 + c["dark"] * 0.5, hc)
    hc = np.where(((Z < T.Z_HEAD + 3.5) & (Y < 53) & (nm > 0.4))[:, None], c["tan"], hc)
    hc = np.where(((Y < pal + 0.9) & (Z >= T.MOUTH_Z0 - 0.5))[:, None], c["lip"], hc)
    br = tag == "brow"
    hc = np.where(br[:, None], np.where((n[:, 1] > 0.55)[:, None], c["brown"], c["dark"]), hc)
    out[hd] = hc[hd]
    jw = bone == "jaw"
    jaw_top = T.JAW(np.maximum(Z, T.MOUTH_Z0))
    jc = np.where((Y < 44.6 + (nm - 0.5))[:, None], c["cream"], c["light"])
    jc = np.where(((Y > jaw_top - 1.6) & (nm > 0.42))[:, None], c["tan"], jc)
    jc = np.where(((ns > 0.72) & (Y > 44))[:, None], c["brown"], jc)
    jc = np.where(((Z < T.MOUTH_Z0 + 1) & (Y > 46.5))[:, None], c["tan"], jc)
    out[jw] = jc[jw]

    # ---- legs and arms
    b2 = np.array([b[2:] if b[:2] in ("l_", "r_") else b for b in bone.astype(str)])
    th = b2 == "thigh"
    lc = np.where((nb > 0.58)[:, None], c["dark"], c["tan"])
    lc = np.where(((nb > 0.52) & (nb <= 0.58))[:, None], c["caramel"], lc)
    lc = np.where(((Y > 42.0) & (nm > 0.4))[:, None], c["dark"], lc)
    lc = np.where(((n[:, 0] * np.sign(X + 1e-6) < -0.4) & (Y < 34))[:, None], c["brown"], lc)
    lc = np.where(((Y < 25) & (nm > 0.45))[:, None], c["brown"], lc)
    out[th] = lc[th]
    sh = b2 == "shin"
    front = n[:, 2] > 0.45
    sc = np.where((front & (nm > 0.42))[:, None], c["leg_hi"], c["leg"])
    sc = np.where(((ns > 0.68) & ~front)[:, None], c["brown"], sc)
    sc = np.where((Y > 18.5)[:, None], np.where((nb > 0.5)[:, None], c["dark"], c["brown"]), sc)
    out[sh] = sc[sh]
    ft = np.isin(b2, ("foot", "toe"))
    fc = np.where(((n[:, 1] > 0.5) & (ns > 0.6))[:, None], c["leg"], c["foot"])
    fc = np.where(((b2 == "foot") & (n[:, 2] > 0.5) & (nm > 0.5))[:, None], c["leg_hi"], fc)
    out[ft] = fc[ft]
    ar = np.isin(b2, ("arm", "forearm"))
    ac = np.where((nb > 0.55)[:, None], c["brown"], c["tan"])
    ac = np.where((n[:, 1] < -0.5)[:, None], c["light"], ac)
    out[ar] = ac[ar]
    out[b2 == "hand"] = c["leg_hi"]
    return out


def paint(M, seed=1234):
    W, H = M.atlas
    img = np.zeros((H, W, 4), np.uint8)
    c = {k: C(v) for k, v in PAL19.items()}
    U, Vv, pos, nrm, tag, bone = PM.raster(M)
    # ---- AO from the model's own solid
    solid, o = solid_occupancy(pos, bone)
    occ = box_mean(solid, 2)
    lim = np.array(occ.shape) - 1
    j = np.clip(np.floor(pos + nrm * 1.7 - o).astype(int), 0, lim)
    ao = np.clip((occ[j[:, 0], j[:, 1], j[:, 2]] - 0.18) / 0.32, 0, 1)

    # ---- pixel cells: 2 x 2 texels share one colour and one light value
    key = (U // 2).astype(np.int64) * 100003 + (Vv // 2) + np.searchsorted(np.unique(bone), bone) * 10 ** 9
    uk, inv = np.unique(key, return_inverse=True)
    cnt = np.bincount(inv).astype(float)
    cp = np.stack([np.bincount(inv, pos[:, k]) for k in range(3)], -1) / cnt[:, None]
    cn = np.stack([np.bincount(inv, nrm[:, k]) for k in range(3)], -1)
    cn /= np.linalg.norm(cn, axis=1, keepdims=True) + 1e-9
    first = np.zeros(len(uk), int)
    first[inv[::-1]] = np.arange(len(inv))[::-1]
    cbone, ctag = bone[first], tag[first]
    base_c = cell_colours(c, cp[:, 0], cp[:, 1], cp[:, 2], cn, cbone, ctag, seed)
    cao = np.bincount(inv, ao) / cnt
    up = cn[:, 1]
    sh_c = 0.065 * np.clip(up, 0, 1) - 0.15 * np.clip(-up, 0, 1) - 0.03 * (1 - np.abs(up)) - 0.17 * cao
    grain = V.cellhash(cp[:, 0] * 3 + cp[:, 2], cp[:, 1] * 2 + cp[:, 2] * 0.5, seed + 9)
    sh_c += (grain - 0.5) * 0.045
    base = base_c[inv].copy()
    sh = sh_c[inv].copy()
    X, Y, Z = pos[:, 0], pos[:, 1], pos[:, 2]

    # ---- eye (per texel): dark socket, yellow iris (lower half darker), slit pupil, glint; nostril
    ez, ey = T.EYE
    hd = (bone == "head") & (np.abs(nrm[:, 0]) > 0.3) & (tag == "skin")
    de = np.hypot(Z - ez, (Y - ey) * 1.1)
    base[hd & (de < 1.9)] = c["deep"]
    iris = hd & (de < 1.2)
    base[iris] = np.where((Y[iris] < ey - 0.3)[:, None], c["iris"] * 0.80, c["iris"])
    base[iris & (np.abs(Z - ez) < 0.3) & (np.abs(Y - ey) < 1.05)] = c["pupil"]
    base[iris & (np.hypot(Z - (ez + 0.55), Y - (ey + 0.5)) < 0.34)] = c["glint"]
    sh[iris] = 0.0
    nz, ny = T.NOSTRIL
    base[hd & (np.hypot(Z - nz, (Y - ny) * 1.3) < 0.8)] = c["deep"]

    # ---- mouth: palate with ridges, gum sides and tongue top on the jaw block, dark lips
    pa = tag == "palate"
    base[pa] = np.where(((Z[pa] * 0.7) % 1.0 < 0.3)[:, None], c["palate"] * 0.82, c["palate"])
    sh[pa] = -0.06
    mo = tag == "mouth"
    base[mo] = np.where((nrm[mo, 1] > 0.5)[:, None], c["tongue"], c["gum"])
    sh[mo] = np.where(nrm[mo, 1] > 0.5, -0.01, -0.08)
    base[tag == "lip"] = c["lip"]

    sh = np.round(sh / 0.045) * 0.045
    rgb = P18.hue_shift(base, sh)
    img[Vv, U, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    img[Vv, U, 3] = 255

    # ---- gradient patches (base -> tip along U)
    for k, a, b in (("patch_tooth", c["tooth_root"], c["tooth"]), ("patch_claw", c["claw"], c["claw_tip"])):
        if k not in M.place:
            continue
        (U0, V0), (w, h) = M.place[k]
        tt = (np.arange(w) + 0.5) / w
        row = a[None] * (1 - tt[:, None]) + b[None] * tt[:, None]
        img[V0:V0 + h, U0:U0 + w, :3] = np.clip(row[None], 0, 255).astype(np.uint8)
        img[V0:V0 + h, U0:U0 + w, 3] = 255
    P18.dilate(img, 3)
    return img
