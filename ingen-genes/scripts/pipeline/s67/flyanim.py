"""py -3 flyanim.py <module>   pterosaurs: four-limbed gait solved so that hands and feet do not slide, ground behaviour with planted limbs, flight.
Same animation names and lengths as 2.0.66. Writes geo + animations to ./assets"""
import copy, importlib, json, sys
from kit67 import *
import ptero_far39 as PT, flight60 as FL
M = importlib.import_module(sys.argv[1]); SP = M.SP; m, hip = M.fit(); AS_ = HERE / "assets"; U = 16 / M.SCALE
FOLD, LEN = M.FOLD, {k.split(".")[-1]: v["animation_length"] for k, v in json.load(open(HERE / f"antes/assets/animations/entity/{SP}.animation.json"))["animations"].items()}
sn = lambda t, a=1., p=0.: a * math.sin(2 * math.pi * (t + p))
B0 = m.parts["body"].rot[0]


def at(bone, rot, pos): t = BA.world(m, bone, rot, pos)[1]; return np.array([-t[2], -t[1]])          # forward, up


R0 = {}
for s in "lr":
    for a, b in ((f"wing_{s}_3", f"wing_{s}_4"), (f"{s}_leg_foot", None)): R0[a] = at(a, {}, {}); R0[a + "+"] = at(b, {}, {}) - R0[a] if b else None


def turn(v, a): a = math.radians(a); return np.array([v[0] * math.cos(a) + v[1] * math.sin(a), v[1] * math.cos(a) - v[0] * math.sin(a)])       # + = front goes down


def limb(rot, pos, b1, b2, b3, target, pitch):
    """two joints reach the target, the third keeps the wanted angle to the ground"""
    x = np.array([rot.get(b1, [0])[0], rot.get(b2, [0])[0]], float)
    def f(x): return at(b3, {**rot, b1: [x[0], 0, 0], b2: [x[1], 0, 0]}, pos) - target
    for _ in range(40):
        e = f(x)
        if np.abs(e).max() < .01: break
        J = np.column_stack([(f(x + d) - e) / .5 for d in (np.array([.5, 0]), np.array([0, .5]))])
        x -= np.clip(np.linalg.solve(J.T @ J + 1e-4 * np.eye(2), J.T @ e), -12, 12)
    BAD.append(np.abs(f(x)).max()); body = rot.get("body", [0])[0]
    rot[b1], rot[b2], rot[b3] = [x[0], 0, 0], [x[1], 0, 0], [pitch - body - x[0] - x[1], 0, 0]


BAD = []
RA = lambda b: m.parts[b].rot[0]
FLY, SLEEP, REST, DRINK, SPEED = (getattr(M, k, v) for k, v in (("FLY", (16, -10, -32)), ("SLEEP", (40, -20, -14)), ("REST", (0, 0, -30)), ("DRINK", (30, -62)), ("SPEED", (.43, 1.15, .21))))
TAILS = [b for b in ("tail", "tail_2", "tail_3") if b in m.parts]


def tail(rot, yaw, pitch=0):
    """the wave runs down a long tail; a stub only turns"""
    for i, b in enumerate(TAILS): rot[b] = [pitch * (1, .5, .4)[i], yaw * (1, .7, .6)[i], 0]


def plant(rot, pos, hand={}, foot={}):
    """if an arm or a leg is too short for the pose, the body comes down a little"""
    keep = {b: list(v) if b != "@scale" else v for b, v in rot.items()}
    for _ in range(30):
        n = len(BAD); plant0(rot, pos, hand, foot); e = max(BAD[n:])
        if e < .15: break
        del BAD[n:]; rot.clear(); rot.update({b: list(v) if b != "@scale" else v for b, v in keep.items()}); pos["root"] = [0, pos.get("root", [0, 0, 0])[1] - .3, 0]


def plant0(rot, pos, hand, foot):
    """hand / foot: side -> (forward, up, pitch) away from the standing place"""
    for s in "lr":
        z, y, p = hand.get(s, (0, 0, 0)); a = f"wing_{s}_3"; K = R0[a] + R0[a + "+"] + (z, y - HANDY); limb(rot, pos, f"wing_{s}_1", f"wing_{s}_2", a, K - turn(R0[a + "+"], p), p)
        rot[f"wing_{s}_4"] = [rot.get(f"wing_{s}_4", [0])[0] - .6 * p, 0, 0]
        z, y, p = foot.get(s, (0, 0, 0)); limb(rot, pos, f"{s}_leg", f"{s}_leg_shin", f"{s}_leg_foot", R0[f"{s}_leg_foot"] + (z, y), p)


