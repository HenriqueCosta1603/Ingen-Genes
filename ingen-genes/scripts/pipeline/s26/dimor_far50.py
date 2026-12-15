#!/usr/bin/env python3
"""InGen Genes 2.0.50 - Dimorphodon in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal (early pterosaur, ~1 m long, 1.45 m wingspan): big but light skull with large openings, fangs at the front
and tiny teeth behind them (two tooth types: the name), long stiff tail of ~30 vertebrae, strong legs, short metacarpals,
big hand claws, flight finger folded up and back while walking. Tail vane: speculative (never found in this genus).

Dimorphism is a GUESS: males get a banded, puffin-like snout and a bigger vane ("pm_*"). Same wing system as the
Pteranodon (ptero_far39.py). This file also writes all 17 animations (the skeleton is new).

  py -3 scripts/pipeline/s26/dimor_far50.py [--one] [--norender] [--fixpose]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from model_dsl import Model, C          # noqa: E402
import blender_audit as BA               # noqa: E402
import paint as P                        # noqa: E402
import ptero_far39 as PT                 # noqa: E402
from ptero_far39 import FOLD, anim, rx, sn, step   # noqa: E402
from trex_far26 import h, lit, mix, MOUTH   # noqa: E402
from raptor_far29 import RC              # noqa: E402
import far_kit as K                      # noqa: E402

SID, WORK = "dimorphodon", "s50"
BODY, W1, W2, W3, W4, W5 = -10, 24, -24, 10, 128, -6       # rest joint angles (x axis)
L1, L2, L3 = -8, 46, -28


def build(hip_y=20.5):
    m = Model(SID, 0.65, shadow=0.35)
    m.bone_scale = {f"{k}_{s}": (1, 1, v) for k, v in FOLD.items() for s in "lr"}
    m.add("body", None, (0, hip_y, 0), (BODY, 0, 0), [
        *RC("pelvis", (6, 6, 7), (-3, -4, -4), "torso"),
        *RC("chest", (8, 8, 9), (-4, -5, 2.5), "torso", 2)])
    m.add("tail", "body", (0, 0, -3.5), (8, 0, 0), [C("tail_a", (3, 3, 8), (-1.5, -2, -8), "tail")])
    m.add("tail_2", "tail", (0, -0.5, -7.5), (2, 0, 0), [C("tail_b", (2, 2, 13), (-1, -1, -13), "tail")])
    m.add("tail_3", "tail_2", (0, 0, -12.5), (2, 0, 0), [
        C("tail_c", (1, 1, 14), (-0.5, -0.5, -14), "tail"),
        C("pm_vane", (1, 7, 7), (-0.4, -3.5, -17), "vane"), C("pf_vane", (1, 5, 5), (-0.4, -2.5, -16), "vane")])
    m.add("neck", "body", (0, 0.5, 10), (-40, 0, 0), [*RC("neck1", (5, 6, 7), (-2.5, -3.5, -2), "neck")])
    m.add("neck_2", "neck", (0, 0, 4.5), (15, 0, 0), [C("neck2", (4, 5, 6), (-2, -2.5, -1), "neck")])
    # skull block as deep as skull + jaw: the mouth slit stops in front of the eye
    m.add("head", "neck_2", (0, 0, 4), (45, 0, 0), [
        C("dskull", (5, 8, 6), (-2.5, -4.5, -2), "skull"),
        C("snout", (4, 7, 6), (-2, -2.5, 4), "bill"),
        C("snout_tip", (3, 5, 4), (-1.5, -2.5, 10), "bill"),
        C("fangs_up", (3, 2, 4), (-1.5, -4.5, 9.8), "teeth")])
    m.add("jaw", "head", (0, -2.5, 4), (0, 0, 0), [
        C("jaw_main", (3, 2, 6), (-1.5, -2, 0), "jawbill"), C("jaw_tip", (2, 2, 4), (-1, -2, 6), "jawbill")])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"wing_{s}_1", "body", (sx * 4.5, 0.5, 9), (W1, 0, 0), [C("humerus", (3, 9, 4), (-1.5, -8, -2), "arm")])
        m.add(f"mem_1_{s}", f"wing_{s}_1", (0, 0, -1), (0, 0, 0), [C("m1", (1, 9, 14), (-0.5, -8.5, -14), "membrane")])
        m.add(f"wing_{s}_2", f"wing_{s}_1", (0, -7.5, 0), (W2, 0, 0), [C("forearm", (2, 12, 3), (-1, -11.5, -1.5), "arm")])
        m.add(f"mem_2_{s}", f"wing_{s}_2", (0, 0, -1), (0, 0, 0), [C("m2", (1, 12, 13), (-0.5, -11, -13), "membrane")])
        m.add(f"wing_{s}_3", f"wing_{s}_2", (0, -11, 0), (W3, 0, 0), [
            C("palm", (3, 4, 3), (-1.5, -3.5, -1.5), "arm"),
            *[C("finger", (1, 1, 3), (x, -3.5, 1), "claw") for x in (-1.5, 0.5)]])
        m.add(f"mem_3_{s}", f"wing_{s}_3", (0, 0, -0.5), (0, 0, 0), [C("m3", (1, 4, 12), (-0.5, -3.5, -12), "membrane")])
        m.add(f"wing_{s}_4", f"wing_{s}_3", (sx * 0.6, -2, -0.5), (W4, 0, 0), [C("phalanx1", (2, 17, 2), (-1, -16, -1), "arm")])
        m.add(f"mem_4_{s}", f"wing_{s}_4", (0, 0, -0.5), (0, 0, 0), [
            C("m4a", (1, 8, 11), (-0.5, -8, -11), "membrane"), C("m4b", (1, 8, 9), (-0.5, -16, -9), "membrane")])
        m.add(f"wing_{s}_5", f"wing_{s}_4", (0, -16, 0), (W5, 0, 0), [C("phalanx2", (1, 16, 1), (-0.5, -16, -0.5), "arm")])
        m.add(f"mem_5_{s}", f"wing_{s}_5", (0, 0, 0), (0, 0, 0), [
            C("m5a", (1, 8, 7), (-0.5, -8, -7), "membrane"), C("m5b", (1, 7, 4), (-0.5, -15, -4), "membrane")])
        m.add(f"{s}_leg", "body", (sx * 3.2, -2.1, 0), (L1, 0, 0), [C("thigh", (3, 9, 5), (-1.5, -8, -2.5), "thigh")])
        m.add(f"{s}_leg_shin", f"{s}_leg", (0, -7.5, 0), (L2, 0, 0), [C("shin", (2, 12, 2), (-1, -11, -1), "shin")])
        m.add(f"{s}_leg_foot", f"{s}_leg_shin", (0, -10.6, 0), (L3, 0, 0), [
            C("foot", (3, 1, 5), (-1.5, -1, -1), "foot"), *[C("toe", (1, 1, 1), (x, -1, 4), "claw") for x in (-1.5, 0.5)]])
    return m


# ------------------------------------------------------------------ animations (deltas on the rest pose)
def keyed(length, bones, loop=True):
    """bones: {bone: {time: (x, y, z)}}; membranes stay folded in the loops, triggered ones keep the main controller's."""
    an = anim(length, {}, loop=loop, scale=FOLD if loop else None)
    for b, ks in bones.items():
        chan, name = ("position", "root") if b == "root" else ("rotation", b)
        an["bones"].setdefault(name, {})[chan] = {f"{t:g}": [float(v) for v in ks[t]] for t in sorted(ks)}
    return an


