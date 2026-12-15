"""InGen Genes 2.0.18 (test) - voxel sculpting core, numpy only so it runs inside Blender's Python too.

Smooth solids in DESIGN pixels (Z forward, Y up, ground Y = 0, x lateral, + = the animal's left) are sampled on ONE
world-aligned voxel grid (first solid wins, `None` bone = carve). Greedy meshing turns each bone's voxels into boxes.
Same algorithms as s17/voxel17.py (the half-pixel test), plus the value noise of s17/paint_hd.py."""
import itertools
import math

import numpy as np

FREE, BLOCKED = -1, -2


def ctrl(points):
    """piecewise linear profile from [(z, value), ...]"""
    zs = np.array([p[0] for p in points], float)
    vs = np.array([p[1] for p in points], float)
    return lambda z: np.interp(z, zs, vs)


# ----------------------------------------------------------------------------------------------- solids
class Trunk:
    """midline solid: at every Z the section is a superellipse between bot(Z) and top(Z), half-width w(Z).
    taper narrows the upper half (back ridge), params v = -1 belly .. +1 back, u = lateral, s = Z"""

    def __init__(self, top, bot, w, z0, z1, n_up=2.2, n_dn=2.2, taper=0.0):
        self.top, self.bot, self.w = top, bot, w
        self.z0, self.z1 = z0, z1
        self.n_up, self.n_dn, self.taper = n_up, n_dn, taper

    def bbox(self):
        zs = np.linspace(self.z0, self.z1, 400)
        return (-float(self.w(zs).max()) - 1, float(self.w(zs).max()) + 1, self.z0, self.z1,
                float(self.bot(zs).min()) - 1, float(self.top(zs).max()) + 1)

    def eval(self, X, Z, Y):
        t, b = self.top(Z), self.bot(Z)
        c, h = (t + b) / 2.0, np.maximum((t - b) / 2.0, 1e-3)
        v = (Y - c) / h
        W = np.maximum(self.w(Z) * (1.0 - self.taper * np.clip(v, 0, 1)), 1e-3)
        u = X / W
        n = np.where(v > 0, self.n_up, self.n_dn)
        inside = (np.abs(u) ** n + np.abs(v) ** n <= 1.0) & (Z >= self.z0) & (Z <= self.z1) & (t > b)
        return inside, dict(v=v, u=u, s=Z + 0 * X)


class Loft:
    """tube along a polyline of stations (cx, Z, Y); a = lateral half-width, f / k = radius on the +normal / -normal
    side (normal = tangent turned +90 deg in the Z-Y plane: 'up' for a forward tube, 'forward' for a downward limb).
    Rounded joints and end caps (cap = fraction of the end radius)."""

    def __init__(self, pts, a, f, k=None, n=2.2, cap=1.0):
        self.P = np.array(pts, float)
        self.a = np.array(a, float)
        self.f = np.array(f, float)
        self.k = np.array(k if k is not None else f, float)
        self.n, self.cap = n, cap
        seg = self.P[1:, 1:] - self.P[:-1, 1:]
        self.L = np.linalg.norm(seg, axis=1)
        self.cum = np.concatenate([[0.0], np.cumsum(self.L)])

    def bbox(self):
        r = max(self.a.max(), self.f.max(), self.k.max()) + 1.5
        return (self.P[:, 0].min() - r, self.P[:, 0].max() + r, self.P[:, 1].min() - r, self.P[:, 1].max() + r,
                self.P[:, 2].min() - r, self.P[:, 2].max() + r)

    def eval(self, X, Z, Y):
        best = np.full(X.shape, np.inf)
        out = {k: np.zeros(X.shape) for k in ("v", "u", "s")}
        nseg = len(self.L)
        for i in range(nseg):
            P0, P1 = self.P[i], self.P[i + 1]
            dz, dy = P1[1] - P0[1], P1[2] - P0[2]
            L = self.L[i]
            tz, ty = dz / L, dy / L
            rz, ry = Z - P0[1], Y - P0[2]
            t = (rz * tz + ry * ty) / L
            tc = np.clip(t, 0.0, 1.0)
            w = rz * (-ty) + ry * tz                         # along the normal
            along = (t - tc) * L                              # beyond the segment ends
            lerp = lambda arr: arr[i] + (arr[i + 1] - arr[i]) * tc
            cx, a, f, k = lerp(self.P[:, 0]), lerp(self.a), lerp(self.f), lerp(self.k)
            hh = np.where(w > 0, f, k)
            capf = np.where(((i == 0) & (t < 0)) | ((i == nseg - 1) & (t > 1)), self.cap, 1.0)
            radial = np.sqrt(w ** 2 + (along / capf) ** 2)
            lat = X - cx
            r = (np.abs(lat) / a) ** self.n + (radial / hh) ** self.n
            better = r < best
            best = np.where(better, r, best)
            out["v"] = np.where(better, w / hh, out["v"])
            out["u"] = np.where(better, lat / a, out["u"])
            out["s"] = np.where(better, self.cum[i] + tc * L, out["s"])
        return best <= 1.0, out


