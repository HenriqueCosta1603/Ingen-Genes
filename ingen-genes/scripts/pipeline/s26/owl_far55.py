#!/usr/bin/env python3
"""InGen Genes 2.0.55 - Great horned owl in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

One species with three real regional races, the northern one included: forest = brown woodland birds, desert = pale sandy
pallescens (deserts of the south-west USA and Mexico), arctic key = whitish subarcticus (northern taiga).
Sexes look alike; the female is bigger (GeneAnimal). The eyelids are cubes kept inside the skull: the animations push
them 1.7 px forward to blink (idle) and to sleep.

  py -3 scripts/pipeline/s26/owl_far55.py [--one] [--norender] [--fixpose]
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

HIP = 7.0


def build(hip_y=HIP):
    y = hip_y
    m = Model("owl", 0.55, shadow=0.25)
    m.add("body", None, (0, y, 0), (-8, 0, 0), [
        *RC("breast", (10, 11, 9), (-5, 1, -4.5), "body", 2), C("belly", (8, 4, 7), (-4, -2, -4), "body")])
    m.add("neck_1", "body", (0, 11, 0), (4, 0, 0), [C("ruff", (9, 3, 8), (-4.5, -0.5, -4), "ruff")])
    m.add("head", "neck_1", (0, 1.8, 0), (4, 0, 0), [
        *RC("oskull", (11, 8, 8), (-5.5, 0, -4), "skull", 1),
        C("disc_l", (5, 7, 1), (0, 0.3, 4), "disc"), C("disc_r", (5, 7, 1), (-5, 0.3, 4), "disc"),
        C("bill", (2, 3, 2), (-1, 1.3, 4.4), "bill")])
    m.add("lids", "head", (0, 0, 0), (0, 0, 0), [C("lid", (3, 3, 1), (x, 3.3, 2.5), "lid") for x in (-4, 1)])
    m.add("jaw", "head", (0, 1.3, 4.4), (0, 0, 0), [C("bill_low", (2, 1, 1), (-1, -0.9, 0), "bill")])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"{s}_tuft", "head", (sx * 4, 7.2, 2), (-14, 0, -sx * 16), [
            C("tuft", (3, 2, 2), (-1.5, -0.5, -1), "tuft"), C("tuft_tip", (2, 3, 1), (-1 + sx * 0.4, 1, -0.5), "tuft")])
        m.add(f"{s}_foldedwing", "body", (sx * 5.4, 10.5, 0.5), (12, 0, sx * 3), [
            C("wing_up", (2, 8, 8), (-1, -7.5, -4.5), "wing"), C("wing_low", (1, 6, 6), (-0.5, -11.5, -4.5), "wing"),
            C("wing_tip", (1, 4, 3), (-0.5, -14, -4.2), "wing")])
        m.add(f"{s}_thigh", None, (sx * 2.6, y, 0), (-14, 0, 0), [C("thigh", (4, 5, 5), (-2, -3.5, -2.5), "leg")])
        m.add(f"{s}_shin", f"{s}_thigh", (0, -3, 0), (22, 0, 0), [C("shin", (3, 3, 3), (-1.5, -2.6, -1.5), "leg")])
        m.add(f"{s}_foot", f"{s}_shin", (0, -2.4, 0), (-8, sx * 8, 0), [C("heel", (3, 1, 3), (-1.5, -1, -1.5), "leg")])
        m.add(f"{s}_toe", f"{s}_foot", (0, -0.4, 0.5), (0, 0, 0), [
            C("toes", (3, 1, 3), (-1.5, -1, 0), "toes"), C("talons", (3, 1, 1), (-1.5, -1, 3), "talons")])
    m.add("tail_1", "body", (0, 1.5, -3.5), (-52, 0, 0), [
        C("tail_fan", (6, 2, 8), (-3, -1, -7), "tail"), C("tail_end", (4, 1, 2), (-2, -0.5, -8.5), "tail")])
    return m


PALETTES = {v: {} for v in ("forest", "desert", "arctic")}
LOOK = {
    "forest": dict(base=(118, 88, 60), dark=(56, 42, 34), light=(196, 168, 128), face=(172, 108, 62), rim=(40, 30, 26)),
    "desert": dict(base=(168, 140, 106), dark=(106, 84, 62), light=(228, 210, 180), face=(202, 158, 110), rim=(84, 64, 48)),
    "arctic": dict(base=(184, 178, 168), dark=(106, 100, 96), light=(240, 238, 232), face=(216, 208, 194), rim=(78, 74, 72)),
}
WHITE, YELLOW = (240, 236, 226), (246, 198, 44)


class OwlPainter(FarPainter):
    def __init__(self, m, variant, male):
        self.m, self.male, self.variant = m, male, variant
        self.c = LOOK[variant]

    def texel(self, part, c, face, i, j, rw, rh):
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        pz, py, k, role = int(nz * c.d), int(ny * c.h), self.c, c.role
        px = int(nx * c.w)
        side, grain = face in ("east", "west"), 0.94 + 0.12 * h(i, j, len(c.key))
        if role == "talons":
            return None if px == 1 and face != "front" and not side else lit((44, 38, 36), grain)
        if role == "bill":
            return lit((62, 58, 58), grain * (0.75 if face == "bottom" else 0.9 + 0.25 * ny))
        if role == "disc":
            a = px if c.key == "disc_l" else c.w - 1 - px         # 0 = next to the bill
            if face != "front":
                return lit(mix(k["rim"], k["base"], 0.6), grain)
            if 1 <= a <= 3 and 3 <= py <= 5:
                if (a, py) == (2, 4):
                    return (12, 10, 10)                           # round pupil in a yellow ring
                return lit(YELLOW, 1.04 if py == 5 else 0.96)
            if py == 6:
                return lit(WHITE if a <= 1 else k["rim"], 0.95)   # pale brow meeting over the bill
            if a == 0:
                return lit(WHITE, grain * 0.94)                   # white whiskers
            if a == 4 or py == 0:
                return lit(k["rim"], grain)
            return lit(k["face"], grain * (0.88 if (a + py) % 2 else 1.04))
        if role == "lid":
            return lit(mix(k["face"], k["light"], 0.4), grain * (0.7 if py == 0 else 1.0))
        if role == "tuft":
            return lit(mix(k["rim"], k["base"], 0.25 if face != "front" else 0.5), grain)
        n = h(int(wx) // 2, int(wy) // 2, int(wz) // 2)
        mott = mix(k["base"], k["dark"], 0.65 * n)                # mottled upper parts
        if h(i, j, 29) > 0.82:
            mott = mix(mott, k["light"], 0.5)
        front = wz > 1.0 if face != "front" else True
        if role == "ruff":
            if face == "front" or side and pz >= 5:
                return lit(WHITE, grain)                          # white throat bib
            return lit(mott, grain)
        if role == "body":
            if face == "back" or not front or face == "top":
                return lit(mott, grain)
            col = mix(k["light"], k["base"], 0.15 + 0.2 * n)
            if j % 2 == 0 and h(i // 2, j, 3) > 0.22:
                col = mix(k["dark"], k["base"], 0.35)             # fine cross bars
            elif c.key.startswith("breast") and wy > 15 and h(i, j, 8) > 0.6:
                col = k["dark"]                                   # blotched upper breast
            return lit(col, grain)
        if role == "wing":
            col = mott
            if c.key != "wing_up" or py < 2:
                col = mix(k["base"], k["light"], 0.35) if (j // 2) % 2 else mix(k["dark"], k["base"], 0.3)
                if side and pz % 2:
                    col = lit(col, 0.86)                          # barred flight feathers
                if side and c.key == "wing_tip" and py == 0 and pz % 2:
                    return None
            elif j % 3 == 0:
                col = lit(col, 0.8)
            return lit(col, grain)
        if role == "tail":
            r = j if face in ("top", "bottom") else pz
            col = mix(k["base"], k["light"], 0.35) if (r // 2) % 2 else mix(k["dark"], k["base"], 0.3)
            return lit(col, grain)
        if role in ("leg", "toes"):                               # feathered down to the claws
            return lit(mix(k["light"], k["base"], 0.15 + 0.3 * h(i, j, 5)), grain * (0.7 if face == "bottom" else 1.0))
        return lit(mott, grain)


SHUT = [0.0, 0.0, -1.7]                                           # GeckoLib: -z is forward


def write_anims():
    """Sleep: crouched on the legs, head low, eyes shut. Idle: two blinks and a slow look around."""
    path = far_kit.ASSETS / "animations" / "entity" / "owl.animation.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    idle, an = d["animations"]["animation.owl.idle"]["bones"], d["animations"]["animation.owl.sleep"]
    open_ = [0.0, 0.0, 0.0]
    idle["lids"] = {"position": {"0": open_, "1.2": open_, "1.26": SHUT, "1.36": SHUT, "1.42": open_, "3.1": open_,
                                 "3.16": SHUT, "3.26": SHUT, "3.32": open_, "4": open_}}
    idle["head"] = {"rotation": {"0": open_, "0.5": open_, "0.8": [0.0, 55.0, 0.0], "1.8": [0.0, 55.0, 0.0],
                                 "2.2": [0.0, -50.0, 0.0], "3.2": [0.0, -50.0, 0.0], "3.6": open_, "4": open_}}
    pose = {"neck_1": (4, 0, 0), "head": (10, 0, 0), "tail_1": (14, 0, 0)}
    for s in "lr":
        pose.update({f"{s}_thigh": (-34, 0, 0), f"{s}_shin": (62, 0, 0), f"{s}_foot": (-28, 0, 0)})
    for b, a in pose.items():
        r = [float(v) for v in a]
        an["bones"][b] = {"rotation": {"0": r, "4": r}}
    an["bones"]["lids"] = {"position": {"0": SHUT, "4": SHUT}}
    an["bones"]["root"] = {"position": {"0": open_, "4": open_}}
    m, _ = far_kit.fit_ground(build, HIP)
    lo = round(-far_kit.lowest(m, an), 3)
    print("sleep drop", lo)
    an["bones"]["root"]["position"] = {"0": [0.0, lo, 0.0], "4": [0.0, lo, 0.0]}
    path.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    write_anims()
    far_kit.run("owl", build, OwlPainter, PALETTES, "s55", HIP, sys.argv, fit=2.0, head_zoom=1.5)
