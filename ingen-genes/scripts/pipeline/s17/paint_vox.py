"""InGen Genes - voxel painter: one colour per voxel (the sheet's look), one texel per voxel face (F = 1) or a 2x2
block with a light jitter (F = 2). Colours come from the voxel's tag (body, tail, head, thigh ...) and its section
coordinate v (-1 belly .. +1 back), plus the T. rex pattern of the sheet: dark back, tan flanks with big dark camo
blotches, cream belly, banded tail, dark lip line, open red mouth, yellow eye."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import paint as P                 # noqa: E402
import paint_hd as PH             # noqa: E402  (fbm, cellhash, variant colours)


def C(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


TREX = dict(cream=C("#dcbf9c"), tan=C("#c0966c"), caramel=C("#a2683e"), brown=C("#7a5440"), dark=C("#4e382c"),
            deep=C("#35271f"), foot=C("#33261f"), claw=C("#241d1a"), tooth=C("#ece2c8"), palate=C("#9c3e38"),
            tongue=C("#b4554e"), iris=C("#eca82a"), pupil=C("#120c0a"), lip=C("#3e2c24"))


class PainterVox:
    def __init__(self, m, pal=TREX, F=1, variant="forest", male=True, seed=1234, mouth=None):
        self.m, self.g, self.F = m, m.vox, F
        self.vs = self.g.vs
        self.seed = seed
        self.mouth = mouth                     # (PAL(z), JAW(z), z0) or None
        cols = {k: v for k, v in pal.items()}
        if variant != "forest" or not male:
            L = [PH.lum(v) for v in cols.values()]
            lo, hi = min(L), max(L)
            for k in cols:
                if k in ("tooth", "iris", "pupil", "palate", "tongue", "claw"):
                    continue
                cols[k] = PH.variant_color(cols[k], variant, male, lo, hi)
        self.c = cols
        self.col = self._voxel_colours()

    # ------------------------------------------------------------------ per voxel
    def _voxel_colours(self):
        g, c = self.g, self.c
        f = g.filled()
        I = np.argwhere(f)
        X = g.ox + (I[:, 0] + 0.5) * g.vs
        Y = g.oy + (I[:, 1] + 0.5) * g.vs
        Z = g.oz + (I[:, 2] + 0.5) * g.vs
        tag = np.array(g.tags)[g.tag[f]]
        v = g.v[f].astype(float)
        u = g.u[f].astype(float)
        A = np.stack([X, Y, Z * 0.8], -1)
        n1 = PH.fbm(A, 5.0, self.seed + 1)                   # big camo blotches (flank / legs)
        n4 = PH.fbm(A, 7.5, self.seed + 4)                   # the saddle: dark back running down the sides
        n2 = PH.fbm(A, 2.2, self.seed + 2)                   # edge wobble
        n3 = PH.fbm(A, 4.0, self.seed + 3)                   # back patches
        out = np.zeros((len(I), 3))
        put = lambda sel, colr: out.__setitem__(sel, colr)

        trunk = np.isin(tag, ("body", "tail", "neck", "scute"))
        hcell = PH.cellhash(I[:, 0] * 5 + I[:, 1] * 11, I[:, 2] * 3 + I[:, 1], self.seed + 21)
        vb = v + (n2 - 0.5) * 0.35
        # base countershading: tan flank / cream belly
        base = np.where((vb > 0.02)[:, None], c["tan"], c["cream"])
        base = np.where(((vb > 0.02) & (vb <= 0.16))[:, None], c["tan"] * 0.6 + c["cream"] * 0.4, base)
        # the dark back "drips" down the flank in big irregular blotches with a caramel rim (the sheet's camo)
        thr = 0.30 - (n4 - 0.5) * 3.4
        sad = (tag != "tail") | (Z > -34.0 + (n4 - 0.5) * 8.0)        # the tail gets bands instead
        base = np.where((sad & (vb > thr - 0.14) & (vb > -0.1))[:, None], c["caramel"], base)
        base = np.where((sad & (vb > thr) & (vb > -0.05))[:, None], c["dark"], base)
        # light windows on the back
        bk = vb > 0.5
        base = np.where((bk & (n3 > 0.63))[:, None], c["caramel"], base)
        base = np.where((bk & (n3 > 0.69))[:, None], c["tan"], base)
        # tail: dark bands that taper down the sides (tiger stripes), cream underside
        tl = tag == "tail"
        ph = (Z * 0.42 + Y * 0.22 + (n2 - 0.5) * 1.6) % 2.6
        bw = 1.4 * np.clip((vb + 0.3) / 0.9, 0.3, 1.0)
        band = ph < bw
        tb = np.where(((ph >= bw) & (ph < bw + 0.35) & (vb > 0.0))[:, None], c["caramel"], base)
        base = np.where(tl[:, None], tb, base)
        base = np.where((tl & band & (vb > -0.2))[:, None], c["dark"], base)
        base = np.where((tl & (vb > 0.72))[:, None], c["dark"], base)
        # neck / throat / chest: short dark fold lines across the light skin
        nk = np.isin(tag, ("neck", "body")) & (vb < 0.35) & (Z > 2)
        fold = (((Y * 0.9 + Z * 0.35 + n2 * 0.6) % 2.1) < 0.4) & (n3 > 0.42)
        base = np.where((nk & fold)[:, None], c["brown"], base)
        # grain: a few darker voxels in the light skin
        lite = vb < 0.4
        base = np.where((lite & (hcell < 0.05))[:, None], base * 0.86, base)
        base = np.where((tag == "scute")[:, None], c["deep"], base)
        sel = trunk
        out[sel] = base[sel]

        # ---- head and jaw
        hd = np.isin(tag, ("head", "brow"))
        jw = tag == "jaw"
        top = (vb > 0.56 - (n4 - 0.5) * 1.4) | (Y > 60.4)
        hc = np.where(top[:, None], c["dark"], c["tan"])
        hc = np.where((~top & (Y < 54.5 + (n2 - 0.5) * 1.2))[:, None], c["cream"] * 0.96 + c["tan"] * 0.04, hc)
        hc = np.where((top & (n3 > 0.6))[:, None], c["caramel"], hc)
        hc = np.where((~top & (n1 > 0.58) & (Z < 41))[:, None], c["dark"], hc)
        hc = np.where((Z > 43.5)[:, None] & ~top[:, None], hc * 0.88 + c["caramel"] * 0.12, hc)
        hc = np.where((tag == "brow")[:, None], c["deep"], hc)
        # eye: dark mask, yellow iris, vertical pupil (only near the side surface)
        side = np.abs(u) > 0.75
        de = np.sqrt((Z - 30.4) ** 2 + (Y - 57.6) ** 2)
        hc = np.where((side & (de < 1.9))[:, None], c["deep"], hc)
        hc = np.where((side & (de < 0.95))[:, None], c["iris"], hc)
        hc = np.where((side & (np.abs(Z - 30.4) < 0.26) & (np.abs(Y - 57.6) < 0.7))[:, None], c["pupil"], hc)
        dn = np.sqrt((Z - 45.0) ** 2 + (Y - 55.0) ** 2)
        hc = np.where((side & (dn < 0.6))[:, None], c["deep"], hc)
        out[hd] = hc[hd]
        jc = np.where((Y < 44.0 + (n2 - 0.5))[:, None], c["cream"], c["tan"])
        jc = np.where(((n1 > 0.6) & (Y > 43.5))[:, None], c["brown"], jc)
        out[jw] = jc[jw]
        if self.mouth is not None:
            PAL, JAW, z0 = self.mouth
            lip_u = hd & (Z >= z0 - 0.5) & (Y < PAL(Z) + 0.75)
            lip_j = jw & (Z >= z0 - 0.5) & (Y > JAW(Z) - 0.75)
            out[lip_u | lip_j] = c["lip"]

        # ---- limbs
        th = tag == "thigh"
        lc = np.where((np.abs(X) < 9.0)[:, None], c["cream"], c["tan"])
        lc = np.where((n1 > 0.56)[:, None], c["dark"], lc)
        lc = np.where(((n1 > 0.53) & (n1 <= 0.56))[:, None], c["caramel"], lc)
        out[th] = lc[th]
        sh = tag == "shin"
        sc = np.where((Y < 13 + (n2 - 0.5) * 2)[:, None], c["brown"], c["tan"])
        sc = np.where((n1 > 0.6)[:, None], c["dark"], sc)
        out[sh] = sc[sh]
        out[np.isin(tag, ("foot", "toe"))] = c["foot"]
        tt = tag == "toe"
        out[tt & (Y > 1.8)] = c["brown"] * 0.8 + c["foot"] * 0.2
        out[tag == "claw"] = c["claw"]
        ar = tag == "arm"
        out[ar] = np.where((n1 > 0.58)[:, None], c["brown"], c["tan"])[ar]
        out[tag == "hand"] = c["brown"]
        out[tag == "tooth"] = c["tooth"]

        # voxel jitter (each voxel a touch lighter / darker, like hand-placed blocks)
        h = PH.cellhash(I[:, 0] * 7 + I[:, 2] * 13, I[:, 1] * 3 + I[:, 2], self.seed + 9)
        out *= (0.93 + 0.14 * h)[:, None]
        full = np.zeros(f.shape + (3,), np.float32)
        full[f] = out
        return full

    # ------------------------------------------------------------------ texture
    def _abs_pivots(self):
        m = self.m
        out = {}
        for n in m.order:
            p = m.parts[n]
            base = out[p.parent] if p.parent else np.zeros(3)
            out[n] = base + np.array(p.pivot, float)           # rest rotations are 0: pivots just add up
        return out

    def _face_col(self, n, c, face, Wd, Hd, piv):
        """colours (Hd, Wd, 3) of one face of cube c on bone n: each texel takes the voxel just inside it"""
        g = self.g
        lc = PH.PainterHD.local_corners(c)
        TL, TR, BL, BR = (lc[k] for k in P.FACE_CORNERS[face])
        uu = (np.arange(Wd) + 0.5) / Wd
        vv = (np.arange(Hd) + 0.5) / Hd
        top = TL[None, :] * (1 - uu)[:, None] + TR[None, :] * uu[:, None]
        bot = BL[None, :] * (1 - uu)[:, None] + BR[None, :] * uu[:, None]
        G = top[None] * (1 - vv)[:, None, None] + bot[None] * vv[:, None, None]       # (Hd, Wd, 3) local
        nx, ny, nz = self.NORMAL[face]
        if c.mirror:
            nx = -nx
        px, py, pz = piv[n]
        x = (G[..., 0] - nx * 0.25 + px) * self.vs
        Y = (G[..., 1] - ny * 0.25 + py) * self.vs
        Z = (G[..., 2] - nz * 0.25 + pz) * self.vs
        ix, iy, iz = g.world_index(x, Z, Y)
        ix = ix.clip(0, g.nx - 1)
        iy = iy.clip(0, g.ny - 1)
        iz = iz.clip(0, g.nz - 1)
        col = self.col[ix, iy, iz].astype(float)
        if self.mouth is not None:
            PAL, JAW, z0 = self.mouth
            tagn = np.array(g.tags)[g.tag[ix, iy, iz]]
            if face == "bottom" and n == "head":
                pal = (Z >= z0) & (np.abs(Y - PAL(Z)) < 0.8) & (tagn != "tooth")
                col[pal] = self.c["palate"]
            if face == "top" and n == "jaw":
                ton = (Z >= z0) & (np.abs(Y - JAW(Z)) < 0.8) & (tagn != "tooth")
                col[ton] = self.c["tongue"]
        return col

    NORMAL = {"top": (0, 1, 0), "bottom": (0, -1, 0), "front": (0, 0, 1), "back": (0, 0, -1),
              "east": (1, 0, 0), "west": (-1, 0, 0)}

    def paint(self):
        """box UV (every cube owns a box-UV region, mirrored cubes reuse the left one)"""
        m, F = self.m, self.F
        piv = self._abs_pivots()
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
                self._blit(img, self._face_col(n, c, face, rw * F, rh * F, piv), (u0 + ru) * F, (v0 + rv) * F)
        return Image.fromarray(img, "RGBA")

    def paint_faces(self):
        """per-face UV (voxface17.pack_faces): only the visible faces have texture space"""
        m, F = self.m, self.F
        piv = self._abs_pivots()
        img = np.zeros((m.tex_h * F, m.tex_w * F, 4), np.uint8)
        for n in m.order:
            for c in m.parts[n].cubes:
                for face, (U, V, rw, rh) in getattr(c, "fuv", {}).items():
                    self._blit(img, self._face_col(n, c, face, rw * F, rh * F, piv), U * F, V * F)
        return Image.fromarray(img, "RGBA")

    def _blit(self, img, col, x0, y0):
        Hd, Wd = col.shape[:2]
        if self.F > 1:
            j = PH.cellhash(np.arange(Wd)[None, :] + x0, np.arange(Hd)[:, None] + y0, self.seed)
            col = col * (0.97 + 0.06 * j)[..., None]
        img[y0:y0 + Hd, x0:x0 + Wd, :3] = np.clip(np.round(col), 0, 255).astype(np.uint8)
        img[y0:y0 + Hd, x0:x0 + Wd, 3] = 255
