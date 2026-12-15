#!/usr/bin/env python3
"""InGen Genes 2.0.49 - Diplodocus in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal (~26 m): very long low neck, fore legs shorter than the hind legs (back highest at the hips), very long tail
ending in a thin whip, small head with a broad square muzzle and peg teeth only at the front. A median row of narrow
skin spines was reported on diplodocid tails (Czerkas 1992), maybe going on over body and neck: debated. Skin: small
scales (up to ~10 mm, Gallagher et al. 2021). Mottled rather than plain, as in the 2.0.35 Brachiosaurus.

Dimorphism is a GUESS: males get taller, coloured spines ("pm_*") and a banded whip.

  py -3 scripts/pipeline/s26/diplo_far49.py [--one] [--norender] [--fixpose]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from model_dsl import Model, C          # noqa: E402
import paint as P                        # noqa: E402
import brachio_far35 as BR               # noqa: E402
from trex_far26 import h, lit, mix       # noqa: E402
from raptor_far29 import RC              # noqa: E402
import far_kit                           # noqa: E402


def spines(top, z0, z1, n, big=True):
    """n median skin spines from z0 to z1, alternately tall and low; tall ones get a male-only tip."""
    out = []
    for k in range(n):
        z = z0 + (z1 - z0) * (k + 0.5) / n - 1
        if k % 2 == 0 and big:
            out += [C("spine", (1, 3, 2), (-0.5, top - 0.5, z), "spine"),
                    C("pm_spine", (1, 2, 1), (-0.5, top + 2.5, z), "spine")]
        else:
            out.append(C("spine_low", (1, 2, 2), (-0.5, top - 0.5, z), "spine"))
    return out


def build(hip_y=40.0):
    m = Model("diplodocus", 5.6, shadow=2.4)
    m.add("body", None, (0, hip_y, 0), (5, 0, 0), [
        *RC("hips", (22, 25, 20), (-11, -13, -13), "torso", 3),
        *RC("belly", (25, 29, 25), (-12.5, -17, 4), "torso", 4),
        *RC("chest", (21, 25, 16), (-10.5, -15, 27), "torso", 3),
        C("back_ridge", (6, 2, 44), (-3, 11, -9), "ridge"), *spines(13, -10, 35, 6)])
    neck = [("neck_1", "body", (0, 0, 39), -26, (14, 17, 21), 3), ("neck_2", "neck_1", (0, 0.5, 18), -6, (11, 14, 21), 2),
            ("neck_3", "neck_2", (0, 0.5, 18), 2, (10, 11, 21), 2), ("neck_4", "neck_3", (0, 0.5, 18), 4, (8, 9, 21), 1),
            ("neck_5", "neck_4", (0, 0.3, 18), 5, (6, 7, 18), 1)]
    for name, parent, piv, rx, (w, hh, d), b in neck:
        m.add(name, parent, piv, (rx, 0, 0), [
            *RC(name.replace("_", ""), (w, hh, d), (-w / 2, -hh / 2, -3), "neck", b),
            *spines(hh / 2, -1, d - 4, 2)])
    # skull block as deep as skull + jaw: closed cheek, the mouth ends in front of the eye
    m.add("head", "neck_5", (0, 0.5, 14), (34, 0, 0), [
        C("diskull", (8, 9, 8), (-4, -5.5, -3), "skull"),
        C("snout", (7, 5, 5), (-3.5, -2.5, 5), "snout"),
        C("muzzle", (8, 4, 4), (-4, -2.6, 10), "snout"),          # broad square muzzle
        C("pegs", (6, 1, 1), (-3, -3.4, 12.6), "peg")])
    m.add("jaw", "head", (0, -2.5, 5), (0, 0, 0), [
        C("jaw_main", (6, 2, 5), (-3, -2.2, 0), "jaw"), C("jaw_front", (7, 2, 3), (-3.5, -2.1, 4.6), "jaw")])
    tail = [("tail_1", "body", (0, 1, -11), -8, (16, 19, 22), 3), ("tail_2", "tail_1", (0, 1, -20), -1, (12, 14, 23), 3),
            ("tail_3", "tail_2", (0, 1, -21), 3, (9, 10, 24), 2), ("tail_4", "tail_3", (0, 0.5, -22), 4, (6, 6, 24), 1),
            ("tail_5", "tail_4", (0, 0, -22), 3, (3, 3, 25), 0), ("tail_6", "tail_5", (0, 0, -23), 2, (1, 1, 30), 0)]
    for k, (name, parent, piv, rx, (w, hh, d), b) in enumerate(tail):
        key = name.replace("_", "")
        cubes = RC(key, (w, hh, d), (-w / 2, -hh / 2, -d + 2), "tail", b) if b else \
            [C(key, (w, hh, d), (-w / 2, -hh / 2, -d + 2), "tail")]
        if k < 5:
            cubes = [*cubes, *spines(hh / 2, -d + 3, 0, 3 if k < 4 else 2, big=k < 4)]
        m.add(name, parent, piv, (rx, 0, 0), cubes)
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"f{s}_upper", None, (sx * 10, hip_y - 8, 34), (6, 0, 0), [
            *RC("f_upper", (8, 19, 11), (-4, -15, -5.5), "thigh", 2)])
        m.add(f"f{s}_lower", f"f{s}_upper", (0, -14, 0), (-10, 0, 0), [*RC("f_lower", (7, 14, 8), (-3.5, -13, -4), "shin")])
        m.add(f"f{s}_foot", f"f{s}_lower", (0, -12.6, 0), (4, 0, 0), [
            C("f_foot", (8, 5, 8), (-4, -5, -4), "foot"), C("thumb", (2, 2, 3), (-5 if sx > 0 else 3, -4.5, 2), "claw")])
        m.add(f"b{s}_upper", None, (sx * 9.5, hip_y - 2.12, -2), (-8, 0, 0), [
            *RC("b_upper", (10, 24, 15), (-5, -19, -7.5), "thigh", 3)])
        m.add(f"b{s}_lower", f"b{s}_upper", (0, -18, 0), (13, 0, 0), [*RC("b_lower", (8, 16, 10), (-4, -15, -5), "shin")])
        m.add(f"b{s}_foot", f"b{s}_lower", (0, -14.6, 0), (-5, 0, 0), [
            C("b_foot", (10, 5, 12), (-5, -5, -5), "foot"),
            *[C("toe_claw", (2, 2, 2), (x, -5, 7), "claw") for x in (-4.5, -1, 2.5)]])
    return m


PALETTES = {
    "forest": dict(base=(106, 94, 78), dark=(68, 62, 56), stripe=(46, 44, 42), belly=(196, 184, 156),
                   accent=(148, 130, 100), low=0.36, pattern="blotch"),
    "desert": dict(base=(192, 152, 102), dark=(146, 106, 70), stripe=(110, 76, 50), belly=(238, 220, 180),
                   accent=(220, 188, 136), low=0.46, pattern="blotch"),
    "arctic": dict(base=(126, 136, 144), dark=(80, 90, 104), stripe=(56, 64, 80), belly=(224, 228, 230),
                   accent=(168, 178, 186), low=0.42, pattern="blotch"),
}
SEX = {
    ("forest", True): dict(display=(72, 138, 120), display2=(64, 152, 130), eye=(232, 170, 52), stripe_k=0.85),
    ("forest", False): dict(grey=(114, 106, 92), display=(116, 106, 88), display2=(118, 108, 90), eye=(146, 108, 58), stripe_k=0.4),
    ("desert", True): dict(display=(192, 78, 40), display2=(204, 82, 40), eye=(246, 196, 68), stripe_k=0.8),
    ("desert", False): dict(grey=(176, 148, 112), display=(166, 132, 94), display2=(168, 134, 96), eye=(154, 114, 60), stripe_k=0.4),
    ("arctic", True): dict(display=(94, 88, 168), display2=(98, 90, 180), eye=(232, 186, 82), stripe_k=0.8),
    ("arctic", False): dict(grey=(140, 144, 146), display=(128, 134, 140), display2=(130, 136, 142), eye=(144, 128, 86), stripe_k=0.4),
}


class DiploPainter(BR.BrachioPainter):
    def __init__(self, m, variant, male):
        BR.PALETTES, BR.SEX, BR.NECK_D = PALETTES, SEX, {}
        super().__init__(m, variant, male)

    def texel(self, part, c, face, i, j, rw, rh):
        if c.key.startswith("pm_") and not self.male:
            return None
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py = int(nz * c.d), int(ny * c.h)
        side, grain = face in ("east", "west"), 0.93 + 0.12 * h(i, j, len(c.key))
        if c.role == "spine":
            t = 0.95 if c.key == "pm_spine" else 0.25 + 0.6 * ny
            return lit(mix(self.dark, self.display2, t if self.male else t * 0.5), grain)
        if c.role == "peg":
            return (232, 224, 200) if i % 2 == 0 else (70, 44, 40)
        if c.key == "diskull" and side:
            if pz == 4 and py in (5, 6):
                return self.eye
            if pz == 5 and py in (5, 6):
                return (16, 10, 8)
            if 3 <= pz <= 5 and py == 7 or pz in (4, 5) and py == 4:
                return lit(self.stripe, 0.9)
        if c.role == "jaw" and face not in ("top", "bottom") and py == c.h - 1:    # one thin lip line, on the snout only
            wx, wy, wz = self.world_point(part, c, nx, ny, nz)
            return self.skin("jaw", face, nx, 0.5, nz, wx, wy, wz, i, j, c.key, 99)
        if c.key == "tail6" or c.key == "tail5":
            z = int(nz * c.d)
            if self.male and z % 6 < 2:
                return lit(self.display, grain)                   # banded whip
        return super().texel(part, c, face, i, j, rw, rh)


if __name__ == "__main__":
    far_kit.run("diplodocus", build, DiploPainter, PALETTES, "s49", 40.0, sys.argv, fit=True, head_zoom=1.6)
