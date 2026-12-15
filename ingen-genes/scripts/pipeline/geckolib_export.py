"""InGen Genes 2.0.11 - GeckoLib / Blockbench export of the species spec.

From one model_dsl.Model this writes
  * assets/ingen_genes/geo/entity/<species>.geo.json         (Bedrock 1.12 geometry, read by GeckoLib)
  * assets/ingen_genes/animations/entity/<species>.animation.json (idle, walk, run, attack, sleep [, fly])
  * models_src/<species>.bbmodel                             (Blockbench source, GeckoLib "animated entity" format)

Coordinate notes (checked against GeckoLib 4.6.6 BakedModelFactory / BakedAnimationsAdapter bytecode):
  authoring space = x lateral, y up from the ground, z forward (snout).
  Bedrock/GeckoLib space = x, y up, z BACKWARD  ->  b = (ax, ay, -az); pivots are absolute and unrotated.
  Bone rotations and rotation keyframes keep the same degrees as the vanilla PartPose of 2.0.10
  (GeckoLib negates x/y on load exactly like the vanilla renderer's (-1,-1,1) flip does).
  Blockbench's internal space negates x of every origin and the x/y of every rotation.
"""
import base64
import json
import math
import uuid
from pathlib import Path

import numpy as np

ROOT_BONE = "root"


# ----------------------------------------------------------------------------- geometry
def _abs_pivots(m):
    piv = {}
    for n in m.order:
        p = m.parts[n]
        base = (0.0, 0.0, 0.0) if p.parent is None else piv[p.parent]
        piv[n] = (base[0] + p.pivot[0], base[1] + p.pivot[1], base[2] - p.pivot[2])
    return piv


def _r(v, nd=4):
    v = round(float(v), nd)
    return 0.0 if v == 0 else v


def geo_bones(m):
    piv = _abs_pivots(m)
    bones = [dict(name=ROOT_BONE, pivot=[0, 0, 0])]
    for n in m.order:
        p = m.parts[n]
        px, py, pz = piv[n]
        bone = dict(name=n, parent=p.parent or ROOT_BONE, pivot=[_r(px), _r(py), _r(pz)])
        if any(abs(a) > 1e-6 for a in p.rot):
            bone["rotation"] = [_r(p.rot[0]), _r(p.rot[1]), _r(p.rot[2])]
        cubes = []
        for c in p.cubes:
            cube = dict(origin=[_r(px + c.x), _r(py + c.y), _r(pz - (c.z + c.d))],
                        size=[c.w, c.h, c.d], uv=[int(c.uv[0]), int(c.uv[1])])
            if c.mirror:
                cube["mirror"] = True
            if c.inflate:
                cube["inflate"] = c.inflate
            cubes.append(cube)
        if cubes:
            bone["cubes"] = cubes
        bones.append(bone)
    return bones


def geo_json(m):
    (x0, x1), (y0, y1), (z0, z1) = m.bbox["x"], m.bbox["y"], m.bbox["z"]
    width = max(x1 - x0, z1 - z0) / 16.0 + 1
    height = (y1 - min(0, y0)) / 16.0 + 1
    return {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": f"geometry.ingen_genes.{m.id}",
                "texture_width": m.tex_w, "texture_height": m.tex_h,
                "visible_bounds_width": round(width, 2), "visible_bounds_height": round(height, 2),
                "visible_bounds_offset": [0, round(height / 2, 2), 0],
            },
            "bones": geo_bones(m),
        }],
    }


# ----------------------------------------------------------------------------- animation
def _pk(m):
    """2.0.15: pixels per 2.0.14 pixel (detail_2_0_15.refine doubles the geometry); position keys scale with it."""
    return getattr(m, "px_k", 1)


def _names(m):
    return set(m.order)


def _hip_height(m):
    for n in ("l_thigh", "fl_upper", "bl_upper"):
        if n in m.parts:
            return m.parts[n].pivot[1]
    return 6.0


