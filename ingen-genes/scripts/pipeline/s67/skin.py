"""Pixel skin shared by the 2.0.67 remakes. Colour comes from the place on the animal (pattern runs across joints); irregularity comes
in 2x2 pixel groups, never single-pixel noise. A species subclasses Skin: RAMP, HEADC, TRUNK, NECK, marks(), head()."""
import math, sys
from kit67 import *
from PIL import Image
MOUTH, GUM, TONGUE = (112, 34, 36), (140, 58, 54), (178, 84, 84)
BAY = P.BAYER


def rnd(*a):
    x = 1469598103
    for v in a: x = ((x ^ (int(v) & 0xFFFFFFFF)) * 1099511627 + 0x9E3779B9) & 0xFFFFFFFFFFFF
    x ^= x >> 17; x = (x * 0x5bd1e995) & 0xFFFFFFFFFF; x ^= x >> 15
    return (x & 0xFFFF) / 65535


def vnoise(x, y, z, s, k=0):
    x, y, z = x / s, y / s, z / s; a, b, c = math.floor(x), math.floor(y), math.floor(z)
    f = [t * t * (3 - 2 * t) for t in (x - a, y - b, z - c)]; r = 0
    for i in (0, 1):
        for j in (0, 1):
            for l in (0, 1): r += rnd(a + i, b + j, c + l, k) * (f[0] if i else 1 - f[0]) * (f[1] if j else 1 - f[1]) * (f[2] if l else 1 - f[2])
    return r


def interp(xs, x):
    if x <= xs[0][0]: return xs[0][1]
    for (a, p), (b, q) in zip(xs, xs[1:]):
        if x <= b: return p + (q - p) * (x - a) / (b - a)
    return xs[-1][1]


def mul(c, f): return tuple(max(0, min(255, round(v * f))) for v in c)
def mix(a, b, t): return tuple(p + (q - p) * t for p, q in zip(a, b))


