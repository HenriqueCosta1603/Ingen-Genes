#!/usr/bin/env python3
"""InGen Genes 2.0.26 - T. rex in the "Fossils and Archeology Revival" style (see docs/direcao-visual-far.md).

Pure straight cubes (GeckoLib), long low silhouette, huge boxy head, long stepped tail, white claws,
1:1 pixel-art skin (reddish brown, dark striped back, pale belly). Nothing is copied from F&A: only the style.

  py -3 scripts/pipeline/s26/trex_far26.py            -> writes geo, textures, bbmodel, OBJ for Blender

Bone names are the same as before (body, neck_1/2, head, jaw, tail_1..4, l_/r_ thigh shin foot toe arm ...),
so tyrannosaurus.animation.json keeps working (GeckoLib animations are deltas on top of the rest pose).
Authoring space: x lateral, y UP, z FORWARD; pivots relative to the parent pivot; rx>0 = front goes down.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
sys.path.insert(0, str(PIPE))
from model_dsl import Model, C          # noqa: E402
import paint as P                        # noqa: E402
import geckolib_export as G              # noqa: E402

ROOT = PIPE.parent.parent
ASSETS = ROOT / "common" / "src" / "main" / "resources" / "assets" / "ingen_genes"
SRC = ROOT / "models_src"
WORK = ROOT / "docs" / "audit" / "s26"

TARGET_H = 4.2          # blocks (F&A adult rex: ~4 tall, ~12 long)


def build(hip_y=30.0):
    m = Model("tyrannosaurus", TARGET_H, shadow=1.6)
    # ---------------------------------------------------------------- body (pivot = hip joint line)
    m.add("body", None, (0, hip_y, 0), (-3, 0, 0), [
        C("hips", (16, 16, 16), (-8, -8, -10), "torso"),
        C("belly", (18, 21, 18), (-9, -12, 5), "torso"),
        C("chest", (16, 18, 9), (-8, -8, 22), "torso"),
        C("back_ridge", (6, 2, 30), (-3, 8, -8), "ridge"),
        C("belly_keel", (14, 2, 14), (-7, -14, 7), "torso"),        # 2.0.28: rounder belly underside
        C("chest_keel", (12, 2, 7), (-6, -10, 23), "torso"),
    ])
    # ---------------------------------------------------------------- neck + head
    m.add("neck_1", "body", (0, 5, 29), (-34, 0, 0), [
        C("neck1", (13, 15, 9), (-6.5, -8, -2), "neck"),
        C("throat", (9, 3, 8), (-4.5, -11, -1.5), "neck"),         # 2.0.28: throat under the neck
    ])
    m.add("neck_2", "neck_1", (0, 0, 6), (-8, 0, 0), [
        C("neck2", (11, 13, 8), (-5.5, -7, -1), "neck"),
    ])
    # 2.0.26b head, re-read from the F&A Revival rex: ONE big deep block (skull) + a slightly lower, narrower
    # blunt snout block, mouth closed by default, low brow ridges, teeth hidden behind the lips (seen when the
    # jaw opens), big orange eye high at the back, red cheek patch below it; the deep lower jaw makes the jowl.
    m.add("head", "neck_2", (0, 0, 6), (47, 0, 0), [
        # 2.0.28: less boxy - rounded skull top, cheek (jugal) bulges, postorbital bosses, lacrimal hornlets in
        # front of the eyes, snout tapering in two steps, nasal ridge with rugose bumps
        C("skull", (14, 12, 13), (-7, -4, -3), "skull"),
        C("masseter", (14, 5, 8), (-7, -9, -3), "jaw"),       # 2.0.37: closed cheek, the mouth ends here
        C("skull_cap", (10, 2, 11), (-5, 8, -2), "skull"),
        C("jugal", (1, 4, 7), (7, -3, 2), "cheek"),
        C("jugal", (1, 4, 7), (-8, -3, 2), "cheek"),
        C("postorbital", (2, 2, 3), (5, 8, 1), "horn"),
        C("postorbital", (2, 2, 3), (-7, 8, 1), "horn"),
        C("lacrimal", (2, 2, 3), (4, 8, 7), "horn"),
        C("lacrimal", (2, 2, 3), (-6, 8, 7), "horn"),
        C("lacrimal_tip", (1, 1, 1), (4.5, 10, 8), "horn"),
        C("lacrimal_tip", (1, 1, 1), (-5.5, 10, 8), "horn"),
        C("snout", (12, 9, 10), (-6, -4, 10), "snout"),
        C("snout_tip", (10, 8, 4), (-5, -4, 20), "snout"),
        C("nasal", (6, 1, 12), (-3, 5, 10), "brow"),
        C("nasal_bump", (2, 1, 2), (-1, 6, 13), "brow"),
        C("nasal_bump", (2, 1, 2), (-1, 6, 18), "brow"),
        C("teeth_up", (12, 2, 9), (-6, -6, 11), "teeth"),       # overlaps the lower jaw outside, like a real rex
        C("teeth_up_tip", (10, 2, 3), (-5, -6, 20), "teeth"),
    ])
    m.add("jaw", "head", (0, -4, -2), (1.5, 0, 0), [
        C("jaw_main", (13, 6, 15), (-6.5, -6, -1), "jaw"),
        C("jaw_front", (10, 5, 9), (-5, -5, 14), "jaw"),
        C("jaw_tip", (8, 4, 3), (-4, -4, 23), "jaw"),
        C("teeth_low", (7, 2, 10), (-3.5, -1, 14), "teeth"),
    ])
    # ---------------------------------------------------------------- tail (4 stepped boxes, nearly level)
    m.add("tail_1", "body", (0, 2, -9), (5, 0, 0), [
        C("tail1", (14, 14, 18), (-7, -8, -18), "tail"),
        C("tail1_ridge", (5, 2, 18), (-2.5, 6, -18), "ridge"),
        C("tail1_keel", (10, 2, 16), (-5, -10, -17), "tail"),
    ])
    m.add("tail_2", "tail_1", (0, -0.5, -17), (2, 0, 0), [
        C("tail2", (10, 11, 20), (-5, -6, -20), "tail"),
        C("tail2_ridge", (4, 1, 20), (-2, 5, -20), "ridge"),
    ])
    m.add("tail_3", "tail_2", (0, 0, -19), (1, 0, 0), [
        C("tail3", (7, 8, 21), (-3.5, -4.5, -21), "tail"),
    ])
    m.add("tail_4", "tail_3", (0, 0, -20), (-2, 0, 0), [
        C("tail4", (4, 5, 21), (-2, -3, -21), "tail"),
    ])
    # ---------------------------------------------------------------- arms (tiny, 2 segments + claws)
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_arm", "body", (sx * 8, -4, 27), (-25, 0, 0), [
            C("arm_up", (2, 6, 3), (-1, -6, -1.5), "arm"),
        ])
        m.add(f"{side}_forearm", f"{side}_arm", (0, -5.5, 0), (-55, 0, 0), [
            C("arm_low", (2, 5, 2), (-1, -5, -1), "arm"),
        ])
        m.add(f"{side}_hand", f"{side}_forearm", (0, -5, 0), (40, 0, 0), [
            C("finger", (1, 2, 1), (-1, -2, 0), "claw"),
            C("finger", (1, 2, 1), (0, -2, 0), "claw"),
        ])
    # ---------------------------------------------------------------- legs (thigh fwd, shin back, long foot)
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_thigh", None, (sx * 9, hip_y, 0), (-18, 0, 0), [
            C("thigh", (8, 19, 14), (-4, -16, -7), "thigh"),
            C("thigh_muscle", (1, 13, 10), (4 if sx > 0 else -5, -13, -5), "thigh"),
        ])
        m.add(f"{side}_shin", f"{side}_thigh", (0, -14, -1), (48, 0, 0), [
            C("shin", (6, 14, 7), (-3, -13, -3.5), "shin"),
        ])
        m.add(f"{side}_foot", f"{side}_shin", (0, -12, 0), (-34, 0, 0), [
            C("meta", (5, 10, 5), (-2.5, -9, -2.5), "foot"),
        ])
        m.add(f"{side}_toe", f"{side}_foot", (0, -8.5, 0), (4, 0, 0), [
            C("toe_pad", (7, 3, 10), (-3.5, -2, -2), "foot"),
            C("claw", (1, 2, 2), (-3.5, -2, 8), "claw"),
            C("claw", (1, 2, 2), (-0.5, -2, 8), "claw"),
            C("claw", (1, 2, 2), (2.5, -2, 8), "claw"),
            C("dewclaw", (1, 1, 2), (-4.5, -1, -2), "claw"),
        ])
    return m


def fit_ground():
    hip = 30.0
    for _ in range(6):
        m = build(hip)
        (_, y0, _), _ = m.bounds()
        if abs(y0) < 0.02:
            break
        hip -= y0
    m = build(hip)
    m.height_ref = m.bounds()[1][1]
    m.finalize()
    return m, hip


# ==================================================================== painter (F&A-like 1:1 pixel skin)
# 2.0.28 colour logic (docs/direcao-visual-far.md):
#  * dimorphism - fossils give no T. rex colour, so the living archosaurs rule: crocodilians are countershaded with
#    little sexual difference, birds put the difference in DISPLAY areas. Tyrannosaurids carry their display bone
#    on the face (lacrimal hornlets, postorbital boss, jugal; Brown, Currie & Therrien 2021 link facial structures
#    to bird-like display at sexual maturity). So the MALE gets bright display colour on hornlets, cheek and brow
#    plus high-contrast body bands; the FEMALE is cryptic: browner / greyer, low contrast, display areas skin-toned.
#  * region - countershading studies (Psittacosaurus 2016 = closed forest: transition LOW on the flank, dark;
#    Sinosauropteryx 2017 = open habitat: transition HIGH on the flank, stripes): forest = dark, low transition,
#    dappled blotches; desert (open) = pale sand, high transition, crisp bands; arctic/tundra = ash grey-brown,
#    dark back saddle, weak pattern, near-white belly.
PALETTES = {
    "forest": dict(base=(108, 52, 36), dark=(66, 32, 22), stripe=(42, 20, 14), belly=(172, 122, 82),
                   accent=(150, 92, 40), low=0.40, pattern="blotch"),
    "desert": dict(base=(178, 122, 68), dark=(136, 86, 46), stripe=(98, 50, 26), belly=(230, 204, 156),
                   accent=(196, 150, 86), low=0.56, pattern="band"),
    "arctic": dict(base=(130, 120, 108), dark=(84, 80, 78), stripe=(64, 62, 62), belly=(226, 222, 212),
                   accent=(170, 164, 150), low=0.47, pattern="saddle"),
}
SEX = {   # display colour (hornlets, cheek, brow) and eye; female tones are pulled towards grey-brown
    ("forest", True): dict(display=(196, 50, 30), display2=(232, 128, 36), eye=(240, 160, 30), stripe_k=1.0),
    ("forest", False): dict(grey=(104, 88, 70), display=(112, 70, 52), display2=(120, 92, 66), eye=(176, 120, 50), stripe_k=0.45),
    ("desert", True): dict(display=(204, 64, 34), display2=(246, 176, 48), eye=(246, 200, 50), stripe_k=1.0),
    ("desert", False): dict(grey=(160, 136, 106), display=(150, 110, 80), display2=(164, 132, 96), eye=(196, 150, 60), stripe_k=0.45),
    ("arctic", True): dict(display=(176, 44, 40), display2=(220, 210, 196), eye=(150, 200, 220), stripe_k=0.9),
    ("arctic", False): dict(grey=(140, 136, 130), display=(128, 112, 108), display2=(176, 170, 160), eye=(120, 150, 160), stripe_k=0.4),
}
MOUTH = (150, 40, 40)
GUM = (176, 62, 58)
CHEEK = (128, 36, 28)
TOOTH = (238, 232, 214)
CLAW = (226, 218, 196)
BAYER = P.BAYER


def h(*a):
    x = 0
    for v in a:
        x = (x * 1000003 + int(v) * 7919 + 17) & 0xFFFFFFFF
    x ^= x >> 13
    x = (x * 0x5bd1e995) & 0xFFFFFFFF
    x ^= x >> 15
    return (x & 0xFFFF) / 65535.0


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(a[k] * (1 - t) + b[k] * t for k in range(3))


def lit(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c)


class FarPainter:
    def __init__(self, m, variant, male):
        self.m = m
        pal, sx = PALETTES[variant], SEX[(variant, male)]
        base, dark, stripe, belly = pal["base"], pal["dark"], pal["stripe"], pal["belly"]
        if not male:           # cryptic female: towards grey-brown, low contrast
            g = sx["grey"]
            base, dark = mix(base, g, 0.55), mix(dark, g, 0.4)
            stripe, belly = mix(stripe, dark, 0.5), mix(belly, g, 0.3)
        self.base, self.dark, self.stripe, self.belly = base, dark, stripe, belly
        self.accent = pal["accent"] if male else mix(pal["accent"], base, 0.6)
        self.low, self.pattern = pal["low"], pal["pattern"]
        self.display, self.display2, self.eye, self.stripe_k = sx["display"], sx["display2"], sx["eye"], sx["stripe_k"]
        self.male = male

    def world_point(self, part, c, nx, ny, nz):
        R, t = self.m.world(part)
        lx = c.x + nx * c.w
        ly = c.y + ny * c.h
        lz = c.z + nz * c.d
        p = R @ np.array([lx, -ly, -lz]) + t
        return p[0], -p[1], -p[2]          # x, y-up, z-forward

    def skin(self, role, face, nx, ny, nz, wx, wy, wz, i, j, key, rh=99):
        # vertical band: dark back, base flank, pale belly
        if face == "top":
            col = self.dark
        elif face == "bottom":
            col = self.belly
        else:
            if ny > 0.72:
                col = mix(self.base, self.dark, (ny - 0.72) / 0.28 * 1.4)
            elif ny < self.low and role in ("torso", "neck", "tail", "jaw"):
                col = mix(self.base, self.belly, (self.low - ny) / self.low * 1.5)
            else:
                col = self.base
        # transverse stripes on the back half of the flanks and on top (by world z: continuous over cubes)
        upper = face == "top" or ny > max(0.45, self.low + 0.05)
        if role in ("torso", "tail", "neck", "thigh", "ridge") and upper and face != "bottom":
            if self.pattern == "band":           # open country: crisp regular bands
                ph = (wz + 400 + 1.2 * math.sin(wy * 0.5)) % (6 if role == "tail" else 7)
                hit = 0.9 if ph < 2.4 else 0.0
            elif self.pattern == "blotch":       # closed forest: dappled irregular blotches + broken bands
                b = h(int((wz + 400) // 5), int((wy + 100) // 4), int((wx + 50) // 6))
                ph = (wz + 400 + 2.5 * math.sin(wy * 0.7 + wx * 0.3)) % 8
                hit = 0.85 if (ph < 2.0 and b > 0.25) or b > 0.86 else 0.0
            else:                                # tundra: dark saddle along the back, faint bands
                ph = (wz + 400) % 9
                hit = 0.5 if ph < 1.6 else 0.0
                if face == "top" or ny > 0.85:
                    hit = max(hit, 0.55)
            k = hit * (1.0 if face == "top" or ny > 0.7 else 0.65) * self.stripe_k
            col = mix(col, self.stripe, k)
        # accent speckles (scale tips catching colour), more on males
        if role in ("torso", "tail", "neck", "thigh") and face not in ("bottom",) and \
                h(int(wx * 2), int(wy * 2), int(wz * 2), 7) > (0.965 if self.male else 0.985):
            col = mix(col, self.accent, 0.6)
        if role == "ridge":
            col = mix(col, self.stripe, 0.45)
        # F&A-like speckle: per-texel noise + ordered dither between two tones
        n = h(int(wx * 2), int(wy * 2), int(wz * 2), sum(map(ord, key)))
        f = 0.90 + 0.17 * n
        if BAYER[i % 4][j % 4] < 4:
            f *= 0.92
        if BAYER[(i + 1) % 4][(j + 2) % 4] > 13:
            f *= 1.06
        # scale rows on the flanks: every 3rd row a touch darker
        if face not in ("top", "bottom") and (j + (i // 3)) % 3 == 0:
            f *= 0.95
        # 2.0.28: soft edge light / shadow so the boxes read less flat
        if face not in ("top", "bottom"):
            if j == 0:
                f *= 1.08
            elif j == rh - 1:
                f *= 0.84
        return lit(col, f)

    def texel(self, part, c, face, i, j, rw, rh):
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        role = c.role
        if role == "claw":
            f = 0.85 + 0.2 * (ny if face not in ("top", "bottom") else 1.0)
            return lit(CLAW, f * (0.95 + 0.08 * h(i, j, c.w)))
        if role == "teeth":
            upper = c.key.startswith("teeth_up")
            if face == ("top" if upper else "bottom"):
                return MOUTH                                  # attached side
            if face == ("bottom" if upper else "top"):     # tooth tips: two rows of points along the edges
                if (i in (0, rw - 1) and j % 2 == 0) or (j in (0, rh - 1) and i % 2 == 0):
                    return lit(TOOTH, 0.9 + 0.1 * h(i, j))
                return lit(MOUTH, 0.75)
            root_row = (j == 0) if upper else (j == rh - 1)
            if root_row:
                return GUM
            if i % 2 == 1:
                return lit(MOUTH, 0.7)                        # gap between teeth
            return lit(TOOTH, 0.9 + 0.1 * h(i, j, 3))
        if role == "jaw" and face == "top":
            return lit(MOUTH, 0.9 + 0.15 * h(i, j))
        if role == "snout" and face == "bottom":
            return lit(MOUTH, 0.75 + 0.15 * h(i, j))
        if role == "skull" and face == "bottom":
            return lit(self.stripe, 0.6)                      # throat inside, seen through the jaw gap
        if role == "brow":
            return lit(mix(self.dark, self.stripe, 0.5), 0.9 + 0.15 * h(i, j))
        if role == "horn":         # lacrimal hornlets / postorbital boss: display colour on males
            col = self.display2 if self.male else mix(self.dark, self.display2, 0.25)
            return lit(col, (1.08 if face == "top" else 0.9) * (0.92 + 0.12 * h(i, j)))
        if role == "cheek":        # jugal bulge: display skin with folds
            col = mix(self.display, self.base, 0.3) if self.male else mix(self.base, self.display, 0.35)
            if face in ("east", "west"):
                edge = i == 0 or i == rw - 1
                return lit(col, (0.78 if j % 2 == 1 else 0.95 + 0.1 * h(i, j)) * (0.85 if edge else 1.0))
            return lit(col, 0.85)
        col = self.skin(role, face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
        side = face in ("east", "west")
        pz, py = int(nz * c.d), int(ny * c.h)      # pixel on a side face: pz 0 = back, py 0 = bottom
        # ---- head details (F&A-like: big eye with dark socket, brow shadow, lip line)
        if c.key == "skull" and side:
            if pz == 8 and 7 <= py <= 9:
                return self.eye
            if pz == 9 and 7 <= py <= 9:
                return (16, 10, 8) if py < 9 else lit(self.eye, 0.75)
            if (pz == 10 and 7 <= py <= 8) or (pz == 11 and py == 7) or (8 <= pz <= 10 and py == 6):
                return lit(self.stripe, 0.7)                   # dark socket under / in front of the eye
            if 6 <= pz <= 12 and py == 10:
                return lit(self.stripe, 0.85)                  # brow shadow
            if self.male and 3 <= pz <= 7 and py == 10:
                return lit(self.display2, 0.85)                # male: coloured brow line over the eye
            if py == 0:
                return lit(self.stripe, 0.8)                   # lip line
        if role == "snout" and side:
            if py == 0:
                return lit(self.stripe, 0.75)                  # lip line
            if pz == c.d - 2 and py == c.h - 3:
                return (24, 14, 10)                            # nostril
            if 3 <= pz <= c.d - 3 and 2 <= py <= c.h - 3 and (pz + 2 * py) % 6 == 0:
                col = lit(col, 0.86)                           # snout scale rows
            if pz == 0 and py >= 2:
                col = lit(col, 0.85)                           # step from the skull
        if role == "snout" and face == "front" and j == rh - 1:
            col = lit(col, 0.8)
        if role == "jaw" and side:
            if py == c.h - 1:
                return lit(self.stripe, 0.75)                  # lip line
            if c.key == "jaw_main" and pz <= 3 and (py + pz) % 3 == 0:
                col = lit(col, 0.88)                           # jowl folds
        if role in ("foot", "shin") and face == "bottom":
            return lit(self.dark, 0.7)
        if role == "foot" and side and ny < 0.3:
            col = lit(col, 0.85)
        return col

    def cheek_texel(self, part, c, face, i, j, rw, rh):
        """2.0.37: jaw muscle behind the mouth. Returns a colour for the "masseter" cube and for the skull's lip row
        above it (so the dark lip line stops at the cheek), or None for every other texel."""
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        lip = c.key in self.skulls and face in ("east", "west") and j == rh - 1 and \
            c.z + nz * c.d < self.cheek_front
        if c.key != "masseter" and not lip:
            return None
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        ny = 0.5 if lip else 0.12 + 0.4 * ny                     # flank tone at the skull, pale at the throat
        return self.skin("jaw", face, nx, ny, nz, wx, wy, wz, i, j, c.key, 99)

    def paint(self):
        m = self.m
        self.skulls = ("skull", "dskull", "bskull")
        self.cheek_front = max([c.z + c.d for p in m.parts.values() for c in p.cubes if c.key == "masseter"] or [-999])
        img = Image.new("RGBA", (m.tex_w, m.tex_h), (0, 0, 0, 0))
        px = img.load()
        done = set()
        for n in m.order:
            for c in m.parts[n].cubes:
                if c.key in done:
                    continue
                done.add(c.key)
                u0, v0 = c.uv
                for face, (ru, rv, rw, rh) in P.face_rects(c.w, c.h, c.d).items():
                    for j in range(rh):
                        for i in range(rw):
                            col = self.cheek_texel(n, c, face, i, j, rw, rh) or self.texel(n, c, face, i, j, rw, rh)
                            if col is not None:          # None = transparent: part hidden on this sex (2.0.36)
                                px[u0 + ru + i, v0 + rv + j] = (*[int(v) for v in col], 255)
        return img


def main():
    m, hip = fit_ground()
    (x0, y0, z0), (x1, y1, z1) = m.bounds()
    print(f"hip={hip:.2f} bounds x {x0:.1f}..{x1:.1f}  y {y0:.2f}..{y1:.1f}  z {z0:.1f}..{z1:.1f}  "
          f"atlas {m.tex_w}x{m.tex_h} scale {m.scale:.4f} -> length {(z1 - z0) * m.scale / 16:.2f} blocks")
    tex_dir = ASSETS / "textures" / "entity" / "tyrannosaurus"
    tex_dir.mkdir(parents=True, exist_ok=True)
    for variant in PALETTES:
        for sex in ("male", "female"):
            FarPainter(m, variant, sex == "male").paint().save(tex_dir / f"{sex}_{variant}.png")
    geo = G.geo_json(m)
    (ASSETS / "geo" / "entity" / "tyrannosaurus.geo.json").write_text(
        json.dumps(geo, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (SRC / "tyrannosaurus.bbmodel").write_text(
        json.dumps(G.bbmodel(m, tex_dir / "male_forest.png"), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    # OBJ for the Blender renders (blocks, real render scale, no stretch)
    import blender_audit as BA
    WORK.mkdir(parents=True, exist_ok=True)
    for variant in PALETTES:
        FarPainter(m, variant, True).paint().save(WORK / f"tex_{variant}.png")
    BA.export_obj(m, "tex_forest.png", WORK / "rest.obj", {}, {}, m.scale, 1.0)
    info = dict(scale=round(m.scale, 4), shadow=m.shadow, length_blocks=round((z1 - z0) * m.scale / 16, 2),
                height_blocks=round(y1 * m.scale / 16, 2), atlas=[m.tex_w, m.tex_h])
    (WORK / "info.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    print(info)


if __name__ == "__main__":
    main()