def _tail_parts(m):
    tails = [n for n in m.order if n.startswith("tail_") and n[5:].isdigit()]
    return sorted(tails, key=lambda n: int(n[5:]))


def _neck_parts(m):
    necks = [n for n in m.order if n.startswith("neck_") and n[5:].isdigit()]
    return sorted(necks, key=lambda n: int(n[5:]))


class Anim:
    """Collects keyframes: bones[bone][channel][time] = [x, y, z]. Values are deltas over the rest pose."""

    def __init__(self, length, loop=True):
        self.length = length
        self.loop = loop
        self.bones = {}

    def key(self, bone, channel, t, v):
        ch = self.bones.setdefault(bone, {}).setdefault(channel, {})
        old = ch.get(t, [0.0, 0.0, 0.0])
        ch[t] = [old[i] + v[i] for i in range(3)]

    def wave(self, bone, channel, amp, phase=0.0, axis=0, freq=1, offset=0.0, steps=8, positive_only=False):
        """sin wave over the whole loop, sampled at `steps` points (+ closing frame)."""
        for k in range(steps + 1):
            t = round(self.length * k / steps, 4)
            s = math.sin(2 * math.pi * freq * k / steps + phase)
            if positive_only:
                s = max(0.0, s)
            v = [0.0, 0.0, 0.0]
            v[axis] = offset + amp * s
            self.key(bone, channel, t, v)

    def hold(self, bone, channel, v, times=None):
        for t in (times or (0.0, self.length)):
            self.key(bone, channel, round(t, 4), list(v))

    def to_json(self):
        bones = {}
        for b, chans in self.bones.items():
            bones[b] = {}
            for ch, frames in chans.items():
                keys = sorted(frames)
                bones[b][ch] = {f"{t:g}": [round(x, 3) for x in frames[t]] for t in keys}
        out = {"animation_length": self.length, "bones": bones}
        if self.loop is True:
            out["loop"] = True
        elif self.loop == "hold":
            out["loop"] = "hold_on_last_frame"
        return out