class Skin:
    RAMP, HEADC, TRUNK, NECK = {}, {}, [], []
    TONE = [(0, 6), (.17, 5.6), (.25, 4.6), (.33, 3.6), (.44, 3.0), (.70, 2.7), (.82, 2.0), (.93, 1.4), (1, 1.2)]
    LOW = {"forest": 0.0, "desert": .07, "arctic": .05}          # how high the pale belly climbs
    HIP = 46

    def __init__(self, m, hip, variant, male):
        self.m, self.v, self.male, self.dy = m, variant, male, hip - self.HIP
        self.ramp = self.RAMP[(variant, int(male))]; self.ridge, self.eye = self.HEADC[(variant, int(male))]
        self.W = {n: m.world(n) for n in m.order}

    def spine(self, bone, y, z):
        if bone.startswith("neck") and self.NECK:
            best, N, s0 = None, self.NECK, self.NECK[0][0]
            for a, b in zip(N, N[1:]):
                dz, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dz, dy)
                t = ((z - a[0]) * dz + (y - a[1]) * dy) / L / L; tc = max(0 if a is not N[0] else -.6, min(1, t))
                u = (-(z - a[0]) * dy + (y - a[1]) * dz) / L; d = abs(t - tc)
                up, dn = a[2] + (b[2] - a[2]) * tc, a[3] + (b[3] - a[3]) * tc
                if best is None or d < best[0]: best = (d, s0 + tc * L, (u + dn) / (up + dn))
                s0 += L
            return best[1], best[2]
        g = lambda i: interp([(q[0], q[i]) for q in self.TRUNK], z)
        c, up, dn = g(1), g(2), g(3)
        return z, (y - c + dn) / (up + dn)

    def marks(self, s, v, x, y, z): return 0

    def tone(self, t, c, face, i, j, x, y, z, amp=1.0):
        r = rnd(sum(map(ord, c.key)), ord(face[0]), i // 2, j // 2)                    # 2x2 scales
        t += (vnoise(x, y, z, 6, 9) - .5) * .7 * amp + (BAY[j % 4][i % 4] / 16 - .47) * .22
        if r > .94: t += .75 * amp
        elif r < .06: t -= .75 * amp
        return self.ramp[max(0, min(6, round(t)))]

    def place(self, bone, c, face, i, j, rw, rh):
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        R, t = self.W[bone]; Rc = D.Model._rot(*getattr(c, "rot", (0, 0, 0)))
        cen = np.array([c.x + c.w / 2, -(c.y + c.h / 2), -(c.z + c.d / 2)])
        q = Rc @ np.array([(nx - .5) * c.w, -(ny - .5) * c.h, -(nz - .5) * c.d]) * getattr(c, "u", 1) + cen
        p = R @ q + t; nr = R @ Rc @ np.array(P.NORMALS[face], float)
        return (nx, ny, nz), q, (p[0], -p[1] - self.dy, -p[2]), (nr[0], -nr[1], -nr[2])

    def sexed(self, c):
        """pm_ / pf_ cubes exist on one sex only (painted transparent on the other)"""
        return (c.key.startswith("pm_") and not self.male) or (c.key.startswith("pf_") and self.male)

    def claw(self, c, face, ny, nz):
        f = nz if c.d >= c.h else 1 - ny
        return mul(mix((96, 84, 70), (232, 224, 204), min(1, f * 1.5)), 1.05 if face == "top" else .96)

    def paint(self):
        m = self.m; im = Image.new("RGBA", (m.tex_w, m.tex_h), (0, 0, 0, 0)); px = im.load()
        for n in m.order:
            for c in m.parts[n].cubes:
                if self.sexed(c): continue
                for f, (u, v, w, h) in P.face_rects(c.w, c.h, c.d).items():
                    for i in range(w):
                        for j in range(h):
                            col = self.texel(n, c, f, i, j, w, h)
                            if col is not None: px[c.uv[0] + u + i, c.uv[1] + v + j] = (*[int(round(a)) for a in col[:3]], int(col[3]) if len(col) > 3 else 255)
        return im


def one(a):
    import importlib
    mod, v, male = a; M = importlib.import_module(mod); m, h = M.fit(); d = HERE / "assets/textures/entity" / M.SP; d.mkdir(parents=True, exist_ok=True)
    M.Coat(m, h, v, male).paint().save(d / f"{'male' if male else 'female'}_{v}.png")
    if hasattr(M.Coat, "lit"):                                                                # second picture that the game lays over the first: the frill full of blood (Chasmosaurus)
        k = M.Coat(m, h, v, male); k.lit = True; (d / "blush").mkdir(exist_ok=True); k.paint().save(d / f"blush/{'male' if male else 'female'}_{v}.png")

    for md in getattr(M, "MOODS", ()):                                                            # whole coats that the game fades over the calm one (chameleon)
        k = M.Coat(m, h, v, male); k.mood = md; (d / md).mkdir(exist_ok=True); k.paint().save(d / f"{md}/{'male' if male else 'female'}_{v}.png")

    if hasattr(M.Coat, "scar") and v == "forest" and male:                                        # healed bites on the face, one picture for each rank; the same for every coat (Daspletosaurus)
        for n in (1, 2, 3):
            k = M.Coat(m, h, v, male); k.scar = n; (d / "scar").mkdir(exist_ok=True); k.paint().save(d / f"scar/{n}.png")
    if hasattr(M.Coat, "dust") and v == "forest":                                                  # grey powder that lies on it after a bath; the game gives it the colour of the ground (Sauropelta)
        k = M.Coat(m, h, v, male); k.dust = True; (d / "dust").mkdir(exist_ok=True); k.paint().save(d / f"dust/{'male' if male else 'female'}.png")


if __name__ == "__main__":
    import importlib
    from multiprocessing import Pool
    mod = sys.argv[1]; M = importlib.import_module(mod)
    J = [(mod, *k) for k in [(v, bool(s)) for v, s in M.Coat.RAMP]]
    if "--one" in sys.argv: J = J[:1]
    with Pool(4) as p: p.map(one, J)
