import sys
from PIL import Image, ImageDraw
import refs as R
sp, x0, y0, x1, y1, k = sys.argv[1], *map(int, sys.argv[2:7])
step = int(sys.argv[7]) if len(sys.argv) > 7 else 5
im = R.panel(sp).crop((x0, y0, x1, y1))
big = im.resize((im.width * k, im.height * k), Image.NEAREST)
d = ImageDraw.Draw(big)
for x in range(0, x1 - x0, step):
    d.line([(x * k, 0), (x * k, big.height)], fill=(0, 200, 200) if (x0 + x) % (2 * step) == 0 else (0, 80, 80))
    if (x0 + x) % (2 * step) == 0:
        d.text((x * k + 2, 2), str(x0 + x), fill=(255, 255, 0))
for y in range(0, y1 - y0, step):
    d.line([(0, y * k), (big.width, y * k)], fill=(0, 200, 200) if (y0 + y) % (2 * step) == 0 else (0, 80, 80))
    if (y0 + y) % (2 * step) == 0:
        d.text((2, y * k + 2), str(y0 + y), fill=(255, 255, 0))
out = f"_zoom_{sp}_{x0}_{y0}.png"
big.save(out)
print(out, big.size)
