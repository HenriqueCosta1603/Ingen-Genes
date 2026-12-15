#!/usr/bin/env python3
"""InGen Genes 2.0.34 - Triceratops in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal: ~8-9 m horned herbivore; SOLID bony frill (no windows, unlike most relatives) edged with epoccipitals, two
long brow horns curving forward and a short nose horn, toothless parrot beak, cheek (jugal) horns, barrel body,
pillar legs. Skin: large polygonal feature scales, some with a raised centre, among smaller basement scales.

  py -3 scripts/pipeline/s26/trike_far34.py [--one] [--norender] [--fixpose]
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


def build(hip_y=26.0):
    m = Model("triceratops", 3.5, shadow=1.6)
    m.add("body", None, (0, hip_y, 0), (4, 0, 0), [
        *RC("hips", (18, 18, 15), (-9, -9, -12), "torso", 3),
        *RC("belly", (22, 22, 20), (-11, -12, 1), "torso", 3),
        *RC("chest", (18, 19, 11), (-9, -11, 20), "torso", 3),
        C("back_ridge", (8, 2, 24), (-4, 9, -5), "ridge"),
    ])
    m.add("neck_1", "body", (0, 0, 29), (-4, 0, 0), [
        *RC("neck1", (14, 15, 10), (-7, -8, -1), "neck", 2),
    ])
    head = [
        C("tskull", (12, 11, 12), (-6, -6, -2), "skull"),
        C("skull_cap", (8, 2, 9), (-4, 5, -1), "skull"),
        C("masseter", (11, 4, 11), (-5.5, -10, -2), "jaw"),      # 2.0.37: closed cheek, the mouth ends here
        C("snout", (9, 9, 9), (-4.5, -6, 10), "snout"),
        C("snout_top", (6, 2, 8), (-3, 3, 9), "snout"),
        C("beak", (6, 8, 5), (-3, -7, 18), "beak"),
        C("beak_tip", (4, 6, 2), (-2, -9, 22), "beak"),          # hooked tip over the lower beak
        C("nose_horn", (3, 3, 3), (-1.5, 4, 14.5), "keratin"),
        C("nose_horn_tip", (2, 3, 2), (-1, 7, 15.5), "keratin"),
    ]
    for x in (6, -8):
        head += [C("jugal", (2, 6, 5), (x, -9, 1), "cheek")]
    for x in (7, -9):
        head += [C("epijugal", (2, 2, 3), (x, -10, 1.5), "keratin")]
    m.add("head", "neck_1", (0, 0, 8), (14, 0, 0), head)
    # solid frill: three stepped plates + a medium boss, epoccipitals on the rim
    plate = [
        C("frill_main", (26, 13, 2), (-13, 1, -1), "frill"),
        C("frill_top", (20, 5, 2), (-10, 14, -1), "frill"),
        C("frill_low", (20, 4, 2), (-10, -3, -1), "frill"),
        C("frill_boss", (10, 12, 1), (-5, 3, 1), "frill_mid"),
    ]
    for x in (-8, -3, 1, 6):
        plate.append(C("epi", (2, 2, 2), (x, 19, -1), "epi"))
    for x in (-12.5, 10.5):
        plate.append(C("epi", (2, 2, 2), (x, 14, -1), "epi"))
    for y in (3, 8):
        plate += [C("epi", (2, 2, 2), (13, y, -1), "epi"), C("epi", (2, 2, 2), (-15, y, -1), "epi")]
    m.add("frill", "head", (0, 2, -1), (-48, 0, 0), plate)
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_brow", "head", (sx * 3.7, 5, 6), (-52, sx * 10, 0), [
            C("brow_base", (4, 4, 5), (-2, -2, -1), "keratin"),
            C("brow_mid", (3, 3, 7), (-1.5, -1.5, 4), "keratin"),
        ])
        m.add(f"{side}_brow_tip", f"{side}_brow", (0, 0, 10.5), (18, 0, 0), [
            C("brow_low", (2, 2, 6), (-1, -1, -0.5), "keratin_tip"),
            C("brow_tip", (1, 1, 4), (-0.5, -0.5, 5), "keratin_tip"),
        ])
    m.add("jaw", "head", (0, -6, 0), (0, 0, 0), [
        C("jaw_main", (8, 4, 14), (-4, -4, 0), "jaw"),
        C("jaw_beak", (4, 4, 7), (-2, -4.5, 14), "beak"),
    ])
    m.add("tail_1", "body", (0, 1, -10), (-14, 0, 0), [*RC("tail1", (13, 13, 11), (-6.5, -8, -11), "tail", 2)])
    m.add("tail_2", "tail_1", (0, 0, -10), (-8, 0, 0), [*RC("tail2", (10, 10, 11), (-5, -6, -11), "tail", 2)])
    m.add("tail_3", "tail_2", (0, 0, -10), (2, 0, 0), [*RC("tail3", (7, 7, 11), (-3.5, -4.5, -11), "tail")])
    m.add("tail_4", "tail_3", (0, 0, -10), (6, 0, 0), [C("tail4", (4, 4, 10), (-2, -2.5, -10), "tail")])
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"f{side}_upper", None, (sx * 8.5, hip_y - 7.15, 24), (8, 0, 0), [
            *RC("f_upper", (7, 13, 9), (-3.5, -9, -4.5), "thigh", 2)])
        m.add(f"f{side}_lower", f"f{side}_upper", (0, -8, 0), (-12, 0, 0), [
            C("f_lower", (6, 8, 6), (-3, -7.5, -3), "shin")])
        m.add(f"f{side}_foot", f"f{side}_lower", (0, -7, 0), (4, 0, 0), [
            C("f_foot", (8, 4, 8), (-4, -4, -3.5), "foot"),
            *[C("nail", (2, 2, 1), (x, -4, 4), "nail") for x in (-3.5, -1, 1.5)]])
        m.add(f"b{side}_upper", None, (sx * 8.5, hip_y - 4, -3), (-10, 0, 0), [
            *RC("b_upper", (9, 16, 13), (-4.5, -11, -6.5), "thigh", 2)])
        m.add(f"b{side}_lower", f"b{side}_upper", (0, -10, -0.5), (18, 0, 0), [
            C("b_lower", (7, 9, 8), (-3.5, -8.5, -4), "shin")])
        m.add(f"b{side}_foot", f"b{side}_lower", (0, -8.2, 0), (-8, 0, 0), [
            C("b_foot", (8, 4, 9), (-4, -4, -4), "foot"),
            *[C("nail", (2, 2, 1), (x, -4, 5), "nail") for x in (-3.5, -1, 1.5)]])
    return m


# Colours: unknown, and no skeletal sexual dimorphism is confirmed for Triceratops (the differences known are growth
# and species), so sex is told by COLOUR only, on the organ read as display: the frill. Large open-country herbivore:
# muted countershaded body. MALE = bright frill with a dark rim and two eye-spots; FEMALE = frill in body tones.
PALETTES = {
    "forest": dict(base=(112, 102, 66), dark=(72, 68, 44), stripe=(50, 48, 32), belly=(186, 172, 130),
                   accent=(146, 136, 84), low=0.36, pattern="blotch"),
    "desert": dict(base=(178, 132, 86), dark=(134, 92, 60), stripe=(102, 66, 42), belly=(228, 204, 160),
                   accent=(206, 166, 112), low=0.48, pattern="band"),
    "arctic": dict(base=(124, 124, 122), dark=(80, 82, 86), stripe=(58, 60, 66), belly=(218, 216, 208),
                   accent=(164, 164, 160), low=0.42, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(display=(188, 92, 48), display2=(178, 80, 46), rim=(64, 44, 34), spot=(206, 170, 98), eye=(230, 170, 50), stripe_k=0.8),
    ("forest", False): dict(grey=(122, 112, 86), display=(128, 112, 76), display2=(132, 116, 78), rim=(84, 76, 52), spot=(146, 130, 92), eye=(150, 112, 56), stripe_k=0.4),
    ("desert", True): dict(display=(176, 66, 42), display2=(164, 58, 40), rim=(84, 40, 30), spot=(216, 182, 126), eye=(236, 180, 60), stripe_k=0.7),
    ("desert", False): dict(grey=(164, 140, 108), display=(166, 128, 90), display2=(170, 132, 94), rim=(126, 92, 64), spot=(188, 154, 114), eye=(160, 120, 60), stripe_k=0.4),
    ("arctic", True): dict(display=(60, 104, 140), display2=(48, 100, 146), rim=(34, 42, 56), spot=(236, 236, 228), eye=(224, 180, 70), stripe_k=0.8),
    ("arctic", False): dict(grey=(140, 138, 132), display=(130, 130, 128), display2=(132, 132, 130), rim=(94, 96, 98), spot=(158, 158, 152), eye=(150, 130, 80), stripe_k=0.4),
}
KERATIN, KERATIN_DARK, BEAK = (206, 190, 154), (96, 80, 62), (78, 68, 56)


class TrikePainter(FarPainter):
    def __init__(self, m, variant, male):
        TF.PALETTES, TF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)
        self.rim, self.spot = SEX[(variant, male)]["rim"], SEX[(variant, male)]["spot"]

    def frill(self, c, face, i, j, nx, ny):
        """Front of the frill as one picture over the stepped plates (frill space: x -13..13, y -3..19)."""
        x, y = c.x + nx * c.w, c.y + ny * c.h
        n = 0.92 + 0.14 * h(i, j, int(c.w))
        if face == "back":                                     # back of the shield: plain skin
            return lit(mix(self.dark, self.base, 0.5), n)
        if face != "front":
            return lit(self.rim, n)
        # distance to the rim of an ellipse-like shield
        r = ((x / 13.5) ** 2 + ((y - 7) / 12.5) ** 2) ** 0.5
        if r > 0.9:
            return lit(self.rim, n)
        ds = ((abs(x) - 8) ** 2 + (y - 10) ** 2) ** 0.5        # two eye-spots
        if ds < 1.5:
            return lit(self.rim, n)
        if ds < 3.0:
            return lit(self.spot, n)
        col = mix(self.base, self.display2, min(1.0, max(0.15, (r - 0.1) * 1.9)))
        if int(abs(x) * 0.8 + y * 0.5) % 4 == 0:
            n *= 0.88                                            # vessel grooves of the real bone
        return lit(col, n)

    def texel(self, part, c, face, i, j, rw, rh):
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py = int(nz * c.d), int(ny * c.h)
        side = face in ("east", "west")
        role = c.role
        if role in ("frill", "frill_mid"):
            return self.frill(c, face, i, j, nx, ny)
        if role == "epi":
            return lit(mix(KERATIN, self.rim, 0.25), 0.9 + 0.14 * h(i, j))
        if role in ("keratin", "keratin_tip"):
            t = nz if "brow" in c.key else ny
            col = mix(mix(self.base, KERATIN, 0.75), KERATIN, t)
            if role == "keratin_tip":
                col = mix(KERATIN, KERATIN_DARK, 0.25 + 0.6 * nz if c.key == "brow_low" else 0.95)
            return lit(col, (0.86 if (pz if "brow" in c.key else py) % 3 == 0 else 1.0) * (0.95 + 0.08 * h(i, j)))
        if role == "nail":
            return lit(KERATIN, 0.75 + 0.15 * ny)
        if role == "beak":
            if c.key == "jaw_beak" and face == "top" or c.key != "jaw_beak" and face == "bottom":
                return lit(MOUTH, 0.8)
            if side and c.key == "beak" and (pz, py) in ((1, 5), (2, 5), (1, 4)):
                return (22, 16, 12)                              # big nostril just behind the beak
            return lit(mix(BEAK, self.base, 0.25), (0.82 + 0.3 * ny) * (0.94 + 0.1 * h(i, j)))
        if c.key == "tskull" and side:
            if pz == 7 and py in (6, 7):
                return self.eye
            if pz == 8 and py in (6, 7):
                return (16, 10, 8)
            if (pz == 9 and py == 6) or (6 <= pz <= 8 and py == 5):
                return lit(self.stripe, 0.75)
            if 5 <= pz <= 9 and py == 8:
                return lit(self.stripe, 0.9)
        if role == "snout":                                      # the nostril is on the beak, not on the snout
            wx, wy, wz = self.world_point(part, c, nx, ny, nz)
            if side and c.key == "snout" and py == 0:
                return lit(self.stripe, 0.8)
            return self.skin("snout", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
        col = super().texel(part, c, face, i, j, rw, rh)
        if role in ("torso", "thigh") and face != "bottom" and rh > 3:
            # large feature scales with a raised centre, scattered among the small ones
            ci, cj = i // 5, (j + (i // 5) % 2 * 2) // 5
            if h(ci, cj, int(c.w), 31) > 0.5:
                u, v = i % 5, (j + (i // 5) % 2 * 2) % 5
                if (u, v) == (2, 2):
                    return lit(col, 1.24)
                if abs(u - 2) + abs(v - 2) == 1:
                    return lit(col, 1.1)
                if abs(u - 2) + abs(v - 2) == 2:
                    return lit(col, 0.84)
        return col


if __name__ == "__main__":
    far_kit.run("triceratops", build, TrikePainter, PALETTES, "s34", 26.0, sys.argv)
