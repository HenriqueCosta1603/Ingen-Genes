#!/usr/bin/env python3
"""InGen Genes 2.0.41 - Parasaurolophus in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal (~9 m): heavy hadrosaur walking on all fours, robust hind legs, shorter fore legs, deep stiff tail, duck-like
beak with cheeks, hollow tube crest sweeping back from the snout. Skin impressions: uniform small scales, nothing larger.

Dimorphism is a GUESS: the old idea "short crest = female" came from P. cyrtocristatus, which a 2021 study (PeerJ 10669)
treats as its own species. In game: male = long crest with bands ("pm_*"), female = short rounded crest ("pf_*").

  py -3 scripts/pipeline/s26/para_far41.py [--one] [--norender] [--fixpose]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from model_dsl import Model, C          # noqa: E402
import paint as P                        # noqa: E402
import trex_far26 as TF                  # noqa: E402
from trex_far26 import FarPainter, h, lit, mix, MOUTH   # noqa: E402
from raptor_far29 import RC              # noqa: E402
import far_kit                           # noqa: E402


def build(hip_y=32.0):
    m = Model("parasaurolophus", 3.9, shadow=1.5)
    m.add("body", None, (0, hip_y, 0), (5, 0, 0), [
        *RC("hips", (14, 18, 15), (-7, -9, -9), "torso", 3),
        *RC("belly", (16, 20, 16), (-8, -12, 5), "torso", 3),
        *RC("chest", (13, 16, 10), (-6.5, -10, 19), "torso", 3),
        C("back_ridge", (4, 2, 27), (-2, 7.2, -7), "ridge"),
    ])
    m.add("neck_1", "body", (0, -1, 26), (-42, 0, 0), [
        *RC("neck1", (9, 11, 12), (-4.5, -6, -2), "neck", 2)])
    m.add("neck_2", "neck_1", (0, 0, 9), (-10, 0, 0), [
        *RC("neck2", (7, 9, 11), (-3.5, -5, -1), "neck")])
    # skull as deep as skull + jaw behind z=5: the mouth slit stops there (closed cheek)
    m.add("head", "neck_2", (0, 0, 9), (56, 0, 0), [
        C("pskull", (8, 10, 8), (-4, -6, -2.5), "skull"),
        C("skull_cap", (6, 1, 6), (-3, 4, -2), "skull"),
        C("snout", (6, 6, 7), (-3, -2, 5.5), "snout"),
        C("nasal", (4, 2, 7), (-2, 3.5, 3.5), "skull"),
        C("beak", (7, 4, 4), (-3.5, -2.5, 12), "beak"),
    ])
    m.add("jaw", "head", (0, -2, 5), (0, 0, 0), [
        C("jaw_main", (6, 3, 7), (-3, -3, 0), "jaw"),
        C("jaw_beak", (6, 2, 3), (-3, -2.2, 7), "beak"),
    ])
    # hollow tube: leaves the snout, passes over the skull and curves down behind it
    m.add("crest", "head", (0, 4.5, 7), (15, 0, 0), [C("crest_a", (4, 5, 11), (-2, -2, -9), "crest")])
    m.add("crest_2", "crest", (0, 0.3, -8), (-10, 0, 0), [
        C("pm_crest_b", (4, 4, 9), (-2, -2, -9), "crest"), C("pf_crest_b", (4, 4, 3), (-2, -2.5, -3), "crest")])
    m.add("crest_3", "crest_2", (0, 0, -8), (-16, 0, 0), [
        C("pm_crest_c", (3, 4, 8), (-1.5, -2, -8), "crest"), C("pm_crest_d", (2, 3, 2), (-1, -1.5, -10), "crest")])
    m.add("tail_1", "body", (0, 1, -8), (-3, 0, 0), [
        *RC("tail1", (10, 14, 16), (-5, -8, -16), "tail", 2), C("tail1_ridge", (3, 2, 15), (-1.5, 5.5, -15), "ridge")])
    m.add("tail_2", "tail_1", (0, 0, -15), (-2, 0, 0), [*RC("tail2", (7, 11, 17), (-3.5, -6, -17), "tail", 2)])
    m.add("tail_3", "tail_2", (0, 0, -16), (-1, 0, 0), [*RC("tail3", (5, 8, 17), (-2.5, -4.5, -17), "tail")])
    m.add("tail_4", "tail_3", (0, 0, -16), (1, 0, 0), [C("tail4", (3, 5, 15), (-1.5, -3, -15), "tail")])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"f{s}_upper", None, (sx * 6, hip_y - 8, 23), (14, 0, 0), [
            *RC("f_upper", (5, 13, 7), (-2.5, -10, -3.5), "thigh")])
        m.add(f"f{s}_lower", f"f{s}_upper", (0, -9, 0), (-20, 0, 0), [
            C("f_lower", (4, 11, 4), (-2, -10.5, -2), "shin")])
        m.add(f"f{s}_foot", f"f{s}_lower", (0, -10.9, 0), (6, 0, 0), [
            C("f_hand", (4, 5, 4), (-2, -5, -2), "foot"),
            C("f_hoof", (4, 2, 2), (-2, -5, 1.5), "nail")])
        m.add(f"b{s}_upper", None, (sx * 6.5, hip_y - 1, -1), (-16, 0, 0), [
            *RC("b_upper", (8, 18, 13), (-4, -14, -6.5), "thigh", 2)])
        m.add(f"b{s}_lower", f"b{s}_upper", (0, -13, 0), (34, 0, 0), [
            *RC("b_lower", (5, 12, 7), (-2.5, -11, -3.5), "shin")])
        m.add(f"b{s}_foot", f"b{s}_lower", (0, -10.5, 0), (-18, 0, 0), [
            C("b_meta", (4, 8, 5), (-2, -8, -2.5), "foot"),
            C("b_foot", (7, 3, 8), (-3.5, -9, -2.5), "foot"),
            *[C("nail", (2, 2, 2), (x, -9, 5), "nail") for x in (-3.5, -1, 1.5)]])
    return m


PALETTES = {
    "forest": dict(base=(112, 104, 62), dark=(70, 72, 44), stripe=(48, 52, 34), belly=(200, 184, 136),
                   accent=(146, 134, 80), low=0.38, pattern="blotch"),
    "desert": dict(base=(194, 146, 92), dark=(146, 98, 60), stripe=(112, 70, 44), belly=(238, 218, 174),
                   accent=(218, 176, 120), low=0.48, pattern="band"),
    "arctic": dict(base=(126, 130, 132), dark=(78, 84, 94), stripe=(54, 60, 70), belly=(226, 226, 222),
                   accent=(170, 174, 176), low=0.42, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(display=(190, 96, 40), display2=(206, 84, 34), rim=(236, 188, 84), eye=(232, 166, 50), stripe_k=0.9),
    ("forest", False): dict(grey=(118, 110, 82), display=(118, 108, 74), display2=(116, 106, 72), rim=(136, 126, 90), eye=(150, 112, 58), stripe_k=0.45),
    ("desert", True): dict(display=(52, 116, 124), display2=(40, 108, 120), rim=(236, 206, 142), eye=(236, 176, 60), stripe_k=0.85),
    ("desert", False): dict(grey=(170, 144, 112), display=(162, 122, 84), display2=(160, 120, 82), rim=(186, 150, 110), eye=(158, 118, 62), stripe_k=0.45),
    ("arctic", True): dict(display=(160, 48, 62), display2=(168, 44, 60), rim=(232, 226, 220), eye=(230, 186, 84), stripe_k=0.8),
    ("arctic", False): dict(grey=(142, 142, 140), display=(124, 128, 132), display2=(120, 124, 130), rim=(152, 156, 158), eye=(148, 130, 86), stripe_k=0.4),
}
NAIL, BEAK = (96, 84, 66), (92, 80, 60)


class ParaPainter(FarPainter):
    def __init__(self, m, variant, male):
        TF.PALETTES, TF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)
        self.rim = SEX[(variant, male)]["rim"]

    def texel(self, part, c, face, i, j, rw, rh):
        if c.key.startswith("pf_" if self.male else "pm_"):
            return None
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py = int(nz * c.d), int(ny * c.h)
        side, grain = face in ("east", "west"), 0.93 + 0.12 * h(i, j, len(c.key))
        if c.role == "nail":
            return lit(NAIL, 0.85 + 0.25 * ny)
        if c.role == "beak":
            if c.key == "jaw_beak" and face == "top" or c.key == "beak" and face == "bottom":
                return lit(MOUTH, 0.8)
            if c.key == "beak" and side and (pz, py) == (1, 3):
                return lit(BEAK, 0.4)                            # nostril
            if c.key == "beak" and py == 0 and face != "top":
                return lit(BEAK, 0.55)                           # gap between the beak halves
            return lit(mix(BEAK, self.base, 0.25), (0.85 + 0.25 * ny) * grain)
        if c.role == "crest":
            start = {"crest": 0, "crest_2": 8, "crest_3": 16}[part]
            back = start - (c.z + nz * c.d)                      # distance along the tube
            col = mix(self.base, self.display2, min(1.0, 0.45 + back / 10))
            if int(back + 40) % 5 == 0:
                col = mix(col, self.rim, 0.8 if self.male else 0.45)      # rings
            if face == "top":
                col = mix(col, self.dark, 0.35)
            elif face == "bottom":
                col = lit(col, 0.8)
            return lit(col, grain)
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        if c.key == "pskull":
            if side:
                if pz == 4 and py in (6, 7):
                    return self.eye
                if pz == 5 and py in (6, 7):
                    return (16, 10, 8)
                if 3 <= pz <= 6 and py == 8 or pz in (4, 5) and py == 5:
                    return lit(self.stripe, 0.9)
            col = self.skin("jaw", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
            if side and 2 <= py <= 4 and 1 <= pz <= 5:
                col = mix(col, self.display, 0.55 if self.male else 0.2)
            return col
        if c.key == "jaw_main" and side and py == c.h - 1:       # one thin lip line, drawn on the snout
            return self.skin("jaw", face, nx, 0.5, nz, wx, wy, wz, i, j, c.key, 99)
        if c.key == "snout" and side and (pz, py) == (c.d - 2, c.h - 3):
            return self.skin("snout", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)     # nostril is on the beak
        return super().texel(part, c, face, i, j, rw, rh)


if __name__ == "__main__":
    far_kit.run("parasaurolophus", build, ParaPainter, PALETTES, "s41", 32.0, sys.argv, fit=True)
