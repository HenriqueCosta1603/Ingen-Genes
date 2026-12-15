"""InGen Genes 2.0.16 - voxel sculptor: builds a creature from its reference panel, not from the old model.

How a species is made (see species16.py):
  * the side silhouette of the reference panel (refs.py -> references/<sp>/mask.png) is the target;
  * the spine is a chain of bones placed on the reference (tail tip ... snout) in PANEL pixels; the
    sculptor converts them to design pixels (k design px per panel px, y up from the sole line,
    z forward, x lateral) and to the parent-relative pivots / Minecraft rotations of model_dsl;
  * every spine bone is cut into transverse slices along its own axis; the height of each slice is
    measured on the silhouette (scan along the bone's normal), the width comes from a per-bone ratio;
    each slice is a stepped section of 1-3 boxes (core + narrower top and bottom band), so the animal
    narrows in steps like the voxel animals of the sheet, nothing rounded;
  * head and jaw are separate bones split by the mouth line; limbs are tapered slices along each
    segment (muscular thigh, slim shin); ornaments are thin plates (feathers in fans and layers,
    frills, sails, plates, spikes) added by small helpers.
All boxes stay axis-aligned in their bone (GeckoLib cubes); only rotations about x are used for the
core bones, so the old bone names, parents and animations keep working."""
import math

import numpy as np

from model_dsl import Model, Cube

R2D = 180.0 / math.pi


def axes(phi):
    """absolute pitch (deg, Minecraft rx: >0 = front down) -> local +y and +z as (Z, Y) vectors"""
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    return np.array([s, c]), np.array([c, -s])


def pitch_of(a):
    """absolute pitch whose local +z points along a=(Z, Y)"""
    return math.degrees(math.atan2(-a[1], a[0]))


def pitch_down(d):
    """absolute pitch whose local -y points along d=(Z, Y) (limb segments hang along -y)"""
    return math.degrees(math.atan2(-d[0], -d[1]))


