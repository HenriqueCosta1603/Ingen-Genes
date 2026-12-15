#!/usr/bin/env python3
"""InGen Genes 2.0.42 - Pachycephalosaurus in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal (~4.5 m, known mostly from skulls; the body is inferred from relatives): biped with a bulky body, short thick
neck, small arms, long hind legs, heavy stiff tail. Skull dome up to 25 cm thick, bony knobs along its rear edge, short
bony spikes on the snout, small pointed beak. 22% of the domes studied have lesions (Peterson et al. 2013): head-butting.

Dimorphism is a GUESS (proposed for the relative Stegoceras, never shown here): males get a taller dome and longer rear knobs
("pm_*"), females do not.

  py -3 scripts/pipeline/s26/pachy_far42.py [--one] [--norender] [--fixpose]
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


def build(hip_y=28.0):
    m = Model("pachycephalosaurus", 2.3, shadow=0.8)
    m.add("body", None, (0, hip_y, 0), (-10, 0, 0), [
        *RC("hips", (13, 13, 12), (-6.5, -6.5, -7), "torso", 2),
        *RC("belly", (14, 15, 11), (-7, -9, 4), "torso", 3),
        *RC("chest", (11, 13, 8), (-5.5, -7, 14), "torso", 2),
        C("back_ridge", (4, 1, 20), (-2, 5.8, -5), "ridge"),
    ])
    m.add("neck_1", "body", (0, 1, 20), (-40, 0, 0), [
        *RC("neck1", (8, 10, 8), (-4, -5.5, -2), "neck", 2)])
    m.add("neck_2", "neck_1", (0, 0, 5), (-6, 0, 0), [
        *RC("neck2", (7, 9, 7), (-3.5, -5, -1), "neck")])
    # skull as deep as skull + jaw behind z=4.5: the mouth slit stops there (closed cheek)
    head = [
        C("hskull", (9, 9, 8), (-4.5, -6, -3), "skull"),
        C("shelf", (9, 2, 3), (-4.5, 2, -4), "dome_rim"),
        C("snout", (6, 5, 5), (-3, -2.5, 5), "snout"),
        C("beak", (4, 4, 3), (-2, -2.5, 10), "beak"),
        C("dome_a", (8, 3, 8), (-4, 3, -3), "dome"),
        C("dome_f", (6, 4, 2), (-3, 1.7, 4.8), "dome"),
        C("dome_b", (7, 2, 7), (-3.5, 5.5, -2.5), "dome"),
        C("pm_dome", (5, 1, 5), (-2.5, 7.5, -1.5), "dome"),
        C("node_s", (1, 2, 1), (-2.5, 2.5, 8), "node"), C("node_s", (1, 2, 1), (1.5, 2.5, 8), "node"),
        C("node_t", (1, 1, 1), (-1.5, 1.5, 10.5), "node"), C("node_t", (1, 1, 1), (0.5, 1.5, 10.5), "node"),
    ]
    for x in (-4.5, -1, 2.5):                                    # rear shelf
        head += [C("node_r", (2, 2, 2), (x, 2.5, -5.5), "node"), C("pm_node_r", (1, 1, 2), (x + 0.5, 3.5, -7), "node")]
    for sx in (1, -1):                                           # sides, below the dome
        for y, z in ((2, -2.5), (1.5, 0)):
            head.append(C("node_r", (2, 2, 2), (4 if sx > 0 else -6, y, z), "node"))
        head.append(C("node_c", (1, 1, 1), (4.5 if sx > 0 else -5.5, -2, -2), "node"))
        head.append(C("node_c", (1, 1, 1), (4.5 if sx > 0 else -5.5, -4, -0.5), "node"))
    m.add("head", "neck_2", (0, 0, 5), (62, 0, 0), head)
    m.add("jaw", "head", (0, -2.5, 4.5), (0, 0, 0), [
        C("jaw_main", (5, 3, 5), (-2.5, -3, 0), "jaw"),
        C("jaw_beak", (3, 2, 3), (-1.5, -2, 5), "beak"),
    ])
    m.add("tail_1", "body", (0, 1, -6), (6, 0, 0), [
        *RC("tail1", (11, 10, 14), (-5.5, -6, -14), "tail", 2), C("tail1_ridge", (3, 1, 13), (-1.5, 3.7, -13), "ridge")])
    m.add("tail_2", "tail_1", (0, 0, -13), (3, 0, 0), [*RC("tail2", (8, 8, 15), (-4, -4.5, -15), "tail", 2)])
    m.add("tail_3", "tail_2", (0, 0, -14), (1, 0, 0), [*RC("tail3", (5, 6, 15), (-2.5, -3.5, -15), "tail")])
    m.add("tail_4", "tail_3", (0, 0, -14), (-1, 0, 0), [C("tail4", (3, 4, 13), (-1.5, -2.5, -13), "tail")])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (sx * 5.5, -3, 18), (25, 0, 0), [C("arm_up", (3, 7, 4), (-1.5, -6.5, -2), "arm")])
        m.add(f"{s}_forearm", f"{s}_arm", (0, -5.8, 0), (-60, 0, 0), [C("arm_low", (2, 6, 3), (-1, -5.5, -1.5), "arm")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -5.2, 0), (25, 0, 0), [
            C("palm", (3, 2, 2), (-1.5, -2, -1), "arm"),
            *[C("finger", (1, 1, 1), (x, -3, -0.5), "claw") for x in (-1.5, -0.5, 0.5)]])
        m.add(f"{s}_thigh", None, (sx * 6, hip_y, 0), (-20, 0, 0), [
            *RC("thigh", (7, 15, 11), (-3.5, -11.5, -5.5), "thigh", 2)])
        m.add(f"{s}_shin", f"{s}_thigh", (0, -10.5, -0.5), (48, 0, 0), [*RC("shin", (4, 13, 5), (-2, -12, -2.5), "shin")])
        m.add(f"{s}_foot", f"{s}_shin", (0, -11.5, 0), (-36, 0, 0), [C("meta", (4, 9, 4), (-2, -8.5, -2), "foot")])
        m.add(f"{s}_toe", f"{s}_foot", (0, -8, 0), (8, 0, 0), [
            C("toe_pad", (6, 2, 7), (-3, -1.5, -1.5), "foot"),
            *[C("claw", (1, 1, 2), (x, -1.5, 5.5), "claw") for x in (-3, -0.5, 2)]])
    return m


PALETTES = {
    "forest": dict(base=(118, 92, 58), dark=(78, 60, 40), stripe=(50, 42, 30), belly=(204, 184, 138),
                   accent=(152, 124, 78), low=0.40, pattern="blotch"),
    "desert": dict(base=(202, 160, 102), dark=(156, 112, 68), stripe=(118, 78, 48), belly=(240, 222, 180),
                   accent=(224, 188, 130), low=0.50, pattern="band"),
    "arctic": dict(base=(134, 132, 128), dark=(86, 88, 94), stripe=(58, 62, 70), belly=(228, 226, 220),
                   accent=(176, 176, 172), low=0.44, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(display=(60, 124, 116), display2=(44, 132, 124), rim=(224, 196, 120), eye=(238, 176, 48), stripe_k=0.9),
    ("forest", False): dict(grey=(122, 102, 76), display=(124, 100, 68), display2=(128, 106, 74), rim=(152, 132, 98), eye=(154, 114, 58), stripe_k=0.45),
    ("desert", True): dict(display=(188, 72, 44), display2=(196, 66, 40), rim=(246, 216, 150), eye=(240, 184, 56), stripe_k=0.85),
    ("desert", False): dict(grey=(176, 150, 116), display=(170, 130, 90), display2=(176, 138, 98), rim=(206, 174, 130), eye=(160, 120, 62), stripe_k=0.45),
    ("arctic", True): dict(display=(86, 74, 148), display2=(84, 70, 156), rim=(230, 228, 226), eye=(234, 190, 84), stripe_k=0.8),
    ("arctic", False): dict(grey=(146, 144, 140), display=(128, 128, 130), display2=(134, 134, 136), rim=(170, 168, 164), eye=(148, 130, 86), stripe_k=0.4),
}
BEAK = (86, 74, 56)


class PachyPainter(FarPainter):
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
        if c.role == "node":
            return lit(self.rim, (1.06 if face == "top" else 0.9) * grain)
        if c.role == "beak":
            if c.key == "jaw_beak" and face == "top" or c.key == "beak" and face == "bottom":
                return lit(MOUTH, 0.8)
            if c.key == "beak" and side and (pz, py) == (0, 2):
                return lit(BEAK, 0.4)                            # nostril
            if c.key == "beak" and py == 0 and face != "top":
                return lit(BEAK, 0.55)                           # gap between the beak halves
            return lit(mix(BEAK, self.base, 0.2), (0.85 + 0.25 * ny) * grain)
        if c.role in ("dome", "dome_rim"):
            t = min(1.0, max(0.0, (c.y + ny * c.h - 2) / 6))
            col = mix(mix(self.base, self.dark, 0.4), self.display2, min(0.85, 0.1 + 0.95 * t))
            if c.role == "dome_rim":
                col = mix(self.base, self.dark, 0.6)
            elif h(int(nx * c.w), pz, py, 5) > 0.9:
                col = mix(col, self.rim, 0.5)                    # scuffs on the horny cover
            return lit(col, (1.05 if face == "top" else 0.96) * grain)
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        if c.key == "hskull":
            if side:
                if pz == 5 and py in (5, 6):
                    return self.eye
                if pz == 6 and py in (5, 6):
                    return (16, 10, 8)
                if 4 <= pz <= 7 and py == 7 or pz in (5, 6) and py == 4:
                    return lit(self.stripe, 0.9)
            col = self.skin("jaw", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
            if side and 2 <= py <= 3 and 2 <= pz <= 6:
                col = mix(col, self.display, 0.5 if self.male else 0.15)
            return col
        if c.key == "jaw_main" and side and py == c.h - 1:       # one thin lip line, drawn on the snout
            return self.skin("jaw", face, nx, 0.5, nz, wx, wy, wz, i, j, c.key, 99)
        if c.key == "snout" and side and (pz, py) == (c.d - 2, c.h - 3):
            return self.skin("snout", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)     # nostril is on the beak
        return super().texel(part, c, face, i, j, rw, rh)


if __name__ == "__main__":
    far_kit.run("pachycephalosaurus", build, PachyPainter, PALETTES, "s42", 28.0, sys.argv, head_zoom=1.8)
