#!/usr/bin/env python3
"""InGen Genes 2.0.56 - Geckos in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Two real species, one for each place the mod spawns them, no arctic one:
  forest = tokay gecko (rainforest): blue-grey with orange spots, big head, wide toe pads, slim banded tail, no eyelids;
  desert = common leopard gecko (dry rocky land): smaller, yellow with black spots, thin toes, fat tail, movable eyelids.
Both are in the same model: cubes named vt_ (tokay) and vl_ (leopard) are left transparent on the other one.
Sexes: the male is bigger (GeneAnimal), with a wider head and a swollen tail base (pm_ cubes).

  py -3 scripts/pipeline/s26/gecko_far56.py [--one] [--norender] [--fixpose]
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
from raptor_far29 import RC              # noqa: E402
import far_kit                           # noqa: E402

HIP = 4.5


def build(hip_y=HIP):
    y = hip_y
    m = Model("gecko", 0.1, shadow=0.15)
    m.add("body", None, (0, y, 0), (-2, 0, 0), [
        *RC("trunk", (9, 5, 12), (-4.5, -2.4, -5), "skin", 2), C("hips", (7, 4, 5), (-3.5, -2, -8), "skin"),
        C("chest", (7, 4, 4), (-3.5, -2, 6), "skin")])
    m.add("neck_1", "body", (0, 0.2, 9), (-8, 0, 0), [C("neck", (6, 4, 5), (-3, -2, -1.5), "skin")])
    m.add("head", "neck_1", (0, 0.2, 3), (12, 0, 0), [
        C("gskull", (8, 4, 6), (-4, -2, -1), "head"),             # closed back of the head
        C("vt_jowl", (9, 3, 4), (-4.5, -2.2, -1.4), "head"), C("pm_jowl", (10, 2, 3), (-5, -2.1, -1), "head"),
        C("snout", (6, 2, 4), (-3, -0.6, 4.5), "snout"), C("snout_tip", (4, 2, 2), (-2, -0.8, 7.6), "snout"),
        C("eye_l", (1, 3, 3), (3.6, -0.4, 1.6), "eye"), C("eye_r", (1, 3, 3), (-4.6, -0.4, 1.6), "eye")])
    for s, sx in (("l", 1), ("r", -1)):                           # eyelids: hidden in the skull, pushed out to shut
        m.add(f"lid_{s}", "head", (0, 0, 0), (0, 0, 0), [C("vl_lid", (1, 3, 3), (2.6 if sx > 0 else -3.6, -0.4, 1.6), "lid")])
    m.add("jaw", "head", (0, -0.6, 4), (0, 0, 0), [C("jaw_main", (6, 1, 4), (-3, -1, 0.3), "jaw"),
                                                   C("jaw_tip", (4, 1, 2), (-2, -0.9, 3.6), "jaw")])
    m.add("tongue", "jaw", (0, 0, 0), (0, 0, 0), [C("tongue", (2, 1, 4), (-1, -0.5, 1), "tongue")])
    m.add("tail_1", "body", (0, 0, -7), (-5, 0, 0), [
        C("vt_tail1", (5, 4, 9), (-2.5, -2, -8), "tail"), C("vl_tail1", (5, 4, 4), (-2.5, -2, -3.5), "tail"),
        C("vl_fat1", (7, 5, 6), (-3.5, -2.6, -8.5), "tail"), C("pm_base", (6, 2, 3), (-3, -2.5, -2.6), "skin")])
    m.add("tail_2", "tail_1", (0, -0.3, -7.5), (-2, 0, 0), [
        C("vt_tail2", (4, 3, 9), (-2, -1.6, -8), "tail"), C("vl_fat2", (6, 4, 5), (-3, -2.1, -5), "tail"),
        C("vl_tail2", (4, 3, 4), (-2, -1.6, -8), "tail")])
    m.add("tail_3", "tail_2", (0, -0.2, -7.5), (4, 0, 0), [
        C("vt_tail3", (3, 2, 8), (-1.5, -1.2, -7), "tail"), C("vt_tail4", (1, 1, 6), (-0.5, -0.8, -12), "tail"),
        C("vl_tail3", (2, 2, 4), (-1, -1.1, -3.5), "tail")])
    for f, z, w in (("f", 7.5, 2), ("b", -5.5, 3)):
        for s, sx in (("l", 1), ("r", -1)):
            m.add(f"{f}{s}_upper", None, (sx * 3.6, y - 0.4, z), (0, 0, sx * 62), [
                C(f"{f}_upper", (w, 5, w), (-w / 2, -4.6, -w / 2), "limb")])
            m.add(f"{f}{s}_lower", f"{f}{s}_upper", (0, -4, 0), (0, 0, -sx * 62), [C(f"{f}_lower", (2, 3, 2), (-1, -2.2, -1), "limb")])
            m.add(f"{f}{s}_foot", f"{f}{s}_lower", (0, -1.65, 0), (0, sx * (20 if f == "f" else 35), 0), [
                C("vt_pad", (5, 1, 5), (-2.5, -0.8, -1.5), "pad"), C("vl_toes", (3, 1, 4), (-1.5, -0.8, -1), "toes")])
    return m


PALETTES = {v: {} for v in ("forest", "desert")}
LOOK = {
    "forest": dict(base=(110, 130, 144), dark=(74, 90, 106), belly=(176, 180, 176), spot=(206, 96, 54), pale=(176, 196, 204),
                   iris=(204, 160, 62)),
    "desert": dict(base=(222, 178, 88), dark=(182, 138, 72), belly=(240, 230, 212), spot=(58, 44, 40), pale=(232, 214, 176),
                   iris=(178, 172, 150)),
}


class GeckoPainter(FarPainter):
    def __init__(self, m, variant, male):
        self.m, self.male, self.variant = m, male, variant
        self.c = LOOK[variant]

    def texel(self, part, c, face, i, j, rw, rh):
        tokay = self.variant == "forest"
        if c.key.startswith("vl_" if tokay else "vt_") or c.key.startswith("pm_") and not self.male:
            return None
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        px, pz, py, k, role = int(nx * c.w), int(nz * c.d), int(ny * c.h), self.c, c.role
        side, grain = face in ("east", "west"), 0.95 + 0.1 * h(i, j, len(c.key))
        if role == "tongue":
            return lit((214, 120, 124), grain)
        if role == "jaw" and face == "top" or role == "snout" and face == "bottom":
            return lit(MOUTH, grain)
        if role == "pad":                                         # five toes ending in wide pads
            if face in ("top", "bottom") and pz >= 2 and px % 2:
                return None
            if face == "front" and px % 2:
                return None
            return lit(mix(k["base"], k["pale"], 0.5 if pz == 4 or face == "front" else 0.1), grain)
        if role == "toes":
            if face in ("top", "bottom") and pz >= 2 and px == 1 or face == "front" and px == 1:
                return None
            return lit(mix(k["pale"], k["dark"], 0.2), grain * (0.75 if pz == 3 or face == "front" else 1.0))
        n = h(int(wx + 40) // 2, int(wy) // 2, int(wz + 40) // 2)
        col = mix(k["base"], k["dark"], 0.35 * n)
        if role == "eye" and side and abs(wx) > 4.1:             # outer face only
            if pz != 1 and py != 1:
                return lit(mix(col, k["pale"], 0.5), grain)       # round eye: the corners are skin
            if pz == 1:
                return (14, 12, 12)                               # vertical slit pupil
            return lit(k["iris"], 1.08 if py == 2 else 0.95)
        if role == "lid":
            return lit(mix(k["base"], k["pale"], 0.5), grain * (0.72 if py == 0 else 1.0))
        if role in ("eye",):
            return lit(mix(col, k["pale"], 0.35), grain)
        low = face == "bottom" or face != "top" and (role in ("head", "jaw", "tail") and py == 0 or role == "skin" and wy < 3.4)
        if role == "jaw":
            return lit(mix(col, k["belly"], 0.75), grain * (0.85 if face == "bottom" else 1.0))
        if low:
            return lit(mix(col, k["belly"], 0.75), grain * (0.82 if face == "bottom" else 1.0))
        # spots on a 2 px grid, shifted on every other row
        u = int((wx if face in ("top", "front", "back") else wy) + 40)
        v = int((wz if face not in ("front", "back") else wy) + 60)
        r = h(u // 2, v // 2, 17 if face == "top" else 31)
        if role == "tail":
            band = int(-wz) // 3 % 2
            if tokay:
                col = mix(col, k["pale"], 0.55) if band else mix(col, k["dark"], 0.5)
            else:
                col = mix(col, k["pale"], 0.75) if band else col
                if r > 0.62 and not band:
                    col = k["spot"]
            return lit(col, grain * (1.05 if face == "top" else 0.95))
        if tokay:
            if (u + v // 2) % 3 == 0 and v % 2 == 0 and h(u, v, 7) > 0.25:
                col = k["spot"] if h(u, v, 9) > 0.3 else k["pale"]   # orange and pale warts in rows
        elif r > (0.7 if role in ("head", "snout", "limb") else 0.6) and h(u, v, 3) > 0.15:
            col = mix(k["spot"], k["base"], 0.12)
        if role == "snout":
            if c.key == "snout_tip" and (face == "front" and py == 1 and px in (0, 3)):
                return lit(k["dark"], 0.5)                        # nostrils
            if py == 0 and face != "top":
                col = lit(mix(k["base"], k["dark"], 0.6), 0.8)    # lip line, ends before the eye
        if c.key == "gskull" and side and (pz, py) == (0, 2):
            return lit(k["dark"], 0.5)                            # ear opening
        return lit(col, grain * (1.05 if face == "top" else 0.95))


def write_anims():
    """Sleep: belly on the ground, legs spread, tail curled, leopard eyelids shut. Idle: tongue flick and blink."""
    path = far_kit.ASSETS / "animations" / "entity" / "gecko.animation.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    idle, an = d["animations"]["animation.gecko.idle"]["bones"], d["animations"]["animation.gecko.sleep"]
    rest, out = [0.0, 0.0, 0.0], [0.0, 0.0, -4.5]                 # GeckoLib: -z is forward
    idle["tongue"] = {"position": {"0": rest, "0.8": rest, "0.95": out, "1.15": out, "1.3": rest, "4": rest}}
    pose = {"neck_1": (8, 0, 0), "head": (-8, 0, 0), "jaw": (0, 0, 0), "tail_1": (5, 14, 0), "tail_2": (3, 30, 0),
            "tail_3": (-3, 38, 0)}
    for s, sx in (("l", 1), ("r", -1)):
        shut = [sx * 1.1, 0.0, 0.0]
        idle[f"lid_{s}"] = {"position": {"0": rest, "2.4": rest, "2.46": shut, "2.6": shut, "2.66": rest, "4": rest}}
        an["bones"][f"lid_{s}"] = {"position": {"0": shut, "4": shut}}
        for f, back in (("f", 0), ("b", 0)):
            pose.update({f"{f}{s}_upper": (back, 0, sx * 24), f"{f}{s}_lower": (0, 0, sx * 10), f"{f}{s}_foot": (0, 0, -sx * 34)})
    for b, a in pose.items():
        r = [float(v) for v in a]
        an["bones"][b] = {"rotation": {"0": r, "4": r}}
    an["bones"]["root"] = {"position": {"0": rest, "4": rest}}
    m, _ = far_kit.fit_ground(build, HIP)
    lo = round(-far_kit.lowest(m, an), 3)
    print("sleep drop", lo)
    an["bones"]["root"]["position"] = {"0": [0.0, lo, 0.0], "4": [0.0, lo, 0.0]}
    path.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    write_anims()
    far_kit.run("gecko", build, GeckoPainter, PALETTES, "s56", HIP, sys.argv, fit=1.15, head_zoom=1.3)
