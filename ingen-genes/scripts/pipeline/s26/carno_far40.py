#!/usr/bin/env python3
"""InGen Genes 2.0.40 - Carnotaurus in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal (~8 m, one known skeleton): short, very deep skull with a blunt snout, two thick brow horns pointing up and
out, slim lower jaw, strong neck, almost vestigial arms, long slim legs, wide tail base. Skin (Hendrickx & Bell 2021):
scaly, no feathers, with conical "feature scales" scattered at RANDOM, not in rows.

Dimorphism is a GUESS (only one skeleton exists): males get longer horns ("pm_*" cubes) and head colour.

  py -3 scripts/pipeline/s26/carno_far40.py [--one] [--norender] [--fixpose]
"""
import random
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


def bumps(seed, n, half, y0, y1, z0, z1, top=None):
    """n conical feature scales scattered on each flank (and on the back when top is given)."""
    r, out = random.Random(seed), []
    for sx in (1, -1):
        for _ in range(n):
            y, z = r.uniform(y0, y1), r.uniform(z0, z1)
            if r.random() < 0.5:
                out.append(C("fs_big", (1, 2, 2), (sx * half - 0.5, y, z), "scale"))
            else:
                out.append(C("fs_small", (1, 1, 1), (sx * half - 0.5, y, z), "scale"))
    if top is not None:
        for _ in range(n):
            out.append(C("fs_top", (1, 1, 2), (r.uniform(-half + 2, half - 3), top - 0.3, r.uniform(z0, z1)), "scale"))
    return out


def build(hip_y=28.0):
    m = Model("carnotaurus", 3.7, shadow=1.4)
    m.add("body", None, (0, hip_y, 0), (-4, 0, 0), [
        *RC("hips", (12, 14, 13), (-6, -7, -8), "torso", 2),
        *RC("belly", (13, 15, 13), (-6.5, -9, 4), "torso", 2),
        *RC("chest", (11, 14, 9), (-5.5, -8, 16), "torso", 2),
        C("back_ridge", (4, 1, 24), (-2, 5.7, -5), "ridge"),
        *bumps(4, 5, 6.5, -3, 4, 4, 15, 6), *bumps(9, 3, 6, -2, 5, -7, 2, 7), *bumps(6, 2, 5.5, -2, 4, 17, 22)])
    m.add("neck_1", "body", (0, 2, 22), (-38, 0, 0), [
        *RC("neck1", (9, 12, 10), (-4.5, -6.5, -2), "neck", 2), *bumps(3, 2, 4.5, -2, 3, 1, 6)])
    m.add("neck_2", "neck_1", (0, 0, 7), (-6, 0, 0), [
        *RC("neck2", (8, 11, 8), (-4, -6, -1), "neck", 2)])
    # short, deep head; the back block is as deep as skull + jaw, so the mouth stops in front of the eye
    m.add("head", "neck_2", (0, 0, 6.5), (50, 0, 0), [
        C("cskull", (9, 12, 9), (-4.5, -7, -3), "skull"),
        C("skull_cap", (6, 1, 6), (-3, 5, -2), "skull"),
        C("snout", (8, 7, 6), (-4, -3, 6), "snout"),
        C("premax", (7, 6, 3), (-3.5, -3, 12), "snout"),
        C("nasal", (4, 1, 6), (-2, 3.7, 5.5), "brow"),
        C("teeth_up", (8, 2, 6), (-4, -5, 6.2), "teeth"),
        C("teeth_up_tip", (7, 2, 3), (-3.5, -5, 12), "teeth"),
    ])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"horn_{s}", "head", (sx * 3.2, 4, 3.5), (-6, 0, sx * 42), [
            C("horn_a", (4, 4, 4), (-2, -1, -2), "chorn"), C("horn_b", (3, 2, 3), (-1.5, 3, -1.5), "chorn"),
            C("pm_horn", (2, 3, 2), (-1, 5, -1), "chorn"), C("pf_horn", (1, 1, 1), (-0.5, 5, -0.5), "chorn")])
    m.add("jaw", "head", (0, -3, 5), (1, 0, 0), [
        C("jaw_main", (7, 3, 7), (-3.5, -3, 0), "jaw"),
        C("jaw_front", (6, 2, 3), (-3, -2, 7), "jaw"),
        C("teeth_low", (5, 1, 8), (-2.5, 0, 1), "teeth"),
    ])
    m.add("tail_1", "body", (0, 1, -7), (3, 0, 0), [
        *RC("tail1", (12, 12, 18), (-6, -6.5, -18), "tail", 2), C("tail1_ridge", (4, 1, 18), (-2, 5.2, -18), "ridge"),
        *bumps(11, 4, 6, -2, 4, -16, -2, 5.5)])
    m.add("tail_2", "tail_1", (0, 0.5, -17), (2, 0, 0), [
        *RC("tail2", (9, 9, 18), (-4.5, -5, -18), "tail", 2), *bumps(12, 3, 4.5, -2, 2, -16, -2, 4)])
    m.add("tail_3", "tail_2", (0, 0, -17), (1, 0, 0), [
        *RC("tail3", (6, 7, 17), (-3, -3.5, -17), "tail"), *bumps(13, 2, 3, -1, 2, -14, -2)])
    m.add("tail_4", "tail_3", (0, 0, -16), (-2, 0, 0), [C("tail4", (4, 4, 15), (-2, -2, -15), "tail")])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (sx * 5.5, -4, 20), (30, 0, sx * 12), [C("arm_up", (3, 5, 3), (-1.5, -4.5, -1.5), "arm")])
        m.add(f"{s}_forearm", f"{s}_arm", (0, -4.2, 0), (-30, 0, 0), [C("arm_low", (2, 2, 2), (-1, -2, -1), "arm")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -1.8, 0), (0, 0, 0), [
            C("finger", (1, 1, 1), (x, -1, z), "claw") for x in (-1, 0) for z in (-1, 0)])
        m.add(f"{s}_thigh", None, (sx * 6, hip_y, 0), (-18, 0, 0), [
            *RC("thigh", (7, 17, 12), (-3.5, -13, -6), "thigh", 2)])
        m.add(f"{s}_shin", f"{s}_thigh", (0, -12, -0.5), (46, 0, 0), [*RC("shin", (5, 15, 6), (-2.5, -14, -3), "shin")])
        m.add(f"{s}_foot", f"{s}_shin", (0, -13.5, 0), (-36, 0, 0), [C("meta", (4, 11, 4), (-2, -10.5, -2), "foot")])
        m.add(f"{s}_toe", f"{s}_foot", (0, -10, 0), (6, 0, 0), [
            C("toe_pad", (6, 2, 9), (-3, -1.5, -1.5), "foot"),
            *[C("claw", (1, 2, 2), (x, -1.5, 7.5), "claw") for x in (-3, -0.5, 2)]])
    return m


