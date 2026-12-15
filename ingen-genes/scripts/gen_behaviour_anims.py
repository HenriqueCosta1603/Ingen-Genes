"""2.0.23: adds behaviour animations to every dinosaur .animation.json, built from each skeleton.
Positive X rotation on neck/head = head down (same convention as the pipeline's sleep/attack)."""
import json, re, sys, copy, os

SPECIES = ["velociraptor","deinonychus","compsognathus","microraptor","dilophosaurus","tyrannosaurus","allosaurus",
           "carnotaurus","spinosaurus","baryonyx","dimorphodon","gallimimus","oviraptor","triceratops","stegosaurus",
           "ankylosaurus","brachiosaurus","diplodocus","parasaurolophus","pachycephalosaurus","iguanodon"]
HEAD_DOWN = {"triceratops","stegosaurus","ankylosaurus","brachiosaurus","diplodocus","parasaurolophus",
             "pachycephalosaurus","iguanodon"}  # herbivores: horns/dome/beak first

def r(v): return [round(float(x), 3) for x in v]

def kf(points):
    """points: list of (time, [x,y,z]) -> GeckoLib keyframe dict"""
    return {("%g" % t): r(v) for t, v in points}

def t0(anim, bone, chan):
    b = anim["bones"].get(bone, {}).get(chan)
    if not b: return None
    if isinstance(b, list): return b
    k = sorted(b.keys(), key=float)[0]
    v = b[k]
    return v if isinstance(v, list) else v.get("post", v.get("pre"))

