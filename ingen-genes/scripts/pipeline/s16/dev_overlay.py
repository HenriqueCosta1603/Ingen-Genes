"""dev: the model's side silhouette drawn straight on the reference panel (panel coordinates, no fitting),
with bone pivots, so annotation errors show where they are.   py -3 dev_overlay.py <species> [zoom]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import sculptor as SC        # noqa: E402
import species16 as S16      # noqa: E402

sp = sys.argv[1]
k = int(sys.argv[2]) if len(sys.argv) > 2 else 3
m = S16.ALL16[sp]()
S = m.s16
ref = Image.open(S16.REF / sp / "target.png").convert("RGB")
W, H = ref.size
sil = Image.new("L", (W * k, H * k), 0)
dr = ImageDraw.Draw(sil)
for n in m.order:
    for c in m.parts[n].cubes:
        pts = m.cube_corners(n, c)
        P = np.array([[-p[2], -p[1]] for p in pts.values()])
        hull = SC._hull(P)
        dr.polygon([tuple(np.array(S.Pn((z, y))) * k) for z, y in hull], fill=255)
base = ref.resize((W * k, H * k), Image.NEAREST)
a = np.asarray(base).astype(float)
s = np.asarray(sil) > 0
mask = np.asarray(Image.fromarray(S.mask).resize((W * k, H * k), Image.NEAREST)) > 0
out = a * 0.55
out[s & ~mask] = a[s & ~mask] * 0.3 + np.array([60, 160, 255]) * 0.7     # model only
out[~s & mask] = a[~s & mask] * 0.4 + np.array([255, 60, 80]) * 0.6      # reference only
out[s & mask] = a[s & mask] * 0.85
img = Image.fromarray(out.clip(0, 255).astype(np.uint8))
d = ImageDraw.Draw(img)
for n, b in S.abs.items():
    if n in m.parts and m.parts[n].parent in (None, "body") or n in ("head", "jaw", "neck_1", "neck_2", "tail_1"):
        x, y = S.Pn(b["P"])
        d.ellipse([x * k - 3, y * k - 3, x * k + 3, y * k + 3], outline=(255, 255, 0))
        d.text((x * k + 4, y * k - 10), n, fill=(255, 255, 0))
for x in range(0, W, 10):
    if x % 50 == 0:
        d.text((x * k + 2, 2), str(x), fill=(0, 255, 255))
for y in range(0, H, 10):
    if y % 50 == 0:
        d.text((2, y * k + 2), str(y), fill=(0, 255, 255))
img.save(HERE / "_dev" / f"{sp}_panel_overlay.png")
print("ok")
