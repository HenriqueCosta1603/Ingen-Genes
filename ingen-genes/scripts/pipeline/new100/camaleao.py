"""InGen Genes, living animal of jungle and desert - chameleons. Head in camaleao_head.py.
Body measured on the outlines phylopic.org 610a6dc2 (public domain), afd50683 (M. Speight) and 6e8933c0 (M. Michaud), both CC0; 216 model pixels = 1 m (female 19 cm without the tail, 40 cm with it; males up to 52 cm, the top of the range).
Two real kinds: forest = panther chameleon (Furcifer pardalis, Madagascar: males green and turquoise with red bars and a white line along the side, females peach and tan), desert = Namaqua chameleon (Chamaeleo namaquensis, Namib: grey brown with pale patches on the flank, short tail that does not grip, lives on the ground).
Fact (Wikipedia; ADW): body flat from side to side, feet like tongs, tail that winds up, eyes that turn each on its own, tongue longer than the body; colour speaks of mood and warmth: rivals show their brightest coat side by side, the loser turns drab and dark; the Namaqua is black in the cool morning and pale at noon.
Every mood is a picture of its own (MOODS) that the game fades over the calm one. Guess: exact shades and bars."""
from kit67 import *
from skin import *
import camaleao_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "chameleon", 10.5, .0741, .12, True, "brachiosaurus"
SHUT = (0, 0, 0); SHUTX = .55; DEADNECK = 0; CUTOUT = ("crest", "tail"); DIPS = ("cling", "clamber")
FY = [9.6]; MOODS = ("show", "dark", "plain")
SHOW = ("lash", "spar", "walk", "idle"); PAINT = {"spar": ("show", .9)}; PHOTO = ("idle", 0, {}); LENS, LIFT = 50, .75; CAMS = {"lash": dict(lens=40, target=[0, -1.0, .8]), "clamber": dict(lens=42, target=[0, 0, 1.2])}
LABEL = dict(forest="pantera, da selva", desert="do deserto da Namíbia", walk="anda balançando", idle="cada olho olha para um lado", lash="dispara a língua", spar="mostra as cores ao rival", clamber="sobe no tronco")
INFO = dict(guide="forest", egg=(0x4FB38A, 0xC8472E), drops=[("minecraft:bone", 0, 1)], pt="Camaleão", en="Chameleon")
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.0, 1.25, .70, .22, .012, 1.4, 3.0, 20, WALK), run=(.45, 1.35, .56, .22, .02, 2.0, 3.0, 24, (0, .5, .5, 0)), t=1.0, w=10, fight="bite")
# z, y, up, down, half width
ST = dict(t1=(-4, 10.6, 2.0, 2.2, 1.4), h0=(-1, 11.2, 3.2, 3.6, 2.0), h1=(4, 12, 6.0, 5.2, 2.5), b1=(9, 12.8, 7.6, 6.4, 2.8), b2=(14, 13.2, 7.6, 6.4, 2.8), b3=(18.5, 13.6, 6.3, 5.9, 2.5), b4=(21.5, 14, 4.9, 5.0, 2.3))
NK = dict(n0=(20, 14, 5.2, 4.8, 2.3), n1=(24.5, 14.9, 4.2, 4.4, 2.5))
PIV = dict(body=(0, 10.5), neck_1=(20, 13.8), head=(24, 15.2), tail_1=(-3.6, 10.8))
TAIL = [(4, 4), (3, 4), (3, 3), (3, 3), (2, 3), (2, 2), (2, 2), (2, 2), (1, 2)]; TL = 5.0


