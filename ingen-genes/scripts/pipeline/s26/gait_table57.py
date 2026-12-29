#!/usr/bin/env python3
"""InGen Genes 2.0.57 - reads every walk/run animation, measures how far the feet travel on the ground and writes
DinoGait.java: the ground speed (blocks/s, adult) at which each cycle does not slide. Run it after changing a gait."""
import json
import math
import re
import sys
import numpy as np
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from model_dsl import Model
from blender_audit import sample                      # noqa: E402
ROOT = HERE.parent.parent.parent
AS = ROOT / "common/src/main/resources/assets/ingen_genes"
J = ROOT / "common/src/main/java/com/ingen/ingengenes"
defs = (J / "client/model/DinoRenderDefs.java").read_text(encoding="utf-8")
NEW = (J / "entity/NewDinos.java").read_text(encoding="utf-8")                        # the 100 new dinosaurs keep their scale there
num = lambda k, s: ({"SCALE": float(new[1]), "STRETCH": 1.0}[k]) if (new := re.search(rf'dino\("{s}"[^;]*?\.render\(([\d.]+)F', NEW)) else float(re.search(rf'{k}\.put\("{s}", ([\d.]+)F\)', defs)[1])      # noqa: E731
species = re.findall(r'add\("(\w+)"', (J / "entity/DinoSpecies.java").read_text(encoding="utf-8"))
species += re.findall(r'^        dino\("(\w+)"', NEW, re.M)
species += [a for a in re.findall(r'^    [A-Z_]+\("(\w+)", DnaGenome', (J / "lab/GeneAnimal.java").read_text(encoding="utf-8"), re.M)]      # 2.0.67: living animals


SLITHER = {"zebrafish": dict(walk=.42, run=.5, stalk=.3), "cavefish": dict(walk=.42, run=.5, stalk=.3), "electric_eel": dict(walk=.75, run=1.5, stalk=.55), "spitting_cobra": dict(walk=.475, run=.575, stalk=.45), "rattlesnake": dict(walk=.475, run=.55, stalk=.45), "python": dict(walk=1.8125, run=2.0625, stalk=1.6875), "immortal_jelly": dict(walk=.8, run=.8, stalk=.8), "crystal_jelly": dict(walk=.8, run=.8, stalk=.8), "sea_slug": dict(walk=.36, run=.36, stalk=.3), "mantis_shrimp": dict(walk=.0975, run=.131, stalk=.0625), "octopus": dict(walk=.4234, run=.580, stalk=.2257), "shark": dict(walk=2.9, run=5.2, stalk=2.4)}          # snakes: length of the standing wave in blocks (new100/serpente.py), covered once per cycle


