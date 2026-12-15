#!/usr/bin/env python3
"""InGen Genes 2.0.54 - Giant tortoise in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Two real kinds, with different shells, no arctic one:
  forest = Aldabra giant tortoise (coast and dunes): high domed shell, dark grey, small nuchal plate;
  desert = Galapagos saddleback (dry lowlands): smaller, shell narrow and raised over the neck, brown.
Both shells are in the same model: cubes named vd_ (dome) and vs_ (saddle) are left transparent on the other race.
Sexes: the male is bigger (GeneAnimal) and has a longer tail (pm_ / pf_ cubes).

  py -3 scripts/pipeline/s26/tortoise_far54.py [--one] [--norender] [--fixpose]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from model_dsl import Model, C          # noqa: E402
import paint as P                        # noqa: E402
from trex_far26 import FarPainter, h, lit, mix, MOUTH   # noqa: E402
import far_kit                           # noqa: E402

HIP = 9.0


def build(hip_y=HIP):
    y = hip_y
    m = Model("giant_tortoise", 0.68, shadow=0.6)
    m.add("body", None, (0, y, 0), (0, 0, 0), [
        C("core", (15, 6, 20), (-7.5, -3, -10), "skin"), C("plastron", (14, 2, 21), (-7, -4.5, -10.5), "plastron")])
    m.add("shell", "body", (0, 0, 0), (0, 0, 0), [
        # Aldabra: wide rim, then a high dome in four steps
        C("vd_rim", (22, 3, 22), (-11, -2.5, -13), "shell"), *[C("vd_flank", (6, 3, 4), (x, -2.2, 9), "shell") for x in (-10.5, 4.5)],
        C("vd_mid", (20, 4, 23), (-10, 0.5, -11.5), "shell"), C("vd_high", (16, 3, 18), (-8, 4.5, -9), "shell"),
        C("vd_top", (10, 1, 12), (-5, 7.5, -6), "shell"), C("vd_nuchal", (3, 1, 2), (-1.5, 3, 11), "shell"),
        # Galapagos saddleback: narrow, flat sides, highest over the neck
        C("vs_rim", (21, 3, 21), (-10.5, -2.5, -12.5), "shell"), C("vs_mid", (19, 4, 21), (-9.5, 0.5, -11.5), "shell"),
        C("vs_high", (14, 2, 14), (-7, 4.5, -7.5), "shell")])
    m.add("saddle", "shell", (0, 2.5, 2), (-15, 0, 0), [
        C("vs_saddle", (16, 5, 9), (-8, -1, 0), "shell"), C("vs_lip", (12, 2, 3), (-6, 2.4, 8.5), "shell")])
    m.add("neck_1", "body", (0, -0.5, 8), (-14, 0, 0), [C("neck_a", (6, 5, 9), (-3, -2.5, -1), "neck")])
    m.add("neck_2", "neck_1", (0, 0, 7), (-38, 0, 0), [C("neck_b", (4, 4, 9), (-2, -2, -1.5), "neck")])
    m.add("head", "neck_2", (0, 0, 6.5), (48, 0, 0), [
        C("gskull", (5, 5, 6), (-2.5, -2.2, -2), "head"),         # closed back of the head
        C("crown", (4, 1, 4), (-2, 2.6, -1), "head"),
        C("beak", (4, 3, 2), (-2, -0.8, 4), "beak")])
    m.add("jaw", "head", (0, -0.8, 3.6), (0, 0, 0), [C("jaw_main", (4, 1, 2), (-2, -1, 0.2), "jaw")])
    m.add("tail_1", "body", (0, -1, -10), (-38, 0, 0), [
        C("pf_tail", (2, 2, 4), (-1, -1, -4), "skin"), C("pm_tail", (3, 3, 4), (-1.5, -1.5, -4), "skin"),
        C("pm_tail_tip", (2, 2, 3), (-1, -1, -6.5), "skin")])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"f{s}_upper", None, (sx * 7.2, y - 0.5, 7.5), (0, 0, 0), [C("f_upper", (5, 5, 6), (-2.5, -4.5, -3), "limb")])
        m.add(f"f{s}_lower", f"f{s}_upper", (0, -3.8, 0), (0, 0, 0), [C("f_lower", (5, 4, 5), (-2.5, -3.7, -2.5), "limb")])
        m.add(f"f{s}_foot", f"f{s}_lower", (0, -3.7, 0), (0, 0, 0), [
            C("f_foot", (6, 1, 6), (-3, -1, -2.8), "limb"), C("f_nails", (5, 1, 1), (-2.5, -1, 3.2), "nails")])
        m.add(f"b{s}_upper", None, (sx * 6.8, y - 0.5, -7), (0, 0, 0), [C("b_upper", (6, 5, 6), (-3, -4.5, -3), "limb")])
        m.add(f"b{s}_lower", f"b{s}_upper", (0, -3.8, 0), (0, 0, 0), [C("b_lower", (5, 4, 5), (-2.5, -3.7, -2.5), "limb")])
        m.add(f"b{s}_foot", f"b{s}_lower", (0, -3.7, 0), (0, 0, 0), [
            C("b_foot", (6, 1, 6), (-3, -1, -2.8), "limb"), C("b_nails", (5, 1, 1), (-2.5, -1, 3.2), "nails")])
    return m


PALETTES = {v: {} for v in ("forest", "desert")}
LOOK = {
    "forest": dict(shell=(86, 84, 80), seam=(46, 46, 46), ring=(112, 108, 100), skin=(104, 100, 94), dark=(68, 66, 64),
                   face=(112, 106, 98), plast=(120, 112, 94)),
    "desert": dict(shell=(104, 84, 58), seam=(54, 44, 34), ring=(138, 114, 78), skin=(116, 104, 84), dark=(76, 68, 56),
                   face=(138, 122, 88), plast=(146, 126, 88)),
}


class TortoisePainter(FarPainter):
    def __init__(self, m, variant, male):
        self.m, self.male, self.variant = m, male, variant
        self.c = LOOK[variant]

    def texel(self, part, c, face, i, j, rw, rh):
        hide = ("vs_" if self.variant == "forest" else "vd_", "pf_" if self.male else "pm_")
        if c.key.startswith(hide):
            return None
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        pz, py, k, role = int(nz * c.d), int(ny * c.h), self.c, c.role
        side, grain = face in ("east", "west"), 0.94 + 0.12 * h(i, j, len(c.key))
        if role == "nails":
            return None if i % 2 and not side else lit((72, 66, 58), grain)
        if role == "plastron":
            return lit(k["plast"], grain * (0.8 if (i + j) % 5 == 0 else 0.92))
        if role == "shell":
            if c.key.endswith("rim") or c.key.endswith("flank"):  # marginal scutes: one seam every 4 px
                u = pz if side else i
                if (u + 1) % 4 == 0:
                    return lit(k["seam"], grain)
                if face == "bottom":
                    return lit(k["seam"], 1.2)
                return lit(mix(k["shell"], k["ring"], 0.35 if py == 0 else 0.1), grain)
            # costal / vertebral scutes: seam, light growth ring, dark centre
            size = 6
            q = int(wz + 301) % size
            du = min(q, size - q)
            if face == "top":
                dv = abs(int(abs(wx)) - 3)
            else:
                dv = 9 if side else abs(int(abs(wx)) - 3)
                if not side:
                    du = 9
            d = min(du, dv)
            if d == 0:
                return lit(mix(k["seam"], k["shell"], 0.25), grain)
            col = mix(k["shell"], k["ring"], 0.45) if d == 1 else mix(k["shell"], k["seam"], 0.22 * h(i, j, 5))
            return lit(col, grain * (1.08 if face == "top" else 0.94))
        if role == "jaw" and face == "top" or role == "beak" and face == "bottom":
            return lit(MOUTH, grain * 0.9)
        # leathery skin
        col = mix(k["skin"], k["dark"], 0.1 + 0.5 * h(int(wx) // 2, int(wy) // 2, int(wz) // 2))
        if role in ("head", "beak", "jaw"):
            col = mix(k["face"], k["dark"], 0.3 * h(i, j, 23))
        if role == "beak":
            col = mix(col, k["dark"], 0.35)
            if face == "front" and py == 2 and i in (0, 3):
                return lit(k["dark"], 0.6)                        # nostrils
            if py == 0:
                col = lit(col, 0.7)                               # short lip line, only on the beak
        if c.key == "gskull" and side:
            if (pz, py) == (4, 3):
                return (14, 12, 12)
            if (pz, py) in ((3, 3), (4, 4), (3, 4), (4, 2)):
                col = mix(col, k["dark"], 0.45)                   # eyelids
            if (pz, py) == (1, 2):
                return lit(k["dark"], 0.8)                        # ear drum
        if role == "neck" and (pz if side else j) % 3 == 0:
            col = lit(col, 0.78)                                  # wrinkles
        if role == "limb":                                        # big overlapping scales
            u, w = (pz if side else i), j
            if (w % 2 == 0 and (u + w // 2) % 3 == 0):
                col = lit(col, 0.72)
            elif h(u // 2, w // 2, 13) > 0.6:
                col = mix(col, k["face"], 0.3)
        if face == "bottom":
            col = lit(col, 0.75)
        return lit(col, grain)


def write_sleep():
    """Plastron on the ground, legs sprawled out from under the shell, neck stretched on the ground."""
    path = far_kit.ASSETS / "animations" / "entity" / "giant_tortoise.animation.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    an = d["animations"]["animation.giant_tortoise.sleep"]
    pose = {"neck_1": (18, 0, 0), "neck_2": (38, 0, 0), "head": (-48, 0, 0), "jaw": (0, 0, 0), "tail_1": (20, 12, 0)}
    for s, sx in (("l", 1), ("r", -1)):
        pose.update({f"f{s}_upper": (-18, 0, sx * 86), f"f{s}_lower": (0, 0, 0), f"f{s}_foot": (0, 0, 0),
                     f"b{s}_upper": (18, 0, sx * 86), f"b{s}_lower": (0, 0, 0), f"b{s}_foot": (0, 0, 0)})
    for b, a in pose.items():
        r = [float(v) for v in a]
        an["bones"][b] = {"rotation": {"0": r, "4": r}}
    an["bones"]["root"] = {"position": {"0": [0.0, 0.0, 0.0], "4": [0.0, 0.0, 0.0]}}
    m, _ = far_kit.fit_ground(build, HIP)
    lo = round(-far_kit.lowest(m, an), 3)
    print("sleep drop", lo)
    an["bones"]["root"]["position"] = {"0": [0.0, lo, 0.0], "4": [0.0, lo, 0.0]}
    path.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    write_sleep()
    far_kit.run("giant_tortoise", build, TortoisePainter, PALETTES, "s54", HIP, sys.argv, fit=1.5, head_zoom=1.3)
