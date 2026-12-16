#!/usr/bin/env python3
"""InGen Genes 2.0.61 - own animations for the two-legged predators, on the feet-first method of the Deinonychus.

  py -3 scripts/pipeline/s26/gen_theropods61.py [species ...]      then dead_pose58.py and gait_table57.py

What differs between species (hypotheses where fossils cannot decide):
  tyrannosaurus  slow heavy steps, no airborne phase when running; bites, holds and pulls back (puncture and pull)
                 2.0.66: lunges with a foot forward, long roar, weight shifts, a foot on the carcass, yawns
  allosaurus     strikes down with the upper jaw like an axe, then tears backwards (Rayfield 2001, Snively 2013)
  carnotaurus    built to run, stiff tail; short quick snaps, arms do nothing
  dilophosaurus  light; weak snout tip, so it bites sideways and shakes; shows off its crests
  spinosaurus    wades and waits like a heron, strikes down and sweeps with the claws; tail waves from side to side
  baryonyx       fishes the same way, smaller and quicker; hooks with the thumb claw
  velociraptor   quick and jerky; leaps and holds prey with its feet, as in the "fighting dinosaurs" fossil
                 2.0.65: model with wings and a separate sickle claw; preens, taps the claw, mantles over food (as hawks do)
  compsognathus  tiny: darts, stops, pecks
"""
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import far_kit as K                                   # noqa: E402
import blender_audit as BA                            # noqa: E402
import models61 as MM                                 # noqa: E402
from gait57 import Leg, step                          # noqa: E402
from over62 import hide                               # noqa: E402

S = lambda x: math.sin(2 * math.pi * x)               # noqa: E731
DEFS = (K.ROOT / "common/src/main/java/com/ingen/ingengenes/client/model/DinoRenderDefs.java").read_text(encoding="utf-8")

# cycles: (seconds, stance stride / hip height, duty, foot lift / hip, crouch / hip, bob / hip, lean, sway, push-off angle)
# t = tempo of the slow poses, tail = how much each joint follows, wave = sideways swing, strike = attack style
C = {
    "tyrannosaurus": dict(walk=(1.9, .78, .68, .13, .04, .026, 0, 4.5, 32), run=(.84, .95, .50, .22, .07, .030, 5, 3, 40),
                          stalk=(2.2, .75, .74, .12, .12, .006, 4, 2, 24), t=1.5, tail=(1, .9, .8, .8), wave=4, strike="clamp"),
    "allosaurus": dict(walk=(1.25, .80, .66, .16, .04, .022, 0, 3, 32), run=(.56, 1.0, .40, .28, .08, .035, 5, 2, 42),
                       stalk=(1.7, .80, .72, .14, .15, .006, 5, 2, 24), t=1.25, tail=(1, .8, .7, .7), wave=4, strike="axe"),
    "carnotaurus": dict(walk=(1.15, .80, .64, .15, .03, .020, 0, 2.5, 34), run=(.50, 1.05, .33, .32, .06, .045, 7, 1.5, 48),
                        stalk=(1.6, .80, .72, .13, .12, .006, 6, 1.5, 24), t=1.2, tail=(1, .45, .25, .2), wave=3, strike="snap"),
    "dilophosaurus": dict(walk=(1.0, .80, .64, .18, .04, .024, 0, 3, 34), run=(.48, 1.05, .36, .33, .07, .045, 5, 2, 46),
                          stalk=(1.4, .82, .70, .18, .18, .006, 5, 1.5, 24), t=1.0, tail=(1, .8, .7, .6), wave=4, strike="side"),
    "spinosaurus": dict(walk=(1.6, .80, .70, .16, .03, .020, 2, 5, 26), run=(.90, 1.0, .48, .24, .06, .030, 4, 4, 34),
                        stalk=(2.2, .75, .76, .16, .06, .004, 3, 3, 20), t=1.5, tail=(1, 1.3, 1.5, 1.6), wave=7, strike="heron"),
    "baryonyx": dict(walk=(1.3, .80, .67, .16, .04, .022, 0, 3.5, 30), run=(.58, 1.0, .42, .27, .08, .035, 5, 2.5, 40),
                     stalk=(1.8, .78, .73, .16, .12, .005, 4, 2, 22), t=1.25, tail=(1, 1, 1, 1), wave=5, strike="hook"),
    "velociraptor": dict(walk=(.62, .80, .62, .20, .05, .030, 0, 3, 34), run=(.30, 1.12, .27, .38, .13, .055, 5, 1.5, 48),
                         stalk=(.9, .85, .70, .22, .25, .008, 5, 1.5, 24), t=.85, tail=(1, .55, .3, .2), wave=4, strike="snap"),
    "compsognathus": dict(walk=(.46, .85, .60, .22, .05, .035, 0, 3, 34), run=(.26, 1.12, .26, .40, .06, .060, 4, 1.5, 48),
                          stalk=(.7, .85, .68, .22, .22, .008, 5, 1.5, 24), t=.65, tail=(1, .8, .6, .5), wave=5, strike="peck"),
}


