"""InGen Genes, new dinosaur no. 88 - Bajadasaurus. Few sharp blocks; head sculpted on its own in bajada_head.py.
Identity: a small sauropod behind its own fence. From shoulders to head stands a double row of long spines that bend forward and reach past the snout.
Small details: horn sheaths with growth rings and a pale blunt point, longest pair in the middle of the neck, large eyes that look up as well, long wedge of a face, a low hump over the hips instead of a sail, one thumb claw.
Against the Amargasaurus: spines bent forward instead of back, no skin between them, wedge-shaped face. Against the Dicraeosaurus: 10 m instead of 14, long free points instead of a low scalloped sail.
Fact (Gallina, Apesteguia, Canale and Haluza 2019; MMCh-PV 75): Bajada Colorada Formation, Neuquen, Argentina, about 145 to 133 million years; skull, first neck vertebrae and one more, probably the fifth, whose forked spine of 58 cm points forward and ends blunt.
The authors draw the longest horn sheaths beyond the middle of the neck at about two metres; here the longest reaches 1.7 m. It lived beside the Leinkupal and the Ninjatitan.
Body after its relative Amargasaurus (outline by Scott Hartman, skeletaldrawing.com, only used to take measurements), neck, spines and skull after the figures of the paper.
Disputed: horn sheaths for defence (2019) or a sail (Cerda and others 2022). Guess: length of 10 m, weight, colours; that the spines draw lightning is made up."""
from kit67 import *
from skin import *
import diplo as K67
import europa as E70
import bajada_head as HD
SP, HIP, SCALE, QUAD, LIKE = "bajadasaurus", 34.0, 1.0, True, "diplodocus"
SHUT = (0, 0, 0); SHUTX = .72; DEADNECK = 6; PITCH = 46
FY = [24.0]; LENS = 44
SHOW = ("walk", "attract", "discharge"); LABEL = dict(attract="chama o raio para si", discharge="solta o choque", attack="estocada de espinhos", display="baixa a cerca de espinhos")
INFO = dict(clade="SAUROPOD", regions=["desert"], drops=[("minecraft:bone", 3, 7), ("minecraft:leather", 2, 5)], guide="desert",
    parts=dict(skull=5, jaw=4, tooth=6, spine=10, ribcage=3, pelvis=3, tail=3, forelimb=3, hindlimb=3, egg=1),
    java=["size(10.0, 2.6, 1.9, 0.80, 0.7)", "body(3200, 5.0, 12)", "egg(EggSize.LARGE, 14000, 0x4E3020, 0xE2CFA4)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 25, Defense.STAND)", "strike(8, 26)", "famousFor(SourceType.BONE)", "warns()", "attracts()"],
    pt=("Bajadassauro", "Cretáceo Inf. · Herbívoro", "Na tempestade, os espinhos puxam os raios e protegem tudo em volta. Carregado, dá choque em quem ataca e enche frascos de experiência.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Bajadasaurus", "Early Cretaceous · Herbivore", "In a storm its spines draw the lightning and shield all around. Charged, it shocks attackers and fills bottles with experience.\n\nDNA: Desert. Fossil bones are 3x more likely to be its own."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.45, .60, .71, .13, .009, .8, 2.0, 12, WALK), run=(.82, .74, .58, .17, .016, 1.1, 1.5, 17, WALK), t=1.7, w=9, fight="stamp")
# z, y, up, down, half width (without the sail)
ST = dict(t7=(-92, 32.0, .8, .8, .8), t6=(-76, 30.4, 1.4, 1.5, 1.4), t5=(-59, 29.6, 2.3, 2.6, 2.3), t4=(-42, 30.0, 3.9, 4.4, 3.7), t3=(-26, 31.4, 6.0, 7.0, 5.7), t1=(-9, 33.2, 8.2, 10.4, 8.4),
          h1=(5, 33.4, 9.0, 12.8, 10.0), b1=(18, 32.0, 9.0, 13.4, 10.4), b2=(30, 30.8, 8.2, 11.6, 8.8), b3=(37, 31, 6.8, 8.8, 6.6))
