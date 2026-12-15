"""InGen Genes 2.0.33 - shared tail end of the F&A-style generators: fit to ground, write assets, check every
animation against the ground (optionally fixing sleep/rest), render the 6-variant sheets in Blender.

  run(SPECIES, build, Painter, PALETTES, work="s33", target_h=4.2, hip=23, argv=sys.argv)
  flags: --one (only male_forest is rendered)  --norender  --fixpose (sleep/rest moved to the floor; eat/drink neck bend reduced if it clips)
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
sys.path.insert(0, str(PIPE))
import geckolib_export as G              # noqa: E402
import blender_audit as BA               # noqa: E402

ROOT = PIPE.parent.parent
ASSETS = ROOT / "common" / "src" / "main" / "resources" / "assets" / "ingen_genes"
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"


def fit_ground(build, hip):
    for _ in range(8):
        m = build(hip)
        y0 = m.bounds()[0][1]
        if abs(y0) < 0.02:
            break
        hip -= y0
    m = build(hip)
    m.height_ref = m.bounds()[1][1]
    m.finalize()
    return m, hip


def lowest(m, an):
    lo, length = 1e9, float(an.get("animation_length", 1))
    for k in range(9):
        rot, pos = BA.pose_from_anim(an, length * k / 8)
        dy = pos.get("root", (0, 0, 0))[1]
        for n in m.order:
            for c in m.parts[n].cubes:
                lo = min(lo, min(-p[1] for p in m.cube_corners(n, c, rot).values()) + dy)
    return lo


def check_poses(m, species, fix):
    path = ASSETS / "animations" / "entity" / f"{species}.animation.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    out, changed = [], False
    for name, an in d["animations"].items():
        short, lo = name.split(".")[-1], lowest(m, an)
        if fix and short in ("sleep", "rest") and abs(lo) > 0.3:
            for v in an["bones"]["root"]["position"].values():
                tgt = [v] if isinstance(v, list) else [v[k] for k in ("pre", "post", "vector") if k in v]
                for t in tgt:
                    t[1] = round(t[1] - lo, 3)
            changed, lo = True, lowest(m, an)
        if fix and short in ("eat", "drink", "sniff", "display", "headbutt") and lo * m.scale / 16 < -0.1:
            for _ in range(120):
                if lo * m.scale / 16 >= -0.06:
                    break
                # head through the floor: bend the neck (and body) less
                for b in ("body", "neck_1", "neck_2", "head"):
                    for v in an["bones"].get(b, {}).get("rotation", {}).values():
                        if isinstance(v, list) and v[0] > 0:
                            v[0] = round(v[0] * 0.97, 2)
                lo = lowest(m, an)
            changed = True
        out.append(f"{short} {lo * m.scale / 16:+.2f}")
    if changed:
        path.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
    print("lowest point (blocks):", ", ".join(out))


def on_head(m, n):
    while n and n != "head":
        n = m.parts[n].parent
    return n == "head"


def blender(*args):
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", str(HERE / "blender_far26.py"), "--",
                        *map(str, args)], capture_output=True, text=True, errors="replace")
    if "HERO_DONE" not in r.stdout:
        raise SystemExit(r.stdout[-1500:] + r.stderr[-1500:])


def run(species, build, painter, palettes, work, hip, argv, fit=False, head_zoom=1.35):
    m, hip = fit_ground(build, hip)
    (_, _, z0), (_, y1, z1) = m.bounds()
    info = dict(scale=round(float(m.scale), 4), shadow=m.shadow, length_blocks=round(float(z1 - z0) * m.scale / 16, 2),
                height_blocks=round(float(y1) * m.scale / 16, 2), atlas=[m.tex_w, m.tex_h], hip=round(float(hip), 2),
                cubes=sum(len(p.cubes) for p in m.parts.values()))
    print(species, info)
    work = ROOT / "docs" / "audit" / work
    work.mkdir(parents=True, exist_ok=True)
    (work / "info.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    tex_dir = ASSETS / "textures" / "entity" / species
    tex_dir.mkdir(parents=True, exist_ok=True)
    names = [(v, s) for v in palettes for s in ("male", "female")]
    for v, s in names:
        img = painter(m, v, s == "male").paint()
        img.save(tex_dir / f"{s}_{v}.png")
        img.save(work / f"{s}_{v}.png")
        BA.export_obj(m, f"{s}_{v}.png", work / f"{s}_{v}.obj", {}, {}, m.scale, 1.0)
    (ASSETS / "geo" / "entity" / f"{species}.geo.json").write_text(
        json.dumps(G.geo_json(m), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "models_src" / f"{species}.bbmodel").write_text(
        json.dumps(G.bbmodel(m, tex_dir / "male_forest.png"), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    check_poses(m, species, "--fixpose" in argv)
    if "--norender" in argv:
        return m
    pts = np.array([p for n in m.order if on_head(m, n) for c in m.parts[n].cubes for p in m.cube_corners(n, c).values()])
    k = m.scale / 16
    lo, hi = pts.min(0) * k, pts.max(0) * k                  # x, y down, z back
    head = (f"{(lo[2] + hi[2]) / 2:.3f}", f"{-(lo[1] + hi[1]) / 2:.3f}", f"{np.linalg.norm(hi - lo) / 2 * head_zoom:.3f}")
    (_, b0, c0), (_, b1, c1) = m.bounds()                    # fit=True: frame the whole animal (tall crests)
    whole = ("at", f"{-(c0 + c1) / 2 * k:.3f}", f"{(b0 + b1) / 2 * k:.3f}", f"{np.hypot(b1 - b0, c1 - c0) / 2 * k * (1.35 if fit in (True, False) else fit):.3f}")     # fit=number: own zoom (tall animals)
    if "--one" in argv:
        names = [("forest", "male")]
    for v, s in names:
        blender(work / f"{s}_{v}.obj", work / f"hero_{s}_{v}.png", *(whole if fit else ()))
        blender(work / f"{s}_{v}.obj", work / f"head_{s}_{v}.png", "at", *head)
    if len(names) > 1:
        for kind in ("hero", "head"):
            sheet = Image.new("RGB", (1600, 450 * len(palettes)))
            d = ImageDraw.Draw(sheet)
            for i, (v, s) in enumerate(names):
                im = Image.open(work / f"{kind}_{s}_{v}.png").convert("RGB")
                if kind == "hero" and not fit:
                    im = im.crop((290, 130, 1490, 805))           # the animal, not the meadow
                im = im.resize((800, 450), Image.LANCZOS)
                sheet.paste(im, ((i % 2) * 800, (i // 2) * 450))
                d.text(((i % 2) * 800 + 12, (i // 2) * 450 + 10), f"{s} {v}", fill=(0, 0, 0))
            sheet.save(work / f"sheet_{kind}.png")
    return m


def integrate(species, work, stretch):
    """After the render is approved: copy scale/shadow/stretch to DinoRenderDefs.java and to FAR_OWNED in build_geo.py.
      py -3 -c "import sys; sys.path.insert(0,'scripts/pipeline/s26'); import far_kit; far_kit.integrate(...)"
    """
    import re
    info = json.loads((ROOT / "docs" / "audit" / work / "info.json").read_text(encoding="utf-8"))
    p = ROOT / "common/src/main/java/com/ingen/ingengenes/client/model/DinoRenderDefs.java"
    s = p.read_bytes().decode("utf-8")
    for k, v in (("SCALE", info["scale"]), ("SHADOW", info["shadow"]), ("STRETCH", stretch)):
        s, n = re.subn(rf'{k}\.put\("{species}", [\d.]+F\)', f'{k}.put("{species}", {v}F)', s)
        assert n == 1, (k, species, n)
    p.write_bytes(s.encode("utf-8"))
    p = PIPE / "build_geo.py"
    s = p.read_text(encoding="utf-8")
    a, b = s.index("FAR_OWNED = {"), s.index("}", s.index("FAR_OWNED = {"))
    if f'"{species}":' not in s[a:b]:
        s = s[:b] + f',\n             "{species}": ({info["scale"]}, {info["shadow"]}, {stretch})' + s[b:]
        p.write_text(s, encoding="utf-8")
    print(species, info["scale"], info["shadow"], stretch)


def lift(m, species, short):
    """Raise the root key by key wherever an animation pushes a foot through the floor (e.g. stalk)."""
    path = ASSETS / "animations" / "entity" / f"{species}.animation.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    an = d["animations"][f"animation.{species}.{short}"]
    length, keys = float(an["animation_length"]), {}
    for k in range(17):
        rot, pos = BA.pose_from_anim(an, length * k / 16)
        p = [float(v) for v in pos.get("root", (0, 0, 0))]
        lo = min(-q[1] for n in m.order for c in m.parts[n].cubes for q in m.cube_corners(n, c, rot).values()) + p[1]
        keys[f"{round(length * k / 16, 4):g}"] = [round(p[0], 3), round(p[1] + max(0.0, -float(lo)), 3), round(p[2], 3)]
    an["bones"].setdefault("root", {})["position"] = keys
    path.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
    print(short, "lifted, lowest now", round(lowest(m, an) * m.scale / 16, 3))
