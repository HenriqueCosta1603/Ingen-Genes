"""2.0.75: pictures for GeneArmourLayer: a shield of a crocodile and the scutes of a shell (back at the top, rim at the bottom)."""
import os
import random
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), "../../common/src/main/resources/assets/ingen_genes/textures/entity/gene")


def put(im, x, y, base, k):
    im.putpixel((x, y), tuple(max(0, min(255, int(c * k))) for c in base) + (255,))


def plate():
    """A shield of a crocodile: upper half the bone with its dark seam and pits, then the slope of the keel, then its worn edge."""
    rnd, im = random.Random(4), Image.new("RGBA", (32, 32))
    pits = {(rnd.randrange(3, 29), rnd.randrange(3, 13)) for _ in range(16)}
    for y in range(32):
        for x in range(32):
            if y < 16:
                edge = min(x // 2, (31 - x) // 2, y, 15 - y)
                k = (0.50, 0.66, 0.80)[min(2, edge)] - (0.18 if (x, y) in pits or (x - 1, y) in pits else 0)
            else:
                k = 0.86 if y < 24 else 1.04
                k -= 0.10 if y in (23, 31) else 0
            put(im, x, y, (206, 192, 160), k + rnd.uniform(-0.05, 0.05))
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


def quill():
    """Four sheets of 16 x 64 pixels: single quills with air between them, each with three broad dark and pale bands and a pale tip, roots at the bottom (GeneQuillLayer)."""
    rnd, im = random.Random(12), Image.new("RGBA", (64, 64))
    for q in range(12):
        x, top, shift = q // 3 * 16 + q % 3 * 5 + rnd.randrange(2), rnd.randrange(0, 22), rnd.randrange(-3, 4)
        for y in range(top, 64):
            pale = y - top < 9 or 24 <= y + shift < 38 or y + shift >= 52
            for w in range(1 if y - top < 7 else 2 if y - top < 22 else 3):
                put(im, x + w, y, (240, 232, 210) if pale else (38, 28, 25), rnd.uniform(0.94, 1.02) - 0.12 * w)
    im.save(os.path.join(OUT, "quill.png"))


def eye():
    """16 x 16: the eye of an eagle, a round black pupil in an amber iris with a dark rim (GeneEyeLayer)."""
    rnd, im = random.Random(4), Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            c = (12, 9, 8) if d < 3.3 else (232, 128, 18) if d < 4.4 else (250, 182, 34) if d < 6.4 else (176, 84, 10) if d < 7.4 else (26, 17, 12)
            put(im, x, y, c, 1.0 if d < 3.3 else rnd.uniform(0.94, 1.06) * (1.1 if y > 8 else 0.92))
    for x, y in ((5, 4), (6, 4), (5, 5)): im.putpixel((x, y), (255, 250, 236, 255))
    im.save(os.path.join(OUT, "eagle_eye.png"))


def crest():
    """64 x 32: four broad feathers, roots at the bottom: slate blue with a pale shaft, green to purple gloss towards the tip as on the neck of a pigeon (GeneCrestLayer)."""
    rnd, im = random.Random(8), Image.new("RGBA", (64, 32))
    for q in range(4):
        for y in range(32):
            up = 31 - y
            half = 3.2 + 4.0 * min(1, up / 18) if up < 25 else 7.2 - (up - 24) * 0.85
            for x in range(16):
                d = abs(x - 7.5)
                if d > half or d > half - 1.2 and (y + q) % 7 == 3: continue
                c = (74, 84, 104) if up < 12 else (62, 116, 104) if up < 20 else (112, 84, 136) if up < 27 else (44, 42, 60)
                if d < 1: c = (150, 156, 170) if up < 22 else c
                put(im, q * 16 + x, y, c, rnd.uniform(0.93, 1.07) * (0.84 if (int(d) + y // 2) % 3 == 0 else 1.0) * (0.8 if d > half - 1 else 1.0))
    im.save(os.path.join(OUT, "crest.png"))


def web():
    """32 x 16: the skin between a duck's toes, from the ankle (top) to the edge (bottom); darker ribs where the toes lie, a dark rim (GeneWebLayer)."""
    im = Image.new("RGBA", (32, 16)); px = im.load()
    for y in range(16):
        for x in range(32):
            rib = min(abs((x + .5) / 32 - k) for k in (.03, .34, .66, .97)) * 32 < 1.6; n = ((x * 7 + y * 13) % 5 - 2) * 3
            r, g, b = (196, 92, 28) if rib else (232, 132, 48) if y % 4 else (222, 120, 42)
            if y == 15: r, g, b = 168, 76, 26
            px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)), 255)
    im.save(os.path.join(OUT, "web.png"))


def glide():
    """32 x 16: the gliding skin of a sugar glider, from the flank (top) to the free edge (bottom): grey fur, the dark band, the pale hem (GeneGlideLayer)."""
    im = Image.new("RGBA", (32, 16)); px = im.load()
    for y in range(16):
        for x in range(32):
            n = ((x * 7 + y * 13 + (x // 3) * 5) % 7 - 3) * 3; r, g, b = (244, 238, 224) if y == 15 else (44, 38, 40) if y > 11 else (132, 136, 144) if y < 9 else (112, 114, 121)
            px[x, y] = tuple(max(0, min(255, v + n)) for v in (r, g, b)) + (255,)
    im.save(os.path.join(OUT, "glide.png"))


def star():
    """8 x 8: one ray of the star of a mole, the tip at the top (GeneStarLayer): pink, ringed, paler at the end."""
    im = Image.new("RGBA", (8, 8)); px = im.load()
    for y in range(8):
        for x in range(8):
            k = (1.12 if y == 0 else .92 if y % 2 else 1.0) * (1 - .05 * (x % 2)); px[x, y] = tuple(min(255, int(v * k)) for v in (232, 128, 140)) + (255,)
    im.save(os.path.join(OUT, "star.png"))


def fin():
    """32 x 32, repeats sideways: the sail of a basilisk, foot at the bottom: skin between four rays, scalloped at the top, pale spots (GeneFinLayer). Light grey: the layer gives it its colour."""
    im = Image.new("RGBA", (32, 32)); px = im.load()
    for y in range(32):
        for x in range(32):
            k = x % 8; ray = k < 2
            if y < (0 if ray else (1, 2, 3, 3, 2, 1)[k - 2]): continue
            n = ((x * 7 + y * 13 + (x // 3) * 5) % 7 - 3) * .018; f = (.50 if ray else .84 + .16 * (1 - y / 31)) + n + (.12 if y < 5 else 0)
            c = (196, 238, 240) if not ray and k in (4, 5) and (y // 2 + (x // 8) * 5) % 9 == 3 else (255 * f, 255 * f, 255 * f)
            px[x, y] = tuple(max(0, min(255, int(v))) for v in c) + (255,)
    im.save(os.path.join(OUT, "fin.png"))


def bill():
    """32 x 32: left the upper side of a platypus' bill, tip at the top: blue-grey leather, pores in rows, two nostrils near the tip, the shield in the last quarter; right a strip for the edge, then the pinkish under side (GeneBillLayer)."""
    im = Image.new("RGBA", (32, 32)); px = im.load()
    for y in range(32):
        for x in range(32):
            n = ((x * 7 + y * 13 + (x // 3) * 5) % 7 - 3) * 2
            if x < 16:
                c = (84, 97, 118) if y < 24 else (74, 85, 104) if y % 3 else (62, 72, 90)
                if y < 24 and (x * 3 + y * 2) % 7 == 0: c = (62, 72, 90)
                if 4 < y < 24 and x in (7, 8): c = tuple(v + 10 for v in c)
                if y in (4, 5) and x in (5, 10): c, n = (16, 16, 20), 0
            elif x < 18: c = (60, 69, 86)
            else: c = (206, 160, 150) if (x * 5 + y * 3) % 11 else (150, 116, 118)
            px[x, y] = tuple(max(0, min(255, v + n)) for v in c) + (255,)
    im.save(os.path.join(OUT, "bill.png"))


def teeth():
    """32 x 32, repeats sideways: four shark teeth, broad serrated triangles, gum at the top; below the same for the row behind, darker (GeneToothLayer)."""
    im = Image.new("RGBA", (32, 32)); px = im.load()
    for y in range(32):
        for x in range(32):
            r, k = y % 16, x % 8; half = 4.0 * (1 - max(0, r - 3) / 12.5); d = abs(k + .5 - 4)
            if r > 2 and d > half + (.35 if r % 2 else 0): continue
            c = (188, 108, 110) if r < 2 else (222, 210, 190) if r == 2 else (250, 248, 240) if d < half - 1 else (214, 212, 204)
            f = 1 if y < 16 else .84; px[x, y] = tuple(int(v * f) for v in c) + (255,)
    im.save(os.path.join(OUT, "teeth.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    plate()
    shell()
    quill()
    eye()
    crest()
    web()
    glide()
    fin()
    star()
    bill()
    teeth()
