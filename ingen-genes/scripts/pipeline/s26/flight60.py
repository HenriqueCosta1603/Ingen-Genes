"""InGen Genes 2.0.60 - flight animations of the pterosaurs (takeoff, fly, glide, dive, land) and, for the Pteranodon,
the ground behaviour animations it never had (it was not a full InGen creature before).

Everything in the air is derived from the hand made "fly" loop: its average pose is the glide. Run after
ptero_far39.py / dimor_far50.py (they rewrite the whole animation file), then dead_pose58.py.

  py -3 scripts/pipeline/s26/flight60.py
"""
import copy
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import far_kit as K                  # noqa: E402
import blender_audit as BA           # noqa: E402
import ptero_far39 as PT             # noqa: E402
import dimor_far50 as DM             # noqa: E402

FOLD = {"pteranodon": PT.FOLD, "dimorphodon": DM.FOLD}


def path(s):
    return K.ASSETS / "animations" / "entity" / f"{s}.animation.json"


def vals(ch):
    return [v for _, v in sorted(((float(k), v) for k, v in ch.items()), key=lambda x: x[0])]


def mean(ch):
    v = vals(ch)[:-1] or vals(ch)            # the last key repeats the first
    return [sum(x[i] for x in v) / len(v) for i in range(3)]


def loop(length, bones, n=8):
    """bones: name -> channel -> function(t 0..1) -> xyz"""
    return {"loop": True, "animation_length": length, "bones": {b: {c: {f"{round(length * k / n, 3):g}": [round(float(x), 3) for x in f(k / n)]
            for k in range(n + 1)} for c, f in ch.items()} for b, ch in bones.items()}}


def flight(s, fly):
    """glide, dive, land and takeoff from the fly loop"""
    base = {b: {c: mean(v) for c, v in ch.items()} for b, ch in fly["bones"].items()}
    sn = lambda t, a, p=0.0: a * math.sin(2 * math.pi * (t + p))                          # noqa: E731

    def add(pose, b, xyz, c="rotation"):
        pose.setdefault(b, {}).setdefault(c, [0, 0, 0])
        pose[b][c] = [x + y for x, y in zip(pose[b][c], xyz)]

    def still(pose, length, wob):
        out = {}
        for b, ch in pose.items():
            out[b] = {c: (lambda t, v=v, w=wob.get(b) if c == "rotation" else None: [x + (w(t)[i] if w else 0) for i, x in enumerate(v)]) for c, v in ch.items()}
        return loop(length, out)

    glide = copy.deepcopy(base)
    for side, sx in (("l", -1), ("r", 1)):
        add(glide, f"wing_{side}_1", (0, 0, sx * 5))          # slight V, the tips hang a little
        add(glide, f"wing_{side}_5", (0, 0, sx * -4))
    wob = {"head": lambda t: (sn(t, 1.5), sn(t, 8), 0), "neck": lambda t: (sn(t, 1), 0, 0)}
    for side, sx in (("l", -1), ("r", 1)):
        wob[f"wing_{side}_1"] = lambda t, sx=sx: (0, 0, sx * sn(t, 1.5))
        wob[f"wing_{side}_4"] = lambda t, sx=sx: (0, 0, sx * sn(t, 2, -0.2))
    out = {"glide": still(glide, 4.0, wob)}

    dive = copy.deepcopy(glide)                               # wings swept back, neck straight, jaws ajar
    for side, sx in (("l", -1), ("r", 1)):
        add(dive, f"wing_{side}_1", (14, 0, sx * 6))
        add(dive, f"wing_{side}_2", (-26, 0, 0))
        add(dive, f"wing_{side}_4", (44, 0, 0))
    add(dive, "head", (6, 0, 0))
    add(dive, "jaw", (14, 0, 0))
    out["dive"] = still(dive, 1.0, {f"wing_{side}_4": (lambda t: (sn(t, 1.5), 0, 0)) for side in "lr"})

    # landing: body up, legs forward, quick deep beats
    L = 0.7 if s == "pteranodon" else 0.45
    land = {}
    f0 = fly["animation_length"]
    for b, ch in fly["bones"].items():
        land[b] = {c: {f"{round(float(k) / f0 * L, 3):g}": list(v) for k, v in keys.items()} for c, keys in ch.items()}
    for b, d in (("body", (-38, 0, 0)), ("neck", (16, 0, 0)), ("head", (20, 0, 0)), ("l_leg", (-52, 0, 0)), ("r_leg", (-52, 0, 0)),
                 ("l_leg_shin", (14, 0, 0)), ("r_leg_shin", (14, 0, 0)), ("l_leg_foot", (-34, 0, 0)), ("r_leg_foot", (-34, 0, 0))):
        ch = land.setdefault(b, {}).setdefault("rotation", {"0": [0, 0, 0], f"{L:g}": [0, 0, 0]})
        for k in ch:
            ch[k] = [round(x + y, 3) for x, y in zip(ch[k], d)]
    for side in "lr":                                         # bigger strokes around the average
        ch, m = land[f"wing_{side}_1"]["rotation"], base[f"wing_{side}_1"]["rotation"]
        for k in ch:
            ch[k] = [round(a + (v - a) * (1.6 if i == 2 else 1), 3) for i, (v, a) in enumerate(zip(ch[k], m))]
    out["land"] = {"loop": True, "animation_length": L, "bones": land}

    # take-off: crouch on four limbs, push, wings open on the way up (8 ticks on the ground, 10 in the air)
    T = 0.75
    first = {b: {c: vals(v)[0] for c, v in ch.items()} for b, ch in fly["bones"].items()}
    tk = {}
    for b, ch in first.items():
        tk[b] = {}
        for c, v in ch.items():
            if c == "scale":
                r = [1, 1, FOLD[s].get(b[:-2], 1.0)]
                tk[b][c] = {"0": r, "0.42": r, f"{T:g}": v}
            else:
                tk[b][c] = {"0": [0, 0, 0], "0.4": [0, 0, 0], f"{T:g}": v}
    low = 4.0 if s == "pteranodon" else 3.0
    crouch = {"body": (6, 0, 0), "l_leg": (-24, 0, 0), "r_leg": (-24, 0, 0), "l_leg_shin": (40, 0, 0), "r_leg_shin": (40, 0, 0),
              "l_leg_foot": (-22, 0, 0), "r_leg_foot": (-22, 0, 0), "neck": (-8, 0, 0), "head": (6, 0, 0)}
    push = {"body": (-12, 0, 0), "neck": (6, 0, 0), "l_leg": (22, 0, 0), "r_leg": (22, 0, 0), "l_leg_shin": (-24, 0, 0), "r_leg_shin": (-24, 0, 0)}
    for side in "lr":
        crouch.update({f"wing_{side}_1": (16, 0, 0), f"wing_{side}_2": (-34, 0, 0), f"wing_{side}_3": (18, 0, 0)})
        push.update({f"wing_{side}_1": (-10, 0, 0), f"wing_{side}_2": (22, 0, 0), f"wing_{side}_3": (-10, 0, 0)})
    for b in set(crouch) | set(push):
        r = tk.setdefault(b, {}).setdefault("rotation", {"0": [0, 0, 0], f"{T:g}": [0, 0, 0]})
        r["0.2"], r["0.4"] = list(crouch.get(b, (0, 0, 0))), list(push.get(b, (0, 0, 0)))
    r = tk.setdefault("root", {}).setdefault("position", {"0": [0, 0, 0], f"{T:g}": [0, 0, 0]})
    r["0.2"], r["0.4"] = [0, -low, 0], [0, 1, 0]
    for ch in tk.values():
        for c in ch:
            ch[c] = dict(sorted(ch[c].items(), key=lambda x: float(x[0])))
    out["takeoff"] = {"animation_length": T, "bones": tk}
    return out


