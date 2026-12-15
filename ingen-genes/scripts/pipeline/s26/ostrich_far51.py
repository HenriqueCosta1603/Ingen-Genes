#!/usr/bin/env python3
"""InGen Genes 2.0.51 - Ostrich in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

First of the six living gene-donor animals. Here nothing is guessed about the sexes: adult males are black with white
primaries and tail, females and young are grey-brown; males are bigger (2.1-2.7 m against 1.7-1.9 m, in GeneAnimal).
Races use the real skin colours: forest = pink neck (Masai ostrich), desert = red neck with a white collar (North
African ostrich), arctic = blue-grey neck (Somali ostrich; only the place is invented). Two toes, the inner one with a big nail.

  py -3 scripts/pipeline/s26/ostrich_far51.py [--one] [--norender] [--fixpose]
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


def build(hip_y=30.0):
    m = Model("ostrich", 2.5, shadow=0.6)
    m.add("body", None, (0, hip_y, 0), (-4, 0, 0), [
        *RC("rump", (11, 11, 8), (-5.5, -4, -10), "torso", 2),
        *RC("belly", (14, 14, 13), (-7, -6, -4), "torso", 3),
        *RC("chest", (11, 12, 7), (-5.5, -4.5, 8), "torso", 2),
        C("back_tuft", (8, 1, 10), (-4, 7.6, -2.5), "torso")])
    m.add("neck_1", "body", (0, 2.5, 12.5), (-54, 0, 0), [
        C("neck_base", (7, 7, 4), (-3.5, -3.5, -2), "torso"), C("neck1", (4, 4, 8), (-2, -2, 1), "neck")])
    m.add("neck_2", "neck_1", (0, 0, 8), (-22, 0, 0), [C("neck2", (3, 4, 9), (-1.5, -2, -1.5), "neck")])
    m.add("neck_3", "neck_2", (0, 0, 7), (-6, 0, 0), [C("neck3", (3, 3, 9), (-1.5, -1.5, -1), "neck")])
    # the skull block is deeper than the beak: the slit stops in front of the big eye
    m.add("head", "neck_3", (0, 0, 7.5), (84, 0, 0), [
        C("oskull", (4, 5, 5), (-2, -2, -2), "skull"), C("hair", (2, 1, 4), (-1, 3, -2), "hair"),
        C("beak", (3, 2, 3), (-1.5, -0.5, 3), "beak"), C("beak_tip", (3, 1, 2), (-1.5, -0.5, 6), "beak")])
    m.add("jaw", "head", (0, -0.5, 3), (0, 0, 0), [C("jaw_main", (3, 1, 4), (-1.5, -1, 0), "jawbeak")])
    m.add("tail_1", "body", (0, 3, -9), (-14, 0, 0), [
        C("tail_base", (7, 6, 4), (-3.5, -3, -4), "torso"),
        C("tail_top", (7, 3, 6), (-3.5, 1, -8), "plume"), C("tail_fan", (9, 7, 5), (-4.5, -5, -7), "plume"),
        C("tail_low", (5, 7, 3), (-2.5, -6.5, -9.5), "plume")])
    for s, sx in (("l", 1), ("r", -1)):
        out = lambda w, x: x if sx > 0 else -x - w            # mirror a cube of width w
        m.add(f"{s}_arm", "body", (sx * 6.5, 4, 10), (0, 0, 0), [
            C("wing_up", (2, 8, 11), (out(2, 0), -6, -10), "wing"),
            C("wing_low", (1, 5, 9), (out(1, 0.5), -9.5, -11), "wing"),
            C("primaries", (1, 5, 7), (out(1, 1.2), -7.5, -13), "plume"),
            C("primaries_low", (1, 5, 6), (out(1, 0.8), -10, -15), "plume")])
        m.add(f"{s}_thigh", None, (sx * 4.5, hip_y - 1, 0), (-32, 0, 0), [
            *RC("thigh", (6, 11, 8), (-3, -9, -4), "bare", 1)])
        m.add(f"{s}_shin", f"{s}_thigh", (0, -8, -0.5), (54, 0, 0), [
            C("shin_up", (4, 7, 5), (-2, -6, -2.5), "bare"), C("shin_low", (3, 8, 3), (-1.5, -13, -1.5), "bare")])
        m.add(f"{s}_foot", f"{s}_shin", (0, -12.5, 0), (-32, 0, 0), [
            C("knee", (3, 3, 4), (-1.5, -2, -2), "bare"), C("tarsus", (2, 12, 3), (-1, -12, -1.5), "scute")])
        m.add(f"{s}_toe", f"{s}_foot", (0, -11.5, 0), (10, 0, 0), [
            C("toe_big", (3, 2, 7), (-1.5 if sx < 0 else -1.5, -2, -2), "scute"),
            C("nail", (2, 1, 2), (-1, -2, 5), "claw"),
            C("toe_small", (2, 2, 5), (out(2, 1.2), -2, -1), "scute")])
    return m


PALETTES = {v: {} for v in ("forest", "desert", "arctic")}
# body / body shade / plume / skin / down on the neck / front of the legs and bill
LOOK = {
    ("forest", True): dict(body=(58, 52, 50), shade=(22, 20, 22), plume=(240, 236, 226), skin=(224, 160, 142), down=(206, 170, 150), red=(208, 92, 76)),
    ("forest", False): dict(body=(122, 104, 86), shade=(86, 72, 60), plume=(188, 174, 152), skin=(196, 166, 146), down=(170, 150, 130), red=(166, 136, 116)),
    ("desert", True): dict(body=(64, 53, 46), shade=(26, 22, 22), plume=(244, 238, 222), skin=(216, 112, 88), down=(204, 124, 100), red=(206, 70, 52)),
    ("desert", False): dict(body=(152, 128, 100), shade=(110, 90, 70), plume=(214, 198, 168), skin=(206, 160, 130), down=(184, 156, 128), red=(176, 132, 106)),
    ("arctic", True): dict(body=(52, 55, 64), shade=(18, 20, 26), plume=(240, 242, 244), skin=(124, 146, 166), down=(142, 156, 168), red=(206, 104, 106)),
    ("arctic", False): dict(body=(124, 118, 114), shade=(88, 84, 82), plume=(196, 192, 186), skin=(148, 158, 166), down=(154, 154, 152), red=(150, 138, 134)),
}


class OstrichPainter(FarPainter):
    def __init__(self, m, variant, male):
        self.m, self.male, self.variant = m, male, variant
        self.c = LOOK[(variant, male)]

    def texel(self, part, c, face, i, j, rw, rh):
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py, k = int(nz * c.d), int(ny * c.h), self.c
        side, grain = face in ("east", "west"), 0.93 + 0.12 * h(i, j, len(c.key))
        role = c.role
        if role == "claw":
            return lit((74, 62, 54), 0.9 + 0.2 * ny)
        if role == "torso" or role == "wing":                     # soft loose feathers, darker below
            wx, wy, wz = self.world_point(part, c, nx, ny, nz)
            col = mix(k["body"], k["shade"], 0.05 + 0.75 * h(int(wx) // 2, int(wy) // 2, int(wz) // 2))
            if role == "wing":
                col = mix(col, k["shade"], 0.25)
                if side and py == 0 and c.key == "wing_low" and h(i, 9) > 0.5:
                    return None                                   # ragged lower edge
                if side and (i + j // 2) % 3 == 0:
                    col = lit(col, 0.66)
            elif face not in ("top", "bottom") and (j + int(2 * h(i, 4))) % 3 == 0:
                col = lit(col, 0.84)
            if not self.male and h(i // 2, j, 31) > 0.82:
                col = mix(col, k["plume"], 0.35)                  # pale feather edges of the female
            if face == "bottom":
                col = lit(col, 0.8)
            return lit(col, grain * (1.1 if face == "top" else 1.0))
        if role == "plume":
            if c.key.startswith("primaries") and (face == "back" or side and (pz < int(2.5 * h(py, 3)) or py == 0 and h(i, 8) > 0.5)):
                return None
            if c.key in ("tail_low", "tail_fan") and face in ("east", "west", "back") and py <= int(2 * h(i, 6)):
                return None                                       # drooping tips
            line = (i if c.key.startswith("tail") or face in ("top", "bottom") else j) % 2
            return lit(mix(k["plume"], k["shade"], 0.1), grain * (0.84 if line else 1.03))
        if role == "hair":
            if face != "top" and h(i, j, 3) > 0.5:
                return None
            return lit(mix(k["shade"], k["down"], 0.65), grain)
        if role in ("beak", "jawbeak"):
            if role == "beak" and face == "bottom" or role == "jawbeak" and face == "top":
                return lit(MOUTH, 0.85)
            col = mix(k["red"] if self.male else k["skin"], (150, 132, 104), 0.45)
            if c.key == "beak" and side and (pz, py) == (1, 1):
                return lit(col, 0.45)                             # nostril
            if role == "beak" and py == 0 and face != "top":
                col = lit(col, 0.7)                               # lip line
            return lit(col, grain * (0.92 + 0.14 * ny))
        if c.key == "oskull" and side:
            if pz in (2, 3) and py in (2, 3):
                return (14, 10, 10) if pz == 3 or py == 2 else (112, 70, 40)      # very large dark eye
            if py == 4 and pz in (2, 3):
                return lit(k["shade"], 0.9)                       # lashes
            if (pz, py) == (0, 1):
                return lit(k["skin"], 0.6)                        # ear opening
        if role in ("neck", "skull"):                             # thin down over bare skin
            col = mix(k["skin"], k["down"], 0.3 + 0.5 * h(i, j, 12))
            if role == "neck" and c.key == "neck1":
                if self.male and self.variant == "desert" and pz <= 2:
                    return lit(k["plume"], grain)                 # white collar
                if pz <= 1:
                    col = mix(col, k["body"], 0.5 if h(i, j) > 0.4 else 0.0)
            if (j + i) % 4 == 0:
                col = lit(col, 0.9)
            return lit(col, grain)
        if role == "scute":
            col = mix(k["skin"], (150, 130, 112), 0.35)
            if face == "front" or face == "top":
                col = k["red"]                                    # reddish shields down the front
                if (j if face == "front" else i + j) % 2:
                    col = lit(col, 0.84)
            return lit(col, grain * (0.9 if face != "bottom" else 0.7))
        col = k["skin"]                                           # bare thighs and shins
        if h(int(i) // 2, int(j) // 2, 7) > 0.7:
            col = lit(col, 0.9)
        if c.key.startswith("thigh") and ny > 0.75:
            col = mix(col, k["body"], 0.6)
        return lit(col, grain * (0.86 + 0.16 * ny))


def write_sleep():
    """Sits on the folded legs with the neck laid on the ground, as ostriches do in deep sleep."""
    path = far_kit.ASSETS / "animations" / "entity" / "ostrich.animation.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    an = d["animations"]["animation.ostrich.sleep"]
    pose = {"neck_1": 76, "neck_2": 12, "neck_3": 4, "head": -84, "jaw": 0, "tail_1": 0, "l_arm": 0, "r_arm": 0}
    for s in "lr":
        pose.update({f"{s}_thigh": -43, f"{s}_shin": 101, f"{s}_foot": -136, f"{s}_toe": 78})
    for b, a in pose.items():
        an["bones"][b] = {"rotation": {"0": [float(a), 0.0, 0.0], "4": [float(a), 0.0, 0.0]}}
    an["bones"]["root"] = {"position": {"0": [0.0, 0.0, 0.0], "4": [0.0, 0.0, 0.0]}}
    path.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
    m, _ = far_kit.fit_ground(build, 30.0)
    lo = far_kit.lowest(m, an)
    an["bones"]["root"]["position"] = {"0": [0.0, round(-lo, 3), 0.0], "4": [0.0, round(-lo, 3), 0.0]}
    path.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    write_sleep()
    far_kit.run("ostrich", build, OstrichPainter, PALETTES, "s51", 30.0, sys.argv, fit=1.75, head_zoom=1.9)