def _gait(a, m, stride, run=False):
    """Leg / tail / body cycle used by walk and run. `stride` = thigh swing in degrees."""
    names = _names(m)
    biped = "l_thigh" in names
    quad = "fl_upper" in names
    if biped:
        for side, ph in (("l", 0.0), ("r", math.pi)):
            a.wave(f"{side}_thigh", "rotation", stride, ph)
            # knee bends while the leg swings forward, the foot keeps the sole level
            a.wave(f"{side}_shin", "rotation", -stride * 0.9, ph + 1.4, positive_only=True)
            a.wave(f"{side}_foot", "rotation", stride * 0.55, ph + 1.4, positive_only=True)
            # 2.0.16: the toes counter-rotate so the sole stays level (they dipped ~0.1 block into the ground)
            for k in range(9):
                t = round(a.length * k / 8, 4)
                x = 2 * math.pi * k / 8 + ph
                th = stride * math.sin(x)
                sh = -stride * 0.9 * max(0.0, math.sin(x + 1.4))
                ft = stride * 0.55 * max(0.0, math.sin(x + 1.4))
                a.key(f"{side}_toe", "rotation", t, [-(th + sh + ft), 0.0, 0.0])
        for side, ph in (("l", math.pi), ("r", 0.0)):
            if f"{side}_arm" in names:
                a.wave(f"{side}_arm", "rotation", stride * 0.25, ph)
    if quad:
        # diagonal pairs: fl+br, fr+bl
        for leg, ph in (("fl", 0.0), ("br", 0.0), ("fr", math.pi), ("bl", math.pi)):
            a.wave(f"{leg}_upper", "rotation", stride * 0.8, ph)
            a.wave(f"{leg}_lower", "rotation", -stride * 0.7, ph + 1.4, positive_only=True)
            # 2.0.16: the foot counter-rotates so the sole stays level (a tilted foot block dipped up to
            # 0.15 block into the ground on the long-legged sauropod and hadrosaur), plus a small toe-off lift
            steps = 8
            for k in range(steps + 1):
                t = round(a.length * k / steps, 4)
                up = stride * 0.8 * math.sin(2 * math.pi * k / steps + ph)
                lo = -stride * 0.7 * max(0.0, math.sin(2 * math.pi * k / steps + ph + 1.4))
                a.key(f"{leg}_foot", "rotation", t, [-(up + lo), 0.0, 0.0])
    if "l_leg" in names and "l_leg_shin" in names:   # 2.0.17: pterosaur leg with a knee (thigh, shin, foot)
        for side, ph in (("l", 0.0), ("r", math.pi)):
            for k in range(9):
                t = round(a.length * k / 8, 4)
                x = 2 * math.pi * k / 8 + ph
                th = stride * 0.9 * math.sin(x)
                sh = stride * 1.1 * max(0.0, math.sin(x + 1.4))          # knee flexes while the leg swings
                a.key(f"{side}_leg", "rotation", t, [th, 0.0, 0.0])
                a.key(f"{side}_leg_shin", "rotation", t, [sh, 0.0, 0.0])
                a.key(f"{side}_leg_foot", "rotation", t, [-(th + sh), 0.0, 0.0])   # sole stays level
    elif "l_leg" in names:                     # 2.0.14: pterosaur hind legs step too (they were frozen)
        for side, ph in (("l", 0.0), ("r", math.pi)):
            a.wave(f"{side}_leg", "rotation", stride * 0.8, ph)
            a.wave(f"{side}_leg_foot", "rotation", -stride * 0.4, ph + 1.4, positive_only=True)
    # body bob twice per cycle, slight forward lean when running
    a.wave("body", "position", (0.6 if not run else 1.0) * _pk(m), 0.0, axis=1, freq=2)
    if run:
        a.hold("body", "rotation", (4.0, 0, 0))
    a.wave("body", "rotation", 1.5 if biped else 0.8, 0.0, axis=2)
    for i, t in enumerate(_tail_parts(m), 1):
        a.wave(t, "rotation", 3.0 + 1.5 * i, -0.7 * i, axis=1)
        a.wave(t, "rotation", 1.0, -0.7 * i, axis=0, freq=2)
    necks = _neck_parts(m)
    for i, n in enumerate(necks):
        a.wave(n, "rotation", 1.5, 0.4 * i, axis=0, freq=2)
    if "wing_l_1" in names:
        _ptero_folded(a, m)


_FOLD = {}


def wing_fold(m):
    """2.0.14: folded-wing pose solved from the geometry. The old fixed angles (rz 57/52) swung the wings
    DOWN through the ground (lowest point -1.5 blocks). Now the wing sweeps back along the flank and the
    folded wing finger rests on the ground, like a pterosaur walking on its hands."""
    if getattr(m, "fold_pose", None):                # 2.0.17: explicit fold frames from the model builder
        return {k: tuple(float(x) for x in v) for k, v in m.fold_pose.items()}
    if m.id in _FOLD:
        return _FOLD[m.id]
    parts = _subtree(m, "wing_l_1")
    best = None
    for ry1 in range(-90, 91, 10):
        for rz1 in range(-60, 61, 10):
            for ry2 in range(-170, 171, 10):
                pose = {"wing_l_1": (0, ry1, rz1), "wing_l_2": (0, ry2, 0)}
                xs, lo = 0.0, 1e9
                for n in parts:
                    for c in m.parts[n].cubes:
                        for p in m.cube_corners(n, c, pose).values():
                            xs = max(xs, abs(p[0]))
                            lo = min(lo, -p[1])
                score = -xs - 2 * abs(lo - 1.0) - (1000 if lo < 0.5 else 0) - 0.01 * (abs(ry1) + abs(rz1) + abs(ry2))
                if best is None or score > best[0]:
                    best = (score, ry1, rz1, ry2)
    _, ry1, rz1, ry2 = best
    _FOLD[m.id] = {"wing_l_1": (0.0, float(ry1), float(rz1)), "wing_l_2": (0.0, float(ry2), 0.0),
                   "wing_r_1": (0.0, -float(ry1), -float(rz1)), "wing_r_2": (0.0, -float(ry2), 0.0)}
    return _FOLD[m.id]


