"""InGen Genes 2.0.13 - fossil part items + Cataloguing Table (PLACEHOLDER pixel art, Pillow only).

One 16x16 item per body part (skull, jaw, spine, rib cage, pelvis, tail, front limb, hind limb, claw), each with its
own silhouette so they read apart in the inventory; the Cataloguing Table block (front/top/side), its model,
blockstate, loot table and recipe; item tags. Deterministic.

    py -3 scripts/pipeline/assets_2_0_13.py

Every texture here is a procedural placeholder: replace the PNG with hand-made art and keep the file name.
"""
import json
import math
import os

from PIL import Image

from lab_assets import ASSETS, DATA, BONE, cv, put, lit, h2, shade_shape, ellipse, save_png, write_json

DARK = (120, 104, 80)
TOOTH = (240, 232, 206)


def seg(x, y, ax, ay, bx, by, r):
    """Distance from (x, y) to segment a-b is within r."""
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / float(dx * dx + dy * dy or 1)))
    px, py = ax + t * dx, ay + t * dy
    return (x - px) ** 2 + (y - py) ** 2 <= r * r


def fossil_skull():
    im = cv()
    m = lambda x, y: ellipse(7.5, 7, 6.2, 4.6)(x, y) or (y >= 9 and 2 <= x <= 13 and y <= 11)
    shade_shape(im, m, BONE, 61)
    for p in ((5, 6), (6, 6), (5, 7), (6, 7)):          # orbit
        put(im, *p, (40, 34, 28))
    for p in ((9, 6), (10, 6), (10, 7)):                # antorbital opening
        put(im, *p, (70, 60, 48))
    for x in range(3, 13, 2):                           # teeth
        put(im, x, 12, TOOTH)
        put(im, x, 13, lit(TOOTH, 0.8))
    return im


def fossil_jaw():
    im = cv()
    m = lambda x, y: seg(x, y, 2, 11, 13, 7, 2.0) or seg(x, y, 2, 11, 3, 13, 1.4)
    shade_shape(im, m, BONE, 63)
    for i, x in enumerate(range(5, 13, 2)):
        y = int(round(10.4 - (x - 2) * 4 / 11.0)) - 2
        put(im, x, y, TOOTH)
        put(im, x, y - 1, lit(TOOTH, 0.85))
    return im


def fossil_spine():
    im = cv()
    def m(x, y):
        for i in range(4):                               # four vertebrae with spines
            cy = 2 + i * 3.6
            if ellipse(7.5, cy + 1.2, 3.4, 1.7)(x, y) or (abs(x - 7.5) <= 0.6 and cy - 0.5 <= y <= cy + 1):
                return True
        return False
    shade_shape(im, m, BONE, 65)
    for i in range(4):
        put(im, 7, int(3 + i * 3.6), lit(BONE, 0.7))
    return im


def fossil_ribcage():
    im = cv()
    def m(x, y):
        if abs(x - 7.5) <= 1.3 and 1 <= y <= 14:        # spine
            return True
        for i in range(4):                               # curved ribs on both sides
            cy = 3 + i * 3
            for side in (-1, 1):
                dx = (x - 7.5) * side
                if 1 <= dx <= 6 and abs(y - (cy + dx * dx * 0.12)) <= 1.0:
                    return True
        return False
    shade_shape(im, m, BONE, 67, jitter=0.06)
    return im


def fossil_pelvis():
    im = cv()
    m = lambda x, y: (ellipse(4.5, 6, 3.6, 3.2)(x, y) or ellipse(10.5, 6, 3.6, 3.2)(x, y)
                      or seg(x, y, 5, 9, 3, 14, 1.2) or seg(x, y, 10, 9, 12, 14, 1.2)
                      or (6 <= x <= 9 and 4 <= y <= 8))
    shade_shape(im, m, BONE, 69)
    for p in ((4, 6), (10, 6)):                          # hip sockets
        put(im, *p, (70, 60, 48))
        put(im, p[0] + 1, p[1], (70, 60, 48))
    return im


def fossil_tail():
    im = cv()
    def m(x, y):
        for i in range(6):                               # vertebrae getting smaller to the tip
            t = i / 5.0
            cx, cy = 2.5 + t * 11, 3 + t * 10 - math.sin(t * math.pi) * 2
            if ellipse(cx, cy, 2.7 - t * 1.4, 2.7 - t * 1.4)(x, y):
                return True
        return False
    shade_shape(im, m, BONE, 71)
    return im


def fossil_forelimb():
    im = cv()
    m = lambda x, y: (seg(x, y, 4, 2, 7, 8, 1.9) or seg(x, y, 7, 8, 9, 11, 1.6)
                      or seg(x, y, 9, 11, 13, 11, 1.1) or seg(x, y, 9, 11, 12, 14, 1.1) or seg(x, y, 9, 11, 9, 14, 1.1))
    shade_shape(im, m, BONE, 73)
    for p in ((13, 11), (12, 14), (9, 14)):
        put(im, *p, lit(BONE, 0.55))
    return im


def fossil_hindlimb():
    im = cv()
    m = lambda x, y: (seg(x, y, 6, 1, 8, 7, 2.1) or ellipse(6, 1.6, 2, 1.4)(x, y)   # femur with head
                      or seg(x, y, 8, 7, 7, 12, 1.7)                                   # tibia
                      or seg(x, y, 7, 12, 3, 14, 1.1) or seg(x, y, 7, 12, 7, 15, 1.1) or seg(x, y, 7, 12, 11, 14, 1.1))
    shade_shape(im, m, BONE, 75)
    put(im, 8, 7, lit(BONE, 0.7))
    return im


