"""InGen Genes 2.0.18 (test) - the T. rex as a continuous low-poly MESH (no voxels): curves, diagonal limbs, separate
parts per bone (jaw, neck, tail, legs, arms), a pixel-art skin unwrapped over it (paint_mesh18).

Visual direction of 03/12/2026: conventional 3D mesh with curves, diagonals, volumes and joints; pixel art applied
on the surface like a Minecraft skin; natural proportions, Cobblemon-like charm; separate parts where needed.

The shapes reuse the measured profiles of trex18 (side mask of the sheet: TOP / BOT / WID along the body, palate and
jaw lines, eye, leg and arm stations).  numpy only.  Coordinates: design px, (x lateral + = animal's left, Y up,
Z forward), ground Y = 0.  build() returns a Mesh with per-bone vertices / faces, per-corner UVs in texels of a
power-of-two atlas, a tag per face for the painter, and the bone list."""
import math

import numpy as np

import trex18 as T
import vox18 as V

TPX = 2                      # texels per design px (32 px / block, the blender-mc-texturing default for big mobs)
SLEEVE = 1.3                 # a child part starts this far inside its parent, shrunk, so joints never open
SLEEVE_K = 0.9


def P(x, Z, Y):
    """trex18 stations are (x, Z, Y); the mesh works in (x, Y, Z)"""
    return np.array([x, Y, Z], float)


class Mesh:
    def __init__(self):
        self.parts = {}                        # bone -> dict(v=[xyz], f=[(idx tuple, island, [(s, t)], tag, [p])])
        self.islands = {}                      # key -> dict(fixed=(w, h) texels or None)
        self.mirror = {}                       # right bone -> left bone (shares UV islands)

    def part(self, bone):
        return self.parts.setdefault(bone, dict(v=[], f=[]))

    def add_v(self, bone, p):
        pr = self.part(bone)
        pr["v"].append(np.asarray(p, float))
        return len(pr["v"]) - 1

    def add_f(self, bone, idx, island, st, tag, prm=None, outward=None):
        """st: per-corner island coords in design px (s along, t across) or texels for fixed patches"""
        pr = self.part(bone)
        idx, st = list(idx), list(st)
        prm = list(prm) if prm is not None else [0.0] * len(idx)
        if outward is not None:
            pts = [pr["v"][i] for i in idx]
            n = newell(pts)
            if np.dot(n, outward) < 0:
                idx.reverse()
                st.reverse()
                prm.reverse()
        self.islands.setdefault(island, dict(fixed=None))
        pr["f"].append((tuple(idx), island, st, tag, prm))


def newell(pts):
    n = np.zeros(3)
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n += np.array([(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])])
    return n


def _arc(ring, closed):
    seg = np.linalg.norm(np.diff(np.vstack([ring, ring[:1]]) if closed else ring, axis=0), axis=1)
    return np.concatenate([[0.0], np.cumsum(seg)])


