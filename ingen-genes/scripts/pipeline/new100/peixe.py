"""InGen Genes, workshop of the fishes: fins out of strips that follow the leading edge, a trunk that is one stiff piece and a tail of several bones, and swimming: a wave that runs to the tail and grows on its way.
Bones: body (trunk), head, jaw, tail_1..n; paired fins l_fin/r_fin (breast) and l_pel/r_pel (belly); lids l_lid/r_lid."""
from kit67 import *
from skin import *
from gen_theropods61 import S, add, keyed
ez = lambda t, a, b: 0 if t <= a else 1 if t >= b else (lambda q: q * q * (3 - 2 * q))((t - a) / (b - a))


def fin(key, A, T, B, w=4, thick=1, role="fin", plane="side", hollow=.55, off=0.0, sink=0.0, inflate=0.0):
    """triangular fin: A front of the base, T tip, B back of the base, as (along the body, out from it); strips parallel to the leading edge, shorter towards the back (hollow < 1 = sickle-shaped)"""
    A, T, B = (np.array(p, float) for p in (A, T, B)); L = np.linalg.norm(T - A); d = (T - A) / L; n = np.array([d[1], -d[0]]); D = float(np.dot(B - A, n))
    if D < 0: n, D = -n, -D
    sB = float(np.dot(B - A, d)); k = max(1, round(D / w)); W = D / k; out = []
    for i in range(k):
        f = (i + .5) / k; s0, s1 = f * sB - sink, L + (f if i else 0) ** hollow * (sB - L); l = max(1.0, s1 - s0); c = A + d * (s0 + s1) / 2 + n * (i + .5) * W; t = thick if i < max(1, k * .6) else max(1, thick - 1)
        a = -math.degrees(math.atan2(d[1], d[0])); infl = inflate - .09 * i
        out.append(box(f"{key}{i}", (t, W + .6, l), (off, c[1], c[0]), (a, 0, 0), role, infl) if plane == "side" else box(f"{key}{i}", (W + .6, t, l), (c[1], off, c[0]), (0, math.degrees(math.atan2(d[1], d[0])), 0), role, infl))
    return out


def stagger(cubes, key, step, start=0.0):
    """segments of a tube a hair thicker or thinner than their neighbour, so that no two faces share a plane"""
    for c in cubes: c.inflate += start - step * int(c.key[len(key)]) - .04 * c.key.endswith("_b")
    return cubes


def mirror(cubes):
    out = []
    for c in cubes:
        q = box(c.key + "_r", (c.w, c.h, c.d), (-(c.x + c.w / 2), c.y + c.h / 2, c.z + c.d / 2), (c.rot[0], -c.rot[1], -c.rot[2]), c.role, c.inflate); out.append(q)
    return out


class Fish:
    """AMP = yaw of the tail bones while it cruises; LAG = part of a beat from bone to bone"""
    AMP, LAG, NOD = (5, 8, 11, 17), .10, 2.2
    def __init__(self, sp, m): self.sp, self.m, self.c, self.A, self.speed, self.hit, self.n = sp, m, {}, {}, {}, 0, sum(b.startswith("tail_") for b in m.order)

    def put(self, name, length, pose, n=16, loop=True):
        zero = {b: [0, 0, 0] for b in self.m.order}; zero["root"] = [0, 0, 0]; zero["root@pos"] = [0, 0, 0]; bones = {}
        for i in range(n + 1):
            for b, v in add(zero, pose(i / n)).items():
                b, ch = (b[:-4], "position") if b.endswith("@pos") else (b, "rotation"); bones.setdefault(b, {}).setdefault(ch, {})[f"{round(length * i / n, 4):g}"] = [round(float(x), 2) for x in v]
        self.A[name] = {"animation_length": round(length, 3), **({"loop": True} if loop else {}), "bones": bones}

    def wave(self, t, a=1.0, n=1):
        p = {"body": [0, self.NOD * a * S(n * t + .30), 0], "head": [0, 1.4 * self.NOD * a * S(n * t + .42), 0]}
        for i in range(self.n): p[f"tail_{i + 1}"] = [0, self.AMP[i] * a * S(n * t - self.LAG * i), 0]
        return p

    def bend(self, a):
        """the whole fish in a bow, + to one side"""
        return {"body": [0, -a * .3, 0], "head": [0, -a * .5, 0], **{f"tail_{i + 1}": [0, a * (.7 + .2 * i), 0] for i in range(self.n)}}

    def fins(self, up=0, back=0, roll=0): return {"l_fin": [roll, back, up], "r_fin": [roll, -back, -up]}
    def make(self): self.clips(); return {}