class Sculptor:
    def __init__(self, sid, target_h, shadow, k, x0, ground, mask):
        self.m = Model(sid, target_h, shadow)
        self.k, self.x0, self.ground = k, x0, ground
        self.mask = mask                        # bool [H, W] panel pixels
        self.H, self.W = mask.shape
        self.abs = {}                           # bone -> dict(P=(Z, Y), x, phi)
        self.walls = {}                         # name -> bool raster of blocked panel pixels
        self.meta = {}                          # per bone sculpt info for the painter
        self.spine = []                         # (s, Z, Y, top, bottom, width, bone) samples for the painter
        self.keyn = 0
        self.natural = False          # skill ingen-dino-natural-modeler: whole natural boxes, no slices/bands
        self.m.s16 = self

    # ------------------------------------------------------------------ coordinates
    def D(self, p):
        """panel (x, y) -> design (Z, Y)"""
        return np.array([(p[0] - self.x0) * self.k, (self.ground - p[1]) * self.k])

    def Pn(self, q):
        """design (Z, Y) -> panel (x, y) (float)"""
        return q[0] / self.k + self.x0, self.ground - q[1] / self.k

    def inside(self, q, allowed=None):
        x, y = self.Pn(q)
        xi, yi = int(round(x)), int(round(y))
        if not (0 <= xi < self.W and 0 <= yi < self.H):
            return False
        if allowed is not None:
            return bool(allowed[yi, xi])
        return bool(self.mask[yi, xi])

    def wall(self, name, polyline, thick=2):
        """a blocking line in panel pixels: scans of the bones that list it stop there (numpy only, so the
        sculpt also runs inside Blender's Python)"""
        m = np.zeros((self.H, self.W), bool)
        r = thick / 2.0
        for (x0, y0), (x1, y1) in zip(polyline[:-1], polyline[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0)) * 3) + 2
            for t in np.linspace(0.0, 1.0, n):
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                ys = slice(max(0, int(np.floor(y - r))), min(self.H, int(np.ceil(y + r)) + 1))
                xs = slice(max(0, int(np.floor(x - r))), min(self.W, int(np.ceil(x + r)) + 1))
                m[ys, xs] = True
        self.walls[name] = m
        return name

    def allowed(self, walls=(), keep=None):
        a = self.mask.copy()
        for w in walls:
            a &= ~self.walls[w]
        if keep is not None:
            a &= keep
        return a

    def scan(self, q, n, allowed, max_d=60.0, step=0.15, gap=0.9):
        """distance (design px) from q along unit n until the silhouette ends (gaps < `gap` bridged)"""
        last, d, miss = 0.0, 0.0, 0.0
        started = self.inside(q, allowed)
        while d < max_d:
            d += step
            if self.inside(q + n * d, allowed):
                last, miss, started = d, 0.0, True
            else:
                if not started and d < 2.0:
                    continue
                miss += step
                if miss > gap:
                    break
        return last

    # ------------------------------------------------------------------ bones
    def bone(self, name, parent, P, phi, x=0.0, cubes=()):
        P = np.asarray(P, float)
        self.abs[name] = dict(P=P, x=float(x), phi=float(phi))
        if parent is None:
            pivot, rot = (x, P[1], P[0]), (phi, 0, 0)
        else:
            pa = self.abs[parent]
            d = P - pa["P"]
            c, s = math.cos(math.radians(pa["phi"])), math.sin(math.radians(pa["phi"]))
            ly = d[1] * c + d[0] * s
            lz = -d[1] * s + d[0] * c
            pivot, rot = (x - pa["x"], ly, lz), (phi - pa["phi"], 0, 0)
        self.m.add(name, parent, tuple(round(v, 4) for v in pivot), tuple(round(v, 4) for v in rot), list(cubes))
        return name

    def empty(self, name, parent, at=None):
        """keeps an old bone name alive (no cubes) so nothing that refers to it breaks"""
        pa = self.abs[parent]
        self.bone(name, parent, pa["P"] if at is None else at, pa["phi"], pa["x"])

    def key(self, tag):
        self.keyn += 1
        return f"{tag}{self.keyn}"

    def to_local(self, name, q):
        """absolute design (Z, Y) -> bone local (ly, lz)"""
        b = self.abs[name]
        d = np.asarray(q, float) - b["P"]
        c, s = math.cos(math.radians(b["phi"])), math.sin(math.radians(b["phi"]))
        return d[1] * c + d[0] * s, -d[1] * s + d[0] * c

    def to_abs(self, name, ly, lz):
        b = self.abs[name]
        yax, zax = axes(b["phi"])
        return b["P"] + yax * ly + zax * lz

    # ------------------------------------------------------------------ cubes
    def add_cube(self, bone, x, y, z, w, h, d, role, key=None, mirror=False, tag=None):
        w, h, d = int(round(w)), int(round(h)), int(round(d))
        if w < 1 or h < 1 or d < 1:
            return None
        c = Cube(key or self.key(tag or role[:2]), float(x), float(y), float(z), w, h, d, role, mirror)
        self.m.parts[bone].cubes.append(c)
        return c

    def section(self, bone, za, zb, b, t, w, role, bands=True, tag=None, xoff=0.0, top_in=0.18, bot_in=0.15,
                top_frac=0.22, bot_frac=0.24):
        """one transverse slice z in [za, zb], y in [b, t], width w: core + narrower top/bottom bands"""
        h = t - b
        d = zb - za
        w = max(1, int(round(w)))
        out = []
        if not bands or h < 4 or w < 4:
            out.append(self.add_cube(bone, xoff - w / 2, b, za, w, h, d, role, tag=tag))
            return out
        ht = max(1, int(round(h * top_frac)))
        hb = max(1, int(round(h * bot_frac)))
        rt = max(1, int(round(w * top_in)))
        rb = max(1, int(round(w * bot_in)))
        out.append(self.add_cube(bone, xoff - w / 2, b + hb, za, w, h - ht - hb, d, role, tag=tag))
        out.append(self.add_cube(bone, xoff - (w - 2 * rt) / 2, t - ht, za, w - 2 * rt, ht, d, role, tag=tag))
        out.append(self.add_cube(bone, xoff - (w - 2 * rb) / 2, b, za, w - 2 * rb, hb, d, role, tag=tag))
        return [c for c in out if c is not None]

    def slice_bone(self, bone, z0, z1, step, width, role, walls=(), keep=None, max_up=60, max_down=60,
                   min_h=1, bands=True, overlap=0.0, smooth=1, tag=None, top_fn=None, bot_fn=None, spine_s0=0.0,
                   band_kw=None, chunks=None, taper=False):
        """cut bone (local z from z0 to z1, z1 > z0) into slices measured on the silhouette.
        width: float ratio of the slice height, or callable(t in 0..1, h) -> px."""
        allowed = self.allowed(walls, keep)
        b = self.abs[bone]
        yax, zax = axes(b["phi"])
        n = max(1, int(round((z1 - z0) / step)))
        edges = [z0 + (z1 - z0) * i / n for i in range(n + 1)]
        edges = [round(e) for e in edges]
        prof = []
        for i in range(n):
            za, zb = edges[i], edges[i + 1]
            if zb <= za:
                continue
            tops, bots = [], []
            for f in (0.2, 0.5, 0.8):
                zc = za + (zb - za) * f
                q = b["P"] + zax * zc
                tops.append(self.scan(q, yax, allowed, max_up))
                bots.append(self.scan(q, -yax, allowed, max_down))
            prof.append([za, zb, float(np.mean(tops)), float(np.mean(bots))])
        # light smoothing of the measured profile (keeps the steps but drops 1-slice spikes)
        if smooth and len(prof) > 2:
            T = [p[2] for p in prof]
            B = [p[3] for p in prof]
            for i in range(len(prof)):
                lo, hi = max(0, i - 1), min(len(prof), i + 2)
                prof[i][2] = sorted(T[lo:hi])[(hi - lo) // 2]
                prof[i][3] = sorted(B[lo:hi])[(hi - lo) // 2]
        fine = [(za, zb, int(round(t)), -int(round(bt))) for za, zb, t, bt in prof]
        if self.natural and len(prof) > 1:
            # natural Minecraft boxes: the measured profile is only used to size 1-3 whole boxes per bone
            hs = [p_[2] + p_[3] for p_ in prof]
            var = max(hs) / max(1.0, min(hs))
            L = prof[-1][1] - prof[0][0]
            nch = 1 if (var < 1.3 or L < 8) else (2 if (var < 2.2 or L < 26) else 3)
            if chunks:
                nch = chunks
            nch = min(nch, len(prof))
            chunks = []
            for c in range(nch):
                part = prof[c * len(prof) // nch:(c + 1) * len(prof) // nch]
                tops = sorted(p_[2] for p_ in part)
                bots = sorted(p_[3] for p_ in part)
                chunks.append([part[0][0], part[-1][1], tops[len(tops) // 2], bots[len(bots) // 2]])
            if taper and len(chunks) == 3:          # heads: skull -> snout in even steps, no "box + stick"
                chunks[1][2] = (chunks[0][2] + chunks[2][2]) / 2.0
                chunks[1][3] = (chunks[0][3] + chunks[2][3]) / 2.0
            prof = chunks
            bands = False
        cubes = []
        widths = []
        for i, (za, zb, tp, bt) in enumerate(prof):
            t = tp if top_fn is None else top_fn((za + zb) / 2, tp)
            bo = bt if bot_fn is None else bot_fn((za + zb) / 2, bt)
            t, bo = int(round(t)), -int(round(bo))
            if t - bo < min_h:
                c = (t + bo) / 2
                t, bo = int(round(c + min_h / 2)), int(round(c + min_h / 2)) - min_h
            h = t - bo
            tt = (i + 0.5) / len(prof)
            w = width(tt, h) if callable(width) else width * h
            widths.append(max(1, int(round(w))))
            za2 = za - (overlap if i == 0 else 0)
            zb2 = zb + (overlap if i == len(prof) - 1 else 0)
            cubes += self.section(bone, za2, zb2, bo, t, w, role, bands=bands, tag=tag, **(band_kw or {}))
            mid = b["P"] + zax * ((za + zb) / 2)
            self.spine.append((bone, (za + zb) / 2, mid[0], mid[1], t, bo, w))
        self.meta.setdefault(bone, {})["profile"] = [(za, zb, int(round(t)), -int(round(bt))) for za, zb, t, bt in prof]
        self.meta[bone]["widths"] = widths
        self.meta[bone]["fine"] = fine
        return cubes

    # ------------------------------------------------------------------ limbs
    def limb(self, names, joints, x, sizes, parent=None, roles=("thigh", "shin", "foot"), steps=(3, 3, 2),
             fwd_bulge=(0.0, 0.0, 0.0)):
        """chain of segments hanging along local -y. joints: panel points [J0, J1, ...]; sizes per segment:
        (w0, d0, w1, d1) = width/depth at the top and bottom; returns the bone names."""
        J = [self.D(p) for p in joints]
        prev = parent
        for i, nm in enumerate(names):
            a, bb = J[i], J[i + 1]
            d = bb - a
            L = float(np.hypot(*d))
            phi = pitch_down(d / max(L, 1e-6))
            self.bone(nm, prev, a, phi, x)
            w0, d0, w1, d1 = sizes[i]
            ns = 1 if self.natural else steps[i]
            edges = [round(-L * j / ns) for j in range(ns + 1)]
            for j in range(ns):
                ya, yb = edges[j + 1], edges[j]
                if j == 0:
                    yb += 1                                  # overlap into the joint above
                if j == ns - 1:
                    ya -= 1
                t = (j + 0.5) / ns
                ww = w0 + (w1 - w0) * t
                dd = d0 + (d1 - d0) * t
                ww, dd = max(1, int(round(ww))), max(1, int(round(dd)))
                zc = fwd_bulge[i] * (1 - t)
                self.add_cube(nm, -ww / 2, ya, zc - dd / 2, ww, yb - ya, dd, roles[i], tag=roles[i][:2])
            prev = nm
        return names

    def mirror_bone(self, src, dst, dst_parent):
        """right side copy of a left bone subtree (x negated, same UV keys, mirror=True)."""
        a = self.abs[src]
        p = self.m.parts[src]
        cubes = [Cube(c.key, -(c.x + c.w), c.y, c.z, c.w, c.h, c.d, c.role, not c.mirror) for c in p.cubes]
        self.abs[dst] = dict(P=a["P"].copy(), x=-a["x"], phi=a["phi"])
        piv = (-p.pivot[0], p.pivot[1], p.pivot[2])
        self.m.add(dst, dst_parent, piv, p.rot, cubes)
        return dst

    def mirror_tree(self, root_src, map_name):
        """mirror every bone under root_src (inclusive); map_name(old) -> new name"""
        order = [n for n in self.m.order if self._under(n, root_src)]
        for n in order:
            par = self.m.parts[n].parent
            newpar = map_name(par) if par is not None and self._under(par, root_src) else par
            self.mirror_bone(n, map_name(n), newpar)

    def _under(self, n, root):
        while n is not None:
            if n == root:
                return True
            n = self.m.parts[n].parent
        return False

    # ------------------------------------------------------------------ finish
    def finish(self):
        m = self.m
        m.height_ref = m.bounds()[1][1]
        m.px_k = 1
        return m


# ---------------------------------------------------------------------- silhouette (software) + IoU
def side_silhouette(m, ppu=4.0, pose=None):
    """union of every cube projected on the side plane (z, y). Returns (bool image, (z0, y_top)) where
    pixel (i, j) covers design z = z0 + i/ppu, y = y_top - j/ppu. Ground at y=0."""
    from PIL import Image, ImageDraw
    polys = []
    zs, ys = [], []
    for n in m.order:
        for c in m.parts[n].cubes:
            pts = m.cube_corners(n, c, pose)
            P = np.array([[-p[2], -p[1]] for p in pts.values()])     # (z fwd, y up)
            hull = _hull(P)
            polys.append(hull)
            zs += list(P[:, 0])
            ys += list(P[:, 1])
    z0, z1, y0, y1 = min(zs), max(zs), min(ys), max(ys)
    W, H = int(math.ceil((z1 - z0) * ppu)) + 2, int(math.ceil((y1 - min(0.0, y0)) * ppu)) + 2
    im = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(im)
    for hpts in polys:
        dr.polygon([((z - z0) * ppu, (y1 - y) * ppu) for z, y in hpts], fill=255)
    return np.asarray(im) > 0, (z0, y1)


def _hull(P):
    pts = sorted(set((round(float(a), 5), round(float(b), 5)) for a, b in P))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def crop(m):
    ys, xs = np.nonzero(m)
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def iou(ref, cand, search=0.06, norm="height"):
    """IoU of two side silhouettes after a uniform scale and the best small shift.
    norm="height": bbox heights made equal, both standing on their lowest row, horizontal search.
    norm="length": bbox lengths made equal (skill: normalised by length), left edges aligned, vertical search
    around the ground line. Returns (iou, overlay RGB array: white = both, red = reference only, blue = model)."""
    from PIL import Image
    A = crop(ref)
    B = crop(cand)
    if norm == "length":
        s = A.shape[1] / B.shape[1]
        nw, nh = A.shape[1], max(1, int(round(B.shape[0] * s)))
    else:
        s = A.shape[0] / B.shape[0]
        nw, nh = max(1, int(round(B.shape[1] * s))), A.shape[0]
    B = np.asarray(Image.fromarray((B * 255).astype(np.uint8)).resize((nw, nh), Image.BILINEAR)) > 127
    padx = int(max(A.shape[1], B.shape[1]) * search) + 6
    pady = int(max(A.shape[0], B.shape[0]) * search) + 6
    Ww = max(A.shape[1], B.shape[1]) + 2 * padx
    Hh = max(A.shape[0], B.shape[0]) + 2 * pady
    ca = np.zeros((Hh, Ww), bool)
    ax0 = (Ww - A.shape[1]) // 2
    ay1 = Hh - pady                                   # both stand on the same ground row
    ca[ay1 - A.shape[0]:ay1, ax0:ax0 + A.shape[1]] = A
    best = None
    if norm == "length":
        dxs, dys = range(-3, 4), range(-pady + 1, pady)
    else:
        dxs, dys = range(-padx + 1, padx), range(-2, 3)
    for dy in dys:
        for dx in dxs:
            x0 = (Ww - B.shape[1]) // 2 + dx
            y1 = ay1 + dy
            if x0 < 0 or x0 + B.shape[1] > Ww or y1 - B.shape[0] < 0 or y1 > Hh:
                continue
            cb = np.zeros((Hh, Ww), bool)
            cb[y1 - B.shape[0]:y1, x0:x0 + B.shape[1]] = B
            inter = (ca & cb).sum()
            uni = (ca | cb).sum()
            v = inter / max(1, uni)
            if best is None or v > best[0]:
                best = (v, cb)
    v, cb = best
    ov = np.zeros((Hh, Ww, 3), np.uint8)
    ov[ca & cb] = (230, 230, 230)
    ov[ca & ~cb] = (255, 70, 90)        # reference only (missing in the model)
    ov[~ca & cb] = (60, 160, 255)       # model only (extra)
    return float(v), ov
