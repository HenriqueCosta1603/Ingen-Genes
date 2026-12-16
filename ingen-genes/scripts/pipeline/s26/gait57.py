"""InGen Genes 2.0.57 - feet first animation for the two-legged dinosaurs.

Up to 2.0.56 every leg joint was one sine wave, so the feet skated. Here the foot path is drawn first (flat on the
ground and moving back at a constant speed while it carries the animal, then lifted, toes curled, and swung forward)
and the hip and knee angles are solved from it (two-bone IK), so speed = stride / time is known exactly.

Angles are the animation deltas in degrees (positive = the lower end goes back for a leg, the front goes down for a
body, neck or head). 2D side view: z forward, y up, pixels of the model.
"""
import math


def dirv(a):
    """Unit vector of a bone hanging down, turned by a degrees."""
    a = math.radians(a)
    return -math.sin(a), -math.cos(a)                 # z, y


class Leg:
    def __init__(self, m, side):
        p = m.parts
        self.side = side
        self.names = [f"{side}_{n}" for n in ("thigh", "shin", "foot", "toe")]
        self.hip = p[self.names[0]].pivot[1]
        self.rest = [p[n].rot[0] for n in self.names]
        a, b = p[self.names[1]].pivot, p[self.names[2]].pivot
        self.l1, self.l2, self.l3 = math.hypot(a[1], a[2]), math.hypot(b[1], b[2]), -p[self.names[3]].pivot[1]
        self.o1 = math.degrees(math.atan2(-a[2], -a[1]))     # the knee is not exactly on the thigh axis
        self.o2 = math.degrees(math.atan2(-b[2], -b[1]))
        # rest position of the toe joint
        c = self.rest[0] + self.o1
        z, y = [self.l1 * v for v in dirv(c)]
        z2, y2 = [self.l2 * v for v in dirv(self.rest[0] + self.rest[1] + self.o2)]
        z3, y3 = [self.l3 * v for v in dirv(sum(self.rest[:3]))]
        self.z0, self.y0 = z + z2 + z3, self.hip + y + y2 + y3

    ROOM = 0.42                                  # ankle to hip, in parts of thigh + shin

    def ceiling(self, meta, root=0.0):
        """Highest the toe joint may go in a swing."""
        return self.hip + root - self.ROOM * (self.l1 + self.l2) + dirv(meta)[1] * self.l3

    def solve(self, z, y, meta, toe=0.0, root=0.0):
        """Toe joint at (z, y) above the ground, metatarsus and toes at absolute angles, hips moved by root."""
        dz, dy = dirv(meta)
        az, ay = z - dz * self.l3, y - dy * self.l3 - (self.hip + root)       # ankle, from the hip
        d = min(math.hypot(az, ay), (self.l1 + self.l2) * 0.998)
        line = math.degrees(math.atan2(-az, -ay))
        k = (self.l1 ** 2 + d * d - self.l2 ** 2) / (2 * self.l1 * d)
        thigh = line - math.degrees(math.acos(max(-1, min(1, k))))            # knee forward
        kz, ky = [self.l1 * v for v in dirv(thigh)]
        f = d / max(1e-6, math.hypot(az, ay))
        shin = math.degrees(math.atan2(-(az * f - kz), -(ay * f - ky)))
        t, s = thigh - self.o1, shin - self.o2
        ang = [t - self.rest[0], s - t - self.rest[1], meta - s - self.rest[2], toe - meta - self.rest[3]]
        return {n: [a, 0, 0] for n, a in zip(self.names, ang)}


def smooth(x):
    return x * x * (3 - 2 * x)


def lerp(a, b, f):
    return a + (b - a) * f


def step(leg, phase, stride, duty, lift, root, push=34.0, reach=-8.0, curl=55.0, toes=0.0):
    """One leg at phase 0..1 (0 = touch down). stride = ground covered while the foot is down.
    toes = toe length: lifts the foot so that the curled toes clear the ground (2.0.61)."""
    if phase < duty:                                                          # carrying
        f = phase / duty
        z = leg.z0 + stride * (0.5 - f)
        off = max(0.0, (f - 0.55) / 0.45)                                     # heel comes up, rolls over the toes
        return leg.solve(z, leg.y0 + 1.2 * off * off, lerp(reach, -4, min(1, f * 2)) + push * smooth(off), 0.0, root)
    f = (phase - duty) / (1 - duty)                                           # swinging forward
    z = leg.z0 + stride * (smooth(f) - 0.5)
    y = leg.y0 + 1.2 * (1 - f) ** 3 + lift * math.sin(math.pi * f) ** 0.9
    meta = lerp(reach + 4 + push, reach, smooth(f)) + 22 * math.sin(math.pi * f)
    bend = curl * math.sin(math.pi * min(1, f * 1.15))
    if not toes:
        return leg.solve(z, y, meta, bend, root)
    # 2.0.65: an ankle lifted up to the hip made the whole leg whirl round for a frame; the foot stays below it and the
    # toes curl only as far as that height allows
    y = min(y, leg.ceiling(meta, root))
    bend = min(bend, math.degrees(math.asin(max(0.0, min(1.0, (leg.ceiling(meta, root) - y) / toes)))))
    return leg.solve(z, y + toes * math.sin(math.radians(bend)), meta, bend, root)
