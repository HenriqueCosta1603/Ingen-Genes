"""InGen Genes 2.0.19 (test) - the T. rex as a continuous low-poly MESH rebuilt from the NEW reference (catalog19):
heavy upright body, deep chest, short thick neck, big boxy head with the mouth half open, huge thighs, thick shins,
long feet, small arms; separate parts per bone, a pixel-art skin unwrapped over it (paint_mesh19).

Visual direction of 03/12/2026: conventional 3D mesh with curves, diagonals, volumes and joints; pixel art applied
on the surface like a Minecraft skin; natural proportions, Cobblemon-like charm; not voxelised.

Generic builders (tube / limb / ellipsoid / spike / pack / mirror / ground) come from s18/mesh18; every shape here
comes from trex19 (measured on the catalog).  numpy only.  Coordinates: design px (x lateral + = animal's left,
Y up, Z forward), ground Y = 0."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "s18"))
import mesh18 as MK                       # noqa: E402  (generic mesh kit)
import trex19 as T                        # noqa: E402

TPX = MK.TPX
SLEEVE, SLEEVE_K = MK.SLEEVE, MK.SLEEVE_K
P, tube, limb, ellipsoid, spike, se, zs = MK.P, MK.tube, MK.limb, MK.ellipsoid, MK.spike, MK.se, MK.zs
N_TRUNK = 14


def zone(z):
    for z0, z1, nu, nd, tp in T.ZONES:
        if z0 <= z <= z1:
            return nu, nd, tp
    return T.HEAD_ZONE[2:]


def trunk_ring(z, N=N_TRUNK, sc=1.0, zone_of=None):
    nu, nd, tp = zone_of or zone(z)
    t, b = float(T.TOP(z)), float(T.BOT(z))
    c, h = (t + b) / 2, (t - b) / 2
    w = float(T.WID(z))
    out = []
    for k in range(N):
        u, v = se(2 * math.pi * k / N, nu, nd)
        W = w * (1 - tp * max(0.0, min(v, 1.0)))
        out.append([sc * u * W, c + sc * v * h, z])
    return np.array(out)


def _upper_line(z):
    return float(T.PAL(z)) if z >= T.MOUTH_Z0 else T.MOUTH_Y0


def _lower_line(z):
    return float(T.JAW(z)) if z >= T.MOUTH_Z0 else T.MOUTH_Y0


def head_ring(z, M=17, sc=1.0, lower=True, jaw_in=0.0):
    """open arc of the skull above the palate (lower=False: of the jaw below the jaw line); corners included"""
    nu, nd, tp = T.HEAD_ZONE[2:]
    t, b = float(T.TOP(z)), float(T.BOT(z))
    c, h = (t + b) / 2, (t - b) / 2
    w = max(float(T.WID(z)) - jaw_in, 0.6)
    ylim = _upper_line(z) if lower else _lower_line(z)
    vl = max(-0.98, min(0.98, (ylim - c) / h))
    n = nd if vl < 0 else nu
    pe = math.acos(math.copysign(abs(vl) ** (n / 2), vl))
    out = []
    for j in range(M):
        if lower:
            phi = pe - 2 * pe * j / (M - 1)
        else:
            phi = -pe - (2 * math.pi - 2 * pe) * j / (M - 1)
        u, v = se(phi, nu, nd)
        W = w * (1 - tp * max(0.0, min(v, 1.0)))
        out.append([u * W, c + v * h, z])
    out = np.array(out)
    out[0, 1] = out[-1, 1] = ylim
    if sc != 1.0:
        cc = np.array([0.0, (out[:, 1].max() + out[:, 1].min()) / 2, z])
        out = cc + (out - cc) * sc
    return out


def build_trunk(M):
    segs = [("tail_4", T.Z_TIP + 0.5, -54, "tail_3"), ("tail_3", -54, -45, "tail_2"), ("tail_2", -45, -35, "tail_1"),
            ("tail_1", -35, -24, "body"), ("body", -24, 12, None), ("neck_1", 12, 18, "body"),
            ("neck_2", 18, T.Z_HEAD, "neck_1")]
    for bone, z0, z1, parent in segs:
        step = 2.6 if bone == "body" else 2.2
        rings = [trunk_ring(z) for z in zs(z0, z1, step)]
        if bone.startswith("tail"):                    # sleeve at the +Z end, inside the parent
            rings.append(trunk_ring(z1 + SLEEVE, sc=SLEEVE_K, zone_of=zone(z1 - 0.01)))
            if bone == "tail_4":
                zt = T.Z_TIP
                cap0 = ("point", np.array([0.0, float(T.TOP(zt) + T.BOT(zt)) / 2, zt - 0.6]))
            else:
                cap0 = "flat"
            tube(M, bone, rings, "skin", bone, cap0=cap0, cap1="flat")
        elif bone.startswith("neck"):                  # sleeve at the -Z end
            rings.insert(0, trunk_ring(z0 - SLEEVE, sc=SLEEVE_K, zone_of=zone(z0 + 0.01)))
            tube(M, bone, rings, "skin", bone, cap0="flat", cap1="flat")
        else:
            tube(M, bone, rings, "skin", bone, cap0="flat", cap1="flat")


def _skull_x_line(z):
    r = head_ring(z, M=41)
    half = r[: len(r) // 2 + 1]
    ys, xs = half[:, 1], half[:, 0]
    o = np.argsort(ys)
    return ys[o], xs[o]


def build_head(M):
    z0, z1 = T.Z_HEAD, T.Z_SNOUT
    zh = [z0 - SLEEVE] + zs(z0, z1, 2.0) + [z1 + 0.8]
    rings = []
    for i, z in enumerate(zh):
        if i == 0:
            rings.append(head_ring(z0, sc=SLEEVE_K) - [0, 0, SLEEVE])
        elif z > z1:                                     # bevel ring: the blunt square snout front
            rings.append(head_ring(z1, sc=0.80) + [0, 0, z - z1])
        else:
            rings.append(head_ring(z))
    Mv = len(rings[0])
    idx = tube(M, "head", rings, "skin", "head", closed=False, mid=Mv // 2, cap0="flat", cap1="flat")
    pv = M.parts["head"]["v"]
    for j in range(len(rings) - 1):                     # palate strip between the two arc corners
        q = [idx[j][0], idx[j + 1][0], idx[j + 1][-1], idx[j][-1]]
        st = [(pv[i][2], pv[i][0]) for i in q]
        M.add_f("head", q, "palate", st, "palate", outward=np.array([0, -1.0, 0]))
    # jaw: arc under the chin + a raised gum / tongue block (red) between the lip lines
    zj = [z0 - SLEEVE] + zs(z0, z1, 2.0) + [z1 + 0.7]
    jr = []
    for i, z in enumerate(zj):
        zz = min(max(z, z0), z1)
        arc = head_ring(zz, M=13, lower=False, jaw_in=T.JAW_IN)
        yj = arc[0, 1]
        xin = max(abs(arc[0, 0]) - 2.0, 0.6)
        ytop = max(_upper_line(zz) - 0.15, yj + 0.3)
        blk = np.array([[xin, yj, zz], [xin, ytop, zz], [-xin, ytop, zz], [-xin, yj, zz]])
        ring = np.vstack([arc, blk])
        sc = SLEEVE_K if i == 0 else (0.84 if z > z1 else 1.0)
        cc = np.array([0.0, (ring[:, 1].max() + ring[:, 1].min()) / 2, zz])
        ring = cc + (ring - cc) * sc
        ring = ring + [0, 0, z - zz]
        jr.append(ring)
    tags = ["skin"] * 12 + ["lip", "mouth", "mouth", "mouth", "lip"]
    tube(M, "jaw", jr, "skin", "jaw", closed=True, seam=14, mid=6, cap0="flat", cap1="flat", tags=tags)
    # teeth: upper ones hang outside the lower jaw, lower ones rise inside; shorter where the mouth is nearly shut
    for z in np.arange(T.MOUTH_Z0 + 1.0, z1 - 0.6, 1.9):
        r = head_ring(float(z))
        gap = _upper_line(z) - _lower_line(z)
        ln = min(2.1 if 34 <= z <= 45 else 1.4, gap + 1.2)
        for sx in (1, -1):
            xc = sx * (abs(r[0, 0]) - 0.7)
            y0 = r[0, 1] + 0.25
            spike(M, "head", (xc, y0, z), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), 0.45,
                  (xc, y0 - ln - 0.25, z + 0.15), "tooth", "patch_tooth")
    for z in np.arange(T.MOUTH_Z0 + 2.0, z1 - 1.2, 1.9):
        r = head_ring(float(z), M=13, lower=False, jaw_in=T.JAW_IN)
        gap = _upper_line(z) - _lower_line(z)
        ln = min(1.8 if 35 <= z <= 45 else 1.2, gap + 0.6)
        for sx in (1, -1):
            xc = sx * (abs(r[0, 0]) - 0.65)
            y0 = r[0, 1] - 0.25
            spike(M, "jaw", (xc, y0, z), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), 0.42,
                  (xc, y0 + ln + 0.25, z + 0.1), "tooth", "patch_tooth")
    for x in (-1.5, -0.5, 0.5, 1.5):                         # premaxillary teeth in the square front
        y0 = float(T.PAL(z1 - 0.4)) + 0.25
        spike(M, "head", (x, y0, z1 + 0.2), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), 0.4,
              (x, y0 - 1.7, z1 + 0.35), "tooth", "patch_tooth")
    # face: brow ridge over the eye, postorbital boss behind it, lacrimal knob in front, jugal (cheek) flare
    ez, ey = T.EYE
    xe = float(np.interp(ey, *_skull_x_line(ez)))
    for sx in (1, -1):
        ellipsoid(M, "head", (sx * (xe - 0.15), ey + 1.7, ez + 0.3), (0.9, 0.75, 2.8), "brow", "brow")
        ellipsoid(M, "head", (sx * 4.8, 61.0, 30.2), (1.3, 0.9, 2.0), "brow", "boss")
        ellipsoid(M, "head", (sx * 4.0, 61.1, 37.6), (1.0, 0.7, 1.7), "brow", "horn")
        ellipsoid(M, "head", (sx * 7.4, 49.6, 28.4), (1.0, 2.1, 3.8), "skin", "cheek")


def build_limbs(M):
    L = P
    s = "l"
    limb(M, f"{s}_thigh", [L(10.0, -16.5, 41.5), L(10.9, -15.0, 33.0), L(10.6, -13.2, 26.5), L(9.5, -11.5, 21.5)],
         [4.0, 4.8, 4.4, 3.2], [8.0, 8.0, 6.6, 3.9], [8.0, 8.8, 7.2, 4.1], N=12, step=2.4)
    limb(M, f"{s}_shin", [L(9.4, -11.5, 21.5), L(8.4, -14.6, 14.5), L(7.4, -17.2, 8.0)],
         [3.6, 3.2, 2.9], [4.6, 3.8, 3.3], [5.4, 4.4, 3.4], N=10)
    limb(M, f"{s}_foot", [L(7.2, -17.2, 8.0), L(7.3, -14.8, 3.0)], [3.1, 2.9], [3.3, 3.0], N=8)
    limb(M, f"{s}_toe", [L(7.3, -16.0, 2.0), L(7.3, -9.8, 1.9), L(7.3, -6.6, 1.6)], [2.2, 2.0, 1.6],
         [2.1, 2.0, 1.6], N=8, island="toe_mid")
    for xa, xb, isl in ((5.6, 3.9, "toe_in"), (9.0, 10.7, "toe_out")):
        limb(M, f"{s}_toe", [L(xa, -15.5, 1.8), L(xb, -9.6, 1.6)], [1.7, 1.4], [1.8, 1.5], N=6, island=isl)
    for a, b, w in (((7.3, -6.9, 1.4), (7.3, -3.8, 0.4), 0.9), ((3.9, -9.8, 1.2), (3.4, -7.2, 0.35), 0.8),
                    ((10.7, -9.8, 1.2), (11.2, -7.2, 0.35), 0.8)):
        spike(M, f"{s}_claw", L(*a), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), w, L(*b), "claw", "patch_claw")
    spike(M, f"{s}_foot", L(5.6, -18.4, 5.0), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), 0.55,
          L(4.9, -19.6, 3.2), "claw", "patch_claw")
    # arms: upper arm, forearm, palm, two fingers with claws, hanging under the chest
    limb(M, f"{s}_arm", [L(9.6, 5.0, 34.0), L(10.6, 3.8, 26.4)], [2.1, 1.8], [2.3, 1.8], [2.1, 1.7], N=8)
    limb(M, f"{s}_forearm", [L(10.6, 3.8, 26.4), L(10.3, 6.8, 22.6)], [1.8, 1.5], [1.7, 1.4], N=8)
    limb(M, f"{s}_hand", [L(10.3, 6.8, 22.6), L(10.2, 7.7, 21.4)], [1.5, 1.3], [1.3, 1.1], N=6)
    for xo in (9.6, 10.8):
        limb(M, f"{s}_hand", [L(xo, 7.4, 21.8), L(xo, 8.4, 19.9)], [0.6, 0.55], [0.6, 0.55], N=4,
             island=f"finger{xo}", cap1="flat")
        spike(M, f"{s}_hand", L(xo, 8.4, 20.0), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), 0.42,
              L(xo, 9.1, 18.3), "claw", "patch_claw")


def build():
    M = MK.Mesh()
    build_trunk(M)
    build_head(M)
    build_limbs(M)
    MK.mirror_left(M)
    MK.ground(M)
    MK.pack(M)
    M.bones = T.all_bones()
    return M


stats = MK.stats

if __name__ == "__main__":
    import time
    t = time.time()
    m = build()
    print(stats(m), f"{time.time() - t:.2f}s")
