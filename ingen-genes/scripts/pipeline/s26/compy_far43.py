#!/usr/bin/env python3
"""InGen Genes 2.0.43 - Compsognathus in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal: two good skeletons, 90 cm (Germany, probably young) and 125 cm (France). Slim biped, long legs, long neck,
small low head, tail longer than the rest of the body. No feathers are preserved with it; its relative Sinosauropteryx
had a coat of short filaments, countershading, a dark eye mask and a banded tail (Smithwick et al. 2017), used here.

Dimorphism is a GUESS: males get a nape tuft and a bigger tail tuft ("pm_*") and stronger colours.

  py -3 scripts/pipeline/s26/compy_far43.py [--one] [--norender] [--fixpose]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from model_dsl import Model, C          # noqa: E402
import paint as P                        # noqa: E402
import raptor_far29 as RF                # noqa: E402
from raptor_far29 import RC, RaptorPainter   # noqa: E402
from trex_far26 import h, lit, mix       # noqa: E402
import far_kit                           # noqa: E402

TAIL_Z = {"tail_1": 0, "tail_2": 10, "tail_3": 22, "tail_4": 34}    # distance of each tail bone from the hips


def build(hip_y=17.0):
    m = Model("compsognathus", 0.55, shadow=0.3)
    m.add("body", None, (0, hip_y, 0), (-8, 0, 0), [
        *RC("hips", (6, 7, 7), (-3, -4, -4), "torso"),
        *RC("belly", (7, 8, 7), (-3.5, -5.5, 2), "torso", 2),
        *RC("chest", (6, 7, 4), (-3, -5, 8.5), "torso"),
        C("mantle", (4, 1, 6), (-2, 2.5, -3.5), "plume"), C("mantle_f", (4, 1, 9), (-2, 1.9, 2.5), "plume"),
    ])
    m.add("neck_1", "body", (0, 0.5, 11.5), (-48, 0, 0), [*RC("neck1", (4, 5, 7), (-2, -3, -1), "neck")])
    m.add("neck_2", "neck_1", (0, 0, 5.5), (-10, 0, 0), [
        C("neck2", (3, 4, 6), (-1.5, -2.5, -1), "neck"), C("pm_nape", (1, 2, 5), (-0.5, 0.8, -0.5), "crest")])
    m.add("head", "neck_2", (0, 0, 4.5), (66, 0, 0), [
        C("skull", (5, 6, 6), (-2.5, -2.5, -2), "skull"),
        C("masseter", (5, 1, 4), (-2.5, -3.5, -2), "jaw"),       # closed cheek, the mouth ends here
        C("pm_tuft", (1, 2, 4), (-0.5, 2, -4), "crest"),
        C("snout", (4, 3, 4), (-2, -2.5, 4), "snout"),
        C("snout_tip", (3, 2, 2), (-1.5, -2.5, 8), "snout"),
        C("teeth_up", (3, 1, 4), (-1.5, -3, 4.5), "teeth"),
    ])
    m.add("jaw", "head", (0, -2.5, 2), (0, 0, 0), [C("jaw_main", (3, 1, 7), (-1.5, -1.2, 0), "jaw")])
    m.add("tail_1", "body", (0, 0.5, -3.5), (8, 0, 0), [*RC("tail1", (5, 5, 11), (-2.5, -3, -11), "tail")])
    m.add("tail_2", "tail_1", (0, 0, -10), (3, 0, 0), [C("tail2", (4, 4, 13), (-2, -2.5, -13), "tail")])
    m.add("tail_3", "tail_2", (0, 0, -12), (1, 0, 0), [C("tail3", (3, 3, 13), (-1.5, -2, -13), "tail")])
    m.add("tail_4", "tail_3", (0, 0, -12), (-3, 0, 0), [
        C("tail4", (2, 2, 13), (-1, -1.5, -13), "tail"), C("pm_brush", (3, 3, 11), (-1.5, -2, -11.5), "tail")])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (sx * 3, -2.5, 10.5), (15, 0, 0), [C("arm_up", (2, 5, 2), (-1, -4.5, -1), "arm")])
        m.add(f"{s}_forearm", f"{s}_arm", (0, -4, 0), (-80, 0, 0), [C("arm_low", (2, 4, 2), (-1, -4, -1), "arm")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -3.8, 0), (30, 0, 0), [
            C("finger", (1, 2, 1), (-1, -2, -0.5), "claw"), C("finger", (1, 2, 1), (0.2, -2, -0.5), "claw")])
        m.add(f"{s}_thigh", None, (sx * 3, hip_y, 0), (-24, 0, 0), [*RC("thigh", (4, 9, 6), (-2, -7, -3), "thigh")])
        m.add(f"{s}_shin", f"{s}_thigh", (0, -6.2, -0.3), (56, 0, 0), [C("shin", (2, 9, 3), (-1, -8.5, -1.5), "shin")])
        m.add(f"{s}_foot", f"{s}_shin", (0, -8, 0), (-44, 0, 0), [C("meta", (2, 6, 2), (-1, -5.5, -1), "foot")])
        m.add(f"{s}_toe", f"{s}_foot", (0, -5, 0), (12, 0, 0), [
            C("toe_pad", (3, 1, 4), (-1.5, -1, -1), "foot"),
            C("claw", (1, 1, 1), (-1.5, -1, 3), "claw"), C("claw", (1, 1, 1), (0.5, -1, 3), "claw")])
    return m


PALETTES = {
    "forest": dict(base=(146, 78, 40), dark=(96, 50, 28), stripe=(58, 32, 22), belly=(228, 204, 164),
                   accent=(184, 112, 56), low=0.40, pattern="blotch"),
    "desert": dict(base=(206, 158, 98), dark=(162, 114, 68), stripe=(120, 78, 46), belly=(246, 232, 198),
                   accent=(226, 184, 122), low=0.56, pattern="band"),
    "arctic": dict(base=(158, 156, 152), dark=(106, 106, 110), stripe=(66, 68, 76), belly=(240, 240, 236),
                   accent=(194, 192, 188), low=0.47, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(crest=(224, 108, 36), wing=(58, 32, 22), bar=(240, 222, 184), eye=(244, 176, 40), stripe_k=0.8),
    ("forest", False): dict(grey=(124, 102, 78), crest=(118, 84, 58), wing=(92, 66, 48), bar=(176, 148, 112), eye=(190, 136, 56), stripe_k=0.4),
    ("desert", True): dict(crest=(206, 78, 40), wing=(104, 58, 34), bar=(250, 236, 204), eye=(246, 196, 54), stripe_k=0.8),
    ("desert", False): dict(grey=(178, 152, 118), crest=(160, 122, 84), wing=(150, 114, 80), bar=(214, 190, 150), eye=(198, 152, 66), stripe_k=0.4),
    ("arctic", True): dict(crest=(54, 92, 142), wing=(48, 50, 60), bar=(246, 246, 244), eye=(236, 186, 76), stripe_k=0.75),
    ("arctic", False): dict(grey=(156, 154, 150), crest=(132, 132, 132), wing=(116, 116, 118), bar=(204, 204, 200), eye=(176, 150, 88), stripe_k=0.35),
}


class CompyPainter(RaptorPainter):
    def __init__(self, m, variant, male):
        RF.PALETTES, RF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)

    def texel(self, part, c, face, i, j, rw, rh):
        if c.key.startswith("pf_" if self.male else "pm_"):
            return None
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        if c.role == "tail":                                     # Sinosauropteryx-like rings, stronger to the tip
            back = TAIL_Z[part] - (c.z + nz * c.d)
            if back > 5:
                pale = int(back) % 6 < 3
                col = mix(self.bar, self.belly, 0.4) if pale else self.wing
                under = super().texel(part, c, face, i, j, rw, rh)
                col = mix(under, col, min(0.9, 0.35 + back / 45) if self.male else min(0.7, 0.25 + back / 60))
                return lit(col, 0.95 + 0.1 * h(i, j, int(back)))
        if c.key == "teeth_up" and face not in ("top", "bottom"):  # one row: tiny teeth, no gum line
            return (236, 228, 206) if i % 2 == 0 else lit(self.mask, 1.2)
        if c.key == "snout_tip" and face in ("east", "west") and (int(nz * c.d), int(ny * c.h)) == (1, 1):
            return (20, 14, 12)                                  # nostril
        if c.role == "snout" and face in ("east", "west") and not (c.key == "snout" and int(nz * c.d) == 0 and int(ny * c.h) == 2):
            return lit(self.snout_skin, 0.92 + 0.14 * h(i, j, c.d))      # the mask only touches the snout base
        if c.key == "jaw_main" and face in ("east", "west"):     # one thin row: skin, the gap above is the lip line
            return lit(mix(self.snout_skin, self.belly, 0.5), 0.95 + 0.1 * h(i, j))
        return super().texel(part, c, face, i, j, rw, rh)


if __name__ == "__main__":
    far_kit.run("compsognathus", build, CompyPainter, PALETTES, "s43", 17.0, sys.argv, fit=True, head_zoom=1.6)