class Ellipsoid:
    def __init__(self, c, r, n=2.0):
        self.c, self.r, self.n = np.array(c, float), np.array(r, float), n   # c = (x, Z, Y), r = (rx, rz, ry)

    def bbox(self):
        return (self.c[0] - self.r[0] - 1, self.c[0] + self.r[0] + 1, self.c[1] - self.r[1] - 1,
                self.c[1] + self.r[1] + 1, self.c[2] - self.r[2] - 1, self.c[2] + self.r[2] + 1)

    def eval(self, X, Z, Y):
        dx, dz, dy = (X - self.c[0]) / self.r[0], (Z - self.c[1]) / self.r[1], (Y - self.c[2]) / self.r[2]
        inside = np.abs(dx) ** self.n + np.abs(dz) ** self.n + np.abs(dy) ** self.n <= 1.0
        return inside, dict(v=dy, u=dx, s=Z + 0 * X)


class Box:
    def __init__(self, x0, x1, z0, z1, y0, y1):
        self.b = (x0, x1, z0, z1, y0, y1)

    def bbox(self):
        return self.b

    def eval(self, X, Z, Y):
        x0, x1, z0, z1, y0, y1 = self.b
        inside = (X >= x0) & (X <= x1) & (Z >= z0) & (Z <= z1) & (Y >= y0) & (Y <= y1)
        return inside, dict(v=(Y - (y0 + y1) / 2) / max(1e-3, (y1 - y0) / 2), u=X * 0, s=Z + 0 * X)


class Where:
    """a solid restricted by a predicate f(X, Z, Y) -> bool (bone splits)"""

    def __init__(self, solid, pred):
        self.solid, self.pred = solid, pred

    def bbox(self):
        return self.solid.bbox()

    def eval(self, X, Z, Y):
        inside, p = self.solid.eval(X, Z, Y)
        return inside & self.pred(X, Z, Y), p


