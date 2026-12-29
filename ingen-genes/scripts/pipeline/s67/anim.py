"""py -3 anim.py <module>   two-legged predators: solves every animation again for the new skeleton (generator of 2.0.61-2.0.66), same
ground speeds and bite timing as 2.0.66, writes geo + animations to ./assets"""
import importlib, json, re, sys
from kit67 import *
import far_kit as K, models61 as MM
mod = sys.argv[1]; M = importlib.import_module(mod); SP, SC = M.SP, getattr(M, "SCALE", 1.0); SHUT = list(getattr(M, "SHUT", (0, -3.4, 0)))
K.ASSETS = HERE / "assets"; m0, hip = M.fit(); K.fit_ground = lambda b, h: M.fit(); MM.GEN[SP] = mod
(K.ASSETS / f"geo/entity/{SP}.geo.json").write_text(json.dumps(G.geo_json(m0), indent=1) + "\n", encoding="utf-8")
M.build.__defaults__ = (hip,)
Q4 = getattr(M, "QUAD", 0)
if Q4: import gen_herbivores62 as A
else: import gen_theropods61 as A
NEW = not (HERE / f"antes/assets/geo/entity/{SP}.geo.json").exists()                          # species the mod has never had: nothing to match
OLD = "" if NEW else (HERE / "antes/java/DinoRenderDefs.java").read_text(encoding="utf-8"); num = lambda k: float(re.search(rf'{k}\.put\("{SP}", ([\d.]+)F\)', OLD)[1])
if hasattr(M, "CYCLE"): A.C[SP] = M.CYCLE
oh = 0 if NEW else next(b for b in json.load(open(HERE / f"antes/assets/geo/entity/{SP}.geo.json"))["minecraft:geometry"][0]["bones"] if b["name"] == ("bl_upper" if Q4 else "l_thigh"))["pivot"][1]
k = 1.0 if NEW else num("SCALE") * num("STRETCH") * oh / (SC * (m0.parts["bl_upper"].pivot[1] if Q4 else hip))
A.DEFS = re.sub(rf'STRETCH\.put\("{SP}", [\d.]+F\)', f'STRETCH.put("{SP}", 1.0F)', re.sub(rf'SCALE\.put\("{SP}", [\d.]+F\)', f'SCALE.put("{SP}", {SC}F)', OLD)) if not NEW else f'SCALE.put("{SP}", {SC}F); STRETCH.put("{SP}", 1.0F);'


def dead(m):
    pose = {"head": -14, "jaw": 20, "neck_1": -14, "neck_2": -14, "tail_1": 4, "tail_2": 8, "tail_3": 10, "tail_4": 10}
    for s, q in (("l_", 1), ("r_", -1)): pose.update({s + "thigh": 14 * q, s + "shin": 16, s + "foot": 22, s + "toe": 24, s + "arm": 10 * q, s + "hand": 12})
    if Q4:
        nk = [b for b in m.order if b.startswith("neck")]; pose.update({b: getattr(M, "DEADNECK", -48) / len(nk) for b in nk})
        for l, q in (("fl_", 1), ("fr_", -1), ("bl_", -1), ("br_", 1)): pose.update({l + "upper": 14 * q, l + "lower": 14, l + "foot": 18})
    return {"animation_length": 1.0, "loop": True, "bones": {b: {"rotation": {"0": [v, 0, 0], "1": [v, 0, 0]}} for b, v in pose.items() if b in m.parts}}


LX = {b["name"][0]: b["pivot"][0] for b in G.geo_json(m0)["minecraft:geometry"][0]["bones"] if b["name"].endswith("_lid")}


def lids(mk):
    for n, a in mk.A.items():
        T = a["animation_length"]; k = {"0": [0, 0, 0]}
        if n in ("sleep", "dead"): k = {"0": SHUT, f"{T:g}": SHUT}
        elif n in ("idle", "rest", "alert"):
            for t in ((.11, .37, .40, .71, .93) if T * .03 > .23 else (.11, .37, .71, .93)): k.update({f"{T * t - .10:.3f}": [0, 0, 0], f"{T * t:.3f}": SHUT, f"{T * t + .12:.3f}": [0, 0, 0]})
            k = dict(sorted(k.items(), key=lambda e: float(e[0])))
        elif n in getattr(M, "LIDS", {}): k = {**({"0": [0, 0, 0]} if M.LIDS[n][0][0] else {}), **{f"{T * t:.3f}" if t else "0": SHUT if shut else [0, 0, 0] for t, shut in M.LIDS[n]}}        # shut on purpose, e.g. while it strikes
        X = getattr(M, "SHUTX", 0)
        for s in "lr":
            sg = 1 if LX[s] > 0 else -1; hit = lambda v: 1 if n in ("sleep", "dead") or v is SHUT else 0
            a["bones"][s + "_lid"] = {"position": {t: [sg * X, v[1], v[2]] if X and hit(v) else v for t, v in k.items()}}


def lift(mk):
    for n, a in mk.A.items():
        if n in ("rest", "sleep", "dead") or n in getattr(M, "DIPS", ()): continue                             # DIPS: the snout goes into the water
        for t, v in a["bones"]["root"]["position"].items():
            rot, pos = BA.pose_from_anim(a, float(t)); lo = min(float(-p[1]) for b in mk.m.order if "sickle" not in b for c in mk.m.parts[b].cubes for p in BA.corners(mk.m, b, c, rot, pos).values())      # the sickle claw goes into the prey
            if lo < -.05: v[1] = round(v[1] - lo, 2)


if __name__ == "__main__":
    mk = M.maker(SP) if hasattr(M, "maker") else (__import__("gen_light63").Light if getattr(M, "LIGHT", 0) else A.Maker)(SP); mk.sp = getattr(M, "LIKE", SP)
    for g in [g for g in ("walk", "run", "stalk") if g in mk.c]: c = list(mk.c[g]); [c.__setitem__(*e) for e in getattr(M, "GAIT", {}).get(g, {}).items()]; c[1] *= k; mk.c[g] = tuple(c)
    lows = mk.make(); lift(mk)
    if hasattr(M, "post") and mod != "trex": M.post(mk)
    mk.A["dead"] = M.dead(mk) if hasattr(M, "dead") else dead(mk.m)
    if "l_lid" in mk.m.parts: lids(mk)
    (K.ASSETS / f"animations/entity/{SP}.animation.json").write_text(json.dumps({"format_version": "1.8.0", "animations": {f"animation.{SP}.{n}": a for n, a in mk.A.items()}}, indent=1) + "\n", encoding="utf-8")
    print("m/s", {a: round(v, 2) for a, v in mk.speed.items()}, "k", round(k, 3), "hit ticks", round(mk.hit * 20, 1), "\nbelow floor before lifting", lows)