def _ptero_folded(a, m):
    for bone, rot in wing_fold(m).items():
        a.hold(bone, "rotation", rot)


def _subtree(m, root):
    out, todo = [], [root]
    while todo:
        n = todo.pop()
        out.append(n)
        todo += m.children(n)
    return out


def _heights(m, parts, pose):
    """(min, max) height above the ground (design pixels) of every cube corner of `parts` under `pose`."""
    lo, hi = 1e9, -1e9
    for n in parts:
        for c in m.parts[n].cubes:
            for p in m.cube_corners(n, c, pose).values():
                lo = min(lo, -p[1])
                hi = max(hi, -p[1])
    return lo, hi


def sleep_pose(m):
    """2.0.14: lying-down pose solved from the geometry.
    Legs fold as compactly as possible (searched per joint), the body drops until the lowest of belly/folded
    legs touches the ground, then the neck lowers until the head rests on the ground and the tail curls
    sideways with its tip kept above ground. Returns ({bone: (rx, ry, rz)}, drop)."""
    names = _names(m)
    pose = {}
    if "wing_l_1" in names:                                     # pterosaur: fold wings, crouch
        sf = getattr(m, "sleep_fold_pose", None)                # 2.0.17: wings tucked along the flanks
        pose.update({k: tuple(float(x) for x in v) for k, v in sf.items()} if sf else wing_fold(m))
    body_parts = [n for n in _subtree(m, "body") if not n.startswith(("neck", "head", "jaw", "tail"))
                  and m.parts[n].parent is not None] + ["body"]
    body_parts = [n for n in body_parts if not any(n == p or n.startswith(p) for p in
                                                   ("l_arm", "r_arm", "l_fore", "r_fore", "l_hand", "r_hand",
                                                    "l_wing", "r_wing", "l_prim", "r_prim", "l_armf", "r_armf",
                                                    "l_rem", "r_rem", "l_leg", "r_leg"))]   # 2.0.17: ptero legs
    belly = _heights(m, body_parts, pose)[0]
    body_top = _heights(m, ["body"], pose)[1]
    chains = []
    if "l_thigh" in names:
        chains = [("l_thigh", "l_shin", "l_foot"), ("r_thigh", "r_shin", "l_foot".replace("l_", "r_"))]
    elif "fl_upper" in names:
        chains = [(f"{g}_upper", f"{g}_lower", f"{g}_foot") for g in ("fl", "fr", "bl", "br")]
    elif "l_leg_shin" in names:
        chains = [("l_leg", "l_leg_shin", "l_leg_foot"), ("r_leg", "r_leg_shin", "r_leg_foot")]
    elif "l_leg" in names:
        chains = [("l_leg", "l_leg_foot", None), ("r_leg", "r_leg_foot", None)]
    rng1 = range(-90, 91, 10)
    rng2 = range(-140, 141, 10)
    rng3 = range(-90, 91, 15)
    leg_low = belly
    solved = {}
    fixed = getattr(m, "sleep_leg_pose", None) or {}      # 2.0.17: builder-given crouch (knee-forward legs)
    for a, b, c in chains:
        parts = _subtree(m, a)
        if a in fixed:
            for n in (a, b, c):
                if n:
                    pose[n] = tuple(float(x) for x in fixed[n])
            leg_low = min(leg_low, _heights(m, parts, pose)[0])
            continue
        twin = a.replace("r_", "l_", 1) if a.startswith("r_") else a.replace("fr_", "fl_").replace("br_", "bl_")
        if twin != a and twin in solved:                       # mirror side: same fold
            d1, d2, d3 = solved[twin]
            pose[a], pose[b] = (d1, 0, 0), (d2, 0, 0)
            if c:
                pose[c] = (d3, 0, 0)
            leg_low = min(leg_low, _heights(m, parts, pose)[0])
            continue
        best = None
        for d1 in rng1:
            for d2 in rng2:
                for d3 in (rng3 if c else (0,)):
                    trial = dict(pose)
                    trial[a] = (d1, 0, 0)
                    trial[b] = (d2, 0, 0)
                    if c:
                        trial[c] = (d3, 0, 0)
                    lo, hi = _heights(m, parts, trial)
                    if hi > body_top:
                        continue
                    score = min(lo, belly) - 0.004 * (abs(d1) + abs(d2) + abs(d3))
                    if best is None or score > best[0]:
                        best = (score, d1, d2, d3, lo)
        _, d1, d2, d3, lo = best
        solved[a] = (d1, d2, d3)
        pose[a] = (d1, 0, 0)
        pose[b] = (d2, 0, 0)
        if c:
            pose[c] = (d3, 0, 0)
        leg_low = min(leg_low, lo)
    for side in ("l", "r"):
        if f"{side}_arm" in names:
            pose[f"{side}_arm"] = (25, 0, 0)
    drop = max(0.0, min(belly, leg_low))
    # neck + head rest on the ground
    necks = _neck_parts(m) or (["neck"] if "neck" in names else [])
    if necks:
        parts = _subtree(m, necks[0])
        best = None
        for k in range(-30, 91, 3):
            trial = dict(pose)
            for n in necks:
                trial[n] = (k / len(necks), 0, 0)
            lo = _heights(m, parts, trial)[0] - drop
            score = -abs(lo - 0.5) - (100 if lo < 0 else 0)
            if best is None or score > best[0]:
                best = (score, k)
        for n in necks:
            pose[n] = (best[1] / len(necks), 0, 0)
    tails = _tail_parts(m)
    if tails:
        parts = _subtree(m, tails[0])
        best = None
        for k in range(-30, 31, 3):
            trial = dict(pose)
            for i, t in enumerate(tails, 1):
                trial[t] = (k / len(tails), 9 * i, 0)
            lo = _heights(m, parts, trial)[0] - drop
            score = -abs(lo - 0.3) - (100 if lo < 0 else 0)
            if best is None or score > best[0]:
                best = (score, k)
        for i, t in enumerate(tails, 1):
            pose[t] = (best[1] / len(tails), 9 * i, 0)
    # whatever is still lowest (sickle claw, wing tip...) sets the final drop
    lowest = _heights(m, m.order, pose)[0]
    drop = round(max(0.0, lowest), 3)
    return {k: tuple(round(float(x), 3) for x in v) for k, v in pose.items()}, drop


