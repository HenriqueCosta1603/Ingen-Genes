import sys
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import refs as R  # noqa


def grid(sp, k=2):
    im = R.panel(sp)
    W, H = im.size
    big = im.resize((W * k, H * k), Image.NEAREST)
    d = ImageDraw.Draw(big)
    for x in range(0, W, 10):
        d.line([(x * k, 0), (x * k, H * k)], fill=(0, 255, 255) if x % 50 == 0 else (0, 90, 90), width=1)
        if x % 50 == 0:
            d.text((x * k + 2, 2), str(x), fill=(255, 255, 0))
    for y in range(0, H, 10):
        d.line([(0, y * k), (W * k, y * k)], fill=(0, 255, 255) if y % 50 == 0 else (0, 90, 90), width=1)
        if y % 50 == 0:
            d.text((2, y * k + 2), str(y), fill=(255, 255, 0))
    return big


a, b = sys.argv[1], sys.argv[2]
ga, gb = grid(a), grid(b)
out = Image.new("RGB", (ga.width + gb.width + 6, max(ga.height, gb.height)), (255, 0, 255))
out.paste(ga, (0, 0))
out.paste(gb, (ga.width + 6, 0))
p = HERE / f"_pair_{a}_{b}.png"
out.save(p)
print(p)
