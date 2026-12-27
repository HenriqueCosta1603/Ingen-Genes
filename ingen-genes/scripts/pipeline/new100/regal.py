"""InGen Genes, new dinosaur no. 91 - Regaliceratops peterhewsi, "Peter Hews' royal horned face". Few sharp blocks; head sculpted on its own (regal_head.py).
Only the skull is known (without the lower jaw). Body as in the Diabloceratops of this mod (measured on the Albertaceratops of S. Hartman), enlarged by a ninth to 5 m, with a flatter back and longer thighs like the other long-nosed
horned dinosaurs. 1 model pixel = 5 cm.
Identity: the crown: a short round frill ringed with broad plates like the points of a king's crown, a tall blunt horn on the nose and two tiny ones over the eyes.
Against the Triceratops: nose and brow horns have changed places, half the size; against the Styracosaurus: plates, no spikes; against the Kosmoceratops: plates stand out, not a fringe that hangs forward.
Fact: about 5 m, 2 t; St. Mary River Formation, southwestern Alberta, 68.5 to 67.5 million years ago, river plains near the sea. Its kin with long brow horns lost to it in looks: it came to the short brow horns and big nose horn
of the other branch of the family on its own (Brown and Henderson 2015), so horns and crowns were made to be looked at and to impress rivals.
Guess: that it settled quarrels by a duel of two while the rest looked on, that it bows to a crown, and the colours (wapiti stag with a monarch butterfly, bighorn ram with a royal flycatcher, muskox with a red-breasted goose)."""
from kit67 import *
from skin import *
import regal_head as KH
SP, HIP, SCALE, QUAD, LIKE = "regaliceratops", 29.4, .8, True, "triceratops"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20; PITCH = 28
FY = [22.8]
LENS, LIFT = 45, .86
SHOW = ("walk", "joust", "homage"); LABEL = dict(challenge="desafia o líder", joust="golpe do duelo", homage="faz reverência", attack="chifrada para cima", display="mostra a coroa")
INFO = dict(clade="ORNITHISCHIAN", regions=["badlands"], drops=[("minecraft:bone", 3, 6), ("minecraft:leather", 2, 5)], guide="desert",
    parts=dict(skull=8, jaw=4, tooth=5, spine=3, ribcage=3, pelvis=2, tail=2, forelimb=3, hindlimb=3, egg=1),
    java=["size(5.0, 1.9, 1.8, 0.70, 0.5)", "body(2000, 7.0, 12)", "armor(5)", "egg(EggSize.MEDIUM, 10000, 0x8A2F1C, 0xF0C24A)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 25, 38, Defense.STAND)", "strike(6, 20)", "famousFor(SourceType.BONE)", "warns()", "jousts()"],
    pt=("Regaliceratops", "Cretáceo Sup. · Herbívoro", "Desafia o líder de um bando de monstros. Os outros só assistem e fogem se ele cair. Use capacete de ouro perto dele.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Regaliceratops", "Late Cretaceous · Herbivore", "Duels the leader of a gang of monsters. The rest just watch, and run if he falls. Wear a golden helmet near it.\n\nDNA: Badlands. Fossil bones are 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.15, .54, .68, .15, .013, 1.2, 2.4, 20, WALK), run=(.44, .72, .43, .22, .033, 2.0, 1.5, 28, TROT), t=1.1, w=6, fight="horns")
# z, y, up, down, half width; 20 px = 1 m
ST = dict(t5=(-41, 13.0, .7, .7, .7), t4=(-32.5, 13.6, 1.4, 1.4, 1.4), t3=(-24, 15.8, 2.7, 2.6, 2.3), t2=(-16, 20.2, 4.8, 4.6, 3.7), t1=(-8.5, 25.2, 6.6, 8.4, 6.5),
          h1=(0, 27.0, 8.8, 13.0, 9.0), b1=(10, 27.0, 9.6, 14.4, 10.4), b2=(19, 26.4, 9.4, 13.2, 9.8), b3=(26.5, 24.8, 7.6, 9.4, 7.6))
NK = dict(n0=(24, 25.2, 8.0, 9.2, 7.2), n1=(31, 24.2, 4.6, 6.2, 5.8), n2=(37.5, 23.8, .6, 5.4, 4.4))
PIV = dict(body=(0, 29.4), tail_1=(-8.5, 25.4), tail_2=(-16, 20.4), tail_3=(-24, 16.0), tail_4=(-32.5, 13.7), neck_1=(25.5, 24.6), head=(37, 23.8))


def build(hip=HIP):
    m = D.Model(SP, 2.3, shadow=.95); S = {**ST, **NK}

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
    m.add(f"{p}_upper", None, (k * 7.5, FY[0], 22.8), (30, 0, 0), [box(f"{p}_sh", (6, 13, 10), (0, 1.1, 0), (0, 0, 0), "leg"), box(f"{p}_up", (5, 9, 7), (k * .1, -7.5, .3), (0, 0, 0), "leg", -.08)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -11.3, 0), (-42, 0, 0), [box(f"{p}_elbow", (4, 6, 6), (k * .1, -1.1, -.4), (0, 0, 0), "leg"), box(f"{p}_fore", (4, 9, 5), (0, -6.0, .2), (0, 0, 0), "leg", -.05)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -9.3, .2), (12, 0, 0), [box(f"{p}_palm", (6, 4, 6), (0, -1.9, .4), (0, 0, 0), "foot", .1),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -2.8, z), (0, k * y, 0), "hoof", .08) for i, (x, z, y) in enumerate(((-2.0, 3.5, 0), (.2, 3.9, 0), (2.4, 3.2, -24)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.6, hip, -.6), (-20, 0, 0), [box(f"{p}_th", (7, 16, 12), (k * .4, -3.4, -.4), (4, 0, 0), "leg"), box(f"{p}_kn", (6, 9, 9), (k * .3, -12.0, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -14.9, 0), (38, 0, 0), [box(f"{p}_calf", (5, 8, 7), (k * .1, -2.1, -.4), (0, 0, 0), "leg", -.05), box(f"{p}_shank", (4, 8, 5), (0, -7.8, 0), (0, 0, 0), "leg", .05)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -11.4, 0), (-18, 0, 0), [box(f"{p}_sole", (6, 4, 8), (0, -1.9, .5), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -2.9, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-2.1, 4.5), (0, 4.9), (2.1, 4.5)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """slow, sure of itself, everything is done with the crown up: it calls one out, meets him with the horn of its nose, and bows only to a crown"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    jaw = lambda a=0: {"jaw": [a, 0, 0]}
    up = lambda x: max(0.0, x)
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Regal(H.Maker):
        def attack(self):
            """nose down, steps in and hooks the horn up"""
            f, n, tl = self.stand, self.neck, self.tail; T = .95
            k = [(0, f()), (.18, add(f(-.06, 4, fl=(-.05, 0, 0), fr=(.05, 0, 0)), n(14, 18), tl(-5, 6))), (.34, add(f(-.03, 0, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(4, -4), tl(5))),
                 (.46, add(f(.0, -6, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(-18, -30, 0, 3, 6), jaw(10), tl(9, -6))), (.68, add(f(-.02, -1), n(-6, -4, 0, -7, -8), tl(2))), (1, f())]
            self.put("attack", T, keyed(k), 36, False); self.hit = .34 * T

        def calm(self):
            super().calm(); f, n, tl = self.stand, self.neck, self.tail

            def step(t, a, b=.12, h=.08, r=18):
                q = ((t - a) % 1) / b; return (0, h * math.sin(math.pi * q), r * math.sin(math.pi * q)) if 0 < q < 1 else (0, 0, 0)
            # "challenge": chin down until the crown stands upright, swings it slowly to both sides, scrapes the ground twice with the right foot, then throws the head up and bellows (tick 34)
            k = keyed([(0, f()), (.12, add(f(-.04, 3), n(10, 26))), (.24, add(f(-.04, 3), n(10, 26, 10, 12, 10))), (.38, add(f(-.04, 3), n(10, 26, -10, -12, -10))), (.48, add(f(-.05, 4), n(12, 24))),
                       (.62, add(f(-.05, 4), n(12, 24))), (.70, add(f(.0, -7), n(-22, -14), jaw(20), tl(10))), (.86, add(f(.0, -7), n(-24, -14), jaw(17), tl(10))), (1, f())])
            def challenge(t):                                                                        # noqa: E306
                p = wave(t, .40, .50) + wave(t, .52, .62); q = (t - .40) / .10 if t < .51 else (t - .52) / .10
                return add(k(t), tl(0, 10 * S(2 * t)), jaw(3 * S(12 * t) * wave(t, .66, .92)), self.paw(p, q) if p else {})
            self.put("challenge", 2.6, challenge, 78, False)
            # "joust": leans in with the crown up, drives the horn of the nose forward on tick 8, hooks it up on tick 11, stands and shakes the crown
            k2 = [(0, add(f(-.03, 2), n(6, 16))), (.17, add(f(-.07, 5, fl=(-.06, 0, 0), fr=(-.02, 0, 0), bl=(-.05, 0, 0), br=(-.05, 0, 0)), n(16, 22, -6, -6), tl(-6, 8))), (.33, add(f(-.05, 1, fl=(.16, 0, 0), fr=(.06, 0, 0)), n(2, -6, 0, 0), tl(6))),
                  (.46, add(f(.0, -9, fl=(.16, 0, 0), fr=(.06, 0, 0)), n(-19, -24, 8, 10, 14), jaw(12), tl(12, -10))), (.60, add(f(-.01, -5, fl=(.10, 0, 0), fr=(.04, 0, 0)), n(-14, -10, -6, -8, -10), tl(7, 6))),
                  (.74, add(f(-.02, 0), n(0, 10, 6, 8, 8), tl(3, -4))), (.87, add(f(-.03, 2), n(6, 16, -4, -5, -5), tl(0, 3))), (1, add(f(-.03, 2), n(6, 16)))]
            self.put("joust", 1.2, keyed(k2), 48, False)
            # "homage": right fore foot forward, sinks on the bent left one, the crown bows to the ground, stays there, rises again
            low = add(f(-.05, 15, fr=(.30, 0, 0), fl=(-.16, 0, 0)), n(22, 6), tl(10))
            k3 = keyed([(0, f()), (.10, add(f(-.01, -2), n(-10, -8), tl(3))), (.30, low), (.45, add(low, n(3, 2))), (.66, add(low, n(0, 0))), (.84, add(f(-.01, 0, fr=(.12, 0, 0)), n(-6, -6), tl(3))), (1, f())])
            self.put("homage", 3.0, lambda t: add(k3(t), tl(0, 5 * S(2 * t))), 60, False)
            # showing off: chin down, so that the crown stands upright, turns it slowly from side to side
            self.put("display", 3.2, lambda t: add(f(-.03, 2, fr=step(t, .10), fl=step(t, .60)), {"body": [0, 3 * S(t), 1.5 * S(t)]}, n(8, 24 + 3 * S(4 * t), 10 * S(t), 14 * S(t + .04), 14 * S(2 * t)), jaw(6 * up(S(4 * t))), tl(8, 12, 2 * t)), 64)

        def paw(self, p, q):
            """the right fore foot drawn back over the ground; replaces the pose of that leg"""
            l = self.legs["fr"]; H = self.H; a = self.stand(-.05, 4, fr=(.10 * math.cos(math.pi * max(0, min(1, q))) * p, .10 * p, 14 * p)); b = self.stand(-.05, 4)
            return {x: [u - v for u, v in zip(a[x], b[x])] for x in a if x.split("@")[0] in l.names}
    return Regal(sp)


class Coat(Skin):
    """forest: a wapiti stag (tan body, dark brown neck and legs, pale rump), crown of a monarch butterfly; desert: a bighorn ram (grey brown, white rump, belly and muzzle), crown of a royal flycatcher;
    tundra: a muskox (dark brown, pale saddle and pale feet), crown of a red-breasted goose"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(38, 28, 24), (98, 68, 44), (132, 96, 62), (160, 121, 80), (182, 144, 100), (204, 172, 130), (224, 200, 164)],
            ("forest", 0): [(62, 50, 42), (108, 84, 62), (134, 107, 80), (154, 126, 96), (172, 145, 114), (194, 171, 140), (212, 193, 166)],
            ("desert", 1): [(48, 38, 34), (92, 74, 62), (118, 97, 81), (141, 118, 99), (162, 139, 118), (190, 172, 150), (222, 208, 188)],
            ("desert", 0): [(72, 60, 52), (112, 95, 82), (134, 116, 100), (152, 134, 117), (169, 152, 135), (192, 178, 160), (214, 203, 187)],
            ("arctic", 1): [(24, 20, 20), (44, 33, 29), (62, 46, 39), (82, 62, 51), (104, 81, 66), (150, 124, 98), (190, 166, 134)],
            ("arctic", 0): [(48, 41, 38), (70, 57, 50), (90, 74, 64), (110, 92, 79), (130, 111, 96), (164, 144, 122), (190, 172, 148)]}
    HEADC = {("forest", 1): ((0, 0, 0), (206, 146, 58)), ("forest", 0): ((0, 0, 0), (168, 118, 62)), ("desert", 1): ((0, 0, 0), (222, 170, 64)), ("desert", 0): ((0, 0, 0), (180, 138, 72)),
             ("arctic", 1): ((0, 0, 0), (186, 112, 52)), ("arctic", 0): ((0, 0, 0), (150, 104, 66))}
    # crown: ground, second colour, dark
    FR = {("forest", 1): ((222, 108, 28), (244, 168, 62), (30, 24, 24)), ("forest", 0): ((176, 112, 66), (202, 154, 104), (66, 52, 46)), ("desert", 1): ((214, 62, 36), (58, 58, 132), (30, 26, 46)), ("desert", 0): ((196, 122, 62), (92, 90, 122), (66, 58, 68)),
          ("arctic", 1): ((158, 58, 34), (238, 234, 224), (26, 25, 28)), ("arctic", 0): ((142, 90, 68), (206, 200, 190), (62, 58, 58))}
    CROWN = {"forest": (232, 140, 44), "desert": (222, 84, 44), "arctic": (176, 74, 44)}
    HORN = {"forest": ((232, 214, 172), (70, 52, 42)), "forestf": ((206, 190, 158), (96, 78, 64)), "desert": ((226, 206, 164), (74, 56, 46)), "desertf": ((204, 188, 158), (98, 80, 66)), "arctic": ((222, 214, 198), (58, 50, 48)), "arcticf": ((196, 188, 174), (88, 78, 74))}
    LOW = dict(forest=.0, desert=.0, arctic=.0)
    WHITE = {1: (238, 230, 214), 0: (218, 209, 194)}

    def pattern(self, s, v, x, y, z, bone):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; W = self.WHITE[int(m)]; k = 1 if m else .55
        if self.v in ("forest", "desert") and (bone == "tail" and z > -22 or bone == "torso" and z < -4 + 3 * n) and v > .30: return mix(self.ramp[5], W, .75)       # the pale rump
        if self.v == "forest":
            if bone == "neck" or bone == "torso" and z > 19 + 6 * abs(v - .5) + 6 * n:                                                           # dark mane, in strands
                return mix(self.ramp[2], self.ramp[0], (.85 if rnd(math.floor(z * 1.2), math.floor(y / 4), 3) > .3 else .55) * k)
            return self.ramp[1] if v < .15 + .08 * n and bone == "torso" else None
        if self.v == "desert": return W if bone == "torso" and v < .17 + .09 * n else self.ramp[1] if v > .92 + .05 * n and bone != "leg" else None
        if bone == "torso" and v > .74 + .08 * n and 2 < z < 17 + 4 * n: return mix(self.ramp[5], self.ramp[6], rnd(math.floor(x), math.floor(z / 3), 2))      # the pale saddle
        if bone in ("torso", "neck") and v < .5 and rnd(math.floor(z * .9), 0, 5) > .5: return mix(self.ramp[1], self.ramp[0], .6 * k)                       # hanging strands
        return None

    def face(self, v, z, x, y):
        m = self.male; n = vnoise(x, y, z, 5, 2) - .5; W = self.WHITE[int(m)]
        if self.v == "forest": return mix(self.ramp[2], self.ramp[0], .8 if m else .4) if z < 5 + 2 * n and v < .75 or z > 23 + 2 * n else None
        if self.v == "desert": return W if z > 22 + 2 * n and v < .8 or v < .14 and z > 6 else None
        return self.ramp[5] if v > .62 + .1 * n and 12 < z < 23 else self.ramp[0] if z > 25 + 2 * n else None

    def jaw(self, z, x, y):
        return mix(self.ramp[2], self.ramp[0], .7 if self.male else .35) if self.v == "forest" else self.WHITE[int(self.male)] if self.v == "desert" else None

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "frill"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role; m = self.male
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); p = self.pattern(z, v, x, y, z, r)
            if p: return mul(p, .95 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.03)
            t = interp(self.TONE, v - self.LOW[self.v]); row = math.floor(v * 6); cs = z + (row % 2) * 3.5; ci = math.floor(cs / 7); a, b = cs % 7 - 2 - 2 * rnd(ci, row, 3), (v * 6 - row) * 5 - 2.4
            if .3 < v < .95 and rnd(ci, row, 8) > .3 and abs(a) < 1.4 and abs(b) < 1.4: t += .8 if b < -.3 else -.8                                    # large scales in rows, as on the skin of its relatives
            return T(t)
        if r == "leg":
            out = nr[0] * side > -.5; v = max(.36, min(1, (y - 2) / 36)); p = self.pattern(z, v, x, y, z, "leg") if out and y > 14 else None
            if p: return mul(p, .97)
            g = math.floor(y / 5.5); h2 = z + (g % 2) * 3; w = math.floor(h2 / 6); sc = .8 if out and y > 13 and rnd(w, g, 5) > .35 and abs(h2 % 6 - 3) < 1.5 and abs(y % 5.5 - 2.7) < 1.4 else 0      # large scales
            if self.v != "desert" and y < 13.5 + 3 * vnoise(x, y, z, 3, 2): return T(1.1 if m else 1.4, .2) if self.v == "forest" else T(5.0, .4)                    # dark legs
            return T(interp(self.TONE, max(v, .5)) + (0 if out else .8) + (sc if y % 5.5 > 2.4 else -sc), .5)
        if r == "foot": return T(1.0 if j else .7, .4) if self.v == "forest" else T(5.0, .4) if self.v == "arctic" else T(2.4 if j else 2.0, .4)
        if r == "hoof": return mul((92, 78, 66) if self.v != "arctic" else (62, 64, 70), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