def bake(T, pose, n=16, loop=True, scale=FOLD):
    """pose(t) -> rot, pos ; linear keys"""
    out = {}
    for i in range(n + 1):
        rot, pos = pose(i / n); k = f"{round(T * i / n, 4):g}"
        for ch, P_ in (("rotation", rot), ("position", pos)):
            for b, v in P_.items(): out.setdefault(b, {}).setdefault(ch, {})[k] = [round(float(e), 3) for e in v]
    if scale:
        for q, v in scale.items():
            for s in "lr": out.setdefault(f"{q}_{s}", {})["scale"] = {"0": [1.0, 1.0, v], f"{T:g}": [1.0, 1.0, v]}
    return {**({"loop": True} if loop else {}), "animation_length": T, "bones": out}


def gait(T, v, duty, lift, phase, bob, nod):
    A = v * U * T * duty

    def foot(p, L):
        p %= 1
        if p < duty: return A / 2 - A * p / duty, 0, 0
        u = (p - duty) / (1 - duty); e = u * u * (3 - 2 * u); return -A / 2 + A * e, L * math.sin(math.pi * u), 0

    def pose(t):
        rot = {"body": [sn(2 * t, .6), 0, 0], "neck": [2 + sn(2 * t, nod, .1), 0, 0], "neck_2": [sn(2 * t, nod * .5, .05), 0, 0], "head": [-2 + sn(2 * t, -nod * 1.4, .1), sn(t, 2), 0]}; tail(rot, sn(t, 8 / len(TAILS) ** .5), sn(2 * t, 1.5))
        pos = {"root": [0, sn(2 * t, bob, .1) - bob, 0]}; H, F = {}, {}
        for s, o in (("l", 0), ("r", .5)):
            z, y, _ = foot(t + o + phase, lift); H[s] = (z, y, -z * 1.1 + y * 5); z, y, _ = foot(t + o, lift * .8); F[s] = (z, y, y * 7)
        plant(rot, pos, H, F); return rot, pos
    return bake(T, pose, 20)


def low(rot, pos, bones): return min(float(-p[1]) for b in bones for c in m.parts[b].cubes for p in BA.corners(m, b, c, rot, pos).values())


HANDY = low({}, {}, [b for b in m.parts if "wing_l" in b or b.startswith("mem") and b.endswith("_l")]) - .03                                     # the hands stand on the floor, not above it


def ground(T, keys, n=16, reach=False, loop=True):
    """keys: time share -> dict(body, y, neck, neck_2, head(3), jaw, tail) ; smooth between them, hands and feet stay on their place"""
    ks = sorted(keys); D0 = dict(body=0, y=0, neck=0, neck_2=0, hx=0, hy=0, hz=0, jaw=0, ny=0, ty=0, f=0, gap=9)

    def val(t, k):
        for a, b in zip(ks, ks[1:]):
            if a <= t <= b: u = (t - a) / (b - a); u = u * u * (3 - 2 * u); return keys[a].get(k, D0[k]) * (1 - u) + keys[b].get(k, D0[k]) * u

    def pose(t):
        q = {k: val(t, k) for k in D0}; rot = {"body": [q["body"], 0, 0], "neck": [q["neck"], q["ny"], 0], "neck_2": [q["neck_2"], 0, 0], "head": [q["hx"], q["hy"], q["hz"]], "jaw": [q["jaw"], 0, 0]}; tail(rot, q["ty"], -q["body"] * .8 if len(TAILS) > 1 else 0)
        pos = {"root": [0, q["y"], 0]}
        if reach:                                                             # the beak comes to the wanted height above the floor
            lo, hi = -30, 110
            for _ in range(22):
                a = (lo + hi) / 2; rot["neck"][0] = a
                if low(rot, pos, ("head", "jaw")) > q["gap"]: lo = a
                else: hi = a
        plant(rot, pos); return rot, pos
    return bake(T, pose, n, loop)


