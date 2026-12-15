"""Procedural 'Minecraft-realism' painter + software preview renderer.
Style goals (Cobblemon-like): real-animal colour logic (countershading, barring, mottling, plumage,
keratin gradients, eyes/teeth/claws) rendered with chunky pixels, ordered dithering and a limited palette,
instead of smooth gradients or a pasted game texture."""
import math
import numpy as np
from PIL import Image, ImageDraw

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3))


def lit(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c)


def bay(i, j):
    return (BAYER[j % 4][i % 4] + 0.5) / 16.0


def h2(a, b, s=0):
    n = (a * 374761393 + b * 668265263 + s * 2147483647) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    n ^= n >> 16
    return (n & 0xFFFF) / 65536.0


def keyhash(key):
    v = 7
    for ch in key:
        v = (v * 131 + ord(ch)) & 0xFFFFFF
    return v


# ----------------------------------------------------------------------- palettes
SAND, SNOW, BARK = (203, 168, 118), (226, 232, 240), (58, 36, 24)

# dorsal, flank, belly, dark(pattern), accent(male display), keratin(horn/claw/beak), eye, pattern, nbars, belly_line
PAL = {
    "velociraptor": dict(dorsal=(84, 70, 56), flank=(116, 94, 70), belly=(198, 178, 146), dark=(42, 32, 28), accent=(176, 84, 40),
                         keratin=(46, 40, 36), eye=(226, 170, 40), pattern="bars", nbars=3, contrast=0.9, feather=(64, 52, 46)),
    "deinonychus": dict(dorsal=(92, 56, 44), flank=(128, 82, 60), belly=(214, 190, 160), dark=(38, 26, 24), accent=(218, 112, 40),
                        keratin=(48, 40, 34), eye=(230, 150, 30), pattern="bars", nbars=3, contrast=1.0, feather=(76, 46, 38)),
    "gallimimus": dict(dorsal=(150, 120, 84), flank=(178, 150, 108), belly=(228, 212, 178), dark=(98, 76, 52), accent=(196, 90, 82),
                       keratin=(120, 96, 66), eye=(210, 150, 40), pattern="spots", nbars=2, contrast=0.8, feather=(150, 120, 84)),
    "dilophosaurus": dict(dorsal=(72, 108, 84), flank=(98, 136, 102), belly=(216, 206, 162), dark=(34, 58, 44), accent=(232, 98, 52),
                          keratin=(70, 60, 44), eye=(240, 190, 40), pattern="spots", nbars=3, contrast=0.9, feather=(72, 108, 84)),
    "tyrannosaurus": dict(dorsal=(86, 92, 60), flank=(114, 106, 74), belly=(198, 186, 142), dark=(50, 52, 36), accent=(150, 74, 50),
                          keratin=(222, 212, 184), eye=(226, 160, 30), pattern="mottle", nbars=4, contrast=0.8, feather=(86, 92, 60)),
    "spinosaurus": dict(dorsal=(46, 94, 104), flank=(74, 118, 110), belly=(208, 202, 170), dark=(22, 50, 58), accent=(196, 84, 58),
                        keratin=(214, 204, 176), eye=(236, 190, 40), pattern="bars", nbars=4, contrast=1.0, feather=(46, 94, 104)),
    "triceratops": dict(dorsal=(118, 104, 92), flank=(142, 124, 106), belly=(192, 178, 150), dark=(70, 58, 50), accent=(170, 78, 58),
                        keratin=(228, 216, 184), eye=(214, 150, 40), pattern="mottle", nbars=3, contrast=0.9, feather=(118, 104, 92)),
    "brachiosaurus": dict(dorsal=(104, 116, 110), flank=(132, 142, 128), belly=(192, 194, 172), dark=(72, 84, 82), accent=(186, 176, 140),
                          keratin=(150, 148, 130), eye=(200, 150, 50), pattern="mottle", nbars=3, contrast=0.8, feather=(104, 116, 110)),
    "stegosaurus": dict(dorsal=(112, 90, 62), flank=(138, 112, 78), belly=(198, 178, 138), dark=(66, 50, 34), accent=(186, 104, 58),
                        keratin=(230, 220, 190), eye=(214, 150, 40), pattern="bars", nbars=3, contrast=0.8, feather=(112, 90, 62)),
    "ankylosaurus": dict(dorsal=(98, 84, 70), flank=(126, 108, 86), belly=(180, 164, 130), dark=(56, 46, 38), accent=(214, 200, 168),
                         keratin=(222, 210, 178), eye=(210, 150, 40), pattern="mottle", nbars=3, contrast=0.8, feather=(98, 84, 70)),
    "pteranodon": dict(dorsal=(150, 128, 102), flank=(176, 152, 120), belly=(216, 198, 172), dark=(92, 70, 52), accent=(202, 64, 50),
                       keratin=(216, 184, 118), eye=(220, 150, 40), pattern="mottle", nbars=2, contrast=0.7, feather=(150, 128, 102),
                       membrane=(172, 130, 92)),
    # 2.0.11 new species
    "carnotaurus": dict(dorsal=(120, 72, 56), flank=(150, 98, 72), belly=(210, 186, 150), dark=(64, 36, 30), accent=(196, 60, 40),
                        keratin=(60, 50, 44), eye=(230, 170, 40), pattern="mottle", nbars=3, contrast=0.9, feather=(120, 72, 56)),
    "parasaurolophus": dict(dorsal=(96, 104, 68), flank=(128, 132, 88), belly=(210, 200, 160), dark=(56, 64, 40), accent=(200, 120, 50),
                            keratin=(120, 104, 80), eye=(214, 150, 40), pattern="bars", nbars=4, contrast=0.9, feather=(96, 104, 68)),
    "pachycephalosaurus": dict(dorsal=(124, 100, 74), flank=(150, 126, 94), belly=(206, 190, 156), dark=(78, 58, 40), accent=(176, 64, 56),
                               keratin=(226, 214, 186), eye=(214, 150, 40), pattern="spots", nbars=3, contrast=0.8, feather=(124, 100, 74)),
    "compsognathus": dict(dorsal=(112, 104, 70), flank=(140, 130, 92), belly=(214, 204, 170), dark=(66, 60, 40), accent=(170, 120, 60),
                          keratin=(70, 60, 44), eye=(226, 170, 40), pattern="bars", nbars=3, contrast=0.9, feather=(120, 110, 76)),
    "microraptor": dict(dorsal=(30, 32, 44), flank=(40, 44, 60), belly=(70, 72, 84), dark=(14, 14, 20), accent=(70, 110, 170),
                        keratin=(40, 38, 40), eye=(220, 170, 40), pattern="spots", nbars=2, contrast=0.6, feather=(26, 28, 40)),
    # 2.0.19 new species (simple cube models)
    "allosaurus": dict(dorsal=(110, 84, 62), flank=(140, 108, 78), belly=(212, 192, 156), dark=(60, 42, 32), accent=(190, 70, 46),
                       keratin=(60, 50, 44), eye=(230, 170, 40), pattern="bars", nbars=4, contrast=0.9, feather=(110, 84, 62)),
    "baryonyx": dict(dorsal=(72, 96, 88), flank=(104, 124, 106), belly=(214, 206, 172), dark=(36, 52, 50), accent=(200, 110, 60),
                     keratin=(214, 204, 176), eye=(236, 190, 40), pattern="spots", nbars=3, contrast=0.9, feather=(72, 96, 88)),
    "oviraptor": dict(dorsal=(96, 76, 62), flank=(130, 104, 82), belly=(220, 204, 176), dark=(40, 32, 28), accent=(70, 120, 170),
                      keratin=(214, 180, 110), eye=(226, 170, 40), pattern="bars", nbars=3, contrast=0.9, feather=(90, 70, 58)),
    "iguanodon": dict(dorsal=(98, 108, 76), flank=(128, 134, 96), belly=(208, 200, 160), dark=(58, 66, 44), accent=(182, 120, 60),
                      keratin=(214, 200, 160), eye=(214, 150, 40), pattern="mottle", nbars=3, contrast=0.8, feather=(98, 108, 76)),
    "diplodocus": dict(dorsal=(108, 104, 96), flank=(136, 130, 116), belly=(196, 190, 170), dark=(70, 66, 60), accent=(170, 140, 100),
                       keratin=(150, 148, 130), eye=(200, 150, 50), pattern="bars", nbars=5, contrast=0.7, feather=(108, 104, 96)),
    "dimorphodon": dict(dorsal=(60, 56, 52), flank=(92, 84, 74), belly=(206, 196, 176), dark=(30, 28, 26), accent=(210, 170, 40),
                        keratin=(220, 190, 120), eye=(230, 160, 40), pattern="mottle", nbars=2, contrast=0.8, feather=(60, 56, 52),
                        membrane=(120, 96, 80)),
    "ostrich": dict(dorsal=(40, 36, 34), flank=(52, 46, 42), belly=(214, 206, 196), dark=(20, 18, 18), accent=(236, 232, 226),
                    keratin=(220, 196, 160), eye=(110, 70, 40), pattern="spots", nbars=1, contrast=0.4, feather=(34, 30, 28)),
    "crocodile": dict(dorsal=(70, 80, 50), flank=(98, 104, 66), belly=(206, 198, 150), dark=(36, 42, 26), accent=(150, 140, 80),
                      keratin=(214, 206, 180), eye=(210, 190, 60), pattern="bars", nbars=6, contrast=1.0, feather=(70, 80, 50)),
    "komodo_dragon": dict(dorsal=(96, 86, 70), flank=(118, 106, 84), belly=(170, 160, 132), dark=(60, 52, 42), accent=(200, 150, 60),
                          keratin=(60, 54, 48), eye=(200, 160, 60), pattern="mottle", nbars=3, contrast=0.7, feather=(96, 86, 70)),
    "giant_tortoise": dict(dorsal=(78, 70, 58), flank=(110, 100, 84), belly=(170, 158, 128), dark=(46, 40, 32), accent=(140, 120, 90),
                           keratin=(60, 56, 50), eye=(60, 50, 40), pattern="mottle", nbars=3, contrast=0.6, feather=(78, 70, 58)),
    "owl": dict(dorsal=(120, 92, 62), flank=(154, 122, 86), belly=(222, 206, 176), dark=(60, 44, 30), accent=(236, 170, 40),
                keratin=(60, 56, 54), eye=(250, 190, 30), pattern="bars", nbars=4, contrast=0.9, feather=(130, 100, 70)),
    "gecko": dict(dorsal=(110, 130, 160), flank=(130, 150, 176), belly=(220, 214, 200), dark=(220, 110, 60), accent=(230, 120, 60),
                  keratin=(80, 80, 90), eye=(220, 190, 80), pattern="spots", nbars=3, contrast=1.0, feather=(110, 130, 160)),
}


