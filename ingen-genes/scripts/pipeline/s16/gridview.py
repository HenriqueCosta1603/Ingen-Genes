"""dev helper: panel crop upscaled with a coordinate grid (panel pixel coords) for annotation."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import refs as R  # noqa

sp, k = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3
out = Path(sys.argv[3]) if len(sys.argv) > 3 else HERE / f"_grid_{sp}.png"
im = R.panel(sp)
W, H = im.size
big = im.resize((W * k, H * k), Image.NEAREST)
d = ImageDraw.Draw(big)
for x in range(0, W, 10):
    d.line([(x * k, 0), (x * k, H * k)], fill=(0, 255, 255) if x % 50 == 0 else (0, 110, 110), width=1)
    if x % 50 == 0:
        d.text((x * k + 2, 2), str(x), fill=(255, 255, 0))
for y in range(0, H, 10):
    d.line([(0, y * k), (W * k, y * k)], fill=(0, 255, 255) if y % 50 == 0 else (0, 110, 110), width=1)
    if y % 50 == 0:
        d.text((2, y * k + 2), str(y), fill=(255, 255, 0))
big.save(out)
print(out, big.size)