def lying(T, neck, neck2, head, sway, breathe, gap=None):
    """belly on the grass, arms folded beside the body, hind legs tucked"""
    def pose(t):
        rot = {"body": [-B0 - 4 + sn(t, breathe), 0, 0], "neck": [neck + sn(t, breathe), 0, 0], "neck_2": [neck2, 0, 0], "head": [head, sn(t, sway), 0]}; tail(rot, sn(t, sway * .3), getattr(M, "LIETAIL", -6))
        for s in "lr":
            for b, a in ((f"wing_{s}_1", 88), (f"wing_{s}_2", -173), (f"wing_{s}_3", -2), (f"wing_{s}_4", 182), (f"wing_{s}_5", -3), (f"{s}_leg", -66), (f"{s}_leg_shin", 152), (f"{s}_leg_foot", -82)): rot[b] = [a - m.parts[b].rot[0], 0, 0]
        pos = {"root": [0, 0, 0]}; pos["root"][1] = -low(rot, pos, ("body",)) + .05
        if gap is not None:
            lo, hi = 0, 80
            for _ in range(20):
                a = (lo + hi) / 2; rot["neck"][0] = a; rot["head"][0] = head - a
                if low(rot, pos, ("head", "jaw", "neck_2")) > gap: lo = a
                else: hi = a
        return rot, pos
    return bake(T, pose, 8)


def flap(T, amp, n=16):
    """wing beat: the stroke travels to the tip, the elbow closes a little on the way up"""
    def pose(t):
        rot = {"body": [-B0 + sn(t, 1.6, .2), 0, 0], "neck": [FLY[0] + sn(t, -1.6, .2), 0, 0], "neck_2": [FLY[1], 0, 0], "head": [FLY[2] + sn(t, 1, .2), 0, 0]}; tail(rot, 0, -8 + sn(t, 4, -.2))
        upst = max(0, math.cos(2 * math.pi * t))
        for s, k in (("l", -1), ("r", 1)):
            rot.update({f"wing_{s}_1": [-M.W1 - 4 + 5 * upst, 0, k * (94 + sn(t, amp))], f"wing_{s}_2": [-M.W2 - 5 - 14 * upst, 0, k * sn(t, 6, -.08)], f"wing_{s}_3": [-M.W3 + 5 + 7 * upst, 0, k * sn(t, 6, -.14)],
                        f"wing_{s}_4": [-M.W4 + 7 + 7 * upst, 0, k * sn(t, 12, -.22)], f"wing_{s}_5": [10, 0, k * sn(t, 10, -.3)], f"{s}_leg": [78 - RA(f"{s}_leg") + sn(t, 2), 0, k * 7], f"{s}_leg_shin": [8 - RA(f"{s}_leg_shin"), 0, 0], f"{s}_leg_foot": [40 - RA(f"{s}_leg_foot"), 0, 0]})
        return rot, {"root": [0, -9, 0], "body": [0, sn(t, -1.6), 0]}
    return bake(T, pose, n, scale={k: 1.0 for k in FOLD})


def overlay(T, keys):
    """played on top of whatever the body is doing: neck, head and jaw only"""
    return {"animation_length": T, "bones": {b: {"rotation": {f"{T * t:g}": [round(float(e), 2) for e in v] for t, v in ch.items()}} for b, ch in keys.items()}}


def lids(A):
    G0 = {b["name"]: b["pivot"][0] for b in G.geo_json(m)["minecraft:geometry"][0]["bones"]}
    for n, a in A.items():
        if n in ("attack", "play", "call", "headbutt"): continue
        T = a["animation_length"]; k = {0: 0, T: 0}
        if n in ("sleep", "dead"): k = {0: 1, T: 1}
        elif n in ("idle", "rest", "alert", "glide"):
            for t in (.13, .41, .45, .77): k.update({T * t - .1: 0, T * t: 1, T * t + .12: 0})
        for s in "lr": a["bones"][s + "_lid"] = {"position": {f"{t:.3g}": [round(M.SHUTX * v * (1 if G0[s + "_lid"] > 0 else -1), 3), 0, 0] for t, v in sorted(k.items())}}