NK = dict(n0=(34, 31.6, 7.0, 9.2, 6.2), n1=(46, 35.4, 4.6, 5.6, 4.3), n2=(58, 36.8, 3.2, 3.8, 3.0), n3=(69.5, 35.0, 1.9, 2.4, 1.9))
PIV = dict(body=(0, 34), tail_1=(-9, 33.6), tail_2=(-26, 31.6), tail_3=(-42, 30.1), tail_4=(-59, 29.7), tail_5=(-76, 30.4), neck_1=(35.5, 32.4), neck_2=(46, 35.4), neck_3=(58, 36.8), head=(71.3, 35.0))
RIDGE = dict(tail_2=(-37, -31), tail_1=(-24, -18, -12), body=(-5, 1, 7, 13, 19))                                 # low hump of single spines over the hips
SAIL = [(-42, 0), (-30, 1.0), (-16, 3.0), (-2, 4.2), (10, 3.6), (22, 2.2)]
# the fence: place along the neck, free length (px), lean forward at the root and at the point (degrees from the vertical), half gap at the root, splay outwards
SPIKE = dict(body=[(29, 7, -8, 26, 1.7, 7)], neck_1=[(36, 11, -4, 42, 1.8, 7), (42, 16, 0, 56, 1.8, 7)], neck_2=[(47.5, 21, 5, 66, 1.8, 8), (53, 25, 10, 74, 1.7, 9)], neck_3=[(58, 27, 14, 78, 1.6, 10), (62, 18, 18, 72, 1.4, 13), (65.6, 8, 16, 60, 1.1, 13)])


