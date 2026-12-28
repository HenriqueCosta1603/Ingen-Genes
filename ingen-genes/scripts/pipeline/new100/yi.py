"""InGen Genes, new dinosaur no. 100 - Yi qi ("strange wing"). Few sharp blocks; the skin of the wing hangs between thin plates that open like the fan of a bat.
Outline after the silhouette by E. Willoughby (phylopic.org) and the figures of Xu et al. (2015, Nature 521) and Dececchi et al. (2020, iScience 23); used only to take measurements.
Identity: a dinosaur the size of a pigeon with wings of naked skin, spread by three clawed fingers, the third by far the longest, and by a long rod of bone or gristle that grows from the wrist and that no other
dinosaur had; a short blunt head with big eyes and a few teeth that point forwards at the tip of the jaws; feathers like paint brushes; a stump of a tail with four ribbons.
Against the Archaeopteryx: skin instead of flight feathers, short face, no long tail. Against the bats: feathers, a beakless dinosaur head, two free legs it walks on.
Fact: 380 g; the rod is longer than the forearm; black and red-brown pigment grains in the feathers, the red-brown ones on the head; forests round lakes, northern China, 160 million years ago. It glided poorly and could
hardly beat its wings (Dececchi et al. 2020). Inferred: the ribbons, from its relative Epidexipteryx. Guess: the pattern of the coat (after bats), how it folded its wings, insects as food, and that it would lend its wings."""
from kit67 import *
from skin import *
import raptor as R67, yi_head as AH
from fold import fold
SP, HIP, SCALE, LIGHT = "yi", 14.0, .1235, True
SHUT = (0, 0, 0); SHUTX = .30; PITCH = 6
A1, A2, A3, Q1, Q2 = 74, -152, 118, 73, -46                                  # folded arm: shoulder, elbow, wrist; folded feathers: all of them point back
SHOW = ("glide", "lift", "walk"); LABEL = dict(glide="plana", perched="nas costas do jogador", lift="abre as asas e plana com você", fly="bate as asas", land="pousa", idle="arruma as asas", display="abre as asas", walk="anda")
CAMS = dict(lift=dict(lens=27), glide=dict(cam=[-2.6, -2.4, 4.2], target=[0, .45, .8], lens=36), walk=dict(lens=40))  # room for the open wings
INFO = dict(clade="THEROPOD", regions=["forest"], drops=[("minecraft:bone", 0, 1), ("minecraft:feather", 0, 2)], guide="forest",
    parts=dict(skin_feather=9, skull=3, jaw=3, tooth=2, claw=3, spine=1, ribcage=1, pelvis=1, hindlimb=3, forelimb=5, tail=1),
    java=["size(0.6, 0.26, 0.28, 0.85, 0.3)", "body(0.38, 4.6, 1)", "egg(EggSize.SMALL, 4200, 0x1E1A1C, 0xD8823A)",
          "life(Diet.CARNIVORE, Social.SOLITARY, Hunt.NONE, Activity.DIURNAL, 80, 45, Defense.FLEE)", "strike(2, 12)", "famousFor(SourceType.SKIN_FEATHER)", "perches()", "lends()"],
    pt=("Yi qi", "Jurássico Méd. · Carnívoro", "Asas de pele, como morcego. Dê um olho de aranha: ele sobe em você e abre as asas quando você cai.\n\nDNA: Floresta. A pena fóssil é 3x mais provável de ser dele."),
    en=("Yi qi", "Middle Jurassic · Carnivore", "Wings of skin, like a bat. Give it a spider eye: it climbs on you and spreads its wings when you fall.\n\nDNA: Forest. Fossil feathers are 3x more likely to be its own."))
CYCLE = dict(walk=(.40, .82, .62, .20, .05, .032, 0, 3, 30), run=(.21, 1.08, .28, .34, .10, .055, 5, 1.5, 42), stalk=(.62, .82, .68, .20, .20, .008, 5, 1.5, 22),
             t=.62, tail=(1, .6, .4, .3), wave=4, strike="peck")
