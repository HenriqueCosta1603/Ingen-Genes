#!/usr/bin/env python3
"""InGen Genes 2.0.38 - Ankylosaurus in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal: 6-8 m (largest specimen maybe ~10 m), low and very wide. Arbour & Mallon 2017: osteoderms widely spaced
in rows instead of a closed shell. Wide triangular head with four corner horns, nostrils on the sides, beak. Stiff tail
"handle" ending in a bony club carried off the ground.

Dimorphism is a HYPOTHESIS: clubs were probably used to fight rivals (Zuul, Arbour et al. 2022), so males get the bigger
club, longer flank spikes and colour. No ankylosaur has a confirmed sex. "pm_*" cubes are transparent on females.

  py -3 scripts/pipeline/s26/anky_far38.py [--one] [--norender] [--fixpose]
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


def pair(key, size, x, y, z, role="osteo"):
    """Same cube on both sides; x is the inner edge."""
    return [C(key, size, (x, y, z), role), C(key, size, (-x - size[0], y, z), role)]


def keel(k, size, x, y, z):
    """Osteoderm: broad base + a smaller keel on top."""
    w, hh, d = size
    return pair(f"os{k}", (w, 2, d), x, y - 1, z) + \
        pair(f"ok{k}", (max(1, w - 2), hh, max(2, d - 2)), x + 1, y + 1, z)


def spike(k, size, x, y, z):
    """Flank spike pointing sideways: base, tip, and a longer male tip."""
    w, hh, d = size
    return pair(f"sa{k}", (w, hh, d), x - 1, y, z) + pair(f"sb{k}", (2, max(1, hh - 1), d - 2), x + w - 1, y, z) + \
        pair(f"pm_s{k}", (2, 1, max(1, d - 4)), x + w + 1, y, z)


def build(hip_y=18.0):
    m = Model("ankylosaurus", 2.0, shadow=1.7)
    m.add("body", None, (0, hip_y, 0), (3, 0, 0), [
        *RC("hips", (24, 15, 17), (-12, -9, -12), "torso", 3),
        *RC("belly", (28, 17, 20), (-14, -11, 4), "torso", 3),
        *RC("chest", (22, 14, 11), (-11, -10, 23), "torso", 3),
        C("dome", (16, 2, 30), (-8, 5.5, -6), "torso"),
        *keel(0, (4, 2, 5), 3, 7.5, 17), *keel(0, (4, 2, 5), 3, 7.5, 8), *keel(0, (4, 2, 5), 3, 7.5, -1),
        *keel(1, (5, 3, 6), 8.5, 6, 18), *keel(1, (5, 3, 6), 8.5, 6, 8.5), *keel(2, (4, 2, 5), 7.5, 6, -4),
        *keel(2, (4, 2, 5), 5, 5, 26), *keel(3, (3, 1, 3), 3, 6, -10),
        *spike(0, (5, 3, 7), 11, -2, 25), *spike(1, (4, 3, 6), 14, -2, 16), *spike(1, (4, 3, 6), 14, -2, 7),
        *spike(2, (4, 2, 5), 12, -2, -3), *spike(2, (4, 2, 5), 12, -2, -10),
    ])
    m.add("neck_1", "body", (0, -1, 33), (-4, 0, 0), [
        *RC("neck1", (14, 11, 10), (-7, -7, -2), "neck", 2),
        C("collar", (16, 3, 4), (-8, 2.5, 1), "osteo"),                       # cervical half ring
        *keel(3, (3, 1, 3), 3, 5.5, 1.5), *spike(3, (3, 3, 4), 7, 0, 1)])
    m.add("head", "neck_1", (0, 0, 7), (10, 0, 0), [
        C("askull", (14, 10, 9), (-7, -6, -1), "skull"),                      # full depth: mouth stops in front of it
        C("skull_cap", (10, 1, 8), (-5, 4, 0), "osteo"),
        C("snout", (11, 6, 5), (-5.5, -2, 8), "snout"),
        C("snout_cap", (7, 1, 5), (-3.5, 4, 7), "osteo"),
        C("beak", (8, 5, 3), (-4, -2, 13), "beak"),
        *pair("sq_horn", (3, 3, 4), 5.5, 2.5, -3, "horn"), *pair("sq_tip", (2, 2, 3), 7.5, 3.5, -5, "horn"),
        *pair("qj_horn", (3, 3, 3), 6, -5, 0, "horn"), *pair("qj_tip", (2, 2, 2), 8, -5.5, -0.5, "horn"),
    ])
    m.add("jaw", "head", (0, -2, 7), (0, 0, 0), [
        C("jaw_main", (10, 3, 6), (-5, -3, 0), "jaw"),
        C("jaw_beak", (7, 2, 3), (-3.5, -2, 6), "beak"),
    ])
    m.add("tail_1", "body", (0, 0, -11), (-3, 0, 0), [
        *RC("tail1", (17, 11, 12), (-8.5, -7, -11), "tail", 2), *keel(3, (3, 1, 3), 3, 4, -8),
        *spike(2, (4, 2, 5), 8.5, -2, -9)])
    m.add("tail_2", "tail_1", (0, -0.5, -10), (-2, 0, 0), [
        *RC("tail2", (12, 8, 11), (-6, -5, -10), "tail", 2), *keel(3, (3, 1, 3), 1.5, 3, -7),
        *spike(3, (3, 3, 4), 6, -2, -7)])
    m.add("tail_3", "tail_2", (0, -0.5, -9), (2, 0, 0), [
        *RC("tail3", (8, 6, 12), (-4, -3.5, -11), "tail")])
    m.add("tail_4", "tail_3", (0, 0, -10), (3, 0, 0), [                       # stiff handle
        C("tail4", (5, 5, 14), (-2.5, -3, -13), "tail")])
    m.add("club", "tail_4", (0, -0.5, -12), (0, 0, 0), [
        C("club_core", (6, 6, 9), (-3, -3, -8), "club"),
        *pair("club_lobe", (4, 5, 7), 2.5, -2.5, -7, "club"),
        C("club_end", (7, 4, 3), (-3.5, -2, -10), "club"),
        *pair("pm_lobe", (3, 4, 5), 6, -2, -6, "club"),
        *pair("pm_knob", (3, 4, 3), 3, -2, -9.5, "club"),
        C("pm_top", (6, 1, 7), (-3, 3, -7), "club"),
    ])
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"f{side}_upper", None, (sx * 9.5, hip_y - 5, 25), (8, 0, 0), [
            *RC("f_upper", (8, 10, 9), (-4, -7, -4.5), "thigh", 2)])
        m.add(f"f{side}_lower", f"f{side}_upper", (0, -5.5, 0), (-12, 0, 0), [
            C("f_lower", (7, 6, 7), (-3.5, -5, -3.5), "shin")])
        m.add(f"f{side}_foot", f"f{side}_lower", (0, -4.3, 0), (4, 0, 0), [
            C("f_foot", (8, 3, 8), (-4, -3, -3.5), "foot"),
            *[C("nail", (2, 2, 1), (x, -3, 4.5), "nail") for x in (-4, -1, 2)]])
        m.add(f"b{side}_upper", None, (sx * 9, hip_y - 4, -3), (-8, 0, 0), [
            *RC("b_upper", (9, 12, 12), (-4.5, -8, -6), "thigh", 2)])
        m.add(f"b{side}_lower", f"b{side}_upper", (0, -6.5, 0), (14, 0, 0), [
            C("b_lower", (7, 6, 7), (-3.5, -5, -3.5), "shin")])
        m.add(f"b{side}_foot", f"b{side}_lower", (0, -4.3, 0), (-6, 0, 0), [
            C("b_foot", (8, 3, 9), (-4, -3, -4), "foot"),
            *[C("nail", (2, 2, 1), (x, -3, 5), "nail") for x in (-4, -1, 2)]])
    return m


PALETTES = {
    "forest": dict(base=(98, 76, 50), dark=(62, 48, 34), stripe=(40, 32, 24), belly=(184, 160, 114),
                   accent=(132, 106, 62), low=0.34, pattern="blotch"),
    "desert": dict(base=(190, 150, 98), dark=(146, 106, 66), stripe=(106, 72, 46), belly=(234, 214, 170),
                   accent=(214, 178, 118), low=0.44, pattern="band"),
    "arctic": dict(base=(126, 128, 130), dark=(80, 84, 92), stripe=(54, 58, 66), belly=(220, 220, 216),
                   accent=(166, 168, 168), low=0.40, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(display=(178, 104, 44), display2=(184, 106, 44), bone=(212, 190, 142), eye=(230, 150, 44), stripe_k=0.9),
    ("forest", False): dict(grey=(106, 92, 70), display=(110, 94, 66), display2=(112, 96, 68), bone=(136, 120, 90), eye=(146, 104, 54), stripe_k=0.45),
    ("desert", True): dict(display=(162, 54, 40), display2=(172, 58, 42), bone=(228, 200, 150), eye=(234, 170, 56), stripe_k=0.8),
    ("desert", False): dict(grey=(168, 146, 116), display=(164, 130, 92), display2=(166, 132, 94), bone=(190, 164, 126), eye=(156, 116, 60), stripe_k=0.45),
    ("arctic", True): dict(display=(52, 112, 138), display2=(46, 116, 146), bone=(214, 218, 214), eye=(228, 180, 76), stripe_k=0.8),
    ("arctic", False): dict(grey=(140, 140, 138), display=(128, 132, 134), display2=(130, 134, 136), bone=(164, 166, 164), eye=(146, 128, 84), stripe_k=0.4),
}
KERATIN, BEAK = (206, 190, 154), (70, 60, 50)


class AnkyPainter(FarPainter):
    def __init__(self, m, variant, male):
        TF.PALETTES, TF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)
        self.bone = SEX[(variant, male)]["bone"]

    def texel(self, part, c, face, i, j, rw, rh):
        if c.key.startswith("pm_") and not self.male:
            return None
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py = int(nz * c.d), int(ny * c.h)
        side = face in ("east", "west")
        role = c.role
        grain = 0.92 + 0.14 * h(i, j, len(c.key))
        if role == "osteo":
            if c.key.startswith("os"):                                        # darker rim where the scute meets the skin
                return lit(mix(self.dark, self.bone, 0.35), grain)
            if c.key.startswith(("sa", "sb", "pm_s")):                        # flank spikes: coloured base, horn tip
                tip = 0.15 if c.key.startswith("sa") else 0.8
                return lit(mix(self.display2, self.bone, tip), grain * (0.82 + 0.22 * ny))
            if c.key.startswith("ok"):
                return lit(mix(self.display2, self.bone, 0.25 + 0.6 * ny), grain * (1.06 if face == "top" else 0.94))
            f = 0.78 if (i % 4 == 0 or j % 3 == 0) else 1.0                   # skull tiles (caputegulae) and neck ring
            return lit(mix(self.base, self.bone, 0.45), f * grain)
        if role == "club":
            f = 0.84 if h(i // 2, j // 2, 7) > 0.66 else 1.0
            return lit(mix(self.dark, self.bone, 0.45 + 0.35 * ny), f * grain)
        if role == "horn":
            return lit(mix(self.display2, self.bone, 0.85 if c.key.endswith("tip") else 0.4), grain * (0.86 + 0.18 * ny))
        if role == "nail":
            return lit(KERATIN, 0.75 + 0.15 * ny)
        if role == "beak":
            if c.key == "jaw_beak" and face == "top" or c.key == "beak" and face == "bottom":
                return lit(MOUTH, 0.8)
            if c.key == "beak" and py == 0:
                return lit(BEAK, 0.55)
            return lit(mix(BEAK, self.base, 0.2), (0.82 + 0.3 * ny) * grain)
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        if c.key == "askull":
            if side:
                if pz == 5 and py in (6, 7):
                    return self.eye
                if pz == 6 and py in (6, 7):
                    return (16, 10, 8)
                if pz in (5, 6) and py == 5 or 4 <= pz <= 7 and py == 8:
                    return lit(self.stripe, 0.9)
            return self.skin("jaw", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
        if role == "snout":
            if side and pz in (c.d - 2, c.d - 3) and py == 3:                 # nostrils open sideways
                return (24, 16, 12)
            if side and py == 0 and pz >= 1:
                return lit(self.stripe, 0.85)
            if face != "bottom":
                return self.skin("snout", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
        if role == "jaw" and face != "top":
            return self.skin("jaw", face, nx, ny * 0.6, nz, wx, wy, wz, i, j, c.key, rh)
        col = super().texel(part, c, face, i, j, rw, rh)
        if role in ("torso", "tail", "neck") and (face == "top" or ny > 0.5) and i % 4 == 1 and j % 4 == 2 and h(i, j, 3) > 0.35:
            return lit(mix(col, self.bone, 0.5), 1.0)                         # small ossicles between the big scutes
        return col


if __name__ == "__main__":
    far_kit.run("ankylosaurus", build, AnkyPainter, PALETTES, "s38", 18.0, sys.argv)
