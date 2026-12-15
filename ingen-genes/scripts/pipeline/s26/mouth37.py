"""2.0.37 check renders: male_forest head of the species whose mouth was shortened -> docs/audit/s37/sheet_mouth.png"""
import importlib
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import far_kit as K
import blender_audit as BA
SP = [("trex_far26", "FarPainter"), ("raptor_far29", "RaptorPainter"), ("deino_far30", "DeinoPainter"),
      ("galli_far31", "GalliPainter"), ("dilo_far32", "DiloPainter"), ("spino_far33", "SpinoPainter"),
      ("brachio_far35", "BrachioPainter"),
      ("trike_far34", "TrikePainter")]
W = K.ROOT / "docs" / "audit" / "s37"
W.mkdir(parents=True, exist_ok=True)
BASE = {}
for mod, cls in SP:
    if len(sys.argv) > 1 and mod.split("_")[0] not in sys.argv[1:]:
        continue
    M = importlib.import_module(mod)
    m = (M.fit_ground() if hasattr(M, "fit_ground") else K.fit_ground(M.build, 40))[0]
    n = mod.split("_")[0]
    if mod == "trex_far26":
        BASE = (M.PALETTES, M.SEX)
    getattr(M, cls)(m, "forest", True).paint().save(W / f"{n}.png")
    BA.export_obj(m, f"{n}.png", W / f"{n}.obj", {}, {}, m.scale, 1.0)
    pts = np.array([p for q in m.order if K.on_head(m, q) for c in m.parts[q].cubes for p in m.cube_corners(q, c).values()])
    k = m.scale / 16
    lo, hi = pts.min(0) * k, pts.max(0) * k
    K.blender(W / f"{n}.obj", W / f"head_{n}.png", "at", f"{(lo[2] + hi[2]) / 2:.3f}", f"{-(lo[1] + hi[1]) / 2:.3f}",
              f"{np.linalg.norm(hi - lo) / 2 * 1.7:.3f}")
    print(n, flush=True)
sheet = Image.new("RGB", (1600, 1800))
d = ImageDraw.Draw(sheet)
NAMES = dict(trex="T. rex", raptor="Velociraptor", deino="Deinonychus", galli="Gallimimus", dilo="Dilophosaurus",
             spino="Spinosaurus", brachio="Brachiosaurus", trike="Triceratops")
for i, (mod, _) in enumerate(SP):
    n = mod.split("_")[0]
    if (W / f"head_{n}.png").exists():
        sheet.paste(Image.open(W / f"head_{n}.png").convert("RGB").resize((800, 450), Image.LANCZOS), ((i % 2) * 800, (i // 2) * 450))
        d.text(((i % 2) * 800 + 12, (i // 2) * 450 + 10), NAMES[n], fill=(0, 0, 0))
sheet.save(W / "sheet_mouth.png")
