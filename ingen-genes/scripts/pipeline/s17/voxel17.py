"""InGen Genes - voxel sculptor (test for the "Dinossauros Voxel" sheet look).

The animal is described as smooth solids in DESIGN pixels (Z forward, Y up, ground Y = 0, x lateral, + = left):
  Trunk  - the midline body read column by column (top / bottom / half-width per Z, rounded superellipse section);
  Loft   - a tube along a polyline (limbs, toes, fingers) with its own width / front / back radii per station;
  Ellipsoid, Box - bumps, teeth, claws.
Every solid belongs to a bone. The solids are sampled on ONE world-aligned voxel grid (voxel = `vs` design px), every
voxel gets exactly one owner (first solid in the list wins, `carve` entries keep voxels empty), so there are no
duplicated / coplanar faces anywhere. Each bone's voxels are then merged into as few boxes as possible (greedy
meshing, best of the 6 axis orders) and become plain GeckoLib cubes on that bone (all rest rotations 0, so the voxel
grid stays aligned across the whole animal, like the sheet). Model units = voxels.
The painter colours voxel by voxel (one texel per voxel face) from the per-voxel tags and section coordinates."""
import itertools
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "s16"))
from sculptor import Sculptor           # noqa: E402
import species16 as S16                 # noqa: E402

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


# ----------------------------------------------------------------------------------------------- model build
ROLE = {"body": "torso", "neck": "neck", "tail": "tail", "head": "head", "jaw": "jaw", "thigh": "thigh",
        "shin": "shin", "foot": "foot", "toe": "toe", "claw": "claw", "arm": "arm", "hand": "arm", "tooth": "tooth",
        "scute": "scute", "brow": "head", "lip": "head", "eye": "head", "nostril": "head", "tongue": "mouth"}


def build_model(sp, grid, bones, target_h, shadow, mirror_prefix="l_", required=()):
    """bones: list of (name, parent, pivot (x, Z, Y) design). Bones starting with r_ are skipped (mirrored from l_)."""
    vs = grid.vs
    S = Sculptor(sp, target_h, shadow, k=1.0, x0=0.0, ground=0.0, mask=np.zeros((2, 2), bool))
    S.natural = True
    piv = {}
    for name, parent, (x, Z, Y) in bones:
        if name.startswith("r_"):
            continue
        S.bone(name, parent, (Z / vs, Y / vs), 0.0, x / vs)
        piv[name] = (x / vs, Y / vs, Z / vs)
    gx0, gy0, gz0 = grid.ox / vs, grid.oy / vs, grid.oz / vs
    stats = {}
    for name, parent, _ in bones:
        if name.startswith("r_") or name not in grid.bones:
            continue
        bid = grid.bones.index(name)
        mask = grid.owner == bid
        if not mask.any():
            continue
        boxes = best_greedy(mask)
        stats[name] = (int(mask.sum()), len(boxes))
        px, py, pz = piv[name]
        for lo, hi in boxes:
            # dominant tag of the box (roles only matter for the exporter / audits)
            t = np.bincount(grid.tag[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]].ravel()).argmax()
            role = ROLE.get(grid.tags[t], "torso")
            S.add_cube(name, gx0 + lo[0] - px, gy0 + lo[1] - py, gz0 + lo[2] - pz,
                       hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], role, tag="v")
    S16.mirror_left(S)
    S16.ensure(S, required)
    m = S.finish()
    m.vox = grid
    m.vox_stats = stats
    return m


# ----------------------------------------------------------------------------------------------- overlapping cover
def surface_mask(owner, bid):
    """voxels of bone bid that show a face: next to empty space or to another bone's voxel"""
    mine = owner == bid
    surf = np.zeros_like(mine)
    for ax in range(3):
        for d in (1, -1):
            nb = np.roll(owner, d, axis=ax)
            # voxels on the grid border count as exposed
            edge = np.zeros_like(mine)
            idx = [slice(None)] * 3
            idx[ax] = 0 if d == 1 else -1
            edge[tuple(idx)] = True
            surf |= mine & ((nb != bid) | edge)
    return surf


def _grow(filled, lo, hi, order):
    shape = filled.shape
    lo, hi = list(lo), list(hi)
    for ax in order:
        for sgn in (-1, 1):
            while True:
                if sgn < 0 and lo[ax] == 0 or sgn > 0 and hi[ax] == shape[ax]:
                    break
                sl = [slice(lo[i], hi[i]) for i in range(3)]
                sl[ax] = slice(lo[ax] - 1, lo[ax]) if sgn < 0 else slice(hi[ax], hi[ax] + 1)
                if filled[tuple(sl)].all():
                    if sgn < 0:
                        lo[ax] -= 1
                    else:
                        hi[ax] += 1
                else:
                    break
    return lo, hi


def cover(mask, surf):
    """boxes inside `mask` that together cover every voxel of `surf` (boxes may overlap and may run through the
    hidden interior). Overlapping boxes can share a face plane, but both faces are painted from the same voxel
    colour, so that never shows."""
    todo = surf.copy()
    boxes = []
    orders = list(itertools.permutations((0, 1, 2)))
    for p in np.argwhere(surf):
        p = tuple(int(v) for v in p)
        if not todo[p]:
            continue
        best = None
        for order in orders:
            lo, hi = _grow(mask, p, [v + 1 for v in p], order)
            gain = int(todo[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]].sum())
            vol = (hi[0] - lo[0]) * (hi[1] - lo[1]) * (hi[2] - lo[2])
            key = (gain, -vol)
            if best is None or key > best[0]:
                best = (key, lo, hi)
        _, lo, hi = best
        todo[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]] = False
        boxes.append((lo, hi))
    return boxes