def add(*ps):
    out = {}
    for p in ps:
        for b, v in p.items():
            out[b] = [x + y for x, y in zip(out.get(b, (0, 0, 0)), v)]
    return out


def keyed(keys):
    names = sorted({b for _, p in keys for b in p})

    def f(t):
        for (a, pa), (b, pb) in zip(keys, keys[1:]):
            if a <= t <= b:
                k = 0 if b == a else (t - a) / (b - a)
                k = k * k * (3 - 2 * k)
                return {n: [x + (y - x) * k for x, y in zip(pa.get(n, (0, 0, 0)), pb.get(n, (0, 0, 0)))] for n in names}
        return {n: list(keys[-1][1].get(n, (0, 0, 0))) for n in names}
    return f


def anim(length, pose, n=16, loop=True):
    bones = {}
    for i in range(n + 1):
        for b, v in pose(i / n).items():
            bones.setdefault(b, {}).setdefault("position" if b == "root" else "rotation", {})[f"{round(length * i / n, 4):g}"] = [round(float(x), 2) for x in v]
    return {"animation_length": round(length, 3), **({"loop": True} if loop else {}), "bones": bones}


def neck(a=0, h=0, y=0, hy=0, roll=0):
    return {"neck_1": [a * 0.6, y * 0.5, 0], "neck_2": [a * 0.4, y * 0.5, 0], "head": [h, hy, roll]}


def body(x=0, y=0, z=0):
    return {"body": [x, y, z]}


def jaw(a=0):
    return {"jaw": [a, 0, 0]}


def root(y=0):
    return {"root": [0, y, 0]}