def animations():
    out = {}
    out["idle"] = anim(4.0, {
        "body": rx(lambda t: sn(t, 0.6)), "neck": rx(lambda t: sn(t, 1.5, 0.1)), "jaw": rx(lambda t: 1 + sn(t, 1)),
        "head": {"rotation": lambda t: (sn(t, -1.2, 0.1), sn(t, 9), 0)}, "tail": {"rotation": lambda t: (0, sn(t, 4), 0)},
        "tail_3": {"rotation": lambda t: (0, sn(t, 3, -0.15), 0)}, **{f"wing_{s}_4": rx(lambda t: sn(t, 1)) for s in "lr"}})
    out["walk"], out["run"], out["stalk"] = step(1.1, 14, 24), step(0.62, 22, 32), step(1.7, 10, 18)
    for k, yaw in (("walk", 5), ("run", 7), ("stalk", 3)):
        ln = out[k]["animation_length"]
        out[k]["bones"]["tail"] = {"rotation": PT.channel(ln, lambda t, yaw=yaw: (0, sn(t, yaw), 0))}
    ln = out["stalk"]["animation_length"]
    out["stalk"]["bones"]["neck"] = {"rotation": {"0": [26, 0, 0], f"{ln:g}": [26, 0, 0]}}
    out["stalk"]["bones"]["head"] = {"rotation": {"0": [-24, 0, 0], f"{ln:g}": [-24, 0, 0]}}
    out["attack"] = keyed(0.7, {"neck": {0: (0, 0, 0), .2: (-12, 0, 0), .35: (34, 0, 0), .7: (0, 0, 0)},
                                "head": {0: (0, 0, 0), .2: (4, 0, 0), .35: (-26, 0, 0), .7: (0, 0, 0)},
                                "jaw": {0: (0, 0, 0), .2: (30, 0, 0), .37: (0, 0, 0), .7: (0, 0, 0)}}, loop=False)

    def lying(length, neck, head):
        b = {"body": rx(lambda t: 4 + sn(t, 0.6)), "neck": rx(lambda t: neck + sn(t, 0.8)), "head": rx(lambda t: head),
             "tail": rx(lambda t: 0)}
        for s in "lr":                                        # target local angle minus rest angle
            for bone, a in ((f"wing_{s}_1", 74 - W1), (f"wing_{s}_2", -146 - W2), (f"wing_{s}_3", 12 - W3),
                            (f"wing_{s}_4", 165 - W4), (f"{s}_leg", -70 - L1), (f"{s}_leg_shin", 158 - L2),
                            (f"{s}_leg_foot", -82 - L3)):
                b[bone] = rx(lambda t, a=a: a)
        return anim(length, b)
    out["sleep"], out["rest"] = lying(4.0, 40, -42), lying(6.0, 8, -10)

    f = {"body": {"rotation": lambda t: (-BODY + sn(t, 1.2, 0.2), 0, 0), "position": lambda t: (0, sn(t, -0.9), 0)},
         "neck": rx(lambda t: 28 + sn(t, -1, 0.2)), "head": rx(lambda t: -40), "tail": rx(lambda t: -6 + sn(t, 3, -0.2)),
         "tail_2": rx(lambda t: sn(t, 3, -0.3))}
    for s, sx in (("l", -1), ("r", 1)):
        f[f"wing_{s}_1"] = {"rotation": lambda t, sx=sx: (-W1 - 4, 0, sx * (94 + sn(t, 22)))}
        f[f"wing_{s}_2"] = {"rotation": lambda t, sx=sx: (-W2 - 10, 0, sx * sn(t, 6, -0.08))}
        f[f"wing_{s}_3"] = {"rotation": lambda t, sx=sx: (-W3 + 8, 0, sx * sn(t, 6, -0.14))}
        f[f"wing_{s}_4"] = {"rotation": lambda t, sx=sx: (-W4 + 18, 0, sx * sn(t, 11, -0.22))}
        f[f"wing_{s}_5"] = {"rotation": lambda t, sx=sx: (14, 0, sx * sn(t, 9, -0.3))}
        f[f"{s}_leg"] = rx(lambda t: 84 + sn(t, 2))
        f[f"{s}_leg_shin"] = rx(lambda t: -36)
        f[f"{s}_leg_foot"] = rx(lambda t: 58)
    out["fly"] = anim(0.8, f, scale={k: 1.0 for k in FOLD}, n=12)

    out["sniff"] = keyed(2.0, {"neck": {0: (44, 0, 0), 1: (48, 0, 0), 2: (44, 0, 0)},
                               "head": {0: (-14, 0, 0), .5: (-10, 8, 0), 1: (-14, 0, 0), 1.5: (-10, -8, 0), 2: (-14, 0, 0)}})
    out["eat"] = keyed(2.0, {"neck": {0: (72, 0, 0), 1: (76, 0, 0), 2: (72, 0, 0)},
                             "head": {0: (-16, 0, 0), .5: (-12, 5, 0), 1.5: (-12, -5, 0), 2: (-16, 0, 0)},
                             "jaw": {k / 4: (16 if k % 2 else 0, 0, 0) for k in range(9)}})
    out["drink"] = keyed(2.4, {"neck": {0: (74, 0, 0), .9: (76, 0, 0), 1.2: (24, 0, 0), 1.6: (24, 0, 0), 2: (74, 0, 0), 2.4: (74, 0, 0)},
                               "head": {0: (-14, 0, 0), .9: (-14, 0, 0), 1.2: (-45, 0, 0), 1.6: (-45, 0, 0), 2: (-14, 0, 0), 2.4: (-14, 0, 0)},
                               "jaw": {0: (5, 0, 0), .4: (0, 0, 0), .8: (5, 0, 0), 1.2: (0, 0, 0), 2.4: (5, 0, 0)}})
    out["rub"] = keyed(2.4, {"neck": {0: (10, 0, 0), .6: (16, 30, 0), 1.2: (10, 0, 0), 1.8: (16, -30, 0), 2.4: (10, 0, 0)},
                             "head": {0: (0, 0, 0), .6: (0, 30, 18), 1.2: (0, 0, 0), 1.8: (0, -30, -18), 2.4: (0, 0, 0)},
                             "tail": {0: (0, 8, 0), 1.2: (0, -8, 0), 2.4: (0, 8, 0)}})
    out["display"] = keyed(2.0, {"neck": {0: (-8, 0, 0), 1: (-14, 0, 0), 2: (-8, 0, 0)},
                                 "head": {0: (-6, -14, 0), 1: (-10, 14, 0), 2: (-6, -14, 0)},
                                 "jaw": {0: (12, 0, 0), .5: (26, 0, 0), 1: (12, 0, 0), 1.5: (26, 0, 0), 2: (12, 0, 0)},
                                 "tail": {0: (10, 10, 0), 1: (10, -10, 0), 2: (10, 10, 0)}})
    out["alert"] = keyed(4.0, {"neck": {0: (-10, 0, 0), 4: (-10, 0, 0)},
                               "head": {0: (0, 0, 0), .8: (0, -35, 0), 1.8: (0, -35, 0), 2.6: (0, 35, 0), 3.6: (0, 35, 0), 4: (0, 0, 0)}})
    out["play"] = keyed(1.2, {"root": {0: (0, 0, 0), .35: (0, 4, 0), .55: (0, 0, 0), .7: (0, 2.5, 0), .85: (0, 0, 0), 1.2: (0, 0, 0)},
                              "head": {0: (0, 0, 0), .3: (0, 22, 0), .6: (0, -22, 0), .9: (0, 10, 0), 1.2: (0, 0, 0)},
                              "tail": {0: (0, 0, 0), .3: (4, 22, 0), .6: (4, -22, 0), 1.2: (0, 0, 0)}}, loop=False)
    out["call"] = keyed(2.0, {"neck": {0: (0, 0, 0), .4: (-12, 0, 0), 1.5: (-12, 0, 0), 2: (0, 0, 0)},
                              "head": {0: (0, 0, 0), .4: (-22, 0, 0), 1.5: (-22, 0, 0), 2: (0, 0, 0)},
                              "jaw": {0: (0, 0, 0), .5: (32, 0, 0), 1.4: (30, 0, 0), 1.7: (0, 0, 0), 2: (0, 0, 0)}}, loop=False)
    out["headbutt"] = keyed(0.9, {"neck": {0: (0, 0, 0), .2: (-10, 0, 0), .4: (36, 0, 0), .9: (0, 0, 0)},
                                  "head": {0: (0, 0, 0), .2: (-6, 0, 0), .4: (4, 0, 0), .9: (0, 0, 0)}}, loop=False)
    return out