def fossil_claw():
    im = cv()
    def m(x, y):
        # sickle claw: thick arc from upper left curving down to a sharp tip
        r = math.hypot(x - 4, y - 10)
        ang = math.atan2(y - 10, x - 4)
        if -math.pi * 0.95 <= ang <= 0.15:
            thick = 3.0 - (ang + math.pi * 0.95) / (math.pi * 1.1) * 2.2
            return abs(r - 7) <= max(0.8, thick)
        return False
    shade_shape(im, m, (214, 196, 162), 77)
    return im


ITEMS = {
    "fossil_skull": fossil_skull, "fossil_jaw": fossil_jaw, "fossil_spine": fossil_spine,
    "fossil_ribcage": fossil_ribcage, "fossil_pelvis": fossil_pelvis, "fossil_tail": fossil_tail,
    "fossil_forelimb": fossil_forelimb, "fossil_hindlimb": fossil_hindlimb, "fossil_claw": fossil_claw,
}


# --------------------------------------------------------------------------------------- Cataloguing Table
WOOD = (122, 86, 54)


def catalog_top():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    for y in range(16):
        for x in range(16):
            put(im, x, y, lit(WOOD, 0.92 + h2(x, y, 81) * 0.12))
    for y in range(2, 9):                                # open record book
        for x in range(2, 14):
            put(im, x, y, (236, 228, 206) if x != 8 else (180, 170, 150))
    for y in (4, 6):
        for x in list(range(3, 7)) + list(range(9, 13)):
            put(im, x, y, (120, 110, 100))
    for p in ((4, 11), (5, 11), (6, 12), (7, 12), (8, 12)):  # bone on the felt
        put(im, *p, BONE)
    for p in ((11, 10), (12, 10), (11, 11), (12, 11)):      # magnifying glass
        put(im, *p, (150, 200, 220))
    put(im, 13, 12, (60, 50, 40))
    return im


def catalog_front():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    for y in range(16):
        for x in range(16):
            put(im, x, y, lit(WOOD, 0.88 + h2(x, y, 83) * 0.14))
    for x in range(16):
        put(im, x, 0, (84, 58, 34))
        put(im, x, 4, (84, 58, 34))
    for y in range(6, 15):                               # drawer cabinet with labelled drawers
        for x in range(2, 14):
            put(im, x, y, lit(WOOD, 0.75))
    for row in (7, 10, 13):
        for x in range(3, 13):
            put(im, x, row, lit(WOOD, 1.05))
        put(im, 7, row, (210, 180, 90))
        put(im, 8, row, (210, 180, 90))
    for x in range(5, 11):                               # paper labels
        put(im, x, 2, (236, 228, 206))
    return im


def catalog_side():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    for y in range(16):
        for x in range(16):
            put(im, x, y, lit(WOOD, 0.85 + h2(x, y, 85) * 0.12))
    for x in range(16):
        put(im, x, 0, (84, 58, 34))
        put(im, x, 4, (84, 58, 34))
    for y in range(5, 16):
        put(im, 1, y, (84, 58, 34))
        put(im, 14, y, (84, 58, 34))
    return im


def main():
    for name, fn in ITEMS.items():
        save_png(fn(), os.path.join(ASSETS, "textures", "item", name + ".png"))
        write_json(os.path.join(ASSETS, "models", "item", name + ".json"),
                   {"parent": "minecraft:item/generated", "textures": {"layer0": "ingen_genes:item/" + name}})

    block = "fossil_catalog_table"
    save_png(catalog_top(), os.path.join(ASSETS, "textures", "block", block + "_top.png"))
    save_png(catalog_front(), os.path.join(ASSETS, "textures", "block", block + "_front.png"))
    save_png(catalog_side(), os.path.join(ASSETS, "textures", "block", block + "_side.png"))
    write_json(os.path.join(ASSETS, "models", "block", block + ".json"), {
        "parent": "minecraft:block/orientable",
        "textures": {"front": "ingen_genes:block/" + block + "_front", "side": "ingen_genes:block/" + block + "_side",
                     "top": "ingen_genes:block/" + block + "_top"}})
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
    # spyglass (magnifier) + brush + book on a cartography table with planks
    write_json(os.path.join(DATA, "recipe", block + ".json"), {
        "type": "minecraft:crafting_shaped", "category": "misc",
        "pattern": ["SBR", "PCP", "P P"],
        "key": {"S": {"item": "minecraft:spyglass"}, "B": {"item": "minecraft:book"}, "R": {"item": "minecraft:brush"},
                "P": {"tag": "minecraft:planks"}, "C": {"item": "minecraft:cartography_table"}},
        "result": {"id": "ingen_genes:" + block, "count": 1}})

    # tags: part items can be ground (once catalogued) and stored in the Sample Archive
    for tag in ("grindable_fossils", "archive_storable"):
        path = os.path.join(DATA, "tags", "item", tag + ".json")
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        for name in ITEMS:
            if "ingen_genes:" + name not in data["values"]:
                data["values"].append("ingen_genes:" + name)
        write_json(path, data)
    print("2.0.13 assets written:", len(ITEMS), "part items + cataloguing table")


if __name__ == "__main__":
    main()