def make_animations(m):
    names = _names(m)
    sid = m.id
    anims = {}
    hip = _hip_height(m)
    biped = "l_thigh" in names
    quad = "fl_upper" in names
    ptero = "wing_l_1" in names
    big = m.target_h >= 3.0

    # ---------------- idle: breathing, tail sway, head and jaw
    a = Anim(4.0 if not big else 5.0)
    a.wave("body", "rotation", 0.8, 0.0, axis=0)
    a.wave("body", "position", 0.25 * _pk(m), 0.0, axis=1)
    for i, t in enumerate(_tail_parts(m), 1):
        a.wave(t, "rotation", 2.0 + i, -0.6 * i, axis=1)
    for i, n in enumerate(_neck_parts(m)):
        a.wave(n, "rotation", 1.2, 0.5 * i, axis=0)
    if "neck" in names:
        a.wave("neck", "rotation", 1.5, 0.0, axis=0)
    if "jaw" in names:
        a.wave("jaw", "rotation", 2.0, 0.0, axis=0, freq=1, offset=2.0)
    for side in ("l", "r"):
        if f"{side}_arm" in names:
            a.wave(f"{side}_arm", "rotation", 2.0, 0.0, axis=0)
    if ptero:
        _ptero_folded(a, m)
    anims[f"animation.{sid}.idle"] = a.to_json()

    # ---------------- walk / run
    stride = 28.0 if biped else 18.0
    if big:
        stride *= 0.8
    walk_len = 1.2 if not big else 1.6
    a = Anim(walk_len)
    _gait(a, m, stride)
    anims[f"animation.{sid}.walk"] = a.to_json()

    a = Anim(round(walk_len * 0.6, 3))
    _gait(a, m, stride * 1.4, run=True)
    anims[f"animation.{sid}.run"] = a.to_json()

    # ---------------- attack (play once)
    a = Anim(0.7, loop=False)
    if quad and ("frill" in names or "brow_l" in names):          # ceratopsian: head butt
        head_track = [(0.0, 0), (0.2, 18), (0.35, -10), (0.7, 0)]
        for t, v in head_track:
            a.key("head", "rotation", t, [v, 0, 0])
        for t, v in [(0.0, 0), (0.2, -1.5), (0.35, 2.5), (0.7, 0)]:
            a.key("body", "position", t, [0, 0, -v * _pk(m)])
    elif quad and ("club" in names or "spike_l" in names):        # thyreophoran: tail swing
        for i, tname in enumerate(_tail_parts(m), 1):
            for t, v in [(0.0, 0), (0.25, -14 * i / 2), (0.45, 22 * i / 2), (0.7, 0)]:
                a.key(tname, "rotation", t, [0, v, 0])
        for t, v in [(0.0, 0), (0.25, 6), (0.45, -8), (0.7, 0)]:
            a.key("body", "rotation", t, [0, v, 0])
    else:                                                         # bite
        necks = _neck_parts(m) or (["neck"] if "neck" in names else [])
        for n in necks:
            for t, v in [(0.0, 0), (0.18, -8), (0.32, 14), (0.7, 0)]:
                a.key(n, "rotation", t, [v / max(1, len(necks)) * 1.5, 0, 0])
        if "jaw" in names:
            for t, v in [(0.0, 0), (0.15, 32), (0.3, 0), (0.7, 0)]:
                a.key("jaw", "rotation", t, [v, 0, 0])
        if "head" in names:
            for t, v in [(0.0, 0), (0.15, -10), (0.3, 8), (0.7, 0)]:
                a.key("head", "rotation", t, [v, 0, 0])
        if biped and "l_arm" in names:
            for side in ("l", "r"):
                for t, v in [(0.0, 0), (0.2, -30), (0.4, 10), (0.7, 0)]:
                    a.key(f"{side}_arm", "rotation", t, [v, 0, 0])
        if ptero:
            _ptero_folded(a, m)
    anims[f"animation.{sid}.attack"] = a.to_json()

    # ---------------- sleep: lie down, head on the ground, tail curled, slow breathing
    # 2.0.14: the fold is solved from the geometry (sleep_pose) so no leg, head or tail goes through the ground
    a = Anim(4.0)
    pose, drop = sleep_pose(m)
    a.hold(ROOT_BONE, "position", (0, -drop, 0))
    for bone, rot in pose.items():
        a.hold(bone, "rotation", rot)
    a.wave("body", "position", 0.35 * _pk(m), 0.0, axis=1)
    a.wave("body", "rotation", 0.6, 0.0, axis=0)   # 2.0.14: wings/neck are already in sleep_pose
    anims[f"animation.{sid}.sleep"] = a.to_json()

    # ---------------- fly (pterosaur)
    if ptero:
        a = Anim(0.8)
        for side, sx in (("l", 1), ("r", -1)):
            a.wave(f"wing_{side}_1", "rotation", sx * 34.0, 0.0, axis=2)
            a.wave(f"wing_{side}_2", "rotation", sx * 23.0, -0.9, axis=2)
        a.wave("body", "position", 0.8 * _pk(m), math.pi, axis=1)
        for side in ("l", "r"):
            a.hold(f"{side}_leg", "rotation", (60, 0, 0))
        anims[f"animation.{sid}.fly"] = a.to_json()

    ground_contact(m, anims)

    # head/neck look is added on top of the keyframes in DinoGeoModel: key them in every animation so
    # GeckoLib resets them each frame (otherwise the look offset would accumulate)
    look = [n for n in ("head", "neck", "neck_1") if n in names]
    for name, data in anims.items():
        for n in look:
            ch = data["bones"].setdefault(n, {})
            if "rotation" not in ch:
                ch["rotation"] = {"0": [0.0, 0.0, 0.0], f"{data['animation_length']:g}": [0.0, 0.0, 0.0]}
    return {"format_version": "1.8.0", "animations": anims}


