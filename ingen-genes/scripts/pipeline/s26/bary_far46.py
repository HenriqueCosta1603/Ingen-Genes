#!/usr/bin/env python3
"""InGen Genes 2.0.46 - Baryonyx in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal (Early Cretaceous England, ~7.5-9 m, fish eater): long, low crocodile-like snout with a notch behind a wider
tip, small conical teeth, nostrils set far back, a small median crest in front of the eyes; strong arms with a huge thumb
claw ("heavy claw", ~30 cm); rather straight neck; slightly raised back, NO sail.

Dimorphism is a GUESS: males get a taller crest ("pm_*") and throat colour. Colours are invented.

  py -3 scripts/pipeline/s26/bary_far46.py [--one] [--norender] [--fixpose]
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


def build(hip_y=25.0):
    m = Model("baryonyx", 3.0, shadow=1.3)
    m.add("body", None, (0, hip_y, 0), (-3, 0, 0), [
        *RC("hips", (11, 13, 13), (-5.5, -6.5, -8), "torso", 2),
        *RC("belly", (12, 15, 15), (-6, -9, 4), "torso", 2),
        *RC("chest", (11, 14, 9), (-5.5, -8, 18), "torso", 2),
        C("ridge_a", (3, 2, 24), (-1.5, 5.6, -4), "ridge"), C("ridge_b", (2, 1, 12), (-1, 7.6, 2), "ridge")])
    m.add("neck_1", "body", (0, 1.5, 24), (-34, 0, 0), [*RC("neck1", (8, 11, 12), (-4, -6, -2), "neck", 2)])
    m.add("neck_2", "neck_1", (0, 0, 9), (-4, 0, 0), [*RC("neck2", (6, 9, 11), (-3, -5, -1), "neck")])
    m.add("head", "neck_2", (0, 0, 9), (46, 0, 0), [
        C("bskull2", (7, 9, 8), (-3.5, -5.5, -3), "skull"),      # skull + closed cheek, the mouth ends at its front
        C("snout", (6, 5, 6), (-3, -2, 5), "snout"),
        C("snout_mid", (4, 3, 7), (-2, -2, 11), "snout"),        # narrow notch
        C("rosette", (5, 3, 4), (-2.5, -2.4, 17.5), "snout"),    # wider, lower tip
        C("crest", (1, 1, 6), (-0.5, 3, 3.5), "crest"), C("crest_b", (1, 1, 3), (-0.5, 4, 4), "crest"),
        C("pm_crest", (1, 1, 2), (-0.5, 5, 4), "crest"),
        C("teeth_up", (5, 1, 6), (-2.5, -3, 5), "teeth"),
        C("teeth_up_mid", (4, 1, 7), (-2, -3, 11), "teeth"),
        C("teeth_up_tip", (5, 1, 4), (-2.5, -3.5, 17.4), "teeth"),
    ])
    m.add("jaw", "head", (0, -3, 4), (0, 0, 0), [
        C("jaw_main", (4, 2, 7), (-2, -2, 0), "jaw"),
        C("jaw_mid", (3, 2, 7), (-1.5, -2, 7), "jaw"),
        C("jaw_tip", (4, 2, 4), (-2, -2.2, 13), "jaw"),
    ])
    m.add("tail_1", "body", (0, 0.5, -7), (4, 0, 0), [
        *RC("tail1", (9, 11, 18), (-4.5, -6, -18), "tail", 2), C("tail1_ridge", (2, 1, 18), (-1, 4.8, -18), "ridge")])
    m.add("tail_2", "tail_1", (0, 0.5, -17), (2, 0, 0), [*RC("tail2", (7, 9, 18), (-3.5, -5, -18), "tail", 2)])
    m.add("tail_3", "tail_2", (0, 0, -17), (1, 0, 0), [*RC("tail3", (4, 6, 18), (-2, -3, -18), "tail")])
    m.add("tail_4", "tail_3", (0, 0, -17), (-2, 0, 0), [
        C("tail4", (3, 4, 12), (-1.5, -2, -12), "tail"), C("tail5", (2, 2, 8), (-1, -1, -19), "tail")])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (sx * 5.8, -4, 23), (26, 0, sx * 6), [*RC("arm_up", (4, 10, 5), (-2, -9, -2.5), "arm")])
        m.add(f"{s}_forearm", f"{s}_arm", (0, -8, 0), (-66, 0, 0), [C("arm_low", (3, 8, 4), (-1.5, -8, -2), "arm")])
        inner = -sx * 1.4 - 0.5
        m.add(f"{s}_hand", f"{s}_forearm", (0, -7.5, 0), (30, 0, 0), [
            C("palm", (3, 3, 3), (-1.5, -3, -1.5), "arm"),
            *[C("finger", (1, 2, 1), (x + sx * 0.5, -5, -0.5), "arm") for x in (-1, 0.4)],
            *[C("hclaw", (1, 2, 1), (x + sx * 0.5, -6.5, -0.9), "claw") for x in (-1, 0.4)],
            C("thumb_a", (1, 3, 2), (inner, -4.5, 0.8), "claw"), C("thumb_b", (1, 3, 1), (inner, -7, 0.8), "claw")])
        m.add(f"{s}_thigh", None, (sx * 5.5, hip_y, 0), (-20, 0, 0), [
            *RC("thigh", (7, 15, 11), (-3.5, -11.5, -5.5), "thigh", 2)])
        m.add(f"{s}_shin", f"{s}_thigh", (0, -10.5, -0.5), (48, 0, 0), [*RC("shin", (5, 12, 6), (-2.5, -11, -3), "shin")])
        m.add(f"{s}_foot", f"{s}_shin", (0, -10.5, 0), (-36, 0, 0), [C("meta", (4, 9, 4), (-2, -8.5, -2), "foot")])
        m.add(f"{s}_toe", f"{s}_foot", (0, -8, 0), (8, 0, 0), [
            C("toe_pad", (6, 2, 9), (-3, -1.5, -1.5), "foot"),
            *[C("claw", (1, 2, 2), (x, -1.5, 7.5), "claw") for x in (-3, -0.5, 2)]])
    return m


PALETTES = {
    "forest": dict(base=(98, 86, 62), dark=(58, 52, 42), stripe=(36, 34, 32), belly=(206, 194, 152),
                   accent=(134, 120, 80), low=0.42, pattern="blotch"),
    "desert": dict(base=(186, 116, 76), dark=(130, 74, 52), stripe=(90, 50, 40), belly=(240, 214, 170),
                   accent=(212, 150, 98), low=0.50, pattern="saddle"),
    "arctic": dict(base=(92, 108, 126), dark=(54, 66, 84), stripe=(34, 42, 58), belly=(230, 234, 236),
                   accent=(136, 152, 168), low=0.50, pattern="blotch"),
}
SEX = {
    ("forest", True): dict(display=(52, 128, 158), display2=(48, 142, 178), eye=(244, 190, 48), stripe_k=0.9),
    ("forest", False): dict(grey=(106, 98, 78), display=(116, 106, 80), display2=(118, 108, 82), eye=(172, 136, 62), stripe_k=0.45),
    ("desert", True): dict(display=(42, 136, 120), display2=(40, 150, 132), eye=(250, 208, 64), stripe_k=0.9),
    ("desert", False): dict(grey=(168, 130, 100), display=(152, 110, 82), display2=(154, 112, 84), eye=(186, 142, 66), stripe_k=0.45),
    ("arctic", True): dict(display=(190, 70, 70), display2=(206, 74, 72), eye=(242, 196, 80), stripe_k=0.85),
    ("arctic", False): dict(grey=(122, 130, 138), display=(112, 122, 134), display2=(114, 124, 136), eye=(160, 146, 100), stripe_k=0.4),
}


class BaryPainter(FarPainter):
    def __init__(self, m, variant, male):
        TF.PALETTES, TF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)

    def texel(self, part, c, face, i, j, rw, rh):
        if c.key.startswith("pf_" if self.male else "pm_"):
            return None
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py = int(nz * c.d), int(ny * c.h)
        side, grain = face in ("east", "west"), 0.93 + 0.12 * h(i, j, len(c.key))
        if c.role == "crest":
            return lit(self.display2, grain)
        if c.key.startswith("teeth_up"):                          # small conical teeth under a thin lip
            if face not in ("top", "bottom") and i % 3 == (0 if side else 1):
                return (234, 228, 206)
            return lit(mix(self.base, self.dark, 0.6), grain)
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        if c.key == "bskull2":
            if side:
                if pz == 5 and py in (6, 7):
                    return self.eye
                if pz == 6 and py in (6, 7):
                    return (16, 10, 8)
                if 4 <= pz <= 7 and py in (5, 8) or pz == 7 and py in (6, 7):
                    return lit(self.stripe, 0.85)
            col = self.skin("jaw", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
            if side and 2 <= py <= 4 and pz <= 4:
                col = mix(col, self.display, 0.6 if self.male else 0.2)
            return col
        if c.role == "snout" and side:
            if c.key == "snout" and (pz, py) == (3, 3):
                return (20, 14, 12)                               # nostril far back
            if py == 0 or pz >= c.d - 3:
                return lit(mix(self.base, self.dark, 0.3), grain)
        if c.role == "jaw" and face != "top":
            return self.skin("jaw", face, nx, ny * 0.7, nz, wx, wy, wz, i, j, c.key, rh)
        col = super().texel(part, c, face, i, j, rw, rh)
        if col is not None and self.male and c.role == "neck" and ny < 0.3:
            col = mix(col, self.display, 0.5)                     # throat flush
        return col


if __name__ == "__main__":
    far_kit.run("baryonyx", build, BaryPainter, PALETTES, "s46", 25.0, sys.argv, head_zoom=1.6)