def ground(m):
    """Ground behaviour of the Pteranodon, taken from the Dimorphodon: the longer beak must still stop at the floor."""
    d = DM.animations()
    keep = {b for b in m.order}
    out = {}
    for name in ("sniff", "eat", "drink", "rub", "display", "alert", "play", "call", "headbutt"):
        an = copy.deepcopy(d[name])
        an["bones"] = {b: ch for b, ch in an["bones"].items() if b in keep}
        for k, v in PT.FOLD.items():
            for side in "lr":
                b = an["bones"].get(f"{k}_{side}", {})
                if "scale" in b:
                    b["scale"] = {t: [1.0, 1.0, v] for t in b["scale"]}
        neck = an["bones"].get("neck", {}).get("rotation")
        if neck:
            for t, v in neck.items():
                at = float(t) * 0.9999
                for step in range(60):                        # lift the neck until the beak clears the floor
                    rot, _ = BA.pose_from_anim(an, at)
                    lo = min(-p[1] for n in ("head", "jaw") for c in m.parts[n].cubes for p in m.cube_corners(n, c, rot).values())
                    if lo >= 0.3 or v[0] <= 0:
                        break
                    v[0] = round(v[0] - 1.5, 2)
        out[name] = an
    base = PT.animations()
    rest = copy.deepcopy(base["sleep"])
    rest["bones"]["neck"]["rotation"] = {"0": [2, 0, 0], "2": [5, 0, 0], "4": [2, 0, 0]}
    rest["bones"]["head"]["rotation"] = {"0": [-6, 0, 0], "1": [-6, 14, 0], "3": [-6, -14, 0], "4": [-6, 0, 0]}
    stalk = PT.step(2.0, 9, 16)
    for an in (rest, stalk):
        length, keys = an["animation_length"], {}
        for k in range(17):
            rot, _ = BA.pose_from_anim(an, length * k / 16)
            lo = min(-p[1] for n in m.order for c in m.parts[n].cubes for p in m.cube_corners(n, c, rot).values())
            keys[f"{round(length * k / 16, 4):g}"] = [0.0, round(-float(lo), 3), 0.0]
        an["bones"]["root"] = {"position": keys}
    out["rest"], out["stalk"] = rest, stalk
    return out


if __name__ == "__main__":
    pm, _ = K.fit_ground(PT.build, 22.6)
    for s in ("pteranodon", "dimorphodon"):
        d = json.loads(path(s).read_text(encoding="utf-8"))
        new = flight(s, d["animations"][f"animation.{s}.fly"])
        if s == "pteranodon":
            new.update(ground(pm))
        for k, v in new.items():
            d["animations"][f"animation.{s}.{k}"] = v
        path(s).write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
        print(s, sorted(k.split(".")[-1] for k in d["animations"]))
