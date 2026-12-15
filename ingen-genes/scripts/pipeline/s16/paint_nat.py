"""InGen Genes 2.0.16 - painter for the NATURAL models (skill ingen-dino-natural-modeler).

The model is a normal Minecraft model (whole boxes), so the texture is painted FOR it, not copied from the
reference voxel by voxel:
  * every bone gets three region colours (back, flank, belly) = the mean colour the reference has over that part
    of the body (countershading and the overall look come from the sheet);
  * the reference only decides WHERE the large pattern goes: a wide majority filter of its palette labels says
    if a spot is darker / lighter than the region, and that becomes a clean two-tone pattern (bars, blotches,
    stripes) instead of a pixel mosaic;
  * micro detail drawn in the bone's own frame, continuous over its boxes: 2x2 scale cells with a 1-px shadow,
    feather rows with a light lower edge; feather plates with light tips and bars;
  * eye with highlight, brow, nostril, mouth line, teeth and claws as in paint16."""
import numpy as np
from PIL import Image

import paint16 as P16
from paint16 import mix, lit


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


class PainterNat(P16.Painter16):
    def __init__(self, model, variant="forest", male=True):
        super().__init__(model, variant, male)
        self.img = np.asarray(Image.open(P16.REF / self.sp / "target.png").convert("RGB")).astype(float)
        self.lumC = [lum(c) for c in self.base]
        self.region = {}
        self.region_raw = {}
        self._regions()

    # ---------------------------------------------------------------- reference colours per body region
    def _transform(self, c):
        """the variant/sex transform of paint16 applied to one colour"""
        i = int(np.argmin([sum((a - b) ** 2 for a, b in zip(c, bc)) for bc in self.base]))
        # shift the colour by the same offset its nearest palette entry gets
        d = [self.pal[i][k] - self.base[i][k] for k in range(3)]
        return tuple(max(0.0, min(255.0, c[k] + d[k])) for k in range(3))

    def _regions(self):
        S = self.S
        H, W = self.labels.shape
        mask = S.mask
        for bone in self.m.order:
            cubes = self.m.parts[bone].cubes
            if not cubes:
                continue
            bands = {0: [], 1: [], 2: []}
            for c in cubes:
                G, A = self.face_points(bone, c, "east", max(2, int(c.d)), max(3, int(c.h)))
                for j in range(G.shape[0]):
                    fr = 1 - (j + 0.5) / G.shape[0]                    # 1 = top of the box
                    band = 0 if fr > 0.62 else (1 if fr > 0.3 else 2)
                    for i in range(G.shape[1]):
                        x, y = S.Pn((A[j, i, 2], A[j, i, 1]))
                        xi, yi = int(round(x)), int(round(y))
                        if 0 <= xi < W and 0 <= yi < H and mask[yi, xi]:
                            bands[band].append(self.img[yi, xi])
            cols = {}
            for k, v in bands.items():
                if len(v) >= 3:
                    cols[k] = tuple(np.median(np.array(v), axis=0))
            if cols:
                for k in (0, 1, 2):
                    if k not in cols:
                        cols[k] = cols.get(1, list(cols.values())[0])
                self.region_raw[bone] = dict(cols)
                self.region[bone] = {k: self._transform(P16.sat_scale(lit(v, 1.06), 1.2)) for k, v in cols.items()}

    def region_of(self, bone, raw=False):
        b = bone
        while b is not None:
            if b in self.region:
                return (self.region_raw if raw else self.region)[b]
            b = self.m.parts[b].parent
        mid = self.pal[len(self.pal) // 2]
        return {0: self.pal[2], 1: mid, 2: self.pal[-2]}

    # ---------------------------------------------------------------- body surface
    def body_texel(self, bone, c, face, loc, ab, feather):
        lx, ly, lz = loc
        Z, Y = float(ab[2]), float(ab[1])
        reg = self.region_of(bone)
        # where in the box (0 bottom .. 1 top): side faces use their height, top / bottom faces their band
        if face in ("east", "west", "front", "back"):
            fr = (ly - c.y) / max(1.0, c.h)
        else:
            fr = 1.0 if face == "top" else 0.0
        if fr > 0.62:
            base = reg[0]
        elif fr > 0.3:
            base = mix(reg[1], reg[0], (fr - 0.3) / 0.32 * 0.35)
        else:
            base = mix(reg[2], reg[1], fr / 0.3 * 0.3)
        # large pattern from the reference: darker / lighter than the region there (wide majority filter)
        cx = c.x + c.w / 2.0
        e = max(0.0, c.w / 2.0 - abs(lx - cx))
        if face in ("east", "west"):
            Zs, Ys = Z, Y
        elif face == "top":
            Zs, Ys = Z - 0.6 * e, Y - 0.8 - 0.4 * e
        elif face == "bottom":
            Zs, Ys = Z + 0.6 * e, Y + 0.8 + 0.4 * e
        else:
            Zs, Ys = Z - 0.5 * e, Y
        lab = self.mode_label(Zs, Ys, r=3)
        L = self.lumC[lab]
        rr = self.region_of(bone, raw=True)
        Lb = lum(rr[0] if fr > 0.62 else (rr[1] if fr > 0.3 else rr[2]))
        col = base
        if L < Lb * 0.8:
            col = mix(base, self.pal[max(0, lab)], 0.75)
            col = lit(col, 0.9)
        elif L > Lb * 1.2:
            col = mix(base, self.pal[min(len(self.pal) - 1, lab)], 0.72)
        # micro detail in the bone frame (continuous over the boxes of one bone)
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
            if fb < 0.5 and 0.34 <= fa < 1.0:
                col = lit(col, 1.1) if fa > 0.66 else col
            if fa < 0.34 and fb >= 0.5:
                col = lit(col, 0.84)
        else:
            row = int(np.floor(b / 2.0))
            off = 1.0 if row % 2 else 0.0
            fa = ((a + off) / 2.0) % 1.0
            fb = (b / 2.0) % 1.0
            if fa < 0.5 and fb >= 0.5:
                col = lit(col, 1.08)
            elif fa >= 0.5 and fb < 0.5:
                col = lit(col, 0.88)
        if face == "bottom":
            col = lit(col, 0.94)
        return col

    def mode_label(self, Z, Y, r=1):
        return super().mode_label(Z, Y, r)

    def plate_texel(self, bone, c, face, loc, ab, role):
        """feather / frill / plate plates: region colour of the parent part, light tip, bars on remiges"""
        lx, ly, lz = loc
        tip = getattr(c, "tip", "down")
        if tip == "down":
            t = (ly - c.y) / max(1.0, c.h)
            along = ly
        elif tip == "out":
            t = 1 - (abs(lx) - min(abs(c.x), abs(c.x + c.w))) / max(1.0, c.w)
            along = lx
        elif tip == "up":
            t = (c.y + c.h - ly) / max(1.0, c.h)
            along = ly
        else:
            t = (lz - c.z) / max(1.0, c.d)
            along = lz
        lab = self.mode_label(float(ab[2]), float(ab[1]), r=3)
        ref = self.pal[lab]
        reg = self.region_of(bone)
        col = mix(reg[1], ref, 0.5)
        light = self.pal[-1]
        if role == "remex":
            k = int(np.floor(c.z / 3.0 + 0.25))
            if k % 2 == 0:
                base = mix(col, light, 0.5)
                bar = int(np.floor(along / 2.0)) % 2 == 0
                col = mix(base, self.pal[1], 0.45) if (bar and t > 0.25) else base
        if t < 0.2:
            col = lit(mix(col, light, 0.6), 1.05)
        elif t > 0.85:
            col = lit(col, 0.84)
        if face in ("east", "west") and tip in ("down", "back") and (lz - c.z) < 0.5 and c.d >= 2:
            col = lit(col, 0.72)
        return col
