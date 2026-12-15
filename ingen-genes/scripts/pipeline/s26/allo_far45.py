#!/usr/bin/env python3
"""InGen Genes 2.0.45 - Allosaurus in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal (~8.5 m): modest, fairly narrow skull; a pair of blade-like lacrimal horns in front of and above the eyes,
joined to low paired ridges along the snout; strong three-fingered arms with big hooked claws; long balancing tail.
Skin: small pebbly scales (1-3 mm) with no large feature scales (Hendrickx et al. 2022), so no bumps here.

Dimorphism is a GUESS (the evidence is disputed): males get taller crests ("pm_*") in a display colour.

  py -3 scripts/pipeline/s26/allo_far45.py [--one] [--norender] [--fixpose]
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


def build(hip_y=28.0):
    m = Model("allosaurus", 3.5, shadow=1.3)
    m.add("body", None, (0, hip_y, 0), (-5, 0, 0), [
        *RC("hips", (11, 14, 12), (-5.5, -7, -7), "torso", 2),
        *RC("belly", (12, 15, 13), (-6, -9, 4), "torso", 2),
        *RC("chest", (11, 14, 9), (-5.5, -8, 16), "torso", 2),
        C("back_ridge", (3, 1, 24), (-1.5, 5.8, -4), "ridge")])
    m.add("neck_1", "body", (0, 1.5, 22), (-44, 0, 0), [*RC("neck1", (8, 11, 11), (-4, -6, -2), "neck", 2)])
    m.add("neck_2", "neck_1", (0, 0, 8), (-2, 0, 0), [*RC("neck2", (7, 9, 9), (-3.5, -5, -1), "neck")])
    # the back block is as deep as skull + jaw: the mouth stops in front of the eye
    m.add("head", "neck_2", (0, 0, 7), (52, 0, 0), [
        C("askull", (8, 10, 8), (-4, -6, -3), "skull"),
        C("snout", (6, 6, 8), (-3, -2, 5), "snout"),
        C("premax", (5, 5, 4), (-2.5, -2.02, 12.9), "snout"),
        *[C("nasal", (1, 1, 6), (x, 3.6, 6), "crest") for x in (-2.8, 1.8)],
        C("teeth_up", (6, 2, 8), (-3, -4, 5.2), "teeth"),
        C("teeth_up_tip", (5, 2, 4), (-2.5, -4, 13), "teeth"),
    ])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"horn_{s}", "head", (sx * 3.2, 3.5, 3.5), (-8, 0, sx * -14), [
            C("horn_a", (2, 2, 4), (-1, -0.4, -2), "crest"), C("horn_b", (1, 1, 3), (-0.5, 1.6, -1.8), "crest"),
            C("pm_horn", (1, 1, 2), (-0.5, 2.6, -1.8), "crest")])
    m.add("jaw", "head", (0, -2.5, 4), (1, 0, 0), [
        C("jaw_main", (5, 3, 8), (-2.5, -3, 0), "jaw"),
        C("jaw_front", (4, 2, 5), (-2, -2, 8), "jaw"),
        C("teeth_low", (4, 1, 10), (-2, 0, 2), "teeth"),
    ])
    m.add("tail_1", "body", (0, 1, -6), (4, 0, 0), [
        *RC("tail1", (10, 11, 18), (-5, -6, -18), "tail", 2), C("tail1_ridge", (3, 1, 18), (-1.5, 4.7, -18), "ridge")])
    m.add("tail_2", "tail_1", (0, 0.5, -17), (2, 0, 0), [*RC("tail2", (7, 8, 19), (-3.5, -4.5, -19), "tail", 2)])
    m.add("tail_3", "tail_2", (0, 0, -18), (1, 0, 0), [*RC("tail3", (5, 6, 19), (-2.5, -3, -19), "tail")])
    m.add("tail_4", "tail_3", (0, 0, -18), (-2, 0, 0), [
        C("tail4", (3, 4, 14), (-1.5, -2, -14), "tail"), C("tail5", (2, 2, 9), (-1, -1, -22), "tail")])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (sx * 5.5, -4, 21), (28, 0, sx * 8), [*RC("arm_up", (4, 9, 4), (-2, -8, -2), "arm")])
        m.add(f"{s}_forearm", f"{s}_arm", (0, -7.2, 0), (-72, 0, 0), [C("arm_low", (3, 7, 3), (-1.5, -7, -1.5), "arm")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -6.5, 0), (26, 0, 0), [
            C("palm", (3, 2, 2), (-1.5, -2, -1), "arm"),
            *[C("finger", (1, 2, 1), (x, -4, -0.5), "arm") for x in (-1.9, -0.5, 0.9)],
            *[C("hclaw", (1, 2, 1), (x, -5.6, -1), "claw") for x in (-1.9, -0.5, 0.9)]])
        m.add(f"{s}_thigh", None, (sx * 5.5, hip_y, 0), (-20, 0, 0), [
            *RC("thigh", (7, 17, 12), (-3.5, -13, -6), "thigh", 2)])
        m.add(f"{s}_shin", f"{s}_thigh", (0, -12, -0.5), (48, 0, 0), [*RC("shin", (5, 14, 6), (-2.5, -13, -3), "shin")])
        m.add(f"{s}_foot", f"{s}_shin", (0, -12.5, 0), (-36, 0, 0), [C("meta", (4, 11, 4), (-2, -10.5, -2), "foot")])
        m.add(f"{s}_toe", f"{s}_foot", (0, -10, 0), (8, 0, 0), [
            C("toe_pad", (6, 2, 9), (-3, -1.5, -1.5), "foot"),
            *[C("claw", (1, 2, 2), (x, -1.5, 7.5), "claw") for x in (-3, -0.5, 2)]])
    return m


PALETTES = {
    "forest": dict(base=(92, 100, 88), dark=(56, 64, 60), stripe=(34, 40, 40), belly=(196, 186, 152),
                   accent=(128, 132, 106), low=0.36, pattern="band"),
    "desert": dict(base=(196, 150, 96), dark=(146, 100, 62), stripe=(98, 62, 42), belly=(238, 218, 176),
                   accent=(220, 180, 124), low=0.46, pattern="band"),
    "arctic": dict(base=(150, 156, 160), dark=(94, 102, 114), stripe=(54, 60, 74), belly=(232, 232, 228),
                   accent=(188, 194, 198), low=0.44, pattern="band"),
}
SEX = {
    ("forest", True): dict(display=(188, 62, 36), display2=(204, 74, 38), eye=(244, 196, 52), stripe_k=0.9),
    ("forest", False): dict(grey=(104, 104, 90), display=(112, 106, 82), display2=(116, 108, 84), eye=(170, 136, 64), stripe_k=0.45),
    ("desert", True): dict(display=(40, 104, 140), display2=(38, 112, 152), eye=(250, 206, 60), stripe_k=0.9),
    ("desert", False): dict(grey=(178, 146, 108), display=(158, 120, 84), display2=(160, 122, 86), eye=(184, 142, 66), stripe_k=0.45),
    ("arctic", True): dict(display=(214, 146, 40), display2=(226, 156, 44), eye=(240, 120, 48), stripe_k=0.85),
    ("arctic", False): dict(grey=(158, 160, 160), display=(138, 142, 146), display2=(140, 144, 148), eye=(158, 140, 94), stripe_k=0.4),
}


class AlloPainter(FarPainter):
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
            return lit(mix(self.display2, self.dark, 0.35 if py == 0 and c.key in ("horn_a", "nasal") else 0.0), grain)
        if c.key.startswith("teeth_up") and face != "bottom":
            if py == 1 or face == "top" or i % 3:                 # upper lip with a few teeth showing
                return lit(mix(self.base, self.dark, 0.5), grain)
            return (236, 230, 208)
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        if c.key == "askull":
            if side:
                if pz == 5 and py in (6, 7):
                    return self.eye
                if pz == 6 and py in (6, 7):
                    return (16, 10, 8)
                if 4 <= pz <= 7 and py in (5, 8) or pz == 7 and py in (6, 7):
                    return lit(self.stripe, 0.85)
            col = self.skin("jaw", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
            if side and 3 <= py <= 4 and 1 <= pz <= 5:
                col = mix(col, self.display, 0.5 if self.male else 0.2)
            return col
        if c.key == "snout" and side and (pz, py) == (c.d - 2, c.h - 3):
            return self.skin("snout", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
        if c.role == "snout" and side and self.male and py == c.h - 1:
            return lit(mix(self.display, self.dark, 0.35), grain)
        if c.role == "snout" and side and py == 0:                # no thick black lip line
            return lit(mix(self.base, self.dark, 0.35), grain)
        if c.role == "jaw" and face != "top":
            return self.skin("jaw", face, nx, ny * 0.7, nz, wx, wy, wz, i, j, c.key, rh)
        return super().texel(part, c, face, i, j, rw, rh)


if __name__ == "__main__":
    far_kit.run("allosaurus", build, AlloPainter, PALETTES, "s45", 28.0, sys.argv, head_zoom=1.5)
