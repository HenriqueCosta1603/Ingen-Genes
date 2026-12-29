"""InGen Genes, workshop for jellyfish. The bell is N flat sectors, each of three panels that bend one after the other (so it really closes), trimmed to shape by see-through texels; on its rim hangs a curtain of
three joints with the tentacles painted on it; in the middle the stomach with its mouth. A module gives: SP, HIP, N, PAN = [(length, slope)]*3, TEN = [length]*3, inside(m), and a Coat that extends Glass."""
from kit67 import *
from skin import *
from gen_theropods61 import S, add
ez = lambda t, a, b: 0 if t <= a else 1 if t >= b else (lambda q: q * q * (3 - 2 * q))((t - a) / (b - a))


def radii(pan):
    r = [0]
    for l, s in pan: r.append(r[-1] + l * math.cos(math.radians(s)))
    return r


def bell(m, M, top):
    """sector k looks towards heading th; bones c1b, c1c = second and third panel, t1a..t1c = its curtain"""
    N, T = M.N, math.tan(math.pi / M.N); r = radii(M.PAN)
    for k in range(N):
        th = 360 / N * k; (l1, s1), (l2, s2), (l3, s3) = M.PAN; w = lambda q: 2 * max(1, math.ceil(2 * q * T + .01))
        panel = lambda key, q, l, a, r0, sl: box(key, (w(q), 1, round(2 * l)), (0, 0, l), (a, 0, 0), "bell", 0, sec=k, r0=r0, sl=sl)
        z, y = l1 * math.cos(math.radians(s1)), -l1 * math.sin(math.radians(s1))
        c = panel(f"p{k}a", r[1], l1, s1, 0, s1); c.x, c.y, c.z = -c.w / 2, y - .5, z - c.d / 2
        m.add(f"c{k}a", "body", (0, top, 0), (0, -th, 0), fine([c], 2))
        m.add(f"c{k}b", f"c{k}a", (0, y, z), (s2, 0, 0), fine([panel(f"p{k}b", r[2], l2, 0, r[1], s2)], 2))
        m.add(f"c{k}c", f"c{k}b", (0, 0, l2), (s3 - s2, 0, 0), fine([panel(f"p{k}c", r[3], l3, 0, r[2], s3)], 2))
        p, at, turn = f"c{k}c", (0, 0, l3), 90 - s3 - M.SPREAD
        for n, l in zip("abc", M.TEN):
            m.add(f"t{k}{n}", p, at, (turn, 0, 0), fine([box(f"q{k}{n}", (w(r[3]), 1, round(2 * l)), (0, 0, l), (0, 0, 0), "curtain", 0, sec=k, seg="abc".index(n))], 2))
            p, at, turn = f"t{k}{n}", (0, 0, l), M.SPREAD / 2


class Drifter:
    """clips: every angle is what the joint bends more than at rest; + = the bell closes, the tentacles swing in"""
    def __init__(self, M, sp): self.M, self.sp, self.m, self.c, self.A, self.speed, self.hit = M, sp, M.fit()[0], {}, {}, {}, 0

    def put(self, name, length, pose, n=16, loop=True):
        zero = {b: [0, 0, 0] for b in self.m.order}; zero["root"] = [0, 0, 0]; zero["root@pos"] = [0, 0, 0]; bones = {}
        for i in range(n + 1):
            p = pose(i / n); sc = {b: p.pop(b) for b in [b for b in p if b.endswith("@scale")]}
            for b, v in add(zero, p).items(): b, ch = (b[:-4], "position") if b.endswith("@pos") else (b, "rotation"); bones.setdefault(b, {}).setdefault(ch, {})[f"{round(length * i / n, 4):g}"] = [round(float(x), 2) for x in v]
            for b, v in sc.items(): bones.setdefault(b[:-6], {}).setdefault("scale", {})[f"{round(length * i / n, 4):g}"] = [round(float(x), 3) for x in v]
        self.A[name] = {"animation_length": round(length, 3), **({"loop": True} if loop else {}), "bones": bones}

    def ring(self, close, tent, sway=0, t=0):
        """close = (first, second, third panel); tent = three angles, or a function of the sector"""
        M, p = self.M, {}
        (l1, s1), (l2, s2), (l3, s3) = M.PAN; c = lambda a: math.cos(math.radians(a)); r = radii(M.PAN)
        for k in range(M.N):
            a, b, d = close(k) if callable(close) else close; q = tent(k) if callable(tent) else tent
            ra = r[1] + l2 * c(s2 + a + b) / 2; rb = r[1] + l2 * c(s2 + a + b) + l3 * c(s3 + a + b + d) / 2                                                        # the panels grow narrower as the ring closes
            f, g = ra / (r[1] + l2 * c(s2) / 2), rb / (r[2] + l3 * c(s3) / 2)
            p[f"c{k}a"] = [a, 0, 0]; p[f"c{k}b"] = [b, 0, 0]; p[f"c{k}c"] = [d, 0, 0]; p[f"c{k}b@scale"] = [max(.3, f), 1, 1]; p[f"c{k}c@scale"] = [max(.3, g / f), 1, 1]
            w = [sway * S(t * n + .37 * k + o) for n, o in ((1, 0), (1, .3), (2, .1))]
            for n, u, v in zip("abc", q, w): p[f"t{k}{n}"] = [u - (a + b + d if n == "a" else 0), v * .6, 0]; p[f"t{k}{n}"][0] += v
        if "sub" in self.m.parts:                                                                                                             # what lies inside grows narrow with it
            deep = lambda a, b: l1 * c(s1 + a) + (M.DISC - l1 * math.sin(math.radians(s1 + a))) / math.tan(math.radians(max(8, s2 + a + b)))              # how wide the bell is at that depth
            f = [deep(*(close(k) if callable(close) else close)[:2]) / deep(0, 0) for k in range(M.N)]; f = min(1.05, (sum(f) / M.N + min(f)) / 2); p["sub@scale"] = [f, 1, f]
        return p


class Glass(Skin):
    mood = None
    def edge(self, c, nx, nz, r0, sl):
        """half width of the sector here, and how far out from the middle (along the ground)"""
        d = nz * c.d / 2; r = r0 + d * math.cos(math.radians(sl)); return r * math.tan(math.pi / self.M.N), r

    def texel(self, bone, c, face, i, j, rw, rh):
        n = rnd(i, j, sum(map(ord, c.key))); r = c.role; (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
        if r in ("bell", "curtain", "disc", "frill"):
            thin = min((c.w, "w"), (c.h, "h"), (c.d, "d"))[1]
            if face not in dict(h=("top", "bottom"), w=("east", "west"), d=("front", "back"))[thin]: return None
        if r == "bell":
            half, rad = self.edge(c, nx, nz, c.r0, c.sl); u = (nx - .5) * c.w / 2
            if abs(u) > half + .3: return None
            return self.bell("abc".index(c.key[-1]), c.sec, u / max(.01, half), rad, nz, face == "top", n)
        if r == "curtain": return self.strand(c.sec, nx * rw, sum(self.M.TEN[:c.seg]) + nz * self.M.TEN[c.seg], n, rw)
        if r == "disc": return self.disc(math.hypot(x, z), math.degrees(math.atan2(x, z)) % 360, n)
        return self.inner(r, c, (nx, ny, nz), (x, y, z), face, n)