# ----------------------------------------------------------------------------------------------- the grid
class VoxelGrid:
    def __init__(self, vs, xr, zr, yr):
        self.vs = vs
        self.ox, self.oz, self.oy = xr[0], zr[0], yr[0]
        self.nx = int(round((xr[1] - xr[0]) / vs))
        self.nz = int(round((zr[1] - zr[0]) / vs))
        self.ny = int(round((yr[1] - yr[0]) / vs))
        shp = (self.nx, self.ny, self.nz)
        self.owner = np.full(shp, FREE, np.int16)
        self.tag = np.zeros(shp, np.int16)
        self.v = np.zeros(shp, np.float32)
        self.u = np.zeros(shp, np.float32)
        self.s = np.zeros(shp, np.float32)
        self.bones, self.tags = [], []

    def _id(self, lst, name):
        if name not in lst:
            lst.append(name)
        return lst.index(name)

    def _slices(self, bb):
        x0, x1, z0, z1, y0, y1 = bb
        def rng(a, b, o, n):
            i0 = max(0, int(math.floor((a - o) / self.vs)))
            i1 = min(n, int(math.ceil((b - o) / self.vs)) + 1)
            return slice(i0, i1)
        return rng(x0, x1, self.ox, self.nx), rng(y0, y1, self.oy, self.ny), rng(z0, z1, self.oz, self.nz)

    def centers(self, sl):
        xs = self.ox + (np.arange(sl[0].start, sl[0].stop) + 0.5) * self.vs
        ys = self.oy + (np.arange(sl[1].start, sl[1].stop) + 0.5) * self.vs
        zs = self.oz + (np.arange(sl[2].start, sl[2].stop) + 0.5) * self.vs
        return np.meshgrid(xs, ys, zs, indexing="ij")

    def add(self, bone, solid, tag):
        sl = self._slices(solid.bbox())
        if any(s.stop <= s.start for s in sl):
            return 0
        X, Y, Z = self.centers(sl)
        inside, p = solid.eval(X, Z, Y)
        own = self.owner[sl]
        new = inside & (own == FREE)
        if bone is None:                                    # carve
            own[new] = BLOCKED
            return int(new.sum())
        own[new] = self._id(self.bones, bone)
        self.tag[sl][new] = self._id(self.tags, tag)
        for k in ("v", "u", "s"):
            getattr(self, k)[sl][new] = p[k][new]
        return int(new.sum())

    def filled(self):
        return self.owner >= 0

    def cleanup(self, keep_tags=()):
        """drop voxels hanging by a single face (staircase noise at solid edges), never teeth / claws / eyes"""
        f = self.filled()
        nb = np.zeros(f.shape, np.int8)
        for ax in range(3):
            for d in (1, -1):
                nb += np.roll(f, d, axis=ax)
        keep = np.isin(self.tag, [self.tags.index(t) for t in keep_tags if t in self.tags])
        drop = f & (nb <= 1) & ~keep
        self.owner[drop] = FREE
        return int(drop.sum())

    def world_index(self, x, Z, Y):
        return (np.floor((x - self.ox) / self.vs).astype(int), np.floor((Y - self.oy) / self.vs).astype(int),
                np.floor((Z - self.oz) / self.vs).astype(int))


# ----------------------------------------------------------------------------------------------- greedy boxes
def greedy(mask, order=(2, 1, 0)):
    """cover mask (x, y, z) with non-overlapping boxes; extend along order[0] first, then order[1], order[2]"""
    m = mask.copy()
    boxes = []
    idx = np.argwhere(m)                                  # C order: every box starts at its lowest corner
    shape = m.shape
    for p in idx:
        p = tuple(int(v) for v in p)
        if not m[p]:
            continue
        lo = list(p)
        hi = [v + 1 for v in p]
        for ax in order:
            while hi[ax] < shape[ax]:
                sl = [slice(lo[i], hi[i]) for i in range(3)]
                sl[ax] = slice(hi[ax], hi[ax] + 1)
                if m[tuple(sl)].all():
                    hi[ax] += 1
                else:
                    break
        m[tuple(slice(lo[i], hi[i]) for i in range(3))] = False
        boxes.append((lo, hi))
    return boxes


def best_greedy(mask):
    best = None
    for order in itertools.permutations((0, 1, 2)):
        b = greedy(mask, order)
        if best is None or len(b) < len(best):
            best = b
    return best



# ----------------------------------------------------------------------------------------------- noise
def _hash(ix, iy, iz, seed):
    h = (ix.astype(np.int64) * 73856093) ^ (iy.astype(np.int64) * 19349663) ^ (iz.astype(np.int64) * 83492791)
    h = (h ^ (seed * 2654435761)) & 0xFFFFFFFF
    h = ((h ^ (h >> 15)) * 2246822519) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 3266489917) & 0xFFFFFFFF
    h ^= h >> 16
    return (h & 0xFFFFFF) / float(0x1000000)


def vnoise(x, y, z, seed):
    xi, yi, zi = np.floor(x), np.floor(y), np.floor(z)
    fx, fy, fz = x - xi, y - yi, z - zi
    fx, fy, fz = (t * t * (3 - 2 * t) for t in (fx, fy, fz))
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (fx if dx else 1 - fx) * (fy if dy else 1 - fy) * (fz if dz else 1 - fz)
                out = out + w * _hash(xi + dx, yi + dy, zi + dz, seed)
    return out


