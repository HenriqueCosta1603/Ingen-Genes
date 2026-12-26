"""InGen Genes, new dinosaur no. 28 - Kosmoceratops richardsoni. Few sharp blocks. Head after the skull (kosmo_head.py). The body is hardly known; outline measured on the
silhouette of the describers (Sampson et al. 2010, phylopic.org d0df60c7, CC BY-SA 3.0) and on Chasmosaurus by M. Dempsey (9738fe4f, CC BY 4.0), only to take measurements.
Identity: 15 horns, the most of any dinosaur; a fringe of hooks combed forward over a broad upright frill, brow horns like those of a bull, out and then down.
Against the Triceratops: 4.5 m instead of 9, frill high with a fringe, horns sideways; Styracosaurus: spikes stand up there, here they hang; Pachyrhinosaurus: no boss.
Fact: 4.5 m, 1.2 t, skull 1.5 m, frill twice as wide as long, wet lowland of Utah, rapid growth; the describers read the horns as signals for rivals and mates.
Guess: colours (bongo, Gila monster, harlequin duck), quills on nobody, wrestling with locked horns, catching a hunter by the head."""
from kit67 import *
from skin import *
import kosmo_head as KH
SP, HIP, SCALE, QUAD, LIKE = "kosmoceratops", 29.0, .74, True, "triceratops"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20; PITCH = 31
FY = [24.0]
SHOW = ("walk", "run", "eat", "display", "lock", "attack"); LABEL = dict(display="balança a franja", lock="trava os chifres e empurra", attack="chifrada de lado")
INFO = dict(clade="ORNITHISCHIAN", regions=["badlands"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 2, 4)], guide="forest",
    parts=dict(skull=8, jaw=4, tooth=5, spine=4, ribcage=3, pelvis=2, tail=2, forelimb=3, hindlimb=3, egg=1),
    java=["size(4.5, 1.6, 1.55, 0.70, 0.5)", "body(1200, 7.0, 9)", "armor(4)", "egg(EggSize.MEDIUM, 9500, 0x7E3E22, 0x2F8C86)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 30, Defense.STAND)", "strike(6, 20)", "famousFor(SourceType.BONE)", "warns()", "locks(2.24)"],
    pt=("Kosmoceratops", "Cretáceo Sup. · Herbívoro", "Quinze chifres. Rivais travam as cabeças e se empurram. Caçador que vem de frente também fica preso.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Kosmoceratops", "Late Cretaceous · Herbivore", "Fifteen horns. Rivals lock heads and shove. A hunter that comes from the front gets caught too.\n\nDNA: Badlands. Fossil bones are 3x more likely to be his."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.12, .60, .68, .16, .013, 1.2, 2.4, 20, WALK), run=(.42, .78, .43, .23, .033, 2.0, 1.5, 28, TROT), t=1.15, w=6, fight="horns")
# z, y, up, down, half width; 21.6 px = 1 m
ST = dict(t5=(-41, 20.6, .6, .6, .6), t4=(-31, 20.6, 1.3, 1.3, 1.3), t3=(-22.5, 22.6, 2.5, 2.4, 2.4), t2=(-15, 25.4, 4.3, 3.8, 4.0), t1=(-8, 28.2, 6.9, 6.0, 6.4),
          h1=(0, 29.0, 9.0, 10.6, 8.0), b1=(10, 28.8, 10.4, 13.4, 9.8), b2=(20, 28.8, 11.2, 13.0, 9.7), b3=(28.5, 28.8, 10.2, 11.2, 8.0))
NK = dict(n0=(26, 28.8, 10.2, 11.0, 7.6), n1=(36, 28.6, 7.4, 8.8, 5.6), n2=(45, 29.4, 4.4, 5.6, 3.7))
PIV = dict(body=(0, 29), tail_1=(-8, 28.6), tail_2=(-15, 25.6), tail_3=(-22.5, 22.7), tail_4=(-31, 20.7), neck_1=(28.5, 28.8), head=(44.5, 29.8))


