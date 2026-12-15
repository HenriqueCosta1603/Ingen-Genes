#!/usr/bin/env python3
"""Field guidebook GUI art (procedural fallback).

Writes, under common/src/main/resources/assets/ingen_genes/textures/gui/:
  field_guide.png        512x256 atlas: book spread (0,0 280x180) + page arrows (288/312, 0/13, 23x13)
  guide/<species>.png    112x64 species plates, built from the docs/previews side renders

Any of these files can be replaced by hand-made or AI-generated art (same size, or any size the Java code
is told about) without touching FieldGuideScreen.  Run:  python scripts/pipeline/guide_gui.py
Deterministic: re-running does not change the output.
"""
import random
import zlib
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
GUI = ROOT / "common/src/main/resources/assets/ingen_genes/textures/gui"
PREV = ROOT / "docs/previews"
SPECIES = ["velociraptor", "deinonychus", "gallimimus", "dilophosaurus", "tyrannosaurus", "spinosaurus",
           "triceratops", "brachiosaurus", "stegosaurus", "ankylosaurus", "pteranodon"]

LEATHER = [(0x3A, 0x22, 0x12), (0x4E, 0x31, 0x1B), (0x5C, 0x3B, 0x20)]
EDGE = (0x1C, 0x10, 0x09)
GOLD = (0xB9, 0x8A, 0x2E)
GOLD_HI = (0xE6, 0xC1, 0x5A)
PARCH = (0xE9, 0xDA, 0xB2)
PARCH_EDGE = (0xCF, 0xBC, 0x8C)
INK = (0x3B, 0x2A, 0x1A)


def clamp(v):
    return max(0, min(255, int(v)))


def book():
    W, H = 280, 180
    rng = random.Random(1625)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()
    # cover: leather with grain, rounded corners
    for y in range(H):
        for x in range(W):
            if (x < 3 and y < 3 - x) or (x > W - 4 and y < x - (W - 4)) or \
               (x < 3 and y > H - 4 + x) or (x > W - 4 and y > H - 4 - (x - (W - 4))):
                continue
            base = LEATHER[(rng.random() > 0.55) + (rng.random() > 0.9)]
            px[x, y] = base + (255,)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=EDGE + (255,))
    d.rectangle([2, 2, W - 3, H - 3], outline=GOLD + (255,))
    # pages
    x0, y0, x1, y1 = 6, 5, 273, 174
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            n = rng.randint(-5, 5)
            edge = min(x - x0, x1 - x, y - y0, y1 - y)
            shade = 0
            if edge < 6:
                shade = (6 - edge) * 3
            # gutter shadow near spine (x 139)
            dg = abs(x - 139.5)
            if dg < 11:
                shade += int((11 - dg) * 3.4)
            px[x, y] = (clamp(PARCH[0] + n - shade), clamp(PARCH[1] + n - shade), clamp(PARCH[2] + n - shade), 255)
    # page stack lines (paper thickness) along the bottom and sides
    for k, off in enumerate((1, 3)):
        d.line([x0 + 2, y1 - off, 137, y1 - off], fill=PARCH_EDGE + (255,))
        d.line([142, y1 - off, x1 - 2, y1 - off], fill=PARCH_EDGE + (255,))
    # spine
    d.line([139, y0, 139, y1], fill=(0x8C, 0x74, 0x4A, 255))
    d.line([140, y0, 140, y1], fill=(0xB5, 0x9D, 0x6C, 255))
    d.rectangle([x0 - 1, y0 - 1, x1 + 1, y1 + 1], outline=EDGE + (255,))
    # corner flourishes on the outer corners of each page
    ink = INK + (255,)
    for (cx, cy, sx, sy) in ((x0 + 3, y0 + 3, 1, 1), (x1 - 3, y0 + 3, -1, 1), (x0 + 3, y1 - 3, 1, -1), (x1 - 3, y1 - 3, -1, -1)):
        for i in range(5):
            d.point((cx + sx * i, cy), fill=ink)
            d.point((cx, cy + sy * i), fill=ink)
        d.point((cx + sx * 2, cy + sy * 2), fill=GOLD + (255,))
    return img


def arrow(flip, hover):
    img = Image.new("RGBA", (23, 13), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fill = (0xF3, 0xE3, 0xB4, 255) if not hover else (0xFF, 0xE9, 0x9A, 255)
    border = (0x6B, 0x4B, 0x1E, 255) if not hover else (0x9A, 0x6A, 0x12, 255)
    d.rounded_rectangle([0, 0, 22, 12], radius=3, fill=fill, outline=border)
    ink = INK + (255,)
    # arrow shaft + head pointing right
    d.line([5, 6, 15, 6], fill=ink)
    d.line([13, 3, 17, 6], fill=ink)
    d.line([13, 9, 17, 6], fill=ink)
    d.line([14, 4, 14, 8], fill=ink)
    if flip:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    return img


def atlas():
    img = Image.new("RGBA", (512, 256), (0, 0, 0, 0))
    img.paste(book(), (0, 0))
    img.paste(arrow(False, False), (288, 0))
    img.paste(arrow(False, True), (288, 13))
    img.paste(arrow(True, False), (312, 0))
    img.paste(arrow(True, True), (312, 13))
    return img


def plate(species):
    W, H = 112, 64
    rng = random.Random(zlib.crc32(species.encode()))
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    px = img.load()
    horizon = 48
    for y in range(H):
        for x in range(W):
            if y < horizon:
                t = y / horizon
                c = (int(0xC9 + (0xE8 - 0xC9) * t), int(0xD8 + (0xDC - 0xD8) * t), int(0xC2 + (0xB0 - 0xC2) * t))
            else:
                t = (y - horizon) / (H - horizon)
                c = (int(0x8A - 30 * t), int(0x7A - 28 * t), int(0x4E - 20 * t))
            n = rng.randint(-4, 4)
            px[x, y] = (clamp(c[0] + n), clamp(c[1] + n), clamp(c[2] + n), 255)
    src = Image.open(PREV / f"{species}_side.png").convert("RGBA")
    # the QA previews are rendered on an opaque dark backdrop: key it out by the corner colour
    bgc = src.getpixel((0, 0))
    sp = src.load()
    for yy in range(src.height):
        for xx in range(src.width):
            r, g, b, a = sp[xx, yy]
            if abs(r - bgc[0]) + abs(g - bgc[1]) + abs(b - bgc[2]) <= 12:
                sp[xx, yy] = (0, 0, 0, 0)
    box = src.getbbox()
    if box:
        src = src.crop(box)
    max_w, max_h = 100, 46
    scale = min(max_w / src.width, max_h / src.height)
    nw, nh = max(1, round(src.width * scale)), max(1, round(src.height * scale))
    small = src.resize((nw, nh), Image.BOX)
    ground_y = 54 if species != "pteranodon" else 44
    ox = (W - nw) // 2
    oy = ground_y - nh
    # soft ground shadow
    if species != "pteranodon":
        sh = ImageDraw.Draw(img)
        sh.ellipse([ox + nw * 0.12, ground_y - 2, ox + nw * 0.88, ground_y + 3], fill=(0x3A, 0x30, 0x1E, 255))
    img.alpha_composite(small, (ox, oy))
    return img


def main():
    GUI.mkdir(parents=True, exist_ok=True)
    (GUI / "guide").mkdir(parents=True, exist_ok=True)
    atlas().save(GUI / "field_guide.png")
    for sp in SPECIES:
        plate(sp).save(GUI / "guide" / f"{sp}.png")
    print("guide gui written:", GUI)


if __name__ == "__main__":
    main()
