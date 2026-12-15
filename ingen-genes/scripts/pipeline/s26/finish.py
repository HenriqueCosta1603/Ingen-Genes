#!/usr/bin/env python3
"""All variants of a species: render + fix poses, lift feet out of the floor, build the two delivery sheets.

  py -3 scripts/pipeline/s26/finish.py bary_far46 baryonyx s46 25.0 [x0,y0,x1,y1]
"""
import importlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import far_kit as K                      # noqa: E402
from PIL import Image, ImageDraw         # noqa: E402

mod, species, work, hip = sys.argv[1:5]
box = tuple(int(v) for v in sys.argv[5].split(",")) if len(sys.argv) > 5 else (310, 110, 1430, 740)
subprocess.run([sys.executable, str(HERE / f"{mod}.py"), "--fixpose"], check=True)
T = importlib.import_module(mod)
m, _ = K.fit_ground(T.build, float(hip))
have = (K.ASSETS / "animations" / "entity" / f"{species}.animation.json").read_text(encoding="utf-8")
for a in [a for a in ("walk", "run", "stalk", "play", "rub") if f"{species}.{a}\"" in have]:
    K.lift(m, species, a)
K.check_poses(m, species, True)
W = K.ROOT / "docs" / "audit" / work
sh = Image.new("RGB", (1600, 450 * len(T.PALETTES)))
d = ImageDraw.Draw(sh)
for i, (v, s) in enumerate([(v, s) for v in T.PALETTES for s in ("male", "female")]):
    im = Image.open(W / f"hero_{s}_{v}.png").convert("RGB").crop(box).resize((800, 450), Image.LANCZOS)
    sh.paste(im, ((i % 2) * 800, i // 2 * 450))
    d.text((i % 2 * 800 + 12, i // 2 * 450 + 10), f"{s} {v}", fill=(0, 0, 0))
sh.save(W / f"{species}_variantes.png")
Image.open(W / "sheet_head.png").save(W / f"{species}_cabecas.png")