# z, y, up, down, half width
ST = dict(t2=(-8.5, 14.6, .9, .9, .9), t15=(-6, 14.6, 1.5, 1.7, 1.4), t1=(-3.4, 14.4, 2.7, 3.2, 2.5), h1=(1.6, 14.2, 3.3, 4.0, 3.1), b1=(7, 14.8, 3.4, 4.2, 3.2), b2=(11, 15.8, 2.8, 3.1, 2.5))
NK = dict(n0=(9.4, 16.4, 2.6, 3.4, 2.5), n1=(12.0, 19.2, 2.2, 2.4, 2.1), n2=(13.2, 21.6, 1.8, 1.6, 1.7))
PIV = dict(body=(0, 14), tail_1=(-3.4, 14.6), tail_2=(-6, 14.8), tail_3=(-9, 14.8), tail_4=(-23, 14.8), neck_1=(10.0, 17.0), neck_2=(12.0, 19.4), head=(13.0, 22.0))


def plume(key, root, L, w, rot, role, **tag):
    """one feather: a plate half a pixel thick, root at root, pointing back; rot turns it round the root"""
    R = ry(math.radians(rot[1])) @ rx(math.radians(rot[0])); c = np.array(root, float) + R @ np.array([0, 0, -L / 2])
    return fine([box(key, w + (L * 2,), tuple(v * 2 for v in c), euler(ry(math.radians(rot[1])) @ rx(math.radians(rot[0]))), role, **tag)], 2)


def ribbons(m, tip):
    """four long ribbons, two pairs, in two joints so that they stream"""
    out = []
    for q, (x, yaw, L) in enumerate(((.35, 3.5, 15), (.75, 10, 14))):
        for s, k in (("l", 1), ("r", -1)):
            x0 = k * (x + (math.sin(math.radians(yaw)) * 13.4 if tip else 0))
            out += plume(f"rib{q}_{s}{'b' if tip else 'a'}", (x0, .25 - .3 * q + .06 * (k > 0), .4), L - (2 if tip else 0), (3 if tip and q == 0 else 2, 1), (0, -k * yaw, 0), "rect", n=q, k=k, tip=tip)
    return out