# ----------------------------------------------------------------------------------------------- tube builder
def tube(M, bone, rings, tag, island, closed=True, seam=None, mid=0, cap0=None, cap1=None, tags=None):
    """quads between consecutive rings (list of (N, 3) arrays, same N).  UV island: s = length along each meridian,
    t = arc length around the ring measured from vertex `mid` (seam at vertex `seam` for closed rings, the open ends
    for open rings).  cap0 / cap1: None | 'flat' | ('point', xyz) | ('dome', depth).  tags: optional per-edge tag
    list (len N for closed rings, N-1 for open) overriding `tag`."""
    R = [np.asarray(r, float) for r in rings]
    N = len(R[0])
    nseg = N if closed else N - 1
    seam = N // 2 if seam is None else seam
    idx = [[M.add_v(bone, p) for p in r] for r in R]
    ctr = [r.mean(0) for r in R]
    # t (around): unwrapped from the seam (closed) or the first vertex (open), zero at vertex `mid`
    tt = []
    for r in R:
        if closed:
            order = [(seam + q) % N for q in range(N + 1)]
            a = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(r[order], axis=0), axis=1))])
            tt.append(a - a[(mid - seam) % N])
        else:
            a = _arc(r, False)
            tt.append(a - a[mid])
    # s (along) per meridian
    s = np.zeros((len(R), N))
    for j in range(1, len(R)):
        s[j] = s[j - 1] + np.linalg.norm(R[j] - R[j - 1], axis=1)

    def tq(j, k):
        """t of the two ends of edge k (k -> k + 1) on ring j"""
        if closed:
            q = (k - seam) % N
            return tt[j][q], tt[j][q + 1]
        return tt[j][k], tt[j][k + 1]

    for j in range(len(R) - 1):
        out_c = (ctr[j] + ctr[j + 1]) / 2
        for k in range(nseg):
            k1 = (k + 1) % N
            t0, t1 = tq(j, k)
            t0b, t1b = tq(j + 1, k)
            q = [idx[j][k], idx[j][k1], idx[j + 1][k1], idx[j + 1][k]]
            st = [(s[j][k], t0), (s[j][k1], t1), (s[j + 1][k1], t1b), (s[j + 1][k], t0b)]
            c = sum(M.parts[bone]["v"][i] for i in q) / 4
            tg = tags[k] if tags is not None else tag
            M.add_f(bone, q, island, st, tg, outward=c - out_c)
    for end, cap in ((0, cap0), (len(R) - 1, cap1)):
        if cap is None:
            continue
        r, ii = R[end], idx[end]
        c = r.mean(0)
        nrm = newell(list(r))
        nrm = nrm / (np.linalg.norm(nrm) + 1e-9)
        other = R[1] if end == 0 else R[-2]
        if np.dot(nrm, c - other.mean(0)) < 0:
            nrm = -nrm
        if isinstance(cap, tuple) and cap[0] == "point":
            tip = M.add_v(bone, cap[1])
            sl = s[end] + (np.linalg.norm(np.asarray(cap[1]) - r, axis=1) * (1 if end else -1))
            for k in range(nseg):
                k1 = (k + 1) % N
                t0, t1 = tq(end, k)
                st = [(s[end][k], t0), (s[end][k1], t1), (float(np.mean(sl)), (t0 + t1) / 2)]
                M.add_f(bone, [ii[k], ii[k1], tip], island, st, tag, outward=nrm)
            continue
        depth = cap[1] if isinstance(cap, tuple) else 0.0
        cv = M.add_v(bone, c + nrm * depth)
        e1 = r[0] - c
        e1 = e1 - nrm * np.dot(e1, nrm)
        e1 /= np.linalg.norm(e1) + 1e-9
        e2 = np.cross(nrm, e1)
        ck = f"{island}/cap{end}"
        for k in range(nseg if closed else N):
            k1 = (k + 1) % N
            pa, pb = r[k], r[k1]
            st = [(float(np.dot(pa - c, e1)), float(np.dot(pa - c, e2))),
                  (float(np.dot(pb - c, e1)), float(np.dot(pb - c, e2))), (0.0, 0.0)]
            M.add_f(bone, [ii[k], ii[k1], cv], ck, st, tag, outward=nrm)
    return idx


def ring_frame(t):
    """lateral (+x) and normal ('forward' for a downward limb, 'up' for a forward tube) for a tangent t (x, Y, Z)"""
    t = t / np.linalg.norm(t)
    n = np.array([0.0, t[2], -t[1]])
    if np.linalg.norm(n) < 1e-6:
        n = np.array([0.0, 0.0, 1.0])
    lat = np.cross(n, t)
    lat /= np.linalg.norm(lat)
    n = np.cross(t, lat)
    return lat, n