def _sample(chan, t):
    keys = sorted((float(k), v) for k, v in chan.items())
    if t <= keys[0][0]:
        return list(keys[0][1])
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            f = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
            return [v0[i] * (1 - f) + v1[i] * f for i in range(3)]
    return list(keys[-1][1])


def _lowest(m, data, t):
    """lowest point (design px above the ground) of the whole model at time t of an animation json"""
    rot, pos = {}, {}
    for bone, chans in data["bones"].items():
        if "rotation" in chans:
            rot[bone] = _sample(chans["rotation"], t)
        if "position" in chans:
            pos[bone] = _sample(chans["position"], t)
    lo = 1e9
    cache = {}

    def world(n):
        if n in cache:
            return cache[n]
        p = m.parts[n]
        if p.parent is None:
            rp = pos.get(ROOT_BONE, [0, 0, 0])
            R, tt = np.eye(3), np.array([rp[0], -rp[1], -rp[2]], float)
        else:
            R, tt = world(p.parent)
        off = np.array([p.pivot[0], -p.pivot[1], -p.pivot[2]], float)
        if n in pos:
            dp = pos[n]
            off = off + np.array([dp[0], -dp[1], -dp[2]])
        tt = tt + R @ off
        rx, ry, rz = p.rot
        if n in rot:
            rx, ry, rz = rx + rot[n][0], ry + rot[n][1], rz + rot[n][2]
        R = R @ m._rot(rx, ry, rz)
        cache[n] = (R, tt)
        return cache[n]

    for n in m.order:
        R, tt = world(n)
        for c in m.parts[n].cubes:
            ys = (-(c.y + c.h) - c.inflate, -c.y + c.inflate)
            for X in (c.x - c.inflate, c.x + c.w + c.inflate):
                for Y in ys:
                    for Z in (-(c.z + c.d) - c.inflate, -c.z + c.inflate):
                        lo = min(lo, -(R[1] @ np.array([X, Y, Z]) + tt[1]))
    return lo


