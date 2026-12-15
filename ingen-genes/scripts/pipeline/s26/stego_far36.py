#!/usr/bin/env python3
"""InGen Genes 2.0.36 - Stegosaurus in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal: ~7-9 m; hind legs much longer than the forelegs, arched back highest at the hips, small low head with a
toothless beak and cheeks, two alternating rows of plates growing up to the hips, throat armoured with small ossicles,
tail carried off the ground with four spikes pointing out and back.

Sexes have different PLATES (Saitta 2015: two plate morphs in S. mjosi, wide-oval ~45% larger in area and tall-narrow,
tentatively male and female; still contested). One geometry holds both: "pm_*" cubes are painted transparent on
females and "pf_*" on males (the entity texture is cutout).

  py -3 scripts/pipeline/s26/stego_far36.py [--one] [--norender] [--fixpose]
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


def plate(n, z, y, side, w, hh):
    """Plate n centred at z, standing on y. Common core + male wings (wide oval) + female tip (tall, narrow)."""
    x = 1.5 if side > 0 else -3.5
    lo, mid = max(2, round(hh * 0.3)), max(2, round(hh * 0.45))
    top = max(2, hh - lo - mid)
    n_w = max(2, w - 2)
    out = [C(f"pc_lo{n}", (2, lo + 1, n_w), (x, y - 1, z - n_w / 2), "plate"),
           C(f"pc_mid{n}", (2, mid, w), (x, y + lo, z - w / 2), "plate"),
           C(f"pc_top{n}", (2, top, max(2, w - 4)), (x, y + lo + mid, z - max(2, w - 4) / 2), "plate")]
    if w >= 5:
        out += [C(f"pm_a{n}", (2, mid, 2), (x, y + lo, z + w / 2), "plate"),
                C(f"pm_b{n}", (2, mid, 2), (x, y + lo, z - w / 2 - 2), "plate"),
                C(f"pm_c{n}", (2, top - 1, 2), (x, y + lo + mid, z + max(2, w - 4) / 2), "plate"),
                C(f"pm_d{n}", (2, top - 1, 2), (x, y + lo + mid, z - max(2, w - 4) / 2 - 2), "plate"),
                C(f"pf_t{n}", (2, max(2, round(hh * 0.28)), max(2, w - 6)),
                  (x, y + hh, z - max(2, w - 6) / 2), "plate")]
    return out


def build(hip_y=28.0):
    m = Model("stegosaurus", 4.3, shadow=1.6)
    m.add("body", None, (0, hip_y, 0), (11, 0, 0), [
        *RC("hips", (17, 21, 17), (-8.5, -10, -11), "torso", 3),
        *RC("belly", (19, 24, 18), (-9.5, -15, 4), "torso", 3),
        *RC("chest", (15, 19, 12), (-7.5, -13, 19), "torso", 3),
        *plate(0, 24, 6, 1, 7, 9), *plate(1, 17, 8, -1, 9, 12), *plate(2, 9, 9, 1, 11, 14),
        *plate(3, 0, 11, -1, 12, 16), *plate(4, -8, 10, 1, 11, 14),
    ])
    m.add("neck_1", "body", (0, -5, 28), (-20, 0, 0), [
        *RC("neck1", (10, 11, 11), (-5, -6, -1), "neck", 2), *plate(5, 5, 4, -1, 5, 6)])
    m.add("neck_2", "neck_1", (0, 0, 9), (-4, 0, 0), [
        *RC("neck2", (8, 9, 10), (-4, -5, -1), "neck"), *plate(6, 4, 3, 1, 4, 4)])
    # the skull is as deep as skull + jaw behind z=4: the mouth slit stops there, well short of the neck
    m.add("head", "neck_2", (0, 0, 8), (16, 0, 0), [
        C("sskull", (7, 8, 7), (-3.5, -5, -2), "skull"),
        C("skull_cap", (5, 1, 6), (-2.5, 3, -1.5), "skull"),
        C("snout", (5, 5, 7), (-2.5, -2, 5), "snout"),
        C("beak", (4, 4, 3), (-2, -2, 12), "beak"),
    ])
    m.add("jaw", "head", (0, -2, 4), (0, 0, 0), [
        C("jaw_main", (5, 3, 8), (-2.5, -3, 0), "jaw"),
        C("jaw_beak", (4, 2, 3), (-2, -2, 8), "beak"),
    ])
    m.add("tail_1", "body", (0, 1, -9), (-4, 0, 0), [
        *RC("tail1", (13, 15, 17), (-6.5, -9, -17), "tail", 2), *plate(7, -8, 5, -1, 9, 11), *plate(8, -15, 4, 1, 7, 8)])
    m.add("tail_2", "tail_1", (0, -1, -16), (-3, 0, 0), [
        *RC("tail2", (9, 10, 18), (-4.5, -5.5, -18), "tail", 2), *plate(9, -6, 4, -1, 6, 6), *plate(10, -13, 4, 1, 4, 5)])
    m.add("tail_3", "tail_2", (0, 0, -17), (-2, 0, 0), [*RC("tail3", (6, 6, 19), (-3, -3, -19), "tail")])
    for side, sx in (("l", 1), ("r", -1)):
        for k, z in enumerate((-9, -15)):
            m.add(f"spike{k}_{side}", "tail_3", (sx * 2, 1.5, z), (-14, sx * 128, 0), [
                C("spike_a", (3, 3, 5), (-1.5, -1.5, 0), "spike"),
                C("spike_b", (2, 2, 5), (-1, -1, 5), "spike"),
                C("spike_c", (1, 1, 3), (-0.5, -0.5, 10), "spike")])
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"f{side}_upper", None, (sx * 7, hip_y - 13, 24), (10, 0, 0), [
            *RC("f_upper", (6, 11, 8), (-3, -8, -4), "thigh")])
        m.add(f"f{side}_lower", f"f{side}_upper", (0, -6.5, 0), (-14, 0, 0), [
            C("f_lower", (5, 7, 5), (-2.5, -6, -2.5), "shin")])
        m.add(f"f{side}_foot", f"f{side}_lower", (0, -5.5, 0), (4, 0, 0), [
            C("f_foot", (6, 3, 7), (-3, -3, -3), "foot"),
            *[C("nail", (2, 2, 1), (x, -3, 4), "nail") for x in (-3, 1)]])
        m.add(f"b{side}_upper", None, (sx * 7.5, hip_y - 3, -2), (-8, 0, 0), [
            *RC("b_upper", (8, 19, 13), (-4, -14, -6.5), "thigh", 2)])
        m.add(f"b{side}_lower", f"b{side}_upper", (0, -12.5, 0), (14, 0, 0), [
            C("b_lower", (6, 10, 7), (-3, -9, -3.5), "shin")])
        m.add(f"b{side}_foot", f"b{side}_lower", (0, -8.6, 0), (-6, 0, 0), [
            C("b_foot", (7, 4, 9), (-3.5, -4, -4), "foot"),
            *[C("nail", (2, 2, 1), (x, -4, 5), "nail") for x in (-3.5, -1, 1.5)]])
    return m


PALETTES = {
    "forest": dict(base=(104, 96, 58), dark=(66, 64, 38), stripe=(44, 44, 28), belly=(186, 168, 118),
                   accent=(148, 128, 66), low=0.36, pattern="blotch"),
    "desert": dict(base=(184, 138, 84), dark=(138, 94, 56), stripe=(104, 66, 40), belly=(232, 210, 162),
                   accent=(210, 168, 104), low=0.48, pattern="band"),
    "arctic": dict(base=(118, 122, 122), dark=(74, 78, 84), stripe=(52, 56, 64), belly=(216, 216, 210),
                   accent=(160, 162, 160), low=0.42, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(display=(176, 84, 40), display2=(190, 80, 38), rim=(226, 164, 74), eye=(226, 160, 50), stripe_k=0.9),
    ("forest", False): dict(grey=(114, 106, 80), display=(112, 102, 70), display2=(108, 98, 66), rim=(134, 122, 86), eye=(146, 108, 56), stripe_k=0.45),
    ("desert", True): dict(display=(170, 58, 38), display2=(176, 54, 36), rim=(240, 190, 112), eye=(232, 172, 60), stripe_k=0.8),
    ("desert", False): dict(grey=(164, 140, 108), display=(156, 118, 80), display2=(150, 112, 76), rim=(184, 148, 108), eye=(156, 116, 60), stripe_k=0.45),
    ("arctic", True): dict(display=(56, 100, 144), display2=(48, 94, 146), rim=(214, 226, 230), eye=(226, 182, 80), stripe_k=0.8),
    ("arctic", False): dict(grey=(138, 138, 134), display=(118, 122, 126), display2=(112, 116, 122), rim=(152, 156, 156), eye=(146, 128, 84), stripe_k=0.4),
}
KERATIN, BEAK = (210, 194, 158), (74, 64, 52)


class StegoPainter(FarPainter):
    def __init__(self, m, variant, male):
        TF.PALETTES, TF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)
        self.rim = SEX[(variant, male)]["rim"]
        self.ptop, self.phalf = {}, {}
        for part in m.parts.values():           # per plate: base/top/half width, so the picture spans its cubes
            for c in part.cubes:
                if c.role == "plate" and not (c.key.startswith("pf" if male else "pm")):
                    n = "".join(ch for ch in c.key if ch.isdigit())
                    a, b = self.ptop.get(n, (99, -99))
                    self.ptop[n] = (min(a, c.y), max(b, c.y + c.h))
                    za, zb = self.phalf.get(n, (99, -99))
                    self.phalf[n] = (min(za, c.z), max(zb, c.z + c.d))

    def plate(self, c, face, i, j, ny, nz):
        if c.key.startswith("pf" if self.male else "pm"):
            return None
        n = "".join(ch for ch in c.key if ch.isdigit())
        (y0, y1), (z0, z1) = self.ptop[n], self.phalf[n]
        t = (c.y + ny * c.h - y0) / (y1 - y0)
        z = abs((c.z + nz * c.d) - (z0 + z1) / 2) / max(1, (z1 - z0) / 2)
        col = mix(mix(self.dark, self.base, 0.5), self.display2, min(1.0, 0.1 + 1.3 * t))
        if t > 0.8 or z > 0.8 or face in ("front", "back", "top"):
            col = mix(col, self.rim, 0.75 if self.male else 0.55)
        f = 0.92 + 0.13 * h(i, j, int(n))
        if int(z * 4 + t * 3) % 3 == 1:
            f *= 0.86                                            # branching vessel grooves under the keratin
        return lit(col, f)

    def texel(self, part, c, face, i, j, rw, rh):
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py = int(nz * c.d), int(ny * c.h)
        side = face in ("east", "west")
        role = c.role
        if role == "plate":
            return self.plate(c, face, i, j, ny, nz)
        if role == "spike":
            k = (c.z + nz * c.d) / 13
            return lit(mix(mix(self.base, KERATIN, 0.7), KERATIN, k * 1.5), (0.86 if pz % 3 == 0 else 1.0) * (0.94 + 0.1 * h(i, j)))
        if role == "nail":
            return lit(KERATIN, 0.75 + 0.15 * ny)
        if role == "beak":
            if c.key == "jaw_beak" and face == "top" or c.key == "beak" and face == "bottom":
                return lit(MOUTH, 0.8)
            if c.key == "beak" and py == 0:
                return lit(BEAK, 0.55)                           # gap between the beak halves
            return lit(mix(BEAK, self.base, 0.2), (0.82 + 0.3 * ny) * (0.94 + 0.1 * h(i, j)))
        if c.key == "sskull":
            if side:
                if pz == 4 and py in (5, 6):
                    return self.eye
                if pz == 5 and py in (5, 6):
                    return (16, 10, 8)
                if pz in (4, 5) and py == 4:
                    return lit(self.stripe, 0.85)
                if 3 <= pz <= 6 and py == 7:
                    return lit(self.stripe, 0.95)
            wx, wy, wz = self.world_point(part, c, nx, ny, nz)
            col = self.skin("jaw", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)     # closed cheek, pale below
            return col
        if role == "snout":
            if c.key == "snout" and side and (pz, py) == (c.d - 2, c.h - 2):
                return (24, 16, 12)
            if side and py == 0 and pz >= 2:                     # one thin lip line, short of the cheek
                return lit(self.stripe, 0.85)
            if face != "bottom":
                wx, wy, wz = self.world_point(part, c, nx, ny, nz)
                return self.skin("snout", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
        if role == "jaw" and face != "top":                      # no second dark row under the lip line
            wx, wy, wz = self.world_point(part, c, nx, ny, nz)
            return self.skin("jaw", face, nx, ny * 0.6, nz, wx, wy, wz, i, j, c.key, rh)
        col = super().texel(part, c, face, i, j, rw, rh)
        if role == "neck" and (face == "bottom" or ny < 0.4) and (i + 2 * (j % 2)) % 4 == 0 and j % 2 == 0:
            return lit(mix(col, KERATIN, 0.6), 1.05)             # gular ossicles: throat chain mail
        return col


if __name__ == "__main__":
    far_kit.run("stegosaurus", build, StegoPainter, PALETTES, "s36", 28.0, sys.argv)