def fbm(p, scale, seed, q=0.5):
    """3-octave value noise on absolute positions p (..., 3), quantised to q model px (stepped edges)"""
    p = np.floor(p / q) * q + q / 2 if q else p
    x, y, z = p[..., 0] / scale, p[..., 1] / scale, p[..., 2] / scale
    return (0.58 * vnoise(x, y, z, seed) + 0.29 * vnoise(x * 2.03, y * 2.03, z * 2.03, seed + 17)
            + 0.13 * vnoise(x * 4.1, y * 4.1, z * 4.1, seed + 41))


def cellhash(a, b, seed):
    return _hash(np.floor(a), np.floor(b), np.zeros_like(a), seed)




# ----------------------------------------------------------------------------------------------- faces
# painter faces: east = +x (the animal's left), top = +Y, front = +Z.  Grid axes are (x, Y, Z).
FACE_AX = {"east": (0, 1), "west": (0, -1), "top": (1, 1), "bottom": (1, -1), "front": (2, 1), "back": (2, -1)}
# texture corners TL, TR, BL, BR as (ix, iy, iz): ix 0 = min x, iy 0 = TOP (max Y), iz 0 = FRONT (max Z)
# (same layout as Minecraft / Blockbench box UV, see paint.FACE_CORNERS)
FACE_CORNERS = {
    "front": ((0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0)),
    "back": ((1, 0, 1), (0, 0, 1), (1, 1, 1), (0, 1, 1)),
    "east": ((1, 0, 0), (1, 0, 1), (1, 1, 0), (1, 1, 1)),
    "west": ((0, 0, 1), (0, 0, 0), (0, 1, 1), (0, 1, 0)),
    "top": ((0, 0, 1), (1, 0, 1), (0, 0, 0), (1, 0, 0)),
    "bottom": ((0, 1, 1), (1, 1, 1), (0, 1, 0), (1, 1, 0)),
}
# Blockbench / Bedrock face names (Blockbench box-UV layout: its "east" strip is the painter's west, etc.)
BB_FACE = {"front": "north", "back": "south", "west": "east", "east": "west", "top": "up", "bottom": "down"}


def face_dims(w, h, d):
    """texture size (in voxels) of every face of a w x h x d box (x, Y, Z)"""
    return {"top": (w, d), "bottom": (w, d), "east": (d, h), "west": (d, h), "front": (w, h), "back": (w, h)}


def box_corner(lo, hi, c):
    """grid coordinates (x, Y, Z) of corner c = (ix, iy, iz) of box [lo, hi)"""
    ix, iy, iz = c
    return (lo[0] if ix == 0 else hi[0], hi[1] if iy == 0 else lo[1], hi[2] if iz == 0 else lo[2])


def visible_faces(owner, bid, lo, hi):
    """a face is hidden only when the whole voxel layer in front of it belongs to the same bone"""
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


def shelf_pack(sizes, padding=2, min_size=64, max_size=4096):
    """power-of-two atlas (W x W or W x W/2, smallest area that fits); sizes = [(w, h)] in texels.
    Returns ((W, H), [(x, y)])"""
    order = sorted(range(len(sizes)), key=lambda i: (-sizes[i][1], -sizes[i][0]))
    cands = []
    W = min_size
    while W <= max_size:
        cands += [(W, W // 2), (W, W)]
        W *= 2
    for W, H in sorted(cands, key=lambda c: (c[0] * c[1], c[0])):
        pos = [None] * len(sizes)
        x, y, row = padding, padding, 0
        ok = True
        for i in order:
            w, h = sizes[i]
            if x + w + padding > W:
                x, y, row = padding, y + row + padding, 0
            if w + 2 * padding > W or y + h + padding > H:
                ok = False
                break
            pos[i] = (x, y)
            x += w + padding
            row = max(row, h)
        if ok:
            return (W, H), pos
    raise RuntimeError("atlas too big")