if __name__ == "__main__":
    L = LEN; A = {}
    A["walk"] = gait(L["walk"], SPEED[0], .68, 3.2, .25, .35, 2.2); A["run"] = gait(L["run"], SPEED[1], .5, 5, .5, .7, 3); A["stalk"] = gait(L["stalk"], SPEED[2], .72, 2.6, .25, .2, 1.2)
    A["idle"] = ground(L["idle"], {0: dict(neck=0), .25: dict(body=-.9, neck=1.6, hy=10, jaw=2), .5: dict(neck=0, hy=4), .75: dict(body=-.9, neck=1.6, hy=-12, hz=4), 1: dict(neck=0)})
    A["alert"] = ground(L["alert"], {0: dict(body=-5, neck=-12, hx=8), .2: dict(body=-6, neck=-14, hx=10, hy=-38), .45: dict(body=-6, neck=-14, hx=10, hy=-34), .65: dict(body=-6, neck=-14, hx=10, hy=38), .9: dict(body=-6, neck=-14, hx=10, hy=34), 1: dict(body=-5, neck=-12, hx=8)})
    A["display"] = ground(L["display"], {0: dict(body=-6, neck=-10, hx=-4, hy=-20, jaw=8, ty=10), .25: dict(body=-9, neck=-18, hx=-12, hy=0, jaw=24), .5: dict(body=-6, neck=-10, hx=-4, hy=20, jaw=8, ty=-10), .75: dict(body=-9, neck=-18, hx=-12, hy=0, jaw=24), 1: dict(body=-6, neck=-10, hx=-4, hy=-20, jaw=8, ty=10)})
    dn = dict(body=9, y=-1.5, neck_2=8, hx=10)
    A["sniff"] = ground(L["sniff"], {0: dict(dn, gap=1.4), .25: dict(dn, gap=.6, hy=9), .5: dict(dn, gap=1.4), .75: dict(dn, gap=.6, hy=-9), 1: dict(dn, gap=1.4)}, reach=True)
    A["eat"] = ground(L["eat"], {i / 8: dict(dn, gap=.4 if i % 4 < 2 else 1.8, jaw=16 if i % 2 else 1, hy=6 * math.sin(i * math.pi / 4)) for i in range(9)}, reach=True)
    A["drink"] = ground(L["drink"], {0: dict(dn, gap=.3, jaw=6), .35: dict(dn, gap=.3, jaw=2), .52: dict(body=-4, y=0, neck_2=-6, hx=DRINK[1], gap=DRINK[0]), .68: dict(body=-4, y=0, neck_2=-6, hx=DRINK[1] - 4, gap=DRINK[0] + .5, jaw=5), .85: dict(dn, gap=.3, jaw=3), 1: dict(dn, gap=.3, jaw=6)}, reach=True)
    A["rub"] = ground(L["rub"], {0: dict(neck=8), .25: dict(body=2, neck=14, ny=32, hy=34, hz=20, ty=-10), .5: dict(neck=8), .75: dict(body=2, neck=14, ny=-32, hy=-34, hz=-20, ty=10), 1: dict(neck=8)})
    A["sleep"] = lying(L["sleep"], *SLEEP, 0, .8, .15); A["rest"] = lying(L["rest"], *REST, 16, .6)
    N = lambda **k: {b: {t: (v if isinstance(v, tuple) else (v, 0, 0)) for t, v in ch.items()} for b, ch in k.items()}
    A["attack"] = overlay(L["attack"], N(neck={0: 0, .26: -18, .5: 32, .64: 28, 1: 0}, neck_2={0: 0, .26: -10, .5: 10, 1: 0}, head={0: 0, .26: 14, .5: -30, .64: -26, 1: 0}, jaw={0: 0, .26: 24, .46: 22, .54: 1, 1: 0}))
    A["headbutt"] = overlay(L["headbutt"], N(neck={0: 0, .25: -14, .48: 30, 1: 0}, head={0: 0, .25: (-8, 10, 0), .48: (4, -16, 0), .65: (2, 10, 0), 1: 0}))
    A["call"] = overlay(L["call"], N(neck={0: 0, .2: -14, .75: -14, 1: 0}, head={0: 0, .2: -20, .45: (-24, 8, 0), .65: (-22, -8, 0), .75: -20, 1: 0}, jaw={0: 0, .25: 30, .35: 18, .5: 32, .7: 26, .85: 0, 1: 0}))
    old = FL.DM.animations()["play"]; A["play"] = {"animation_length": L["play"], "bones": {b: ch for b, ch in old["bones"].items() if b in m.parts or b == "root"}}; A["play"]["bones"]["jaw"] = {"rotation": {"0": [0, 0, 0], "0.3": [14, 0, 0], "0.5": [0, 0, 0], "0.7": [14, 0, 0], "0.9": [0, 0, 0], "1.2": [0, 0, 0]}}
    A["fly"] = flap(L["fly"], M.__dict__.get("FLAP", 23)); FL.FOLD[SP] = FOLD; A.update(FL.flight(SP, A["fly"]))
    for i, b in enumerate(TAILS if len(TAILS) > 1 else ()):                  # a long tail is held up, clear of the grass
        A["land"]["bones"][b] = {"rotation": {"0": [(30, 10, 6)[i], 0, 0], f"{L['land'] / 2:g}": [(35, 13, 8)[i], 0, 0], f"{L['land']:g}": [(30, 10, 6)[i], 0, 0]}}
    for s, k in (("l", -1), ("r", 1)):                                       # landing: the beats stay above the grass
        for v in A["land"]["bones"][f"wing_{s}_1"]["rotation"].values(): v[2] = round(v[2] + k * 20, 3)
    tk = A["takeoff"]                                                       # quadrupedal launch: the hands and feet stay on the floor until the push ends
    for t in ("0.2", "0.4"):
        rot, pos = BA.pose_from_anim(tk, float(t)); rot = {b: list(v) if b != "@scale" else v for b, v in rot.items()}; pos["root"] = [0, -4 if t == "0.2" else 3, 0]; h = (0, 0, 0) if t == "0.2" else (0, .4, 6); plant(rot, pos, {s: h for s in "lr"}, {s: h for s in "lr"})
        for b, v in rot.items():
            if b != "@scale": ch = tk["bones"].setdefault(b, {}).setdefault("rotation", {}); ch[t] = [round(float(e), 2) for e in v]; ch.setdefault("0", [0, 0, 0]); tk["bones"][b]["rotation"] = dict(sorted(ch.items(), key=lambda e: float(e[0])))
        tk["bones"]["root"]["position"][t] = pos["root"]
    tk["bones"]["root"]["position"] = {k: tk["bones"]["root"]["position"].get(k, [0, 8, 0]) for k in ("0", "0.2", "0.4", "0.55", f"{L['takeoff']:g}")}
    for s in "lr":                                                          # the wing finger and the skin open only once the hands have left the floor
        for b in (f"wing_{s}_4", f"wing_{s}_5"): c = tk["bones"][b]["rotation"]; c["0.52"] = list(c["0.4"]); tk["bones"][b]["rotation"] = dict(sorted(c.items(), key=lambda e: float(e[0])))
        for q in FOLD: c = tk["bones"][f"{q}_{s}"]["scale"]; tk["bones"][f"{q}_{s}"]["scale"] = {("0.52" if k == "0.42" else k): v for k, v in c.items()}
    assert max(BAD) < .3, max(BAD)
    d = {"neck": -20, "neck_2": -20, "head": -10, "jaw": 20, "tail": 4, "tail_2": 8, "tail_3": 10, "l_leg": 14, "r_leg": -14, "l_leg_shin": 14, "r_leg_shin": 30, "wing_l_1": 10, "wing_r_1": -8, "wing_l_2": 14, "wing_r_2": -6, "wing_l_4": -16, "wing_r_4": 8}
    A["dead"] = bake(1.0, lambda t: ({b: [v, 0, 0] for b, v in d.items() if b in m.parts}, {}), 1)
    assert set(A) == set(LEN), set(A) ^ set(LEN)
    lids(A)
    for p in ("geo", "animations"): (AS_ / p / "entity").mkdir(parents=True, exist_ok=True)
    (AS_ / f"geo/entity/{SP}.geo.json").write_text(json.dumps(G.geo_json(m), indent=1) + "\n", encoding="utf-8")
    (AS_ / f"animations/entity/{SP}.animation.json").write_text(json.dumps({"format_version": "1.8.0", "animations": {f"animation.{SP}.{n}": a for n, a in A.items()}}, indent=1) + "\n", encoding="utf-8")
    print("reach error", round(max(BAD), 3), "hand level", {s: round(low({}, {}, (f"wing_{s}_3",)), 2) for s in "lr"})