# 2.0.14: body parts covered by plumage (feather texture instead of scales). Lower legs and feet stay scaly,
# as in birds and in the feathered dinosaur fossils.
_FULL = ("torso", "neck", "tail", "thigh", "arm", "head")
PLUMAGE = {"velociraptor": _FULL, "deinonychus": _FULL, "microraptor": _FULL,
           "compsognathus": ("torso", "neck", "tail", "thigh"),
           "gallimimus": ("torso", "tail", "thigh", "arm"),
           "pteranodon": ("torso", "neck", "tail"),          # pycnofibres
           # 2.0.19
           "oviraptor": _FULL, "ostrich": ("torso", "tail", "thigh", "arm"), "owl": _FULL,
           "dimorphodon": ("torso", "neck")}


# 2.0.14: front teeth only on the theropods; beaked herbivores and ornithomimids get a keratin beak instead
TOOTHED = {"velociraptor", "deinonychus", "dilophosaurus", "tyrannosaurus", "spinosaurus", "carnotaurus",
           "compsognathus", "microraptor", "allosaurus", "baryonyx", "dimorphodon", "crocodile", "komodo_dragon"}
BEAKED = {"oviraptor", "iguanodon", "ostrich", "owl", "giant_tortoise", "gallimimus", "parasaurolophus", "pachycephalosaurus", "stegosaurus", "ankylosaurus"}


