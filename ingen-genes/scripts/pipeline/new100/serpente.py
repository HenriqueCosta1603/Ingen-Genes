"""InGen Genes, workshop of the snakes: one chain of short segments (tail_1.. backwards and neck_1.. forwards from the bone "body"), laid along any curve on the ground.
A species module gives SEG, FRONT, REAR, R(s) = half thickness at s px ahead (+) or behind (-) of the bone body, and its own head; it keeps the instance Snake(module) in K.
Headings are degrees off straight ahead, + towards +x. The wave of a crawling snake stands still on the ground (every part follows the one ahead), so nothing slides."""
from kit67 import *
import math, types
from gen_theropods61 import S, add, keyed
FAT = 1.6                                    # how much of a segment lies past its joint, so that bends stay closed


def segments(M):
    """[(bone, parent, z of the joint, z from, z to)]"""
    s = M.SEG; out = [("body", None, 0, 0, s)]
    out += [(f"neck_{i}", "body" if i == 1 else f"neck_{i - 1}", i * s, i * s, i * s + s) for i in range(1, M.FRONT + 1)]
    return out + [(f"tail_{i}", "body" if i == 1 else f"tail_{i - 1}", -(i - 1) * s, -i * s, -(i - 1) * s) for i in range(1, M.REAR + 1)]


def chain(M, name, shadow, head):
    """octagon of two boxes per segment, belly on the ground, half texels"""
    m = D.Model(name, .35, shadow=shadow); Z = {}
    for n, (b, p, z, a, e) in enumerate(segments(M)):
        r = M.R((a + e) / 2); y = M.AXIS; front = b != "body" and b[0] == "n"; Z[b] = z; t = .07 * (n % 3); o = min(FAT, r * .8)
        lo, hi = (a - (0 if front else o * .4), e + (o if not b[0] == "t" else 0)); lo -= o if b[0] == "t" else 0; q = lambda v: max(1, round(v * 2)); L = q(hi - lo); c = (lo + hi) / 2 - z
        flat = getattr(M, "RIDGE", 0)
        w, h = q(2 * r), q(2 * r * M.TALL); cube = [box(f"{b}_a", (w, max(1, round(h * .62)), L), (0, 2 * (h / 4 - y), 2 * c), (0, 0, 0), "scale", t), box(f"{b}_b", (max(1, round(w * .62)), h, L), (0, 2 * (h / 4 - y) + .1, 2 * c), (0, 0, 0), "scale", t)]
        if flat and r > 1.2: cube.append(box(f"{b}_c", (max(1, round(w * .25)), 1, L), (0, 2 * (h / 2 - y) + .3, 2 * c), (0, 0, 0), "scale", t))
        pv = (0, y, 0) if p is None else (0, 0, z - Z[p])
        m.add(b, p, pv, (0, 0, 0), fine([k for k in cube], 2))
    m.TOP = f"neck_{M.FRONT}"; z = (M.FRONT + 1) * M.SEG
    head(m, m.TOP, (0, 0, z - Z[m.TOP]))
    m = settle(m); m.finalize(); m.scale = M.SCALE
    return m