def limb(M, bone, pts, a, f, k=None, N=8, tag="skin", island=None, cap0="round", cap1="round", ex=2.2, step=2.4,
         offset=None):
    """tube along stations pts (x, Y, Z) with radii a (lateral), f (front / +normal), k (back); extra rings so the
    spacing is <= step; rounded ends ('round'), flat, or ('point', xyz)"""
    pts = [np.asarray(p, float) for p in pts]
    a, f = np.asarray(a, float), np.asarray(f, float)
    k = np.asarray(k if k is not None else f, float)
    off = math.pi / N if offset is None else offset
    st_p, st_a, st_f, st_k = [], [], [], []
    for i in range(len(pts) - 1):
        L = np.linalg.norm(pts[i + 1] - pts[i])
        m = max(1, int(math.ceil(L / step)))
        for j in range(m):
            u = j / m
            st_p.append(pts[i] * (1 - u) + pts[i + 1] * u)
            st_a.append(a[i] * (1 - u) + a[i + 1] * u)
            st_f.append(f[i] * (1 - u) + f[i + 1] * u)
            st_k.append(k[i] * (1 - u) + k[i + 1] * u)
    st_p.append(pts[-1]); st_a.append(a[-1]); st_f.append(f[-1]); st_k.append(k[-1])
    tans = []
    for i in range(len(st_p)):
        t = st_p[min(i + 1, len(st_p) - 1)] - st_p[max(i - 1, 0)]
        tans.append(t / np.linalg.norm(t))

    def ring(c, t, aa, ff, kk, sc=1.0):
        lat, n = ring_frame(t)
        out = []
        for j in range(N):
            psi = off + 2 * math.pi * j / N
            cs, sn = math.cos(psi), math.sin(psi)
            r = ff if cs > 0 else kk
            cu = math.copysign(abs(cs) ** (2 / ex), cs)
            su = math.copysign(abs(sn) ** (2 / ex), sn)
            out.append(c + sc * (n * r * cu + lat * aa * su))
        return np.array(out)

    rings = [ring(c, t, aa, ff, kk) for c, t, aa, ff, kk in zip(st_p, tans, st_a, st_f, st_k)]
    caps = []
    for end, cap in ((0, cap0), (1, cap1)):
        if cap == "round":
            i = 0 if end == 0 else -1
            t = tans[i] * (-1 if end == 0 else 1)
            r0 = (st_f[i] + st_k[i]) / 2
            extra = ring(st_p[i] + t * r0 * 0.45, tans[i], st_a[i], st_f[i], st_k[i], 0.7)
            if end == 0:
                rings.insert(0, extra)
            else:
                rings.append(extra)
            caps.append(("dome", r0 * 0.2))
        else:
            caps.append(cap)
    return tube(M, bone, rings, tag, island or bone, closed=True, seam=N // 2, mid=0, cap0=caps[0], cap1=caps[1])


def ellipsoid(M, bone, c, rad, tag, island, N=6, rings=4):
    """low-poly ellipsoid along Z (rad = x, Y, Z half-sizes)"""
    c = np.asarray(c, float)
    R = []
    for i in range(1, rings + 1):
        th = math.pi * i / (rings + 1)
        z = -math.cos(th) * rad[2]
        rr = math.sin(th)
        R.append(np.array([[c[0] + rad[0] * rr * math.sin(2 * math.pi * j / N), c[1] + rad[1] * rr *
                            math.cos(2 * math.pi * j / N), c[2] + z] for j in range(N)]))
    tube(M, bone, R, tag, island, closed=True, seam=N // 2, mid=0,
         cap0=("point", c - np.array([0, 0, rad[2]])), cap1=("point", c + np.array([0, 0, rad[2]])))


def spike(M, bone, base_c, base_u, base_v, half, apex, tag, patch, prm=(0.0, 1.0)):
    """4-sided pyramid (claws, teeth, scutes): base square centred at base_c spanned by unit vectors u, v; mapped on
    a shared patch (base -> s = 0, apex -> s = 1)"""
    base_c, apex = np.asarray(base_c, float), np.asarray(apex, float)
    q = [base_c + half * (su * base_u + sv * base_v) for su, sv in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
    ii = [M.add_v(bone, p) for p in q]
    ia = M.add_v(bone, apex)
    for j in range(4):
        a, b = ii[j], ii[(j + 1) % 4]
        out = (q[j] + q[(j + 1) % 4]) / 2 - base_c + (apex - base_c) * 0.3
        M.add_f(bone, [a, b, ia], patch, [(0.0, 0.0), (0.0, 1.0), (1.0, 0.5)], tag, prm=[prm[0], prm[0], prm[1]],
                outward=out)
    M.islands[patch]["fixed"] = M.islands[patch]["fixed"] or (6, 6)


# ----------------------------------------------------------------------------------------------- the T. rex
ZONES = [(-76.5, -30, 2.2, 2.2, 0.0), (-30, 12, 2.1, 2.6, 0.12), (12, 20.5, 2.2, 2.4, 0.08)]


def zone(z):
    for z0, z1, nu, nd, tp in ZONES:
        if z0 <= z <= z1:
            return nu, nd, tp
    return T.HEAD_ZONE[2:]


def se(phi, n_up, n_dn):
    """superellipse point (u lateral, v up) for angle phi from the top, + towards +x"""
    c, s = math.cos(phi), math.sin(phi)
    n = n_up if c > 0 else n_dn
    return math.copysign(abs(s) ** (2 / n), s), math.copysign(abs(c) ** (2 / n), c)


def trunk_ring(z, N=12, sc=1.0, zone_of=None):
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


def head_ring(z, M=15, sc=1.0, lower=True, jaw_in=0.0):
    """open arc of the skull above the palate (lower=False: of the jaw below the jaw line); corners included"""
    nu, nd, tp = T.HEAD_ZONE[2:]
    t, b = float(T.TOP(z)), float(T.BOT(z))
    c, h = (t + b) / 2, (t - b) / 2
    w = max(float(T.WID(z)) - jaw_in, 0.6)
    ylim = (float(T.PAL(z)) if z >= 23.5 else 50.5) if lower else (float(T.JAW(z)) if z >= 23.5 else 50.5)
    vl = max(-0.98, min(0.98, (ylim - c) / h))
    n = nd if vl < 0 else nu
    pe = math.acos(math.copysign(abs(vl) ** (n / 2), vl))          # angle where the arc meets the line
    out = []
    for j in range(M):
        if lower:                                                     # skull: +x corner, over the top, -x corner
            phi = pe - 2 * pe * j / (M - 1)
        else:                                                         # jaw: -x corner, under the chin, +x corner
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


def zs(z0, z1, step):
    n = max(1, int(math.ceil((z1 - z0) / step)))
    return [z0 + (z1 - z0) * i / n for i in range(n + 1)]


def build_trunk(M):
    segs = [("tail_4", -76.0, -64, "tail_3"), ("tail_3", -64, -54, "tail_2"), ("tail_2", -54, -43, "tail_1"),
            ("tail_1", -43, -30, "body"), ("body", -30, 12, None), ("neck_1", 12, 16.5, "body"),
            ("neck_2", 16.5, 20.5, "neck_1")]
    for bone, z0, z1, parent in segs:
        step = 3.0 if bone in ("body", "tail_1", "tail_2") else 2.4
        rings = [trunk_ring(z) for z in zs(z0, z1, step)]
        tag = "skin"
        if bone.startswith("tail"):                    # child towards the tail tip: sleeve at the +Z end
            rings.append(trunk_ring(z1 + SLEEVE, sc=SLEEVE_K, zone_of=zone(z1 - 0.01)))
            cap0 = ("point", np.array([0.0, float(T.TOP(-76.6) + T.BOT(-76.6)) / 2, -77.2])) if bone == "tail_4" \
                else "flat"
            tube(M, bone, rings, tag, bone, cap0=cap0, cap1="flat")
        elif bone.startswith("neck"):                  # child towards the head: sleeve at the -Z end
            rings.insert(0, trunk_ring(z0 - SLEEVE, sc=SLEEVE_K, zone_of=zone(z0 + 0.01)))
            tube(M, bone, rings, tag, bone, cap0="flat", cap1="flat")
        else:
            tube(M, bone, rings, tag, bone, cap0="flat", cap1="flat")


def build_head(M):
    zh = [20.5 - SLEEVE] + zs(20.5, 47.6, 2.2) + [48.3]
    rings = []
    for i, z in enumerate(zh):
        sc = SLEEVE_K if i == 0 else (0.82 if i == len(zh) - 1 else 1.0)
        rings.append(head_ring(min(z, 47.6), sc=sc) if z <= 47.6 else head_ring(47.6, sc=0.82) + [0, 0, 0.7])
    Mv = len(rings[0])
    idx = tube(M, "head", rings, "skin", "head", closed=False, mid=Mv // 2, cap0="flat", cap1="flat")
    # palate: the strip between the two corners of consecutive rings (red, its own island)
    pv = M.parts["head"]["v"]
    for j in range(len(rings) - 1):
        q = [idx[j][0], idx[j + 1][0], idx[j + 1][-1], idx[j][-1]]
        st = [(pv[i][2], pv[i][0]) for i in q]
        M.add_f("head", q, "palate", st, "palate", outward=np.array([0, -1.0, 0]))
    # jaw: arc under the chin + a raised gum / tongue block in the middle (red), so the open mouth reads red
    zj = [20.5 - SLEEVE] + zs(20.5, 47.6, 2.2) + [48.2]
    jr, tags = [], None
    for i, z in enumerate(zj):
        zz = min(z, 47.6)
        arc = head_ring(zz, M=11, lower=False, jaw_in=T.JAW_IN)
        yj = arc[0, 1]
        xin = max(abs(arc[0, 0]) - 2.2, 0.6)
        ytop = max(float(T.PAL(zz)) - 0.15 if zz >= 23.5 else 50.6, yj + 0.3)
        blk = np.array([[xin, yj, zz], [xin, ytop, zz], [-xin, ytop, zz], [-xin, yj, zz]])
        ring = np.vstack([arc, blk])
        sc = SLEEVE_K if i == 0 else (0.85 if i == len(zj) - 1 else 1.0)
        cc = np.array([0.0, (ring[:, 1].max() + ring[:, 1].min()) / 2, zz])
        ring = cc + (ring - cc) * sc
        if z > 47.6:
            ring = ring + [0, 0, z - 47.6]
        jr.append(ring)
    n = len(jr[0])                         # 11 arc + 4 block = 15; edges: 10 arc, 1 lip, 3 block, 1 lip (closing)
    tags = ["skin"] * 10 + ["lip", "mouth", "mouth", "mouth", "lip"]
    tube(M, "jaw", jr, "skin", "jaw", closed=True, seam=12, mid=5, cap0="flat", cap1="flat", tags=tags)
    # teeth: upper ones hang from the palate corner line, lower ones rise from the jaw line, alternating
    for z in np.arange(24.5, 46.6, 2.0):
        r = head_ring(float(z))
        ln = 2.0 if 29 <= z <= 41 else 1.2
        for sx in (1, -1):
            xc = sx * (abs(r[0, 0]) - 0.75)
            y0 = r[0, 1] + 0.25
            spike(M, "head", (xc, y0, z), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), 0.45,
                  (xc, y0 - ln - 0.25, z + 0.15), "tooth", "patch_tooth")
    for z in np.arange(25.5, 45.6, 2.0):
        r = head_ring(float(z), M=11, lower=False, jaw_in=T.JAW_IN)
        ln = 2.0 if 30 <= z <= 40 else 1.2
        for sx in (1, -1):
            xc = sx * (abs(r[0, 0]) - 0.7)
            y0 = r[0, 1] - 0.25
            spike(M, "jaw", (xc, y0, z), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), 0.42,
                  (xc, y0 + ln + 0.25, z + 0.1), "tooth", "patch_tooth")
    for x in (-1.4, -0.45, 0.45, 1.4):
        y0 = float(T.PAL(46.8)) + 0.25
        spike(M, "head", (x, y0, 46.9), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), 0.38,
              (x, y0 - 1.4, 47.0), "tooth", "patch_tooth")
    # face: brow ridge over the eye, lacrimal horn knob, jugal (cheek) flare
    ez, ey = T.EYE
    xe = float(np.interp(ey, *_skull_x_line(ez)))
    for sx in (1, -1):
        ellipsoid(M, "head", (sx * (xe - 0.1), ey + 1.55, ez + 0.4), (0.75, 0.6, 2.4), "brow", "brow")
        ellipsoid(M, "head", (sx * 3.6, 61.5, 25.5), (1.2, 0.95, 2.3), "brow", "horn")
        ellipsoid(M, "head", (sx * 6.0, 52.8, 24.8), (1.0, 1.9, 4.0), "skin", "cheek")


