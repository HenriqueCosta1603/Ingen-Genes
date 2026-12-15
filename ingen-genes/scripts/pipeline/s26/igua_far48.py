#!/usr/bin/env python3
"""InGen Genes 2.0.48 - Iguanodon in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal (I. bernissartensis, 9-11 m, ~4.5 t): heavy ornithopod, long robust arms (up to 75% of the leg), hands with
three weight-bearing middle fingers ending in hooves, a grasping little finger and the famous conical thumb spike; large
narrow skull with a toothless beak and cheeks; stiff deep tail. Walked on four legs, could rise on two.

Dimorphism is a GUESS: males get a longer spike ("pm_*"), coloured face and throat, and stronger bands.

  py -3 scripts/pipeline/s26/igua_far48.py [--one] [--norender] [--fixpose]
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
    m = Model("iguanodon", 3.6, shadow=1.6)
    m.add("body", None, (0, hip_y, 0), (3, 0, 0), [
        *RC("hips", (15, 18, 15), (-7.5, -9, -9), "torso", 3),
        *RC("belly", (18, 21, 17), (-9, -13, 5), "torso", 3),
        *RC("chest", (15, 18, 11), (-7.5, -11, 20), "torso", 3),
        C("back_ridge", (3, 2, 30), (-1.5, 7.3, -7), "ridge")])
    m.add("neck_1", "body", (0, -0.5, 28), (-38, 0, 0), [*RC("neck1", (10, 13, 13), (-5, -7, -2), "neck", 2)])
    m.add("neck_2", "neck_1", (0, 0, 9), (-4, 0, 0), [*RC("neck2", (7, 11, 11), (-3.5, -6, -1), "neck", 2)])
    # long horse-like head; the back block is as deep as skull + jaw: the mouth slit stops in front of the eye
    m.add("head", "neck_2", (0, 0, 9), (50, 0, 0), [
        C("iskull", (8, 12, 9), (-4, -8, -3), "skull"),
        C("snout", (7, 8, 7), (-3.5, -4, 6), "snout"),
        C("nasal", (5, 1, 8), (-2.5, 3.8, 3), "skull"),
        C("beak", (7, 6, 4), (-3.5, -4, 13), "beak")])
    m.add("jaw", "head", (0, -4, 6), (0, 0, 0), [
        C("jaw_main", (6, 4, 7), (-3, -3.8, 0), "jaw"), C("jaw_beak", (6, 3, 3), (-3, -2.8, 7), "beak")])
    m.add("tail_1", "body", (0, 1, -8), (0, 0, 0), [
        *RC("tail1", (11, 14, 17), (-5.5, -8, -17), "tail", 2), C("tail1_ridge", (3, 2, 16), (-1.5, 5.3, -16), "ridge")])
    m.add("tail_2", "tail_1", (0, 0, -16), (-2, 0, 0), [*RC("tail2", (8, 11, 18), (-4, -6, -18), "tail", 2)])
    m.add("tail_3", "tail_2", (0, 0, -17), (-1, 0, 0), [*RC("tail3", (5, 8, 18), (-2.5, -4.5, -18), "tail")])
    m.add("tail_4", "tail_3", (0, 0, -17), (1, 0, 0), [C("tail4", (3, 5, 15), (-1.5, -3, -15), "tail")])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"f{s}_upper", None, (sx * 7.5, hip_y - 7, 25), (14, 0, 0), [
            *RC("f_upper", (6, 14, 8), (-3, -11, -4), "thigh", 2)])
        m.add(f"f{s}_lower", f"f{s}_upper", (0, -10, 0), (-20, 0, 0), [
            C("f_lower", (5, 11, 5), (-2.5, -10.5, -2.5), "shin")])
        m.add(f"f{s}_foot", f"f{s}_lower", (0, -10.2, 0), (6, 0, 0), [
            C("f_hand", (5, 6, 5), (-2.5, -6, -2.5), "foot"),
            *[C("f_hoof", (1, 2, 1), (x, -6, 2.1), "nail") for x in (-2.2, -0.5, 1.2)],
            C("pinky", (1, 3, 1), (sx * 2.8 - 0.5, -3.5, -0.5), "foot")])
        # thumb spike on the inner front corner of the hand, pointing forward and up
        m.add(f"f{s}_thumb", f"f{s}_foot", (-sx * 2.2, -2.5, 2), (48, 0, sx * 14), [
            C("spike_base", (2, 2, 2), (-1, -0.5, -1), "spike"), C("spike", (1, 3, 1), (-0.5, 1.5, -0.5), "spike"),
            C("pm_spike", (1, 1, 1), (-0.5, 4.5, -0.5), "spike")])
        m.add(f"b{s}_upper", None, (sx * 7, hip_y - 1.36, -1), (-16, 0, 0), [
            *RC("b_upper", (9, 18, 14), (-4.5, -14, -7), "thigh", 2)])
        m.add(f"b{s}_lower", f"b{s}_upper", (0, -13, 0), (34, 0, 0), [
            *RC("b_lower", (6, 12, 7), (-3, -11, -3.5), "shin")])
        m.add(f"b{s}_foot", f"b{s}_lower", (0, -10.5, 0), (-18, 0, 0), [
            C("b_meta", (5, 8, 5), (-2.5, -8, -2.5), "foot"), C("b_foot", (8, 3, 8), (-4, -9, -2.5), "foot"),
            *[C("nail", (2, 2, 2), (x, -9, 5), "nail") for x in (-4, -1, 2)]])
    return m


PALETTES = {
    "forest": dict(base=(82, 102, 66), dark=(48, 64, 44), stripe=(32, 44, 34), belly=(198, 190, 142),
                   accent=(116, 130, 80), low=0.40, pattern="band"),
    "desert": dict(base=(182, 134, 88), dark=(130, 88, 58), stripe=(92, 60, 42), belly=(238, 216, 172),
                   accent=(210, 166, 112), low=0.48, pattern="band"),
    "arctic": dict(base=(132, 130, 126), dark=(84, 84, 88), stripe=(54, 56, 64), belly=(230, 228, 222),
                   accent=(172, 170, 166), low=0.44, pattern="blotch"),
}
SEX = {
    ("forest", True): dict(display=(206, 148, 44), display2=(212, 152, 46), eye=(230, 120, 44), stripe_k=0.9),
    ("forest", False): dict(grey=(98, 102, 78), display=(112, 114, 80), display2=(114, 116, 82), eye=(150, 112, 58), stripe_k=0.45),
    ("desert", True): dict(display=(164, 54, 40), display2=(172, 58, 42), eye=(244, 196, 70), stripe_k=0.9),
    ("desert", False): dict(grey=(166, 136, 102), display=(158, 120, 84), display2=(160, 122, 86), eye=(158, 118, 62), stripe_k=0.45),
    ("arctic", True): dict(display=(52, 122, 148), display2=(54, 128, 156), eye=(238, 182, 76), stripe_k=0.85),
    ("arctic", False): dict(grey=(142, 140, 136), display=(128, 128, 128), display2=(130, 130, 130), eye=(148, 130, 86), stripe_k=0.4),
}
NAIL, BEAK = (96, 84, 66), (94, 82, 62)


class IguaPainter(FarPainter):
    def __init__(self, m, variant, male):
        TF.PALETTES, TF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)

    def texel(self, part, c, face, i, j, rw, rh):
        if c.key.startswith("pf_" if self.male else "pm_"):
            return None
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py = int(nz * c.d), int(ny * c.h)
        side, grain = face in ("east", "west"), 0.93 + 0.12 * h(i, j, len(c.key))
        if c.role == "nail":
            return lit(NAIL, 0.85 + 0.25 * ny)
        if c.role == "spike":                                    # horn: dark base, pale tip
            t = {"spike_base": 0.0, "spike": 0.45, "pm_spike": 0.9}[c.key] + 0.3 * ny
            return lit(mix((110, 92, 68), (236, 224, 196), min(1, t)), grain)
        if c.role == "beak":
            if c.key == "jaw_beak" and face == "top" or c.key == "beak" and face == "bottom":
                return lit(MOUTH, 0.8)
            if c.key == "beak" and side and (pz, py) == (1, 4):
                return lit(BEAK, 0.4)                            # nostril
            if c.key == "beak" and py == 0 and face != "top":
                return lit(BEAK, 0.6)
            return lit(mix(BEAK, self.base, 0.25), (0.85 + 0.25 * ny) * grain)
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        if c.key == "iskull":
            if side:
                if pz == 5 and py in (8, 9):
                    return self.eye
                if pz == 6 and py in (8, 9):
                    return (16, 10, 8)
                if 4 <= pz <= 7 and py == 10 or pz in (5, 6) and py == 7:
                    return lit(self.stripe, 0.9)
            col = self.skin("jaw", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
            if side and 3 <= py <= 6 and 1 <= pz <= 5:
                col = mix(col, self.display, 0.6 if self.male else 0.2)
            return col
        if c.key == "jaw_main" and side and py == c.h - 1:
            return self.skin("jaw", face, nx, 0.5, nz, wx, wy, wz, i, j, c.key, 99)
        if c.key == "snout" and side:
            if (pz, py) == (c.d - 2, c.h - 3):
                return self.skin("snout", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
            if self.male and py >= c.h - 2:
                return lit(mix(self.base, self.display, 0.6), grain)
        col = super().texel(part, c, face, i, j, rw, rh)
        if col is not None and self.male and c.role == "neck" and ny < 0.3:
            col = mix(col, self.display, 0.45)                    # throat
        return col


if __name__ == "__main__":
    far_kit.run("iguanodon", build, IguaPainter, PALETTES, "s48", 32.0, sys.argv, fit=True, head_zoom=1.5)
