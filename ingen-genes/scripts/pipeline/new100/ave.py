"""InGen Genes, living birds - the workshop they share. A bird module brings one dictionary (P) with its measures and one Coat with its feathers.
Every bird has two sets of wings: the folded one lies on the flank (l_fold, r_fold), the open one (l_w1 arm, l_w2 forearm, l_w3 hand with single primaries) stands out to the side.
A clip shows one of them: every clip has scale channels for both, and going from one to the other the game grows one out of the other.
The body is built level along z and stands upright by the turn of its bone (pitch); in flight the clips turn it level again. z forward, y up, model pixels; angles in Minecraft degrees."""
from kit67 import *
from skin import *
import ave_head as AH
TINY = .002
OPEN, SHUTW = ("w1", "w2", "w3"), ("fold",)


def turned(key, size, root, a, up, k, role, inflate=0.0, **tag):
    """a plate that starts at root and points out to the side, a degrees back, up degrees up"""
    tag["k"] = k; R = ry(math.radians(k * a)) @ rz(math.radians(k * up)); c = np.array(root, float) + R @ np.array([k * size[0] / 2, 0, 0]); return box(key, size, c, euler(R), role, inflate, **tag)


def build(P, hip):
    m = D.Model(P["sp"], P.get("height", .6), shadow=P["shadow"]); ST, NK, PIV = P["st"], P["nk"], P["piv"]; S = {**ST, **NK}; W, F, T, G_ = P["wing"], P["fold"], P["tail"], P["leg"]
    m.bone_scale = {} if P.get("flipper") else {f"{s}_{b}": (TINY,) * 3 for s in "lr" for b in OPEN}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]; return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.60, wb=.62, hs=.60, diag=3, o=(.5, .5)), **k})
    q = list(ST); cubes = []
    for n, (a, b) in enumerate(zip(q, q[1:])): cubes += seg("body", f"t{n}", a, b, "torso", **P.get("seg", {}).get(n, {}))
    m.add("body", None, (0, hip, 0), (-P["pitch"], 0, 0), cubes + P.get("extra", lambda: [])())
    nk = list(NK); up = P["pitch"]; r1, r2 = P["bend"]
    m.add("neck_1", "body", (0, PIV["neck_1"][1], PIV["neck_1"][0]), (r1, 0, 0), seg("neck_1", "nk0", nk[0], nk[1], "neck"))
    m.add("neck_2", "neck_1", (0, PIV["neck_2"][1] - PIV["neck_1"][1], PIV["neck_2"][0] - PIV["neck_1"][0]), (r2, 0, 0), seg("neck_2", "nk1", nk[1], nk[2], "neck") + P.get("collar", lambda: [])())
    P["headrest"] = up - r1 - r2 + P.get("nod", 0); P["head"].add(m, "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), P["headrest"])
    # ---- tail: a fan of plates, each with its own bone
    z, y = T["at"]; L, w, N = T["L"], T["w"], T["n"]
    m.add("tail_1", "body", (0, y, z), (T.get("rest", 0), 0, 0), [box("tl_top", T["root"], (0, .3, -T["root"][2] / 2 + 1), (0, 0, 0), "torso"), *P.get("tailextra", lambda: [])()])
    m.add("tail_f0", "tail_1", (0, 0, -1), (0, 0, 0), [box("rect0", (w, 1, L), (0, 0, -L / 2), (0, 0, 0), "rect", T.get("thin", -.32), n=0, L=L)])
    for i in range(1, N + 1):
        Li = L - T["short"][i - 1]
        for s, k in (("l", 1), ("r", -1)): m.add(f"tail_f{i}{s}", "tail_1", (k * T["dx"] * i, -T.get("dy", .13) * i, -1), (0, k * T["yaw"] * i, 0), [box(f"rect{i}_{s}", (w, 1, Li), (0, 0, -Li / 2), (0, 0, 0), "rect", T.get("thin", -.32), n=i, L=Li)])
    for s, k in (("l", 1), ("r", -1)): folded(m, P, s, k); P.get("flipper") or spread(m, P, s, k); leg(m, P, s, k, hip)
    return m


def folded(m, P, s, k):
    F = P["fold"]; x, y, z = F["at"]
    m.add(f"{s}_fold", "body", (k * x, y, z), (F.get("slope", 0), k * F.get("yaw", 0), k * F.get("roll", 0)), [box(f"{s}_{n}", size, (k * c[0], c[1], c[2]), (r[0], k * r[1], k * r[2]), "fwing", inf, n=n, k=k) for n, size, c, r, inf in F["slabs"]])


def spread(m, P, s, k):
    W = P["wing"]; x, y, z = W["at"]; b, par, at = 0, "body", (k * x, y, z)
    for n, (L, C, cov, yaw) in enumerate(W["seg"]):                                    # length, chord, chord of the coverts, how far the bone points back
        q = []; o = 1.4 if n < 2 else .5
        if n < 2 or C: q.append(box(f"{s}_pl{n}", (L + o + 1, 1, C), (k * (L + o - 1) / 2, -.12 * n, W["lead"] - C / 2), (0, 0, 0), "wfly", -.32, n=n, k=k, x0=b, C=C))
        q.append(box(f"{s}_cv{n}", (L + o + 1, 1, cov), (k * (L + o - 1) / 2, .36 - .1 * n, W["lead"] - cov / 2 + .1), (0, 0, 0), "wcov", -.25, n=n, k=k, x0=b, C=cov))
        q.append(box(f"{s}_bn{n}", (L + 1, W["bone"][n], W["bone"][n] + (n < 2)), (k * L / 2, -.1, W["lead"] - W["bone"][n] / 2 + .2), (0, 0, 0), "wbone", n=n, k=k, x0=b))
        if n == 2:
            for i, (px, pz, a, l, w) in enumerate(W["prim"]): q.append(turned(f"{s}_pr{i}", (l, 1, w), (k * px, -.3 + .1 * i, W["lead"] + pz), a, W.get("curl", 3), k, "prim", -.36, n=i, L=l))
        m.add(f"{s}_w{n + 1}", par, at, (0, -k * yaw, 0), q); par, at = f"{s}_w{n + 1}", (k * L, 0, 0); b += L


def leg(m, P, s, k, hip):
    G_ = P["leg"]; L1, L2, L3 = G_["L"]; a = G_["rest"]; r = lambda q: [box(f"{s}_{c[0]}", c[1], (k * c[2][0], c[2][1], c[2][2]), (c[3][0], k * c[3][1], k * c[3][2]), c[4], c[5] if len(c) > 5 else 0) for c in q]
    m.add(f"{s}_thigh", None, (k * G_["x"], hip, 0), (a[0], 0, 0), r(G_["thigh"]))
    m.add(f"{s}_shin", f"{s}_thigh", (0, -L1, 0), (a[1], 0, 0), r(G_["shin"]))
    m.add(f"{s}_foot", f"{s}_shin", (0, -L2, 0), (a[2], 0, 0), r(G_["foot"]))
    q = [box(f"{s}_pad", G_["pad"], (0, -G_["pad"][1] / 2 + .3, 0), (0, 0, 0), "toe", G_.get("thin", 0))]
    for n, x, z, yaw, L in G_["toes"]:                                                # toes: name, root, turn outwards, length; negative length = the hind toe
        R = ry(math.radians(k * yaw)); d = R @ np.array([0, 0, 1.0]) * (1 if L > 0 else -1); o = np.array([k * x, 0, z]); l = abs(L); t = G_["t"]
        q += [box(f"{s}_toe{n}", (t, t, l), o + d * l / 2 + (0, -t / 2 + .3, 0), euler(R), "toe", G_.get("thin", 0)), box(f"{s}_cl{n}", (1, G_["claw"][0], G_["claw"][1]), o + d * (l + G_["claw"][1] / 2 - .3) + (0, -G_["claw"][0] / 2 + .2, 0), euler(R @ rx(math.radians(24 if L > 0 else -24))), "talon", G_["claw"][2])]
    for n, (size, z) in enumerate(G_.get("web", ())): q.append(box(f"{s}_web{n}", size, (0, -size[1] / 2 + .34, z), (0, 0, 0), "toe", G_.get("webthin", -.3)))   # skin between the toes
    m.add(f"{s}_toe", f"{s}_foot", (0, -L3, 0), (-sum(a), 0, 0), q)


def fit(P):
    h = P["hip"]; low = lambda m: min(-p[1] for b in ("l_toe",) for c in m.parts[b].cubes if c.role != "talon" for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(P, h); d = low(m)
        if abs(d) < .005: break
        h -= d
    if P.get("flipper"): m = build(P, h); settle(m); m.finalize(); m.scale = P["scale"]; P["hip"] = h; return m, h             # one pair of wings only
    m = build(P, h); m.bone_scale = {f"{s}_fold": (TINY,) * 3 for s in "lr"}; settle(m); m.bone_scale = {f"{s}_{b}": (TINY,) * 3 for s in "lr" for b in OPEN}; settle(m); m.finalize(); m.scale = P["scale"]; P["hip"] = h
    return m, h


def maker(P, extra=None):
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed, root
    from gait57 import step, smooth
    sp = P["sp"]; pitch = P["pitch"]; r1, r2 = P["bend"]; N = P["tail"]["n"]; V = P["air"]

    class Bird(GL.Light):
        AIR = ("fly", "glide", "dive", "land", "takeoff", "hover")

        # ---- parts
        def fan(self, a=0, lift=0, y=0): return {"tail_1": [lift, y, 0], **{f"tail_f{i}{s}": [0, k * a * i / N, 0] for i in range(1, N + 1) for s, k in (("l", 1), ("r", -1))}}
        def fold(self, out=0, up=0, l=1, r=1):
            if P.get("flipper"): return {f"{s}_fold": [up * f, k * out * f, 0] for s, k, f in (("l", 1, l), ("r", -1, r))}          # swings away from the flank
            return {f"{s}_fold": [up * f, 0, k * out * f] for s, k, f in (("l", 1, l), ("r", -1, r))}

        def wing(self, up=(0, 0, 0), back=(0, 0, 0), tw=(0, 0, 0)):
            """the three parts of both open wings: raised, turned back, leading edge down; degrees"""
            return {f"{s}_w{n + 1}": [tw[n], -k * back[n], k * up[n] * UPSIGN] for n in range(3) for s, k in (("l", 1), ("r", -1))}

        def legs(self, t, s, f, toe, out=0):
            """both legs at angles in the world: thigh, shin, foot, toes; positive = back"""
            q = (t, s - t, f - s, toe - f); return {f"{d}_{n}": [a - r, 0, k * out * (n == "thigh")] for d, L, k in (("l", self.L, 1), ("r", self.R, -1)) for n, a, r in zip(("thigh", "shin", "foot", "toe"), q, L.rest)}

        def level(self, b=0, n1=0, n2=0, h=0, y=0, hy=0, roll=0):
            """the trunk at b degrees from level (positive = nose down), the head straight ahead whatever the trunk does"""
            return {"body": [b + pitch, 0, 0], "neck_1": [n1 - r1, y, 0], "neck_2": [n2 - r2, y, 0], "head": [-(b + n1 + n2) + h - P["headrest"], hy, roll]}

        def reach(self, stance, slope=34, gap=0.4, jaws=0):
            """as deep as the short neck lets it"""
            for g in range(12):
                try: return super().reach(stance, slope, gap + .8 * g, jaws)
                except SystemExit: pass
            raise SystemExit(f"{sp}: the bill stays too high")

        # ---- on the ground
        def gait(self, name):
            if not P.get("hop") or name == "stalk":
                super().gait(name)
                if name == "walk" and P.get("bob"): self.bob(name)
                return
            T, stride, duty, lift, drop, bob, lean, sway, push = self.c[name]; H = self.H; stride, lift, drop, bob = stride * H, lift * H, drop * H, bob * H      # both feet together

            def pose(t):
                a = t % 1; f = (a - duty) / (1 - duty) if a > duty else 0; hop = math.sin(math.pi * f) if a > duty else 0; sq = math.sin(math.pi * a / duty) if a < duty else 0; r = -drop * sq + bob * 3 * hop
                q = add(root(r), body(lean - 5 * hop + 5 * sq), {"head": [-lean + 5 * hop - 5 * sq, 0, 0]}, self.fan(0, 7 * hop - 4 * sq))
                for L in (self.L, self.R): q = add(q, step(L, a, stride, duty, lift, r, push, curl=self.curl, toes=self.toes * .7))
                return q
            self.put(name, T, pose, 24); self.speed[name] = stride / duty * self.px / T

        def bob(self, name):
            """the head stays where it is in the world while the body walks on, then catches up: twice a stride"""
            a = P["bob"]; c = self.A[name]; T = c["animation_length"]
            for k in list(c["bones"]["neck_1"]["rotation"]):
                t = 2 * float(k) / T % 1; g = 1 - t / .72 if t < .72 else smooth((t - .72) / .28); g = (g - .5) * 2 * a
                for b, f in (("neck_1", 1), ("neck_2", .5), ("head", -1.5)): c["bones"][b]["rotation"][k][0] = round(c["bones"][b]["rotation"][k][0] + g * f, 2)

        def attack(self):
            s, n = self.stand, self.neck; T = .5; a = P.get("peck", 1)
            k = keyed([(0, s(0)), (.2, add(s(-.02), n(-14 * a, 4), body(-5), jaw(16), self.fold(8))), (.42, add(s(-.08, (.1, -.06)), n(26 * a, 8), body(16), jaw(3), self.fold(14))), (.6, add(s(-.04), n(4, 0), body(4), jaw(12), self.fold(8))), (1, s(0))])
            self.put("attack", T, k, 20, False); self.hit = .21

        def calm(self):
            s, n, fold, fan = self.stand, self.neck, self.fold, self.fan; q = P.get("slow", 1); wag = P.get("wag", 0); puff = lambda t, k=1: add(body(.7 * k * S(t)), {"neck_1": [-.7 * k * S(t), 0, 0]})
            pr = P.get("preen", (30, 34, 58, 62)); on = lambda t, a, b: math.sin(math.pi * (t - a) / (b - a)) if a < t < b else 0
            look = keyed([(0, n()), (.02, n()), (.035, n(-3, 2, 14, 34)), (.11, n(-3, 2, 14, 34)), (.125, n(-3, 2, 10, 20, 14)), (.17, n(-3, 2, 10, 20, 14)), (.185, n(0, 0, -16, -40)), (.28, n(0, 0, -16, -40)), (.30, n(-4, 2)), (.36, n(-4, 2)),
                          (.41, n(*pr)), (.58, n(pr[0] + 6, pr[1] + 4, pr[2] + 4, pr[3])), (.63, n()), (.72, n()), (.80, n(-2, 0)), (.81, n(2, 6, 12, 30)), (.90, n(2, 6, 12, 30)), (.92, n()), (1, n())])

            def idle(t):
                nib, sh = on(t, .40, .60), on(t, .64, .73); z = S(40 * t)
                return add(s(-.015 * abs(S(2 * t)) - .03 * sh), puff(4 * t), look(t), n(0, 7 * nib * S(24 * t), 0, 0, 14 * sh * z), jaw(7 * nib * max(0, S(24 * t))), body(-2 * sh, 0, 6 * sh * z), fold(12 * nib, l=1, r=0), fold(10 * sh * abs(z), 4 * sh * z), fan(6 * sh, 5 * sh * z + wag * max(0, S(9 * t)) * (t > .76)))
            self.put("idle", 9 * q, idle, 220)
            al = keyed([(0, n(-14, 6)), (.10, n(-14, 6, 16, 34)), (.34, n(-14, 6, 16, 34)), (.37, n(-14, 8, 0, 0, 12)), (.50, n(-14, 8, 0, 0, 12)), (.53, n(-14, 6, -16, -36)), (.86, n(-14, 6, -16, -36)), (.89, n(-14, 6)), (1, n(-14, 6))])
            self.put("alert", 4 * q, lambda t: add(s(.02), body(-4), puff(3 * t), al(t), fold(3), fan(0, wag * max(0, S(4 * t)))), 80)
            self.show()
            cl = keyed([(0, s(0)), (.15, add(s(-.03), n(8, 4), body(4))), (.3, add(s(.02), n(-16, -4), body(-6), fold(5))), (.75, add(s(.02), n(-14, -4), body(-6), fold(5))), (1, s(0))])
            self.put("call", P.get("song", 1.2), lambda t: add(cl(t), jaw(20 * max(0, S(5 * t)) if .22 < t < .82 else 0), n(-4 * max(0, S(5 * t)) if .22 < t < .82 else 0), fan(0, 4 * S(5 * t) if .22 < t < .82 else 0)), 48, False)
            base = s(-P.get("squat", .14), (.12, -.08)); dn, nk = self.reach(base, P.get("dip", 48), gap=.2), add(body(6), n(10, 0)); up = add(body(4), n(0, -4))
            tear = P.get("tears")
            if tear:                                                                       # holds it with the feet, pulls strips off upwards
                c = keyed([(0, add(dn, jaw(16))), (.06, dn), (.13, add(dn, n(-4, 0, 6, 10))), (.20, add(dn, n(-4, 0, -6, -10))), (.28, up), (.31, add(up, n(-6, -8), jaw(18))), (.35, up), (.44, up), (.50, add(dn, jaw(16))), (.55, dn), (.62, add(dn, n(-6, 4, -6, -8))), (.72, up), (.76, add(up, n(-6, -8), jaw(18))), (.82, up), (.93, up), (1, add(dn, jaw(16)))])
                self.put("eat", 4.4 * q, lambda t: add(base, c(t), fold(10 + 3 * S(2 * t)), fan(10, -.3 * (c(t)["body"][0]))), 90)
            else:
                c = keyed([(0, nk), (.05, add(dn, jaw(8))), (.09, nk), (.14, add(dn, jaw(8))), (.18, nk), (.24, add(dn, jaw(8))), (.30, up), (.52, add(up, n(0, 0, 10, 20))), (.56, nk), (.62, add(dn, jaw(8))), (.66, nk), (.72, add(dn, jaw(8))), (.80, up), (.94, up), (1, nk)])
                self.put("eat", 2.8 * q, lambda t: add(base, c(t), fold(2), fan(0, -.35 * (c(t)["body"][0]))), 90)
            sip = keyed([(0, dn), (.14, add(dn, jaw(6))), (.24, dn), (.40, add(up, n(-14, -22))), (.62, add(up, n(-14, -22))), (.80, dn), (1, dn)]) if not P.get("sucks") else (lambda t: add(dn, jaw(3 + 3 * S(6 * t))))
            self.put("drink", 3 * q, lambda t: add(base, sip(t), fan(0, -.35 * (sip(t)["body"][0]))), 40)
            rz = keyed([(0, n(6, 4)), (.25, n(6, 4)), (.28, n(6, 4, 14, 26)), (.55, n(6, 4, 14, 26)), (.58, n(6, 6, -10, -18)), (.84, n(6, 6, -10, -18)), (.87, n(6, 4)), (1, n(6, 4))]); sit = -P.get("sit", .16)
            self.put("rest", 8 * q, lambda t: add(s(sit), puff(3 * t), rz(t), fold(3), fan(0, 3)), 64)
            sl = P.get("tuck", (10, 10, 84, 70)); self.put("sleep", 5, lambda t: add(s(sit * 1.3), puff(t, 1.6), n(*sl), fold(4), fan(0, 3)), 24)

        def show(self):
            s, n = self.stand, self.neck
            self.put("display", 1.8, lambda t: add(s(-.06), body(14 + 2 * S(t)), n(-8, -10, 0, 8 * S(t)), jaw(14 + 6 * S(3 * t)), self.fold(20 + 5 * S(6 * t)), self.fan(24, -14)), 60)

        # ---- in the air
        def fly(self, name, T, pose, n=24, loop=True):
            self.put(name, T, lambda t: add(self.wing(), self.fan(), pose(t)), n, loop); self.A[name]["bones"].setdefault("root", {"rotation": {"0": [0, 0, 0]}})

        def beat(self, t, amp, up=8, fold=1.0):
            """one stroke: the hand follows the arm and closes on the way up"""
            rise = max(0, S(t + .25 + .5)) ; a = V.get("lag", .09)
            return self.wing((up + amp * S(t + .25), .42 * amp * S(t + .25 - a), .62 * amp * S(t + .25 - 2 * a)), (0, 20 * fold * rise, 34 * fold * rise), (-10 * S(t), -4 * S(t), 0))

        def flight(self):
            T, amp = V["beat"], V["amp"]; tuck = self.legs(*V.get("tuck", (52, 92, 92, 160))); sway = V.get("bob", .9)
            hold = lambda b=0, h=0: self.level(b, V.get("n1", 4), V.get("n2", 4), h)
            self.fly("fly", T, lambda t: add(root(-sway * S(t + .25)), hold(-3 + 2 * S(t)), tuck, self.beat(t, amp), self.fan(V.get("fanfly", 8), -2 + 3 * S(t))))
            d = V.get("dihedral", 8); w = keyed([(0, n0 := self.neck()), (.2, n0), (.3, self.neck(0, 0, 10, 22)), (.5, self.neck(0, 0, 10, 22)), (.6, self.neck(0, 0, -10, -22)), (.85, self.neck(0, 0, -10, -22)), (1, n0)])
            self.fly("glide", 4.8, lambda t: add(hold(-1, 6 * V.get("spy", 0)), w(t), tuck, self.wing((d + 1.2 * S(2 * t), 2 + S(2 * t - .1), 3 + 2 * S(3 * t)), V.get("glideback", (0, 0, 0))), self.fan(V.get("fanglide", 30), -1, 5 * S(t))), 48)
            self.fly("dive", .8, lambda t: add(hold(6), tuck, self.wing((14, -4 + S(2 * t), -6 + 2 * S(4 * t)), V.get("diveback", (56, 12, 14))), self.fan(0, 0)), 12)
            wide = self.legs(*V.get("reach", (-46, 6, -46, -34)), out=5)
            self.fly("land", T * .9, lambda t: add(root(-.6 * S(t)), hold(-44), wide, self.beat(t, amp * .8, 16, .5), self.fan(V.get("fanland", 46), 16)))
            G0 = self.stand(-.2); f = keyed([(0, add(G0, body(10), self.neck(-4, -4), self.wing((-10, -10, -10), (60, 30, 30)))), (.35, add(G0, body(10), self.neck(-6, -6), self.wing((62, 20, 10), (0, 0, 0)))),
                                             (.62, add(root(1), hold(-26), self.legs(24, 40, 40, 70), self.wing((-34, -16, -20)), self.fan(20))), (1, add(root(0), hold(-14), tuck, self.wing((8 + amp, amp * .4, amp * .4), (0, 16, 30)), self.fan(12)))])
            self.fly("takeoff", .5, f, 20, False)

        def air_scales(self):
            for n, a in self.A.items():
                air = n in self.AIR or n in P.get("spreads", ()); T = f"{a['animation_length']:g}"
                for s in "lr":
                    for b, on in ((f"{s}_w1", air), (f"{s}_w2", air), (f"{s}_w3", air), (f"{s}_fold", not air)): v = [1.0 if on else TINY] * 3; a["bones"].setdefault(b, {})["scale"] = {"0": v, T: list(v)}
    return Bird(sp)


UPSIGN = -1                                                                     # a raised left wing is a negative turn in the game


def post(mk, P):
    mk.A.pop("stalk", None)
    if P.get("flipper"): P["more"](mk); return
    mk.flight()
    if "more" in P: P["more"](mk)
    mk.air_scales()


def dead(mk, P):
    m = mk.m; pose = {"head": -20, "jaw": 14, "neck_1": -20, "neck_2": -16, "tail_1": 6}
    for s, q in (("l_", 1), ("r_", -1)): pose.update({s + "thigh": 20 * q, s + "shin": 24, s + "foot": 24, s + "toe": 40})
    return {"animation_length": 1.0, "loop": True, "bones": {**{b: {"rotation": {"0": [v, 0, 0], "1": [v, 0, 0]}} for b, v in pose.items()}, **{f"{s}_{b}": {"scale": {"0": [v] * 3, "1": [v] * 3}} for s in "lr" for b, v in (() if P.get("flipper") else (("w1", TINY), ("w2", TINY), ("w3", TINY), ("fold", 1.0)))}}}


class Coat(Skin):
    """feathers. A bird overrides plumage() and wingcolor(); ramps are dark ... light"""
    P = None

    def __init__(self, m, hip, variant, male):
        super().__init__(m, hip, variant, male); self.TRUNK = sorted(self.P["st"].values()); b = self.P["pitch"]; self.b = math.radians(b)

    def fur(self, t, c, face, i, j, amp=1.0): return self.tone(t, c, face, i, j, i, j, len(c.key), amp)

    def scallop(self, t, c, face, i, j, amp=1.0, size=(4, 3), edge=1.1):
        """rows of small feathers: a light rim at the end of each, set off by half a feather from row to row"""
        w, h = size; k = sum(map(ord, c.key)); row = (j + k) // h; col = (i + (row % 2) * (w // 2) + k) // w; t += (rnd(col, row, k) - .5) * 1.5 * amp
        if (j + k) % h == h - 1 and (i + (row % 2) * (w // 2) + k) % w not in (0,): t += edge * amp
        return self.ramp[max(0, min(6, round(t)))]

    # q = place in the bone, model pixels: x out, y up, z forward
    def local(self, c, face, i, j, rw, rh, bone):
        (nx, ny, nz), q, w, nr = self.place(bone, c, face, i, j, rw, rh); return nx, ny, nz, q[0], -q[1], -q[2], w, nr

    def trailing(self, x, n, C): return C                                                 # how deep the open wing is at x pixels from the shoulder

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role; W = self.P["wing"]
        if bone in ("head", "jaw", "l_lid", "r_lid") or bone.startswith("h_"): return self.P["head"].texel(self, bone, c, face, i, j, rw, rh)
        nx, ny, nz, x, y, z, w, nr = self.local(c, face, i, j, rw, rh, bone)
        flat = face in ("top", "bottom"); under = face == "bottom"
        if r in ("wfly", "wcov", "wbone"):
            X = c.x0 + abs(x); d = W["lead"] - z                                           # from the shoulder outwards; from the front edge back
            if r == "wbone": return self.wingcolor("lead", X, d, under or y < -.4, c, face, i, j)
            if not flat: return None
            if r == "wcov": return None if under or d > c.C - (1.6 if (math.floor(X) + 1) % 3 == 0 else .4) else self.wingcolor("covert", X, d, False, c, face, i, j)
            e = self.trailing(X, c.n, c.C); q = math.floor(X) % 3
            if d > e - (1.0 if q == 2 else 0): return None                                    # notches between the secondaries
            return self.wingcolor("second", X, d, under, c, face, i, j)
        if r == "prim":
            if not flat: return None
            a = nx * c.w if c.k > 0 else (1 - nx) * c.w; b = (1 - nz) * c.d                       # along the feather; from its front edge back
            if a > c.L - 1 and (b < 1 or b > c.d - 1) or a > c.L * .5 and b > c.d - W.get("slot", 1): return None          # narrower outer half, round tip
            return self.wingcolor("prim", a, b, under, c, face, i, j)
        if r == "fwing": return self.foldcolor(c.n, x * c.k, y, z, c, face, i, j, rw, rh, nx, ny, nz)
        if r == "rect":
            if not flat and "thin" not in self.P["tail"]: return None                          # a tail of some depth shows from the side too
            a, b = (1 - nz) * c.d, nx * c.w
            if not flat: q = self.tailcolor(a, 1, False, c, i, j); return q and mul(q, .9)
            if a > c.L - 1 and (b < 1 or b > c.w - 1) and self.P["tail"].get("round", 1): return None
            return self.tailcolor(a, b, under, c, i, j)
        if r == "talon": return mul(self.CLAW, 1.25 if face == "top" else .9)
        if r == "toe": return mul(self.FOOT, (.72 if face == "bottom" else 1.0) * (1.08 if (i + j) % 2 else .92))
        return self.plumage(bone, c, face, i, j, w, nr, r)
