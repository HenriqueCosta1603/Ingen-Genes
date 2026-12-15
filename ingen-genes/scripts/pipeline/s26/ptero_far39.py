#!/usr/bin/env python3
"""InGen Genes 2.0.39 - Pteranodon in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal (a pterosaur, not a dinosaur): huge toothless beak, backward cranial crest, short tail, body fuzz
(pycnofibres), walks on four limbs with the wing finger folded up and back; wing = humerus, forearm, very long
metacarpal and one enormous finger. Dimorphism (Bennett 1992, still debated): large morph with a long crest = male,
small morph with a short crest and a wide pelvis = female.

Rest pose = standing on four limbs, wings folded. Every wing joint folds in the plane of the membrane, so "fly" only
turns the shoulder 90 degrees and opens the joints. Membranes are leaf bones (mem_*) squeezed by a scale channel when
the wing is folded. This file also writes the animations (the skeleton is new).

  py -3 scripts/pipeline/s26/ptero_far39.py [--one] [--norender]
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from model_dsl import Model, C          # noqa: E402
import blender_audit as BA               # noqa: E402
import paint as P                        # noqa: E402
import trex_far26 as TF                  # noqa: E402
from trex_far26 import FarPainter, h, lit, mix, MOUTH   # noqa: E402
from raptor_far29 import RC              # noqa: E402
import far_kit as K                      # noqa: E402

SID = "pteranodon"
FOLD = {"mem_1": 0.12, "mem_2": 0.26, "mem_3": 0.14, "mem_4": 0.30, "mem_5": 0.45}
BODY, W1, W2, W3, W4 = -24, 69, -70, 20, 143      # rest joint angles (x axis)


def build(hip_y=22.6):
    m = Model(SID, 1.95, shadow=0.9)
    m.bone_scale = {f"{k}_{s}": (1, 1, v) for k, v in FOLD.items() for s in "lr"}
    m.add("body", None, (0, hip_y, 0), (BODY, 0, 0), [
        *RC("pelvis", (7, 7, 9), (-3.5, -4, -4), "torso"),
        *RC("chest", (10, 10, 12), (-5, -6, 4), "torso", 2),
        C("shoulder", (8, 8, 4), (-4, -4, 15.5), "torso"),
    ])
    m.add("tail", "body", (0, 0, -3), (10, 0, 0), [C("tail_a", (3, 3, 4), (-1.5, -1.5, -4), "tail"),
                                                  C("tail_b", (1, 1, 3), (-0.5, -0.5, -7), "tail")])
    m.add("neck", "body", (0, 1, 18), (-34, 0, 0), [*RC("neck1", (6, 6, 9), (-3, -3, -2), "neck")])
    m.add("neck_2", "neck", (0, 0, 6.5), (24, 0, 0), [C("neck2", (5, 5, 9), (-2.5, -2.5, -1.5), "neck")])
    # skull is deeper than the beak: the mouth slit stops in front of it
    m.add("head", "neck_2", (0, 0, 7), (48, 0, 0), [
        C("pskull", (5, 8, 8), (-2.5, -5, -3), "skull"),
        C("snout", (4, 5, 9), (-2, -3, 5), "beak"),
        C("beak_mid", (3, 3, 9), (-1.5, -3, 14), "beak"),
        C("beak_tip", (2, 2, 8), (-1, -3, 23), "beak"),
    ])
    m.add("jaw", "head", (0, -3, 5), (0, 0, 0), [
        C("jaw_main", (3, 2, 9), (-1.5, -2, 0), "jawbeak"),
        C("jaw_mid", (2, 1, 9), (-1, -1, 9), "jawbeak"),
        C("jaw_tip", (1, 1, 5), (-0.5, -1, 18), "jawbeak"),
    ])
    m.add("crest", "head", (0, 1.5, 0), (15, 0, 0), [
        C("pm_c1", (3, 7, 7), (-1.5, -3, -6), "crest"), C("pm_c2", (2, 6, 7), (-1, -1.5, -13), "crest"),
        C("pm_c3", (2, 4, 6), (-1, 0.5, -19), "crest"), C("pm_c4", (1, 2, 5), (-0.5, 1.5, -24), "crest"),
        C("pf_c1", (2, 4, 5), (-1, -1.5, -7), "crest"), C("pf_c2", (1, 2, 2), (-0.5, 0, -9), "crest"),
    ])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"wing_{s}_1", "body", (sx * 5.5, 1, 13), (W1, 0, 0), [C("humerus", (3, 9, 4), (-1.5, -8, -2), "arm")])
        m.add(f"mem_1_{s}", f"wing_{s}_1", (0, 0, -1), (0, 0, 0), [C("m1", (1, 10, 20), (-0.5, -9, -20), "membrane")])
        m.add(f"wing_{s}_2", f"wing_{s}_1", (0, -8, 0), (W2, 0, 0), [C("forearm", (2, 12, 3), (-1, -11, -1.5), "arm")])
        m.add(f"mem_2_{s}", f"wing_{s}_2", (0, 0, -1), (0, 0, 0), [C("m2", (1, 12, 18), (-0.5, -11, -18), "membrane")])
        m.add(f"wing_{s}_3", f"wing_{s}_2", (0, -11, 0), (W3, 0, 0), [
            C("metacarpal", (2, 13, 2), (-1, -12, -1), "arm"),
            *[C("finger", (1, 1, 3), (x, -13, 0.5), "claw") for x in (-1.5, 0.5)]])
        m.add(f"mem_3_{s}", f"wing_{s}_3", (0, 0, -0.5), (0, 0, 0), [C("m3", (1, 13, 16), (-0.5, -12, -16), "membrane")])
        m.add(f"wing_{s}_4", f"wing_{s}_3", (0, -11.5, 0), (W4, 0, 0), [C("phalanx1", (2, 21, 2), (-1, -20, -1), "arm")])
        m.add(f"mem_4_{s}", f"wing_{s}_4", (0, 0, -0.5), (0, 0, 0), [
            C("m4a", (1, 10, 14), (-0.5, -10, -14), "membrane"), C("m4b", (1, 10, 11), (-0.5, -20, -11), "membrane")])
        m.add(f"wing_{s}_5", f"wing_{s}_4", (0, -20, 0), (-6, 0, 0), [C("phalanx2", (1, 19, 1), (-0.5, -19, -0.5), "arm")])
        m.add(f"mem_5_{s}", f"wing_{s}_5", (0, 0, 0), (0, 0, 0), [
            C("m5a", (1, 9, 8), (-0.5, -9, -8), "membrane"), C("m5b", (1, 8, 4), (-0.5, -17, -4), "membrane")])
        m.add(f"{s}_leg", "body", (sx * 3.2, -2, 0), (-2, 0, 0), [C("thigh", (3, 10, 4), (-1.5, -9, -2), "thigh")])
        m.add(f"{s}_leg_shin", f"{s}_leg", (0, -8.5, 0), (46, 0, 0), [C("shin", (2, 13, 2), (-1, -12, -1), "shin")])
        m.add(f"{s}_leg_foot", f"{s}_leg_shin", (0, -12.6, 0), (-20, 0, 0), [
            C("foot", (3, 1, 5), (-1.5, -1, -1), "foot"), *[C("toe", (1, 1, 1), (x, -1, 4), "claw") for x in (-1.5, 0.5)]])
    return m


# ------------------------------------------------------------------ animations (deltas on the rest pose)
def sn(t, amp=1.0, ph=0.0):
    return amp * math.sin(2 * math.pi * (t + ph))


def channel(length, fn, n=8):
    return {f"{round(length * k / n, 3):g}": [round(float(v), 3) for v in fn(k / n)] for k in range(n + 1)}


def anim(length, bones, loop=True, scale=FOLD, n=8):
    out = {"loop": True} if loop else {}
    out["animation_length"] = length
    b = {}
    for name, chans in bones.items():
        b[name] = {c: channel(length, f, n) for c, f in chans.items()}
    if scale is not None:
        for k, v in scale.items():
            for s in "lr":
                b.setdefault(f"{k}_{s}", {})["scale"] = {"0": [1.0, 1.0, v], f"{length:g}": [1.0, 1.0, v]}
    out["bones"] = b
    return out


def rx(f):
    return {"rotation": lambda t: (f(t), 0, 0)}


def step(length, amp, lift):
    """Four-limbed walk: each hand moves with the opposite foot."""
    b = {"body": {"rotation": lambda t: (sn(2 * t, 0.8), 0, sn(t, 1.5))},
         "neck": rx(lambda t: sn(2 * t, 1.5, 0.1)), "head": rx(lambda t: sn(2 * t, -1.5, 0.1))}
    for s, ph in (("l", 0.0), ("r", 0.5)):
        up = lambda t, ph: max(0.0, math.sin(2 * math.pi * (t + ph + 0.25)))      # swing phase (limb moving forward)
        b[f"wing_{s}_1"] = rx(lambda t, ph=ph: sn(t, -amp, ph) + up(t, ph) * lift * 0.5)
        b[f"wing_{s}_2"] = rx(lambda t, ph=ph: -up(t, ph) * lift)
        b[f"wing_{s}_3"] = rx(lambda t, ph=ph: up(t, ph) * lift * 0.5)
        b[f"{s}_leg"] = rx(lambda t, ph=ph: sn(t, -amp, ph + 0.5) - up(t, ph + 0.5) * lift * 0.5)
        b[f"{s}_leg_shin"] = rx(lambda t, ph=ph: up(t, ph + 0.5) * lift)
        b[f"{s}_leg_foot"] = rx(lambda t, ph=ph: sn(t, amp, ph + 0.5) - up(t, ph + 0.5) * lift * 0.5)
    return anim(length, b)


def animations():
    idle = anim(4.0, {
        "body": rx(lambda t: sn(t, 0.7)), "neck": rx(lambda t: sn(t, 1.5, 0.1)), "jaw": rx(lambda t: 1.5 + sn(t, 1.5)),
        "head": {"rotation": lambda t: (sn(t, -1.2, 0.1), sn(t, 7), 0)},
        **{f"wing_{s}_4": rx(lambda t: sn(t, 1.0)) for s in "lr"}})
    attack = anim(0.7, {}, loop=False, scale=None)
    attack["bones"] = {
        "neck": {"rotation": {"0": [0, 0, 0], "0.2": [-14, 0, 0], "0.4": [30, 0, 0], "0.7": [0, 0, 0]}},
        "head": {"rotation": {"0": [0, 0, 0], "0.2": [4, 0, 0], "0.4": [-24, 0, 0], "0.7": [0, 0, 0]}},
        "jaw": {"rotation": {"0": [0, 0, 0], "0.2": [22, 0, 0], "0.4": [4, 0, 0], "0.7": [0, 0, 0]}}}
    b = {"body": rx(lambda t: 16 + sn(t, 0.6)), "neck": rx(lambda t: 22 + sn(t, 0.8)), "head": rx(lambda t: -30),
         }
    for s in "lr":
        b[f"wing_{s}_1"] = rx(lambda t: 9)
        b[f"wing_{s}_2"] = rx(lambda t: -76)
        b[f"wing_{s}_3"] = rx(lambda t: -8)
        b[f"wing_{s}_4"] = rx(lambda t: 26)
        b[f"{s}_leg"] = rx(lambda t: -66)
        b[f"{s}_leg_shin"] = rx(lambda t: 112)
        b[f"{s}_leg_foot"] = rx(lambda t: -62)
    sleep = anim(4.0, b)
    f = {"root": {"position": lambda t: (0, -9, 0)},
         "body": {"rotation": lambda t: (-BODY + sn(t, 1.2, 0.2), 0, 0), "position": lambda t: (0, sn(t, -1.2), 0)},
         "neck": rx(lambda t: 14 + sn(t, -1.0, 0.2)), "neck_2": rx(lambda t: -10), "head": rx(lambda t: -34),
         "tail": rx(lambda t: -8)}
    for s, sx in (("l", -1), ("r", 1)):
        f[f"wing_{s}_1"] = {"rotation": lambda t, sx=sx: (-W1 - 4, 0, sx * (92 + sn(t, 20)))}
        f[f"wing_{s}_2"] = {"rotation": lambda t, sx=sx: (-W2 - 12, 0, sx * sn(t, 5, -0.08))}
        f[f"wing_{s}_3"] = {"rotation": lambda t, sx=sx: (-W3 + 10, 0, sx * sn(t, 5, -0.14))}
        f[f"wing_{s}_4"] = {"rotation": lambda t, sx=sx: (-W4 + 16, 0, sx * sn(t, 11, -0.22))}
        f[f"wing_{s}_5"] = {"rotation": lambda t, sx=sx: (12, 0, sx * sn(t, 9, -0.3))}
        f[f"{s}_leg"] = rx(lambda t: 80 + sn(t, 2))
        f[f"{s}_leg_shin"] = rx(lambda t: -38)
        f[f"{s}_leg_foot"] = rx(lambda t: 60)
    fly = anim(1.4, f, scale={k: 1.0 for k in FOLD}, n=12)
    return {"idle": idle, "walk": step(1.4, 13, 22), "run": step(0.8, 20, 30), "attack": attack, "sleep": sleep, "fly": fly}


def write_animations(m):
    out = animations()
    for name, an in out.items():
        if name in ("attack", "fly"):
            continue
        length, keys = an["animation_length"], {}
        for k in range(17):                                   # keep the lowest limb on the floor all along the loop
            rot, pos = BA.pose_from_anim(an, length * k / 16)
            lo = min(-p[1] for n in m.order for c in m.parts[n].cubes for p in m.cube_corners(n, c, rot).values())
            keys[f"{round(length * k / 16, 4):g}"] = [0.0, round(-float(lo), 3), 0.0]
        an["bones"]["root"] = {"position": keys}
    path = K.ASSETS / "animations" / "entity" / f"{SID}.animation.json"
    path.write_text(json.dumps({"format_version": "1.8.0", "animations": {f"animation.{SID}.{k}": v for k, v in out.items()}},
                               indent=1) + "\n", encoding="utf-8")
    return out


PALETTES = {
    "forest": dict(base=(96, 74, 56), dark=(60, 46, 38), stripe=(40, 32, 28), belly=(216, 204, 182),
                   accent=(130, 100, 72), low=0.42, pattern="saddle"),
    "desert": dict(base=(186, 146, 98), dark=(142, 102, 66), stripe=(104, 72, 48), belly=(240, 226, 196),
                   accent=(210, 172, 120), low=0.46, pattern="saddle"),
    "arctic": dict(base=(124, 130, 138), dark=(78, 84, 96), stripe=(50, 56, 68), belly=(236, 238, 238),
                   accent=(168, 174, 180), low=0.46, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(display=(186, 60, 36), display2=(196, 66, 36), tip=(232, 172, 66), beak=(188, 156, 102), mem=(112, 74, 56), eye=(232, 160, 44), stripe_k=0.7),
    ("forest", False): dict(grey=(106, 92, 78), display=(120, 98, 76), display2=(122, 100, 78), tip=(142, 120, 94), beak=(150, 132, 104), mem=(102, 84, 70), eye=(146, 104, 54), stripe_k=0.4),
    ("desert", True): dict(display=(176, 74, 34), display2=(188, 80, 36), tip=(60, 42, 36), beak=(226, 178, 92), mem=(166, 104, 68), eye=(236, 172, 54), stripe_k=0.7),
    ("desert", False): dict(grey=(170, 146, 116), display=(170, 136, 98), display2=(172, 138, 100), tip=(150, 118, 84), beak=(188, 160, 118), mem=(158, 126, 96), eye=(156, 116, 60), stripe_k=0.4),
    ("arctic", True): dict(display=(44, 96, 156), display2=(46, 102, 164), tip=(226, 234, 238), beak=(206, 190, 140), mem=(92, 108, 130), eye=(232, 184, 78), stripe_k=0.7),
    ("arctic", False): dict(grey=(140, 142, 144), display=(128, 134, 140), display2=(130, 136, 142), tip=(158, 162, 166), beak=(164, 160, 146), mem=(116, 122, 130), eye=(146, 128, 84), stripe_k=0.4),
}
CLAW = (58, 50, 46)


class PteroPainter(FarPainter):
    def __init__(self, m, variant, male):
        TF.PALETTES, TF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)
        sx = SEX[(variant, male)]
        self.tip, self.beak, self.mem = sx["tip"], sx["beak"], sx["mem"]

    def texel(self, part, c, face, i, j, rw, rh):
        if c.key.startswith("pf_" if self.male else "pm_"):
            return None
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py = int(nz * c.d), int(ny * c.h)
        side = face in ("east", "west")
        role, grain = c.role, 0.93 + 0.12 * h(i, j, len(c.key))
        if role == "membrane":                                    # fibres run from the bone to the trailing edge
            back = (1 - nz) * c.d
            col = mix(self.mem, self.dark, 0.35 if back < 2 else 0.0)
            col = mix(col, self.belly, 0.10 + 0.012 * back)
            if py % 4 == 0:
                col = lit(col, 0.86)
            if back > c.d - 1.01:
                col = mix(col, self.dark, 0.5)                    # dark trailing edge
            return lit(col, grain)
        if role == "claw":
            return lit(CLAW, 0.85 + 0.3 * ny)
        if role == "crest":
            back = -(c.z + nz * c.d)
            t = back / (24.0 if self.male else 9.0)
            col = mix(self.display2, self.tip, max(0.0, min(1.0, 2.2 * t - 1.1)))
            if self.male and side and int(back) % 5 == 0:
                col = mix(col, self.stripe, 0.55)
            return lit(col, grain * (0.86 + 0.2 * ny))
        if role in ("beak", "jawbeak"):
            if role == "beak" and face == "bottom" or role == "jawbeak" and face == "top":
                return lit(MOUTH, 0.85)
            fwd = (c.z + nz * c.d + (5 if role == "jawbeak" else 0)) / 31.0
            col = mix(self.beak, self.stripe, max(0.0, 1.6 * fwd - 0.9))
            if c.key == "snout" and side and pz in (5, 6) and py == 3:
                return (26, 18, 14)                               # nasoantorbital opening
            if role == "beak" and side and py == 0:
                return lit(mix(col, self.stripe, 0.75), 0.95)     # lip line
            return lit(col, grain * (0.88 + 0.18 * ny))
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        if c.key == "pskull":
            if side:
                if pz == 4 and py in (4, 5):
                    return self.eye
                if pz == 5 and py in (4, 5):
                    return (16, 10, 8)
                if pz in (4, 5) and py in (3, 6) or pz == 6 and py in (4, 5):
                    return lit(self.display2 if self.male else self.stripe, 0.95)
            return self.skin("jaw", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
        if role == "arm":
            col = mix(self.base, self.dark, 0.35)
            return lit(mix(col, self.mem, 0.3), grain * (0.9 + 0.15 * nz))
        if role in ("shin", "foot"):
            return lit(mix(self.dark, self.mem, 0.45), grain)
        col = super().texel(part, c, face, i, j, rw, rh)
        if role in ("torso", "neck", "tail", "thigh") and face != "top" and (j + int(3 * h(i, 5))) % 3 == 0:
            col = lit(col, 0.9)                                   # short pycnofibre fuzz
        return col


def flight(m, variants):
    """Renders of the wings open (mid-loop of the fly animation)."""
    an, work = animations()["fly"], K.ROOT / "docs" / "audit" / "s39"
    rot, pos = BA.pose_from_anim(an, 0.06)
    fold, m.bone_scale = m.bone_scale, {}
    pos["root"] = [0, 14, 0]
    for v, s in variants:
        BA.export_obj(m, f"{s}_{v}.png", work / f"fly_{s}_{v}.obj", rot, pos, m.scale, 1.0)
        K.blender(work / f"fly_{s}_{v}.obj", work / f"fly_{s}_{v}.png")
    m.bone_scale = fold


if __name__ == "__main__":
    mdl, _ = K.fit_ground(build, 22.6)
    write_animations(mdl)
    K.run(SID, build, PteroPainter, PALETTES, "s39", 22.6, sys.argv, fit=True)
    for nm in ("l_leg_foot", "wing_l_3"):
        print(nm, round(min(-p[1] for c in mdl.parts[nm].cubes for p in mdl.cube_corners(nm, c).values()), 2))
    if "--norender" not in sys.argv:
        flight(mdl, [("forest", "male")] if "--one" in sys.argv else [(v, s) for v in PALETTES for s in ("male", "female")])
