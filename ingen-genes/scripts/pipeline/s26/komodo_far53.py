#!/usr/bin/env python3
"""InGen Genes 2.0.53 - Komodo dragon in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

No subspecies exist. Two real looks, no arctic one: desert = dragon of the Komodo/Rinca savanna (brown);
forest = the colour morph reported from Riung, north coast of Flores (greyish yellow, white-speckled lower limbs).
Sexes are hard to tell apart: the male is bigger (GeneAnimal) and chestnut, the female darker and greenish with small
yellow spots on the neck (Tulsa Zoo). The tongue is yellow, forked, and flicks in the idle animation.

  py -3 scripts/pipeline/s26/komodo_far53.py [--one] [--norender] [--fixpose]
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

HIP = 11.5
OUT = -6.0                               # GeckoLib: -z is forward


def build(hip_y=HIP):
    y = hip_y
    m = Model("komodo_dragon", 0.39, shadow=0.6)
    m.add("body", None, (0, y + 0.5, 0), (-2, 0, 0), [
        *RC("pelvis", (9, 8, 9), (-4.5, -5, -9), "skin", 2),
        *RC("belly", (12, 9, 15), (-6, -6, -1), "skin", 3),
        *RC("shoulder", (10, 9, 8), (-5, -5.5, 13), "skin", 2)])
    m.add("neck_1", "body", (0, 0.5, 20), (-12, 0, 0), [
        *RC("neck", (7, 7, 13), (-3.5, -4, -2), "neck", 1),
        C("fold", (8, 4, 3), (-4, -4.5, 0), "neck"), C("throat", (5, 2, 7), (-2.5, -5, 2), "neck")])
    m.add("head", "neck_1", (0, 0, 10.5), (20, 0, 0), [
        C("kskull", (6, 5, 7), (-3, -3.2, -2), "skull"),          # closed back of the head
        C("pm_jowl", (7, 3, 4), (-3.5, -3.2, -2), "neck"),
        *[C("brow", (1, 1, 3), (x, 1.3, 1.2), "brow") for x in (-2.8, 1.8)],
        C("snout", (5, 3, 6), (-2.5, -1.4, 5), "snout"), C("snout_tip", (4, 2, 4), (-2, -1.2, 10), "snout")])
    m.add("jaw", "head", (0, -1.2, 5), (0, 0, 0), [C("jaw_main", (5, 2, 6), (-2.5, -1.9, 0), "jaw"),
                                                   C("jaw_tip", (4, 1, 3), (-2, -1, 5.6), "jaw")])
    m.add("tongue", "jaw", (0, -0.1, 0), (0, 0, 0), [C("tongue", (3, 1, 8), (-1.5, -0.6, 0.2), "tongue")])
    m.add("tail_1", "body", (0, -0.5, -8), (-8, 0, 0), [*RC("tail1", (8, 7, 13), (-4, -4, -12), "skin", 2)])
    m.add("tail_2", "tail_1", (0, -0.3, -11.5), (-4, 0, 0), [C("tail2", (6, 6, 13), (-3, -3.2, -12), "skin")])
    m.add("tail_3", "tail_2", (0, 0, -11.5), (4, 0, 0), [C("tail3", (4, 5, 13), (-2, -2.8, -12), "skin")])
    m.add("tail_4", "tail_3", (0, 0, -11.5), (6, 0, 0), [
        C("tail4", (3, 4, 13), (-1.5, -2.4, -12), "skin"), C("tail5", (1, 2, 12), (-0.5, -1.6, -23), "skin")])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"f{s}_upper", None, (sx * 4.6, y - 0.8, 16), (0, 0, sx * 44), [*RC("f_upper", (4, 8, 5), (-2, -6.5, -2.5), "limb")])
        m.add(f"f{s}_lower", f"f{s}_upper", (0, -5.5, 0), (0, 0, -sx * 44), [C("f_lower", (3, 7, 4), (-1.5, -6, -2), "shin")])
        m.add(f"f{s}_foot", f"f{s}_lower", (0, -5.75, 0), (0, sx * 10, 0), [
            C("f_foot", (5, 1, 5), (-2.5, -1, -1.5), "foot"), C("f_claws", (5, 1, 2), (-2.5, -1, 3.5), "claws")])
        m.add(f"b{s}_upper", None, (sx * 4.2, y, -4), (0, 0, sx * 44), [*RC("b_upper", (5, 9, 7), (-2.5, -7, -3.5), "limb")])
        m.add(f"b{s}_lower", f"b{s}_upper", (0, -6, 0), (0, 0, -sx * 44), [C("b_lower", (4, 7, 4), (-2, -6, -2), "shin")])
        m.add(f"b{s}_foot", f"b{s}_lower", (0, -6.18, 0), (0, sx * 16, 0), [
            C("b_foot", (5, 1, 6), (-2.5, -1, -2), "foot"), C("b_claws", (5, 1, 2), (-2.5, -1, 4), "claws")])
    return m


PALETTES = {v: {} for v in ("forest", "desert")}
LOOK = {
    ("desert", True): dict(base=(128, 98, 76), dark=(82, 64, 52), belly=(158, 132, 102), head=(134, 112, 92), spot=(98, 76, 60)),
    ("desert", False): dict(base=(96, 94, 76), dark=(58, 60, 50), belly=(138, 130, 98), head=(106, 102, 84), spot=(196, 172, 84)),
    ("forest", True): dict(base=(156, 142, 94), dark=(108, 102, 78), belly=(186, 172, 120), head=(168, 150, 90), spot=(126, 116, 82)),
    ("forest", False): dict(base=(142, 136, 96), dark=(98, 98, 78), belly=(176, 166, 120), head=(154, 144, 92), spot=(204, 184, 104)),
}


class KomodoPainter(FarPainter):
    def __init__(self, m, variant, male):
        self.m, self.male, self.variant = m, male, variant
        self.c = LOOK[(variant, male)]

    def texel(self, part, c, face, i, j, rw, rh):
        if c.key.startswith("pm_") and not self.male:
            return None
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        pz, py, k, role = int(nz * c.d), int(ny * c.h), self.c, c.role
        side, grain = face in ("east", "west"), 0.94 + 0.12 * h(i, j, len(c.key))
        if role == "claws":
            if face == "front" or face == "back" or not side:
                return None if i % 2 else lit((52, 46, 42), grain)
            return lit((52, 46, 42), 0.9)
        if role == "tongue":
            if face in ("top", "bottom") and (i != 1 if pz < 6 else i == 1) or side or face == "back" or face == "front" and i == 1:
                return None                                       # thin, forked at the tip
            return lit((222, 190, 92), grain)
        if role == "jaw" and face == "top":
            return lit(MOUTH, grain)
        if role == "snout" and face == "bottom":
            return lit(MOUTH, 0.85)
        up = ny if face not in ("top", "bottom") else (1.0 if face == "top" else 0.0)
        # beaded skin: two close tones in small groups plus fine bead rows
        col = mix(k["base"], k["dark"], 0.1 + 0.5 * h(int(wx) // 2, int(wy) // 2, int(wz) // 2))
        if role in ("skull", "snout", "jaw", "brow"):
            col = mix(k["head"], k["dark"], 0.05 + 0.3 * h(i, j, 23))
        if role == "brow":
            col = mix(col, k["dark"], 0.35)
        if face == "bottom" or role in ("skin", "neck", "jaw") and up < 0.3 and face != "top":
            col = mix(col, k["belly"], 0.6)
        if role == "neck":
            if face in ("east", "west", "bottom") and (pz + (py // 2)) % 4 == 0:
                col = lit(col, 0.72)                              # loose skin folds
            if not self.male and h(i, j, 41) > 0.9:
                col = mix(col, k["spot"], 0.6)                                   # yellow neck spots of the female
        elif role == "skin" and self.male and h(i, j, 41) > 0.93:
            col = mix(col, k["spot"], 0.6)
        if role in ("shin", "foot"):
            col = mix(col, k["dark"], 0.5)
            if self.variant == "forest" and h(i, j, 19) > 0.8:
                col = mix(col, (206, 200, 178), 0.65)                             # white-speckled lower limbs (Riung)
        if c.key == "kskull" and side:
            if (pz, py) == (5, 3):
                return (18, 14, 12)
            if (pz, py) == (4, 3):
                return (150, 104, 52)                             # brown iris
            if (pz, py) in ((3, 3), (4, 2), (5, 2), (6, 3)):
                col = mix(col, k["dark"], 0.5)
            if (pz, py) in ((1, 2), (1, 1)):
                return lit(k["dark"], 0.55)                       # ear opening
        if role == "snout":
            if side and c.key == "snout_tip" and (pz, py) == (1, 1):
                return lit(k["dark"], 0.65)                        # nostril
            if py == 0 and face != "top":
                col = lit(col, 0.7)                               # one lip line
        if role == "jaw" and py == c.h - 1:
            col = lit(col, 0.95)
        if (i + 2 * j) % 4 == 0:
            col = lit(col, 0.9)
        if face == "bottom":
            col = lit(col, 0.85)
        return lit(col, grain * (1.06 if face == "top" else 0.97))


def write_anims():
    """Sleep: belly on the ground, legs spread. Idle: the tongue flicks twice."""
    path = far_kit.ASSETS / "animations" / "entity" / "komodo_dragon.animation.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    an = d["animations"]["animation.komodo_dragon.sleep"]
    pose = {"neck_1": (14, 0, 0), "head": (-18, 0, 0), "jaw": (0, 0, 0), "tail_1": (9, 8, 0), "tail_2": (5, 16, 0),
            "tail_3": (-4, 22, 0), "tail_4": (-6, 26, 0)}
    for s, sx in (("l", 1), ("r", -1)):
        for f, back in (("f", -14), ("b", 22)):
            pose.update({f"{f}{s}_upper": (back, 0, sx * 38), f"{f}{s}_lower": (0, 0, sx * 38), f"{f}{s}_foot": (0, 0, -sx * 64)})
    for b, a in pose.items():
        r = [float(v) for v in a]
        an["bones"][b] = {"rotation": {"0": r, "4": r}}
    an["bones"]["root"] = {"position": {"0": [0.0, 0.0, 0.0], "4": [0.0, 0.0, 0.0]}}
    m, _ = far_kit.fit_ground(build, HIP)
    lo = round(-far_kit.lowest(m, an), 3)
    an["bones"]["root"]["position"] = {"0": [0.0, lo, 0.0], "4": [0.0, lo, 0.0]}
    out, rest = [0.0, 0.0, OUT], [0.0, 0.0, 0.0]
    d["animations"]["animation.komodo_dragon.idle"]["bones"]["tongue"] = {"position": {
        "0": rest, "0.8": rest, "1": out, "1.25": rest, "1.4": out, "1.7": rest, "4": rest}}
    path.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    write_anims()
    far_kit.run("komodo_dragon", build, KomodoPainter, PALETTES, "s53", HIP, sys.argv, fit=1.15, head_zoom=1.2)
