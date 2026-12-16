"""Contact sheet of the generated poses: py -3 sheet61.py species out.png yaw name:t ..."""
import json, sys
from PIL import Image, ImageDraw

import models61 as MM, far_kit as K, preview57 as V
import blender_audit as BA
# the root turn is shown by turning the camera
sp, out, yaw = sys.argv[1:4]
m, _, _ = MM.load(sp)
tex = Image.open(K.ASSETS / f"textures/entity/{sp}/male_forest.png").convert("RGBA")
an = json.loads((K.ASSETS / f"animations/entity/{sp}.animation.json").read_text(encoding="utf-8"))["animations"]
ims = []
for spec in sys.argv[4:]:
    n, t = spec.split(":")
    a = an[f"animation.{sp}.{n}"]
    (_, _, z0), (_, y1, z1) = m.bounds()
    z = 2 * min(330 / (z1 - z0), 190 / y1)                     # the whole animal fits
    spin = a["bones"].get("root", {}).get("rotation")
    turn = BA.sample(spin, float(t) * a["animation_length"])[1] if spin else 0
    im = V.frame(m, tex, a, float(t) * a["animation_length"], 900, 260, z, float(yaw) - turn, 0, 10)
    mid = 0 if turn else int((z0 + z1) / 2 * z / 2)
    im = im.crop((223 + mid, 0, 623 + mid, 260))
    ImageDraw.Draw(im).text((6, 4), f"{sp} {n} {t}", fill=0)
    ims.append(im)
W = 5
s = Image.new("RGB", (400 * W, 260 * -(-len(ims) // W)))
for i, im in enumerate(ims):
    s.paste(im, (i % W * 400, i // W * 260))
s.save(out)