def build(hip=HIP):
    m = D.Model(SP, 2.3, shadow=1.0); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.72 if side else .95, wb=.70 if side else .8), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1)])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", True, o=(1, 1)), *seg("neck_1", "neck2", "n1", "n2", "neck", o=(2, 0))])
    A, B = PIV["neck_1"], PIV["head"]; KH.add(m, "neck_1", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n == 1, o=(0, 2 if n < 3 else 1)))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 7.2, FY[0], 24), (24, 0, 0), [box(f"{p}_sh", (6, 14, 10), (0, 1.4, 0), (0, 0, 0), "leg"), box(f"{p}_up", (5, 8, 7), (k * .2, -7.0, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -10.2, 0), (-36, 0, 0), [box(f"{p}_elbow", (5, 6, 6), (k * .1, -1.4, -.2), (0, 0, 0), "leg", -.1), box(f"{p}_fore", (4, 8, 5), (0, -6.6, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -9.6, .4), (12, 0, 0), [box(f"{p}_palm", (6, 4, 6), (0, -2.0, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -3.0, z), (0, k * y, 0), "hoof", .06) for i, (x, z, y) in enumerate(((-2.1, 3.4, 0), (.1, 3.7, 0), (2.3, 3.2, -24)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.2, hip, -1), (-20, 0, 0), [box(f"{p}_th", (6, 15, 12), (k * .4, -2.8, -.4), (4, 0, 0), "leg"), box(f"{p}_kn", (5, 9, 8), (k * .3, -11.2, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -13.6, 0), (36, 0, 0), [box(f"{p}_calf", (5, 8, 6), (k * .1, -2.2, -.4), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (4, 8, 5), (0, -7.8, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -11.0, 0), (-16, 0, 0), [box(f"{p}_sole", (6, 4, 7), (0, -2.0, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -3.0, z), (0, 0, 0), "hoof", .06) for i, (x, z) in enumerate(((-2.1, 3.7), (0, 4.1), (2.1, 3.7)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """fights with the horns that stand out sideways: hooks to one side, or locks heads and wrestles"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    jaw = lambda a=0: {"jaw": [a, 0, 0]}
    up = lambda x: max(0.0, x)

    class Kosmo(H.Maker):
        def attack(self):
            """drops the head to one side, hooks the horn across and tears it upwards"""
            f, n, tl = self.stand, self.neck, self.tail; T = 1.0; side = lambda y: {"body": [0, y, 0]}
            k = [(0, f()), (.17, add(f(-.06, 4, fl=(-.06, 0, 0), fr=(.06, 0, 0)), side(5), n(12, 12, 20, 16, -14), tl(-3, -12))), (.33, add(f(-.05, 2, fl=(.10, 0, 0), fr=(-.03, 0, 0)), side(-5), n(6, 6, -18, -20, 20), tl(4, 14))),
                 (.45, add(f(.0, -5, fl=(.10, 0, 0), fr=(-.03, 0, 0)), side(-6), n(-16, -12, -22, -20, 30), jaw(12), tl(8, 16))), (.70, add(f(-.02, 0), n(-4, 0, 6, 8, -6), tl(2))), (1, f())]
            self.put("attack", T, keyed(k), 40, False); self.hit = .33 * T

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]; side = lambda y, z=0: {"body": [0, y, z]}
            def step(t, a, b=.12, h=.09, r=20):
                q = ((t - a) % 1) / b; return (0, h * math.sin(math.pi * q), r * math.sin(math.pi * q)) if 0 < q < 1 else (0, 0, 0)
            # showing off: chin down so that the whole fringe faces the other one, swings it like a fan, tosses it twice, stamps
            self.put("display", 3.2, lambda t: add(f(-.05, 4, fr=step(t, .10), fl=step(t, .60)), side(4 * S(t), 2 * S(t)), n(4, 16 + 3 * S(4 * t), 10 * S(t), 14 * S(t + .04), 12 * S(2 * t)), n(0, -14 * up(S(2 * t + .72)) ** 6), jaw(6 * up(S(4 * t))), tl(8, 12, 2 * t)), 64)
            # heads locked: forehead against forehead, digs in and shoves; the partner plays "lockb": all turns mirrored, so both heads sway to the same side, so the horns stay in each other
            dig = lambda t: f(-.09 + .012 * S(4 * t), 5, fl=add2((-.06, 0, 0), step(t, .02)), br=add2((-.16, 0, 0), step(t, .14)), fr=add2((-.06, 0, 0), step(t, .52)), bl=add2((-.16, 0, 0), step(t, .64)))
            add2 = lambda a, b: tuple(p + q for p, q in zip(a, b))
            hold = lambda t, k: add(dig(t), side(4 * k * S(t), 2 * k * S(t)), n(14 + 3 * k * S(2 * t), 14 + 5 * k * S(2 * t), 8 * k * S(t), 6 * k * S(t), 18 * k * S(t + .06)), jaw(3 + 3 * up(S(6 * t))), tl(10, 16, t + .25))
            self.put("lock", 2.4, lambda t: hold(t, 1), 48); self.put("lockb", 2.4, lambda t: hold(t, -1), 48)
            g = keyed([(0, n()), (.07, n(4, 2, 16, 16)), (.20, n(4, 2, 18, 18, 4)), (.30, n(-4, -4, -14, -14)), (.42, n(-4, -4, -16, -16, -4)), (.50, n(6, 10)), (.55, n(8, 14, 0, 0, 16)), (.58, n(8, 14, 0, 0, -16)), (.61, n(8, 14, 0, 0, 14)), (.64, n(8, 14, 0, 0, -10)), (.70, n(2, 2)), (.80, n(-6, -8)), (.90, n(-6, -8)), (1, n())])
            self.put("idle", 9.0, lambda t: add(f(-.012 - .006 * S(2 * t)), {"body": [.4 * S(3 * t), 0, .5 * S(t)]}, g(t), jaw(5 * up(S(24 * t)) if t < .45 else 8 if .53 < t < .66 else 0), tl(0, w * 1.4, 3 * t)), 108)
    return Kosmo(sp)


class Coat(Skin):
    """forest: a bongo, chestnut with thin pale stripes, frill teal and yellow; desert: a Gila monster, black net over orange; tundra: a harlequin duck, slate with white bands and a rusty flank"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(50, 26, 20), (84, 42, 27), (120, 60, 34), (148, 78, 43), (174, 104, 62), (208, 158, 112), (228, 196, 154)],
            ("forest", 0): [(64, 46, 36), (90, 66, 49), (113, 85, 63), (134, 104, 78), (156, 126, 98), (190, 164, 134), (212, 190, 162)],
            ("desert", 1): [(28, 22, 22), (44, 33, 31), (62, 46, 41), (84, 62, 53), (112, 84, 70), (166, 130, 104), (204, 172, 142)],
            ("desert", 0): [(72, 58, 48), (96, 78, 64), (118, 97, 79), (138, 116, 95), (160, 138, 115), (192, 171, 146), (214, 196, 172)],
            ("arctic", 1): [(28, 36, 50), (42, 54, 72), (58, 73, 95), (78, 95, 118), (106, 122, 142), (160, 172, 184), (204, 211, 216)],
            ("arctic", 0): [(56, 56, 60), (76, 76, 80), (95, 95, 98), (114, 113, 115), (136, 134, 135), (172, 170, 168), (200, 197, 193)]}
    HEADC = {("forest", 1): ((0, 0, 0), (222, 166, 62)), ("forest", 0): ((0, 0, 0), (170, 128, 72)), ("desert", 1): ((0, 0, 0), (206, 170, 92)), ("desert", 0): ((0, 0, 0), (168, 132, 84)),
             ("arctic", 1): ((0, 0, 0), (208, 160, 84)), ("arctic", 0): ((0, 0, 0), (162, 132, 94))}
    # frill: ground, second colour, dark
    FR = {("forest", 1): ((42, 128, 122), (232, 188, 84), (28, 62, 66)), ("forest", 0): ((116, 116, 90), (176, 150, 102), (78, 70, 56)), ("desert", 1): ((214, 104, 52), (240, 172, 112), (36, 27, 27)), ("desert", 0): ((168, 128, 98), (196, 162, 128), (92, 74, 62)),
          ("arctic", 1): ((66, 92, 128), (232, 236, 236), (152, 72, 44)), ("arctic", 0): ((120, 122, 128), (190, 190, 188), (118, 96, 82))}
    HORN = {"forest": ((226, 208, 170), (92, 66, 48)), "forestf": ((202, 186, 154), (100, 78, 60)), "desert": ((234, 212, 178), (62, 44, 38)), "desertf": ((208, 192, 164), (98, 80, 66)), "arctic": ((226, 224, 214), (60, 66, 78)), "arcticf": ((200, 197, 188), (88, 88, 90))}
    PAT = {("forest", 1): (236, 210, 170), ("forest", 0): (188, 162, 130), ("desert", 1): (218, 112, 58), ("desert", 0): (176, 138, 106), ("arctic", 1): (230, 234, 234), ("arctic", 0): (182, 181, 178)}

    def pattern(self, s, v, x, y, z, bone):
        P, m = self.PAT[(self.v, int(self.male))], self.male; n = vnoise(x, y, z, 6, 1) - .5
        if self.v == "forest": return P if .34 < v < .93 and (s + 2.4 * n + (v - .6) * 5) % 7.2 < 1.25 and vnoise(x, y, z, 4, 4) > .30 else None
        if self.v == "desert":
            k = vnoise(x * 1.1, y * 1.2, z * .9, 4.6, 6) + .10 * math.sin(s * .52); return (P if k > .60 else mix(P, self.ramp[3], .45)) if k > .53 and v > .24 else None
        if bone == "torso" and v < .60 + .1 * n and v > .22 and s < 9 + 6 * n: return mix((150, 76, 48), self.ramp[3], .0 if m else .55)              # rusty flank
        for c, w in ((26.5, 1.5), (11.5, 1.2)):                                                                                              # white bands with a dark edge
            d = abs(s - c - 3.4 * (v - .6) ** 2 * 10 * (1 if c > 20 else -1) + n)
            if v > .30 and bone != "leg" and d < w + .8: return P if d < w else self.ramp[0]
        return None

    def face(self, v, z, x, y):
        P, m = self.PAT[(self.v, int(self.male))], self.male
        if self.v == "forest": return P if (10.5 < z < 12.4 and .30 < v < .86) or (math.hypot(z - 3, y + 3) < 1.7) else None                      # chevron of a bongo in front of the eye, spot on the cheek
        if self.v == "desert": k = vnoise(x, y, z, 4.0, 6); return self.ramp[0] if z > 15 and m else P if k > .60 and v > .2 else None
        return P if (15 < z < 21 and v > .22) or math.hypot(z + 1, y - 1) < 2.2 else None

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "frill"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role; m = self.male
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); p = self.pattern(z, v, x, y, z, r)
            if p: return mul(p, .95 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.03)
            t = interp(self.TONE, v - self.LOW[self.v]); row = math.floor(v * 6); cs = z + (row % 2) * 3.5; ci = math.floor(cs / 7); a, b = cs % 7 - 2 - 2 * rnd(ci, row, 3), (v * 6 - row) * 5 - 2.4
            if .3 < v < .95 and rnd(ci, row, 8) > .3 and abs(a) < 1.4 and abs(b) < 1.4: t += .8 if b < -.3 else -.8                                    # large scales in rows, as on the skin of Chasmosaurus
            return T(t)
        if r == "leg":
            out = nr[0] * side > -.5; v = max(.36, min(1, (y - 2) / 36)); p = self.pattern(z, v, x, y, z, "leg") if out and y > 14 else None
            if p: return mul(p, .97)
            if y < 13: 
                if self.v == "forest" and out and (y - 1) % 4 < 1.2: return mix(self.PAT[(self.v, int(m))], self.ramp[1], .25)                             # rings on the shins
                return T(1.4, .4)
            return T(interp(self.TONE, v) + (0 if out else 1.2), .5)
        if r == "foot": return T(1.6 if j else 1.2, .4)
        if r == "hoof": return mul((150, 134, 110) if self.v != "arctic" else (96, 98, 104), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