def build(hip=HIP):
    m = D.Model(SP, .30, shadow=.1); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.9, wb=.74), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "chest", "h1", "b1", "torso", o=(1, 1)), *seg("body", "breast", "b1", "b2", "torso", o=(1, 0)),
        box("mantle", (5, 1, 7), (0, 3.5, 5.6), (-8, 0, 0), "plume"), box("mane", (4, 1, 6), (0, 3.3, .6), (3, 0, 0), "plume"), box("vent", (4, 2, 5), (0, -1.9, -4.0), (-18, 0, 0), "down"), box("bib", (4, 3, 4), (0, -2.4, 9.6), (-32, 0, 0), "down")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)), box("ruff", (5, 3, 3), (0, .9, .8), (-46, 0, 0), "plume")])
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.2, .4), ob=1.6))
    AH.add(m, "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), PITCH)
    bone("tail_1", "body", seg("tail_1", "tail1", "t15", "t1", "tail", o=(0, 1)))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t2", "t15", "tail", o=(0, 0)) + [box("ttuft", (3, 1, 5), (0, .9, -2.6), (4, 0, 0), "plume")])
    bone("tail_3", "tail_2", ribbons(m, False)); bone("tail_4", "tail_3", ribbons(m, True))
    for s, k in (("l", 1), ("r", -1)): wing(m, s, k); leg(m, s, k, hip)
    return m


def wing(m, s, k):
    m.add(f"{s}_arm", "body", (k * 3.0, 1.0, 9.2), (A1, 0, 0), [box(f"{s}_upper", (2, 8, 3), (0, -3.2, 0), (0, 0, 0), "arm"), box(f"{s}_brush", (1, 7, 3), (k * .2, -3.2, -2.0), (0, 0, 0), "down")])
    m.add(f"{s}_tertials", f"{s}_arm", (k * .5, 0, -.5), (-3 - A1, 0, 0), [c for i, (y, L) in enumerate(((.1, 6.5), (-1.6, 7.0), (-3.3, 7.5))) for c in plume(f"{s}_tert{i}", (k * (.55 - .13 * i), y, 0), L, (1, 5), (1.5 * i, 0, 0), "skin", n=i, k=k)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -6.8, 0), (A2, 0, 0), [box(f"{s}_lower", (2, 9, 2), (0, -4.0, 0), (0, 0, 0), "arm", -.05)])
    m.add(f"{s}_secondaries", f"{s}_forearm", (k * .9, 0, 0), (Q1, 0, 0), [])
    for i, L in enumerate(SEC): feather(m, s, k, "secondaries", i, L, FOLD_S(i), (1, 4))
    m.add(f"{s}_hand", f"{s}_forearm", (0, -8.2, 0), (A3, 0, 0), [box(f"{s}_palm", (2, 3, 2), (0, -1.0, 0), (0, 0, 0), "arm", -.1)])
    m.add(f"{s}_primaries", f"{s}_hand", (k * .9, -.4, 0), (Q2, 0, 0), [])
    for i, L in enumerate(PRI): feather(m, s, k, "primaries", i, L, FOLD_P(i), (1, 4))


# the skin of the wing: plates with a bone each. Folded they lie on each other in a narrow point, open they stand side by side; (y, z, turn) of the root in both poses. Plate 0 of the hand carries the rod of the wrist,
# 3 the long third finger, 5 the second and 6 the first; the skin between them is shorter, so that the edge hangs in bows
SEC, PRI = (8.0, 8.6, 9.4, 10.4, 11.8, 13.6), (17.4, 14.6, 15.0, 19.0, 13.6, 14.4, 9.6)
ROD = {0: 2.4, 3: 1.2, 5: 1.2, 6: 1.4}                                       # how far the bone sticks out of the skin
FOLD_S, OPEN_S = lambda i: (1.3 - .72 * i, 1.15 * i, -7 + 1.7 * i), lambda i: (1.6 - 1.55 * i, 0, -1.6 * i)
FOLD_P, OPEN_P = lambda i: (.5 - .36 * i, -1.6 - .25 * i, 3 + 1.2 * i), lambda i: (.9 - .30 * i, 0, -13.0 * i)


def feather(m, s, k, group, i, L, f, w):
    hand = group == "primaries"; x = (.36 - .18 * i) if hand else (.40 - .115 * i); yaw = k * (.5 + .45 * i + (.25 if hand else 0)); c = plume(f"{s}_{group[:3]}{i}", (0, 0, 0), L, (1, 4 if not hand else 5), (0, yaw, 0), "skin", n=i + (6 if hand else 0), k=k)
    if hand and i in ROD:                                                    # the bone that spreads it, with its claw
        T = L + ROD[i]; q = lambda z: (-math.sin(math.radians(yaw)) * z, 0, -math.cos(math.radians(yaw)) * z)                        # noqa: E731
        c += plume(f"{s}_rod{i}", (0, 0, 0), T, (2, 2), (.35, yaw + k * .5, 0), "digit", n=i)
        if i: c += [box(f"{s}_c{i}", (1, 1, 2), tuple(a + b for a, b in zip(q(T + .3), (0, -.45, 0))), (24, yaw, 0), "claw", -.24)]
    m.add(f"{s}_{group[0]}f{i}", f"{s}_{group}", (k * x, f[0], f[1]), (f[2], 0, 0), c)


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 2.3, hip, 0), (-36, 0, 0), [
        box(f"{s}_th1", (3, 6, 6), (k * .27, -1.4, -.1), (4, 0, 0), "thigh"), box(f"{s}_th2", (3, 5, 4), (k * .2, -5.4, -.1), (1.5, 0, 0), "thigh", -.08), box(f"{s}_trous", (2, 6, 3), (k * .3, -4.6, -2.6), (14, 0, 0), "down")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -7.2, 0), (68, 0, 0), [box(f"{s}_calf", (2, 6, 3), (k * .1, -2.2, -.4), (3, 0, 0), "thigh"), box(f"{s}_cuff", (2, 6, 3), (k * .1, -2.6, -1.8), (9, 0, 0), "down", -.12), box(f"{s}_shank", (2, 5, 2), (0, -6.4, -.2), (0, 0, 0), "down", -.1)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -9.1, 0), (-46, 0, 0), [box(f"{s}_meta", (1, 6, 1), (0, -2.4, 0), (0, 0, 0), "foot", .08), box(f"{s}_boot", (1, 4, 2), (k * .1, -1.6, -.7), (0, 0, 0), "down", .05)])
    t = [box(f"{s}_pad", (2, 1, 2), (0, -.5, 0), (0, 0, 0), "foot", -.1)]
    for n, x, yaw, L in (("3", 0, 0, 4), ("4", k * .7, -24, 3), ("2", -k * .7, 24, 2)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .4]); up = .5 if n == "2" else 0
        t += [box(f"{s}_toe{n}", (1, 1, L), o + d * (L / 2) + (0, -.5 + up * .4, 0), (-14 if up else 0, ya, 0), "foot", {"3": -.10, "4": -.14, "2": -.12}[n]), box(f"{s}_claw{n}", (1, 1 + (n == "2"), 1), o + d * (L + .3) + (0, -.55 + up, 0), (0, ya, 0), "claw", -.2)]
    t += [box(f"{s}_hallux", (1, 1, 2), (-k * .5, -.4, -1.5), (-12, -16 * k, 0), "foot", -.2)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -4.8, 0), (14, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """moves in jerks like a bird: preens, bobs the tail, flutters"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Yi(GL.Light):
        def calm(self):
            super().calm(); s, n, arms, tail = self.stand, self.neck, self.arms, self.tail
            breathe = lambda t: add(body(.9 * S(t)), {"neck_1": [-.9 * S(t), 0, 0]})
            # idle: quick looks to both sides, runs the snout through the feathers of a wing, shakes itself, bobs the tail
            look = keyed([(0, n()), (.03, n(-4, 4, 12, 26)), (.10, n(-4, 4, 12, 26)), (.12, n(-6, 6, -14, -30, 8)), (.20, n(-6, 6, -14, -30, 8)), (.22, n(-8, 8, 0, 0, 16)), (.28, n(-8, 8, 0, 0, 16)), (.30, n()),
                          (.36, n(26, 26, 62, 56, 14)), (.58, n(30, 32, 66, 58, 14)), (.63, n()), (.78, n(-8, 6)), (.82, n(6, -4, 10, 18)), (.92, n(6, -4, 10, 18)), (1, n())])

            def idle(t):
                pr, sh, bob = wave(t, .34, .62), wave(t, .64, .76), wave(t, .80, .96); q = S(44 * t)
                return add(s(-.02 + .012 * S(2 * t) - .03 * sh), breathe(4 * t), look(t), n(0, 8 * pr * S(26 * t)), jaw(7 * pr * max(0, S(26 * t))), body(-3 * sh, 0, 6 * sh * q), n(0, 0, 0, 0, 12 * sh * q),
                           tail(4 * sh + 9 * bob * max(0, S(16 * t)), 3 + 6 * sh * q, 2 * t), {"l_arm": [0, 0, -14 * pr - 16 * sh], "r_arm": [0, 0, 16 * sh], "l_forearm": [10 * pr, 0, 0]})
            self.put("idle", 9.0, idle, 200)
            # call: chatters with the head up, tail pumping
            f = keyed([(0, s(0)), (.14, add(s(-.05), n(12, 0), body(6))), (.28, add(s(.01), n(-18, 4), body(-8), jaw(16), tail(12))), (.76, add(s(.01), n(-16, 6), body(-8), jaw(16), tail(12))), (1, s(0))])
            self.put("call", 1.2, lambda t: add(f(t), jaw(14 * max(0, S(6 * t)) * wave(t, .22, .82)), n(-5 * S(6 * t) * wave(t, .22, .82)), tail(8 * S(6 * t) * wave(t, .2, .85), 0)), 40, False)
    return Yi(sp)


def wings(length, flap, up=0, sweep=44, n=16):
    """arms from folded to straight out; the feathers open like a fan"""
    sn = lambda t, a, p=0: a * math.sin(2 * math.pi * (t + p)); b = {}
    for s, k in (("l", 1), ("r", -1)):
        b[f"{s}_arm"] = lambda t, k=k: (-A1 - 2, 0, k * (86 + up + sn(t, flap)))
        b[f"{s}_tertials"] = lambda t: (A1 - 3, 0, 0)
        b[f"{s}_forearm"] = lambda t, k=k: (-A2 - 14, 0, k * sn(t, flap * .3, -.08))
        b[f"{s}_secondaries"] = lambda t: (-Q1 + 8, 0, 0)
        b[f"{s}_hand"] = lambda t, k=k: (-A3 + 18, 0, k * sn(t, flap * .4, -.16))
        b[f"{s}_primaries"] = lambda t: (-Q2 - sweep, 0, 0)
    out = curve(length, b, n)
    for s in "lr":
        for g, N, F, O in (("s", len(SEC), FOLD_S, OPEN_S), ("p", len(PRI), FOLD_P, OPEN_P)):
            for i in range(N): f, o = F(i), O(i); out[f"{s}_{g}f{i}"] = {"rotation": {"0": [round(o[2] - f[2], 2), 0, 0]}, "position": {"0": [0, round(o[0] - f[0], 3), round(f[1] - o[1], 3)]}}
    return out


def curve(T, fs, n=16): return {b: {"rotation": {f"{round(T * i / n, 4):g}": [round(float(v), 3) for v in f(i / n)] for i in range(n + 1)}} for b, f in fs.items()}


def post(mk):
    m = mk.m
    for nm in ("rest", "sleep"):                                                    # belly on the branch, wings shrugged up along the flanks
        a = mk.A[nm]; B = a["bones"]
        for s in "lr":
            for b in ("arm", "forearm", "hand"):
                for v in B[f"{s}_{b}"]["rotation"].values(): v[:] = [0, 0, 0]
            B[s + "_arm"]["position"] = {"0": [0, 1.6, 0]}
        rot, pos = BA.pose_from_anim(a, 0.0); lo = min(float(-p[1]) for c in m.parts["body"].cubes for p in BA.corners(m, "body", c, rot, pos).values())
        for v in B["root"]["position"].values(): v[1] = round(v[1] - lo + .05, 2)
    fold(mk)
    sn = lambda t, a, p=0: a * math.sin(2 * math.pi * (t + p))

    def air(T, flap, up, sweep, tilt=2, legs=1.0, neck=0, tail=-2, bob=1.5, fwd=0):
        L = {"body": lambda t: (tilt + sn(t, bob), 0, 0), "neck_1": lambda t: (24 + neck, 0, 0), "neck_2": lambda t: (12, 0, 0), "head": lambda t: (-32 - neck - tilt, 0, 0), "tail_1": lambda t: (tail + sn(t, bob, -.2), 0, 0),
             "tail_2": lambda t: (tail * .6 + sn(t, bob, -.3), 0, 0), "tail_3": lambda t: (tail * .4 + sn(t, bob, -.4), 0, 0), "tail_4": lambda t: (sn(t, bob, -.5), 0, 0)}
        for s, k in (("l", 1), ("r", -1)):                                            # legs drawn up under the belly and trailing, or swung forward to land
            L[f"{s}_thigh"] = lambda t, k=k: (64 * legs - 34 * fwd, 0, k * 6); L[f"{s}_shin"] = lambda t: (-20 * legs - 30 * fwd, 0, 0); L[f"{s}_foot"] = lambda t: (34 * legs + 16 * fwd, 0, 0); L[f"{s}_toe"] = lambda t: (44 * legs - 10 * fwd, 0, 0)
        return {"loop": True, "animation_length": T, "bones": {**curve(T, L), **wings(T, flap, up, sweep)}}
    mk.A["fly"] = air(.32, 42, 6, 14, bob=3); mk.A["glide"] = air(2.4, 3, 9, 16)
    mk.A["land"] = air(.30, 30, 30, 6, tilt=-34, legs=.25, neck=-16, tail=16, bob=3, fwd=1)
    up = air(.35, 0, 40, 10, tilt=-24, legs=.3, neck=-10, tail=10); up["loop"] = "hold_on_last_frame"; stand = 0
    for b, c in up["bones"].items():                                                  # from the ground into the first stroke
        for w in ("rotation", "position"):
            if w not in c: continue
            if len(c[w]) == 1: v = c[w]["0"]; c[w] = {f"{.22 * i / 8:g}": [round(e * (i / 8) ** 2, 3) for e in v] for i in range(9)}; continue
            for t, v in c[w].items(): f = min(1, float(t) / .22); v[:] = [round(e * f * f, 3) for e in v]
    mk.A["takeoff"] = up
    # both on a player, DinoLendGoal. "perched": clings to the back, wings folded, looks over the shoulders, ribbons hang; 80 ticks, loop. "lift": holds on to the shoulders with its feet, wings wide open; 48 ticks, loop
    P = {"body": lambda t: (-58 + sn(t, 1.2), 0, 0), "neck_1": lambda t: (26, 8 * sn(t, 1), 0), "neck_2": lambda t: (22, 6 * sn(t, 1), 0), "head": lambda t: (8 + sn(t, 3, .3), 24 * sn(t, 1), 6 * sn(t, 1, .2)),
         "tail_1": lambda t: (-6, 0, 0), "tail_2": lambda t: (-6 + sn(t, 2), 0, 0), "tail_3": lambda t: (-10 + sn(t, 3, -.1), 0, 0), "tail_4": lambda t: (-8 + sn(t, 4, -.2), 0, 0)}
    for s, k in (("l", 1), ("r", -1)):
        P[f"{s}_thigh"] = lambda t, k=k: (-64, 0, k * 14); P[f"{s}_shin"] = lambda t: (34, 0, 0); P[f"{s}_foot"] = lambda t: (-20, 0, 0); P[f"{s}_toe"] = lambda t: (4, 0, 0); P[f"{s}_arm"] = lambda t, k=k: (-20, 0, k * 10)
    mk.A["perched"] = {"loop": True, "animation_length": 4.0, "bones": curve(4.0, P)}
    up = air(2.4, 4, 14, 12, tilt=-24, legs=.1, neck=-8, tail=2, bob=2)
    for s, k in (("l", 1), ("r", -1)):
        for b, v in (("thigh", (-22, 0, k * 10)), ("shin", (10, 0, 0)), ("foot", (0, 0, 0)), ("toe", (36, 0, 0))):
            for w in up["bones"][f"{s}_{b}"]["rotation"].values(): w[:] = v
    mk.A["lift"] = up
    a = mk.A["display"]; a["bones"].update(wings(a["animation_length"], 9, up=30, sweep=4))


class Coat(R67.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HIPV = .8
    # forest: painted bat (orange fingers in black skin); desert: spotted bat of the dry canyons (black and white patches, rosy skin); tundra: hoary bat (dark brown frosted with silver, yellowish throat)
    RAMP = {("forest", 1): [(24, 20, 22), (36, 29, 30), (50, 38, 36), (68, 49, 42), (104, 70, 50), (164, 104, 62), (198, 138, 84)],
            ("forest", 0): [(44, 34, 30), (60, 46, 39), (78, 60, 49), (97, 75, 60), (124, 98, 78), (160, 130, 102), (184, 156, 126)],
            ("desert", 1): [(28, 24, 26), (42, 36, 37), (58, 50, 49), (78, 67, 63), (116, 102, 94), (206, 196, 180), (232, 224, 208)],
            ("desert", 0): [(76, 62, 52), (98, 80, 66), (120, 99, 81), (142, 119, 97), (168, 146, 121), (200, 182, 156), (218, 202, 178)],
            ("arctic", 1): [(46, 40, 38), (66, 58, 54), (92, 83, 78), (126, 118, 112), (164, 158, 152), (204, 200, 194), (228, 226, 220)],
            ("arctic", 0): [(66, 58, 53), (86, 76, 69), (108, 97, 88), (130, 118, 108), (154, 142, 131), (182, 171, 159), (202, 193, 181)]}
    # crown, eye; skin of the wing, the bones in it, bare skin of snout and leg
    X = {("forest", 1): ((206, 112, 48), (176, 112, 56), (34, 28, 30), (214, 118, 50), (92, 66, 56)), ("forest", 0): ((142, 96, 62), (158, 108, 62), (58, 46, 42), (150, 100, 66), (96, 76, 64)),
         ("desert", 1): ((228, 220, 204), (172, 122, 66), (150, 98, 88), (206, 150, 132), (150, 112, 102)), ("desert", 0): ((168, 146, 121), (164, 120, 72), (138, 104, 90), (178, 142, 122), (146, 118, 104)),
         ("arctic", 1): ((214, 190, 140), (160, 112, 62), (72, 60, 56), (150, 128, 108), (92, 80, 74)), ("arctic", 0): ((158, 138, 108), (150, 108, 66), (88, 76, 70), (138, 122, 108), (104, 92, 84))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    RECT = {("forest", 1): (198, 108, 48), ("forest", 0): (112, 84, 64), ("desert", 1): (226, 218, 202), ("desert", 0): (150, 128, 106), ("arctic", 1): (206, 202, 196), ("arctic", 0): (138, 126, 115)}      # the ribbons

    def cap(self, col, v, z):
        """head: the red-brown pigment of the fossil"""
        if self.v == "desert": return mix(col, self.ridge, .85 if self.male else .3) if v < .34 or z < 1.5 and v > .4 else col                       # white patch behind the ear
        return mix(col, self.ridge, (.82 if self.male else .5) * max(0, min(1, (v + .25))))

    def throat(self, col, z): return mix(col, self.ridge, .6 if self.male else .3)

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 3, 1); m = self.male; q = math.floor(s)
        if self.v == "forest": return 1.4 if n > .66 and v > .3 else 0
        if self.v == "desert": return (5 if m else 1.8) if v > .62 and (z > 7 and abs(x) > 1 or z < 0) and n > .34 else 0                               # white patches on the shoulders and over the rump
        return (2.2 if m else 1.2) if (q + math.floor(v * 6)) % 2 == 0 and n > .36 and v > .25 else 0                                                   # frosted tips

    def web(self, c, face, i, j, rw, rh, nz, across):
        """naked skin: fine folds along the plate, veins across, paler towards the bones"""
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; d = 1 - nz; row = math.floor(d * c.d); n = across; k = getattr(c, "n", 0); f = 1.0
        if row == c.d - 1: return mix(W, B, .35)                                                     # seam of the free edge
        if (row + 2 * n + 3 * k) % 7 == 0: W = mix(W, B, .13)                                       # veins
        elif (n + k) % 3 == 0: f = .90
        if self.v == "forest" and self.male and d < .30: W = mix(W, B, .55 * (1 - d / .30))           # orange runs out from the arm
        return mul(W, f * (1.05 if rnd(row // 2, n, k) > .7 else 1))

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return AH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; W, B, skin = self.EXTRA[(self.v, int(self.male))]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
        if r == "skin": return self.web(c, face, i, j, rw, rh, nz, min(c.h - 1, math.floor((1 - ny) * c.h)))
        if r == "rect":
            R = self.RECT[(self.v, int(self.male))]; a = min(c.w - 1, math.floor(nx * c.w)); row = math.floor((1 - nz) * c.d); tip = getattr(c, "tip", False)
            if tip and c.d - row < 7: R = mix(R, self.ramp[0], .75)                                  # dark end
            elif row % 9 < 2 and self.v != "desert": R = mix(R, self.ramp[1], .35)
            return mul(R, .82 if a == c.w // 2 else 1.05 if (row + a) % 2 else .97)
        if r == "arm": return mix(self.tone(1.9 + (.8 if i % 2 else 0), c, face, i, j, x, y, z, .5), B, .30 if bone.endswith("hand") else .12)
        if r == "digit": return mul(B, (1.10 if j % 2 else .94) * (.78 if face == "bottom" else 1))
        if r == "down": return self.tone(4.0 - (.9 if i % 2 == 0 else 0) + (.8 if j == rh - 1 else 0), c, face, i, j, x, y, z, .5)
        if r == "neck":
            s, v = self.spine(bone, y, z)
            if v > .45 and z > 11: return mix(super().texel(bone, c, face, i, j, rw, rh), self.ridge, .5 if self.male else .25)
        return super().texel(bone, c, face, i, j, rw, rh)