def _skull_x_line(z):
    r = head_ring(z, M=31)
    half = r[: len(r) // 2 + 1]                       # +x corner -> top
    ys, xs = half[:, 1], half[:, 0]
    o = np.argsort(ys)
    return ys[o], xs[o]


def build_scutes(M):
    for z in np.arange(-61.5, 14.0, 3.0):
        top = float(T.TOP(z))
        bone = T.trunk_bone(float(z), top)
        spike(M, bone, (0.0, top - 0.25, z), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), 0.75,
              (0.0, top + 0.6, z - 0.45), "scute", "patch_scute")


def build_limbs(M):
    L = P
    s = "l"
    limb(M, f"{s}_thigh", [L(8.4, -17.5, 41), L(9.7, -16.0, 31.5), L(9.5, -14.6, 25.5), L(8.9, -13.0, 21.5)],
         [3.4, 4.3, 4.0, 3.0], [7.6, 7.6, 6.2, 3.6], [7.6, 8.4, 6.8, 3.8], N=10, step=2.6, cap0="flat")
    limb(M, f"{s}_shin", [L(8.8, -13.0, 21.5), L(8.1, -16.2, 14.5), L(7.8, -18.8, 8.0)],
         [3.0, 2.5, 2.2], [3.4, 2.7, 2.3], [4.4, 3.5, 2.5], N=8)
    limb(M, f"{s}_foot", [L(7.8, -18.8, 8.0), L(8.0, -14.8, 3.2)], [2.4, 2.3], [2.3, 2.1], N=8)
    limb(M, f"{s}_toe", [L(8.0, -16.0, 1.7), L(8.0, -10.0, 1.6), L(8.0, -6.8, 1.4)], [1.7, 1.5, 1.2],
         [1.8, 1.6, 1.3], N=6, island="toe_mid")
    for xa, xb, isl in ((6.4, 4.7, "toe_in"), (9.6, 11.2, "toe_out")):
        limb(M, f"{s}_toe", [L(xa, -15.5, 1.5), L(xb, -9.5, 1.4)], [1.4, 1.1], [1.6, 1.3], N=6, island=isl)
    for a, b, w in (((8.0, -7.0, 1.4), (8.0, -4.2, 0.4), 0.85), ((4.7, -9.7, 1.2), (4.3, -7.4, 0.35), 0.75),
                    ((11.2, -9.7, 1.2), (11.6, -7.4, 0.35), 0.75)):
        pa, pb = L(*a), L(*b)
        spike(M, f"{s}_claw", pa, np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), w, pb, "claw", "patch_claw")
    spike(M, f"{s}_foot", L(6.4, -18.2, 5.2), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), 0.5, L(5.6, -19.4, 3.4),
          "claw", "patch_claw")
    # arms: upper arm, forearm, palm, two fingers with claws
    limb(M, f"{s}_arm", [L(7.2, 9.5, 38.5), L(7.9, 8.4, 31.0)], [1.9, 1.6], [2.1, 1.6], [1.9, 1.5], N=6)
    limb(M, f"{s}_forearm", [L(7.9, 8.4, 31.0), L(8.1, 11.4, 26.8)], [1.6, 1.3], [1.5, 1.2], N=6)
    limb(M, f"{s}_hand", [L(8.1, 11.4, 26.8), L(8.1, 12.3, 25.8)], [1.3, 1.1], [1.1, 1.0], N=6)
    for xo in (7.5, 8.6):
        limb(M, f"{s}_hand", [L(xo, 12.0, 26.0), L(xo, 13.3, 24.2)], [0.55, 0.5], [0.55, 0.5], N=4,
             island=f"finger{xo}", cap1="flat")
        spike(M, f"{s}_hand", L(xo, 13.3, 24.3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), 0.4,
              L(xo, 13.9, 22.6), "claw", "patch_claw")


