"""InGen Genes 2.0.17 - HD painter: the texture is painted OVER the faces of the finished model, at F texture pixels
per model pixel (F = 4 by default, so a 128x256 atlas becomes 512x1024).

Why it works without touching the geometry: GeckoLib (like vanilla) turns the box UVs of the .geo.json into
fractions of `texture_width` / `texture_height`, so a PNG F times larger keeps exactly the same mapping and just
gets F x F texture pixels on every model pixel.

How a texel gets its colour (all vectorised per face):
  * every texel knows where it sits on the model: bone-local position, absolute rest-pose position, and two
    body coordinates measured on the model itself:  s = arc length along the spine (tail tip -> snout) and
    g = girth (0 ventral midline .. 1 dorsal midline), so patterns wrap continuously around every box;
  * countershading from style17 (back -> flank -> belly with a stepped, wavy belly line);
  * pattern layers from style17 (3D-noise blotches, bands along the spine, flank stripes), quantised to half a
    model pixel so their edges step like the voxels of the sheet; no random per-pixel noise;
  * skin: staggered 1 px scale cells with a light top row and a dark seam (voxel feel of the sheet), or rows of
    overlapping feathers with a pale rim and a shadow under each row;
  * parts drawn by role: feather plates (rachis, bars, pale tip, ragged cut-out tip), frills / sails / plates /
    crests (veins, rims, pointed cut-out outline), horns, claws and teeth (pointed cut-outs), beaks, wing membrane;
  * head marks: eye (iris, slit pupil, rim, glint, brow), nostril, lip line.
Cut-outs use alpha 0: GeckoLib renders entities with entityCutoutNoCull.
Sex and biome variants recolour the same painting (female duller, desert sandier, arctic paler / bluer)."""
import colorsys
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import paint as P            # noqa: E402  (FACE_CORNERS, face_rects)
from style17 import STYLE    # noqa: E402

F_DEFAULT = 4
MAX_SIDE = 4096
SAND, SNOW, BARK = np.array((203, 168, 118.)), np.array((226, 232, 240.)), np.array((58, 36, 24.))

SPINE = re.compile(r"^(body|head|jaw|neck|tail|neck_\d+|tail_\d+)$")
LIMB = re.compile(r"(thigh|shin|_foot$|_toe$|_claw$|sickle|_arm$|forearm|_hand$|_upper$|_lower$|_leg$|leg_foot)")
SKIN_ROLES = {"torso", "neck", "tail", "head", "jaw", "snout", "skin", "mouth"}
LIMB_ROLES = {"thigh", "shin", "foot", "toe", "arm"}
PLUMES = {"plume", "remex", "vane", "tuft"}


def factor(m):
    f = F_DEFAULT
    while f > 1 and max(m.tex_w, m.tex_h) * f > MAX_SIDE:
        f //= 2
    return f


# ------------------------------------------------------------------------------------------- colour helpers
def arr(c):
    return np.asarray(c, float)


def mix(a, b, t):
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.asarray(t, float)
    if t.ndim:
        t = t[..., None]
    return a * (1 - t) + b * t


def sat_scale(c, f, v=1.0):
    r, g, b = (x / 255.0 for x in c)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(h, max(0.0, min(1.0, l * v)), max(0.0, min(1.0, s * f)))
    return np.array((r * 255, g * 255, b * 255))


def lum(c):
    c = np.asarray(c, float)
    return c[..., 0] * 0.299 + c[..., 1] * 0.587 + c[..., 2] * 0.114


# ------------------------------------------------------------------------------------------- noise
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


# ------------------------------------------------------------------------------------------- variants
def variant_color(c, variant, male, lo, hi):
    c = np.asarray(c, float)
    t = (lum(c) - lo) / max(1.0, hi - lo)
    c = sat_scale(c, 1.08, 1.0)
    if variant == "desert":
        c = mix(c, SAND, 0.42) if t > 0.25 else mix(c, BARK, 0.25)
    elif variant == "arctic":
        c = mix(c, SNOW, 0.55) if t > 0.25 else mix(c, (40, 52, 70), 0.45)
    if not male:
        c = sat_scale(c, 0.62)
        mean = (lo + hi) / 2
        lc = lum(c)
        target = mean + (lc - mean) * 0.82
        c = c * (target / max(1.0, lc))
    return np.clip(c, 0, 255)


