"""2.0.75: pictures for GeneArmourLayer: a bony plate (tip at the top) and the scutes of a shell (back at the top, rim at the bottom)."""
import os
import random
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), "../../common/src/main/resources/assets/ingen_genes/textures/entity/gene")


def put(im, x, y, base, k):
    im.putpixel((x, y), tuple(max(0, min(255, int(c * k))) for c in base) + (255,))


def plate():
    rnd, im = random.Random(4), Image.new("RGBA", (32, 32))
    for y in range(32):
        for x in range(32):
            vein = (x + (y // 5) % 3) % 7 == 0 and y > 4
            k = 0.80 + 0.22 * (1 - y / 31) - (0.12 if vein else 0) + rnd.uniform(-0.045, 0.045)
            if y < 3:
                k += 0.10
            put(im, x, y, (232, 214, 184), k)
    im.save(os.path.join(OUT, "plate.png"))


def shell():
    """Upper half: two scutes of 16 pixels with growth rings; below them small ones, and the rim."""
    rnd, im = random.Random(9), Image.new("RGBA", (32, 32))
    for y in range(32):
        for x in range(32):
            rim = y >= 24
            size = 16 if y < 16 else 8
            sx, sy = x % size, y % size
            edge = min(sx, size - 1 - sx, sy, size - 1 - sy)
            if min(sx, size - 1 - sx) + min(sy, size - 1 - sy) < 3 and size == 16:
                edge = 0  # corners cut, so that they read as plates and not as bricks
            ring = (0.46, 0.80, 0.90, 0.78, 0.94, 0.86, 1.04, 1.08)[min(7, edge)]
            k = ring + rnd.uniform(-0.035, 0.035) + (0.06 if sy < size // 2 else -0.03)
            put(im, x, y, (206, 180, 128) if rim else (150, 128, 84), k)
    im.save(os.path.join(OUT, "shell.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    plate()
    shell()
