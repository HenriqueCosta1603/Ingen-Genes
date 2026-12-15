"""InGen Genes 2.0.10 - DNA lab assets (Pillow only, no numpy).

Generates PLACEHOLDER pixel art (16x16, hard pixels, dark outline, light from the top-left) plus the item models,
block models, blockstates and block loot tables of the DNA chain. Deterministic: running it twice gives the same bytes.

    py -3 scripts/pipeline/lab_assets.py

Every texture made here is a procedural placeholder; replace the PNG with hand-made art and keep the file name.
"""
import json
import math
import os
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RES = os.path.join(ROOT, "common", "src", "main", "resources")
ASSETS = os.path.join(RES, "assets", "ingen_genes")
DATA = os.path.join(RES, "data", "ingen_genes")


def h2(x, y, s=0):
    n = (x * 374761393 + y * 668265263 + s * 2147483647) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def lit(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def cv():
    return Image.new("RGBA", (16, 16), (0, 0, 0, 0))


def put(im, x, y, c, a=255):
    if 0 <= x < 16 and 0 <= y < 16:
        im.putpixel((x, y), (*c[:3], a))


def shade_shape(im, mask_fn, base, seed, outline=None, jitter=0.12):
    """Fills pixels where mask_fn(x, y) is true; top-left lighter, bottom-right darker, 1px outline."""
    inside = [[mask_fn(x, y) for x in range(16)] for y in range(16)]
    o = outline or lit(base, 0.38)
    for y in range(16):
        for x in range(16):
            if not inside[y][x]:
                continue
            edge = any(not (0 <= x + dx < 16 and 0 <= y + dy < 16 and inside[y + dy][x + dx])
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge:
                put(im, x, y, o)
                continue
            f = 1.15 - (x + y) / 30.0 * 0.45 + (h2(x, y, seed) - 0.5) * jitter * 2
            put(im, x, y, lit(base, f))
    return inside


def ellipse(cx, cy, rx, ry):
    return lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


# --------------------------------------------------------------------------------------- items
BONE = (226, 212, 180)
STONE = (126, 118, 106)


def fossil_bone():
    im = cv()
    def m(x, y):
        # long bone with two knobs at the ends, diagonal
        t = (x + y) / 2.0
        d = abs(x - y) / 1.41
        if 3 <= t <= 12.5 and d <= 1.3:
            return True
        return any(((x - a) ** 2 + (y - b) ** 2) <= 3.2 for a, b in ((2.5, 4.2), (4.2, 2.5), (11.8, 13.5), (13.5, 11.8)))
    shade_shape(im, m, BONE, 3)
    for p in ((6, 7), (9, 10)):
        put(im, *p, lit(BONE, 0.8))
    return im


def fossil_tooth():
    im = cv()
    def m(x, y):
        # curved serrated theropod tooth
        if y < 2 or y > 14:
            return False
        w = 4.6 - (y - 2) * 0.33
        cx = 7 + (y - 2) * 0.28
        return abs(x - cx) <= w
    shade_shape(im, m, (236, 226, 196), 5)
    for y in range(4, 13, 2):
        put(im, int(7 + (y - 2) * 0.28 + 4.6 - (y - 2) * 0.33), y, (120, 104, 80))
    for x in range(3, 13):
        put(im, x, 2, (150, 120, 90))
    return im


def fossil_footprint():
    im = cv()
    shade_shape(im, ellipse(7.5, 7.5, 7.4, 7.4), STONE, 7)
    d = (70, 64, 56)
    for (ax, ay), (bx, by) in (((7, 10), (7, 3)), ((7, 10), (3, 5)), ((7, 10), (11, 5))):
        for i in range(8):
            t = i / 7.0
            put(im, int(ax + (bx - ax) * t + 0.5), int(ay + (by - ay) * t + 0.5), d)
    for p in ((6, 11), (7, 11), (8, 11), (7, 12)):
        put(im, *p, d)
    return im


def fossil_egg():
    im = cv()
    shade_shape(im, ellipse(7.5, 8, 5.0, 6.8), (196, 182, 156), 9)
    for p in ((6, 4), (9, 7), (7, 11), (10, 10), (5, 8)):
        put(im, *p, (150, 136, 112))
    for p in ((5, 3), (6, 2)):
        put(im, *p, (238, 230, 210))
    return im


def fossil_eggshell():
    im = cv()
    pieces = [ellipse(5, 6, 3.2, 2.6), ellipse(11, 5, 2.6, 2.2), ellipse(8, 11, 3.6, 2.6)]
    for i, p in enumerate(pieces):
        shade_shape(im, p, (204, 190, 164), 11 + i)
    for p in ((5, 6), (11, 5), (8, 11)):
        put(im, *p, (164, 150, 124))
    return im


def coprolite():
    im = cv()
    shade_shape(im, lambda x, y: ellipse(6, 9, 4.6, 4.0)(x, y) or ellipse(10, 6, 3.6, 3.2)(x, y), (122, 92, 60), 13)
    for p in ((5, 8), (9, 5), (11, 7), (6, 11)):
        put(im, *p, (166, 132, 92))
    return im


def fossil_skin_feather():
    im = cv()
    shade_shape(im, lambda x, y: 1 <= x <= 14 and 2 <= y <= 13, STONE, 15)
    # feather imprint
    for i in range(10):
        x, y = 3 + i, 12 - i
        put(im, x, y, (64, 56, 48))
        for k in (1, 2):
            put(im, x - k, y - k + 1, (92, 82, 70))
            put(im, x + k - 1, y + k, (92, 82, 70))
    # scale pattern corner
    for x in range(9, 14, 2):
        for y in range(9, 13, 2):
            put(im, x, y, (100, 92, 80))
    return im


def amber(core=None):
    im = cv()
    O, A0, A1, A2, A3 = (88, 40, 8), (255, 232, 140), (247, 178, 44), (214, 120, 12), (150, 74, 8)
    for y in range(16):
        for x in range(16):
            d = math.hypot((x - 7.5) / 6.6, (y - 8.0) / 6.3)
            if d <= 1.0:
                shade = d * 0.9 + (x + y - 14) / 34.0
                c = A1 if shade < 0.45 else A2 if shade < 0.78 else A3
                put(im, x, y, O if d > 0.88 else c)
    for p in ((4, 4), (5, 3), (4, 5), (5, 4)):
        put(im, *p, A0)
    if core:
        core(im)
    return im


def insect_amber():
    def beetle(im):
        D, M = (40, 30, 24), (84, 60, 40)
        for p in ((7, 7), (8, 7), (7, 8), (8, 8), (7, 9), (8, 9), (7, 10), (8, 10)):
            put(im, *p, D)
        for p in ((6, 8), (9, 8), (6, 10), (9, 10), (6, 6), (9, 6), (7, 6), (8, 6)):
            put(im, *p, M)
    return amber(beetle)


def empty_amber():
    def bubbles(im):
        for p in ((9, 9), (6, 11), (10, 6)):
            put(im, *p, (255, 236, 170))
    return amber(bubbles)


def fossil_powder():
    im = cv()
    def m(x, y):
        return y >= 8 and abs(x - 7.5) <= (y - 6) * 1.1 and y <= 13
    shade_shape(im, m, (220, 210, 188), 17, jitter=0.25)
    for x in range(2, 14):
        put(im, x, 14, (120, 110, 96))
    return im


def amber_sample():
    im = cv()
    # small glass slide with a red-brown drop
    shade_shape(im, lambda x, y: 1 <= x <= 14 and 6 <= y <= 10, (190, 220, 230), 19, outline=(90, 110, 120))
    shade_shape(im, ellipse(7.5, 8, 2.6, 1.6), (150, 40, 30), 21, outline=(90, 20, 16))
    return im


def amber_shard():
    im = cv()
    poly = [(3, 12), (6, 3), (9, 6), (13, 4), (12, 11), (7, 13)]
    mask = Image.new("L", (16, 16), 0)
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    shade_shape(im, lambda x, y: mask.getpixel((x, y)) > 0, (232, 150, 30), 23, outline=(110, 56, 10))
    put(im, 6, 5, (255, 230, 140))
    return im


def vial(liquid=None, glow=None):
    im = cv()
    G, GO = (200, 228, 236), (80, 104, 116)
    for y in range(3, 15):
        for x in range(6, 10):
            edge = x in (6, 9) or y == 14
            put(im, x, y, GO if edge else G, 255 if edge else 150)
    for x in range(5, 11):
        put(im, x, 2, (150, 110, 70))
        put(im, x, 1, (110, 80, 50))
    if liquid:
        for y in range(8, 14):
            for x in range(7, 9):
                put(im, x, y, lit(liquid, 1.1 - (y - 8) * 0.06))
        if glow:
            put(im, 7, 9, glow)
            put(im, 8, 11, glow)
    put(im, 7, 4, (255, 255, 255), 200)
    return im


def empty_vial():
    return vial()


def crude_dna():
    return vial((132, 96, 60), (180, 140, 90))


def purified_dna():
    return vial((120, 200, 230), (220, 250, 255))


def dna_sample():
    im = vial((90, 220, 140), (230, 255, 230))
    # tiny helix label
    for y in range(4, 8):
        put(im, 7 + (y % 2), y, (40, 160, 90))
    return im


# -------------------------------------------------------------------------------------- blocks
def metal(base, seed):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    for y in range(16):
        for x in range(16):
            f = 1.0 + (h2(x, y, seed) - 0.5) * 0.1
            if x in (0, 15) or y in (0, 15):
                f = 0.62
            elif x == 1 or y == 1:
                f = 1.18
            put(im, x, y, lit(base, f))
    for p in ((2, 2), (13, 2), (2, 13), (13, 13)):
        put(im, *p, lit(base, 0.55))
    return im


LAB = (186, 190, 196)


def lab_machine_side():
    im = metal(LAB, 31)
    for x in range(3, 13):
        put(im, x, 7, lit(LAB, 0.8))
        put(im, x, 8, lit(LAB, 1.12))
    return im


def lab_machine_top():
    im = metal(LAB, 33)
    for x in range(4, 12):
        for y in range(4, 12):
            put(im, x, y, lit(LAB, 0.9 if (x + y) % 4 else 0.8))
    return im


def screen(im, x0, y0, x1, y1, fill=(24, 40, 36)):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(im, x, y, fill)


def cleaning_table_top():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    for y in range(16):
        for x in range(16):
            wood = (150, 110, 70) if (y // 4) % 2 else (140, 102, 64)
            put(im, x, y, lit(wood, 0.95 + h2(x, y, 41) * 0.1))
    for y in range(3, 13):
        for x in range(3, 13):
            put(im, x, y, lit((214, 196, 150), 0.9 + h2(x, y, 43) * 0.2))  # sand tray
    for p in ((6, 7), (7, 8), (8, 8), (9, 9)):
        put(im, *p, BONE)
    return im


def cleaning_table_front():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    for y in range(16):
        for x in range(16):
            put(im, x, y, lit((140, 102, 64), 0.9 + h2(x, y, 45) * 0.15))
    for x in range(16):
        put(im, x, 0, (96, 68, 40))
        put(im, x, 3, (96, 68, 40))
    for y in range(4, 16):
        for x in (1, 2, 13, 14):
            put(im, x, y, (110, 80, 48))
    # bucket and brush hanging
    for y in range(6, 11):
        for x in range(5, 9):
            put(im, x, y, (70, 110, 200) if y > 6 else (150, 150, 156))
    for y in range(5, 12):
        put(im, 11, y, (200, 160, 100))
    put(im, 11, 12, (240, 230, 200))
    return im


def grinder_front():
    im = lab_machine_side()
    screen(im, 3, 3, 12, 12, (60, 60, 64))
    for a in range(0, 360, 30):
        r = math.radians(a)
        put(im, int(7.5 + math.cos(r) * 4), int(7.5 + math.sin(r) * 4), (160, 160, 166))
    for p in ((7, 7), (8, 8), (7, 8), (8, 7)):
        put(im, *p, (210, 200, 180))
    return im


def amber_cutter_front():
    im = lab_machine_side()
    screen(im, 3, 3, 12, 12, (40, 36, 30))
    for x in range(4, 12):
        put(im, x, 6, (220, 220, 226))  # blade
    for p in ((6, 9), (7, 9), (8, 9), (9, 9), (7, 10), (8, 10), (7, 8), (8, 8)):
        put(im, *p, (232, 150, 30))
    return im


def centrifuge_front():
    im = lab_machine_side()
    for y in range(3, 13):
        for x in range(3, 13):
            if math.hypot(x - 7.5, y - 7.5) <= 5:
                put(im, x, y, (190, 220, 230) if math.hypot(x - 7.5, y - 7.5) < 4 else (70, 80, 90))
    for a in range(0, 360, 90):
        r = math.radians(a + 45)
        put(im, int(7.5 + math.cos(r) * 2.5), int(7.5 + math.sin(r) * 2.5), (120, 200, 230))
    return im


def sequencer_front():
    im = lab_machine_side()
    screen(im, 2, 3, 13, 10)
    cols = [(90, 220, 120), (90, 140, 240), (240, 190, 60), (230, 80, 70)]
    for i, x in enumerate(range(3, 13)):
        h = 2 + int(h2(i, 7, 51) * 5)
        for y in range(10 - h, 10):
            put(im, x, y, cols[i % 4])
    for x in range(4, 12, 2):
        put(im, x, 12, (60, 220, 120))
    return im


FRIDGE = (226, 232, 236)


def fridge_front():
    im = metal(FRIDGE, 61)
    for x in range(1, 15):
        put(im, x, 6, lit(FRIDGE, 0.6))
    for y in range(2, 5):
        put(im, 12, y, (150, 156, 160))
    for y in range(8, 13):
        put(im, 12, y, (150, 156, 160))
    screen(im, 3, 2, 6, 4, (40, 90, 140))
    put(im, 4, 3, (140, 220, 255))
    return im


def fridge_side():
    return metal(FRIDGE, 63)


def fridge_top():
    im = metal(FRIDGE, 65)
    for x in range(3, 13, 2):
        put(im, x, 8, lit(FRIDGE, 0.7))
    return im


def archive_front():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    W = (120, 86, 54)
    for y in range(16):
        for x in range(16):
            put(im, x, y, lit(W, 0.9 + h2(x, y, 71) * 0.12))
    for y0 in (1, 6, 11):
        for y in range(y0, y0 + 4):
            for x in range(2, 14):
                put(im, x, y, (168, 132, 90) if y < y0 + 3 else (90, 64, 40))
        put(im, 7, y0 + 1, (220, 200, 120))
        put(im, 8, y0 + 1, (220, 200, 120))
        put(im, 7, y0 + 2, (60, 44, 28))
        put(im, 8, y0 + 2, (60, 44, 28))
    return im


def archive_side():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    for y in range(16):
        for x in range(16):
            edge = x in (0, 15) or y in (0, 15)
            put(im, x, y, lit((120, 86, 54), 0.7 if edge else 0.95 + h2(x, y, 73) * 0.1))
    return im


def archive_top():
    im = archive_side()
    for x in range(3, 13):
        put(im, x, 7, (90, 64, 40))
    return im


ITEMS = {
    "fossil_bone": fossil_bone, "fossil_tooth": fossil_tooth, "fossil_footprint": fossil_footprint,
    "fossil_egg": fossil_egg, "fossil_eggshell": fossil_eggshell, "coprolite": coprolite,
    "fossil_skin_feather": fossil_skin_feather, "insect_amber": insect_amber, "empty_amber": empty_amber,
    "fossil_powder": fossil_powder, "amber_sample": amber_sample, "amber_shard": amber_shard,
    "empty_vial": empty_vial, "crude_dna": crude_dna, "purified_dna": purified_dna, "dna_sample": dna_sample,
}

BLOCK_TEX = {
    "lab_machine_side": lab_machine_side, "lab_machine_top": lab_machine_top,
    "fossil_cleaning_table_top": cleaning_table_top, "fossil_cleaning_table_front": cleaning_table_front,
    "fossil_grinder_front": grinder_front, "amber_cutter_front": amber_cutter_front,
    "centrifuge_front": centrifuge_front, "dna_sequencer_front": sequencer_front,
    "dna_fridge_front": fridge_front, "dna_fridge_side": fridge_side, "dna_fridge_top": fridge_top,
    "sample_archive_front": archive_front, "sample_archive_side": archive_side, "sample_archive_top": archive_top,
}

# block id -> (front, side, top)
ORIENTABLE = {
    "fossil_cleaning_table": ("fossil_cleaning_table_front", "fossil_cleaning_table_front", "fossil_cleaning_table_top"),
    "fossil_grinder": ("fossil_grinder_front", "lab_machine_side", "lab_machine_top"),
    "amber_cutter": ("amber_cutter_front", "lab_machine_side", "lab_machine_top"),
    "centrifuge": ("centrifuge_front", "lab_machine_side", "lab_machine_top"),
    "dna_sequencer": ("dna_sequencer_front", "lab_machine_side", "lab_machine_top"),
    "dna_fridge": ("dna_fridge_front", "dna_fridge_side", "dna_fridge_top"),
    "sample_archive": ("sample_archive_front", "sample_archive_side", "sample_archive_top"),
}


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def save_png(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, optimize=False)


def main():
    for name, fn in ITEMS.items():
        save_png(fn(), os.path.join(ASSETS, "textures", "item", name + ".png"))
        write_json(os.path.join(ASSETS, "models", "item", name + ".json"),
                   {"parent": "minecraft:item/generated", "textures": {"layer0": "ingen_genes:item/" + name}})
    for name, fn in BLOCK_TEX.items():
        save_png(fn(), os.path.join(ASSETS, "textures", "block", name + ".png"))
    for block, (front, side, top) in ORIENTABLE.items():
        write_json(os.path.join(ASSETS, "models", "block", block + ".json"), {
            "parent": "minecraft:block/orientable",
            "textures": {"front": "ingen_genes:block/" + front, "side": "ingen_genes:block/" + side,
                         "top": "ingen_genes:block/" + top}})
        write_json(os.path.join(ASSETS, "models", "item", block + ".json"), {"parent": "ingen_genes:block/" + block})
        variants = {}
        for facing, rot in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
            v = {"model": "ingen_genes:block/" + block}
            if rot:
                v["y"] = rot
            variants["facing=" + facing] = v
        write_json(os.path.join(ASSETS, "blockstates", block + ".json"), {"variants": variants})
        write_json(os.path.join(DATA, "loot_table", "blocks", block + ".json"), {
            "type": "minecraft:block",
            "pools": [{"bonus_rolls": 0.0, "rolls": 1.0,
                       "entries": [{"type": "minecraft:item", "name": "ingen_genes:" + block}],
                       "conditions": [{"condition": "minecraft:survives_explosion"}]}],
            "random_sequence": "ingen_genes:blocks/" + block})
    print("lab assets written:", len(ITEMS), "items,", len(BLOCK_TEX), "block textures,", len(ORIENTABLE), "blocks")


if __name__ == "__main__":
    main()
