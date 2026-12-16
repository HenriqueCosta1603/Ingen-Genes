"""Contact sheet of the generated poses: py -3 sheet61.py species out.png yaw name:t ..."""
import json, sys
from PIL import Image, ImageDraw
import models61 as MM, far_kit as K, preview57 as V
sp, out, yaw = sys.argv[1:4]
m, _, _ = MM.load(sp)
tex = Image.open(K.ASSETS / f"textures/entity/{sp}/male_forest.png").convert("RGBA")
an = json.loads((K.ASSETS / f"animations/entity/{sp}.animation.json").read_text(encoding="utf-8"))["animations"]
ims = []
for spec in sys.argv[4:]:
    n, t = spec.split(":")
    a = an[f"animation.{sp}.{n}"]
    z = 2.55 * 60 / max(p for p in (m.parts["l_thigh"].pivot[1] * 1.75, 30))
    im = V.frame(m, tex, a, float(t) * a["animation_length"], 400, 260, z, float(yaw), 0, 10)
    ImageDraw.Draw(im).text((6, 4), f"{sp} {n} {t}", fill=0)
    ims.append(im)
W = 5
s = Image.new("RGB", (400 * W, 260 * -(-len(ims) // W)))
for i, im in enumerate(ims):
    s.paste(im, (i % W * 400, i // W * 260))
s.save(out)
