#!/usr/bin/env python3
"""InGen Genes 2.0.62 - own animations for the four-legged herbivores, feet first like gait57.py.

  py -3 scripts/pipeline/s26/gen_herbivores62.py [species ...]      then dead_pose58.py and gait_table57.py

Each foot follows a path on the ground and the two joints above it are solved (elbows bend back, knees forward). When
the trunk pitches, the shoulders move with it ("position" keys on the front legs), so an animal can even rear up.

What differs (hypotheses where fossils cannot decide):
  triceratops      heavy trot; lowers the head and throws it up with the horns (Farke 2009: horn wounds between rivals)
  stegosaurus      never airborne; turns round and swings the tail spikes (Carpenter 2005: spike hole in an Allosaurus)
  ankylosaurus     low and wide; swings the club from side to side (Arbour 2009)
  brachiosaurus    stiff column legs, always three feet down; stamps
  diplodocus       cracks the tail like a whip (Myhrvold & Currie 1997)
  parasaurolophus  walks on four, runs on two; calls with the crest; stamps with the fore feet when cornered
  iguanodon        walks on four, runs on two; half rears and stabs with the thumb spike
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
from gait57 import dirv, smooth                       # noqa: E402
from over62 import over                               # noqa: E402
from gen_theropods61 import S, add, keyed, DEFS       # noqa: E402

# gait: seconds, stance stride (parts of the hind hip height), duty, foot lift, bob, nod, sway, heel lift, biped
# phase of the legs: bl, fl, br, fr.  t = tempo of the slow poses, w = tail swing, hit = game ticks until the blow lands
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
C = {
    "triceratops": dict(walk=(1.25, .58, .68, .16, .012, 1.0, 2.5, 18, WALK), run=(.50, .74, .42, .22, .035, 2.0, 1.5, 26, TROT), t=1.3, w=5, fight="horns"),
    "stegosaurus": dict(walk=(1.35, .46, .70, .13, .010, .8, 3.0, 16, WALK), run=(.62, .54, .52, .17, .018, 1.5, 2.5, 22, TROT), t=1.4, w=7, fight="spikes"),
    "ankylosaurus": dict(walk=(1.10, .74, .70, .18, .012, .6, 3.5, 14, WALK), run=(.50, .84, .50, .24, .020, 1.2, 3.0, 20, TROT), t=1.4, w=6, fight="club"),
    "brachiosaurus": dict(walk=(2.40, .68, .72, .12, .008, .7, 1.5, 10, WALK), run=(1.35, .78, .60, .15, .014, 1.0, 1.2, 12, WALK), t=2.0, w=5, fight="stamp"),
    "diplodocus": dict(walk=(1.80, .58, .71, .13, .008, .7, 2.0, 12, WALK), run=(.95, .68, .59, .16, .014, 1.0, 1.5, 16, WALK), t=1.8, w=8, fight="whip"),
    "parasaurolophus": dict(walk=(1.25, .62, .66, .16, .015, 1.2, 2.5, 30, WALK), run=(.54, .98, .36, .30, .045, 2.0, 2.0, 46, None), t=1.2, w=5, fight="hooves"),
    "iguanodon": dict(walk=(1.35, .60, .67, .15, .014, 1.2, 2.5, 28, WALK), run=(.66, .90, .42, .26, .035, 2.0, 2.0, 42, None), t=1.3, w=5, fight="thumbs"),
}
LEGS = ("bl", "fl", "br", "fr")


def rot2(z, y, a):
    a = math.radians(a)
    return z * math.cos(a) + y * math.sin(a), -z * math.sin(a) + y * math.cos(a)


class QLeg:
    def __init__(self, m, name):
        p, self.name = m.parts, name
        self.names = [f"{name}_{n}" for n in ("upper", "lower", "foot")]
        self.hz, self.hy = p[self.names[0]].pivot[2], p[self.names[0]].pivot[1]
        self.rest = [p[n].rot[0] for n in self.names]
        a, b = p[self.names[1]].pivot, p[self.names[2]].pivot
        self.l1, self.l2 = math.hypot(a[1], a[2]), math.hypot(b[1], b[2])
        self.o1, self.o2 = math.degrees(math.atan2(-a[2], -a[1])), math.degrees(math.atan2(-b[2], -b[1]))
        self.bend = 1 if name[0] == "f" else -1                # elbow back, knee forward
        z, y = [self.l1 * v for v in dirv(self.rest[0] + self.o1)]
        z2, y2 = [self.l2 * v for v in dirv(self.rest[0] + self.rest[1] + self.o2)]
        az, ay = self.hz + z + z2, self.hy + y + y2            # ankle at rest
        pts = [q for c in p[self.names[2]].cubes for q in m.cube_corners(self.names[2], c).values()]
        self.tz = max(-q[2] for q in pts) - 1.0                # ground contact, just behind the toe tips
        self.fz, self.fh = self.tz - az, ay
        self.flat = sum(self.rest)
        self.long = self.l1 + self.l2

    def ankle(self, dz, up, pitch):
        rz, ry = rot2(self.fz, -self.fh, pitch)
        return self.tz + dz - rz, up - ry

    def need(self, dz, up, pitch, sh=(0, 0)):
        """how far the hip must come down for the foot to be there"""
        az, ay = self.ankle(dz, up, pitch)
        h = az - self.hz - sh[0]
        return self.hy + sh[1] - ay - math.sqrt(max(0.0, (self.long * .996) ** 2 - h * h))

    def solve(self, dz=0.0, up=0.0, pitch=0.0, root=0.0, sh=(0, 0)):
        az, ay = self.ankle(dz, up, pitch)
        az, ay = az - self.hz - sh[0], ay - self.hy - root - sh[1]
        d = max(abs(self.l1 - self.l2) * 1.02 + .3, min(math.hypot(az, ay), self.long * .998))
        line = math.degrees(math.atan2(-az, -ay))
        k = (self.l1 ** 2 + d * d - self.l2 ** 2) / (2 * self.l1 * d)
        up_a = line + self.bend * math.degrees(math.acos(max(-1, min(1, k))))
        kz, ky = [self.l1 * v for v in dirv(up_a)]
        f = d / max(1e-6, math.hypot(az, ay))
        low = math.degrees(math.atan2(-(az * f - kz), -(ay * f - ky)))
        t, s = up_a - self.o1, low - self.o2
        out = {n: [a, 0, 0] for n, a in zip(self.names, (t - self.rest[0], s - t - self.rest[1], self.flat + pitch - s - self.rest[2]))}
        out[self.names[0] + "@pos"] = [0, sh[1], -sh[0]]
        return out


def root(y=0):
    return {"root@pos": [0, y, 0]}


def spin(y):
    """turns the whole animal"""
    return {"root": [0, y, 0]}


def body(x=0, y=0, z=0):
    return {"body": [x, y, z]}


def jaw(a=0):
    return {"jaw": [a, 0, 0]}


def ease(k):
    f = keyed(k)
    return f


class Maker:
    def __init__(self, sp):
        self.sp, self.c = sp, C[sp]
        self.m, _, geo = MM.load(sp)
        assert abs(geo["bl_upper"]["pivot"][1] - self.m.parts["bl_upper"].pivot[1]) < .02
        self.legs = {n: QLeg(self.m, n) for n in LEGS}
        self.H = self.legs["bl"].hy
        self.by = self.m.parts["body"].pivot[1]
        num = lambda k: float(re.search(rf'{k}\.put\("{sp}", ([\d.]+)F\)', DEFS)[1])             # noqa: E731
        self.px = num("SCALE") * num("STRETCH") / 16
        self.necks = [n for n in self.m.order if re.fullmatch(r"neck_\d", n)]
        self.tails = [n for n in self.m.order if re.fullmatch(r"tail_\d", n)]
        self.belly = min(-p[1] for c in self.m.parts["body"].cubes for p in self.m.cube_corners("body", c).values())
        self.A, self.speed = {}, {}

    # ---- building blocks
    def neck(self, a=0, h=0, y=0, hy=0, roll=0):
        k = len(self.necks)
        return {**{n: [a / k, y / k, 0] for n in self.necks}, "head": [h, hy, roll]}

    def tail(self, x=0, y=0, t=None, lag=.08):
        """x and y are the total bend; the wave runs to the tip"""
        k = len(self.tails)
        return {n: [x / k, (y if t is None else y * 2 * S(t - lag * i)) / k, 0] for i, n in enumerate(self.tails)}

    def shoulder(self, pitch, leg):
        """how far the trunk, pitched by that angle, carries the top of the leg (forward, up)"""
        a = self.m.parts["body"]
        z, y = leg.hz, leg.hy - self.by
        nz, ny = rot2(z, y, pitch)
        return nz - z, ny - y

    def stand(self, y=0.0, pitch=0.0, **feet):
        """feet: bl=(forward, up, pitch) in parts of the hip height; everything else stays planted"""
        H = self.H
        F = {n: (feet.get(n, (0, 0, 0))[0] * H, feet.get(n, (0, 0, 0))[1] * H, feet.get(n, (0, 0, 0))[2]) for n in LEGS}
        sh = {n: self.shoulder(pitch, l) for n, l in self.legs.items()}
        r = y * H
        for n, l in self.legs.items():
            if F[n][1] <= 0:
                r = min(r, -l.need(*F[n], sh[n]))
        return add(root(r), body(pitch), *[l.solve(*F[n], r, sh[n]) for n, l in self.legs.items()])

    def low(self, pose, names):
        rot = {b: v for b, v in pose.items() if "@" not in b}
        pos = {b[:-4]: v for b, v in pose.items() if b.endswith("@pos")}
        return pos.get("root", (0, 0, 0))[1] + min(-p[1] for n in names for c in self.m.parts[n].cubes for p in BA.corners(self.m, n, c, rot, {}).values())

    def reach(self, stance, slope, gap=.4, jaws=0):
        pitch = stance["body"][0]
        for a in range(0, 200, 2):
            p = add(self.neck(a, slope - pitch - a), jaw(jaws))
            if self.low(add(stance, p), ("head", "jaw")) <= gap:
                return p
        raise SystemExit(f"{self.sp}: the head does not reach the ground")

    def put(self, name, length, pose, n=16, loop=True):
        zero = add(self.tail(), self.neck(), jaw(), body(), root())
        bones = {}
        for i in range(n + 1):
            p = add(zero, pose(i / n))
            for b, v in p.items():
                b, ch = (b[:-4], "position") if b.endswith("@pos") else (b[:-4], "scale") if b.endswith("@scl") else (b, "rotation")
                bones.setdefault(b, {}).setdefault(ch, {})[f"{round(length * i / n, 4):g}"] = [round(float(x), 2) for x in v]
        self.A[name] = {"animation_length": round(length, 3), **({"loop": True} if loop else {}), "bones": bones}

    # ---- walking
    def step(self, leg, f, stride, duty, lift, heel):
        """(forward, up, pitch) of the foot at phase f (0 = touch down)"""
        if f < duty:
            k = f / duty
            off = max(0.0, (k - .6) / .4)
            return stride * (.5 - k), 0.0, heel * smooth(off)
        k = (f - duty) / (1 - duty)
        return stride * (smooth(k) - .5), lift * math.sin(math.pi * k) ** .9, heel * (1 - smooth(k)) + heel * .8 * math.sin(math.pi * k) - 6 * math.sin(math.pi * k) * k

    def gait(self, name):
        T, stride, duty, lift, bob, nod, sway, heel, order = self.c[name]
        H, biped = self.H, order is None
        stride, lift, bob = stride * H, lift * H, bob * H
        ph = dict(zip(LEGS, order or (0, .5, .5, 0)))
        lean = 4 if biped else 0
        walkers = [n for n in LEGS if not (biped and n[0] == "f")]
        trot = order is TROT or biped
        beat = 2 if trot else 4
        drop = 0.0
        for i in range(60):
            for n in walkers:
                f = (i / 60 + ph[n]) % 1
                if f < duty:
                    drop = max(drop, self.legs[n].need(*self.step(None, f, stride, duty, lift, heel), self.shoulder(lean, self.legs[n])))
        drop += bob + .2

        def pose(t):
            r = -drop + bob * math.cos(2 * math.pi * 2 * (t - duty / 2 + .25)) if trot else -drop + bob * S(4 * t)
            dip = nod * S(2 * t + .1)
            pitch = lean + dip * .4
            out = [root(r), body(pitch, sway * .6 * S(t), sway * .7 * S(t + .25))]
            for n, l in self.legs.items():
                sh = self.shoulder(pitch, l)
                if n in walkers:
                    sh = (sh[0], sh[1] - 2) if biped else sh       # keeps the thigh inside the back
                    out.append(l.solve(*self.step(l, (t + ph[n]) % 1, stride, duty, lift, heel), r, sh))
                else:                                          # fore legs tucked while running on two
                    s = 5 * S(t + ph[n])
                    out.append({l.names[0]: [30 + s, 0, 0], l.names[1]: [-112 + s, 0, 0], l.names[2]: [62, 0, 0], l.names[0] + "@pos": [0, sh[1], -sh[0]]})
            out.append(self.neck((10 if biped else 0) - dip * .6, -(10 if biped else 0) - lean + dip * .3, -sway * .6 * S(t), 0, -sway * .7 * S(t + .25)))
            out.append(self.tail((-lean * .7 if biped else 0) + .8 * S(2 * t), self.c["w"], t))
            return add(*out)
        self.put(name, T, pose, 20 if not (order is WALK) else 24)
        self.speed[name] = stride / duty * self.px / T
        return pose

    # ---- fighting: the blow lands at hit seconds (DinoHuntGoal.biteTicks)
    def attack(self):
        st, f, n, tl = self.c["fight"], self.stand, self.neck, self.tail
        if st == "horns":                       # head down, shove forward, throw it up
            T, hit, k = .95, .315, [(0, f()), (.20, add(f(-.06, 3, fl=(-.05, 0, 0), fr=(.05, 0, 0)), n(16, 14), tl(-6))),
                                    (.335, add(f(-.04, 2, fl=(.10, 0, 0), fr=(-.04, 0, 0)), n(2, 12, 0, 0, 0), tl(4))),
                                    (.50, add(f(.0, -5, fl=(.10, 0, 0), fr=(-.04, 0, 0)), n(-22, -16, 0, 10, 8), tl(8))), (.70, add(f(-.01, -2), n(-10, -6, 0, -6, -6))), (1, f())]
        elif st in ("spikes", "club", "whip"):  # turns its back quickly, the tail follows and whips round
            T, hit = (1.15, .42) if st != "whip" else (1.4, .5)
            h = hit / T
            trn, swing = (148, 66) if st == "club" else (148, 66) if st == "spikes" else (140, 74)
            a = lambda y, b, t, x=0, c=-.03: add(f(c, 0, fl=(.05, 0, 0), br=(-.05, 0, 0)), spin(y), body(0, b), n(0, 0, -b * 2, -b), tl(x, t))                      # noqa: E731
            k = [(0, f()), (h * .62, a(trn * .72, 6, -swing * .9)), (h, a(trn, -6, swing)), (h + .12, a(trn * 1.1, -8, swing * 1.35)), (h + .30, a(trn * .5, 4, -swing * .4)), (1, f())]
        elif st == "stamp":                     # lifts one column of a leg and brings it down
            T, hit, k = 1.3, .5, [(0, f()), (.26, add(f(-.01, -4, fr=(.10, .24, 10)), n(-14, 4), tl(-4))), (.385, add(f(-.04, 2, fr=(.16, 0, 0)), n(10, 4), tl(4))),
                                  (.50, add(f(-.04, 2, fr=(.16, 0, 0)), n(12, 2), tl(2))), (.75, add(f(-.02, 0, fr=(.06, .06, 10)), n(0, 0))), (1, f())]
        elif st == "hooves":                    # half rears and stamps with both fore feet
            T, hit, k = 1.0, .35, [(0, f()), (.10, add(f(-.06, 4), n(6, 0))), (.24, add(f(-.04, -22, fl=(.10, .34, 30), fr=(.06, .28, 30)), n(-4, 18), jaw(12), tl(16))),
                                   (.35, add(f(-.05, 3, fl=(.12, 0, 0), fr=(.06, 0, 0)), n(6, -4), tl(-4))), (.5, add(f(-.05, 3, fl=(.12, 0, 0), fr=(.06, 0, 0)), n(4, -4))), (1, f())]
        else:                                   # rears a little, thumb spikes forward and down
            T, hit, k = 1.0, .35, [(0, f()), (.10, add(f(-.06, 4), n(6, 0))), (.24, add(f(-.04, -20, fl=(.16, .42, -10), fr=(.12, .36, -10)), n(0, 16), jaw(10), tl(14))),
                                   (.35, add(f(-.05, -8, fl=(.42, .26, 30), fr=(.10, .20, 20)), n(8, 6), tl(6))), (.48, add(f(-.05, -2, fl=(.30, .06, 20), fr=(.10, 0, 0)), n(6, 0))), (1, f())]
        fn = keyed(k)
        self.put("attack", T, fn, 28, False)
        self.hit = hit

    # ---- everything else
    def calm(self):
        f, n, tl, t0, w, sp = self.stand, self.neck, self.tail, self.c["t"], self.c["w"], self.sp
        giant, duck = sp in ("brachiosaurus", "diplodocus"), self.c["fight"] in ("hooves", "thumbs")
        breathe = lambda t: {"body": [.35 * S(t), 0, .5 * S(t)]}                                                          # noqa: E731
        chew = lambda t: jaw(5 * max(0, S(t)))                                                                            # noqa: E731

        def looks(a, up=0, h=0):
            q = .6 if giant else 1
            p, r = n(up, h, a * q, a * .7), n(up + 3, h, -a * q, -a * .6)
            return keyed([(0, n(up, h)), (.10, n(up, h)), (.20, p), (.38, p), (.52, r), (.72, r), (.84, n(up, h)), (1, n(up, h))])
        lk = looks(22)
        # now and then one hind leg rests on the toe
        ease_leg = lambda t: .5 - .5 * math.cos(2 * math.pi * min(1, max(0, (t - .45) / .5)))                             # noqa: E731
        self.put("idle", 6.0 * t0, lambda t: add(f(-.012 - .006 * S(2 * t), bl=(.03 * ease_leg(t), 0, 14 * ease_leg(t))), breathe(2 * t), lk(t),
                                                 chew(12 * t) if t < .4 else jaw(), tl(0, w * 1.3, 2 * t)), 48)
        al = looks(30, -16 if not giant else -8, 8)
        self.put("alert", 4.2 * t0, lambda t: add(f(0, -1.5), al(t), tl(8, w * .4, 2 * t)), 32)
        # threat
        if sp == "triceratops":                 # frill up, paws the ground
            d = lambda t: add(f(-.03, 3, fr=(-.10 * S(2 * t) + .02, max(0, .07 * S(2 * t + .25)), 8)), n(14, 16 + 3 * S(2 * t), 0, 10 * S(t), 10 * S(t)), jaw(8), tl(6, 10, t))
        elif sp == "stegosaurus":               # side on, all plates in view, tail ready
            d = lambda t: add(f(-.02), spin(70), n(-4, 0, -26, -22), tl(6, 42, t))
        elif sp == "ankylosaurus":              # crouches, club sweeping
            d = lambda t: add(f(-.14), spin(60), n(0, 4, -20, -18), tl(6, 46, t))
        elif sp == "brachiosaurus":
            d = lambda t: add(f(-.01, -3), n(-10 + 4 * S(2 * t), 10, 16 * S(t), 8 * S(t)), jaw(10), tl(6, 22, t))
        elif sp == "diplodocus":                # neck high, whip going
            d = lambda t: add(f(-.01, -3), n(-26, 24, 14 * S(t), 8 * S(t)), jaw(8), tl(10, 60, t, .14))
        elif sp == "parasaurolophus":           # crest up, bobbing
            d = lambda t: add(f(-.02, -2), n(-12 + 10 * S(2 * t), 14 + 8 * S(2 * t), 0, 12 * S(t)), jaw(10 + 5 * S(2 * t)), tl(8, 14, t))
        else:                                   # half up, thumbs in view
            d = lambda t: add(f(-.03, -16, fl=(.14 + .04 * S(2 * t), .36, -10), fr=(.14 - .04 * S(2 * t), .34, -10)), n(-4, 14, 0, 10 * S(t)), jaw(10), tl(12, 12, t))
        self.put("display", 1.8 * t0, d, 24)
        u = -20 if not giant else -10
        ck = keyed([(0, f()), (.2, add(f(-.03, 1), n(8, 4))), (.4, add(f(0, -2), n(u, -10), jaw(22))), (.74, add(f(0, -2), n(u, -10), jaw(20))), (1, f())])
        self.put("call", (2.0 if not duck else 2.4) * t0, lambda t: add(ck(t), jaw(2.5 * S(9 * t) if .42 < t < .72 else 0), tl(0, w, t)), 30, False)
        # feeding, drinking, smelling: the mouth really reaches the ground
        base = self.feed() if hasattr(self, "feed") else f(-.05 if not giant else -.01, 2, fl=(.06, 0, 0), fr=(-.06, 0, 0))
        dn = self.reach(base, 52 if sp not in ("triceratops", "ankylosaurus", "stegosaurus") else 38)
        half = {b: [x * .72 for x in v] for b, v in dn.items()}
        crop = keyed([(0, dn), (.06, add(dn, jaw(12))), (.10, add(dn, n(1))), (.15, add(dn, n(-5, -5, 0, 5))), (.21, add(dn, jaw(12))), (.25, add(dn, n(1))), (.31, add(dn, n(-6, -6, 0, -6))),
                      (.42, half), (.86, half), (1, dn)])
        self.put("eat", 3.4 * t0, lambda t: add(base, crop(t), chew(14 * t) if .42 < t < .86 else jaw(), tl(0, w, 2 * t)), 48)
        sip = keyed([(0, dn), (.5, dn), (.62, half), (.80, half), (1, dn)])
        self.put("drink", 3.6 * t0, lambda t: add(base, sip(t), jaw(4 * max(0, S(10 * t)) if t < .5 else 0), tl(0, w * .7, t)), 36)
        nose = self.reach(base, 30, gap=self.H * .10)
        self.put("sniff", 2.4 * t0, lambda t: add(base, nose, n(1.5 * S(4 * t), 0, 10 * S(t), 10 * S(t)), tl(0, w * .7, t)), 26)
        # lying: belly on the ground, legs folded under, tail down
        drop = self.belly - .3

        def fold(l):
            """folded leg: best angles by trying them all; nothing under the floor or above the back"""
            best, d = None, 1 if l.name[0] == "f" else -1
            for s in (0, 2, 4):
                for a in range(20, 101, 10):
                    for b in range(50, 111, 10):
                        for f in (0, 30, 60, 90):
                            t, u, w_ = d * a, -d * b, f if l.name[0] == "b" else -f
                            rot = {l.names[0]: [t - l.rest[0], 0, 0], l.names[1]: [u - t - l.rest[1], 0, 0], l.names[2]: [w_ * .5 - u - l.rest[2], 0, 0]}
                            pos = {"root": [0, -drop, 0], l.names[0]: [0, s, 0]}
                            lo = [min(-p[1] for c in self.m.parts[n_].cubes for p in BA.corners(self.m, n_, c, rot, pos).values()) for n_ in l.names]
                            cost = sum(3 * max(0, -v) for v in lo) + 3 * max(0, over(self.m, rot, pos, l.names[0]) + .3) + abs(lo[2]) * .4 + f * .01 + s * .3
                            if best is None or cost < best[0]:
                                best = cost, {**rot, l.names[0] + "@pos": [0, s, 0]}
            return best[1]
        folds = [fold(l) for l in self.legs.values()]

        def lie():
            return add(root(-drop), *folds)
        ln = lie()
        flat = 0
        for flat in range(0, -120, -2):
            if self.low(add(ln, tl(flat)), self.tails) < .4:
                break
        gz = looks(20, 4, 0)
        self.put("rest", 7.0 * t0, lambda t: add(ln, breathe(2 * t), gz(t), chew(16 * t) if t < .5 else jaw(), tl(flat, w * .5, t)), 40)
        chin = self.reach(add(ln, body()), 0, gap=.4)
        self.put("sleep", 6.0 * t0, lambda t: add(ln, chin, n(-.4 + .4 * S(t), 0, 16, 6), breathe(t), tl(flat, 34)), 16)
        # play: the light ones hop on the fore feet, the others toss the head and stamp
        hop = f(-.03, -10, fl=(.06, .16, 24), fr=(.02, .14, 24)) if duck or sp == "triceratops" else f(-.01, -3, fl=(.04, .10, 14))
        hop2 = f(-.03, -10, fl=(.02, .14, 24), fr=(.06, .16, 24)) if duck or sp == "triceratops" else f(-.01, -3, fr=(.04, .10, 14))
        pk = keyed([(0, f()), (.14, add(f(-.06, 3), n(8, 4))), (.32, add(hop, n(-14, -4, 0, 14, 8), jaw(10), tl(8, 20))), (.48, add(f(-.06, 3), n(8, 2, 0, -8), tl(0, -24))),
                    (.66, add(hop2, n(-14, -4, 0, -14, -8), jaw(10), tl(8, 20))), (.82, add(f(-.05, 2), n(4, 2), tl(0, -20))), (1, f())])
        self.put("play", 1.7 * t0, pk, 30, False)
        # shoving match: horns locked, shoulder push, or the giraffe-like swing of a long neck
        if giant:
            hk = keyed([(0, f()), (.25, add(f(-.01), n(6, 0, 34, 10))), (.45, add(f(-.02), body(0, -3), n(12, 0, -44, -14))), (.62, add(f(-.02), n(8, 0, -30, -8))), (1, f())])
        else:
            lo = 18 if sp == "triceratops" else 10
            hk = keyed([(0, f()), (.22, add(f(-.02, -1, fl=(-.05, 0, 0)), n(lo * .6, lo * .6))), (.42, add(f(-.07, 4, fl=(.12, 0, 0), fr=(-.03, 0, 0)), n(lo, lo * .8, 0, 0, 10))),
                        (.62, add(f(-.07, 4, fl=(.12, 0, 0), fr=(-.03, 0, 0)), n(lo * .8, lo * .5, 0, 0, -12))), (1, f())])
        self.put("headbutt", 1.0 * t0, hk, 22, False)
        self.put("rub", 2.8 * t0, lambda t: add(f(-.02), body(0, 2 * S(t), 2.5 + 2.5 * S(t)), n(0, 0, 12 + 8 * S(t), 10, 6), tl(0, w * 2, t)), 26)
        sl = self.c["walk"]                     # the stalk slot: a wary slow walk, head low (never used for hunting)
        self.c["stalk"] = (sl[0] * 1.5, sl[1] * .9, min(.78, sl[2] + .06), sl[3], sl[4] * .5, sl[5], sl[6], sl[7], WALK)
        self.gait("stalk")

    def clear(self, a):
        """Head and tail that would go through the floor are lifted just enough."""
        B = a["bones"]
        for k in list(B["root"]["position"]):
            rot, pos = BA.pose_from_anim(a, float(k))
            groups = ((self.tails + (["club"] if "club" in self.m.parts else []) + [n for n in self.m.order if n.startswith("spike")], self.tails[:1], 1.0),
                      (["head", "jaw"], self.necks, -1.0))
            for names, joints, d in groups:
                for _ in range(70):
                    if pos["root"][1] + min(-p[1] for n in names for c in self.m.parts[n].cubes for p in BA.corners(self.m, n, c, rot, {}).values()) >= -.05:
                        break
                    for j in joints:
                        v = B[j]["rotation"][k]
                        v[0] = round(v[0] + d, 2)
                        rot[j] = v

    def make(self):
        for g in ("walk", "run"):
            self.gait(g)
        self.attack()
        self.calm()
        lows = {}
        for name, a in self.A.items():
            self.clear(a)
            lo = 9.0
            for k in a["bones"]["root"]["position"]:
                rot, pos = BA.pose_from_anim(a, float(k))
                lo = min(lo, min(-p[1] for b in self.m.order for c in self.m.parts[b].cubes for p in BA.corners(self.m, b, c, rot, pos).values()))
            lows[name] = round(float(lo), 1)
        return lows


if __name__ == "__main__":
    for sp in sys.argv[1:] or C:
        mk = Maker(sp)
        lows = mk.make()
        path = K.ASSETS / "animations" / "entity" / f"{sp}.animation.json"
        path.write_text(json.dumps({"format_version": "1.8.0", "animations": {f"animation.{sp}.{n}": a for n, a in mk.A.items()}}, indent=1) + "\n", encoding="utf-8")
        print(f"{sp:16} m/s", {k: round(v, 2) for k, v in mk.speed.items()}, "hit", round(mk.hit * 20, 1), "ticks | floor (px)", {n: v for n, v in lows.items() if v < -.4 or v > .6})