# ------------------------------------------------------------------------------------------- painter
class PainterHD:
    def __init__(self, model, variant="forest", male=True, F=None):
        self.m = model
        self.sp = model.id
        self.variant, self.male = variant, male
        self.F = F or factor(model)
        st = dict(STYLE[self.sp])
        self.st = st
        cols = {k: arr(v) for k, v in st.items() if isinstance(v, tuple) and len(v) == 3 and k != "iris"}
        L = [lum(v) for v in cols.values()]
        lo, hi = min(L), max(L)
        self.c = {k: variant_color(v, variant, male, lo, hi) for k, v in cols.items()}
        if not male:      # female: belly a touch lighter
            self.c["belly"] = np.clip(self.c["belly"] * 1.04, 0, 255)
        self.iris = arr(st.get("iris", (230, 160, 40)))
        self.seed = 1000 + sum(map(ord, self.sp))         # pattern does not change with sex / biome
        self.spec = getattr(model, "spec16", {}) or {}
        self.feathered = set(st.get("feathered", ()))
        self._w = {}
        self._prep()

    # --------------------------------------------------------------- model analysis
    def world(self, bone):
        if bone not in self._w:
            self._w[bone] = self.m.world(bone)
        return self._w[bone]

    def spine_of(self, bone):
        b = bone
        while b is not None and not SPINE.match(b):
            b = self.m.parts[b].parent
        return b

    def _prep(self):
        m = self.m
        self.s0 = {}
        for n in m.order:
            if not SPINE.match(n):
                continue
            par = m.parts[n].parent
            self.s0[n] = (self.s0.get(par, 0.0) + m.parts[n].pivot[2]) if par in self.s0 else 0.0
        # skin boxes per spine bone (cross-section bounds for the girth)
        self.skin = {}
        for n in m.order:
            cs = [c for c in m.parts[n].cubes if c.role in SKIN_ROLES]
            if cs:
                self.skin[n] = cs
        # hip height (limb colouring)
        ys = [m.world(n)[1][1] for n in m.order if n.endswith(("thigh", "_upper", "_leg"))]
        self.hip = max(1.0, -min(ys)) if ys else 8.0
        self.limb_root = {}
        for n in m.order:
            if LIMB.search(n):
                r = n
                while m.parts[r].parent is not None and LIMB.search(m.parts[r].parent):
                    r = m.parts[r].parent
                self.limb_root[n] = r
        # stego plates: the 2-3 stacked boxes of one plate share their centre; colour / cut the plate as a whole
        self.stack = {}
        for n in m.order:
            groups = {}
            for c in m.parts[n].cubes:
                if c.role == "plate":
                    groups.setdefault(round(2 * (c.z + c.d / 2.0)), []).append(c)
            for grp in groups.values():
                y0 = min(c.y for c in grp)
                y1 = max(c.y + c.h for c in grp)
                d0 = max(c.d for c in grp)
                for c in grp:
                    self.stack[id(c)] = (y0, y1, d0, c.z + c.d / 2.0)
        self.spike_len = {n: max(1.0, -min(c.y for c in m.parts[n].cubes)) for n in m.order
                          if m.parts[n].cubes and n.startswith("frill_") and n.count("_") == 2}
        self.frill_r = {n: max(1.0, max(max(abs(c.z), abs(c.z + c.d)) for c in m.parts[n].cubes)) for n in m.order
                        if m.parts[n].cubes and n.startswith("frill_") and n.count("_") == 1}
        def _wl(n):
            cs = [c for c in m.parts[n].cubes if c.role == "wing_bone"] if n in m.parts else []
            return max((-c.y for c in cs), default=0.0)
        self.wing_L1, self.wing_L2 = _wl("wing_l_1"), _wl("wing_l_2")
        hd = [c for c in m.parts["head"].cubes] if "head" in m.parts else []
        self.head_top = max((c.y + c.h for c in hd), default=0)
        self.head_bot = min((c.y for c in hd), default=0)

    # --------------------------------------------------------------- texel coordinates
    @staticmethod
    def local_corners(c):
        x0, x1 = c.x, c.x + c.w
        y0, y1 = c.y, c.y + c.h
        z0, z1 = c.z, c.z + c.d
        out = {}
        for ix in (0, 1):
            for iy in (0, 1):
                for iz in (0, 1):
                    out[(ix, iy, iz)] = np.array([x0 if ix == 0 else x1, y1 if iy == 0 else y0, z1 if iz == 0 else z0])
        return out

    def face_points(self, bone, c, face, rw, rh):
        lc = self.local_corners(c)
        TL, TR, BL, BR = (lc[k] for k in P.FACE_CORNERS[face])
        u = (np.arange(rw) + 0.5) / rw
        v = (np.arange(rh) + 0.5) / rh
        top = TL[None, :] * (1 - u)[:, None] + TR[None, :] * u[:, None]
        bot = BL[None, :] * (1 - u)[:, None] + BR[None, :] * u[:, None]
        G = top[None] * (1 - v)[:, None, None] + bot[None] * v[:, None, None]
        R, t = self.world(bone)
        Mv = np.stack([G[..., 0], -G[..., 1], -G[..., 2]], -1)
        W = Mv @ R.T + t
        return G, np.stack([W[..., 0], -W[..., 1], -W[..., 2]], -1)

    def girth(self, bone, c, face, G):
        """0 = ventral midline .. 1 = dorsal midline, measured on the bone's own boxes"""
        lx, ly, lz = G[..., 0], G[..., 1], G[..., 2]
        cs = self.skin.get(bone)
        if cs:
            top = np.full(lz.shape, -1e9)
            bot = np.full(lz.shape, 1e9)
            for k in cs:
                cov = (lz >= k.z - 0.01) & (lz <= k.z + k.d + 0.01)
                top = np.where(cov, np.maximum(top, k.y + k.h), top)
                bot = np.where(cov, np.minimum(bot, k.y), bot)
            top = np.where(top < -1e8, c.y + c.h, top)
            bot = np.where(bot > 1e8, c.y, bot)
        else:
            top, bot = np.full(lz.shape, c.y + c.h), np.full(lz.shape, c.y)
        hf = np.clip((ly - bot) / np.maximum(1.0, top - bot), 0, 1)
        xc = c.x + c.w / 2.0
        e = np.clip(np.abs(lx - xc) / max(0.5, c.w / 2.0), 0, 1)
        if face == "top":
            return np.clip(0.12 + 0.76 * hf + 0.12 * (1 - e), 0, 1)
        if face == "bottom":
            return np.clip(0.12 * e + 0.76 * hf, 0, 1)
        return 0.12 + 0.76 * hf

    @staticmethod
    def micro_ab(face, G):
        lx, ly, lz = G[..., 0], G[..., 1], G[..., 2]
        if face in ("east", "west"):
            return lz, ly
        if face in ("top", "bottom"):
            return lz, lx
        return lx, ly

    # --------------------------------------------------------------- body surface
    def countershade(self, g, A, kind="body"):
        c = self.c
        wob = (fbm(A, 4.0, self.seed + 5) - 0.5) * 0.14
        bl = self.st.get("belly_line", 0.36) + wob
        # 4 stepped tones from flank to back (pixel-art bands, not a smooth gradient)
        t = np.clip((g - bl) / np.maximum(0.05, 0.92 - bl), 0, 1)
        t = np.floor(t * 4) / 3.0
        col = mix(c["flank"], c["back"], np.clip(t, 0, 1) ** 1.2)
        # belly: light, a step lighter at the midline
        tb = np.clip(g / np.maximum(0.05, bl), 0, 1)
        belly = mix(c["belly"] * 1.05, c["belly"] * 0.94, np.floor(tb * 3) / 2.0)
        under = (g < bl)[..., None]
        col = np.where(under, belly, col)
        # one-step darker seam right above the belly edge (the sheet's dark rim)
        seam = ((g >= bl) & (g < bl + 0.05))[..., None]
        col = np.where(seam, col * 0.9, col)
        # skin folds on the belly / throat: thin darker lines across the body every ~1.5 px
        fold = under[..., 0] & ((A[..., 1] * 0.66 + fbm(A, 3.0, self.seed + 9) * 0.6) % 1.0 < 0.14)
        col = np.where(fold[..., None], col * 0.9, col)
        return col

    def layers(self, col, g, A, s, bone):
        st = self.st
        part = "tail" if bone.startswith("tail") else ("neck" if bone.startswith("neck") else
                                                        ("head" if bone in ("head", "jaw") else "body"))
        for i, L in enumerate(st.get("layers", ())):
            kind = L["kind"]
            target = self.c[L.get("color", "dark")]
            gmin, gmax = L.get("gmin", 0.4), L.get("gmax", 1.01)
            gj = g + (fbm(A, 3.0, self.seed + 90 + i) - 0.5) * 0.16
            win = (gj >= gmin) & (gj <= gmax)
            if kind == "blotch":
                n = fbm(A, L["scale"], self.seed + 10 * i)
                hit = win & (n > L["thr"])
                core = hit & (n > L["thr"] + 0.06)
                col = np.where(hit[..., None], mix(col, target, 0.78), col)
                col = np.where(core[..., None], mix(col, target, 0.6), col)
            elif kind == "osteo":
                # ankylosaur armour: a grid of osteoderms, each with a pale knob in a dark ring
                if not hasattr(self, "_ab") or self._ab is None:
                    continue
                a, b = self._ab
                cs = L.get("cell", 3.0)
                row = np.floor(b / cs)
                off = np.where(row % 2 == 1, cs / 2, 0.0)
                u = ((a + off) / cs) % 1.0 - 0.5
                v = (b / cs) % 1.0 - 0.5
                d = np.hypot(u, v)
                keep = cellhash(np.floor((a + off) / cs), row, self.seed + 91) < L.get("density", 1.0)
                ring = win & (d > 0.36)
                knob = win & keep & (d < L.get("knob", 0.17))
                col = np.where(ring[..., None], col * 0.72, col)
                col = np.where(knob[..., None], mix(col, target, 0.85), col)
                lit = knob & (v < -0.05)                                   # light from above on the knob
                col = np.where(lit[..., None], col * 1.08, col)
            elif kind in ("bands", "stripes"):
                if s is None:
                    continue
                parts = L.get("parts")
                if parts and part not in parts:
                    continue
                if kind == "bands" and part == "head":
                    continue
                per = L["period"]
                ph = s / per + (fbm(A, 2.5, self.seed + 70 + i) - 0.5) * L.get("wob", 0.6)
                band = (ph - np.floor(ph)) < L["width"]
                if kind == "bands":
                    # bands narrow towards the flank: deeper on the back
                    depth = gmin + (1 - gmin) * np.abs((ph - np.floor(ph)) / max(0.05, L["width"]) - 0.5) * 0.9
                    hit = band & (gj >= depth)
                else:
                    hit = band & win
                col = np.where(hit[..., None], mix(col, target, 0.85), col)
        return col

    def skin_micro(self, col, face, G, feather, A):
        F = self.F
        a, b = self.micro_ab(face, G)
        px = 1.0 / F                                         # one texture pixel in model px
        if feather:
            fh = 1.5
            row = np.floor(b / fh)
            fw = 2.0 + cellhash(row, row * 0 + 3, self.seed + 11)          # feather width varies per row
            off = cellhash(row, row * 0 + 5, self.seed + 13) * fw
            u = ((a + off) / fw) % 1.0                       # across the feather
            v = (b / fh) % 1.0                               # 0 = lower edge (tip) .. 1 = base
            tipcurve = 0.18 * (2 * u - 1) ** 2               # rounded tip
            rim = (v >= tipcurve) & (v < tipcurve + 1.1 * px / fh)
            shadow = (v < tipcurve) | ((v >= tipcurve + 1.1 * px / fh) & (v < tipcurve + 2.1 * px / fh) & (u > 0.8))
            tone = 0.95 + 0.08 * cellhash(np.floor((a + off) / fw), row, self.seed + 3)
            out = col * tone[..., None]
            out = np.where(rim[..., None], mix(out, self.c["light"], 0.22) * 1.04, out)
            out = np.where(shadow[..., None], out * 0.88, out)
            return out
        # voxel cells (1 model px, aligned like the voxels of the sheet): per-cell tone, faint bevel
        cs = 1.0
        ca, cb = np.floor(a / cs), np.floor(b / cs)
        u = (a / cs) % 1.0
        v = (b / cs) % 1.0
        tone = 0.955 + 0.09 * cellhash(ca, cb, self.seed + 7)
        out = col * tone[..., None]
        top = v > 1 - px * 1.01
        bot = v < px * 0.99
        out = np.where(top[..., None], out * 1.035, out)
        out = np.where(bot[..., None], out * 0.955, out)
        return out

    def body(self, bone, c, face, G, A):
        sp = self.spine_of(bone) or bone
        g = self.girth(bone, c, face, G) if SPINE.match(bone) else self.girth_generic(c, face, G)
        s = (self.s0.get(bone, 0.0) + G[..., 2]) if bone in self.s0 else None
        col = self.countershade(g, A)
        if bone in ("head", "jaw"):
            col = self.head_colour(bone, c, face, G, A, g, col)
        self._ab = self.micro_ab(face, G)
        col = self.layers(col, g, A, s, sp)
        self._ab = None
        feather = c.role in self.feathered or (c.role in ("torso", "neck", "tail") and c.role in self.feathered)
        if bone in ("head", "jaw") and "head" not in self.feathered:
            feather = False
        return self.skin_micro(col, face, G, feather, A)

    def girth_generic(self, c, face, G):
        lx, ly = G[..., 0], G[..., 1]
        hf = np.clip((ly - c.y) / max(1.0, c.h), 0, 1)
        if face == "top":
            return np.full(ly.shape, 0.95)
        if face == "bottom":
            return np.full(ly.shape, 0.05)
        return 0.15 + 0.7 * hf

    def head_colour(self, bone, c, face, G, A, g, col):
        cc = self.c
        if bone == "jaw":
            base = mix(cc["jaw"], cc["jaw"] * 0.86, np.clip(1 - g, 0, 1) * 0)
            return np.where((g > 0.8)[..., None], mix(base, cc["snout"], 0.4), base)
        Z = A[..., 2]
        z0 = self.spec.get("mouth_z0", -1e9)
        ez = self.spec.get("eye", (z0 + 4, 0))[0]
        fwd = np.clip((Z - ez) / 6.0, 0, 1)                 # 0 behind the eye .. 1 towards the snout
        top = mix(cc["head_top"], cc["snout"], fwd * 0.6)
        mid = mix(cc["flank"], cc["snout"], fwd)
        low = cc["jaw"]
        out = np.where((g > 0.66)[..., None], top, mid)
        out = np.where((g < 0.3)[..., None], mix(mid, low, 0.75), out)
        return out

    # --------------------------------------------------------------- limbs
    def limb(self, bone, c, face, G, A):
        cc = self.c
        Y = A[..., 1]
        t = np.clip(Y / self.hip, 0, 1.2)                     # 1 at the hip .. 0 on the ground
        g = self.girth_generic(c, face, G)
        upper = self.countershade(np.clip(0.42 + 0.3 * (g - 0.5) + 0.25 * (t - 0.7), 0, 1), A)
        upper = self.layers(upper, np.full(t.shape, 0.6), A, None, "body")
        lower = mix(cc["leg_lo"], cc["flank"], 0.25)
        k = np.clip((t - 0.22) / 0.4, 0, 1)
        k = np.floor(k * 3) / 2.0
        col = mix(lower, upper, np.clip(k, 0, 1))
        if c.role in ("foot", "toe") or bone.endswith(("_foot", "_toe")):
            col = mix(col, cc["foot"], 0.75)
        feather = c.role in self.feathered and c.role in ("thigh", "arm")
        return self.skin_micro(col, face, G, feather, A)

    # --------------------------------------------------------------- special parts
    def keratin(self, c, face, G, role):
        """claws / horns / teeth: pointed cut-out, dark base -> light tip"""
        lx, ly, lz = G[..., 0], G[..., 1], G[..., 2]
        tip = getattr(c, "tip", None)
        if role == "tooth":
            base, light = np.array((214, 204, 180.)), np.array((246, 242, 226.))
            # pointing down for upper teeth (cube under the lip), up for lower teeth
            t = (ly - c.y) / max(0.5, c.h)                   # 0 bottom .. 1 top
            up = c.y >= 0 and False
            frac = t if not up else 1 - t
            across = np.abs((lz - c.z) / max(0.5, c.d) - 0.5) * 2
            alpha = across <= 0.25 + 0.85 * frac
            col = mix(light, base, np.clip(frac, 0, 1) * 0.7)
            return col, alpha
        if role == "claw":
            dark = mix(self.c["foot"], np.array((40, 34, 30.)), 0.5)
            light = np.array((196, 184, 160.))
            if c.d >= c.h:                                   # pointing forward
                t = np.clip((lz - c.z) / max(0.5, c.d), 0, 1)
                across = np.abs((ly - c.y) / max(0.5, c.h) - 0.5) * 2
            else:                                            # pointing down
                t = np.clip(1 - (ly - c.y) / max(0.5, c.h), 0, 1)
                across = np.abs((lz - c.z) / max(0.5, c.d) - 0.5) * 2
            alpha = across <= 1.05 - 0.55 * t ** 2
            col = mix(dark, light, np.clip(t - 0.35, 0, 1) * 1.4)
            return col, alpha
        # horn: ivory, darker base, faint growth rings
        ivory = np.array((228, 216, 190.))
        base = mix(self.c["dark"], ivory, 0.45)
        if tip == "down":
            t = np.clip(1 - (ly - c.y) / max(0.5, c.h), 0, 1)
        elif tip == "up":
            t = np.clip((ly - c.y) / max(0.5, c.h), 0, 1)
        else:
            t = np.clip((ly - c.y) / max(0.5, c.h), 0, 1) * 0.5 + 0.5
        col = mix(base, ivory, 0.4 + 0.6 * t)
        ring = ((ly * self.F).astype(int) % 5 == 0)
        col = np.where(ring[..., None], col * 0.92, col)
        return col, np.ones(t.shape, bool)

    def plate_shape(self, c, G, along_axis, sign):
        """free end of a thin plate (feather / spike / plate): 0 at the base .. 1 at the tip and the
        across position -1..1; used for the pointed / ragged cut-out"""
        lx, ly, lz = G[..., 0], G[..., 1], G[..., 2]
        if along_axis == "y":
            t = (ly - c.y) / max(0.5, c.h)
            t = 1 - t if sign < 0 else t
            if c.d >= c.w:
                across = (lz - c.z) / max(0.5, c.d) * 2 - 1
            else:
                across = (lx - c.x) / max(0.5, c.w) * 2 - 1
        elif along_axis == "x":
            t = (np.abs(lx) - min(abs(c.x), abs(c.x + c.w))) / max(0.5, c.w)
            across = (lz - c.z) / max(0.5, c.d) * 2 - 1
        else:
            t = (lz - c.z) / max(0.5, c.d)
            t = 1 - t if sign < 0 else t
            across = (ly - c.y) / max(0.5, c.h) * 2 - 1
        return np.clip(t, 0, 1), np.clip(across, -1, 1)

    def plume(self, bone, c, face, G, A):
        tip = getattr(c, "tip", "down")
        axis, sign = {"down": ("y", -1), "up": ("y", 1), "out": ("x", 1), "back": ("z", -1)}.get(tip, ("y", -1))
        t, across = self.plate_shape(c, G, axis, sign)
        pl = self.st.get("plume", dict(base="flank", bars="dark", tip="light"))
        cc = self.c
        base = cc[pl["base"]]
        # contour feathers take the body colour where they sit
        if c.role == "plume":
            g = np.full(t.shape, 0.55)
            base = self.layers(self.countershade(g + 0.1 * (1 - t), A), g, A, None, "body")
        col = np.broadcast_to(base, t.shape + (3,)).copy() if np.ndim(base) == 1 else base
        if c.role in ("remex", "vane"):
            along = t * max(c.h if axis == "y" else (c.w if axis == "x" else c.d), 1)
            ph = (along + np.abs(across) * 0.7) / 3.0
            bar = ((ph - np.floor(ph)) < 0.28) & (t > 0.3) & (t < 0.8)
            col = np.where(bar[..., None], mix(col, cc[pl["bars"]], pl.get("bar_k", 0.5)), col)
            rach = np.abs(across) < 0.5 / max(1.0, (c.d if axis != "z" else c.h) * self.F / 2)
            col = np.where(rach[..., None], col * 0.82, col)
        light = cc[pl["tip"]]
        col = np.where((t > 0.8)[..., None], mix(col, light, 0.6), col)
        col = np.where((t < 0.15)[..., None], col * 0.8, col)
        edge = np.abs(across) > 0.86
        col = np.where(edge[..., None], col * 0.84, col)
        # ragged tip: the free end is cut in a soft point
        alpha = (t < 0.78) | (np.abs(across) < 1.0 - (t - 0.78) * 3.2)
        return col, alpha

    def ornament(self, bone, c, face, G, A, role):
        cc, st = self.c, self.st
        tip = getattr(c, "tip", "up")
        lx, ly, lz = G[..., 0], G[..., 1], G[..., 2]
        if role == "sail":
            sl = st.get("sail", {})
            t = np.clip((A[..., 1] - 20) / 40.0, 0, 1)
            hf = (ly - c.y) / max(1.0, c.h)
            col = mix(cc[sl.get("base", "dark")], cc[sl.get("top", "accent")], np.clip(hf * 1.6 - 0.2, 0, 1))
            col = np.floor(col / 6) * 6
            rib = (np.floor(lz * self.F) % (3 * self.F) == 0)
            col = np.where(rib[..., None], mix(col, cc[sl.get("rib", "accent2")], 0.6), col)
            spot = fbm(A, 2.5, self.seed + 55) > 0.62
            col = np.where(spot[..., None], col * 0.82, col)
            alpha = np.ones(t.shape, bool)
            if face not in ("bottom",):
                # spiky upper edge: every spine ends in a point
                ph = (lz * 1.0 / 3.0) % 1.0
                alpha = hf < 0.9 + 0.1 * (1 - np.abs(ph - 0.5) * 2)
            return col, alpha
        if role == "plate":
            pl = st.get("plate", {})
            y0, y1, d0, zc = self.stack.get(id(c), (c.y, c.y + c.h, c.d, c.z + c.d / 2.0))
            t = np.clip((ly - y0) / max(1.0, y1 - y0), 0, 1)              # 0 base .. 1 tip of the whole plate
            across = (lz - zc) / max(0.5, d0 / 2.0)
            width = np.where(t < 0.35, 0.82 + 0.18 * t / 0.35, 1.0 - (t - 0.35) / 0.65 * 0.94)
            a_ = np.abs(across) / np.maximum(0.06, width)
            col = mix(cc[pl.get("centre", "accent2")], cc[pl.get("base", "accent")], np.clip(a_ * 1.4 - 0.2, 0, 1))
            vein = (np.abs(((across * 2.2 + 0.3 * t) % 1.0) - 0.5) < 0.07) & (t < 0.8)
            col = np.where(vein[..., None], col * 0.82, col)
            edge = (a_ > 0.8) | (t > 0.93)
            col = np.where(edge[..., None], mix(col, arr(pl.get("edge", (140, 46, 26))), 0.7), col)
            col = np.where((t < 0.1)[..., None], mix(col, cc["back"], 0.55), col)
            alpha = a_ <= 1.0
            return col, alpha
        if role == "frill" and self.sp == "dilophosaurus":
            if bone in self.spike_len:                                   # one spine of the fan
                L = self.spike_len[bone]
                t = np.clip(-ly / L, 0, 1)
                across = (lz - (c.z + c.d / 2.0)) / max(0.5, c.d / 2.0)
                col = mix(mix(cc["light"], cc["accent2"], 0.6), cc["accent2"], np.clip(t / 0.35, 0, 1))
                col = np.where((t > 0.45)[..., None], mix(cc["accent2"], cc["accent"], np.clip((t - 0.45) / 0.2, 0, 1)),
                               col)
                col = np.where((np.abs(across) > 0.7)[..., None], col * 0.8, col)
                alpha = (t < 0.82) | (np.abs(across) < 1.0 - (t - 0.82) * 5.0)
                return col, alpha
            R = self.frill_r.get(bone, 8.0)                              # membrane between the spines
            r = np.clip(np.hypot(ly, lz) / R, 0, 1)
            ang = np.arctan2(ly, lz)
            col = mix(mix(cc["light"], cc["accent2"], 0.5), cc["accent"], np.clip((r - 0.35) / 0.5, 0, 1))
            ray = (np.floor(ang * 5.0) % 2 == 0)
            col = np.where(ray[..., None], col * 0.88, col)
            return col, np.ones(r.shape, bool)
        if role in ("frill", "crest"):
            key = "frill" if role == "frill" else "crest"
            fr = st.get(key, {})
            if self.sp == "dilophosaurus" and role == "frill":
                # fan of red / yellow / cream spines radiating from the neck
                ang = np.arctan2(A[..., 1] - 18.0, A[..., 2] - 0.0)
                k = np.floor(ang * 12) % 3
                col = np.where((k == 0)[..., None], cc["accent"], np.where((k == 1)[..., None], cc["accent2"],
                                                                         mix(cc["accent2"], cc["light"], 0.6)))
                hf = (ly - c.y) / max(1.0, c.h) if tip != "back" else (lz - c.z) / max(1.0, c.d)
                col = np.where((hf < 0.25)[..., None], mix(col, cc["dark"], 0.35), col)
                return col, np.ones(hf.shape, bool)
            if role == "crest":
                base = cc[fr.get("base", "accent")]
                hf = (ly - c.y) / max(1.0, c.h)
                col = mix(base * 0.8, base * 1.08, np.clip(hf, 0, 1))
                stripe = np.abs(hf - 0.55) < 0.12
                col = np.where(stripe[..., None], mix(col, cc[fr.get("stripe", "accent2")], 0.7), col)
                return col, np.ones(hf.shape, bool)
            # ceratopsian frill: rust shield, dark rim, faint radial veins
            base = cc[fr.get("base", "accent")]
            rnd = fbm(A, 3.0, self.seed + 33)
            col = mix(base * 0.88, base * 1.1, rnd)
            hf = (ly - c.y) / max(1.0, c.h)
            col = np.where((hf > 0.86)[..., None], mix(col, cc[fr.get("rim", "dark")], 0.6), col)
            vein = (np.floor(lx * self.F) % (3 * self.F) == 0)
            col = np.where(vein[..., None], col * 0.86, col)
            return col, np.ones(hf.shape, bool)
        if role == "scute":
            g = np.full(ly.shape, 0.8)
            col = self.layers(self.countershade(g, A), g, A, None, "body")
            sc = st.get("scute")
            u = np.clip((lz - c.z) / max(0.5, c.d), 0, 1)
            v = np.clip((ly - c.y) / max(0.5, c.h), 0, 1)
            if sc:      # ankylosaur osteoderms: pale knob in a darker ring
                d = np.hypot(u - 0.5, v - 0.6)
                col = np.where((d < 0.3)[..., None], mix(col, cc[sc["knob"]], 0.75), col * 0.85)
            else:
                col = np.where((v > 0.7)[..., None], col * 1.1, col * 0.95)
            return self.skin_micro(col, face, G, False, A), np.ones(u.shape, bool)
        if role == "club":                     # dark knobby club with pale blotches (like the sheet)
            n = fbm(A, 2.0, self.seed + 21)
            col = mix(mix(cc["back"], cc["accent"], 0.45) * 0.9, mix(cc["back"], cc["accent"], 0.45) * 1.12, n)
            pale = fbm(A, 2.6, self.seed + 23) > 0.58
            col = np.where(pale[..., None], mix(col, cc["light"], 0.55), col)
            return self.skin_micro(col, face, G, False, A), np.ones(n.shape, bool)
        if role == "beak":
            col = mix(cc["dark"], np.array((70, 62, 54.)), 0.5)
            col = np.broadcast_to(col, ly.shape + (3,)) * (1.12 if face == "top" else 0.96)
            return col, np.ones(ly.shape, bool)
        if role in ("wing_membrane", "wing_bone"):
            return self.wing(bone, c, face, G, A, role)
        return None

    # --------------------------------------------------------------- pterosaur wing (2.0.17, after the sheet)
    def wing(self, bone, c, face, G, A, role):
        """membrane: rust near the leading edge, mottled brown middle, cream band, dark serrated trailing edge,
        stepped in voxel blocks along the span; underside paler. Leading-edge bone: cream with dark joints."""
        st, cc = self.st, self.c
        wg = st.get("wing", {})
        lx, ly, lz = G[..., 0], G[..., 1], G[..., 2]
        span = -ly + (self.wing_L1 if bone.endswith("_2") else 0.0)        # 0 at the shoulder .. tip
        Ltot = max(1.0, self.wing_L1 + self.wing_L2)
        R = self.world(bone)[0]
        nw = R @ np.array(P.NORMALS[face], float)
        under = nw[1] > 0.35                                              # faces the ground in flight
        if role == "wing_bone":
            col = np.broadcast_to(cc[wg.get("lead", "accent2")], ly.shape + (3,)).astype(float)
            col = col * (0.82 if under else 1.0)
            joint = (np.abs(span - self.wing_L1) < 1.2) | (span > Ltot - 1.5)
            col = np.where(joint[..., None], mix(col, cc["dark"], 0.55), col)
            blk = np.floor(span / 3.0) % 2 == 0
            col = np.where(blk[..., None], col * 0.95, col)
            return col, np.ones(ly.shape, bool)
        u = np.clip((-1.0 - lz) / max(1.0, c.d), 0, 1)                    # 0 at the bone .. 1 trailing edge
        sb = np.floor(span / 2.0)                                         # 2 px voxel blocks along the span
        rnd = fbm(np.stack([np.zeros_like(sb), sb * 0.5, np.floor(u * 4) * 1.3], -1), 1.0, self.seed + 77)
        rust = mix(cc[wg.get("rust", "accent")], cc["flank"], 0.35)
        col = np.where((u < 0.3)[..., None], rust, cc["flank"])
        mott = (u >= 0.3) & (u < 0.66) & (rnd > 0.55)
        col = np.where(mott[..., None], mix(col, cc["dark"], 0.55), col)
        cream = (u >= 0.62 + 0.06 * (sb % 3 == 0)) & (u < 0.84)
        col = np.where(cream[..., None], mix(cc[wg.get("band", "light")], cc["accent2"], 0.4), col)
        col = np.where((u >= 0.84)[..., None], cc[wg.get("edge", "dark")], col)
        col = col * (0.94 + 0.08 * (sb % 2))[..., None]
        vein = (np.floor(np.abs(span) * self.F) % (5 * self.F) == 0) & (u < 0.82)
        col = np.where(vein[..., None], col * 0.86, col)
        if under:
            col = mix(col, cc["belly"], 0.35)
        # serrated trailing edge: a notch every other 2-px block toward the tip
        notch = (sb % 2 == 1) & (u > 0.9) & (span > 6)
        alpha = ~notch
        return col, alpha

    # --------------------------------------------------------------- head marks
    def head_marks(self, bone, c, face, G, A, col, alpha):
        if face not in ("east", "west", "front", "top", "bottom", "back"):
            return col, alpha
        Z, Y = A[..., 2], A[..., 1]
        sp = self.spec
        if bone == "head" and face in ("east", "west") and sp.get("eye") is not None:
            ez, ey = sp["eye"]
            r = sp.get("eye_r", 1.0)
            dz, dy = Z - ez, Y - ey
            d = np.hypot(dz, dy * 1.1)
            socket = d < r + 0.7
            col = np.where(socket[..., None], col * 0.82, col)
            brow = (dy > r * 0.6) & (dy < r + 0.9) & (np.abs(dz) < r + 0.8)
            col = np.where(brow[..., None], col * 0.75, col)
            iris = d < r
            ring = (d >= r - 0.26) & iris
            icol = mix(self.iris * 0.75, self.iris * 1.08, np.clip(-dy / r * 0.5 + 0.5, 0, 1))
            col = np.where(iris[..., None], icol, col)
            col = np.where(ring[..., None], np.array((40, 28, 20.)), col)
            herb = self.sp in ("triceratops", "brachiosaurus", "stegosaurus", "ankylosaurus", "parasaurolophus",
                               "pachycephalosaurus", "gallimimus")
            pw = 0.36 * r if herb else 0.2 * r
            pupil = (np.abs(dz) < pw) & (np.abs(dy) < (0.36 * r if herb else 0.78 * r))
            col = np.where(pupil[..., None], np.array((14, 10, 10.)), col)
            glint = (np.abs(dz + 0.4 * r) < 0.24 * r) & (np.abs(dy - 0.38 * r) < 0.24 * r)
            col = np.where(glint[..., None], np.array((250, 246, 232.)), col)
        nos = sp.get("nostril")
        if bone == "head" and nos is not None and face in ("east", "west"):
            nz = np.abs(Z - nos[0]) < 0.55
            ny = np.abs(Y - nos[1]) < 0.35
            col = np.where((nz & ny)[..., None], np.array((22, 14, 12.)), col)
        z0 = sp.get("mouth_z0", -1e9)
        ly = G[..., 1]
        if bone == "head" and c.y <= 0.6 and face in ("east", "west", "front"):
            lip = (ly - c.y < 0.55) & (Z > z0 - 0.5)
            line = (ly - c.y < 0.26) & (Z > z0 - 0.5)
            col = np.where(lip[..., None], mix(col, self.c["mouth"], 0.35) * 0.85, col)
            col = np.where(line[..., None], np.array((30, 18, 16.)), col)
        if bone == "jaw" and face in ("east", "west", "front"):
            top = c.y + c.h - ly < 0.4
            col = np.where(top[..., None], mix(col, self.c["mouth"], 0.4) * 0.8, col)
        return col, alpha

    def mouth(self, c, face, G, A):
        lz = G[..., 2]
        col = mix(self.c["mouth"] * 0.55, self.c["mouth"], np.clip((lz - c.z) / max(1.0, c.d), 0, 1))
        return col, np.ones(lz.shape, bool)

    # --------------------------------------------------------------- paint
    def texel_block(self, bone, c, face, rw, rh):
        G, A = self.face_points(bone, c, face, rw, rh)
        role = c.role
        alpha = np.ones(G.shape[:2], bool)
        if role in ("claw", "horn", "tooth"):
            col, alpha = self.keratin(c, face, G, role)
        elif role in PLUMES:
            col, alpha = self.plume(bone, c, face, G, A)
        elif role == "mouth":
            col, alpha = self.mouth(c, face, G, A)
        else:
            res = self.ornament(bone, c, face, G, A, role)
            if res is not None:
                col, alpha = res
            elif role in LIMB_ROLES and not SPINE.match(bone):
                col = self.limb(bone, c, face, G, A)
            else:
                col = self.body(bone, c, face, G, A)
        if bone in ("head", "jaw") and role not in ("tooth", "horn", "claw"):
            col, alpha = self.head_marks(bone, c, face, G, A, col, alpha)
        if face == "bottom":
            col = col * 0.95
        return np.clip(col, 0, 255), alpha

    def paint(self):
        m, F = self.m, self.F
        img = np.zeros((m.tex_h * F, m.tex_w * F, 4), np.uint8)
        owner = {}
        for n in m.order:
            for c in m.parts[n].cubes:
                if c.key not in owner or (owner[c.key][1].mirror and not c.mirror):
                    owner[c.key] = (n, c)
        for key, (n, c) in owner.items():
            u0, v0 = c.uv
            for face, (ru, rv, rw, rh) in P.face_rects(c.w, c.h, c.d).items():
                if rw <= 0 or rh <= 0:
                    continue
                col, alpha = self.texel_block(n, c, face, rw * F, rh * F)
                y0, x0 = (v0 + rv) * F, (u0 + ru) * F
                img[y0:y0 + rh * F, x0:x0 + rw * F, :3] = np.round(col).astype(np.uint8)
                img[y0:y0 + rh * F, x0:x0 + rw * F, 3] = np.where(alpha, 255, 0).astype(np.uint8)
        return Image.fromarray(img, "RGBA")


def paint_all(m, out_dir, variants=("forest", "desert", "arctic")):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for variant in variants:
        for sex in ("male", "female"):
            PainterHD(m, variant, sex == "male").paint().save(out_dir / f"{sex}_{variant}.png", optimize=True)