def write_animations(m):
    out = animations()
    for name in ("idle", "walk", "run", "stalk", "sleep", "rest"):
        an = out[name]
        length, keys = an["animation_length"], {}
        for k in range(17):                                   # keep the lowest limb on the floor all along the loop
            rot, _ = BA.pose_from_anim(an, length * k / 16)
            lo = min(-p[1] for n in m.order for c in m.parts[n].cubes for p in m.cube_corners(n, c, rot).values())
            keys[f"{round(length * k / 16, 4):g}"] = [0.0, round(-float(lo), 3), 0.0]
        an["bones"]["root"] = {"position": keys}
    path = K.ASSETS / "animations" / "entity" / f"{SID}.animation.json"
    path.write_text(json.dumps({"format_version": "1.8.0", "animations": {f"animation.{SID}.{k}": v for k, v in out.items()}},
                               indent=1) + "\n", encoding="utf-8")


PALETTES = {
    "forest": dict(base=(66, 60, 56), dark=(40, 38, 40), stripe=(26, 26, 30), belly=(206, 194, 168),
                   accent=(98, 86, 72), low=0.42, pattern="saddle"),
    "desert": dict(base=(170, 120, 78), dark=(122, 80, 52), stripe=(84, 54, 40), belly=(240, 222, 186),
                   accent=(200, 152, 102), low=0.46, pattern="saddle"),
    "arctic": dict(base=(136, 146, 156), dark=(86, 96, 112), stripe=(54, 62, 78), belly=(236, 240, 242),
                   accent=(178, 186, 194), low=0.48, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(display=(224, 118, 30), display2=(224, 112, 28), tip=(244, 204, 72), beak=(236, 176, 50), mem=(124, 76, 52), eye=(240, 190, 60), stripe_k=0.7),
    ("forest", False): dict(grey=(86, 78, 70), display=(112, 96, 78), display2=(112, 96, 78), tip=(138, 120, 92), beak=(142, 124, 94), mem=(96, 80, 68), eye=(150, 110, 58), stripe_k=0.4),
    ("desert", True): dict(display=(38, 126, 138), display2=(36, 124, 138), tip=(240, 214, 150), beak=(232, 192, 108), mem=(172, 104, 66), eye=(246, 200, 72), stripe_k=0.7),
    ("desert", False): dict(grey=(160, 132, 104), display=(164, 128, 92), display2=(164, 128, 92), tip=(186, 154, 116), beak=(184, 154, 112), mem=(156, 122, 92), eye=(156, 116, 60), stripe_k=0.4),
    ("arctic", True): dict(display=(184, 50, 70), display2=(182, 46, 68), tip=(238, 232, 222), beak=(226, 206, 166), mem=(108, 112, 134), eye=(238, 190, 84), stripe_k=0.7),
    ("arctic", False): dict(grey=(148, 150, 152), display=(134, 140, 146), display2=(134, 140, 146), tip=(170, 174, 178), beak=(168, 166, 156), mem=(120, 126, 134), eye=(146, 128, 84), stripe_k=0.4),
}


class DimorPainter(PT.PteroPainter):
    def __init__(self, m, variant, male):
        PT.PALETTES, PT.SEX = PALETTES, SEX
        super().__init__(m, variant, male)

    def texel(self, part, c, face, i, j, rw, rh):
        if c.key.startswith("pf_" if self.male else "pm_"):
            return None
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py = int(nz * c.d), int(ny * c.h)
        side, grain = face in ("east", "west"), 0.93 + 0.12 * h(i, j, len(c.key))
        if c.role == "vane":                                     # diamond on the tail tip
            if abs(pz - c.d // 2) + abs(py - c.h // 2) > c.h // 2 or not side:
                return None
            return lit(mix(self.display2, self.stripe, 0.5 if pz % 2 else 0.0), grain)
        if c.role == "teeth":                                    # separate fangs, long and short
            if side and pz % 2 == 1 and py == 1:
                return lit((240, 232, 208), 0.9 + 0.1 * ny)
            if face == "front" and i in (0, c.w - 1) and py == 1:
                return (240, 232, 208)
            return None
        if c.role in ("bill", "jawbill"):
            if c.role == "bill" and face == "bottom" or c.role == "jawbill" and face == "top":
                return lit(MOUTH, 0.85)
            fwd = (c.z + nz * c.d + (4 if c.role == "jawbill" else 0) - 4) / 10.0
            band = int(fwd * 10) // 2 % 2 if self.male else 0
            col = mix(self.base, self.beak, min(1.0, 0.45 + fwd))
            if fwd < 0.75 and c.role == "bill":
                col = mix(col, self.display2, (0.85 if band == 0 else 0.15) if self.male else 0.25)
            if fwd > 0.82:
                col = mix(col, self.tip, 0.6)
            if c.key == "snout" and side and pz in (1, 2, 3) and 2 <= py <= 4 and not (pz == 3 and py == 4):
                return lit(mix(col, self.dark, 0.6), grain)       # skin sunk over the big skull opening
            if c.key == "snout_tip" and side and (pz, py) == (1, 3):
                return (24, 18, 16)                               # nostril
            if c.role == "bill" and side and py == 0:
                return lit(mix(col, self.stripe, 0.65), 0.95)     # lip line
            return lit(col, grain * (0.88 + 0.18 * ny))
        if c.key == "dskull":
            if side:
                if pz == 3 and py in (4, 5):
                    return self.eye
                if pz == 4 and py in (4, 5):
                    return (16, 10, 8)
                if pz in (3, 4) and py in (3, 6):
                    return lit(self.display2 if self.male else self.stripe, 0.9)
            wx, wy, wz = self.world_point(part, c, nx, ny, nz)
            return self.skin("jaw", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
        return super().texel(part, c, face, i, j, rw, rh)


def flight(m, names):
    rot, pos = BA.pose_from_anim(animations()["fly"], 0.05)
    work = K.ROOT / "docs" / "audit" / WORK
    fold, m.bone_scale = m.bone_scale, {}
    pos["root"] = [0, 14, 0]
    for v, s in names:
        BA.export_obj(m, f"{s}_{v}.png", work / f"fly_{s}_{v}.obj", rot, pos, m.scale, 1.0)
        K.blender(work / f"fly_{s}_{v}.obj", work / f"fly_{s}_{v}.png", "at", "0.1", "0.65", "1.1", "0.75")
    m.bone_scale = fold


if __name__ == "__main__":
    mdl, _ = K.fit_ground(build, 20.5)
    write_animations(mdl)
    mdl = K.run(SID, build, DimorPainter, PALETTES, WORK, 20.5, sys.argv, fit=True, head_zoom=1.5) or mdl
    if "--norender" not in sys.argv:
        flight(mdl, [("forest", "male")] if "--one" in sys.argv else [(v, s) for v in PALETTES for s in ("male", "female")])
