#!/usr/bin/env python3
"""InGen Genes 2.0.33 - Spinosaurus in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal: long low body, SHORT hind legs and wide flat-clawed feet (Ibrahim et al. 2014), tall skin-covered back
sail, deep fin-like tail with very tall neural spines and long chevrons (Ibrahim et al. 2020), bipedal shoreline
fish hunter (Sereno et al. 2022), narrow crocodile-like snout ending in a wider rosette, fluted crest before the eyes,
strong arms with a big thumb claw.

  py -3 scripts/pipeline/s26/spino_far33.py [--one] [--norender] [--fixpose]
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

# back sail and tail fin: (z start, depth, height); medium panels that step along the curve
SAIL = [(-12, 6, 9), (-6, 6, 15), (0, 8, 20), (8, 9, 22), (17, 7, 19), (24, 6, 13), (30, 5, 7)]
SAIL_Y = 6


def build(hip_y=23.0):
    m = Model("spinosaurus", 4.2, shadow=1.7)
    m.add("body", None, (0, hip_y, 0), (-4, 0, 0), [
        *RC("hips", (14, 14, 16), (-7, -7, -10), "torso", 2),
        *RC("belly", (16, 18, 20), (-8, -11, 5), "torso", 3),
        *RC("chest", (14, 16, 12), (-7, -9, 24), "torso", 2),
        C("belly_keel", (10, 2, 16), (-5, -13, 7), "torso"),
        C("sail_base", (5, 3, 40), (-2.5, 6, -8), "ridge"),
        *[C(f"sail_{i}", (2, hh, d), (-1, SAIL_Y, z), "sail") for i, (z, d, hh) in enumerate(SAIL)],
    ])
    m.add("neck_1", "body", (0, 3, 34), (-36, 0, 0), [
        *RC("neck1", (11, 13, 12), (-5.5, -7, -2), "neck", 2),
        C("throat", (7, 2, 9), (-3.5, -9, -1), "neck"),
    ])
    m.add("neck_2", "neck_1", (0, 0, 9), (-8, 0, 0), [
        *RC("neck2", (9, 11, 12), (-4.5, -6, -2), "neck", 2),
    ])
    m.add("head", "neck_2", (0, 0, 9), (50, 0, 0), [
        C("dskull", (10, 9, 11), (-5, -4, -3), "skull"),
        C("masseter", (10, 5, 8), (-5, -9, -3), "jaw"),       # 2.0.37: closed cheek, the mouth ends here
        C("skull_cap", (8, 1, 9), (-4, 5, -2), "skull"),
        C("brow", (2, 1, 5), (3, 5, 3), "brow"),
        C("brow", (2, 1, 5), (-5, 5, 3), "brow"),
        C("snout", (8, 7, 9), (-4, -4, 8), "snout"),
        C("crest", (2, 3, 7), (-1, 3, 7), "horn"),              # fluted nasal crest in front of the eyes
        C("crest_top", (2, 1, 4), (-1, 6, 7), "horn"),
        C("snout_mid", (6, 4, 9), (-3, -4, 17), "snout"),       # narrow middle
        C("rosette", (7, 5, 6), (-3.5, -5, 26), "snout"),       # wider, lower tip
        C("teeth_up", (8, 2, 8), (-4, -6, 8.5), "teeth"),
        C("teeth_up_mid", (6, 2, 8), (-3, -6, 17.5), "teeth"),
        C("teeth_up_tip", (7, 2, 5), (-3.5, -7, 26.5), "teeth"),
    ])
    m.add("jaw", "head", (0, -4, -2), (1.5, 0, 0), [
        C("jaw_main", (9, 5, 11), (-4.5, -5, -1), "jaw"),
        C("jaw_mid", (5, 4, 15), (-2.5, -4, 10), "jaw"),
        C("jaw_tip", (6, 4, 8), (-3, -4, 25), "jaw"),
        C("teeth_low", (4, 2, 20), (-2, -1, 11), "teeth"),
    ])
    # tail: a paddle - fin above, keel below
    m.add("tail_1", "body", (0, 0, -9), (4, 0, 0), [
        *RC("tail1", (12, 13, 20), (-6, -7, -20), "tail", 2),
        C("fin1", (2, 5, 20), (-1, 6, -20), "fin"),
    ])
    m.add("tail_2", "tail_1", (0, 0, -19), (1, 0, 0), [
        *RC("tail2", (9, 10, 22), (-4.5, -5, -22), "tail", 2),
        C("fin2a", (2, 8, 11), (-1, 5, -11), "fin"),
        C("fin2b", (2, 11, 11), (-1, 5, -22), "fin"),
        C("keel2", (2, 3, 11), (-1, -8, -22), "fin_low"),
    ])
    m.add("tail_3", "tail_2", (0, 0, -21), (0, 0, 0), [
        *RC("tail3", (6, 7, 24), (-3, -3.5, -24), "tail"),
        C("fin3a", (2, 12, 13), (-1, 3.5, -13), "fin"),
        C("fin3b", (2, 11, 11), (-1, 3.5, -24), "fin"),
        C("keel3", (2, 5, 24), (-1, -8.5, -24), "fin_low"),
    ])
    m.add("tail_4", "tail_3", (0, 0, -23), (-1, 0, 0), [
        C("tail4", (4, 4, 22), (-2, -2, -22), "tail"),
        C("fin4a", (2, 9, 11), (-1, 2, -11), "fin"),
        C("fin4b", (2, 6, 9), (-1, 2, -20), "fin"),
        C("keel4", (2, 4, 14), (-1, -6, -14), "fin_low"),
    ])
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_arm", "body", (sx * 7.5, -5, 30), (-20, 0, 0), [
            C("arm_up", (4, 9, 5), (-2, -8.5, -2.5), "arm"),
        ])
        m.add(f"{side}_forearm", f"{side}_arm", (0, -7.5, 0), (-40, 0, 0), [
            C("arm_low", (3, 8, 4), (-1.5, -8, -2), "arm"),
        ])
        inner = -2.5 if sx > 0 else 1.5
        m.add(f"{side}_hand", f"{side}_forearm", (0, -7.5, 0), (35, 0, 0), [
            C("palm", (4, 3, 3), (-2, -3, -1.5), "arm"),
            C("finger", (1, 4, 1), (-2 if sx < 0 else 1, -6, -0.5), "claw"),
            C("finger", (1, 4, 1), (-0.5, -6, -0.5), "claw"),
            C("thumb", (1, 5, 2), (inner, -6.5, 0), "claw"),
        ])
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_thigh", None, (sx * 8, hip_y - 1, 0), (-20, 0, 0), [
            *RC("thigh", (8, 14, 13), (-4, -11, -6.5), "thigh", 2),
        ])
        m.add(f"{side}_shin", f"{side}_thigh", (0, -9.5, -1), (48, 0, 0), [
            *RC("shin", (6, 10, 7), (-3, -9, -3.5), "shin"),
        ])
        m.add(f"{side}_foot", f"{side}_shin", (0, -8, 0), (-32, 0, 0), [
            C("meta", (5, 7, 5), (-2.5, -6.5, -2.5), "foot"),
        ])
        m.add(f"{side}_toe", f"{side}_foot", (0, -6, 0), (8, 0, 0), [
            C("toe_pad", (9, 2, 10), (-4.5, -2, -2), "foot"),     # wide foot, long flat claws, four toes down
            C("claw", (1, 1, 3), (-4.5, -2, 8), "claw"),
            C("claw", (1, 1, 3), (-0.5, -2, 8), "claw"),
            C("claw", (1, 1, 3), (3.5, -2, 8), "claw"),
            C("hallux", (1, 1, 3), (-5.5 if sx > 0 else 4.5, -2, 1), "claw"),
        ])
    return m


# Colours: unknown. The sail is read as a display organ (Sereno et al. 2022: living reptiles with spine-supported sails
# over trunk and tail, i.e. crested chameleons and basilisks, use them for display), so the MALE colour sits on the
# sail, the tail fin and the crest, over a strongly countershaded shoreline-hunter body; the FEMALE keeps them in body
# tones. Regions: forest = dark green-teal river, desert = sandy banks, arctic = cold grey-blue water.
PALETTES = {
    "forest": dict(base=(66, 88, 80), dark=(38, 54, 52), stripe=(24, 34, 36), belly=(188, 180, 148),
                   accent=(110, 124, 84), low=0.42, pattern="blotch"),
    "desert": dict(base=(178, 130, 84), dark=(128, 86, 56), stripe=(88, 54, 36), belly=(232, 212, 170),
                   accent=(204, 160, 98), low=0.56, pattern="band"),
    "arctic": dict(base=(106, 120, 132), dark=(62, 74, 88), stripe=(40, 48, 60), belly=(224, 228, 228),
                   accent=(150, 164, 172), low=0.48, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(display=(196, 84, 58), display2=(206, 74, 44), rim=(240, 186, 84), eye=(240, 190, 50), stripe_k=1.0),
    ("forest", False): dict(grey=(98, 96, 82), display=(100, 100, 82), display2=(106, 100, 82), rim=(128, 120, 96), eye=(180, 140, 60), stripe_k=0.45),
    ("desert", True): dict(display=(190, 70, 44), display2=(190, 62, 36), rim=(248, 220, 150), eye=(246, 200, 50), stripe_k=1.0),
    ("desert", False): dict(grey=(160, 138, 108), display=(150, 114, 82), display2=(150, 116, 84), rim=(182, 152, 116), eye=(196, 150, 60), stripe_k=0.45),
    ("arctic", True): dict(display=(60, 108, 168), display2=(52, 104, 172), rim=(236, 240, 240), eye=(240, 196, 70), stripe_k=0.9),
    ("arctic", False): dict(grey=(134, 136, 136), display=(124, 128, 132), display2=(124, 130, 136), rim=(160, 166, 170), eye=(170, 160, 110), stripe_k=0.4),
}


class SpinoPainter(FarPainter):
    def __init__(self, m, variant, male):
        TF.PALETTES, TF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)
        self.rim = SEX[(variant, male)]["rim"]

    def membrane(self, c, face, i, j, rw, rh, ny, nz):
        """Skin over bony spines: body colour at the base, display colour above, pale rim, a spine every 4 px."""
        z = c.z + nz * c.d
        col = mix(self.dark, self.base, 0.5)
        up = min(1.0, max(0.0, (ny - 0.22) / 0.4))
        col = mix(col, self.display2, up * (0.95 if self.male else 0.5))
        if face == "top" or (c.role == "fin" or c.role == "sail") and j == 0:
            return lit(mix(self.stripe, self.rim, 0.85 if self.male else 0.5), 0.94 + 0.1 * h(i, j))
        if self.male and j in (3, 4) and rh >= 9:
            col = mix(col, self.rim, 0.6)                        # display band below the edge
        f = 0.95 + 0.1 * h(i, j, int(c.z) + 60)
        if int(z + 200) % 4 == 0:
            f *= 0.74                                            # neural spine under the skin
        elif int(z + 200) % 4 == 1:
            f *= 1.08
        return lit(col, f)

    def texel(self, part, c, face, i, j, rw, rh):
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py = int(nz * c.d), int(ny * c.h)
        side = face in ("east", "west")
        if c.key in ("throat", "belly_keel"):                    # underside pieces: plain pale belly skin
            return lit(mix(self.belly, self.base, 0.12 if side else 0.0), 0.92 + 0.12 * h(i, j, 7))
        if c.role in ("sail", "fin"):
            return self.membrane(c, face, i, j, rw, rh, ny, nz)
        if c.role == "fin_low":
            f = 0.8 if int(c.z + nz * c.d + 200) % 4 == 0 else 1.0
            return lit(mix(self.base, self.display2, 0.45 if self.male else 0.15), f * (0.92 + 0.12 * h(i, j)))
        if c.key == "dskull" and side:
            if pz == 7 and py in (5, 6):
                return self.eye
            if pz == 8 and py in (5, 6):
                return (16, 10, 8)
            if (pz == 9 and py == 5) or (6 <= pz <= 8 and py == 4):
                return lit(self.stripe, 0.7)
            if 5 <= pz <= 10 and py == 7:
                return lit(self.stripe, 0.85)
            if self.male and 1 <= pz <= 5 and 2 <= py <= 3:
                return lit(mix(self.base, self.display, 0.65), 0.95 + 0.1 * h(i, j))    # cheek flush
            if py == 0:
                return lit(self.stripe, 0.8)
        if c.role == "snout" and side and (pz, py) == (c.d - 2, c.h - 3):
            if c.key == "snout":
                return (24, 14, 10)                              # nostril far back, as in the real skull
            wx, wy, wz = self.world_point(part, c, nx, ny, nz)
            return self.skin("snout", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
        return super().texel(part, c, face, i, j, rw, rh)


if __name__ == "__main__":
    far_kit.run("spinosaurus", build, SpinoPainter, PALETTES, "s33", 23.0, sys.argv)