def measure(s, cyc):
    geo = json.loads((AS / f"geo/entity/{s}.geo.json").read_text(encoding="utf-8"))["minecraft:geometry"][0]["bones"]
    B = {b["name"]: b for b in geo}
    an = json.loads((AS / f"animations/entity/{s}.animation.json").read_text(encoding="utf-8"))["animations"].get(f"animation.{s}.{cyc}")
    if an is None:
        return None

    def at(name, pt, t):
        """(forward, up) of a point given in rest-unrotated model space. 2.0.67: full 3D, because the elbows of sprawled reptiles stand out"""
        z, y = pt
        p, n = np.array([B[name]["pivot"][0], -y, -z], float), name
        while n:
            b, ch = B[n], an["bones"].get(n, {})
            r = np.array(b.get("rotation", [0, 0, 0]), float) + (sample(ch["rotation"], t) if "rotation" in ch else 0)
            o = np.array(b["pivot"], float) * (1, -1, 1)
            p = o + Model._rot(*r) @ (p - o)
            if "position" in ch:
                p = p + np.array(sample(ch["position"], t), float) * (1, -1, 1)
            n = b.get("parent")
        return -p[2], -p[1]
    feet = [n for n in B if re.search(r"(toe|foot|paw)$" if "l_thigh" in B else r"(toe|foot|hand|paw)$", n) and not any(b.get("parent") == n and re.search(r"(toe|foot|hand|paw)$", b["name"]) for b in geo)]
    T = an["animation_length"]
    if s in SLITHER:
        return SLITHER[s][cyc] / T
    out = []

    def contact(f):
        """toe joint of a two-legged animal; the front edge of the sole of a four-legged one (its heel rises early)"""
        cubes = B[f].get("cubes", [])
        if f.endswith("toe") or not cubes:
            return -B[f]["pivot"][2], B[f]["pivot"][1]
        return -min(c["origin"][2] for c in cubes) - 1, min(c["origin"][1] for c in cubes)
    level = {f: min(at(f, contact(f), T * i / 60)[1] for i in range(60)) for f in feet}
    tucked = min(level.values()) + 0.06 * B["body"]["pivot"][1]          # 2.0.62: fore feet of the ones that run on two
    feet = [f for f in feet if level[f] <= tucked]
    for f in feet:
        p0 = contact(f)
        if at(f, p0, 0)[1] > 0.45 * max(B[x]["pivot"][1] for x in B if x == "body"):
            continue                                    # hands of a biped
        tr = [at(f, p0, T * i / 60) for i in range(60)]
        lo, hi = min(y for _, y in tr), max(y for _, y in tr)
        # while the foot is in the lower half of its path it carries the animal: median backward speed there
        v = sorted((tr[i][0] - tr[(i + 1) % 60][0]) * 60 / T for i in range(60) if tr[i][1] <= lo + 0.35 * (hi - lo) + 0.05)
        v = [x for x in v if x > 0]
        if v:
            out.append(v[len(v) // 2])
    k = num("SCALE", s) * num("STRETCH", s) / 16
    return k * sum(out) / len(out) if out else None


SINKS = {"gigantspinosaurus": .66, "gastonia": .70, "sauropelta": .66}      #  the long spine of the shoulder goes into the ground: the body does not lie on top of it


def half_width(s):
    """half the width of trunk and thighs in model blocks: how high a body lying on its side has to be lifted"""
    geo = json.loads((AS / f"geo/entity/{s}.geo.json").read_text(encoding="utf-8"))["minecraft:geometry"][0]["bones"]
    return SINKS.get(s) or max(max(abs(c["origin"][0]), abs(c["origin"][0] + c["size"][0])) for b in geo if b["name"] in ("body", "l_thigh", "r_thigh")
               for c in b.get("cubes", [])) / 16


rows = []
for s in species:
    w, r, k = measure(s, "walk"), measure(s, "run"), measure(s, "stalk")
    rows.append((s, w, r, k))
    print(f"{s:20} walk {w and round(w, 2)} run {r and round(r, 2)}")
body = "\n".join(f'        put("{s}", {w or 1:.2f}F, {r or 3:.2f}F, {k or (w or 1) / 1.4:.2f}F, {half_width(s):.2f}F);' for s, w, r, k in rows)
(J / "entity/anim/DinoGait.java").write_text(f'''package com.ingen.ingengenes.entity.anim;

import java.util.HashMap;
import java.util.Map;

/**
 * GENERATED by scripts/pipeline/s26/gait_table57.py - DO NOT EDIT BY HAND.
 * Ground speed (blocks per second, adult) at which the walk and run cycles of each species do not slide.
 */
public final class DinoGait {{
    private static final Map<String, float[]> ALL = new HashMap<>();
    private static final float[] DEFAULT = {{1.0F, 3.0F, 0.7F, 0.4F}};

    static {{
{body}
    }}

    private DinoGait() {{}}

    private static void put(String species, float walk, float run, float stalk, float halfWidth) {{
        ALL.put(species, new float[]{{walk, run, stalk, halfWidth}});
    }}

    public static float walk(String species) {{
        return ALL.getOrDefault(species, DEFAULT)[0];
    }}

    public static float run(String species) {{
        return ALL.getOrDefault(species, DEFAULT)[1];
    }}

    public static float stalk(String species) {{
        return ALL.getOrDefault(species, DEFAULT)[2];
    }}

    /** Half the width of the trunk in model blocks (16 pixels, before the render scale). */
    public static float halfWidth(String species) {{
        return ALL.getOrDefault(species, DEFAULT)[3];
    }}

    /** Speed at which the walk turns into a run. */
    public static float change(String species) {{
        float[] g = ALL.getOrDefault(species, DEFAULT);
        return Math.max(g[0] * 1.8F, (float) Math.sqrt(g[0] * g[1]));
    }}
}}
''', encoding="utf-8")