PALETTES = {
    "forest": dict(base=(84, 88, 58), dark=(50, 56, 40), stripe=(34, 38, 28), belly=(190, 176, 132),
                   accent=(126, 124, 74), low=0.36, pattern="blotch"),
    "desert": dict(base=(174, 112, 74), dark=(124, 74, 50), stripe=(88, 50, 36), belly=(232, 204, 160),
                   accent=(206, 148, 100), low=0.48, pattern="band"),
    "arctic": dict(base=(116, 122, 126), dark=(70, 76, 86), stripe=(46, 52, 62), belly=(222, 222, 218),
                   accent=(160, 166, 170), low=0.42, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(display=(166, 48, 34), display2=(178, 52, 34), horn=(44, 38, 34), eye=(240, 186, 44), stripe_k=0.9),
    ("forest", False): dict(grey=(96, 94, 74), display=(104, 98, 68), display2=(106, 98, 70), horn=(96, 86, 68), eye=(168, 130, 58), stripe_k=0.45),
    ("desert", True): dict(display=(44, 38, 40), display2=(52, 42, 42), horn=(226, 200, 150), eye=(246, 196, 50), stripe_k=0.9),
    ("desert", False): dict(grey=(160, 126, 98), display=(148, 106, 78), display2=(150, 108, 80), horn=(168, 138, 104), eye=(180, 136, 60), stripe_k=0.45),
    ("arctic", True): dict(display=(48, 92, 142), display2=(46, 94, 150), horn=(40, 42, 50), eye=(236, 190, 78), stripe_k=0.85),
    ("arctic", False): dict(grey=(136, 138, 138), display=(120, 126, 130), display2=(122, 128, 132), horn=(104, 106, 110), eye=(150, 134, 90), stripe_k=0.4),
}


class CarnoPainter(FarPainter):
    def __init__(self, m, variant, male):
        TF.PALETTES, TF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)
        self.horn = SEX[(variant, male)]["horn"]

    def texel(self, part, c, face, i, j, rw, rh):
        if c.key.startswith("pf_" if self.male else "pm_"):
            return None
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py = int(nz * c.d), int(ny * c.h)
        side, grain = face in ("east", "west"), 0.93 + 0.12 * h(i, j, len(c.key))
        if c.role == "scale":                                     # conical feature scales, paler than the skin
            return lit(mix(self.accent, self.belly, 0.3), grain * (1.05 if face == "top" else 0.92))
        if c.role == "chorn":
            t = (c.y + 1 + ny * c.h) / 9.0
            col = mix(self.display2, self.horn, min(1.0, 0.2 + 1.8 * t))
            return lit(col, grain * (0.84 if (c.y + int(ny * c.h)) % 2 else 1.0))
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        if c.key == "cskull":
            if side:
                if pz == 6 and py in (8, 9):
                    return self.eye
                if pz == 7 and py in (8, 9):
                    return (16, 10, 8)
                if pz in (6, 7, 8) and py == 7 or 5 <= pz <= 8 and py == 10 or pz == 8 and py == 8:
                    return lit(self.stripe, 0.8)
            col = self.skin("jaw", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
            if side and 4 <= py <= 7 and 1 <= pz <= 5:            # cheek patch
                col = mix(col, self.display, 0.75 if self.male else 0.3)
            return col
        if c.key == "snout" and side and (pz, py) == (c.d - 2, c.h - 3):
            return self.skin("snout", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)     # nostril only on the tip
        if c.role == "snout" and side and self.male and py >= c.h - 2:
            return lit(mix(self.display, self.dark, 0.25), grain)
        if c.role == "jaw" and face != "top":
            return self.skin("jaw", face, nx, ny * 0.7, nz, wx, wy, wz, i, j, c.key, rh)
        return super().texel(part, c, face, i, j, rw, rh)


if __name__ == "__main__":
    far_kit.run("carnotaurus", build, CarnoPainter, PALETTES, "s40", 28.0, sys.argv)
