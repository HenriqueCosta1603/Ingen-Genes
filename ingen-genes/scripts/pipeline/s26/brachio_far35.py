#!/usr/bin/env python3
"""InGen Genes 2.0.35 - Brachiosaurus in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal: ~20 m high browser; forelimbs LONGER than the hind limbs, so the back slopes down to a fairly short tail;
long raised neck; small head with a tall nasal arch, fleshy nostrils near the front of the snout (Witmer 2001);
columnar hands with a single thumb claw, hind feet with three claws.

  py -3 scripts/pipeline/s26/brachio_far35.py [--one] [--norender] [--fixpose]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from model_dsl import Model, C          # noqa: E402
import paint as P                        # noqa: E402
import trex_far26 as TF                  # noqa: E402
from trex_far26 import FarPainter, h, lit, mix   # noqa: E402
from raptor_far29 import RC              # noqa: E402
import far_kit                           # noqa: E402


def build(hip_y=46.0):
    m = Model("brachiosaurus", 12.5, shadow=2.6)
    m.add("body", None, (0, hip_y, 0), (-9, 0, 0), [
        *RC("hips", (28, 30, 24), (-14, -17, -18), "torso", 4),
        *RC("belly", (32, 36, 32), (-16, -21, 2), "torso", 5),
        *RC("chest", (28, 35, 20), (-14, -18, 31), "torso", 4),
        C("back_ridge", (10, 2, 56), (-5, 14, -12), "ridge"),
    ])
    neck = [("neck_1", "body", (0, 2, 46), -36, (18, 24, 23), 3), ("neck_2", "neck_1", (0, 1, 19), -8, (15, 19, 22), 3),
            ("neck_3", "neck_2", (0, 0, 19), 0, (13, 15, 22), 2), ("neck_4", "neck_3", (0, 0, 19), 4, (11, 13, 22), 2),
            ("neck_5", "neck_4", (0, 0, 19), 10, (8, 10, 18), 1)]
    for name, parent, piv, rx, (w, hh, d), b in neck:
        m.add(name, parent, piv, (rx, 0, 0), RC(name.replace("_", ""), (w, hh, d), (-w / 2, -hh / 2, -3), "neck", b))
    m.add("head", "neck_5", (0, 1, 14), (46, 0, 0), [
        C("bskull", (10, 10, 10), (-5, -5, -3), "skull"),
        C("masseter", (10, 3, 7), (-5, -8, -3), "jaw"),       # 2.0.37: closed cheek, the mouth ends here
        C("arch", (6, 2, 8), (-3, 5, -1), "horn"),                # nasal arch: a low dome in three steps
        C("arch_top", (4, 2, 5), (-2, 7, 0), "horn"),
        C("arch_front", (4, 4, 4), (-2, 2, 7), "horn"),
        C("snout", (9, 7, 7), (-4.5, -5, 7), "snout"),
        C("muzzle", (10, 5, 5), (-5, -5, 14), "snout"),            # broad square muzzle
    ])
    m.add("jaw", "head", (0, -5, -1), (0, 0, 0), [
        C("jaw_main", (8, 3, 13), (-4, -3, 0), "jaw"),
        C("jaw_front", (9, 3, 6), (-4.5, -3, 13), "jaw"),
    ])
    tail = [("tail_1", "body", (0, 1, -16), -8, (20, 22, 22), 3), ("tail_2", "tail_1", (0, 1, -20), 2, (16, 17, 22), 3),
            ("tail_3", "tail_2", (0, 1, -20), 6, (12, 12, 22), 2), ("tail_4", "tail_3", (0, 0, -20), 6, (8, 8, 22), 1),
            ("tail_5", "tail_4", (0, 0, -20), 4, (5, 5, 20), 0)]
    for name, parent, piv, rx, (w, hh, d), b in tail:
        key = name.replace("_", "")
        cubes = RC(key, (w, hh, d), (-w / 2, -hh / 2, -d + 2), "tail", b) if b else \
            [C(key, (w, hh, d), (-w / 2, -hh / 2, -d + 2), "tail")]
        m.add(name, parent, piv, (rx, 0, 0), cubes)
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"f{side}_upper", None, (sx * 13, hip_y + 5.3, 39), (5, 0, 0), [
            *RC("f_upper", (11, 32, 14), (-5.5, -28, -7), "thigh", 2)])
        m.add(f"f{side}_lower", f"f{side}_upper", (0, -27, 0), (-8, 0, 0), [
            *RC("f_lower", (9, 20, 10), (-4.5, -19, -5), "shin")])
        m.add(f"f{side}_foot", f"f{side}_lower", (0, -18.5, 0), (3, 0, 0), [
            C("f_foot", (10, 6, 10), (-5, -6, -5), "foot"),
            C("thumb", (2, 2, 4), (-6 if sx > 0 else 4, -5, 2), "claw")])
        m.add(f"b{side}_upper", None, (sx * 12, hip_y - 3.3, -4), (-8, 0, 0), [
            *RC("b_upper", (13, 28, 17), (-6.5, -22, -8.5), "thigh", 3)])
        m.add(f"b{side}_lower", f"b{side}_upper", (0, -21, 0), (12, 0, 0), [
            *RC("b_lower", (11, 17, 12), (-5.5, -16, -6), "shin")])
        m.add(f"b{side}_foot", f"b{side}_lower", (0, -16, 0), (-4, 0, 0), [
            C("b_foot", (12, 6, 14), (-6, -6, -6), "foot"),
            *[C("toe_claw", (2, 2, 3), (x, -6, 8), "claw") for x in (-5, -1, 3)]])
    return m


# Colours: unknown for Brachiosaurus. The only sauropod skin with preserved melanosomes (juvenile Diplodocus, 2025) is
# not plain grey but mottled, so every variant is speckled. No sauropod dimorphism is demonstrated; display is put on
# the neck and the nasal arch (the parts visible above the trees), as a secondary role of the neck cannot be excluded.
PALETTES = {
    "forest": dict(base=(98, 104, 82), dark=(62, 70, 58), stripe=(44, 52, 44), belly=(182, 178, 146),
                   accent=(140, 144, 104), low=0.34, pattern="blotch"),
    "desert": dict(base=(172, 138, 100), dark=(130, 98, 72), stripe=(100, 72, 52), belly=(226, 208, 170),
                   accent=(204, 174, 128), low=0.46, pattern="band"),
    "arctic": dict(base=(112, 120, 128), dark=(72, 80, 92), stripe=(52, 60, 72), belly=(214, 216, 214),
                   accent=(156, 164, 170), low=0.40, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(display=(182, 112, 52), display2=(196, 100, 44), eye=(224, 160, 50), stripe_k=0.85),
    ("forest", False): dict(grey=(114, 112, 94), display=(112, 112, 88), display2=(112, 110, 86), eye=(140, 104, 56), stripe_k=0.4),
    ("desert", True): dict(display=(176, 72, 46), display2=(182, 66, 42), eye=(230, 170, 60), stripe_k=0.75),
    ("desert", False): dict(grey=(162, 142, 114), display=(160, 132, 100), display2=(158, 130, 98), eye=(150, 112, 60), stripe_k=0.4),
    ("arctic", True): dict(display=(64, 110, 150), display2=(58, 106, 152), eye=(226, 182, 80), stripe_k=0.8),
    ("arctic", False): dict(grey=(134, 136, 136), display=(124, 128, 132), display2=(122, 126, 130), eye=(140, 124, 84), stripe_k=0.4),
}
NECK_D = {"neck_2": 0.25, "neck_3": 0.6, "neck_4": 0.85, "neck_5": 0.9}


class BrachioPainter(FarPainter):
    def __init__(self, m, variant, male):
        TF.PALETTES, TF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)

    def skin(self, role, face, nx, ny, nz, wx, wy, wz, i, j, key, rh=99):
        k = 0.6                                                  # big animal: larger marks
        return super().skin(role, face, nx, ny, nz, wx * k, wy * k, wz * k, i, j, key, rh)

    def texel(self, part, c, face, i, j, rw, rh):
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py = int(nz * c.d), int(ny * c.h)
        side = face in ("east", "west")
        if c.key == "bskull" and side:
            if pz == 6 and py in (6, 7):
                return self.eye
            if pz == 7 and py in (6, 7):
                return (16, 10, 8)
            if (pz == 8 and py == 6) or (5 <= pz <= 7 and py == 5):
                return lit(self.stripe, 0.8)
            if 5 <= pz <= 8 and py == 8:
                return lit(self.stripe, 0.9)
            if py == 0:
                return lit(self.stripe, 0.85)
        if c.role == "horn" and self.male:                       # arch: skin at the base, colour on top
            t = {"arch": 0.25, "arch_front": 0.1 + 0.6 * ny}.get(c.key, 0.85)
            return lit(mix(self.dark, self.display2, t if face != "top" else t + 0.15), 0.92 + 0.14 * h(i, j, 3))
        if c.role == "snout":
            if c.key == "muzzle" and side and (pz, py) in ((2, 3), (3, 3)):
                return (24, 18, 14)                              # fleshy nostril near the front of the snout
            if py == 0 and face not in ("top", "bottom"):
                return lit(self.stripe, 0.85)
            if face != "bottom":
                wx, wy, wz = self.world_point(part, c, nx, ny, nz)
                return self.skin("snout", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
        col = super().texel(part, c, face, i, j, rw, rh)
        if part in NECK_D and self.male and face != "bottom":
            z = nz * c.d
            bar = int(z) % 11 in (4, 5, 6, 7)                    # display bars, stronger towards the head
            if bar and (face == "top" or ny > 0.3):
                edge = 0.75 if int(z) % 11 in (4, 7) and h(i, j, 5) > 0.5 else 1.0
                col = lit(mix(col, self.display, 0.72 * NECK_D[part] * edge), 1.0)
        if c.role in ("torso", "neck", "thigh", "tail") and face != "bottom" and h(i, j, int(c.w), 77) > 0.94:
            col = lit(mix(col, self.belly, 0.28), 1.0)           # pale mottling
        return col


if __name__ == "__main__":
    far_kit.run("brachiosaurus", build, BrachioPainter, PALETTES, "s35", 46.0, sys.argv)