def build(hip=HIP):
    m = D.Model(SP, 4.0, shadow=1.6); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.56 if side else .8, wb=.68 if side else .8, tuck=True), **k})

    def top(z):
        Q = sorted((*list(ST.values())[:-1], *NK.values())); return interp([(k[0], k[1] + k[2]) for k in Q], z)

    def ridge(bone):
        """one box per vertebra under thick skin, tops of different height"""
        pz, py = PIV[bone]; out = []
        for i, z in enumerate(RIDGE.get(bone, ())):
            h = interp(SAIL, z) + (.3 if i % 2 else -.1); a = -math.degrees(math.atan2(top(z + 3) - top(z - 3), 6)); out.append(box(f"{bone}_blade{i}", (3 if h > 2.6 else 2, h + 2, 6), (0, top(z) - py + h / 2 - 1, z - pz), (a, 0, 0), "ridge", .03 * (i % 2)))
        return out

    def fence(bone):
        """each spine in four straight pieces that bend forward: a stout root in the skin, the bone, the horn sheath and a blunt point"""
        pz, py = PIV[bone]; out = []
        for i, (z, L, a0, a1, x, sp) in enumerate(SPIKE.get(bone, ())):
            p = np.array([x, top(z) - py - 1.2, z - pz]); cuts = (.24, .28, .26, .22); done = 0
            for j, f in enumerate(cuts):
                n = max(2, round(L * f + (1.2 if not j else .4))); t = done + f / 2; done += f; a = math.radians(a0 + (a1 - a0) * min(1, t * 1.25)); o = math.radians(sp * (1 - .75 * t)); d = np.array([math.sin(o), math.cos(o) * math.cos(a), math.cos(o) * math.sin(a)])
                side = np.array([1.0, 0, 0]) - d * d[0]; side /= np.linalg.norm(side); R = np.column_stack([side, d, np.cross(side, d)]); w = 2 if j < (3 if L > 20 else 2) else 1; e = (.12, 0, -.14, .10)[j]
                out += pair(f"{bone}_sp{i}{j}", (w, n, 3 if not j and L > 12 else w), p + d * (n - .4) / 2, euler(R), "root" if not j else "point", e, at=t); p = p + d * (n - .5)
            out.append(box(f"{bone}_web{i}", (3 if L > 9 else 2, 3, 5), (0, top(z) - py + .5, z - pz), (-math.degrees(math.atan2(top(z + 2) - top(z - 2), 4)), 0, 0), "ridge", .02 * (i % 2)))
        return out

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=3), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1), *ridge("body"), *fence("body")])
    for i in range(3): bone(f"neck_{i + 1}", f"neck_{i}" if i else "body", [*seg(f"neck_{i + 1}", f"neck{i + 1}", f"n{i}", f"n{i + 1}", "neck", i < 2, o=(5 if not i else 1.4, 1), ob=7 if not i else 2, ot=3 if not i else 2.4, diag=1 if not i else 0), *fence(f"neck_{i + 1}")])
    a, b = PIV["neck_3"], PIV["head"]; HD.add(m, "neck_3", (0, b[1] - a[1], b[0] - a[0]), PITCH)
    for i, (a, b) in enumerate((("t3", "t1"), ("t4", "t3"), ("t5", "t4"), ("t6", "t5"), ("t7", "t6")), 1):
        bone(f"tail_{i}", f"tail_{i - 1}" if i > 1 else "body", [*seg(f"tail_{i}", f"tail{i}", a, b, "tail", i < 4, o=(0, 3 if i < 4 else 2), diag=1 if i < 3 else 0), *(ridge(f"tail_{i}") if i < 3 else [])])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    """short: the upper arm is little more than half as long as the thigh"""
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 7.8, FY[0], 29), (10, 0, 0), [box(f"{p}_sh", (7, 16, 10), (k * .2, -3.2, -.4), (0, 0, k * -3), "leg"), box(f"{p}_el", (6, 5, 7), (0, -9.4, -.2), (0, 0, 0), "leg", .04)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -11.0, 0), (-15, 0, 0), [box(f"{p}_fore", (6, 11, 6), (0, -4.6, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -9.0, 0), (5, 0, 0), [box(f"{p}_hand", (7, 5, 7), (0, -2.2, .2), (0, 0, 0), "foot"), box(f"{p}_thumb", (2, 2, 4), (-k * 3.4, -3.4, 3.2), (12, k * 18, 0), "hoof"),
        *[box(f"{p}_nail{i}", (2, 2, 2), (x, -3.8, 3.3), (0, 0, 0), "hoof") for i, x in enumerate((-1.9, 1.9))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 7.9, hip - 3, -1), (-9, 0, 0), [box(f"{p}_th", (9, 19, 15), (k * .5, -3.4, 0), (0, 0, k * -3), "leg"), box(f"{p}_th2", (8, 9, 10), (k * .1, -13.8, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -17.4, 0), (15, 0, 0), [box(f"{p}_shank", (7, 12, 8), (0, -4.9, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.8, 0), (-6, 0, 0), [box(f"{p}_sole", (8, 5, 9), (0, -2.6, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_claw{i}", (2, 2, L), (x * k, -4.2, 5.2), (8, k * yaw, 0), "hoof") for i, (x, yaw, L) in enumerate(((-2.7, 6, 5), (.1, -4, 4), (2.8, -14, 3)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed

    class Bajada(H.Maker):
        def neck(self, a=0, h=0, y=0, hy=0, roll=0):
            """downwards it bends mostly at the shoulder: the long points must not reach the ground before the mouth does"""
            w = (.70, .30, .0) if a > 0 else (1 / 3,) * 3
            return {**{b: [a * w[i], y / 3, 0] for i, b in enumerate(self.necks)}, "head": [h, hy, roll]}

        def calm(self):
            super().calm(); f, n, tl, w, t0 = self.stand, self.neck, self.tail, self.c["w"], self.c["t"]; up = lambda x: max(0.0, x)                                # noqa: E731
            # threat: neck bowed until the fence of points stands level before it, shaken from side to side
            self.put("display", 2.0 * t0, lambda t: add(f(-.03 - .008 * S(2 * t), 2, fl=(.06, 0, 0), fr=(-.03, 0, 0)), n(22 + 4 * S(2 * t), 2, 16 * S(t), 6 * S(t), 5 * S(2 * t)), jaw(8 * up(S(3 * t))), tl(8, w * 3, 2 * t)), 48)
            # attract: stands wide, neck lifted as a whole until the points look at the sky, a slow shiver through the row (loop)
            wide = f(-.03, -3, fl=(.07, 0, 0), fr=(-.03, 0, 0), bl=(-.03, 0, 0))
            self.put("attract", 3.2, lambda t: add(wide, n(-44 + 2.5 * S(t), 14 + 2 * S(t + .2), 5 * S(t), 2 * S(t), 1.2 * S(8 * t)), jaw(3 + 3 * up(S(2 * t))), tl(14, w * 1.4, t)), 48)
            # discharge: draws the neck back, whips the points down and forward at tick 12 of 36, stands trembling, comes back
            st = lambda y, p, a: f(y, p, fl=(.10 * a, 0, 0), fr=(.02 * a, 0, 0), bl=(-.05 * a, 0, 0))                                                          # noqa: E731
            self.put("discharge", 1.8, keyed([(0, add(f(-.012), n(0, 0), tl(4), jaw())), (.20, add(st(-.02, -4, .3), n(-34, 14), tl(-4), jaw(6))), (.34, add(st(-.05, 5, 1), n(20, 0), tl(16), jaw(22))),
                *[(.38 + .05 * i, add(st(-.05, 5, 1), n(20 + (1.5 if i % 2 else -1), 0, 5 if i % 2 else -5, 0, 3 if i % 2 else -3), tl(16), jaw(20))) for i in range(7)], (.82, add(st(-.02, 1, .5), n(6, 0), tl(8), jaw(4))), (1, add(f(-.012), n(0, 0), tl(4), jaw()))]), 45, False)
    return Bajada(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(E70.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HORN = (72, 62, 52)
    RAMP = {("forest", 1): [(18, 18, 22), (30, 30, 35), (46, 45, 50), (66, 64, 68), (110, 106, 104), (206, 201, 190), (240, 236, 226)],
            ("forest", 0): [(46, 42, 42), (64, 59, 57), (84, 78, 74), (106, 99, 93), (136, 128, 118), (184, 176, 162), (208, 201, 187)],
            ("desert", 1): [(44, 24, 17), (74, 41, 26), (124, 74, 44), (152, 96, 58), (182, 130, 86), (226, 208, 176), (242, 230, 206)],
            ("desert", 0): [(72, 52, 40), (98, 73, 55), (132, 103, 77), (154, 124, 94), (176, 148, 116), (208, 194, 168), (224, 213, 190)],
            ("arctic", 1): [(22, 23, 27), (40, 41, 46), (92, 92, 94), (148, 146, 142), (194, 192, 186), (228, 226, 220), (246, 245, 240)],
            ("arctic", 0): [(52, 39, 30), (78, 59, 44), (108, 84, 62), (134, 107, 80), (158, 132, 102), (180, 156, 126), (198, 178, 150)]}
    # horn at the root, eye; then the horn at the point
    HEADC = {("forest", 1): ((58, 50, 46), (188, 122, 52)), ("forest", 0): ((86, 76, 68), (150, 108, 64)), ("desert", 1): ((64, 40, 28), (120, 74, 40)), ("desert", 0): ((96, 74, 56), (118, 84, 54)), ("arctic", 1): ((58, 66, 62), (92, 70, 48)), ("arctic", 0): ((78, 66, 54), (92, 72, 52))}
    TIP = {("forest", 1): (214, 200, 170), ("forest", 0): (176, 162, 138), ("desert", 1): (232, 212, 170), ("desert", 0): (196, 178, 146), ("arctic", 1): (206, 190, 120), ("arctic", 0): (170, 150, 118)}
    THROAT = {k: v[2] for k, v in RAMP.items()}

    def marks(self, s, v, x, y, z):
        """Three animals. forest: a mantled guereza (black, a white cape that hangs along the flank, white end of the tail); desert: a quagga (dark brown and cream bands on neck and shoulders that fade into a plain back, white belly);
        tundra: a common eider (white back and neck, black flank and tail, a rosy breast; the female brown with dark bars)"""
        n = vnoise(x, y, z, 7, 1); b = vnoise(x, y, z, 2.2, 5); m = self.male; t = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))); to = lambda q, f=1.0: (t - q) * f      # noqa: E731
        if self.v == "forest":
            if z < -58 + 5 * (n - .5): return to(5.8 - .7 * (b < .35), 1.0 if m else .8)
            c = interp([(-34, .80), (-14, .66), (6, .56), (24, .60), (36, .78), (46, .95)], z); d = interp([(-34, .03), (-14, .13), (6, .24), (24, .20), (36, .10), (46, .02)], z)      # upper edge of the cape and how far it hangs
            hang = d * (.75 + .5 * ((x * 7 + z * 13) % 3.1 / 3.1)) + .06 * (n - .5)
            if -36 < z < 45 and c - hang < v < c + .04 * (n - .5): return to(5.9 - .8 * (b < .3), 1.0 if m else .75)
            return to(1.2 + .9 * b + (1.0 if v < .2 else 0), .95 if m else .8)
        if self.v == "desert":
            fade = max(0, min(1, (z - 2) / 26)); w = 4.6 + .8 * (z > 40); ph = (z + 3.4 * (v - .5) + 2.2 * (n - .5)) % w
            if v < .24 + .05 * (n - .5): return to(5.8 - .5 * (b < .3), .95 if m else .8)
            if z < -30: return to(5.0 + .6 * b, .9 if m else .7)
            if fade > .08 and ph < w * (.20 + .24 * fade) and v < .97: return to(3.0 + 2.6 * fade, 1.0 if m else .75)
            return to(2.7 - 1.7 * fade + .5 * (n - .5), .95 if m else .8)
        if not m: return to((1.0 if (z * .9 + 2.0 * (n - .5) + 3 * v) % 3.4 < 1.3 and v > .12 else 3.6) + .5 * b, .9)
        e = interp([(-60, 1.2), (-20, 1.0), (-8, .74), (10, .60), (26, .46), (34, .30), (44, .0)], z) + .06 * (n - .5)
        if v < e: return to(.7 + .8 * b, 1.0)
        return to(5.8 - .5 * (b < .3), .95)

    def face(self, c, x, y, z, v):
        r = self.ramp; m = self.male
        if self.v == "forest": return mix(c, r[5], .78 if m else .6) if v < .36 and z > -1 or z > 15 else mix(c, r[0], .5) if v > .7 else c                          # white beard round a black face
        if self.v == "desert":
            if v > .30 and z < 12 and (z + .35 * y) % 4.8 < 1.9: return mix(c, r[5], .85 if m else .6)
            return mix(c, r[0 if m else 1], .72 if z > 13 else .5)
        if not m: return mix(c, r[1], .5) if v > .62 else mix(c, r[4], .4)
        if v > .60 and z < 13: return mix(c, r[0], .9)                                                                                     # black cap, a breath of green on the nape
        return mix(c, (164, 186, 142), .75) if z < -1 else mix(c, r[5], .85)

    def texel(self, bone, c, face, i, j, rw, rh):
        r, key = c.role, c.key
        if r[0] == "h" and r != "hoof" or r == "tongue": return HD.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; m = self.male; sf = face in ("east", "west")
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)                                                      # noqa: E731
        if r in ("ridge", "root"):
            s, v = self.spine(bone, y, z); v = .93 if r == "ridge" else .97; t = max(.4, min(6, interp(self.TONE, v - self.LOW[self.v]) - self.marks(z, v, x, y, z))); skin = T(t, .35); lo, hi = self.HEADC[(self.v, int(m))][0], self.TIP[(self.v, int(m))]
            return mul(skin, 1.05 if face == "top" else .97) if r == "ridge" else mix(skin, lo, max(0, .75 * ny - .1))
        if r == "point":
            lo, hi = self.HEADC[(self.v, int(m))][0], self.TIP[(self.v, int(m))]; k = max(0, min(1, (c.at - .20 + .26 * (ny - .5)) / .72)); col = mix(lo, hi, k * k * (3 - 2 * k)); ring = (j + (c.at > .5)) % 3 == 0 and c.at < .8                    # growth rings of a horn, smooth at the point
            return mul(col, (.86 if ring else 1.0) * (.86 if nr[1] < -.5 else 1.08 if nr[1] > .5 else 1.0))
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v))
            if v < .30 and nr[1] > .6: v = .30
            t = T(max(.3, min(6, interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))) - self.marks(s, v, x, y, z))), .45)
            return mul(t, .82 + .18 * max(0, min(1, v / .4)))
        if r in ("leg", "foot"):
            v = max(.44, min(.8, y / 36)); fold = .5 if y % 4 < 1.1 and 4 < y < 14 and vnoise(x, y, z, 4, 3) > .42 else 0; inn = .5 if nr[0] * side < -.5 else 0; low = max(0, min(1, (17 - y + 4 * (vnoise(x, y, z, 6, 2) - .5)) / 5))
            hi = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))) - self.marks(min(z, 34), v, x, y, min(z, 34)); lo = dict(forest=1.6, desert=5.0, arctic=1.2 if self.male else 2.6)[self.v]
            return T(max(.3, hi * (1 - low) + lo * low - fold + inn), .4)
        return super().texel(bone, c, face, i, j, rw, rh)