def ground_contact(m, anims, steps=16):
    """2.0.17: keeps the feet ON the ground in every ground animation. The body bob and the leg swing of the
    gaits pushed the planted foot up to 0.12 block into the ground (hadrosaur, sauropod sleep, pterosaur walk).
    The lowest point of the whole model is sampled `steps` times per cycle and a root position key cancels it:
    gaits keep the lowest foot exactly on the ground (no sinking, no floating), the other animations are only
    lifted where something would go below the ground. Flight is left alone."""
    for name, data in anims.items():
        short = name.split(".")[-1]
        if short == "fly":
            continue
        L = float(data["animation_length"])
        gait = short in ("walk", "run")
        chans = data["bones"].setdefault(ROOT_BONE, {})
        old = chans.get("position")
        times = sorted({round(L * k / steps, 4) for k in range(steps + 1)} |
                       {round(float(k), 4) for ch in data["bones"].values() for c in ch.values() for k in c})
        lifts = {}
        for t in times:
            lo = _lowest(m, data, t)
            lift = -lo if gait else max(0.0, -lo)
            if abs(lift) > 0.004:
                lifts[t] = lift
        if not lifts:
            continue
        new = {}
        for t in times:
            base = _sample(old, t) if old else [0.0, 0.0, 0.0]
            new[f"{t:g}"] = [round(base[0], 3), round(base[1] + lifts.get(t, 0.0), 3), round(base[2], 3)]
        chans["position"] = new


