#!/usr/bin/env python3
"""InGen Genes 2.0.65 - Velociraptor remade to the level of the Deinonychus of 2.0.57 (Henrique asked for it).

Against raptor_far29.py: no plank on the back, real wings (feathers on the upper arm, forearm and hand, so they open),
split toes, the sickle claw on its own bone (l_/r_sickle), drumstick + bare shank, low crest swept back on the nape.
Kept apart from the Deinonychus by what the fossils show: long LOW skull whose upper edge is concave and rises again at
the nose (Barsbold & Osmolska 1999), lighter trunk, quill knobs on the ulna (Turner et al. 2007).
Colours are a hypothesis (see raptor_far29.py) and did not change. Animations: gen_theropods61.py velociraptor.

  py -3 scripts/pipeline/s26/raptor_far65.py [--one] [--norender]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from model_dsl import Model, C                  # noqa: E402
import paint as P                               # noqa: E402
import raptor_far29 as RF                       # noqa: E402
from raptor_far29 import RC, RaptorPainter      # noqa: E402
from trex_far26 import h, mix, lit              # noqa: E402
import far_kit                                  # noqa: E402

SPECIES, TARGET_H, HIP = "velociraptor", 0.80, 19.0
PALETTES, SEX = dict(RF.PALETTES), dict(RF.SEX)


def build(hip_y=HIP):
    m = Model(SPECIES, TARGET_H, shadow=0.55)
    m.add("body", None, (0, hip_y, 0), (-6, 0, 0), [
        *RC("hips", (7, 9, 10), (-3.5, -5, -6), "torso", 2),
        *RC("belly", (8, 9, 10), (-4, -5.5, 3), "torso", 2),
        *RC("chest", (8, 10, 8), (-4, -6.5, 11), "torso", 2),
        C("breast", (6, 6, 2), (-3, -5.5, 18.5), "torso"),
        C("keel", (4, 2, 7), (-2, -7.5, 10), "torso"),
        C("mantle_a", (4, 1, 11), (-2, 3.5, 6), "plume"),          # flush with the back
    ])
    m.add("neck_1", "body", (0, 0, 17), (-45, 0, 0), [
        *RC("neck1", (6, 7, 8), (-3, -4, -2), "neck"),
        C("ruff", (7, 6, 4), (-3.5, -4, -1), "plume"),
    ])
    m.add("neck_2", "neck_1", (0, 0, 6), (-12, 0, 0), [
        *RC("neck2", (5, 6, 7), (-2.5, -3.5, -1.5), "neck"),
        C("nape", (2, 1, 6), (-1, 2.5, -1.5), "crest"),
    ])
    # long, low, narrow: the snout drops behind the eye, dips in the middle and rises at the nose
    m.add("head", "neck_2", (0, 0, 5), (57, 0, 0), [
        C("skull", (7, 7, 7), (-3.5, -3, -2), "skull"),
        C("masseter", (6, 3, 5), (-3, -6, -1.5), "jaw"),
        C("skull_cap", (5, 1, 7), (-2.5, 3.5, -2.5), "crown"),
        C("crest", (3, 1, 4), (-1.5, 3.8, -3.6), "crest"),
        C("crest_tip", (2, 3, 2), (-1, 1, -4), "crest"),
        C("brow", (1, 1, 4), (3, 2.5, 1.5), "crown"),
        C("brow", (1, 1, 4), (-4, 2.5, 1.5), "crown"),
        C("snout", (5, 5, 4), (-2.5, -3, 5), "snout"),
        C("snout_mid", (4, 4, 5), (-2, -3, 9), "snout"),
        C("snout_tip", (3, 4, 4), (-1.5, -3, 14), "snout"),
        C("nose", (3, 1, 3), (-1.5, 0.5, 14.5), "snout"),
        C("teeth_up", (4, 1, 9), (-2, -4, 5), "teeth"),
        C("teeth_up_tip", (3, 1, 4), (-1.5, -4, 14), "teeth"),
    ])
    m.add("jaw", "head", (0, -3, -1), (0, 0, 0), [
        C("jaw_main", (4, 2, 10), (-2, -3, 1), "jaw"),
        C("jaw_front", (3, 2, 7), (-1.5, -3, 11), "jaw"),
        C("teeth_low", (2, 1, 9), (-1, -1, 8), "teeth"),
    ])
    m.add("tail_1", "body", (0, 1, -5), (4, 0, 0), [
        *RC("tail1", (7, 7, 12), (-3.5, -4.5, -12), "tail", 2),
    ])
    m.add("tail_2", "tail_1", (0, 0, -11), (2, 0, 0), [
        *RC("tail2", (5, 5, 13), (-2.5, -3, -13), "tail"),
    ])
    m.add("tail_3", "tail_2", (0, 0, -12), (1, 0, 0), [
        C("tail3", (3, 3, 13), (-1.5, -2, -13), "tail"),
        C("vane3", (7, 1, 11), (-3.5, -0.5, -13), "vane"),
    ])
    m.add("tail_4", "tail_3", (0, 0, -12), (-1, 0, 0), [
        C("tail4", (2, 2, 11), (-1, -1.5, -11), "tail"),
        C("vane4", (10, 1, 9), (-5, -0.5, -10), "vane"),
        C("vane5", (7, 1, 5), (-3.5, -0.5, -15), "vane"),
    ])
    for side, sx in (("l", 1), ("r", -1)):
        out = (lambda w: 1 if sx > 0 else -1 - w)                # feathers on the outside of the arm
        m.add(f"{side}_arm", "body", (sx * 4, -1, 15), (48, 0, 0), [
            C("arm_up", (2, 7, 4), (-1, -6.5, -2), "arm"),
            C("covert", (1, 9, 6), (out(1) - 0.2 * sx, -8.5, -6), "wing"),
        ])
        m.add(f"{side}_forearm", f"{side}_arm", (0, -6, 0), (-128, 0, 0), [
            C("arm_low", (2, 7, 2), (-1, -6.5, -1), "arm"),
            C("secondaries", (1, 7, 6), (out(1) - 0.4 * sx, -6.5, -6), "wing"),
        ])
        m.add(f"{side}_hand", f"{side}_forearm", (0, -6.5, 0), (62, 0, 0), [
            C("palm", (2, 2, 2), (-1, -2, -1), "arm"),
            C("primaries", (1, 4, 8), (out(1) - 0.6 * sx, -2.5, -8.5), "wing"),
            C("finger", (1, 2, 1), (-1, -4, 0), "arm"),
            C("finger", (1, 2, 1), (0, -4, 0), "arm"),
            C("hclaw", (1, 2, 1), (-1, -5.5, -0.5), "claw"),
            C("hclaw", (1, 2, 1), (0, -5.5, -0.5), "claw"),
        ])
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_thigh", None, (sx * 4, hip_y, 0), (-20, 0, 0), [
            *RC("thigh", (5, 9, 8), (-2.5, -6.5, -4), "thigh", 2),
            C("thigh_plume", (4, 3, 5), (-2, -9, -3), "thigh"),
        ])
        m.add(f"{side}_shin", f"{side}_thigh", (0, -7, -0.5), (50, 0, 0), [
            *RC("shin", (3, 6, 5), (-1.5, -5, -2.5), "thigh"),
            C("shank", (2, 5, 2), (-1, -9.5, -1), "shin"),
        ])
        m.add(f"{side}_foot", f"{side}_shin", (0, -9, 0), (-40, 0, 0), [
            C("meta", (2, 6, 2), (-1, -5.5, -1), "foot"),
        ])
        inner = -1.5 if sx > 0 else 1.5
        m.add(f"{side}_toe", f"{side}_foot", (0, -5.5, 0), (10, 0, 0), [
            C("heel", (3, 2, 2), (-1.5, -1.5, -1), "foot"),
            C("toe3", (1, 1, 6), (-0.5, -1.5, 1), "foot"),
            C("toe4", (1, 1, 4), (1 if sx > 0 else -2, -1.5, 0.5), "foot"),
            C("claw", (1, 1, 2), (-0.5, -1.5, 7), "claw"),
            C("claw", (1, 1, 2), (1 if sx > 0 else -2, -1.5, 4.5), "claw"),
        ])
        m.add(f"{side}_sickle", f"{side}_toe", (inner, 0, 0.5), (0, 0, 0), [
            C("sickle_base", (1, 1, 3), (-0.5, -0.5, 0), "foot"),
            C("sickle", (1, 3, 1), (-0.5, 0, 2.5), "claw"),
            C("sickle_tip", (1, 1, 2), (-0.5, 2.5, 3), "claw"),
        ])
    return m


class VeloPainter(RaptorPainter):
    def __init__(self, m, variant, male):
        RF.PALETTES, RF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)

    def texel(self, part, c, face, i, j, rw, rh):
        side = face in ("east", "west")
        if c.role == "teeth" and face not in ("top", "bottom"):        # small teeth, one pixel in three
            return (232, 224, 204) if i % 3 == 1 else lit(self.snout_skin, 0.72)
        if c.role == "snout" and face != "bottom":
            nx, ny, nz = P.texel_info(face, i, j, rw, rh)
            pz, py = int(nz * c.d), int(ny * c.h)
            f = (0.92 + 0.14 * h(i, j, c.w)) * (0.88 if (i + 2 * j) % 4 == 0 else 1.0)
            if side and c.key == "snout_tip" and pz == c.d - 2 and py == c.h - 1:
                return (18, 12, 12)                                     # nostril
            if side and c.key == "snout" and pz == 2 and py in (2, 3):
                return lit(self.snout_skin, 0.55)                       # window in front of the eye
            if side and c.key == "snout" and py >= 3 and pz <= 1:
                return lit(self.mask, 1.0 + 0.2 * h(i, j))              # the mask runs onto the snout
            if side and py == 0 and c.key != "nose":
                return lit(mix(self.snout_skin, self.belly, 0.45), f)   # pale lip
            return lit(self.snout_skin, f * (1.08 if face == "top" else 1.0))
        if c.role == "jaw" and face in ("east", "west", "front") and j == 0 and c.key != "masseter":
            return lit(self.snout_skin, 0.8 + 0.1 * h(i, j))            # dark lip
        return super().texel(part, c, face, i, j, rw, rh)


if __name__ == "__main__":
    far_kit.run(SPECIES, build, VeloPainter, PALETTES, work="s65", hip=HIP, argv=sys.argv)