def mirror_left(M):
    for bone in [b for b in M.parts if b.startswith("l_")]:
        rb = "r_" + bone[2:]
        src = M.parts[bone]
        M.parts[rb] = dict(v=[p * np.array([-1.0, 1, 1]) for p in src["v"]],
                           f=[(tuple(reversed(i)), isl, list(reversed(st)), tg, list(reversed(pr)))
                              for i, isl, st, tg, pr in src["f"]])
        M.mirror[rb] = bone


def ground(M):
    """nothing below Y = 0 (the soles flatten onto the ground)"""
    for b, pr in M.parts.items():
        snap = 0.35 if b[2:] in ("toe", "claw", "foot") else 0.0
        pr["v"] = [np.array([p[0], 0.0 if p[1] < snap else p[1], p[2]]) for p in pr["v"]]


def pack(M, padding=2):
    """island bounding boxes (design px * TPX, or fixed texel patches) -> shelf-packed power-of-two atlas;
    stores per-corner texel UVs in M.uv[bone] (list aligned with faces)"""
    box = {}
    for b, pr in M.parts.items():
        if b in M.mirror:
            continue
        for _, isl, st, _, _ in pr["f"]:
            if M.islands[isl]["fixed"]:
                continue
            a = np.array(st)
            lo, hi = a.min(0), a.max(0)
            if isl in box:
                box[isl] = (np.minimum(box[isl][0], lo), np.maximum(box[isl][1], hi))
            else:
                box[isl] = (lo, hi)
    keys = list(box) + [k for k, v in M.islands.items() if v["fixed"]]
    sizes = []
    for k in keys:
        if M.islands[k]["fixed"]:
            sizes.append(M.islands[k]["fixed"])
        else:
            lo, hi = box[k]
            sizes.append((int(math.ceil((hi[0] - lo[0]) * TPX)) + 1, int(math.ceil((hi[1] - lo[1]) * TPX)) + 1))
    (W, H), pos = V.shelf_pack(sizes, padding)
    M.atlas = (W, H)
    M.place = {k: (p, s) for k, p, s in zip(keys, pos, sizes)}
    M.box = box
    M.uv = {}
    for b, pr in M.parts.items():
        out = []
        for _, isl, st, _, _ in pr["f"]:
            (U0, V0), (w, h) = M.place[isl]
            if M.islands[isl]["fixed"]:
                out.append([(U0 + 0.5 + s * (w - 1), V0 + 0.5 + t * (h - 1)) for s, t in st])
            else:
                lo = box[isl][0]
                out.append([(U0 + 0.5 + (s - lo[0]) * TPX, V0 + 0.5 + (t - lo[1]) * TPX) for s, t in st])
        M.uv[b] = out
    return W, H


def build():
    M = Mesh()
    build_trunk(M)
    build_head(M)
    build_scutes(M)
    build_limbs(M)
    mirror_left(M)
    ground(M)
    pack(M)
    M.bones = T.all_bones()
    return M


def stats(M):
    nv = sum(len(p["v"]) for p in M.parts.values())
    nf = sum(len(p["f"]) for p in M.parts.values())
    tris = sum(len(f[0]) - 2 for p in M.parts.values() for f in p["f"])
    return dict(parts=len(M.parts), verts=nv, faces=nf, tris=tris, atlas=M.atlas, islands=len(M.place))


if __name__ == "__main__":
    import time
    t = time.time()
    m = build()
    print(stats(m), f"{time.time() - t:.2f}s")