def build(hip=HIP):
    m = D.Model(SP, .3, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]; L = math.hypot(B[0] - A[0], B[1] + B[2] - A[1] - A[2]); up = math.degrees(math.atan2(B[1] + B[2] - A[1] - A[2], B[0] - A[0]))
        crest = [box(key + "_cr", (1, 2, L + .6), (0, (A[1] + A[2] + B[1] + B[2]) / 2 - py + .6, (A[0] + B[0]) / 2 - pz), (-up, 0, 0), "crest")] if role != "tailb" else []
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.5, wb=.6, hs=.62, diag=3, tuck=True, o=(.5, .5)), **k}) + crest

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso", diag=0, wb=.8, hs=.8), *seg("body", "hip", "h0", "h1", "torso", diag=1), *seg("body", "belly", "h1", "b1", "torso"), *seg("body", "mid", "b1", "b2", "torso"), *seg("body", "chest", "b2", "b3", "torso"), *seg("body", "breast", "b3", "b4", "torso", diag=1, o=(.5, 0))])
    bone("neck_1", "body", seg("neck_1", "nk0", "n0", "n1", "neck", diag=1, hs=.8))
    A, B = PIV["neck_1"], PIV["head"]; KH.add(m, "neck_1", (0, B[1] - A[1], B[0] - A[0]))
    for i, (w, h) in enumerate(TAIL, 1):
        c = [box(f"tl{i}", (w, h, TL + 1.4), (0, 0, -TL / 2), (0, 0, 0), "tail", .06 * (i % 2) - .1)]
        if i == 1: bone("tail_1", "body", c, (-8, 0, 0))
        else: m.add(f"tail_{i}", f"tail_{i - 1}", (0, 0, -TL), (0, 0, 0), c)
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def paw(p, k):
    """two bundles of toes, spread like the jaws of a pair of tongs"""
    return [box(f"{p}_paw", (2, 2, 2), (0, -.2, .2), (0, 0, 0), "paw", .1), box(f"{p}_to", (2, 1, 4), (k * 1.1, -.7, 1.7), (0, 34 * k, 0), "toe", .1), box(f"{p}_ti", (2, 1, 4), (-k * .9, -.7, 1.6), (0, -26 * k, 0), "toe", .02)]


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 2.3, FY[0], 18.2), (24, 0, 0), [box(f"{p}_arm", (2, 6, 3), (k * .5, -1.7, 0), (0, 0, k * 4), "leg", .05)])
    m.add(f"{p}_lower", f"{p}_upper", (k * .3, -4.2, 0), (-44, 0, 0), [box(f"{p}_for", (2, 6, 2), (0, -2.2, 0), (0, 0, 0), "leg", .12)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -4.6, 0), (20, 0, 0), paw(p, k))


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 2.0, hip, 0), (-36, 0, 0), [box(f"{p}_th", (2, 6, 3), (k * .6, -1.8, 0), (0, 0, k * 4), "leg", .1)])
    m.add(f"{p}_lower", f"{p}_upper", (k * .3, -4.8, 0), (66, 0, 0), [box(f"{p}_tib", (2, 6, 2), (0, -2.2, 0), (0, 0, 0), "leg", .12)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -4.8, 0), (-30, 0, 0), paw(p, k))


