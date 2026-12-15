"""InGen Genes 2.0.16 - painter for the sculpted species.

Colours come from the reference panel itself: palette16.py clusters the animal's pixels (k-means) and keeps a
label map. Every texel of the model knows where it sits on the reference (the sculpt is built in panel
coordinates), so each feather / scale CELL takes the palette colour the reference has there; that lays the
regions out like the sheet (dark crown, pale throat, barred tail, white wing feathers...). On top:
  * feathered parts: staggered 3x2 feather cells, light edge on the lower (trailing) row, dark overlap pixel;
  * scaly parts: 2x2 scale cells, light top-left, dark bottom-right seam;
  * feather plates: base colour along the feather, light tip band, dark bars on long remiges;
  * eye (iris + pupil + brow), mouth line, nostril, teeth, claws with light tips;
  * no uniform noise anywhere: every variation comes from a cell or a rule.
Sex and variant (forest / desert / arctic) shift the reference palette (female: duller, less contrast)."""
import colorsys
import json
from pathlib import Path

import numpy as np
from PIL import Image

import paint as P

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
REF = ROOT / "references"
SAND, SNOW, BARK = (203, 168, 118), (226, 232, 240), (58, 36, 24)

FEATHER_PLATES = {"plume", "remex", "vane", "crest", "frill", "spine16", "plate"}
SKIN_ROLES = {"torso", "neck", "tail", "head", "jaw", "thigh", "shin", "foot", "toe", "arm", "snout"}


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def lit(c, f):
    return tuple(max(0.0, min(255.0, v * f)) for v in c)


def h2(a, b, s=0):
    n = (int(a) * 374761393 + int(b) * 668265263 + int(s) * 2147483647) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    n ^= n >> 16
    return (n & 0xFFFF) / 65536.0


def sat_scale(c, f, v=1.0):
    r, g, b = (x / 255.0 for x in c)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    s = max(0.0, min(1.0, s * f))
    l = max(0.0, min(1.0, l * v))
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return (r * 255, g * 255, b * 255)


def variant_palette(colors, variant, male, vib=1.18, bright=1.10):
    out = []
    L = [0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2] for c in colors]
    lo, hi = min(L), max(L)
    for c, l in zip(colors, L):
        t = (l - lo) / max(1.0, hi - lo)                    # 0 darkest .. 1 lightest
        c = sat_scale(c, vib, bright)
        if variant == "desert":
            c = mix(c, SAND, 0.38) if t > 0.25 else mix(c, BARK, 0.25)
        elif variant == "arctic":
            c = mix(c, SNOW, 0.55) if t > 0.25 else mix(c, (40, 52, 70), 0.45)
        if not male:
            c = sat_scale(c, 0.62)
            mean = (lo + hi) / 2
            lc = 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
            target = mean + (lc - mean) * 0.82
            c = lit(c, target / max(1.0, lc))
        out.append(tuple(max(0.0, min(255.0, v)) for v in c))
    return out