def palette_for(species, variant, male):
    p = dict(PAL[species])
    for k in ("dorsal", "flank", "belly", "feather"):
        c = p[k]
        if variant == "desert":
            c = mix(c, SAND, 0.42)
            if k == "belly":
                c = lit(c, 1.05)
        elif variant == "arctic":
            c = mix(c, SNOW, 0.55 if k != "belly" else 0.7)
        p[k] = c
    if variant == "desert":
        p["dark"] = mix(p["dark"], BARK, 0.45)
        p["accent"] = mix(p["accent"], (226, 120, 40), 0.35)
    elif variant == "arctic":
        p["dark"] = mix(p["dark"], (36, 48, 66), 0.5)
        p["accent"] = mix(p["accent"], (96, 150, 214), 0.4)
        p["keratin"] = lit(mix(p["keratin"], SNOW, 0.25), 1.0)
    if not male:
        p["accent"] = mix(p["accent"], p["flank"], 0.55)
        p["contrast"] *= 0.62
        p["belly"] = lit(p["belly"], 1.04)
    if "membrane" in p:
        p["membrane"] = mix(p["membrane"], SAND if variant == "desert" else SNOW if variant == "arctic" else p["membrane"],
                            0.3 if variant != "forest" else 0)
    return p


# ------------------------------------------------------------------- texel mapping
def face_rects(w, h, d):
    return {"top": (d, 0, w, d), "bottom": (d + w, 0, w, d), "west": (0, d, d, h),
            "front": (d, d, w, h), "east": (d + w, d, d, h), "back": (2 * d + w, d, w, h)}