class Maker:
    def __init__(self, sp):
        self.sp, self.c = sp, C[sp]
        self.m, _, geo = MM.load(sp)
        assert abs(geo["l_thigh"]["pivot"][1] - self.m.parts["l_thigh"].pivot[1]) < 0.02 and self.m.parts["l_thigh"].parent is None
        self.L, self.R = Leg(self.m, "l"), Leg(self.m, "r")
        self.H = self.L.hip
        num = lambda k: float(re.search(rf'{k}\.put\("{sp}", ([\d.]+)F\)', DEFS)[1])             # noqa: E731
        self.px = num("SCALE") * num("STRETCH") / 16
        self.A, self.speed = {}, {}
        self.claw = "l_sickle" in self.m.parts
        toe = self.m.parts["l_toe"]
        self.toes = 0.0                         # how far the toe tips reach below the joint when curled by 90 degrees
        for c in toe.cubes:
            for p in self.m.cube_corners("l_toe", c).values():
                self.toes = max(self.toes, -p[2] - self.L.z0)
        self.curl = 55 if self.H * self.px < 1.5 else 38
        self.belly = min(-p[1] for c in self.m.parts["body"].cubes for p in self.m.cube_corners("body", c).values())

    # ---- building blocks
    def tail(self, x=0, y=0, t=None, lag=0.09):
        return {f"tail_{i + 1}": [x * f, (y if t is None else y * S(t - lag * i)) * f, 0] for i, f in enumerate(self.c["tail"])}

    def arms(self, fwd=0, out=0, elbow=0, hand=0, l=1.0, r=1.0):
        if self.sp == "carnotaurus":
            fwd, out, elbow, hand = fwd * .2, out * .2, 0, 0
        return {s + b: v for s, k, f in (("l", 1, l), ("r", -1, r)) for b, v in (
            ("_arm", [-fwd * f, 0, -out * k * f]), ("_forearm", [elbow * f, 0, 0]), ("_hand", [hand * f, 0, 0]))}

    def sickle(self, l=0, r=None):
        """Positive = the sickle claw comes down on the prey."""
        return {"l_sickle": [l, 0, 0], "r_sickle": [l if r is None else r, 0, 0]} if self.claw else {}

    def stand(self, y=0.0, dz=(0, 0), meta=-10):
        """Feet flat on the ground whatever the hips do; y and dz in parts of the hip height."""
        r, H = y * self.H, self.H
        return add(root(r), self.L.solve(self.L.z0 + dz[0] * H, self.L.y0, meta, 0, r), self.R.solve(self.R.z0 + dz[1] * H, self.R.y0, meta, 0, r))

    def air(self, y, z, up, meta, toe):
        r, H = y * self.H, self.H
        return add(root(r), self.L.solve(self.L.z0 + z * H, self.L.y0 + up * H, meta, toe, r), self.R.solve(self.R.z0 + (z - .07) * H, self.R.y0 + up * H, meta, toe, r))

    def head_low(self, pose):
        rot = {b: v for b, v in pose.items() if b != "root"}
        return pose.get("root", (0, 0, 0))[1] + min(-p[1] for n in ("head", "jaw") for c in self.m.parts[n].cubes for p in self.m.cube_corners(n, c, rot).values())

    def reach(self, stance, slope=34, gap=0.4, jaws=0):
        """Body and neck angles that bring the snout to the ground, the head sloping down by that angle."""
        for lean in range(8, 64, 4):
            for a in range(0, 78, 2):
                p = add(body(lean), neck(a, slope - lean - a), jaw(jaws))
                if self.head_low(add(stance, p)) <= gap:
                    return p
        raise SystemExit(f"{self.sp}: the head does not reach the ground")

    def put(self, name, length, pose, n=16, loop=True):
        zero = add(self.arms(), self.tail(), neck(), jaw(), self.sickle())            # every joint gets keys, so clear() can correct it
        self.A[name] = anim(length, lambda t: add(zero, pose(t)), n, loop)

    # ---- walking
    def gait(self, name):
        T, stride, duty, lift, drop, bob, lean, sway, push = self.c[name]
        H, big = self.H, self.H * self.px > 1.5
        stride, lift, drop, bob = stride * H, lift * H, drop * H, bob * H
        low = {"walk": 0, "run": 12, "stalk": 22}[name]                       # neck stretched forward
        nod = 1.6 if big else 1.0

        def pose(t):
            r = -drop + bob * math.cos(4 * math.pi * (t - duty / 2 + 0.25))
            dip = nod * S(2 * t)
            return add(root(r), body(lean + dip, sway * S(t), sway * 0.6 * S(t + 0.25)),
                       step(self.L, t % 1, stride, duty, lift, r, push, curl=self.curl, toes=self.toes * .7),
                       step(self.R, (t + 0.5) % 1, stride, duty, lift, r, push, curl=self.curl, toes=self.toes * .7),
                       {"neck_1": [low * 0.6 - dip * 0.5, -sway * 0.5 * S(t), 0], "neck_2": [low * 0.4 - dip * 0.5, -sway * 0.5 * S(t), 0],
                        "head": [-lean - low, 0, -sway * 0.6 * S(t + 0.25)]},
                       self.tail(-lean * 0.6 + 0.8 * S(2 * t), -self.c["wave"], t), self.arms(-4 + 3 * S(2 * t)),
                       jaw(7 if name == "run" and big else 0))
        self.put(name, T, pose, 20)
        self.speed[name] = stride / duty * self.px / T

    # ---- attacks: the bite lands at hit seconds (DinoHuntGoal.biteTicks)
    def attack(self):
        st, stance, arms = self.c["strike"], self.stand, self.arms
        if st == "clamp":                       # opens wide, closes, holds, two short shakes while pulling back
            T, n, k = 1.15, 28, [(0, stance(0)), (.22, add(stance(-.03, (-.05, .05)), neck(-20, 4), body(-7), jaw(40))),
                                 (.35, add(stance(-.06, (.08, -.08)), neck(24, -14), body(13), jaw(6))),
                                 (.46, add(stance(-.08, (.08, -.08)), neck(22, -8, 10, 12, 8), body(12, 3), jaw(4))),
                                 (.57, add(stance(-.08, (.08, -.08)), neck(18, -10, -10, -12, -8), body(8, -3), jaw(4))),
                                 (.74, add(stance(-.04, (.02, -.02)), neck(-6, -10), body(-5), jaw(3))), (1, stance(0))]
            # 2.0.66: steps into the bite, holds, shakes with the whole front and drags backwards; still lands on tick 8
            k = [(0, stance(0)), (.20, add(stance(-.04, (-.08, .06)), neck(-24, 2), body(-10), jaw(44), arms(14, 8, 10), self.tail(-4))),
                 (.35, add(stance(-.11, (.24, -.14)), neck(28, -16), body(16), jaw(5), arms(-14), self.tail(6))),
                 (.45, add(stance(-.13, (.24, -.14)), neck(25, -10, 14, 14, 14), body(15, 5, 3), jaw(3), self.tail(5, -10))),
                 (.55, add(stance(-.12, (.24, -.14)), neck(21, -10, -14, -14, -14), body(11, -5, -3), jaw(3), self.tail(3, 10))),
                 (.65, add(stance(-.11, (.20, -.12)), neck(14, -10, 8, 8, 8), body(6, 3), jaw(3), self.tail(0, -6))),
                 (.80, add(stance(-.07, (.08, -.05)), neck(-8, -12), body(-6), jaw(8), self.tail(-4))), (1, stance(0))]
        elif st == "axe":                       # head high, upper jaw comes down, then rips straight back
            T, n, k = 1.0, 26, [(0, stance(0)), (.22, add(stance(.0, (-.05, .05)), neck(-34, -8), body(-9), jaw(52), arms(12))),
                                (.40, add(stance(-.07, (.08, -.08)), neck(38, 4), body(15), jaw(30), arms(34, 8, 20, 10))),
                                (.50, add(stance(-.08, (.08, -.08)), neck(36, -6), body(15), jaw(4), arms(34, 4, 16, 10))),
                                (.66, add(stance(-.07, (0, 0)), neck(2, 14), body(2), jaw(3), arms(10))), (1, stance(0))]
        elif st == "snap":                      # short and quick, two snaps
            T, n, k = .70, 22, [(0, stance(0)), (.14, add(stance(-.02), neck(-20, 8), body(-5), jaw(36), arms(16, 14, 20))),
                                (.29, add(stance(-.05, (.06, -.06)), neck(30, -18), body(9), jaw(3), arms(40, 8, 34, 14))),
                                (.44, add(stance(-.03, (.04, -.04)), neck(6, 0), body(3), jaw(28), arms(20, 6, 20))),
                                (.58, add(stance(-.05, (.06, -.06)), neck(28, -16, 8, 8), body(8), jaw(3), arms(34, 6, 30, 12))), (1, stance(0))]
        elif st == "side":                      # sweeps the head sideways, shakes
            T, n, k = .85, 24, [(0, stance(0)), (.20, add(stance(-.02), neck(-14, 0, 24, 26, -10), body(-4, 4), jaw(34), arms(14, 8, 16))),
                                (.30, add(stance(-.06, (.07, -.07)), neck(28, -18, -8, -20, 12), body(10, -3), jaw(4), arms(40, 4, 30, 14))),
                                (.44, add(stance(-.06, (.07, -.07)), neck(24, -14, 10, 16, -8), body(9, 2), jaw(4), arms(36, 4, 28, 14))),
                                (.58, add(stance(-.06, (.07, -.07)), neck(22, -14, -10, -16, 8), body(7, -2), jaw(4), arms(26, 4, 20))), (1, stance(0))]
        elif st == "heron":                     # rears the neck, strikes down with jaws and the right claws, then sweeps
            T, n, k = 1.2, 28, [(0, stance(0)), (.20, add(stance(.0), neck(-28, 6), body(-10, 4), jaw(30), arms(40, 26, 10, -10, .5, 1))),
                                (.335, add(stance(-.06, (.10, -.08)), neck(36, 0), body(16, -3), jaw(5), arms(62, -6, 40, 30, .6, 1))),
                                (.50, add(stance(-.06, (.10, -.08)), neck(24, -10, 8, 10), body(11, 5), jaw(4), arms(44, 34, 8, -10, 1, .3))),
                                (.64, add(stance(-.05, (.10, -.08)), neck(22, -10, -6, -10), body(10, -5), jaw(4), arms(60, -6, 40, 30, 1, .3))), (1, stance(0))]
        elif st == "hook":                      # snaps sideways like a gharial while the thumb claw hooks and pulls
            T, n, k = .95, 26, [(0, stance(0)), (.18, add(stance(-.01), neck(-22, 4, -14, -14), body(-7, -3), jaw(30), arms(44, 28, 6, -10, 1, .5))),
                                (.315, add(stance(-.06, (.10, -.08)), neck(32, -10, 8, 12), body(13, 3), jaw(4), arms(64, -4, 40, 34, 1, .6))),
                                (.50, add(stance(-.06, (.06, -.05)), neck(16, -8, 4, 6), body(6, 2), jaw(4), arms(16, 0, -10, 40, 1, .6))), (1, stance(0))]
        else:                                   # peck: in and out, three times as fast as it looks
            T, n, k = .50, 20, [(0, stance(0)), (.20, add(stance(-.03), neck(-16, 6), body(-4), jaw(30), arms(14))),
                                (.40, add(stance(-.14, (.08, -.06)), neck(40, -16), body(16), jaw(2), arms(30, 6, 24))),
                                (.58, add(stance(-.04), neck(4, 0, 6, 12), body(3), jaw(16), arms(10))), (1, stance(0))]
        if self.claw:                           # 2.0.65: lunges with a foot forward, wings thrown open for balance
            T, n, k = .72, 24, [(0, stance(0)), (.14, add(stance(-.06, (-.04, .04)), neck(-24, 10), body(-7), jaw(36), arms(14, 26, 24, 8))),
                                (.28, add(stance(-.12, (.22, -.14)), neck(34, -20), body(12), jaw(3), arms(44, 46, 46, 20))),
                                (.43, add(stance(-.07, (.14, -.10)), neck(4, 0, -6, -8), body(2), jaw(30), arms(20, 34, 28, 10))),
                                (.57, add(stance(-.11, (.20, -.14)), neck(30, -16, 8, 10), body(10, 3), jaw(3), arms(40, 42, 42, 18))),
                                (.70, add(stance(-.08, (.10, -.08)), neck(10, -14, -10, -14, 8), body(2, -3), jaw(3), arms(18, 16, 18))), (1, stance(0))]
        f = keyed(k)
        self.put("attack", T, lambda t: add(f(t), self.tail(-.5 * f(t)["body"][0], 5, t)), n, False)
        self.hit = [a for a, p in k if p.get("jaw", [99])[0] < 30 and a > 0 or st == "axe" and a == .40][0] * T

    def leap(self):
        """Only the Velociraptor (same moves as the Deinonychus)."""
        s, air, arms, claw = self.stand, self.air, self.arms, self.sickle
        k = keyed([(0, s(0)), (.10, add(s(-.34), body(8), neck(10, -8), arms(-14))), (.24, add(air(0, -.5, 0, 40, 20), body(-14), neck(-4, 12), arms(10, 40, 30), self.tail(8))),
                   (.52, add(air(0, .55, .5, -62, -50), body(-30), jaw(26), neck(12, 14), arms(44, 70, 62, 24), self.tail(22), claw(62))),
                   (.76, add(air(0, .45, .23, -44, -24), body(-18), jaw(16), neck(16, 4), arms(40, 74, 62, 24), self.tail(12), claw(70))),
                   (.9, add(s(-.27), body(6), neck(6, -6), arms(20, 34, 30), self.tail(-4), claw(40))), (1, s(0))])
        self.put("leap", .8, k, 24, False)

        def pin(t):
            beat, peck = S(2 * t), max(0.0, S(t + 0.1)) ** 2
            return add(s(-.23 + .03 * beat, (.2, .04), -18), body(2 + 4 * peck, 2 * S(t), 3 * S(t)), jaw(22 * max(0, S(2 * t + .2))),
                       neck(34 + 22 * peck, 10 + 6 * peck, 0, 8 * beat * peck), self.tail(-2, 12, t), arms(22, 62 + 24 * beat, 56, 22 + 10 * beat), claw(74 + 6 * S(2 * t), 74 - 6 * S(2 * t)))
        self.put("pin", 1.0, pin, 24)

    # ---- everything else
    def calm(self):
        s, arms, tail, t0, st, w = self.stand, self.arms, self.tail, self.c["t"], self.c["strike"], self.c["wave"]
        quick = t0 < 1.1                        # small species look around in jerks, like birds
        e = .03 if quick else .09
        breathe = lambda t, k=1.0: add(body(.8 * k * S(t)), {"neck_1": [-.8 * k * S(t), 0, 0]})      # noqa: E731

        def looks(a, b, up=0, h=0):
            """to one side, hold, to the other, hold, back"""
            p, q = neck(up, h, a * .4, a * .7, a * .15), neck(up + 3, h, b * .4, b * .7, b * .15)
            return keyed([(0, neck(up, h)), (.12 - e, neck(up, h)), (.12 + e, p), (.38, p), (.44 + e, q), (.72, q), (.78 + e, neck(up, h)), (1, neck(up, h))])
        lk = looks(26, -30, -2)
        twitch = {"spinosaurus": 0, "baryonyx": 0, "tyrannosaurus": 5, "carnotaurus": 20}.get(self.sp, 4)
        self.put("idle", 5.0 * t0, lambda t: add(s(-.02 + .012 * S(t)), breathe(2 * t), lk(t), tail(0, w, t), jaw(3 * max(0, S(2 * t)) if not quick else 0),
                                                 arms(2 * S(2 * t) + (twitch * max(0, S(6 * t)) if .78 < t < .95 else 0), 0, 3 * S(2 * t))), 40)
        if self.claw:                           # one preening bout, claw taps and a shake of the wings
            look2 = keyed([(0, neck()), (.05, neck()), (.07, neck(-4, 0, 14, 26)), (.17, neck(-4, 0, 14, 26)), (.19, neck(2, 4, -8, -14)), (.27, neck(2, 4, -8, -14)),
                           (.30, neck(-6, -4)), (.36, neck(-6, -4)), (.43, neck(44, -14, 116, 34)), (.60, neck(44, -14, 116, 34)), (.66, neck(-2, 0)),
                           (.80, neck(-2, 0)), (.82, neck(-6, -4, -14, -30)), (.93, neck(-6, -4, -14, -30)), (.96, neck()), (1, neck())])
            nib = lambda t: max(0, S(18 * t)) if .43 < t < .60 else 0                                                       # noqa: E731
            wing = keyed([(a, {"w": [b, 0, 0]}) for a, b in ((0, 0), (.36, 0), (.43, 1), (.60, 1), (.66, 0), (1, 0))])
            self.put("idle", 10.0, lambda t: add(s(-.02 + .012 * S(2 * t)), breathe(4 * t), look2(t), neck(0, 5 * nib(t)), jaw(9 * nib(t)), tail(0, w, 2 * t),
                                                 self.arms(4 * wing(t)["w"][0], 22 * wing(t)["w"][0], 12 * wing(t)["w"][0], l=1, r=0),
                                                 self.arms(0, 9 * abs(S(9 * t)) if .68 < t < .78 else 0, 6 * abs(S(9 * t)) if .68 < t < .78 else 0),
                                                 self.sickle(26 * max(0, S(14 * t)) if .18 < t < .29 else 0, 0)), 100)
        rex = self.sp == "tyrannosaurus"
        if rex:                                 # slow: shifts its weight from foot to foot, tests the air, yawns once
            slow = keyed([(0, neck()), (.06, neck()), (.14, neck(-3, 2, 9, 14)), (.26, neck(-3, 2, 11, 18)), (.34, neck(8, 2)), (.46, neck(12, -4, -3, -4)), (.54, neck(-2, 0)),
                          (.60, neck(-14, -14)), (.67, neck(-16, -18)), (.73, neck(-2, 2)), (.80, neck(0, 2, -9, -14)), (.92, neck(0, 2, -10, -16)), (1, neck())])
            yawn = keyed([(0, jaw()), (.56, jaw()), (.64, jaw(40)), (.67, jaw(42)), (.73, jaw(0)), (.76, jaw(6)), (.79, jaw(0)), (1, jaw())])
            puff = lambda t: 2.5 * max(0, S(22 * t)) if .36 < t < .5 else 0                                                  # noqa: E731
            self.put("idle", 13.0, lambda t: add(s(-.03 + .012 * S(2 * t)), body(0, 1.5 * S(t), 2.5 * S(t)), breathe(4 * t, 1.3), slow(t), neck(0, puff(t), 0, 0, -2 * S(t)), yawn(t),
                                                 jaw(puff(t)), tail(0, w * 1.6, t), arms(2 * S(2 * t) + (7 * max(0, S(12 * t)) if .80 < t < .92 else 0), 0, 4 * S(2 * t))), 104)
        al = looks(34, -34, -16, 8)
        self.put("alert", 4.0 * t0, lambda t: add(s(.015), body(-8), jaw(), breathe(2 * t), al(t), tail(6, w * .4, 2 * t), arms(-4)), 32)
        # threat: each one shows what it has
        if st == "heron":                       # side on, sail in view, jaws open, arms spread
            d = lambda t: add(s(-.03 + .01 * S(2 * t)), body(-6, 10 * S(t), 4 * S(t)), jaw(28 + 4 * S(3 * t)), neck(-12, 8, 0, 10 * S(t)), arms(30, 30, -10), tail(6, 12, t))
        elif self.sp == "dilophosaurus":        # head down and crests forward, nodding
            d = lambda t: add(s(-.05), body(4, 4 * S(t)), jaw(14 + 8 * S(2 * t)), neck(-14 + 10 * S(2 * t), 22 + 8 * S(2 * t), 0, 12 * S(t), 10 * S(t)), arms(24, 34, 10), tail(6, 10, t))
        elif self.sp == "carnotaurus":          # horns first, stamping
            d = lambda t: add(s(-.04, (.05 * S(t), -.05 * S(t))), body(6 + 2 * S(2 * t)), jaw(18 + 6 * S(2 * t)), neck(10, 14 + 6 * S(2 * t), 0, 6 * S(t)), arms(30 * S(3 * t), 20), tail(8, 6, t))
        elif rex:                               # shows its size: head low and forward, jaws open, heavy rocking from foot to foot
            d = lambda t: add(s(-.09 + .025 * S(2 * t), (.16 + .03 * S(t), -.12)), body(9 + 3 * S(2 * t), 6 * S(t), 4 * S(t)), jaw(34 + 5 * S(4 * t)),
                              neck(-12, 2 + 4 * S(2 * t), 0, 12 * S(t), 5 * S(t + .25)), arms(16, 14, 8), tail(2, 14, t + .5))
        else:
            o = 52 if self.sp in ("velociraptor", "oviraptor", "microraptor") else 16
            d = lambda t: add(s(-.07 + .02 * S(2 * t), (.06, -.06)), body(6 + 2 * S(t), 4 * S(t)), jaw(30 + 5 * S(2 * t)), neck(-14, 2 + 3 * S(2 * t), 0, 8 * S(t)), arms(30, o, o * .9, 18), tail(4, 10, t),
                              self.sickle(22 * max(0, S(2 * t))))
        self.put("display", (2.1 if rex else 1.6) * t0, d, 24)
        ck = keyed([(0, s(0)), (.18, add(s(-.04), neck(14, 6), body(6))), (.38, add(s(0), neck(-20, -14), body(-7), jaw(34), arms(10, 10))),
                    (.72, add(s(0), neck(-14, -14), body(-5), jaw(30), arms(10, 12))), (1, s(0))])
        self.put("call", 1.7 * t0, lambda t: add(ck(t), jaw(3 * S(9 * t) if .4 < t < .7 else 0), tail(0, 4, t)), 28, False)
        if rex:                                 # the roar: fills its chest, then leans into it with the whole body trembling
            ck = keyed([(0, s(0)), (.16, add(s(.0), neck(-10, 14), body(-8), tail(-5), arms(-6))), (.30, add(s(-.10, (.16, -.10)), neck(6, -18), body(8), jaw(46), arms(18, 14, 8), tail(3))),
                        (.52, add(s(-.10, (.16, -.10)), neck(0, -22, 8, 10, 4), body(6, 3), jaw(48), arms(20, 16, 8), tail(3.5, 6))),
                        (.72, add(s(-.09, (.16, -.10)), neck(0, -20, -8, -10, -4), body(5, -3), jaw(42), arms(16, 14, 8), tail(3, -6))),
                        (.84, add(s(-.04, (.06, -.04)), neck(6, 0), body(3), jaw(8), tail(2))), (1, s(0))])
            shake = lambda t: 1.0 if .30 < t < .74 else 0                                                                    # noqa: E731
            self.put("call", 3.4, lambda t: add(ck(t), jaw(2.5 * shake(t) * S(17 * t)), neck(0, 1.2 * shake(t) * S(17 * t), 0, 0, 1.5 * shake(t) * S(13 * t))), 68, False)
        # feeding: the snout really reaches the ground (reach)
        base = add(s(-.16, (.24, -.12) if self.claw or rex else (.16, -.10)), self.sickle(62, 0))     # one foot holds the food
        mantle = arms(8, 30, 22, 8) if self.claw else arms(-4)
        down, shut, mid = self.reach(base, 40, jaws=22), self.reach(base, 40), add(body(6), neck(12, -16))
        lift = {"clamp": add(body(-4), neck(-12, -20)), "axe": add(body(0), neck(-4, -6))}.get(st, add(body(-2), neck(-4, -26)))
        tug = lambda y: add(shut, neck(-3, 0, y * .4, y, y))                                                              # noqa: E731
        rip = keyed([(0, down), (.10, shut), (.17, tug(9)), (.24, tug(-9)), (.31, tug(6)), (.45, add(mid, jaw(2))), (.56, add(lift, jaw(18))), (.63, add(lift, jaw(2))),
                     (.70, add(lift, jaw(14))), (.76, add(lift, jaw(2))), (.86, mid), (1, down)])
        self.put("eat", 2.6 * t0, lambda t: add(base, rip(t), tail(-.45 * rip(t)["body"][0] + 2, w * .6, 2 * t), mantle, arms(0, 5 * S(2 * t) if self.claw else 0)), 36)
        sip = keyed([(0, down), (.12, shut), (.26, down), (.34, shut), (.52, add(lift, jaw(3))), (.62, add(lift, jaw(7))), (.74, add(lift, jaw(2))), (1, down)])
        self.put("drink", 3.0 * t0, lambda t: add(base, self.sickle(-62, 0), sip(t), tail(-.45 * sip(t)["body"][0] + 2, w * .4, t), arms(-4)), 30)
        sb = s(-.10, (.06, -.06))
        nose = self.reach(sb, 30, gap=self.H * .10)
        self.put("sniff", 2.2 * t0, lambda t: add(sb, nose, neck(-2 + 2 * S(4 * t), 0, 8 * S(t), 10 * S(t)), jaw(2 * max(0, S(4 * t))), tail(-.35 * nose["body"][0], w * .6, t)), 26)
        # sitting on the whole foot, belly on the ground; sleep: big ones with the chin down, small ones curled like Mei long
        hip = self.H - self.belly + .5

        def sit(side=0):
            r = hip - self.H
            z = lambda leg: leg.l3 + leg.l2 * .25                                                                         # noqa: E731
            return add(root(r), self.L.solve(z(self.L), self.L.y0, -82, 0, r), self.R.solve(z(self.R), self.R.y0, -82, 0, r))
        for flat in range(0, -40, -1):          # the tail comes to lie on the ground
            p = add(sit(), body(2), tail(flat))
            rot = {b: v for b, v in p.items() if b != "root"}
            if p["root"][1] + min(-q[1] for n in self.m.order if n.startswith("tail") for c in self.m.parts[n].cubes for q in self.m.cube_corners(n, c, rot).values()) < .4:
                break
        gz = looks(26, -26, 6, 0)
        self.put("rest", 6.0 * t0, lambda t: add(sit(), body(2), jaw(), breathe(2 * t), gz(t), tail(flat, w * .4, t), arms(-52, 0, -50, 90) if self.claw else arms(-8)), 36)
        if quick and self.sp != "dilophosaurus":
            curl = {"neck_1": [34, 62, 0], "neck_2": [20, 58, 0], "head": [-24, 34, 0], "tail_1": [0, 24, 0], "tail_2": [0, 38, 0], "tail_3": [0, 36, 0], "tail_4": [0, 30, 0]}
        else:
            for a in range(0, 90, 2):
                chin = neck(a, -2 - a)
                if self.head_low(add(sit(), body(2), chin)) <= .3:
                    break
            curl = add(chin, {"neck_1": [0, 10, 0], "neck_2": [0, 10, 0], "head": [0, 8, 0]}, {f"tail_{i}": [0, 13, 0] for i in (1, 2, 3, 4)})
        self.put("sleep", 5.0 * t0, lambda t: add(sit(), body(2 + .5 * S(t)), jaw(), curl, tail(flat), {"neck_1": [-.5 * S(t), 0, 0]}, arms(-52, 0, -50, 90) if self.claw else arms(-10)), 16)
        # play: hops for the small ones, a heavy bounce with head tosses for the big ones
        j = .24 if self.claw else .16 if quick else .03
        up = lambda: add(self.air(j, 0, .10, 20, 25), body(-6), arms(14, 44 if self.claw else 26, 28 if self.claw else 20), neck(-6)) if quick else add(s(.0, (.04, -.04)), body(-8), neck(-18, -10, 10, 14), jaw(16))   # noqa: E731
        pk = keyed([(0, s(0)), (.15, add(s(-.16), body(9), neck(-6, -6))), (.35, up()), (.5, add(s(-.16), body(11, 5), jaw(14), neck(-8, -8, 0, 16), tail(0, 12))),
                    (.7, up()), (.84, add(s(-.11), body(8, -5), neck(-4, -4, 0, -16), tail(0, -12))), (1, s(0))])
        self.put("play", 1.5 * t0, pk, 28, False)
        self.put("headbutt", .9 * t0, keyed([(0, s(0)), (.25, add(s(-.03, (-.05, .05)), neck(-16, 10), body(-6), jaw(12))), (.45, add(s(-.06, (.10, -.08)), neck(18, 14), body(12), jaw(6))),
                                             (.6, add(s(-.06, (.10, -.08)), neck(14, 12), body(9))), (1, s(0))]), 20, False)
        self.put("rub", 2.5 * t0, lambda t: add(s(-.05), body(0, 4 * S(t), 4 + 4 * S(t)), jaw(), neck(-4, 0, 14 + 10 * S(t), 12, 8), tail(-2, w * 1.5, t)), 24)

    def clear(self, a):
        """Head and hands that would go through the floor are lifted just enough."""
        B = a["bones"]
        for k in B["root"]["position"]:
            rot, pos = BA.pose_from_anim(a, float(k))
            low = lambda ns: pos["root"][1] + min(-p[1] for n in ns for c in self.m.parts[n].cubes for p in self.m.cube_corners(n, c, rot).values())   # noqa: E731
            tails = [n for n in self.m.order if n.startswith("tail")]
            for names, joints, d in ((tails, tails[:1], 1.5), (("head", "jaw"), ("neck_1", "neck_2"), -1.5), (("l_forearm", "l_hand"), ("l_arm",), -1.5), (("r_forearm", "r_hand"), ("r_arm",), -1.5)):
                joints = [j for j in joints if k in B.get(j, {}).get("rotation", {})]
                for _ in range(60):
                    if not joints or low(names) >= 0:
                        break
                    for j in joints:
                        B[j]["rotation"][k][0] = round(B[j]["rotation"][k][0] + d, 2)
                        rot[j] = B[j]["rotation"][k]

    def make(self):
        for g in ("walk", "run", "stalk"):
            self.gait(g)
        self.attack()
        if self.sp == "velociraptor":
            self.leap()
        self.calm()
        lows = {}
        for a in self.A.values():
            self.clear(a)
            hide(self.m, a, (self.L, self.R))
        for n, a in self.A.items():             # nothing through the floor; lying poses rest on it
            T, keys = a["animation_length"], a["bones"]["root"]["position"]
            lo = {}
            for k in keys:
                rot, pos = BA.pose_from_anim(a, float(k))
                lo[k] = min(-p[1] for b in self.m.order for c in self.m.parts[b].cubes for p in BA.corners(self.m, b, c, rot, pos).values())
            if n in ("rest", "sleep"):
                d = min(lo.values())
                for v in keys.values():
                    v[1] = round(v[1] - float(d), 2)
                lo = {k: x - d for k, x in lo.items()}
            lows[n] = round(float(min(lo.values())), 1)
        return lows


if __name__ == "__main__":
    for sp in sys.argv[1:] or C:
        mk = Maker(sp)
        lows = mk.make()
        path = K.ASSETS / "animations" / "entity" / f"{sp}.animation.json"
        path.write_text(json.dumps({"format_version": "1.8.0", "animations": {f"animation.{sp}.{n}": a for n, a in mk.A.items()}}, indent=1) + "\n", encoding="utf-8")
        print(f"{sp:15} m/s", {k: round(v, 2) for k, v in mk.speed.items()}, "hit", round(mk.hit * 20, 1), "ticks | below floor (px)", {n: v for n, v in lows.items() if v < -.3})