def fit():
    h = HIP; FY[0] = 9.6; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    from leg4 import fore_world, vault
    jaw = lambda a=0: {"jaw": [a, 0, 0]}
    ez = lambda t, a, b: 0 if t <= a else 1 if t >= b else (lambda k: k * k * (3 - 2 * k))((t - a) / (b - a))

    class Cham(H.Maker):
        FLOOR = .02

        def gait(self, name): return vault(self, name)

        def clear(self, a):
            if hasattr(super(), "clear"): super().clear(a)

        def eyes(self, a, b, up=0, vp=0):
            """each looks its own way: degrees forward (+) or back, and up"""
            return {"l_eye": [0, a, -up], "r_eye": [0, -b, vp]}

        def coil(self, q=1.0):
            """the tail wound up like a watch spring behind the animal; q = 0: held straight, only the tip rolled in"""
            A, B = (26, 2, -26, -44, -52, -58, -66, -76, -84), (4, 4, 2, 0, -8, -22, -40, -56, -66); return {f"tail_{i + 1}": [q * a + (1 - q) * b, 0, 0] for i, (a, b) in enumerate(zip(A, B))}

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(self.eyes(0, 0), KH.shot(0, 1), *[{b: [0, 0, 0]} for l in self.legs.values() for b in l.names])
            curl = {"walk": .0001, "run": .0001}.get(name); wander = keyed([(0, self.eyes(20, -30)), (.25, self.eyes(-35, 10, 15)), (.5, self.eyes(10, 35, 0, 20)), (.75, self.eyes(35, -20, -10, 5)), (1, self.eyes(20, -30))])
            more = (lambda t: add(self.coil(0), wander(t), {f"tail_{i}": [0, 3 * S(t - .1 * i), 0] for i in range(1, 6)})) if curl else lambda t: {}
            super().put(name, length, lambda t: add(zero, pose(t), more(t)), n, loop)

        def attack(self):
            f, n = self.stand, self.neck; T = .6
            self.put("attack", T, lambda t: add(keyed([(0, f()), (.25, f(-.06, 2)), (.5, f(-.06, 6)), (1, f())])(t), keyed([(0, n()), (.25, n(-8, -6)), (.5, n(10, 6)), (1, n())])(t), jaw(38 * ez(t, .1, .35) * (1 - ez(t, .48, .56))), self.coil(.5)), 24, False); self.hit = .30

        def calm(self):
            f, n, e = self.stand, self.neck, self.eyes; c1 = self.coil(1)
            rz = 1 if H.BA.world(self.m, "head", {}, {"root": [0, 0, 1]})[1][2] < H.BA.world(self.m, "head", {}, {})[1][2] else -1
            breathe = lambda t: {"body": [.4 * S(t), 0, .6 * S(t)]}
            look = lambda *k: keyed([(0, k[0]), *[(p, q) for i, q in enumerate(k) for p in ((i / len(k) + .02), ((i + 1) / len(k) - .08))], (1, k[0])])          # quick turns with long stops
            E1 = look(e(20, -40), e(-45, 30, 20), e(40, 10, -15, 25), e(0, -45, 25), e(45, 45))
            E2 = look(e(-30, 40), e(35, 40, 10, 10), e(-10, -40, -20, 25), e(45, -20))
            rock = lambda t, a=1: {"body": [0, 0, 3.0 * a * S(t)], "head": [0, 0, -2.4 * a * S(t)]}                                                  # sways like a leaf in the wind
            self.put("idle", 6.0, lambda t: add(f(-.02), breathe(2 * t), E1(t), rock(3 * t, .6), c1), 120)
            self.put("alert", 4.0, lambda t: add(f(.0, -3), E2(t), rock(2 * t), n(-6, 4), c1), 80)
            self.put("bask", 8.0, lambda t: add(f(-.10, 0), {"body": [0, 0, 13], "head": [0, 0, -11]}, breathe(4 * t), look(e(0, 0), e(-20, 20), e(20, 0))(t), c1), 80)
            # the brightest coat, broadside: tall, swaying, gular pouch down, mouth ajar
            sw = lambda t: add(f(.02, -4 + 2 * S(2 * t)), {"body": [0, 0, 6 * S(t)], "head": [0, 0, -4 * S(t)]}, n(-6, 10 + 6 * S(2 * t)), jaw(14 + 8 * S(2 * t)), e(-10, -10), c1)
            self.put("display", 2.0, sw, 40)
            self.put("spar", 4.0, lambda t: add(sw(2 * t), {"head": [0, 0, 0]}), 80)
            self.put("call", 1.0, lambda t: add(f(0, -3 * ez(t, 0, .2) * (1 - ez(t, .8, 1))), n(-6, 6), jaw(34 * ez(t, .1, .3) * (1 - ez(t, .7, .95))), c1), 24, False)
            # the shot: both eyes forward, leans in, the tongue is out within .07 s, comes back slower with the prey, chews
            both = e(52, 52); T = 2.0
            lean = keyed([(0, f(-.02)), (.12, add(f(-.05, 3), n(2, 0))), (.24, add(f(-.07, 5), n(2, -2))), (.40, add(f(-.07, 4), n(0, -2))), (.52, f(-.04)), (1, f(-.02))])
            out = lambda t: ez(t, .245, .28) * (1 - ez(t, .30, .46)) + .035 * ez(t, .14, .22) * (1 - ez(t, .28, .30))
            self.put("lash", T, lambda t: add(lean(t), {k: [v * ez(t, 0, .08) * (1 - ez(t, .5, .6)) for v in w] for k, w in both.items()}, KH.shot(out(t), rz), jaw(24 * ez(t, .13, .23) * (1 - ez(t, .44, .50)) + (7 * max(0, S(14 * t)) if .52 < t < .94 else 0)), c1), 100)
            self.put("eat", 1.6, lambda t: add(f(-.03), jaw(4 + 6 * S(3 * t)), e(20, 20), c1), 32)
            b0 = f(-.14, 5, fl=(.06, 0, 0), fr=(.12, 0, 0)); dn = self.reach(b0, 30, gap=.3)
            self.put("drink", 3.0, lambda t: add(b0, dn, jaw(4 + 4 * S(6 * t)), E1(t), c1), 60)
            # flat on the trunk of a tree: the whole animal turned up, legs round the wood; root turns about the ground point
            up = lambda q: {"root": [-90, 0, 0], "root@pos": [0, 6, rz * 31.5]}                                             # the bark is half a hitbox ahead
            grip = f(-.16)
            self.put("cling", 6.0, lambda t: add(grip, up(1), breathe(2 * t), E1(t), {"tail_1": [6, 0, 0]}, self.coil(.6)), 120)
            st = lambda l, p: (lambda u: (.34 * (.5 - u / .7) if u < .7 else .34 * (ez(u, .7, 1) - .5), 0 if u < .7 else .16 * math.sin(math.pi * (u - .7) / .3), 0))((p[0] + p[1]) % 1)
            self.put("clamber", 1.7, lambda t: add(f(-.16, 0, **{l: st(l, (t, o)) for l, o in zip(("bl", "fl", "br", "fr"), WALK)}), up(1), E2(t), {f"tail_{i}": [0, 5 * S(t - .08 * i), 0] for i in range(1, 7)}), 34)
            lie = f(-.46, 0, fl=(.12, 0, 0), fr=(.05, 0, 0))
            self.put("rest", 8.0, lambda t: add(lie, breathe(3 * t), E2(t), c1), 80)
            self.put("sleep", 6.0, lambda t: add(lie, breathe(2 * t), n(4, 6), self.coil(1.12)), 24)
    return Cham(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); mood = None
    #        ground (7 steps dark to light), bars, line along the side, dots, lips
    LOOK = {("forest", 1, None): (((22, 74, 56), (30, 98, 74), (40, 122, 90), (54, 146, 106), (74, 168, 124), (104, 190, 146), (142, 210, 172)), (176, 62, 44), (226, 236, 222), (214, 90, 52), (186, 214, 120)),
            ("forest", 1, "show"): (((176, 64, 24), (204, 90, 28), (226, 122, 34), (240, 156, 44), (248, 188, 62), (252, 212, 92), (254, 230, 136)), (26, 122, 178), (246, 248, 240), (222, 38, 34), (250, 226, 96)),
            ("forest", 1, "dark"): (((20, 26, 22), (28, 35, 29), (36, 44, 36), (45, 54, 43), (55, 65, 52), (68, 78, 62), (84, 94, 76)), (22, 18, 18), (128, 128, 108), (70, 40, 30), (84, 90, 66)),
            ("forest", 0, None): (((112, 72, 54), (138, 92, 68), (162, 112, 84), (184, 134, 102), (202, 156, 122), (218, 178, 146), (232, 200, 172)), (150, 92, 68), (232, 214, 192), (196, 98, 66), (222, 178, 146)),
            ("forest", 0, "show"): (((158, 70, 44), (186, 92, 58), (210, 116, 76), (228, 142, 98), (240, 166, 122), (248, 190, 150), (252, 212, 180)), (196, 72, 52), (252, 238, 220), (222, 66, 48), (248, 200, 160)),
            ("forest", 0, "dark"): (((26, 20, 18), (36, 27, 24), (46, 35, 30), (57, 44, 37), (70, 54, 45), (86, 67, 56), (104, 84, 70)), (202, 98, 46), (110, 88, 74), (214, 112, 58), (92, 70, 56)),
            ("desert", 1, None): (((78, 68, 58), (98, 86, 73), (118, 104, 88), (137, 122, 103), (156, 140, 119), (175, 159, 137), (196, 181, 159)), (92, 70, 54), (214, 200, 176), (158, 84, 54), (176, 160, 138)),
            ("desert", 1, "show"): (((134, 112, 88), (156, 132, 104), (178, 153, 122), (198, 174, 142), (214, 193, 162), (228, 210, 182), (240, 226, 204)), (84, 56, 44), (246, 236, 214), (206, 92, 48), (232, 200, 104)),
            ("desert", 1, "dark"): (((14, 13, 13), (20, 18, 18), (26, 24, 23), (33, 30, 29), (41, 37, 35), (51, 46, 43), (64, 58, 54)), (12, 11, 11), (92, 82, 72), (66, 38, 28), (52, 46, 42)),
            ("desert", 0, None): (((86, 72, 58), (108, 91, 73), (129, 110, 89), (149, 129, 106), (167, 147, 122), (185, 166, 141), (204, 187, 163)), (104, 78, 58), (222, 206, 180), (170, 94, 60), (184, 165, 140)),
            ("desert", 0, "show"): (((142, 116, 90), (164, 137, 107), (185, 158, 126), (204, 179, 147), (219, 198, 167), (232, 214, 187), (242, 229, 208)), (96, 62, 46), (248, 238, 218), (212, 104, 58), (234, 204, 116)),
            ("desert", 0, "dark"): (((18, 15, 14), (25, 21, 20), (32, 28, 26), (40, 35, 32), (49, 43, 39), (60, 53, 48), (74, 66, 60)), (14, 12, 12), (100, 88, 76), (74, 42, 30), (60, 52, 46))}
    PLAIN = (tuple((v, v, v) for v in (112, 134, 156, 178, 198, 216, 234)), (120, 120, 120), (232, 232, 232), (138, 138, 138), (200, 200, 200))              # grey: the game gives it the colour of what it sits on
    RAMP = {k[:2]: v[0] for k, v in LOOK.items() if k[2] is None}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (206, 160, 70)))

    @property
    def look(self): return self.PLAIN if self.mood == "plain" else self.LOOK[self.v, int(self.male), self.mood]

    def shade(self, t, c, face, i, j, amp=1.0):
        r = rnd(sum(map(ord, c.key)), ord(face[0]), i, j); return self.look[0][max(0, min(6, round(t + (r - .5) * .8 * amp)))]                        # every scale on its own

    def coat(self, part, a, b, c, face, i, j):
        g, bar, line, dot, lip = self.look; T = lambda t, k=1.0: self.shade(t, c, face, i, j, k); pan = self.v == "forest"
        if part == "eye": return mix(T(3.6, .4), bar if pan else g[1], .75) if a % 2 == 0 else T(4.4, .5)
        if part == "ridge": return mix(T(5), lip, .6)
        if part == "lip": return mix(lip, T(5), .35)
        if part == "throat": return mix(T(5, .6), dot, .45) if (i // 1 + j) % 4 == 0 else T(5, .6)
        y, z = a, b                                                                                                                                      # head: rays from the eye
        k = math.atan2(y - 2.2, z - 7.2); u = (k / (2 * math.pi) * 9) % 1; d = math.hypot(y - 2.2, z - 7.2)
        if d > 3.6 and u < .34: return mix(T(3, .5), bar, .6 if pan else .5)
        return T(interp([(-4, 4.8), (4, 3.6), (10, 2.8)], y))

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "l_eye", "r_eye") or bone[:6] == "tongue": return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); r = c.role; g, bar, line, dot, lip = self.look; pan = self.v == "forest"; T = lambda t, k=1.0: self.shade(t, c, face, i, j, k)
        if r == "crest": return None if face in ("east", "west") and j == 0 and (i % 2 if pan else i % 3) or face in ("top",) and (j % 2 if pan else j % 3) else mix(T(5), lip, .5)
        if r == "tail":
            d = (int(bone[-1]) - 1) * TL + abs(q[2])
            if not pan and d > 19: return None                                                                                                            # the Namaqua's tail is short
            return mix(T(3, .6), bar, .8) if (d + (y - 10) * 0) % 5.6 < 1.9 else T(3.9 if nr[1] > -.3 else 5)
        if r == "toe": return (210, 200, 178) if abs(q[2]) > 3.2 and face != "bottom" else T(4.6)
        if r in ("paw", "leg"): return mix(T(3, .6), bar, .65) if (y + 60) % 3.2 < 1.0 else T(interp([(0, 4.6), (8, 3.6)], y))
        z_, v = self.spine(bone, y, z); v = max(0, min(1, v)); t = interp([(0, 5.6), (.25, 4.8), (.6, 3.7), (1, 2.9)], v)
        if v < .10: return mix(line, T(5), .4)
        if pan:
            if .50 < v < .59 and z > -2: return mix(line, T(5), .15)                                                                                       # the line along the side
            u = ((z + 4) / 5.4 + .16 * math.sin(v * 5)) % 1
            if u < interp([(0, .16), (.5, .30), (1, .40)], v): return dot if rnd(i, j, ord(face[0])) > .93 else mix(T(2.6, .7), bar, (.8 if self.mood else .62) if self.male or self.mood else .5)
            return dot if rnd(i * 3, j, ord(face[0]), 4) > .95 else T(t)
        u = ((z + 3) / 6.2) % 1; e = math.hypot((u - .5) * 6.2 / 2.0, (v - .50) / .15)                                                                      # pale patches along the flank, dark wedges from the back between them
        if e < 1: return mix(line, T(5), .3)
        w = min(u, 1 - u) * 6.2
        if v > .62 and w < (v - .56) * 4.4: return mix(T(2), bar, .75)
        return dot if rnd(i * 5, j, ord(face[0]), 7) > .95 else T(t)
