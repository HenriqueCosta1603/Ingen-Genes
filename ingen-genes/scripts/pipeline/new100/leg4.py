"""Hind leg of a long-footed mammal (2.0.74: giraffe and the like): thigh, shin, cannon bone and hoof or toes. Same interface as QLeg of gen_herbivores62.
The three long bones share the bending: the cannon bone leans with the line hip-fetlock and folds as the leg gets shorter, the two others are solved exactly. pitch = angle of the hoof."""
import math
import numpy as np
from gen_herbivores62 import QLeg, dirv, rot2


class Leg4:
    def __init__(self, m, name, fold=95):
        p, self.name = m.parts, name; self.fold = fold
        self.names = [f"{name}_{n}" for n in ("upper", "lower", "foot", "toe")]
        self.hz, self.hy = p[self.names[0]].pivot[2], p[self.names[0]].pivot[1]
        self.rest = [p[n].rot[0] for n in self.names]
        self.l1, self.l2, self.l3 = (-p[n].pivot[1] for n in self.names[1:])                        # the joints lie straight below one another in each bone
        self.w = [sum(self.rest[:i + 1]) for i in range(4)]                                          # world angles at rest
        z = self.hz + sum(l * dirv(a)[0] for l, a in zip((self.l1, self.l2, self.l3), self.w)); y = self.hy + sum(l * dirv(a)[1] for l, a in zip((self.l1, self.l2, self.l3), self.w))
        pts = [q for c in p[self.names[3]].cubes for q in m.cube_corners(self.names[3], c).values()]
        self.tz = max(-q[2] for q in pts) - .5; self.fz, self.fh = self.tz - z, y                      # contact near the tip of the hoof
        self.long = self.l1 + self.l2 + self.l3; dz, dy = z - self.hz, y - self.hy
        self.d0 = math.hypot(dz, dy); self.m0 = self.w[2] - math.degrees(math.atan2(-dz, -dy)); self.top = self.long * .985

    def fetlock(self, dz, up, pitch):
        rz, ry = rot2(self.fz, -self.fh, pitch); return self.tz + dz - rz, up - ry

    def need(self, dz, up, pitch, sh=(0, 0)):
        az, ay = self.fetlock(dz, up, pitch); h = az - self.hz - sh[0]
        return self.hy + sh[1] - ay - math.sqrt(max(0.0, self.top ** 2 - h * h))

    def solve(self, dz=0.0, up=0.0, pitch=0.0, root=0.0, sh=(0, 0)):
        az, ay = self.fetlock(dz, up, pitch); az, ay = az - self.hz - sh[0], ay - self.hy - root - sh[1]
        d = math.hypot(az, ay); line = math.degrees(math.atan2(-az, -ay))
        if d > self.top: az, ay, d = az * self.top / d, ay * self.top / d, self.top
        rel = self.m0 * (self.top - d) / (self.top - self.d0) if d > self.d0 else self.m0 - self.fold * (self.d0 - d) / self.d0
        for _ in range(60):                                                                            # the hock must stay within reach of thigh and shin
            a3 = line + rel; hz, hy = az - self.l3 * dirv(a3)[0], ay - self.l3 * dirv(a3)[1]; e = math.hypot(hz, hy)
            if e <= (self.l1 + self.l2) * .997: break
            rel -= 1
        e = max(abs(self.l1 - self.l2) * 1.02 + .3, min(e, (self.l1 + self.l2) * .998)); l2 = math.degrees(math.atan2(-hz, -hy))
        k = (self.l1 ** 2 + e * e - self.l2 ** 2) / (2 * self.l1 * e); a1 = l2 - math.degrees(math.acos(max(-1, min(1, k))))
        kz, ky = [self.l1 * v for v in dirv(a1)]; a2 = math.degrees(math.atan2(-(hz - kz), -(hy - ky)))
        W = (a1, a2, a3, self.w[3] + pitch); r = self.rest
        out = {n: [a, 0, 0] for n, a in zip(self.names, (W[0] - r[0], W[1] - W[0] - r[1], W[2] - W[1] - r[2], W[3] - W[2] - r[3]))}
        out[self.names[0] + "@pos"] = [0, sh[1], -sh[0]]
        return out

    def world(self, *a, roll=0, **k):
        """the pose with these world angles of thigh, shin, cannon bone and hoof (lying down)"""
        r = self.rest; b = (0, *a); return {n: [a[i] - (a[i - 1] if i else 0) - r[i], 0, roll if i == 0 else 0] for i, n in enumerate(self.names)}


def knee_forward(leg):
    """a fore leg whose visible joint is the wrist: it bends the other way than an elbow"""
    leg.bend = -1; return leg


def fore_world(leg, *a, roll=0):
    r = leg.rest; return {n: [a[i] - (a[i - 1] if i else 0) - r[i], 0, roll if i == 0 else 0] for i, n in enumerate(leg.names)}


def vault(mk, name):
    """walk and gallop on nearly straight legs: the trunk is as high as the legs on the ground allow at every moment, so it rises over each of them (Maker.gait keeps it at one height and lets long legs crouch)"""
    from gen_herbivores62 import LEGS, S, add, body, root
    T, stride, duty, lift, bob, nod, sway, heel, order = mk.c[name]; H = mk.H; stride, lift, bob = stride * H, lift * H, bob * H; ph = dict(zip(LEGS, order)); N = 96
    pit = lambda t: nod * .4 * S(2 * t + .1) if duty > .5 else nod * S(t + .05)
    feet = lambda t: {n: mk.step(None, (t + ph[n]) % 1, stride, duty, lift, heel) for n in LEGS}
    arch = getattr(mk, "arch", None)                                                                  # a spine that bends: the animal's shoulder() and bow() read mk.bend_

    def at(t):
        if arch: mk.bend_ = arch(name, t % 1)
        return pit(t)
    raw = [max([mk.legs[n].need(*mk.step(None, (i / N + ph[n]) % 1, stride, duty, lift, heel), mk.shoulder(at(i / N), mk.legs[n])) for n in LEGS if (i / N + ph[n]) % 1 < duty] or [-99]) for i in range(N)]
    fl = getattr(mk, "FLOOR", None)                                                                    # bent legs at rest: never higher than this many hip heights below the standing pose
    if fl is not None: raw = [v if v == -99 else max(v, fl * H + bob * S(4 * i / N)) for i, v in enumerate(raw)]
    lo = max(v for v in raw if v > -99) * .5; raw = [v if v > -99 else lo - bob for v in raw]; w = 5                    # nothing on the ground: in the air
    wide = [max(raw[(i + j) % N] for j in range(-w, w + 1)) for i in range(N)]; drop = [sum(wide[(i + j) % N] for j in range(-w, w + 1)) / (2 * w + 1) for i in range(N)]

    def pose(t):
        i = t % 1 * N; a = int(i) % N; r = -(drop[a] + (drop[(a + 1) % N] - drop[a]) * (i - int(i))) - .25 - getattr(mk, "CROUCH", {}).get(name, 0) * H; p = at(t); F = feet(t)
        return add(mk.bow() if arch else {}, root(r), body(p, sway * .6 * S(t), sway * .7 * S(t + .25)), *[l.solve(*F[n], r, mk.shoulder(p, l)) for n, l in mk.legs.items()], mk.neck(-p * .8, 0, -sway * .6 * S(t), 0, -sway * .7 * S(t + .25)), mk.tail(.8 * S(2 * t), mk.c["w"], t))
    mk.put(name, T, pose, 32); mk.speed[name] = stride / duty * mk.px / T
    return pose
