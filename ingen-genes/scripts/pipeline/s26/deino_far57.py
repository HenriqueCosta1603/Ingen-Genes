#!/usr/bin/env python3
"""InGen Genes 2.0.57 - Deinonychus remade after the in-game feedback ("modelo e animacoes deixando a desejar").

What changed against deino_far30.py: no plank on the back, deeper tapering snout (the flat red one read as a duck
bill), real wings (feathers on the upper arm, forearm and hand, so they can open), split toes, and the sickle claw on
its own bone. Bone names stay the same, plus l_/r_sickle. Animations: gen_deino57.py.

  py -3 scripts/pipeline/s26/deino_far57.py [--one] [--norender]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from model_dsl import Model, C                  # noqa: E402
import raptor_far29 as RF                       # noqa: E402
from raptor_far29 import RC, RaptorPainter      # noqa: E402
from trex_far26 import h, mix, lit              # noqa: E402
import deino_far30 as OLD                       # noqa: E402
import far_kit                                  # noqa: E402

SPECIES, TARGET_H, HIP = "deinonychus", 1.55, 26.0
PALETTES, SEX = OLD.PALETTES, OLD.SEX


def build(hip_y=HIP):
    m = Model(SPECIES, TARGET_H, shadow=0.8)
    m.add("body", None, (0, hip_y, 0), (-6, 0, 0), [
        *RC("hips", (10, 12, 12), (-5, -6.5, -8), "torso", 2),
        *RC("belly", (11, 12, 12), (-5.5, -7.5, 4), "torso", 2),
        *RC("chest", (12, 14, 10), (-6, -9, 14), "torso", 2),
        C("breast", (8, 8, 3), (-4, -7.5, 23), "torso"),
        C("keel", (6, 2, 9), (-3, -10.5, 13), "torso"),
        C("mantle_a", (6, 1, 14), (-3, 5, 8), "plume"),          # flush with the back
    ])
    m.add("neck_1", "body", (0, 0, 22), (-42, 0, 0), [
        *RC("neck1", (8, 10, 10), (-4, -5.5, -2), "neck", 2),
        C("ruff", (10, 8, 5), (-5, -5, -1), "plume"),
    ])
    m.add("neck_2", "neck_1", (0, 0, 8), (-12, 0, 0), [
        *RC("neck2", (7, 8, 9), (-3.5, -4.5, -2), "neck"),
        C("nape", (3, 1, 8), (-1.5, 3.5, -2), "crest"),
    ])
    # long, deep, narrow skull (Ostrom 1969): tapers in three steps, jaw almost as deep as the snout
    m.add("head", "neck_2", (0, 0, 7), (55, 0, 0), [
        C("skull", (8, 8, 8), (-4, -3.5, -3), "skull"),
        C("masseter", (7, 3, 6), (-3.5, -6.5, -2.5), "jaw"),
        C("skull_cap", (6, 1, 8), (-3, 4.5, -3.5), "crown"),
        C("crest", (2, 2, 4), (-1, 3.5, -5.5), "crest"),
        C("brow", (1, 1, 5), (3.5, 3, 1.5), "crown"),
        C("brow", (1, 1, 5), (-4.5, 3, 1.5), "crown"),
        C("snout", (6, 7, 5), (-3, -3.5, 5), "snout"),
        C("snout_mid", (5, 6, 4), (-2.5, -3.5, 10), "snout"),
        C("snout_tip", (4, 5, 4), (-2, -3.5, 14), "snout"),
        C("teeth_up", (5, 1, 8), (-2.5, -4.5, 5), "teeth"),
        C("teeth_up_tip", (4, 1, 4), (-2, -4.5, 13.5), "teeth"),
    ])
    m.add("jaw", "head", (0, -3.5, -1), (2, 0, 0), [
        C("jaw_main", (5, 3, 11), (-2.5, -4, 1), "jaw"),
        C("jaw_front", (4, 2, 6), (-2, -3, 12), "jaw"),
        C("teeth_low", (3, 1, 9), (-1.5, -1, 8), "teeth"),
    ])
    m.add("tail_1", "body", (0, 1, -7), (4, 0, 0), [
        *RC("tail1", (9, 10, 16), (-4.5, -6, -16), "tail", 2),
    ])
    m.add("tail_2", "tail_1", (0, 0, -15), (2, 0, 0), [
        *RC("tail2", (7, 7, 17), (-3.5, -4, -17), "tail", 2),
    ])
    m.add("tail_3", "tail_2", (0, 0, -16), (1, 0, 0), [
        *RC("tail3", (4, 4, 17), (-2, -2.5, -17), "tail"),
        C("vane3", (9, 1, 14), (-4.5, -0.5, -17), "vane"),
    ])
    m.add("tail_4", "tail_3", (0, 0, -16), (-1, 0, 0), [
        C("tail4", (3, 3, 14), (-1.5, -2, -14), "tail"),
        C("vane4", (13, 1, 12), (-6.5, -0.5, -13), "vane"),
        C("vane5", (9, 1, 6), (-4.5, -0.5, -19), "vane"),
    ])
    for side, sx in (("l", 1), ("r", -1)):
        out = (lambda w: 1 if sx > 0 else -1 - w)                # feathers on the outside of the arm
        m.add(f"{side}_arm", "body", (sx * 6, -1, 19), (48, 0, 0), [
            C("arm_up", (3, 9, 5), (-1.5, -8, -2.5), "arm"),
            C("covert", (1, 11, 8), (out(1), -10.5, -8), "wing"),
        ])
        m.add(f"{side}_forearm", f"{side}_arm", (0, -7.5, 0), (-128, 0, 0), [
            C("arm_low", (3, 9, 3), (-1.5, -8.5, -1.5), "arm"),
            C("secondaries", (1, 9, 7), (out(1) - 0.2 * sx, -8, -7), "wing"),
        ])
        m.add(f"{side}_hand", f"{side}_forearm", (0, -8.5, 0), (62, 0, 0), [
            C("palm", (3, 3, 2), (-1.5, -3, -1), "arm"),
            C("primaries", (1, 5, 9), (out(1) - 0.4 * sx, -3.5, -9.5), "wing"),
            C("finger", (1, 3, 1), (-1.5, -5.5, 0), "arm"),
            C("finger", (1, 3, 1), (0.5, -5.5, 0), "arm"),
            C("hclaw", (1, 2, 1), (-1.5, -7, -0.5), "claw"),
            C("hclaw", (1, 2, 1), (0.5, -7, -0.5), "claw"),
        ])
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_thigh", None, (sx * 5.5, hip_y, 0), (-20, 0, 0), [
            *RC("thigh", (6, 12, 10), (-3, -9, -5), "thigh", 2),
            C("thigh_plume", (5, 4, 7), (-2.5, -12, -4), "thigh"),
        ])
        m.add(f"{side}_shin", f"{side}_thigh", (0, -9.5, -0.5), (50, 0, 0), [
            *RC("shin", (4, 8, 6), (-2, -7, -3), "thigh"),
            C("shank", (3, 6, 3), (-1.5, -12, -1.5), "shin"),
        ])
        m.add(f"{side}_foot", f"{side}_shin", (0, -11.5, 0), (-40, 0, 0), [
            C("meta", (3, 8, 3), (-1.5, -7.5, -1.5), "foot"),
        ])
        inner = -2 if sx > 0 else 1
        m.add(f"{side}_toe", f"{side}_foot", (0, -7.5, 0), (10, 0, 0), [
            C("heel", (4, 2, 3), (-2, -1.5, -1.5), "foot"),
            C("toe3", (2, 2, 7), (-0.5 if sx > 0 else -1.5, -1.5, 1), "foot"),
            C("toe4", (1, 2, 5), (2 if sx > 0 else -3, -1.5, 0), "foot"),
            C("claw", (1, 1, 2), (0 if sx > 0 else -1, -1.5, 8), "claw"),
            C("claw", (1, 1, 2), (2 if sx > 0 else -3, -1.5, 5), "claw"),
        ])
        m.add(f"{side}_sickle", f"{side}_toe", (inner + 0.5, 0, 1), (0, 0, 0), [
            C("sickle_base", (1, 2, 3), (-0.5, -0.5, 0), "foot"),
            C("sickle", (1, 4, 2), (-0.5, 0.5, 2.5), "claw"),
            C("sickle_tip", (1, 2, 1), (-0.5, 3, 4.5), "claw"),
        ])
    return m


class DeinoPainter(RaptorPainter):
    eye_pz, eye_py = 6, 5

    def __init__(self, m, variant, male):
        RF.PALETTES, RF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)
        self.red = SEX[(variant, male)]["snout"]
        self.horn = mix(self.dark, (92, 86, 84), 0.5)

    def texel(self, part, c, face, i, j, rw, rh):
        if c.role == "snout" and face != "bottom":
            # dark scaly muzzle; the display colour only runs along the ridge and round the fenestra
            import paint as P
            nx, ny, nz = P.texel_info(face, i, j, rw, rh)
            pz, py = int(nz * c.d), int(ny * c.h)
            f = (0.9 + 0.15 * h(i, j, c.w)) * (0.88 if (i + 2 * j) % 4 == 0 else 1.0)
            side = face in ("east", "west")
            if side and c.key == "snout_tip" and pz == c.d - 2 and py == c.h - 2:
                return (18, 12, 12)
            if side and c.key == "snout" and 1 <= pz <= 3 and py in (3, 4):
                return lit(self.horn, 0.6)
            if face == "top" or (side and py >= c.h - 2):
                return lit(self.red, f * (1.08 if face == "top" else 0.95))
            if side and py == 0:
                return lit(mix(self.horn, self.belly, 0.45), f)
            return lit(self.horn, f)
        if c.role == "teeth" and face not in ("top", "bottom"):
            return (236, 228, 206) if i % 2 == 0 else (70, 26, 24)     # single row of small serrated teeth
        if c.role == "jaw" and face in ("east", "west", "front") and j == 0 and c.key != "masseter":
            return lit(self.horn, 0.9 + 0.15 * h(i, j))                # dark lip instead of a black slab
        return super().texel(part, c, face, i, j, rw, rh)


if __name__ == "__main__":
    far_kit.run(SPECIES, build, DeinoPainter, PALETTES, work="s57", hip=HIP, argv=sys.argv)
