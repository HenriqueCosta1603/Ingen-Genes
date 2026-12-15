"""dev: side views of the 6 textures (male/female x forest/desert/arctic) of a 2.0.16 species"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import species as S
import paint as P
sp = sys.argv[1]
m = {f.__name__: f for f in S.ALL}[sp]().finalize()
ims = []
for variant in ("forest", "desert", "arctic"):
    for sex in ("male", "female"):
        tex = P.Painter(sp, variant, sex == "male").paint(m)
        im = P.render_view(m, tex, "side", 5)
        ImageDraw.Draw(im).text((6, 6), f"{sex} {variant}", fill=(255, 230, 120))
        ims.append(im)
W, H = ims[0].width, ims[0].height
sheet = Image.new("RGB", (W * 2, H * 3), (34, 38, 46))
for i, im in enumerate(ims):
    sheet.paste(im, ((i % 2) * W, (i // 2) * H))
sheet.save(HERE / "_dev" / f"{sp}_variants.png")
print("ok")