class Crawler:
    """the maker that anim.py asks for"""
    def __init__(self, M, sp):
        self.M, self.sp, self.m = M, sp, M.fit()[0]; self.c, self.A, self.speed, self.hit = {}, {}, {}, 0
        self.px = M.SCALE / 16; self.bones = segments(M); self.F = [b for b in self.bones if b[0][0] != "t"]; self.T = [b for b in self.bones if b[0][0] == "t"]; self.top = f"neck_{M.FRONT}"
        at = lambda p, b: BA.world(self.m, b, {k: v for k, v in p.items() if "@" not in k}, {k[:-4]: v for k, v in p.items() if "@pos" in k})[1]
        self.at = lambda p, b: (lambda t: (t[0], -t[1], -t[2]))(at(p, b))
        self.sy = 1 if self.at({"neck_1": [0, 10, 0]}, "neck_2")[0] > 0 else -1
        o = self.at({}, "body"); self.rx = 1 if self.at({"root@pos": [1, 0, 0]}, "body")[0] > o[0] else -1; self.rz = 1 if self.at({"root@pos": [0, 0, 1]}, "body")[2] > o[2] else -1

    # ---- the curve
    def lay(self, f, x=0.0, centre=None):
        """f(s) = heading at s px ahead of the bone body; x = sideways place of that bone; centre = (x, z) where the middle of the animal goes"""
        s = self.M.SEG; p = {}; h0 = f(s / 2); p["body"] = [0, self.sy * h0, 0]; last = h0
        for b in self.F[1:]: h = f(b[2] + s / 2); p[b[0]] = [0, self.sy * (h - last), 0]; last = h
        p["head"] = [0, self.sy * (f((self.M.FRONT + 1) * s + 2) - last), 0]; last = h0
        for b in self.T: h = f(b[2] - s / 2); p[b[0]] = [0, self.sy * (h - last), 0]; last = h
        p["root@pos"] = [self.rx * x, 0, 0]
        if centre is not None:
            q = [self.at(p, b[0]) for b in self.bones]; cx, cz = ((min(v[i] for v in q) + max(v[i] for v in q)) / 2 for i in (0, 2)); p["root@pos"] = [self.rx * (centre[0] - cx), 0, self.rz * (centre[1] - cz)]
        return p

    def slither(self, amp, wave, calm=.45):
        """pose(t) of the wave: amp px to each side, wave px long; quieter towards the head"""
        k = 2 * math.pi / wave; bend = amp * k; c = 1 / math.sqrt(1 + bend * bend / 2); end = (self.M.FRONT + 1) * self.M.SEG
        quiet = lambda s: 1 - (1 - calm) * max(0, min(1, (s - end * .45) / (end * .55))) if s > 0 else 1
        return lambda t: self.lay(lambda s: math.degrees(math.atan(quiet(s) * bend * math.cos(k * s * c + 2 * math.pi * t))) * (0 if s > end else 1), amp * math.sin(2 * math.pi * t))

    def coil(self, r0, turns_gap, inner=0.0):
        """flat spiral, tail in the middle, head outside"""
        s = self.M.SEG; L = self.M.REAR * s; H = {}; r = r0; h = 0
        for b in [*self.T[::-1], *self.F]:
            z = b[2] - s / 2 if b[0][0] == "t" else b[2] + s / 2; h += math.degrees(s / r); r += turns_gap * s / r / (2 * math.pi); H[round(z, 2)] = h
        z0 = H[round(self.F[-1][2] + s / 2, 2)]; f = lambda q: H.get(round(q, 2), z0) - z0
        return self.lay(f, centre=(0, 0))

    # ---- lifting the front
    def lift(self, pitch, head=0.0, yaw=0.0):
        """pitch = list for neck_1.. (minus = up), the head is levelled and then bent by `head`"""
        p = {f"neck_{i + 1}": [a, 0, 0] for i, a in enumerate(pitch)}; p["head"] = [head - sum(pitch), 0, 0]
        if yaw: p["neck_1"][1] = self.sy * yaw
        return p

    def aim(self, p, ways):
        """the pose p with these bones, from the body forwards, pointing at (heading, climb) in degrees off the world, never rolled"""
        from scipy.optimize import least_squares
        p = {b: list(v) for b, v in p.items()}
        for b, (h, e) in ways:
            q = {k: v for k, v in p.items() if "@" not in k}; q.pop(b, None); Rp = BA.world(self.m, b, q, {})[0]; h, e = math.radians(h), math.radians(e)
            f = np.array([math.sin(h) * math.cos(e), -math.sin(e), -math.cos(h) * math.cos(e)]); d = np.array([0, 1, 0]) - f * f[1]; d /= np.linalg.norm(d); W = np.stack([np.cross(d, -f), d, -f], 1); L = Rp.T @ W
            p[b] = [float(v) for v in least_squares(lambda a: (D.Model._rot(*a) - L).ravel(), p.get(b, [0, 0, 0]), x_scale=30).x]
        return p

    def put(self, name, length, pose, n=16, loop=True):
        zero = {b: [0, 0, 0] for b in self.m.order}; zero["root@pos"] = [0, 0, 0]; bones = {}
        for i in range(n + 1):
            for b, v in add(zero, pose(i / n)).items():
                b, ch = (b[:-4], "position") if b.endswith("@pos") else (b, "rotation")
                bones.setdefault(b, {}).setdefault(ch, {})[f"{round(length * i / n, 4):g}"] = [round(float(x), 2) for x in v]
        self.A[name] = {"animation_length": round(length, 3), **({"loop": True} if loop else {}), "bones": bones}

    def gait(self, name, T, amp, wave, extra=lambda t: {}, n=16):
        w = self.slither(amp, wave); self.put(name, T, lambda t: add(w(t), extra(t)), n); self.speed[name] = wave / T * self.px

    def make(self): self.M.clips(self); return {}
