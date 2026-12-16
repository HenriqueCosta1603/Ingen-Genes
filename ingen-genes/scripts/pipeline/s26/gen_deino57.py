#!/usr/bin/env python3
"""InGen Genes 2.0.57 - every Deinonychus animation, written from scratch (see gait57.py).

  py -3 scripts/pipeline/s26/gen_deino57.py

Behaviour behind the poses: level back and a stiff tail that counters the steps; the head held still in space (birds);
leap, sickle claws in the prey and wings beating for balance (Fowler et al. 2011, a hypothesis); eating by standing on
the food and pulling up; sleeping curled like the troodontid Mei long (Xu & Norell 2004).
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import far_kit as K                                   # noqa: E402
from deino_far57 import build, HIP, SPECIES           # noqa: E402
from gait57 import Leg, step                          # noqa: E402

M, _ = K.fit_ground(build, HIP)
L, R = Leg(M, "l"), Leg(M, "r")
PX = M.scale / 16
S = lambda x: math.sin(2 * math.pi * x)               # noqa: E731


def anim(length, pose, n=16, loop=True):
    """pose(t 0..1) -> {bone: [rx,ry,rz]}; key "root" is a position."""
    bones = {}
    for i in range(n + 1):
        p = pose(i / n)
        for b, v in p.items():
            ch = "position" if b == "root" else "rotation"
            bones.setdefault(b, {}).setdefault(ch, {})[f"{round(length * i / n, 4):g}"] = [round(float(x), 2) for x in v]
    out = {"animation_length": length, "bones": bones}
    if loop:
        out["loop"] = True
    return out


def keyed(keys):
    """[(t, {...}), ...] eased; missing values are 0."""
    names = sorted({b for _, p in keys for b in p})

    def f(t):
        for (a, pa), (b, pb) in zip(keys, keys[1:]):
            if a <= t <= b:
                k = 0 if b == a else (t - a) / (b - a)
                k = k * k * (3 - 2 * k)
                return {n: [x + (y - x) * k for x, y in zip(pa.get(n, (0, 0, 0)), pb.get(n, (0, 0, 0)))] for n in names}
        return {n: list(keys[-1][1].get(n, (0, 0, 0))) for n in names}
    return f


def add(*ps):
    out = {}
    for p in ps:
        for b, v in p.items():
            out[b] = [x + y for x, y in zip(out.get(b, (0, 0, 0)), v)]
    return out


def tail(x=0, y=0, wave=None):
    """Stiff tail (ossified rods): it moves as one rod from the base, the tip only follows a little."""
    f = (1.0, 0.55, 0.3, 0.2)
    return {f"tail_{i + 1}": [x * f[i], (y if wave is None else y * S(wave - 0.06 * i)) * f[i], 0] for i in range(4)}


def wings(up=0, out=0, spread=0, hand=0):
    """up = arm forward, out = lifted sideways, spread = elbow opened, hand = wrist opened."""
    return {s + b: v for s, k in (("l", 1), ("r", -1)) for b, v in (
        ("_arm", [-up, 0, -out * k]), ("_forearm", [spread, 0, 0]), ("_hand", [hand, 0, 0]))}


def neck(a=0, h=0, y=0, hy=0):
    return {"neck_1": [a * 0.6, y * 0.5, 0], "neck_2": [a * 0.4, y * 0.5, 0], "head": [h, hy, 0]}


def stand(root=0.0, dz=(0, 0), meta=-10, bend=0.0):
    """Both feet flat on the ground, whatever the hips do."""
    return add({"root": [0, root, 0]}, L.solve(L.z0 + dz[0], L.y0, meta + bend, 0, root),
               R.solve(R.z0 + dz[1], R.y0, meta + bend, 0, root))


def sickles(a):
    return {"l_sickle": [a, 0, 0], "r_sickle": [a, 0, 0]}


def gait(stride, duty, lift, drop, bob, lean, sway, arm, head_h=0.0, push=34.0, neck_a=0.0):
    def pose(t):
        root = -drop + bob * math.cos(4 * math.pi * (t - duty / 2 + 0.25))
        dip = 1.2 * S(2 * t)
        return add(
            {"root": [0, root, 0], "body": [lean + dip, sway * S(t), sway * 0.6 * S(t + 0.25)]},
            step(L, t % 1, stride, duty, lift, root, push), step(R, (t + 0.5) % 1, stride, duty, lift, root, push),
            # the head stays level and points ahead while the body moves under it
            {"neck_1": [neck_a * 0.6 - dip * 0.5, -sway * 0.5 * S(t), 0], "neck_2": [neck_a * 0.4 - dip * 0.5, -sway * 0.5 * S(t), 0],
             "head": [head_h - lean - neck_a, 0, -sway * 0.6 * S(t + 0.25)]},
            tail(-lean * 0.6, -sway * 1.6, t),
            wings(arm + 3 * S(2 * t)), {"jaw": [0, 0, 0]})
    return pose


A, speed = {}, {}


def cycle(name, length, stride, duty, **k):
    A[name] = anim(length, gait(stride, duty, **k), 20)
    speed[name] = stride / duty * PX / length


cycle("walk", 0.8, 20, 0.62, lift=5, drop=1.2, bob=0.7, lean=0, sway=3, arm=0)
cycle("run", 0.44, 30, 0.34, lift=10, drop=3.5, bob=1.4, lean=5, sway=2, arm=-6, push=46, neck_a=14)
cycle("stalk", 1.0, 22, 0.70, lift=6, drop=6.5, bob=0.2, lean=5, sway=1.5, arm=-4, neck_a=30, push=24)


def breathe(t, k=1.0):
    return {"body": [0.8 * k * S(t), 0, 0], "neck_1": [-0.8 * k * S(t), 0, 0]}


# idle: breathing, quick bird-like looks, a small weight shift, one shake of the folded wings
looks = keyed([(0, neck()), (.10, neck()), (.13, neck(-4, 0, 14, 26)), (.30, neck(-4, 0, 14, 26)), (.33, neck(2, 4, -8, -12)),
               (.45, neck(2, 4, -8, -12)), (.48, neck(-6, -4, -14, -30)), (.66, neck(-6, -4, -14, -30)), (.70, neck()), (1, neck())])
A["idle"] = anim(5.0, lambda t: add(stand(-0.5 + 0.35 * S(t)), breathe(2 * t), looks(t), tail(0, 4, t), sickles(0), {"jaw": [0, 0, 0]},
                                    wings(1.5 * S(2 * t), 5 * max(0, S(5 * t)) if .76 < t < .9 else 0)), 40)
# alert: up on its toes, neck tall, jerky scan
scan = keyed([(0, neck(-16, 10)), (.08, neck(-16, 8, 10, 34)), (.36, neck(-16, 8, 10, 34)), (.42, neck(-20, 12)), (.5, neck(-20, 12)),
              (.56, neck(-16, 8, -10, -34)), (.86, neck(-16, 8, -10, -34)), (.94, neck(-16, 10)), (1, neck(-16, 10))])
A["alert"] = anim(4.0, lambda t: add(stand(0.6), {"body": [-9, 0, 0], "jaw": [0, 0, 0]}, breathe(2 * t), scan(t), tail(7, 2, 2 * t), wings(-4)), 32)
# display (threat): low front, jaws open, wings thrown open, tail up, rocking towards the rival
A["display"] = anim(1.6, lambda t: add(stand(-3 + 0.8 * S(2 * t), (3, -3)), {"body": [8 + 2 * S(t), 4 * S(t), 0], "jaw": [24 + 5 * S(2 * t), 0, 0]},
                                       neck(-12, -2 + 3 * S(2 * t), 0, 8 * S(t)), tail(3, 10, 2 * t), sickles(18 * max(0, S(2 * t))),
                                       wings(34, 52 + 6 * S(4 * t), 48, 18)), 24)
# call: chest down then head thrown up
call = keyed([(0, {}), (.18, add(neck(16, 4), {"body": [4, 0, 0]})), (.38, add(neck(-26, -18), {"body": [-7, 0, 0], "jaw": [30, 0, 0]}, wings(10, 16))),
              (.72, add(neck(-24, -20), {"body": [-7, 0, 0], "jaw": [26, 0, 0]}, wings(10, 20))), (1, {})])
A["call"] = anim(1.6, lambda t: add(call(t), {"jaw": [4 * S(9 * t) if .4 < t < .7 else 0, 0, 0]}), 24, False)
# attack: neck coils back, snaps forward (bite lands at 0.2 s = 4 ticks, DinoHuntGoal.BITE_TICKS), shakes, lets go
att = keyed([(0, {}), (.18, add(neck(-26, 10), {"jaw": [34, 0, 0], "body": [-6, 0, 0]}, wings(20, 22, 30, 10))),
             (.32, add(neck(34, -20), {"jaw": [4, 0, 0], "body": [9, 0, 0]}, wings(48, 10, 40, 20))),
             (.46, add(neck(30, -14, 12, 14), {"body": [8, 0, 0]}, wings(40, 8, 36, 20))),
             (.60, add(neck(26, -14, -12, -14), {"body": [6, 0, 0]}, wings(30, 6, 30, 16))), (1, {})])
A["attack"] = anim(0.64, att, 20, False)


def air(root, z, y, meta, toe):
    return add({"root": [0, root, 0]}, L.solve(L.z0 + z, L.y0 + y, meta, toe, root), R.solve(R.z0 + z - 2, R.y0 + y, meta, toe, root))


# leap: crouch, push, both feet swing forward with the sickle claws first, wings open to brake
leap = keyed([(0, stand(0)), (.10, add(stand(-9), {"body": [8, 0, 0]}, neck(10, -8), wings(-14))),
              (.24, add(air(0, -13, 0, 40, 20), {"body": [-14, 0, 0]}, neck(-4, 12), wings(10, 40, 30), tail(8))),
              (.52, add(air(0, 15, 13, -62, -50), {"body": [-30, 0, 0], "jaw": [26, 0, 0]}, sickles(62), neck(12, 14), wings(44, 70, 62, 24), tail(22))),
              (.76, add(air(0, 12, 6, -44, -24), {"body": [-18, 0, 0], "jaw": [16, 0, 0]}, sickles(70), neck(16, 4), wings(40, 74, 62, 24), tail(12))),
              (.9, add(stand(-7), {"body": [6, 0, 0]}, sickles(40), neck(6, -6), wings(20, 34, 30), tail(-4))), (1, stand(0))])
A["leap"] = anim(0.8, leap, 24, False)


def pin(t):
    beat = S(2 * t)
    peck = max(0.0, S(t + 0.1)) ** 2
    return add(stand(-6 + 0.8 * beat, (5, 1), meta=-18), {"body": [2 + 4 * peck, 2 * S(t), 3 * S(t)], "jaw": [22 * max(0, S(2 * t + .2)), 0, 0]},
               sickles(74 + 6 * S(2 * t)), neck(34 + 22 * peck, 10 + 6 * peck, 0, 8 * S(2 * t) * peck), tail(-2, 12, t),
               wings(22, 62 + 24 * beat, 56, 22 + 10 * beat))


A["pin"] = anim(1.0, pin, 24)
# eat: one foot on the food, bites down, then pulls back and up with the whole body, swallows
rip = keyed([(0, add(neck(62, 16), {"body": [13, 0, 0], "jaw": [20, 0, 0]})), (.10, add(neck(66, 16), {"body": [14, 0, 0]})),
             (.18, add(neck(60, 10, 0, 10), {"body": [12, 0, 0]})), (.26, add(neck(60, 10, 0, -10), {"body": [12, 0, 0]})),
             (.40, add(neck(26, -8), {"body": [2, 0, 0]})), (.52, add(neck(2, -30), {"body": [-2, 0, 0], "jaw": [16, 0, 0]})),
             (.60, add(neck(0, -34), {"body": [-2, 0, 0]})), (.68, add(neck(2, -26), {"body": [0, 0, 0], "jaw": [10, 0, 0]})),
             (.80, add(neck(30, 4), {"body": [6, 0, 0]})), (1, add(neck(62, 16), {"body": [13, 0, 0], "jaw": [20, 0, 0]}))])
A["eat"] = anim(2.4, lambda t: add(stand(-5, (7, -3)), rip(t), tail(-4, 3, 2 * t), {"l_sickle": [60, 0, 0], "r_sickle": [0, 0, 0]}, wings(-6)), 32)
# drink: scoops, lifts the head and lets it run down, like most birds
sip = keyed([(0, add(neck(66, 20), {"body": [14, 0, 0], "jaw": [8, 0, 0]})), (.28, add(neck(68, 20), {"body": [14, 0, 0], "jaw": [2, 0, 0]})),
             (.48, add(neck(0, -34), {"body": [0, 0, 0]})), (.60, add(neck(-2, -36), {"jaw": [5, 0, 0]})), (.72, add(neck(0, -34), {"body": [0, 0, 0]})),
             (1, add(neck(66, 20), {"body": [14, 0, 0], "jaw": [8, 0, 0]}))])
A["drink"] = anim(3.0, lambda t: add(stand(-5.5), sip(t), tail(-4, 2, t)), 28)
# sniff
A["sniff"] = anim(2.0, lambda t: add(stand(-2.5), {"body": [6, 0, 0], "jaw": [2 * max(0, S(4 * t)), 0, 0]},
                                     neck(38 + 2.5 * S(4 * t), 6, 7 * S(t), 9 * S(t)), tail(-4, 3, t)), 24)


def down(hip):
    """Sitting on the folded legs: the whole metatarsus lies on the ground, toes in front."""
    root = hip - L.hip
    return add({"root": [0, root, 0]}, L.solve(7.5, L.y0, -80, 0, root), R.solve(7.5, R.y0, -80, 0, root))


gaze = keyed([(0, neck(6, 0)), (.2, neck(4, 0, 12, 26)), (.42, neck(4, 0, 12, 26)), (.5, neck(8, 2)), (.6, neck(4, 0, -12, -26)), (.85, neck(4, 0, -12, -26)), (1, neck(6, 0))])
A["rest"] = anim(6.0, lambda t: add(down(10.5), {"body": [4, 0, 0], "jaw": [0, 0, 0]}, breathe(2 * t), gaze(t), tail(-3, 3, t), wings(-8)), 36)
# sleep: curled up, neck folded back along the flank, snout by the elbow, tail wrapped round
CURL = {"neck_1": [34, 62, 0], "neck_2": [20, 58, 0], "head": [-24, 34, 0],
        "tail_1": [-26, 24, 0], "tail_2": [4, 38, 0], "tail_3": [14, 36, 0], "tail_4": [4, 30, 0]}
A["sleep"] = anim(5.0, lambda t: add(down(10.0), {"body": [4 + 0.9 * S(t), 0, 0], "jaw": [0, 0, 0]}, CURL, wings(-10)), 16)
# play: two bounces with the wings half open
play = keyed([(0, stand(0)), (.15, add(stand(-7), {"body": [10, 0, 0]}, neck(-6, -6), tail(0))), (.35, add(air(6, 0, 4, 20, 25), {"body": [-6, 0, 0]}, wings(14, 40, 26), neck(-6))),
              (.5, add(stand(-7), {"body": [12, 5, 0], "jaw": [14, 0, 0]}, neck(-8, -8, 0, 16), tail(0, 14))), (.7, add(air(5, 0, 4, 20, 25), {"body": [-4, 0, 0]}, wings(14, 40, 26))),
              (.84, add(stand(-5), {"body": [8, -5, 0]}, neck(-4, -4, 0, -16), tail(0, -14))), (1, stand(0))])
A["play"] = anim(1.4, play, 28, False)
A["headbutt"] = anim(0.8, keyed([(0, {}), (.25, add(neck(-18, 6), {"body": [-7, 0, 0], "jaw": [20, 0, 0]}, wings(14, 30))), (.45, add(neck(26, -10), {"body": [9, 0, 0], "jaw": [24, 0, 0]}, wings(36, 46, 40))),
                                 (.6, add(neck(20, -8), {"body": [6, 0, 0]}, wings(30, 40, 30))), (1, {})]), 20, False)
A["rub"] = anim(2.4, lambda t: add(stand(-1.5), {"body": [0, 5 * S(t), 5 + 5 * S(t)], "jaw": [0, 0, 0]}, neck(-6, 0, 16 + 10 * S(t), 14), tail(-2, 10, t)), 24)

for _ in (0, 1):                                      # nothing may go through the floor (loops only move the root)
    for n, a in A.items():
        if n in ("rest", "sleep"):
            lo = K.lowest(M, a)
            for v in a["bones"]["root"]["position"].values():
                v[1] = round(v[1] - float(lo), 2)

if __name__ == "__main__":
    path = K.ASSETS / "animations" / "entity" / f"{SPECIES}.animation.json"
    path.write_text(json.dumps({"format_version": "1.8.0", "animations": {f"animation.{SPECIES}.{n}": a for n, a in A.items()}},
                               indent=1) + "\n", encoding="utf-8")
    print("speeds (blocks/s):", {k: round(float(v), 2) for k, v in speed.items()})
    print("lowest (blocks):", {n: round(float(K.lowest(M, a)) * PX, 2) for n, a in A.items()})