# ----------------------------------------------------------------------------- Blockbench source
def _uid(*parts):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "ingen_genes/" + "/".join(parts)))


def bbmodel(m, texture_png: Path, anim_json=None):
    piv = _abs_pivots(m)
    elements, groups = [], {}
    outliner_root = dict(name=ROOT_BONE, origin=[0, 0, 0], rotation=[0, 0, 0], uuid=_uid(m.id, ROOT_BONE),
                         export=True, isOpen=True, visibility=True, children=[])
    groups[ROOT_BONE] = outliner_root
    for n in m.order:
        p = m.parts[n]
        px, py, pz = piv[n]
        g = dict(name=n, origin=[-_r(px), _r(py), _r(pz)], rotation=[-_r(p.rot[0]), -_r(p.rot[1]), _r(p.rot[2])],
                 uuid=_uid(m.id, n), export=True, isOpen=False, visibility=True, children=[])
        groups[n] = g
        groups[p.parent or ROOT_BONE]["children"].append(g)
        for k, c in enumerate(p.cubes):
            ox, oy, oz = px + c.x, py + c.y, pz - (c.z + c.d)
            frm = [-(ox + c.w), oy, oz]
            to = [frm[0] + c.w, oy + c.h, oz + c.d]
            eid = _uid(m.id, n, str(k), c.key)
            el = dict(name=c.key, box_uv=True, rescale=False, locked=False, render_order="default",
                      allow_mirror_modeling=True, autouv=0, color=k % 8, inflate=c.inflate,
                      origin=[-_r(px), _r(py), _r(pz)], uv_offset=[int(c.uv[0]), int(c.uv[1])],
                      mirror_uv=bool(c.mirror),
                      faces={f: {"uv": [0, 0, 0, 0], "texture": 0} for f in
                             ("north", "east", "south", "west", "up", "down")},
                      type="cube", uuid=eid)
            el["from"] = [_r(v) for v in frm]
            el["to"] = [_r(v) for v in to]
            elements.append(el)
            g["children"].append(eid)
    src = "data:image/png;base64," + base64.b64encode(texture_png.read_bytes()).decode("ascii")
    from PIL import Image                                  # 2.0.17: HD texture = more pixels on the same UV grid
    with Image.open(texture_png) as im:
        tw, th = im.size
    model = {
        "meta": {"format_version": "4.10", "model_format": "animated_entity_model", "box_uv": True},
        "name": m.id,
        "model_identifier": m.id,
        "visible_box": [4, 4, 0],
        "variable_placeholders": "",
        "variable_placeholder_buttons": [],
        "timeline_setups": [],
        "unhandled_root_fields": {},
        "resolution": {"width": m.tex_w, "height": m.tex_h},
        "elements": elements,
        "outliner": [outliner_root],
        "textures": [{
            "path": "", "name": texture_png.name, "folder": "", "namespace": "", "id": "0",
            "width": tw, "height": th, "uv_width": m.tex_w, "uv_height": m.tex_h,
            "particle": False, "use_as_default": True, "layers_enabled": False, "render_mode": "default",
            "render_sides": "auto", "frame_time": 1, "frame_order_type": "loop", "frame_order": "",
            "frame_interpolate": False, "visible": True, "internal": True, "saved": True,
            "uuid": _uid(m.id, "texture"), "source": src,
        }],
    }
    return model


def write_all(m, assets: Path, src_dir: Path, texture_png: Path):
    def w(path, obj):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    w(assets / "geo" / "entity" / f"{m.id}.geo.json", geo_json(m))
    anims = make_animations(m)
    w(assets / "animations" / "entity" / f"{m.id}.animation.json", anims)
    w(src_dir / f"{m.id}.bbmodel", bbmodel(m, texture_png))
    return anims