def build(species, path):
    data = json.load(open(path))
    A = data["animations"]
    pre = "animation.%s." % species
    sleep, walk = A[pre + "sleep"], A[pre + "walk"]
    bones = set()
    for a in A.values(): bones |= set(a["bones"].keys())
    geo = json.load(open(path.replace("animations", "geo").replace(".animation.json", ".geo.json")))
    bones |= {b["name"] for b in geo["minecraft:geometry"][0]["bones"]}
    necks = sorted([b for b in bones if re.fullmatch(r"neck(_\d+)?", b)])
    tails = sorted([b for b in bones if re.fullmatch(r"tail(_\d+)?", b)])
    has = lambda b: b in bones
    biped = has("l_thigh")
    sleep_drop = abs((t0(sleep, "root", "position") or [0, -8, 0])[1]) or 8.0
    down = species in HEAD_DOWN

    def neck(points_total):
        """points_total: list of (t, total_x_degrees[, y]) spread over the neck bones"""
        out = {}
        n = max(1, len(necks))
        for b in necks:
            out[b] = {"rotation": kf([(t, [x / n, (y[0] / n if y else 0), 0]) for t, x, *y in points_total])}
        return out

    def tail(points):  # (t, x, y) per segment, growing along the tail
        out = {}
        for i, b in enumerate(tails):
            f = (i + 1) / len(tails)
            out[b] = {"rotation": kf([(t, [x * f, y * f, 0]) for t, x, y in points])}
        return out

    def merge(*parts):
        out = {}
        for p in parts:
            for b, v in p.items():
                if b in bones: out.setdefault(b, {}).update(v)
        return out

    new = {}
    # rest: lying awake (sleep body/legs), head up and slowly looking around, tail swish
    rest_bones = {}
    for b, v in sleep["bones"].items():
        if b in necks or b in tails or b in ("head", "jaw"): continue
        sl = float(sleep.get("animation_length", 4.0)) or 4.0
        rest_bones[b] = {c: ({("%g" % round(float(k) * 6.0 / sl, 3)): kv for k, kv in ch.items()} if isinstance(ch, dict) else ch)
                         for c, ch in v.items()}
    sleep_neck = sum((t0(sleep, b, "rotation") or [0, 0, 0])[0] for b in necks)
    rest_neck = sleep_neck * 0.2
    rest_bones.update(merge(
        neck([(0, rest_neck), (6, rest_neck)]),
        {"head": {"rotation": kf([(0, [0, 0, 0]), (1.2, [0, 25, 0]), (2.4, [0, 25, 0]), (3.4, [0, -25, 0]),
                                   (4.8, [0, -25, 0]), (6, [0, 0, 0])])}},
        tail([(0, -3, 6), (3, -3, -6), (6, -3, 6)])))
    new["rest"] = {"loop": True, "animation_length": 6.0, "bones": rest_bones}

    # sniff: head low, quick little bobs and side checks
    new["sniff"] = {"loop": True, "animation_length": 2.0, "bones": merge(
        neck([(0, 30), (1, 34), (2, 30)]),
        {"head": {"rotation": kf([(0, [10, 0, 0]), (0.25, [16, 6, 0]), (0.5, [10, 0, 0]), (0.75, [16, -6, 0]),
                                   (1, [10, 0, 0]), (1.25, [14, 8, 0]), (1.5, [10, 0, 0]), (1.75, [14, -4, 0]), (2, [10, 0, 0])])},
         "jaw": {"rotation": kf([(0, [0, 0, 0]), (0.5, [3, 0, 0]), (1, [0, 0, 0]), (1.5, [3, 0, 0]), (2, [0, 0, 0])])},
         "body": {"rotation": kf([(0, [4, 0, 0]), (2, [4, 0, 0])])}},
        tail([(0, -3, 0), (1, -3, 4), (2, -3, 0)]))}

    # eat: head to the ground, chewing
    chew = [(i * 0.25, [14 if i % 2 else 0, 0, 0]) for i in range(9)]
    new["eat"] = {"loop": True, "animation_length": 2.0, "bones": merge(
        neck([(0, 55), (1, 58), (2, 55)]),
        {"head": {"rotation": kf([(0, [15, 0, 0]), (0.5, [18, 4, 0]), (1.5, [18, -4, 0]), (2, [15, 0, 0])])},
         "jaw": {"rotation": kf(chew)},
         "body": {"rotation": kf([(0, [6, 0, 0]), (2, [6, 0, 0])])}},
        tail([(0, -4, 3), (1, -4, -3), (2, -4, 3)]))}

    # drink: head down to the water, then up to swallow (like birds)
    new["drink"] = {"loop": True, "animation_length": 2.4, "bones": merge(
        neck([(0, 60), (0.9, 62), (1.2, 25), (1.6, 25), (2.0, 60), (2.4, 60)]),
        {"head": {"rotation": kf([(0, [20, 0, 0]), (0.9, [20, 0, 0]), (1.2, [-15, 0, 0]), (1.6, [-15, 0, 0]),
                                   (2.0, [20, 0, 0]), (2.4, [20, 0, 0])])},
         "jaw": {"rotation": kf([(0, [4, 0, 0]), (0.4, [0, 0, 0]), (0.8, [4, 0, 0]), (1.2, [0, 0, 0]), (2.4, [4, 0, 0])])},
         "body": {"rotation": kf([(0, [7, 0, 0]), (2.4, [7, 0, 0])])}},
        tail([(0, -4, 0), (2.4, -4, 0)]))}

    # rub: leans and rolls the flank against something, eyes half shut
    sway = 0.12 * sleep_drop
    new["rub"] = {"loop": True, "animation_length": 2.4, "bones": merge(
        {"body": {"rotation": kf([(0, [0, 0, 0]), (0.6, [0, 4, 12]), (1.2, [0, 0, 2]), (1.8, [0, -4, 12]), (2.4, [0, 0, 0])])},
         "root": {"position": kf([(0, [0, 0, 0]), (0.6, [sway, -sway * 0.5, 0]), (1.2, [0, 0, 0]), (1.8, [sway, -sway * 0.5, 0]), (2.4, [0, 0, 0])])},
         "head": {"rotation": kf([(0, [-5, 0, 0]), (1.2, [-10, 0, 10]), (2.4, [-5, 0, 0])])}},
        neck([(0, -6), (2.4, -6)]),
        tail([(0, -2, 10), (1.2, -2, -10), (2.4, -2, 10)]))}

    # stalk: the walk, slower, crouched, head low and level, tail straight
    stalk = copy.deepcopy(walk)
    scale = 1.4
    def rescale(chan):
        return {("%g" % round(float(k) * scale, 3)): v for k, v in chan.items()} if isinstance(chan, dict) else chan
    for b, v in stalk["bones"].items():
        for c in list(v.keys()): v[c] = rescale(v[c])
    stalk["animation_length"] = round(walk.get("animation_length", 1.2) * scale, 3)
    L = stalk["animation_length"]
    crouch = (0.18 if biped else 0.1) * sleep_drop
    rootb = stalk["bones"].setdefault("root", {})
    pos = rootb.get("position") or {"0": [0, 0, 0], "%g" % L: [0, 0, 0]}
    rootb["position"] = {k: r([v[0], v[1] - crouch, v[2]]) for k, v in pos.items()}
    def add_rot(b, dx):
        if b not in bones: return
        ch = stalk["bones"].setdefault(b, {})
        rot = ch.get("rotation") or {"0": [0, 0, 0], "%g" % L: [0, 0, 0]}
        ch["rotation"] = {k: r([v[0] + dx, v[1], v[2]]) for k, v in rot.items()}
    if biped:
        for side in "lr":
            add_rot(side + "_thigh", 14); add_rot(side + "_shin", -20); add_rot(side + "_foot", 6)
    for b in necks: add_rot(b, 14.0 / max(1, len(necks)))
    add_rot("head", -10)
    for b in tails: add_rot(b, -1.5)
    stalk["loop"] = True
    new["stalk"] = stalk

    # display: threat posture. Predators: head up, jaws open, rear up. Herbivores: horns/dome down, side sway
    if down:
        new["display"] = {"loop": True, "animation_length": 2.0, "bones": merge(
            neck([(0, 22), (1, 26), (2, 22)]),
            {"head": {"rotation": kf([(0, [18, 0, 0]), (0.5, [18, 10, 0]), (1.5, [18, -10, 0]), (2, [18, 0, 0])])},
             "body": {"rotation": kf([(0, [3, 6, 0]), (1, [3, -6, 0]), (2, [3, 6, 0])])}},
            tail([(0, -10, 20), (1, -10, -20), (2, -10, 20)]))}
    else:
        new["display"] = {"loop": True, "animation_length": 2.0, "bones": merge(
            neck([(0, -18), (1, -22), (2, -18)]),
            {"head": {"rotation": kf([(0, [-10, 0, 0]), (1, [-14, 0, 0]), (2, [-10, 0, 0])])},
             "jaw": {"rotation": kf([(0, [18, 0, 0]), (0.5, [28, 0, 0]), (1, [18, 0, 0]), (1.5, [28, 0, 0]), (2, [18, 0, 0])])},
             "body": {"rotation": kf([(0, [-5, 0, 0]), (2, [-5, 0, 0])])},
             "l_arm": {"rotation": kf([(0, [-25, 0, -15]), (2, [-25, 0, -15])])},
             "r_arm": {"rotation": kf([(0, [-25, 0, 15]), (2, [-25, 0, 15])])}},
            tail([(0, -8, 4), (1, -8, -4), (2, -8, 4)]))}

    # alert: sentinel, head high, scanning
    new["alert"] = {"loop": True, "animation_length": 4.0, "bones": merge(
        neck([(0, -14), (4, -14)]),
        {"head": {"rotation": kf([(0, [-6, 0, 0]), (0.8, [-6, -35, 0]), (1.8, [-6, -35, 0]), (2.6, [-6, 35, 0]),
                                   (3.6, [-6, 35, 0]), (4, [-6, 0, 0])])},
         "body": {"rotation": kf([(0, [-2, 0, 0]), (4, [-2, 0, 0])])}},
        tail([(0, -5, 0), (4, -5, 0)]))}

    # play: a happy hop with head and tail flicks (one shot)
    hop = 0.25 * sleep_drop
    new["play"] = {"animation_length": 1.2, "bones": merge(
        {"root": {"position": kf([(0, [0, 0, 0]), (0.15, [0, -hop * 0.3, 0]), (0.35, [0, hop, 0]), (0.55, [0, 0, 0]),
                                   (0.7, [0, hop * 0.6, 0]), (0.85, [0, 0, 0]), (1.2, [0, 0, 0])])},
         "body": {"rotation": kf([(0, [0, 0, 0]), (0.35, [-8, 0, 0]), (0.55, [6, 0, 0]), (0.85, [0, 0, 0]), (1.2, [0, 0, 0])])},
         "head": {"rotation": kf([(0, [0, 0, 0]), (0.3, [0, 22, 0]), (0.6, [0, -22, 0]), (0.9, [0, 10, 0]), (1.2, [0, 0, 0])])},
         "jaw": {"rotation": kf([(0, [0, 0, 0]), (0.35, [12, 0, 0]), (0.7, [0, 0, 0]), (1.2, [0, 0, 0])])},
         "l_arm": {"rotation": kf([(0, [0, 0, 0]), (0.35, [-30, 0, 0]), (0.7, [10, 0, 0]), (1.2, [0, 0, 0])])},
         "r_arm": {"rotation": kf([(0, [0, 0, 0]), (0.35, [-30, 0, 0]), (0.7, [10, 0, 0]), (1.2, [0, 0, 0])])}},
        tail([(0, 0, 0), (0.3, -6, 25), (0.6, -6, -25), (0.9, -3, 10), (1.2, 0, 0)]))}

    # call: head up, mouth wide, hold, close (one shot)
    new["call"] = {"animation_length": 2.0, "bones": merge(
        neck([(0, 0), (0.4, -26), (1.5, -26), (2, 0)]),
        {"head": {"rotation": kf([(0, [0, 0, 0]), (0.4, [-16, 0, 0]), (1.5, [-16, 0, 0]), (2, [0, 0, 0])])},
         "jaw": {"rotation": kf([(0, [0, 0, 0]), (0.4, [8, 0, 0]), (0.5, [36, 0, 0]), (1.4, [34, 0, 0]), (1.7, [0, 0, 0]), (2, [0, 0, 0])])},
         "body": {"rotation": kf([(0, [0, 0, 0]), (0.4, [-5, 0, 0]), (1.5, [-5, 0, 0]), (2, [0, 0, 0])])}},
        tail([(0, 0, 0), (0.5, -6, 0), (1.5, -6, 0), (2, 0, 0)]))}

    # headbutt: wind up, lunge head-first, recoil (one shot)
    new["headbutt"] = {"animation_length": 0.9, "bones": merge(
        neck([(0, 0), (0.2, -10), (0.4, 32), (0.6, 20), (0.9, 0)]),
        {"head": {"rotation": kf([(0, [0, 0, 0]), (0.2, [-8, 0, 0]), (0.4, [24, 0, 0]), (0.6, [14, 0, 0]), (0.9, [0, 0, 0])])},
         "body": {"rotation": kf([(0, [0, 0, 0]), (0.2, [-4, 0, 0]), (0.4, [10, 0, 0]), (0.6, [4, 0, 0]), (0.9, [0, 0, 0])])}},
        tail([(0, 0, 0), (0.4, -8, 0), (0.9, 0, 0)]))}

    for name, anim in new.items():
        A[pre + name] = anim
    with open(path, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    return sorted(new)

root = sys.argv[1]
for sp in SPECIES:
    p = os.path.join(root, sp + ".animation.json")
    print(sp, build(sp, p))
