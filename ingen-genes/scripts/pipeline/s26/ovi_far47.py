#!/usr/bin/env python3
"""InGen Genes 2.0.47 - Oviraptor in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal (Mongolia, 1.6-2 m, 33-40 kg): deep, short, toothless parrot-like skull with a horny beak; a crest whose exact
size and shape are unknown (the only skull is crushed) - the famous tall "cassowary" crest belongs to a relative closer to
Citipati, so the crest here is LOW. Feathered arms; short tail ending in a pygostyle, which supports a feather fan. It
brooded its nest, so it is not an "egg thief".

Dimorphism is a GUESS: males get a slightly taller crest ("pm_*"), coloured face and a barred fan; females cryptic.

  py -3 scripts/pipeline/s26/ovi_far47.py [--one] [--norender] [--fixpose]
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

A1, A2, A3 = 64, -128, 40                # folded arm: shoulder, elbow, wrist


def build(hip_y=20.0):
    m = Model("oviraptor", 1.2, shadow=0.5)
    m.add("body", None, (0, hip_y, 0), (-12, 0, 0), [
        *RC("hips", (9, 10, 9), (-4.5, -5, -6), "torso", 2),
        *RC("belly", (10, 11, 8), (-5, -6.5, 2), "torso", 2),
        *RC("chest", (9, 10, 6), (-4.5, -6, 9), "torso", 2),
        C("mantle", (6, 1, 12), (-3, 4.3, -5), "plume")])
    m.add("neck_1", "body", (0, 1, 13), (-46, 0, 0), [
        *RC("neck1", (6, 8, 9), (-3, -4.5, -2), "neck"), C("ruff", (7, 8, 3), (-3.5, -4.6, 1), "plume")])
    m.add("neck_2", "neck_1", (0, 0, 6), (-14, 0, 0), [C("neck2", (4, 6, 9), (-2, -3, -1), "neck")])
    m.add("head", "neck_2", (0, 0, 7), (72, 0, 0), [
        C("skull", (6, 8, 6), (-3, -4, -2), "skull"),            # as deep as skull + jaw: closed cheek
        C("crest_a", (2, 1, 6), (-1, 3.8, -2), "crest"), C("crest_b", (2, 1, 5), (-1, 4.8, -1), "crest"),
        C("pm_crest", (2, 1, 3), (-1, 5.8, 0), "crest"),
        C("beak_up", (4, 4, 3), (-2, -1, 4), "beak"),
        C("beak_tip", (3, 3, 2), (-1.5, -1.4, 7), "beak")])
    m.add("jaw", "head", (0, -1, 3), (0, 0, 0), [
        C("jaw_beak", (3, 3, 4), (-1.5, -2.8, 0), "beak"), C("jaw_tip", (2, 2, 1), (-1, -2.4, 4), "beak")])
    m.add("tail_1", "body", (0, 1, -5), (10, 0, 0), [*RC("tail1", (7, 7, 9), (-3.5, -4, -9), "tail")])
    m.add("tail_2", "tail_1", (0, 0, -8), (4, 0, 0), [C("tail2", (5, 5, 9), (-2.5, -3, -9), "tail")])
    m.add("tail_3", "tail_2", (0, 0, -8), (4, 0, 0), [
        C("tail3", (3, 3, 4), (-1.5, -2, -4), "tail"), C("fan_a", (7, 1, 6), (-3.5, 0, -6), "fan"),
        C("fan_b", (11, 1, 9), (-5.5, -0.1, -14), "fan")])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (sx * 6, 1, 12), (A1, 0, 0), [C("arm_up", (3, 8, 3), (-1.5, -7, -1.5), "arm")])
        m.add(f"{s}_forearm", f"{s}_arm", (0, -6.5, 0), (A2, 0, 0), [C("arm_low", (2, 8, 3), (-1, -8, -1.5), "arm")])
        m.add(f"{s}_secondaries", f"{s}_forearm", (sx * 1.5, 0, 0), (74, 0, 0), [
            C("q_sec", (1, 8, 12), (-0.5, -7, -12), "quill")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -7.5, 0), (A3, 0, 0), [
            C("palm", (2, 3, 2), (-1, -3, -1), "arm"),
            *[C("hclaw", (1, 3, 1), (x, -5.5, -0.5), "claw") for x in (-1.2, 0.2)]])
        m.add(f"{s}_primaries", f"{s}_hand", (sx * 1.8, -0.5, 0), (40, 0, 0), [
            C("q_prim", (1, 5, 11), (-0.5, -3.5, -11), "quill")])
        m.add(f"{s}_thigh", None, (sx * 4.2, hip_y, 0), (-22, 0, 0), [
            *RC("thigh", (6, 11, 9), (-3, -9, -4.5), "thigh", 2)])
        m.add(f"{s}_shin", f"{s}_thigh", (0, -8, -0.5), (48, 0, 0), [C("shin", (3, 11, 4), (-1.5, -10.5, -2), "shin")])
        m.add(f"{s}_foot", f"{s}_shin", (0, -10, 0), (-36, 0, 0), [C("meta", (3, 8, 3), (-1.5, -7.5, -1.5), "foot")])
        m.add(f"{s}_toe", f"{s}_foot", (0, -7, 0), (10, 0, 0), [
            C("toe_pad", (5, 1, 6), (-2.5, -1, -1.5), "foot"),
            *[C("claw", (1, 1, 2), (x, -1, 4), "claw") for x in (-2.5, -0.5, 1.5)]])
    return m


PALETTES = {
    "forest": dict(base=(122, 76, 46), dark=(74, 46, 32), stripe=(46, 30, 24), belly=(206, 176, 130),
                   accent=(158, 104, 58), low=0.36, pattern="blotch"),
    "desert": dict(base=(206, 168, 112), dark=(156, 116, 74), stripe=(112, 78, 50), belly=(244, 228, 194),
                   accent=(224, 188, 134), low=0.50, pattern="band"),
    "arctic": dict(base=(186, 190, 196), dark=(126, 132, 144), stripe=(80, 86, 100), belly=(242, 244, 246),
                   accent=(208, 212, 216), low=0.46, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(crest=(206, 66, 40), wing=(50, 36, 32), bar=(234, 216, 180), eye=(246, 176, 44), stripe_k=0.8,
                           face=(54, 124, 150), beak=(222, 168, 70)),
    ("forest", False): dict(grey=(112, 88, 66), crest=(118, 84, 60), wing=(84, 62, 48), bar=(160, 132, 100), eye=(150, 100, 48),
                            stripe_k=0.45, face=(138, 112, 86), beak=(126, 106, 80)),
    ("desert", True): dict(crest=(46, 128, 150), wing=(70, 50, 40), bar=(248, 236, 208), eye=(252, 222, 84), stripe_k=0.8,
                           face=(214, 104, 54), beak=(92, 78, 70)),
    ("desert", False): dict(grey=(186, 158, 118), crest=(164, 130, 90), wing=(140, 110, 78), bar=(214, 190, 148),
                            eye=(150, 104, 54), stripe_k=0.45, face=(214, 192, 154), beak=(142, 122, 96)),
    ("arctic", True): dict(crest=(126, 72, 156), wing=(64, 70, 88), bar=(244, 246, 250), eye=(240, 180, 60), stripe_k=0.75,
                           face=(112, 92, 164), beak=(72, 74, 84)),
    ("arctic", False): dict(grey=(176, 178, 182), crest=(142, 146, 156), wing=(128, 134, 146), bar=(206, 210, 216),
                            eye=(150, 130, 84), stripe_k=0.4, face=(214, 216, 220), beak=(124, 124, 130)),
}


class OviPainter(RaptorPainter):
    eye_pz, eye_py = 4, 5

    def __init__(self, m, variant, male):
        RF.PALETTES, RF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)

    def texel(self, part, c, face, i, j, rw, rh):
        if c.key.startswith("pf_" if self.male else "pm_"):
            return None
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py, px = int(nz * c.d), int(ny * c.h), int(nx * c.w)
        if c.role == "quill":                                    # feathers along z, one per pixel row, stepped tips
            cut = min({0: 4, 1: 2, 2: 1}.get(py, 0) + (1 if py % 2 else 0), c.d // 3)
            if face == "back" or pz < cut and face != "front":
                return None
            band = pz - cut in ((0, 4, 5) if self.male else (0,))
            col = mix(self.wing, self.bar, 0.85 if band else 0.0)
            col = mix(col, self.base, 0.5) if pz > c.d - 4 else col        # coverts blend into the arm
            return lit(col, (0.82 if py % 2 else 1.04) * (0.95 + 0.1 * h(i, j, c.d)))
        if c.role == "fan":
            mid = abs(nx * c.w - c.w / 2)
            if c.key == "fan_b" and (pz < (mid - 2) * 1.2 or pz > c.d + 1 - mid * 0.9):
                return None                                      # rounded fan
            edge = c.key == "fan_b" and pz - max(0, (mid - 2) * 1.2) < 2
            band = c.key == "fan_b" and 4 <= pz <= 5 and self.male
            col = mix(self.wing, self.bar, 0.85 if edge or band else 0.0)
            if c.key == "fan_a":
                col = mix(col, self.base, 0.4)
            return lit(col, 0.84 if px % 2 else 1.04)
        if c.key == "beak_up" and face in ("east", "west") and (pz, py) == (1, 2):
            return (30, 22, 20)                                  # nostril
        if c.key in ("beak_up", "beak_tip") and py == 0 and face not in ("top", "bottom"):
            return lit(self.beak, 0.55)                          # cutting edge = mouth line
        if c.key == "crest_a":
            return lit(mix(self.dark, self.crest, 0.55), 0.94 + 0.1 * h(i, j))
        return super().texel(part, c, face, i, j, rw, rh)


if __name__ == "__main__":
    far_kit.run("oviraptor", build, OviPainter, PALETTES, "s47", 20.0, sys.argv, fit=True, head_zoom=1.6)
