#!/usr/bin/env python3
"""InGen Genes 2.0.66 - Tyrannosaurus remade to the level of the Deinonychus / Velociraptor (Henrique asked for it).

Against trex_far26.py: every large box has stepped edges, real leg length (hip at about 2.8 blocks, it was 2.4) with
thigh, drumstick and bare shank, three separate toes, a deeper chest, a longer tail (so the 1.15 length stretch is gone),
a skull that is wide behind the eyes and narrow at the snout, teeth that hang over the lower jaw one by one.
The skin is scaly (Bell et al. 2017). Colours are a hypothesis and did not change.

  py -3 scripts/pipeline/s26/trex_far66.py [--one] [--norender]      then gen_theropods61.py tyrannosaurus
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from model_dsl import Model, C                  # noqa: E402
import paint as P                               # noqa: E402
from raptor_far29 import RC                     # noqa: E402
from trex_far26 import FarPainter, PALETTES, SEX, TOOTH, MOUTH, h, mix, lit    # noqa: E402,F401
import far_kit                                  # noqa: E402

SPECIES, TARGET_H, HIP = "tyrannosaurus", 4.4, 42.0


def build(hip_y=HIP):
    m = Model(SPECIES, TARGET_H, shadow=1.6)
    m.add("body", None, (0, hip_y, 0), (-3, 0, 0), [
        *RC("hips", (15, 18, 17), (-7.5, -10, -11), "torso", 3),
        *RC("belly", (18, 22, 18), (-9, -14, 5), "torso", 3),
        *RC("chest", (16, 19, 11), (-8, -11, 21), "torso", 3),
        C("gastralia", (9, 2, 18), (-4.5, -15.5, 8), "torso"),
        C("back_ridge", (5, 1, 36), (-2.5, 8, -8), "ridge"),
        C("shoulder", (1, 9, 7), (7.6, -8, 22), "torso"),
        C("shoulder", (1, 9, 7), (-8.6, -8, 22), "torso"),
    ])
    m.add("neck_1", "body", (0, 3, 29), (-38, 0, 0), [
        *RC("neck1", (14, 17, 12), (-7, -9, -4), "neck", 2),
        C("throat", (8, 3, 11), (-4, -11, -2), "neck"),
        C("nape1", (5, 1, 11), (-2.5, 7.6, -4), "ridge"),
    ])
    m.add("neck_2", "neck_1", (0, 0, 8), (-4, 0, 0), [
        *RC("neck2", (12, 15, 11), (-6, -8, -3), "neck", 2),
        C("nape2", (4, 1, 9), (-2, 6.6, -2), "ridge"),
    ])
    m.add("head", "neck_2", (0, 0, 7), (47, 0, 0), [
        C("skull", (14, 12, 13), (-7, -4, -3), "skull"),
        C("temporal", (1, 8, 6), (7, -3, -3), "thigh"),                  # jaw muscle: the skull is widest here
        C("temporal", (1, 8, 6), (-8, -3, -3), "thigh"),
        C("masseter", (13, 5, 8), (-6.5, -9, -3), "jaw"),
        C("skull_cap", (10, 1, 9), (-5, 8, -3), "skull"),
        C("nuchal", (11, 4, 2), (-5.5, 4.5, -4.6), "skull"),
        C("jugal", (1, 3, 6), (7, -3, 3.6), "cheek"),
        C("jugal", (1, 3, 6), (-8, -3, 3.6), "cheek"),
        C("postorbital", (2, 2, 4), (5.6, 7, 0), "horn"),
        C("postorbital", (2, 2, 4), (-7.6, 7, 0), "horn"),
        C("lacrimal", (2, 2, 4), (5.4, 7.6, 6), "horn"),
        C("lacrimal", (2, 2, 4), (-7.4, 7.6, 6), "horn"),
        C("lacrimal_tip", (1, 1, 2), (5.9, 9.6, 7), "horn"),
        C("lacrimal_tip", (1, 1, 2), (-6.9, 9.6, 7), "horn"),
        C("snout", (12, 10, 6), (-6, -4, 10), "snout"),
        C("snout_mid", (11, 9, 5), (-5.5, -4, 16), "snout"),
        C("snout_tip", (9, 8, 4), (-4.5, -4, 21), "snout"),
        C("premax", (7, 6, 1), (-3.5, -4, 25), "snout"),
        C("nasal", (6, 1, 7), (-3, 6, 9.5), "brow"),
        C("nasal_mid", (5, 1, 5), (-2.5, 5, 16), "brow"),
        C("nasal_bump", (2, 1, 2), (-1, 6.8, 12), "brow"),
        C("nasal_bump", (2, 1, 2), (-1, 5.8, 17), "brow"),
        C("teeth_up", (11, 3, 10), (-5.5, -7, 11), "teeth"),
        C("teeth_up_tip", (8, 2, 5), (-4, -6, 21), "teeth"),
    ])
    m.add("jaw", "head", (0, -4, -2), (0, 0, 0), [
        C("jaw_main", (12, 6, 13), (-6, -6, 0), "jaw"),
        C("jaw_front", (10, 5, 8), (-5, -5, 13), "jaw"),
        C("jaw_tip", (7, 4, 5), (-3.5, -4, 21), "jaw"),
        C("teeth_low", (8, 1, 12), (-4, 0, 13), "teeth"),
    ])
    m.add("tail_1", "body", (0, 1, -10), (5, 0, 0), [
        *RC("tail1", (13, 16, 22), (-6.5, -10, -22), "tail", 3),
        C("tail1_ridge", (4, 1, 22), (-2, 6, -22), "ridge"),
    ])
    m.add("tail_2", "tail_1", (0, 0, -21), (1, 0, 0), [
        *RC("tail2", (10, 12, 23), (-5, -7, -23), "tail", 2),
        C("tail2_ridge", (3, 1, 23), (-1.5, 5, -23), "ridge"),
    ])
    m.add("tail_3", "tail_2", (0, 0, -22), (1, 0, 0), [
        *RC("tail3", (7, 8, 25), (-3.5, -4.5, -25), "tail", 2),
    ])
    m.add("tail_4", "tail_3", (0, 0, -24), (-3, 0, 0), [
        *RC("tail4", (5, 5, 14), (-2.5, -3, -14), "tail"),
        C("tail5", (3, 3, 13), (-1.5, -2, -26), "tail"),
    ])
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_arm", "body", (sx * 8, -7, 27), (-10, 0, 0), [
            C("arm_up", (3, 7, 4), (-1.5, -6, -2), "arm"),
        ])
        m.add(f"{side}_forearm", f"{side}_arm", (0, -5, 0), (-60, 0, 0), [
            C("arm_low", (2, 6, 3), (-1, -5.5, -1.5), "arm"),
        ])
        m.add(f"{side}_hand", f"{side}_forearm", (0, -5, 0), (34, 0, 0), [
            C("palm", (2, 2, 3), (-1, -2, -1.5), "arm"),
            C("finger", (1, 3, 1), (-0.5, -4.5, 0.5), "claw"),         # two fingers
            C("finger", (1, 3, 1), (-0.5, -4.5, -1.5), "claw"),
        ])
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_thigh", None, (sx * 8, hip_y, 0), (-24, 0, 0), [
            *RC("thigh", (9, 19, 16), (-4.5, -13, -8), "thigh", 3),
            *RC("thigh_low", (7, 8, 11), (-3.5, -19, -6), "thigh", 2),
        ])
        m.add(f"{side}_shin", f"{side}_thigh", (0, -17, -0.5), (54, 0, 0), [
            *RC("shin", (6, 12, 9), (-3, -10, -4.5), "shin", 2),
            C("shank", (4, 8, 5), (-2, -17, -2.5), "shin"),
        ])
        m.add(f"{side}_foot", f"{side}_shin", (0, -16, 0), (-40, 0, 0), [
            *RC("meta", (5, 11, 5), (-2.5, -10, -2.5), "foot"),
        ])
        o = sx                                                             # outside of the foot
        m.add(f"{side}_toe", f"{side}_foot", (0, -10, 0), (10, 0, 0), [
            C("heel", (7, 3, 5), (-3.5, -2, -2.5), "foot"),
            C("toe3", (3, 3, 9), (-1.5, -2, 2), "foot"),
            C("toe_side", (2, 2, 7), (2 if o > 0 else -4, -2, 1), "foot"),
            C("toe_side", (2, 2, 7), (-4 if o > 0 else 2, -2, 1), "foot"),
            C("claw3", (1, 2, 3), (-0.5, -2, 11), "claw"),
            C("claw", (1, 1, 3), (2.5 if o > 0 else -3.5, -2, 8), "claw"),
            C("claw", (1, 1, 3), (-3.5 if o > 0 else 2.5, -2, 8), "claw"),
            C("dewclaw", (1, 1, 2), (-4.2 if o > 0 else 3.2, 0, -2), "claw"),
        ])
    return m


class RexPainter(FarPainter):
    def texel(self, part, c, face, i, j, rw, rh):
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py, px = int(nz * c.d), int(ny * c.h), int(nx * c.w)
        side = face in ("east", "west")
        if c.role == "teeth":                       # single teeth of uneven length, nothing between them
            if face in ("top", "bottom"):
                return None
            up = c.key.startswith("teeth_up")
            at = pz if side else px
            if at % 2 or (not side and c.key == "teeth_up"):
                return None
            size = 1 if c.h == 1 else (3 if c.h == 3 and at in (2, 4) else 2 if at != 8 else 1)
            deep = j if up else rh - 1 - j
            return lit(TOOTH, 1.0 - 0.07 * deep) if deep < size else None
        if c.key == "skull" and side:
            if (pz, py) in ((8, 8), (8, 7), (9, 8)):
                return self.eye
            if (pz, py) == (9, 7):
                return (14, 9, 8)
            if 7 <= pz <= 10 and 6 <= py <= 9 or (pz == 11 and 6 <= py <= 7):
                return lit(self.stripe, 0.75)                      # socket in the shadow of the brow
            if py == 0 and pz > 4:
                return lit(self.stripe, 0.8)
            return self.scales(c, "skull", face, nx, ny, nz, part, i, j, rh)
        if c.key == "throat":
            return self.skin("jaw", face, nx, 0.1, nz, *self.world_point(part, c, nx, ny, nz), i, j, c.key, 99)
        if c.role == "cheek" and side:
            col = mix(self.display, self.base, 0.45) if self.male else mix(self.base, self.display, 0.35)
            return lit(col, (0.84 if (i + j) % 3 == 0 else 1.0) * (0.95 + 0.1 * h(i, j)) * (0.85 if j == rh - 1 else 1.0))
        if c.role == "snout" and face not in ("bottom",):
            if side and c.key == "snout_tip" and pz in (1, 2) and py == c.h - 3:
                return (22, 13, 10)                                # nostril
            if side and c.key == "snout" and 1 <= pz <= 4 and 4 <= py <= 7 and not (pz in (1, 4) and py in (4, 7)):
                return lit(mix(self.base, self.stripe, 0.75), 0.95 + 0.1 * h(i, j))   # hollow in front of the eye
            if side and py == 0:
                return lit(mix(self.base, self.belly, 0.35), 0.8)  # soft lip
            col = self.scales(c, "snout", face, nx, ny, nz, part, i, j, rh)
            if self.male and side and py == c.h - 1:
                col = lit(mix(col, self.display, 0.45), 1.0)       # display colour along the ridge of the snout
            return col
        if c.role == "jaw" and side and c.key != "masseter" and py == c.h - 1:
            return lit(self.stripe, 0.85)
        if c.role in ("shin", "foot") and face in ("front", "back", "east", "west"):
            col = super().texel(part, c, face, i, j, rw, rh)
            return lit(col, 0.82) if (j % 2 == 0 and c.role == "foot") or (j + i) % 4 == 0 else col     # scutes
        return super().texel(part, c, face, i, j, rw, rh)

    def scales(self, c, role, face, nx, ny, nz, part, i, j, rh):
        col = self.skin(role, face, nx, ny, nz, *self.world_point(part, c, nx, ny, nz), i, j, c.key, rh)
        return lit(col, 0.86) if (i + 2 * j) % 5 == 0 else col


if __name__ == "__main__":
    far_kit.run(SPECIES, build, RexPainter, PALETTES, work="s66", hip=HIP, argv=sys.argv, fit=1.25)