class Painter16:
    def __init__(self, model, variant="forest", male=True):
        self.m = model
        self.S = model.s16
        self.sp = model.id
        self.spec = getattr(model, "spec16", {})
        info = json.loads((REF / self.sp / "palette16.json").read_text(encoding="utf-8"))
        self.labels = np.load(REF / self.sp / "labels16.npy").astype(int)
        self.base = [tuple(c) for c in info["colors"]]
        self.pal = variant_palette(self.base, variant, male)
        self.male = male
        self.variant = variant
        self.seed = {"forest": 0, "desert": 211, "arctic": 419}[variant] + (0 if male else 31)
        self.feathered = set(self.spec.get("feathered", ()))
        self.light_i = len(self.pal) - 1
        self.dark_i = 0
        self.eye = self.spec.get("eye")
        self.iris = tuple(self.spec.get("iris", (232, 150, 34)))

    # ------------------------------------------------------------------ helpers
    def label_at(self, Z, Y):
        x, y = self.S.Pn((Z, Y))
        H, W = self.labels.shape
        xi = int(min(W - 1, max(0, round(x))))
        yi = int(min(H - 1, max(0, round(y))))
        return int(self.labels[yi, xi])

    def cell_label(self, pts):
        """majority label of a few absolute (Z, Y) points"""
        labs = [self.label_at(z, y) for z, y in pts]
        return max(set(labs), key=labs.count)

    def color(self, idx):
        return self.pal[max(0, min(len(self.pal) - 1, idx))]

    # ------------------------------------------------------------------ geometry per face
    @staticmethod
    def local_corners(c):
        x0, x1 = c.x, c.x + c.w
        y0, y1 = c.y, c.y + c.h
        z0, z1 = c.z, c.z + c.d
        out = {}
        for ix in (0, 1):
            for iy in (0, 1):
                for iz in (0, 1):
                    out[(ix, iy, iz)] = np.array([x0 if ix == 0 else x1, y1 if iy == 0 else y0,
                                                  z1 if iz == 0 else z0])
        return out

    def face_points(self, bone, c, face, rw, rh):
        """local (lx, ly, lz) and absolute (X, Y, Z) of every texel centre of a face: arrays [rh, rw, 3].
        Absolute positions use the forward kinematics of the model (any bone rotation)."""
        lc = self.local_corners(c)
        TL, TR, BL, BR = (lc[k] for k in P.FACE_CORNERS[face])
        u = (np.arange(rw) + 0.5) / rw
        v = (np.arange(rh) + 0.5) / rh
        top = TL[None, :] * (1 - u)[:, None] + TR[None, :] * u[:, None]
        bot = BL[None, :] * (1 - u)[:, None] + BR[None, :] * u[:, None]
        G = top[None] * (1 - v)[:, None, None] + bot[None] * v[:, None, None]
        R, t = self._world(bone)
        Mv = np.stack([G[..., 0], -G[..., 1], -G[..., 2]], -1)          # local -> model space (y down, z back)
        W = Mv @ R.T + t
        return G, np.stack([W[..., 0], -W[..., 1], -W[..., 2]], -1)

    def _world(self, bone):
        if not hasattr(self, "_wcache"):
            self._wcache = {}
        if bone not in self._wcache:
            self._wcache[bone] = self.m.world(bone)
        return self._wcache[bone]

    @staticmethod
    def _axes(phi):
        import math
        c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        return np.array([s, c]), np.array([c, -s])

    # ------------------------------------------------------------------ texel rules
    def mode_label(self, Z, Y, r=1):
        """majority palette label in a (2r+1)^2 panel-pixel window around the projection of (Z, Y)"""
        x, y = self.S.Pn((Z, Y))
        H, W = self.labels.shape
        xi = int(min(W - 1 - r, max(r, round(x))))
        yi = int(min(H - 1 - r, max(r, round(y))))
        win = self.labels[yi - r:yi + r + 1, xi - r:xi + r + 1].ravel()
        win = win[win >= 0]
        if not len(win):
            return self.label_at(Z, Y)
        return int(np.bincount(win).argmax())

    def body_texel(self, bone, c, face, loc, ab, feather):
        """side faces: the palette colour the reference has at this spot (voxel for voxel).
        Other faces are folded onto the side view: the farther a texel is from the outer edge, the deeper
        it samples inside the silhouette (top: downward, bottom: upward), shifted along the body so the
        back reads as chevron rows instead of stripes."""
        lx, ly, lz = loc
        Z, Y = float(ab[2]), float(ab[1])
        cx = c.x + c.w / 2.0
        e = max(0.0, c.w / 2.0 - abs(lx - cx))
        if face in ("east", "west"):
            Zs, Ys = Z, Y
        elif face == "top":
            Zs, Ys = Z - 0.6 * e, Y - 0.7 - 0.45 * e
        elif face == "bottom":
            Zs, Ys = Z + 0.6 * e, Y + 0.7 + 0.45 * e
        else:
            Zs, Ys = Z - 0.5 * e, Y
        lab = self.mode_label(Zs, Ys)
        col = self.color(lab)
        # cell structure (no random noise): feather cells 3x2 staggered, scale cells 2x2
        if face in ("east", "west"):
            a, b = lz, ly
        elif face in ("top", "bottom"):
            a, b = lz, lx
        else:
            a, b = lx, ly
        if feather:
            row = int(np.floor(b / 2.0))
            off = 1.5 if row % 2 else 0.0
            fa = ((a + off) / 3.0) % 1.0
            fb = (b / 2.0) % 1.0
            if fa < 0.34 and fb >= 0.5:
                col = lit(col, 0.84)                     # overlap shadow under the feather above
            elif fb < 0.5 and fa > 0.66 and lab < self.light_i - 2:
                col = lit(col, 1.12)                     # lit feather tip
        else:
            row = int(np.floor(b / 2.0))
            off = 1.0 if row % 2 else 0.0
            fa = ((a + off) / 2.0) % 1.0
            fb = (b / 2.0) % 1.0
            if fa < 0.5 and fb >= 0.5:
                col = lit(col, 1.1)
            elif fa >= 0.5 and fb < 0.5:
                col = lit(col, 0.86)
        if face == "bottom":
            col = lit(col, 0.94)
        return col

    def _abs_from_local(self, bone, ly, lz):
        b = self.S.abs[bone]
        yax, zax = self._axes(b["phi"])
        q = b["P"] + yax * ly + zax * lz
        return float(q[0]), float(q[1])

    def plate_texel(self, bone, c, face, loc, ab, role):
        """thin feather plates: colour from the reference at the plate, light tip, barred remiges"""
        lx, ly, lz = loc
        tip = getattr(c, "tip", "down")
        if tip == "down":
            t = (ly - c.y) / max(1.0, c.h)                 # 0 at the tip (bottom) .. 1 at the base
            along = ly
        elif tip == "out":
            span = c.w
            t = 1 - (abs(lx) - min(abs(c.x), abs(c.x + c.w))) / max(1.0, span)
            along = lx
        elif tip == "up":
            t = (c.y + c.h - ly) / max(1.0, c.h)
            along = ly
        else:                                              # "back": tip at the lowest z
            t = (lz - c.z) / max(1.0, c.d)
            along = lz
        lab = self.label_at(ab[2], ab[1])
        col = self.color(lab)
        light = self.color(self.light_i)
        if role == "remex":
            # flight feathers alternate: pale barred vanes (white/cream with dark bars) and the reference colour
            k = int(np.floor(c.z / 2.0 + 0.25))
            if k % 2 == 0:
                base = mix(col, light, 0.55)
                bar = int(np.floor(along / 2.0)) % 2 == 0
                col = mix(base, self.color(1), 0.5) if (bar and t > 0.22) else base
            else:
                col = lit(col, 0.95)
        if t < 0.2:
            col = lit(mix(col, light, 0.7), 1.05)              # light tip
        elif t > 0.85:
            col = lit(col, 0.82)                               # shaded base under the feather above
        # dark seam on one edge of every plate: neighbouring feathers read as separate feathers
        if face in ("east", "west") and tip in ("down", "back") and (lz - c.z) < 0.5 and c.d >= 2:
            col = lit(col, 0.7)
        elif face in ("top", "bottom") and tip == "out" and (lz - c.z) < 0.5 and c.d >= 2:
            col = lit(col, 0.72)
        return col

    def special(self, bone, c, face, loc, ab, role):
        lx, ly, lz = loc
        if role == "claw":
            t = (ly - c.y) / max(1.0, c.h) if c.h >= c.d else (lz - c.z) / max(1.0, c.d)
            base = mix(self.color(0), (60, 52, 46), 0.4)
            return lit(base, 1.0 + 0.9 * (1 - t) if c.h >= c.d else 1.0 + 0.9 * t)
        if role == "tooth":
            return (236, 232, 214) if face != "bottom" else (210, 204, 186)
        if role == "beak":
            col = mix(self.color(1), (70, 62, 54), 0.35)
            return lit(col, 1.15 if face == "top" else 0.95)
        if role == "horn":
            t = getattr(c, "tip", None)
            base = (222, 210, 182)
            dark = mix(self.color(1), base, 0.35)
            frac = (ly - c.y) / max(1.0, c.h)
            return mix(dark, base, 0.35 + 0.65 * (1 - frac)) if t == "down" else base
        if role == "tuft":
            col = self.color(self.dark_i + 1)
            return lit(col, 1.25) if (int(lz) % 2 == 0 and face in ("east", "west", "top")) else col
        return None

    def head_marks(self, bone, c, face, loc, ab, col):
        if face not in ("east", "west"):
            return col
        Z, Y = ab[2], ab[1]
        if self.eye is not None and bone == "head":
            ez, ey = self.eye
            dz, dy = Z - ez, Y - ey
            r = self.spec.get("eye_r", 1.0)
            if abs(dz) <= r and abs(dy) <= r:
                if abs(dz - 0.25) < 0.55 and abs(dy) < 0.55:
                    return (16, 12, 12)                          # pupil
                if dy > r - 0.8 and dz > r - 0.8:
                    return (250, 246, 232)                       # glint
                return self.iris
            if abs(dz) <= r + 0.6 and r < dy <= r + 1.0:
                return lit(self.color(0), 0.9)                   # brow
        z0 = self.spec.get("mouth_z0", -1e9)
        if bone == "head" and loc[1] - c.y < 0.9 and c.y <= 0.6 and Z > z0:
            if self.spec.get("teeth") and Z > z0 + 1.5:
                # small teeth along the mouth (1 texel, every other one) over the lip colour
                return (228, 222, 204) if int(np.floor(loc[2])) % 2 == 0 else lit(col, 0.85)
            return lit(self.color(0), 0.8)                       # mouth line (lower edge of the upper jaw)
        if bone == "jaw" and c.y + c.h - loc[1] < 0.9 and c.y + c.h >= -0.6:
            if self.spec.get("teeth") and int(np.floor(loc[2])) % 2 == 1 and loc[2] > 1.0:
                return (228, 222, 204)
            return lit(self.color(0), 0.85)
        nos = self.spec.get("nostril")
        if nos is not None and bone == "head" and abs(Z - nos[0]) < 0.6 and abs(Y - nos[1]) < 0.6:
            return (14, 10, 10)
        return col

    # ------------------------------------------------------------------ paint
    def paint(self):
        m = self.m
        img = Image.new("RGBA", (m.tex_w, m.tex_h), (0, 0, 0, 0))
        px = img.load()
        owner = {}
        for n in m.order:
            for c in m.parts[n].cubes:
                if c.key not in owner or (owner[c.key][1].mirror and not c.mirror):
                    owner[c.key] = (n, c)
        for key, (n, c) in owner.items():
            u0, v0 = c.uv
            feather = c.role in self.feathered
            for face, (ru, rv, rw, rh) in P.face_rects(c.w, c.h, c.d).items():
                G, A = self.face_points(n, c, face, rw, rh)
                for j in range(rh):
                    for i in range(rw):
                        loc, ab = G[j, i], A[j, i]
                        col = self.special(n, c, face, loc, ab, c.role)
                        if col is None:
                            if c.role in FEATHER_PLATES:
                                col = self.plate_texel(n, c, face, loc, ab, c.role)
                            else:
                                col = self.body_texel(n, c, face, loc, ab, feather)
                            if n in ("head", "jaw"):
                                col = self.head_marks(n, c, face, loc, ab, col)
                        px[u0 + ru + i, v0 + rv + j] = tuple(int(round(v)) for v in col) + (255,)
        return img
