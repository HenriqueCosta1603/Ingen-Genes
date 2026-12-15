#!/usr/bin/env python3
"""InGen Genes 2.0.52 - Crocodile in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Two real races, no arctic one: desert = Nile crocodile of the savanna rivers (large, olive-bronze, dark cross bands);
forest = West African crocodile of the wooded wetlands (much smaller, brown; size in GeneAnimal.raceScale).
Sexes have the same colours in real life: the male is about 30% bigger (GeneAnimal) and has heavier jowls.
The upper teeth stay visible with the mouth closed and the slit ends in front of the eye.

  py -3 scripts/pipeline/s26/croc_far52.py [--one] [--norender] [--fixpose]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from model_dsl import Model, C          # noqa: E402
import paint as P                        # noqa: E402
from trex_far26 import FarPainter, h, lit, mix, MOUTH, TOOTH   # noqa: E402
from raptor_far29 import RC              # noqa: E402
import far_kit                           # noqa: E402

HIP = 10.0


def build(hip_y=HIP):
    y = hip_y
    m = Model("crocodile", 0.5, shadow=0.8)
    m.add("body", None, (0, y + 0.5, 0), (0, 0, 0), [
        *RC("pelvis", (13, 8, 10), (-6.5, -4.5, -11), "skin", 2),
        *RC("belly", (17, 9, 18), (-8.5, -5.5, -2), "skin", 3),
        *RC("shoulder", (13, 8, 9), (-6.5, -4.5, 14), "skin", 2)])
    # osteoderm keels: long thin strips cut into teeth by the texture, so few cubes give many scutes
    m.add("osteoderms", "body", (0, 3, 0), (0, 0, 0), [
        C("keel_in", (1, 2, 30), (x - 0.5, -0.4, -9), "keel") for x in (-1.6, 1.6)] + [
        C("keel_out", (1, 2, 24), (x - 0.5, -0.5, -6), "keel") for x in (-4.6, 4.6)])
    m.add("neck_1", "body", (0, 0, 22), (0, 0, 0), [
        *RC("neck", (11, 7, 8), (-5.5, -4.5, -2), "skin", 2), C("nuchal", (6, 1, 4), (-3, 2.5, 0), "nuchal")])
    m.add("head", "neck_1", (0, 0, 5), (0, 0, 0), [
        C("skull", (9, 6, 8), (-4.5, -4, -1), "skin"),            # closed back of the head
        C("table", (6, 1, 6), (-3, 2, -0.5), "skin"),
        C("pm_jowl", (11, 4, 5), (-5.5, -4, -1), "skin"),
        *[C("eye", (2, 2, 3), (x, 1.6, 3.4), "eye") for x in (-4, 2)],
        C("snout_a", (7, 3, 7), (-3.5, -1.5, 7), "snout"), C("snout_b", (5, 2, 8), (-2.5, -1.5, 13), "snout"),
        C("snout_tip", (6, 3, 3), (-3, -1.5, 19), "snout"),
        C("teeth_up_a", (7, 1, 7), (-3.5, -2.3, 7), "teeth"), C("teeth_up_b", (6, 1, 8), (-3, -2.3, 14), "teeth")])
    m.add("jaw", "head", (0, -1.5, 7), (0, 0, 0), [
        C("jaw_a", (6, 2, 7), (-3, -2, 0), "jaw"), C("jaw_b", (4, 2, 8), (-2, -2, 6.6), "jaw"),
        C("teeth_low", (4, 1, 13), (-2, -0.4, 1.5), "teeth")])
    m.add("tail_1", "body", (0, -0.5, -10), (-6, 0, 0), [*RC("tail1", (10, 7, 13), (-5, -3.5, -12), "skin", 2)])
    m.add("tail_2", "tail_1", (0, 0, -11.5), (-5, 0, 0), [C("tail2", (7, 7, 13), (-3.5, -3.5, -12), "skin")])
    m.add("tail_3", "tail_2", (0, 0, -11.5), (3, 0, 0), [C("tail3", (4, 6, 13), (-2, -3.2, -12), "skin")])
    m.add("tail_4", "tail_3", (0, 0, -11.5), (5, 0, 0), [
        C("tail4", (2, 5, 11), (-1, -2.8, -10), "skin"), C("tail5", (1, 3, 8), (-0.5, -1.6, -17), "skin"),
        C("crest_end", (1, 3, 15), (-0.5, 1.2, -15), "keel")])
    # two rows of crests that join into one, as in the real tail
    m.add("tailcrest", "tail_1", (0, 3, 0), (0, 0, 0), [
        C("crest_a", (1, 3, 12), (x - 0.5, -0.4, -12), "keel") for x in (-2.8, 2.8)])
    m.parts["tail_2"].cubes += [C("crest_b", (1, 3, 12), (x - 0.5, 2.8, -12), "keel") for x in (-2, 2)]
    m.parts["tail_3"].cubes += [C("crest_c", (1, 4, 12), (-0.5, 2.2, -12), "keel")]
    for s, sx in (("l", 1), ("r", -1)):
        # semi-erect "high walk": the thigh leaves the body sideways, the shin comes back to vertical
        m.add(f"f{s}_upper", None, (sx * 6, y - 0.5, 18), (0, 0, sx * 48), [C("f_upper", (4, 7, 4), (-2, -6, -2), "limb")])
        m.add(f"f{s}_lower", f"f{s}_upper", (0, -5, 0), (0, 0, -sx * 48), [C("f_lower", (3, 6, 3), (-1.5, -5.5, -1.5), "limb")])
        m.add(f"f{s}_foot", f"f{s}_lower", (0, -5, 0), (0, sx * 14, 0), [
            C("f_foot", (5, 1, 5), (-2.5, -1.2, -1.5), "foot"), C("f_claws", (5, 1, 2), (-2.5, -1.2, 3.5), "claws")])
        m.add(f"b{s}_upper", None, (sx * 5.5, y, -5), (0, 0, sx * 48), [C("b_upper", (5, 8, 6), (-2.5, -6.5, -3), "limb")])
        m.add(f"b{s}_lower", f"b{s}_upper", (0, -5.5, 0), (0, 0, -sx * 48), [C("b_lower", (4, 6, 4), (-2, -5.5, -2), "limb")])
        m.add(f"b{s}_foot", f"b{s}_lower", (0, -5.1, 0), (0, sx * 18, 0), [
            C("b_foot", (5, 1, 7), (-2.5, -1.2, -2), "foot"), C("b_claws", (5, 1, 2), (-2.5, -1.2, 5), "claws")])
    return m


PALETTES = {v: {} for v in ("forest", "desert")}
LOOK = {
    "desert": dict(base=(118, 114, 78), dark=(66, 66, 48), band=(48, 50, 40), belly=(214, 204, 152), eye=(206, 190, 84)),
    "forest": dict(base=(112, 86, 60), dark=(66, 50, 38), band=(44, 36, 30), belly=(196, 174, 132), eye=(190, 158, 74)),
}


class CrocPainter(FarPainter):
    def __init__(self, m, variant, male):
        self.m, self.male, self.variant = m, male, variant
        self.c = LOOK[variant]

    def texel(self, part, c, face, i, j, rw, rh):
        if c.key.startswith("pm_") and not self.male:
            return None
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        pz, py, k, role = int(nz * c.d), int(ny * c.h), self.c, c.role
        side, grain = face in ("east", "west"), 0.92 + 0.14 * h(i, j, len(c.key))
        if role == "claws":
            if face in ("front", "back"):
                return None if i % 2 else lit((58, 50, 42), 1.0)
            if side:
                return lit((58, 50, 42), 0.9)
            return None if i % 2 else lit((74, 64, 52), grain)
        if role == "teeth":
            upper = c.key.startswith("teeth_up")
            if face in ("top", "bottom"):
                return None
            n = pz if side else i
            return lit(TOOTH, grain * 0.88) if (n + (0 if upper else 1)) % 3 == 0 else None
        if role == "keel":                                        # saw-tooth outline along z
            top = c.h - 1
            if face == "top":
                return lit(k["dark"], grain) if pz % 3 else None
            if face in ("front", "back"):
                return lit(k["dark"], 0.85) if py < top else None
            if py == top and pz % 3 == 0 or py == top - 1 and c.h > 2 and pz % 3 == 0:
                return None
            return lit(mix(k["base"], k["dark"], 0.55 + 0.15 * py), grain * (0.85 + 0.12 * py))
        if role == "eye":
            if side and py == 0 and pz == 1:
                return (16, 14, 10)                               # slit pupil
            if side and py == 0 or face == "front" and py == 0:
                return lit(k["eye"], 1.0 if side else 0.8)
            return lit(mix(k["base"], k["dark"], 0.5), grain)
        if role == "jaw" and face == "top":
            return lit(MOUTH, grain)
        if role == "snout" and face == "bottom":
            return lit(MOUTH, 0.85)
        if role == "nuchal":
            return lit(k["dark"], grain * (1.1 if (i % 3 != 2 and j % 2 == 0) else 0.75))
        # skin: olive or brown above, dark bands and blotches, plain pale belly, square scale grid
        up = ny if face not in ("top", "bottom") else (1.0 if face == "top" else 0.0)
        if face == "bottom":
            col = k["belly"]
            return lit(col, grain * (0.82 if (i + j) % 3 == 0 else 0.92))
        low = {"jaw": 0.55, "limb": 0.0, "foot": 0.0, "snout": 0.0}.get(role, 0.0 if c.key == "table" else 0.34)
        col = mix(k["base"], k["dark"], 0.15 + 0.35 * h(int(wx) // 2, int(wy) // 2, int(wz) // 2))
        tail = c.key.startswith("tail")
        if role == "skin" and up >= low:
            if tail and int(wz + 400) % 8 < 3:
                col = mix(col, k["band"], 0.75)                   # bands are strongest on the tail
            elif not tail and c.key.split("_")[0] in ("pelvis", "belly", "shoulder", "neck") and \
                    int(wz + 400) % 9 < 3 and h(int(wx) // 2, int(wz) // 3, 5) > 0.35:
                col = mix(col, k["band"], 0.55)
        if role in ("snout", "jaw", "limb", "foot") and h(i, j, 17) > 0.86:
            col = mix(col, k["band"], 0.6)                        # speckles
        if side or face in ("front", "back"):
            if up < low:
                col = mix(k["belly"], k["base"], 0.15 + 0.25 * h(i, j, 9))
            elif up < low + 0.2 and role == "skin":
                col = mix(col, k["belly"], 0.35)
        if role == "snout":
            if c.key == "snout_tip" and face == "top" and pz == 1 and i in (1, 4):
                return (24, 20, 16)                               # nostrils
            if py == 0 and face != "top":
                col = lit(col, 0.72)                              # one lip line
        if role == "skin" and face == "top" and (i % 3 == 0 or j % 3 == 0):
            col = lit(col, 0.86)                                  # square scutes
        elif (i + 2 * j) % 4 == 0:
            col = lit(col, 0.9)
        return lit(col, grain * (1.06 if face == "top" else 0.96))


def write_sleep():
    """Belly on the ground with the legs spread sideways, tail curved."""
    path = far_kit.ASSETS / "animations" / "entity" / "crocodile.animation.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    an = d["animations"]["animation.crocodile.sleep"]
    pose = {"neck_1": (0, 0, 0), "head": (0, 0, 0), "jaw": (0, 0, 0)}
    for s, sx in (("l", SIGN), ("r", -SIGN)):
        for f, back in (("f", -14), ("b", 22)):
            pose.update({f"{f}{s}_upper": (back, 0, sx * 34), f"{f}{s}_lower": (0, 0, sx * 38), f"{f}{s}_foot": (0, 0, -sx * 60)})
    for b, a in pose.items():
        r = [float(v) for v in a]
        an["bones"][b] = {"rotation": {"0": r, "4": r}}
    for n, a in (("tail_1", (5, 6)), ("tail_2", (5, 14)), ("tail_3", (-2, 22)), ("tail_4", (-4, 26))):
        an["bones"][n] = {"rotation": {"0": [float(a[0]), float(a[1]), 0.0], "4": [float(a[0]), float(a[1]), 0.0]}}
    an["bones"]["root"] = {"position": {"0": [0.0, 0.0, 0.0], "4": [0.0, 0.0, 0.0]}}
    m, _ = far_kit.fit_ground(build, HIP)
    lo = round(-far_kit.lowest(m, an), 3)
    an["bones"]["root"]["position"] = {"0": [0.0, lo, 0.0], "4": [0.0, lo, 0.0]}
    path.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")


SIGN = 1
if __name__ == "__main__":
    write_sleep()
    far_kit.run("crocodile", build, CrocPainter, PALETTES, "s52", HIP, sys.argv, fit=1.25, head_zoom=1.2)