def texel_info(face, i, j, rw, rh):
    if face in ("top", "bottom"):
        return (i + .5) / rw, (1.0 if face == "top" else 0.0), (j + .5) / rh
    ny = 1 - (j + .5) / rh
    if face == "front":
        return (i + .5) / rw, ny, 1.0
    if face == "back":
        return 1 - (i + .5) / rw, ny, 0.0
    if face == "west":
        return 0.0, ny, (i + .5) / rw
    return 1.0, ny, 1 - (i + .5) / rw          # east


BODY_ROLES = {"torso", "neck", "tail", "thigh", "shin", "head", "snout", "jaw", "arm", "foot", "toe", "skin"}


class Painter:
    def __init__(self, species, variant, male, seed=1):
        self.sp, self.variant, self.male = species, variant, male
        self.P = palette_for(species, variant, male)
        self.fine = True        # 2.0.15: fewer accent speckles on the contour plumage
        self.seed = seed + keyhash(species) % 997 + (0 if male else 31) + {"forest": 0, "desert": 211, "arctic": 419}[variant]

    def plumaged(self, role):
        return role in PLUMAGE.get(self.sp, ())

    def scale_texel(self, col, i, j, key, yy, face):
        """Staggered scale cells. Dorsal scales are larger (3 px) than flank/belly ones (2 px), like the
        tuberculate and feature scales known from hadrosaur and tyrannosaur skin impressions."""
        big = yy > 0.62 or face == "top"
        s = 3 if big else 2
        jj = j // s
        ii = (i + (s // 2 if jj % 2 else 0)) // s
        pi = (i + (s // 2 if jj % 2 else 0)) % s
        pj = j % s
        n = h2(ii, jj, self.seed + keyhash(key))
        col = lit(col, 0.95 + 0.1 * n)
        if pj == 0 and pi == 0:
            col = lit(col, 1.08)
        elif pj == s - 1 and pi == s - 1:
            col = lit(col, 0.86)
        if big and n > 0.93:                       # scattered feature scales
            col = lit(mix(col, self.P["dark"], 0.25), 1.0)
        return col

    def feather_texel(self, col, i, j, key, yy):
        """Overlapping contour feathers: 3x2 cells in staggered rows, each with a lit tip and a dark shaft
        shadow; male display colour shows on a few tips."""
        P = self.P
        jj = j // 2
        off = 1 if jj % 2 else 0
        ii = (i + off) // 3
        pi = (i + off) % 3
        pj = j % 2
        n = h2(ii, jj, self.seed + 3 + keyhash(key))
        col = mix(col, P["feather"], 0.55)
        col = lit(col, 0.93 + 0.12 * n)
        if pj == 1 and pi == 1:
            col = lit(col, 1.12)                       # feather tip
        elif pj == 0 and pi == 0:
            col = lit(col, 0.84)                       # overlap shadow
        if self.male and yy > 0.6 and n > (0.96 if getattr(self, "fine", False) else 0.86):
            col = mix(col, P["accent"], 0.45)
        return col

    # base skin: countershading, dithered transitions, scale jitter
    def skin(self, nx, ny, nz, face, i, j, key, role):
        P = self.P
        yy = 1.0 if face == "top" else 0.0 if face == "bottom" else ny
        b = bay(i, j)
        bl = 0.42
        col = P["belly"] if b > min(1, max(0, (yy - (bl - 0.12)) / 0.24)) else P["flank"]
        if b < min(1, max(0, (yy - 0.58) / 0.28)):
            col = P["dorsal"]
        # 2.0.14: surface micro-detail instead of random clusters: overlapping feather tips on plumaged parts,
        # staggered scale cells (light top-left rim, dark bottom-right seam) on bare skin.
        if self.plumaged(role):
            col = self.feather_texel(col, i, j, key, yy)
        else:
            col = self.scale_texel(col, i, j, key, yy, face)
        # patterns (dorsal & upper flank only)
        k = keyhash(key)
        con = P["contrast"]
        if yy > 0.34 and role in ("torso", "tail", "neck", "thigh", "arm"):
            if P["pattern"] == "bars":
                f = (nz * P["nbars"] + (k % 7) / 7.0) % 1.0
                if face in ("top", "bottom"):
                    f = (nz * P["nbars"] + (k % 7) / 7.0) % 1.0
                fade = min(1.0, (yy - 0.34) / 0.4)
                if f < 0.34 and h2(i, j, self.seed + 9) < fade * (0.55 + 0.45 * con):
                    col = mix(col, P["dark"], 0.55 * con + 0.25)
            elif P["pattern"] == "spots":
                cx, cy = (i + 1) // 3, (j + 1) // 3
                if h2(cx, cy, self.seed + k) < 0.30 * (0.5 + con) and (i + 1) % 3 != 0 and (j + 1) % 3 != 0:
                    col = mix(col, P["dark"], 0.5 * con + 0.2)
            else:  # mottle
                n2 = h2(i // 2, j // 2, self.seed + 77 + k)
                if n2 < 0.22 * (0.4 + con):
                    col = mix(col, P["dark"], 0.38 * con + 0.18)
                elif n2 > 0.9:
                    col = lit(col, 1.1)
        return col

    # --- head details ---------------------------------------------------------
    def head_detail(self, col, role, face, nx, ny, nz, i, j, rw, rh, w, h, d):
        P = self.P
        if role in ("head", "snout") and face in ("west", "east"):
            # mouth line
            if role == "snout" and abs(ny - 0.22) < 0.5 / max(1, rh):
                return lit(P["dark"], 0.7)
            if role == "head" and j == rh - 2 and nz > 0.3:
                return lit(P["dark"], 0.7)
            # upper teeth fringe (2.0.14: only animals that had teeth at the front of the mouth)
            if role == "snout" and j == rh - 1 and (i % 2 == 0) and self.sp in TOOTHED:
                return (232, 228, 214)
        if role == "snout" and self.sp in BEAKED and nz > 0.45:
            # 2.0.14: keratin beak (rhamphotheca) over the front of the snout
            return lit(mix(P["keratin"], P["dark"], 0.25), 0.85 + 0.3 * (1 - ny) * 0.5 + 0.1 * h2(i, j, self.seed + 40))
        if role == "head" and face in ("west", "east"):
            ex, ey = 0.62, 0.62
            ew = max(1, int(round(rw * 0.2)))
            ci, cj = int(round(rw * ex)), int(round((1 - ey) * rh))
            if ci <= i < ci + ew and cj <= j < cj + ew:
                pupil = (ew >= 2 and i == ci + ew // 2 and j == cj + ew // 2) or ew == 1
                return (14, 12, 12) if pupil else P["eye"]
            if cj - 1 == j and ci - 1 <= i <= ci + ew:       # brow
                return lit(P["dark"], 0.8)
        if role == "snout":
            if face == "top" and nz > 0.8 and (abs(nx - 0.3) < 0.5 / max(1, rw) or abs(nx - 0.7) < 0.5 / max(1, rw)):
                return (22, 18, 18)
            if face == "front" and ny > 0.5 and (abs(nx - 0.3) < 0.6 / max(1, rw) or abs(nx - 0.7) < 0.6 / max(1, rw)):
                return (22, 18, 18)
        return col

    # --- master texel ------------------------------------------------------------
    def texel(self, role, face, nx, ny, nz, i, j, rw, rh, w, h, d, key):
        P = self.P
        male = self.male
        if role in BODY_ROLES - {"jaw"}:
            col = self.skin(nx, ny, nz, face, i, j, key, role)
            if role in ("foot", "toe", "shin") and face != "top":
                col = mix(col, P["dark"], 0.18 + (0.2 if role == "toe" else 0))
            if role == "toe":
                # toe separation + claw tint at the tip
                if face == "top" and w >= 3 and (i == w // 3 or i == (2 * w) // 3):
                    col = lit(P["dark"], 0.8)
                if nz > 0.85 and face in ("front", "top"):
                    col = mix(col, P["keratin"], 0.7)
            if role == "tail" and male and face == "top" and nz < 0.25 and P["accent"] != P["flank"] and h2(i, j, 3) < 0.35:
                col = mix(col, P["accent"], 0.45)
            if role == "torso" and male and face in ("front", "bottom") and ny > 0.35 and ny < 0.6 and self.sp in (
                    "gallimimus", "dilophosaurus", "velociraptor", "deinonychus", "tyrannosaurus", "spinosaurus"):
                col = mix(col, P["accent"], 0.25 * (1 - abs(ny - 0.47) / 0.15))
            return self.head_detail(col, role, face, nx, ny, nz, i, j, rw, rh, w, h, d)
        if role == "jaw":
            if face == "top":
                return mix((190, 84, 88), (150, 60, 66), 0.4 if (i + j) % 3 == 0 else 0.0)
            col = self.skin(nx, ny, nz, face, i, j, key, "jaw")
            if face in ("west", "east") and j == 0 and i % 2 == 0 and self.sp in TOOTHED:
                return (232, 228, 214)
            if self.sp in BEAKED and nz > 0.6:
                return lit(mix(P["keratin"], P["dark"], 0.3), 0.9)
            return col
        if role == "claw":
            t = 0.0 if face != "bottom" else 0.3
            return mix(lit(P["keratin"], 0.85 + 0.25 * nz), (16, 14, 14), 0.25 + t)
        if role in ("horn", "spike", "beak", "crest", "club"):
            base = P["keratin"]
            if role == "crest":
                base = mix(mix(P["accent"], P["keratin"], 0.3), P["flank"], 0.0 if male else 0.4)
            if role == "club":
                base = mix(P["flank"], (150, 140, 124), 0.6)
                return lit(base, 0.82 + 0.3 * h2(i, j, self.seed + 4))
            if role == "beak":
                base = mix(P["keratin"], (24, 20, 18), 0.0)
            long_axis = ny if h > d and h > w else nz
            col = lit(base, 0.78 + 0.34 * long_axis)
            col = lit(col, 0.94 + 0.12 * h2(i // 2, j, self.seed + 6))
            if role == "crest" and (i + j) % 4 == 0:
                col = lit(col, 0.86)
            return col
        if role in ("plate", "sail", "frill"):
            base = mix(P["accent"], P["flank"], 0.0 if male else 0.35)
            if role == "frill":
                base = mix(P["flank"], P["accent"], 0.45 if male else 0.2)
            elif role == "plate":   # 2.0.11: keratin-sheathed bone, display colour only toward the rim
                base = mix(P["accent"], P["flank"], 0.3 if male else 0.55)
            vein = (rw > 2 and ((i + (j // 3)) % 3 == 0)) or (rh > 4 and h2(i, j, self.seed + 8) < 0.06)
            col = lit(base, 0.88 + 0.22 * ny)
            if vein:
                col = mix(col, P["dark"], 0.5)
            edge = ny > 0.9 or nx < 0.08 or nx > 0.92
            if edge:
                col = lit(col, 1.14)
            if role == "frill" and ny < 0.12 and (i % 3 == 0):
                col = mix(P["keratin"], P["accent"], 0.2)
            return col
        if role == "armor":
            cx, cy = i % 3, j % 3
            col = mix(P["flank"], P["dorsal"], 0.4)
            if face == "top":
                if cx == 1 and cy == 1:
                    return lit(P["accent"], 0.98)
                if cx == 0 or cy == 0:
                    return lit(P["dark"], 1.0)
                return lit(col, 1.05)
            return lit(mix(col, P["dark"], 0.3), 0.9 + 0.2 * h2(i, j, self.seed + 2))
        if role == "feather":
            # 2.0.14: long pennaceous feathers: 2-px vanes split by a darker rachis line, transverse barring
            # every few texels along the feather (wild-type bird barring), lighter fringe at the tips.
            f = P["feather"]
            along = nz if face in ("top", "bottom", "west", "east") else ny
            band = int(along * max(rw, rh) / 3) % 2 == 0
            col = lit(mix(f, P["dark"], 0.38 if band else 0.08), 0.92 + 0.1 * h2(i // 2, j, self.seed + 21))
            across = i if face in ("top", "bottom", "front", "back") else j
            if across % 3 == 2:
                col = lit(col, 0.8)                      # rachis / gap between feathers
            if along < 0.12:
                col = mix(col, P["belly"], 0.35)         # pale tips (trailing end)
            if male and face in ("top", "bottom", "west", "east") and h2(i, j, 12) < (0.03 if self.fine else 0.14):
                col = mix(col, P["accent"], 0.55)
            return col
        if role in ("plume", "plume_pale", "plume_dark"):
            # 2.0.15: one contour feather per cube (the shingle rows of detail_2_0_15): coloured body, darker
            # shadow under the feather above, pale cream tip on the lower edge -> the chevron rows of the
            # reference sheet. Sides use the lower edge, top/bottom faces the trailing edge.
            base = {"plume": mix(P["feather"], P["flank"], 0.35), "plume_dark": mix(P["feather"], P["dark"], 0.55),
                    "plume_pale": mix(P["belly"], (238, 232, 218), 0.3)}[role]
            n = h2(keyhash(key), i // 3, self.seed + 31)
            col = lit(base, 0.9 + 0.16 * n)
            edge = (j == rh - 1) if face in ("west", "east", "front", "back") else (nz < 0.5 / max(1, rh))
            under = (j == 0) if face in ("west", "east", "front", "back") else False
            if edge:
                col = mix(col, (240, 234, 220), 0.7) if role != "plume_pale" else mix(col, P["dark"], 0.55)
            elif under:
                col = lit(col, 0.72)
            elif role == "plume" and face in ("west", "east") and (i + j) % 5 == 0:
                col = mix(col, P["dark"], 0.35)           # barring
            if male and role == "plume" and not edge and h2(i, j, self.seed + 32) < 0.05:
                col = mix(col, P["accent"], 0.5)
            return col
        if role in ("feather_pale", "feather_dark"):
            # 2.0.15: layered plumage like the reference sheet: pale (white-tipped, dark-barred) and dark
            # (crown, nape, primaries) feathers alternate with the base feather colour.
            f = P["feather"]
            along = nz if face in ("top", "bottom", "west", "east") else ny
            if role == "feather_pale":
                base = mix(P["belly"], (236, 230, 216), 0.35)
                band = int(along * max(rw, rh) / 2) % 3 == 0
                col = mix(base, P["dark"], 0.55 if band else 0.0)
            else:
                col = mix(f, P["dark"], 0.62)
            col = lit(col, 0.92 + 0.12 * h2(i // 2, j, self.seed + 23))
            across = i if face in ("top", "bottom", "front", "back") else j
            if across % 3 == 2:
                col = lit(col, 0.82)
            if male and role == "feather_dark" and h2(i, j, 14) < 0.12:
                col = mix(col, P["accent"], 0.5)
            return col
        if role == "tooth":
            return lit((236, 230, 212), 0.86 + 0.18 * ny)
        if role == "scute":
            # 2.0.15: raised dorsal scales / small osteoderms: darker than the back, lit crown, dark seam
            col = mix(P["dorsal"], P["dark"], 0.35)
            if face == "top":
                return lit(col, 1.12 if (i + j) % 2 == 0 else 1.0)
            return lit(col, 0.8 + 0.2 * ny)
        if role == "wing_bone":
            return lit(mix(P["flank"], P["dorsal"], 0.4), 0.9 + 0.2 * ny)
        if role == "wing_membrane":
            mem = P.get("membrane", P["flank"])
            col = lit(mem, 0.9 + 0.15 * nz)
            if (i + j * 2) % 5 == 0 and h2(i, j, self.seed + 3) < 0.7:     # veins
                col = lit(mem, 0.62)
            if face in ("top", "bottom") and nz > 0.88:
                col = lit(col, 0.72)
            return col
        return P["flank"]

    def paint(self, model):
        if getattr(model, "s16", None) is not None:      # 2.0.16 sculpted species: reference-palette painter
            if getattr(model.s16, "natural", False):     # skill ingen-dino-natural-modeler: texture for the model
                # 2.0.17: HD painter (F x F texels per model pixel, same UVs), painted over the finished model
                import sys as _sys
                from pathlib import Path as _P
                _sys.path.insert(0, str(_P(__file__).resolve().parent / "s17"))
                import paint_hd
                return paint_hd.PainterHD(model, self.variant, self.male).paint()
            import paint16
            return paint16.Painter16(model, self.variant, self.male).paint()
        W, H = model.tex_w, model.tex_h
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        px = img.load()
        done = set()
        for n in model.order:
            for c in model.parts[n].cubes:
                if c.key in done:
                    continue
                done.add(c.key)
                u0, v0 = c.uv
                for face, (ru, rv, rw, rh) in face_rects(c.w, c.h, c.d).items():
                    for j in range(rh):
                        for i in range(rw):
                            nx, ny, nz = texel_info(face, i, j, rw, rh)
                            nm = getattr(c, "nmap", None)
                            if nm:      # 2.0.15: slice of a sculpted box -> shade as part of the whole box
                                nx, ny, nz = nm[0] + nx * nm[1], nm[2] + ny * nm[3], nm[4] + nz * nm[5]
                            col = self.texel(c.role, face, nx, ny, nz, i, j, rw, rh, c.w, c.h, c.d, c.key)
                            px[u0 + ru + i, v0 + rv + j] = (*col, 255)
        return img


# --------------------------------------------------------------------------- preview
FACE_CORNERS = {   # TL, TR, BL, BR as (ix, iy, iz) ; iy 0 = model min y (world top), iz 0 = front
    "front": ((0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0)),
    "back": ((1, 0, 1), (0, 0, 1), (1, 1, 1), (0, 1, 1)),
    "east": ((1, 0, 0), (1, 0, 1), (1, 1, 0), (1, 1, 1)),
    "west": ((0, 0, 1), (0, 0, 0), (0, 1, 1), (0, 1, 0)),
    "top": ((0, 0, 1), (1, 0, 1), (0, 0, 0), (1, 0, 0)),
    "bottom": ((0, 1, 1), (1, 1, 1), (0, 1, 0), (1, 1, 0)),
}
NORMALS = {"front": (0, 0, -1), "back": (0, 0, 1), "east": (1, 0, 0), "west": (-1, 0, 0), "top": (0, -1, 0), "bottom": (0, 1, 0)}
VIEWS = {   # camera direction (toward viewer, model space), screen-x axis, screen-y axis
    "side": ((1, 0, 0), (0, 0, -1), (0, 1, 0)),
    "front": ((0, 0, -1), (-1, 0, 0), (0, 1, 0)),
    "top": ((0, -1, 0), (-1, 0, 0), (0, 0, 1)),
}


def render_view(model, tex, view="side", ppu=6, pose=None, bg=(34, 38, 46, 255)):
    cam, ax, ay = (np.array(v, float) for v in VIEWS[view])
    polys = []
    tp = tex.load()
    for n in model.order:
        R, t = model.world(n, pose)
        for c in model.parts[n].cubes:
            pts = model.cube_corners(n, c, pose)
            rects = face_rects(c.w, c.h, c.d)
            for face, corners in FACE_CORNERS.items():
                nrm = R @ np.array(NORMALS[face], float)
                if nrm @ cam <= 1e-6:
                    continue
                src_face = face
                flip = False
                if c.mirror:
                    flip = True
                    src_face = {"east": "west", "west": "east"}.get(face, face)
                ru, rv, rw, rh = rects[src_face]
                P = np.array([pts[k] for k in corners])   # TL,TR,BL,BR
                # 2.0.15: vectorised per-face texel quads (the per-texel loop was too slow at 2x resolution)
                u = np.arange(rw + 1) / rw
                v = np.arange(rh + 1) / rh
                top = P[0][None, :] * (1 - u)[:, None] + P[1][None, :] * u[:, None]
                bot = P[2][None, :] * (1 - u)[:, None] + P[3][None, :] * u[:, None]
                G = top[None, :, :] * (1 - v)[:, None, None] + bot[None, :, :] * v[:, None, None]   # (rh+1, rw+1, 3)
                D = G @ cam
                SX = G @ ax
                SY = G @ ay
                for j in range(rh):
                    for i in range(rw):
                        ii = (rw - 1 - i) if flip else i
                        col = tp[c.uv[0] + ru + ii, c.uv[1] + rv + j]
                        if col[3] == 0:
                            continue
                        depth = float(D[j, i] + D[j, i + 1] + D[j + 1, i + 1] + D[j + 1, i]) / 4
                        polys.append((depth, [(float(SX[j, i]), float(SY[j, i])), (float(SX[j, i + 1]), float(SY[j, i + 1])),
                                              (float(SX[j + 1, i + 1]), float(SY[j + 1, i + 1])),
                                              (float(SX[j + 1, i]), float(SY[j + 1, i]))], col))
    if not polys:
        return Image.new("RGBA", (8, 8), bg)
    xs = [p[0] for _, pl, _ in polys for p in pl]
    ys = [p[1] for _, pl, _ in polys for p in pl]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    pad = 4
    W, H = int((x1 - x0) * ppu) + pad * 2, int((y1 - y0) * ppu) + pad * 2
    img = Image.new("RGBA", (W, H), bg)
    dr = ImageDraw.Draw(img)
    for depth, pl, col in sorted(polys, key=lambda a: a[0]):
        pts = [((x - x0) * ppu + pad, (y - y0) * ppu + pad) for x, y in pl]
        dr.polygon(pts, fill=tuple(col[:3]) + (255,), outline=tuple(col[:3]) + (255,))
    return img
