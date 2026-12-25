"""Block of the Maiasaura nest: textures, models, blockstate, loot, recipe, tags, texts. Run from the project root."""
import json, os, random
from PIL import Image
R = "common/src/main/resources"; A = R + "/assets/ingen_genes"; D = R + "/data/ingen_genes"


def put(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(obj, open(path, "w"), indent=2, ensure_ascii=False)


def tex(name, seed, fn):
    r = random.Random(seed); im = Image.new("RGB", (16, 16))
    for y in range(16):
        for x in range(16): im.putpixel((x, y), fn(r, x, y))
    return im


SOIL = [(84, 60, 42), (98, 71, 50), (112, 82, 58), (128, 96, 69)]
soil = tex("s", 3, lambda r, x, y: SOIL[r.choices(range(4), (2, 5, 5, 1))[0]])
r = random.Random(8)
for _ in range(7):  # small clods and roots
    x, y = r.randrange(15), r.randrange(15); soil.putpixel((x, y), (144, 112, 82)); soil.putpixel((x + 1, y + 1), (70, 49, 35))
PL = [(74, 82, 38), (96, 104, 48), (122, 118, 58), (146, 128, 72), (92, 70, 42)]
plants = tex("p", 5, lambda r, x, y: PL[r.choices(range(5), (3, 4, 3, 1, 3))[0]])
for _ in range(16):  # blades lying across each other
    x, y, dx, dy, c = r.randrange(16), r.randrange(16), r.choice((1, 1, 0)), r.choice((-1, 1)), r.choice([(134, 142, 66), (164, 146, 86), (108, 120, 54), (62, 66, 32)])
    for i in range(r.randint(3, 6)): plants.putpixel(((x + i * dx) % 16, (y + i * dy) % 16), c)
EG = [(214, 198, 166), (226, 212, 182), (236, 224, 198)]
egg = tex("e", 6, lambda r, x, y: EG[r.choices(range(3), (2, 5, 3))[0]] if r.random() > .09 else (168, 140, 108))
os.makedirs(A + "/textures/block", exist_ok=True)
for n, im in (("nest_soil", soil), ("nest_plants", plants), ("nest_egg", egg)): im.save(f"{A}/textures/block/{n}.png")


def box(x0, y0, z0, x1, y1, z1, t, rot=None, off=0):
    w, h, d = min(16, x1 - x0), min(16, y1 - y0), min(16, z1 - z0)
    def uv(a, b):
        u, v = off % max(1, 17 - int(a + .99)), (off * 3) % max(1, 17 - int(b + .99)); return [u, v, round(u + a, 2), round(v + b, 2)]
    e = {"from": [x0, y0, z0], "to": [x1, y1, z1], "faces": {f: {"uv": uv(*s), "texture": "#" + t} for f, s in
         dict(north=(w, h), south=(w, h), east=(d, h), west=(d, h), up=(w, d), down=(w, d)).items()}}
    if rot: e["rotation"] = {"origin": rot[0], "axis": rot[1], "angle": rot[2]}
    return e


def ring(half, r0, r1, y1, t, drop=.35, off=0):
    """eight flat boxes around the middle; the slanted ones a little lower, so that no faces coincide"""
    out = []
    for k, (ang, y) in enumerate(((None, y1), (45, y1 - drop))):
        rot = ([8, 0, 8], "y", ang) if ang else None
        out += [box(8 - half, 0, 8 + r0, 8 + half, y, 8 + r1, t, rot, off + k), box(8 - half, 0, 8 - r1, 8 + half, y, 8 - r0, t, rot, off + k + 2),
                box(8 + r0, 0, 8 - half, 8 + r1, y - .12, 8 + half, t, rot, off + k + 4), box(8 - r1, 0, 8 - half, 8 - r0, y - .12, 8 + half, t, rot, off + k + 6)]
    return out


TX = {"particle": "ingen_genes:block/nest_soil", "soil": "ingen_genes:block/nest_soil", "plants": "ingen_genes:block/nest_plants", "egg": "ingen_genes:block/nest_egg"}
DISP = {"gui": {"rotation": [30, 225, 0], "translation": [0, 2, 0], "scale": [.42, .42, .42]}, "ground": {"translation": [0, 3, 0], "scale": [.2, .2, .2]},
        "fixed": {"scale": [.4, .4, .4]}, "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [.25, .25, .25]},
        "firstperson_righthand": {"rotation": [0, 45, 0], "scale": [.28, .28, .28]}}


def model(name, el, **k): put(f"{A}/models/block/{name}.json", {"parent": "minecraft:block/block", "ambientocclusion": False, "textures": TX, "elements": el, **k})


floor = [box(-1, 0, -1, 17, 1.6, 17, "soil", None, 0), box(-1, 0, -1, 17, 1.3, 17, "soil", ([8, 0, 8], "y", 45), 5)]
base = floor + ring(5.4, 9, 13, 6.2, "soil", off=1) + ring(6.6, 12.6, 15.6, 3.4, "soil", off=3)
# a few stalks on the rim
base += [box(3, 6, 18, 9, 6.7, 20, "plants", None, 2), box(-4.4, 5.9, 5, -2.6, 6.6, 10, "plants", None, 6), box(18.4, 5.9, 3, 20, 6.5, 9, "plants", None, 9)]
model("dino_nest", base, display=DISP)
SPOT = [(4.2, 4.0, 22.5, "x"), (12.0, 5.0, -22.5, "z"), (8.2, 9.2, 22.5, "z"), (4.0, 13.0, -22.5, "x"), (12.4, 12.6, 22.5, "x")]
for i, (x, z, a, ax) in enumerate(SPOT):
    o = [x, 3, z]
    model(f"dino_nest_egg{i + 1}", [box(x - 2, 1, z - 2, x + 2, 6, z + 2, "egg", (o, ax, a), i), box(x - 2.4, 2, z - 1.5, x + 2.4, 5, z + 1.5, "egg", (o, ax, a), i + 3),
                                    box(x - 1.5, 2, z - 2.4, x + 1.5, 5, z + 2.4, "egg", (o, ax, a), i + 5), box(x - 1.3, 5.9, z - 1.3, x + 1.3, 6.9, z + 1.3, "egg", (o, ax, a), i + 7)])
cover = [box(0, 1, 0, 16, 4.4, 16, "plants", None, 0), box(0, 1, 0, 16, 4.0, 16, "plants", ([8, 0, 8], "y", 45), 4)]
q = random.Random(4)
for i in range(16):  # loose stalks, some against the eggs
    x, z, l = q.uniform(0, 12), q.uniform(0, 14), q.uniform(4, 7); y = 4.1 + .11 * i
    cover.append(box(round(x, 1), round(y - 1.2, 2), round(z, 1), round(x + l, 1), round(y + .5, 2), round(z + 1.3, 1), "plants", ([8, 4, 8], "y", q.choice((-45, -22.5, 0, 22.5, 45))), i))
model("dino_nest_cover", cover)
M = lambda n: {"model": "ingen_genes:block/" + n}
put(A + "/blockstates/dino_nest.json", {"multipart": [{"apply": M("dino_nest")}] + [{"when": {"eggs": "|".join(str(k) for k in range(i, 6))}, "apply": M(f"dino_nest_egg{i}")} for i in range(1, 6)]
    + [{"when": {"warm": "true"}, "apply": M("dino_nest_cover")}]})
put(A + "/models/item/dino_nest.json", {"parent": "ingen_genes:block/dino_nest"})
put(D + "/loot_table/blocks/dino_nest.json", {"type": "minecraft:block", "pools": [{"bonus_rolls": 0.0, "rolls": 1.0, "entries": [{"type": "minecraft:item", "name": "ingen_genes:dino_nest"}],
    "conditions": [{"condition": "minecraft:survives_explosion"}]}], "random_sequence": "ingen_genes:blocks/dino_nest"})
put(D + "/recipe/dino_nest.json", {"type": "minecraft:crafting_shaped", "category": "misc", "pattern": ["L L", "DDD"], "key": {"L": {"tag": "minecraft:leaves"}, "D": {"tag": "minecraft:dirt"}}, "result": {"id": "ingen_genes:dino_nest", "count": 1}})
put(D + "/tags/item/nest_cover.json", {"replace": False, "values": ["#minecraft:leaves", "minecraft:short_grass", "minecraft:tall_grass", "minecraft:fern", "minecraft:large_fern", "minecraft:hay_block", "minecraft:vine", "minecraft:moss_carpet", "minecraft:dead_bush"]})
put(R + "/data/minecraft/tags/block/mineable/shovel.json", {"replace": False, "values": ["ingen_genes:dino_nest"]})
TXT = {"pt_br": {"block": "Ninho de Dinossauro", "": "Ninho de terra para ovos de Maiassaura. Cubra com folhas, capim ou feno: as plantas apodrecem e aquecem os ovos.", ".step": "Agachado e de mão vazia: pega um ovo (e irrita a colônia)",
                 "wrong_egg": "Só ovos de quem faz ninho em colônia ficam aqui", "full": "O ninho está cheio", "empty": "Ninho vazio", "warm": "Ovos: %s · quente · %s%%", "cold": "Ovos: %s · frio, precisa de plantas · %s%%"},
       "en_us": {"block": "Dinosaur Nest", "": "An earth nest for Maiasaura eggs. Cover it with leaves, grass or hay: the rotting plants warm the eggs.", ".step": "Sneak with an empty hand: take an egg (and anger the colony)",
                 "wrong_egg": "Only eggs of colony nesters go in here", "full": "The nest is full", "empty": "Empty nest", "warm": "Eggs: %s · warm · %s%%", "cold": "Eggs: %s · cold, needs plants · %s%%"}}
for lang, t in TXT.items():
    p = f"{A}/lang/{lang}.json"; raw = open(p, newline="").read(); add = {"block.ingen_genes.dino_nest": t["block"], "item.ingen_genes.dino_nest": t["block"], "tooltip.ingen_genes.dino_nest": t[""], "tooltip.ingen_genes.dino_nest.step": t[".step"]}
    add |= {f"message.ingen_genes.nest.{k}": t[k] for k in ("wrong_egg", "full", "empty", "warm", "cold")}
    have = json.loads(raw); new = "".join(f",\n  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in add.items() if k not in have)
    i = raw.rstrip().rindex("}"); nl = "\r\n" if "\r\n" in raw else "\n"
    if new: open(p, "w", newline="").write(raw[:i].rstrip() + new.replace("\n", nl) + nl + raw[i:])
    json.load(open(p))
