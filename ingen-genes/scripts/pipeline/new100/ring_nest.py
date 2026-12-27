"""Block of the Gigantoraptor nest, three blocks across: textures, models, blockstate, loot, recipe, tags, texts. Run from the project root.
Rings of giant eggs (Macroelongatoolithus) are 1.9 to 3.3 m across, the empty middle 1.1 to 2.4 m, the eggs up to 61 cm long and in pairs."""
import json, os, random
from PIL import Image
R = "common/src/main/resources"; A = R + "/assets/ingen_genes"; D = R + "/data/ingen_genes"


def put(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(obj, open(path, "w"), indent=2, ensure_ascii=False)


# blue green like the eggs of the oviraptorid Heyuannia, darker ridges along the shell
r = random.Random(66); EG = [(112, 142, 134), (126, 156, 147), (140, 168, 158)]; egg = Image.new("RGB", (16, 16))
for y in range(16):
    for x in range(16):
        c = EG[r.choices(range(3), (2, 5, 3))[0]]
        if x % 4 == 1 and r.random() < .55: c = (90, 118, 112)
        if r.random() < .05: c = (74, 92, 90)
        egg.putpixel((x, y), c)
egg.save(f"{A}/textures/block/ring_egg.png")
TX = {"particle": "ingen_genes:block/nest_soil", "soil": "ingen_genes:block/nest_soil", "plants": "ingen_genes:block/nest_plants", "egg": "ingen_genes:block/ring_egg"}


def box(x0, y0, z0, x1, y1, z1, t, ang=None, off=0):
    w, h, d = min(16, x1 - x0), min(16, y1 - y0), min(16, z1 - z0)
    def uv(a, b):
        u, v = off % max(1, 17 - int(a + .99)), (off * 3) % max(1, 17 - int(b + .99)); return [u, v, round(u + a, 2), round(v + b, 2)]
    e = {"from": [round(v, 2) for v in (x0, y0, z0)], "to": [round(v, 2) for v in (x1, y1, z1)], "faces": {f: {"uv": uv(*s), "texture": "#" + t} for f, s in
         dict(north=(w, h), south=(w, h), east=(d, h), west=(d, h), up=(w, d), down=(w, d)).items()}}
    if ang: e["rotation"] = {"origin": [8, 0, 8], "axis": "y", "angle": ang}
    return e


def ring(half, r0, r1, y1, off):
    """eight sides round the middle, each a little lower than the last, so that no faces coincide"""
    out = []
    for k, ang in enumerate((None, 45)):
        y = y1 - .16 * k
        out += [box(8 - half, 0, 8 + r0, 8 + half, y, 8 + r1, "soil", ang, off + k), box(8 - half, 0, 8 - r1, 8 + half, y, 8 - r0, "soil", ang, off + k + 2),
                box(8 + r0, 0, 8 - half, 8 + r1, y - .08, 8 + half, "soil", ang, off + k + 4), box(8 - r1, 0, 8 - half, 8 - r0, y - .08, 8 + half, "soil", ang, off + k + 6)]
    return out


base = [box(0, 0, 0, 16, 2, 16, "soil", None, 0), box(0, 0, 0, 16, 1.9, 16, "soil", 45, 5)] + ring(4.6, 7.5, 12.5, 1.6, 1) + ring(8.2, 12, 20.4, 1.0, 3) + ring(9.5, 20, 23.6, 3.2, 5) + ring(8.2, 19, 20.6, 2.1, 8)
q = random.Random(5)
for i in range(9):  # stalks on the rim
    a, l = q.choice((0, 1, 2, 3)), q.uniform(5, 9); u, v = q.uniform(-1, 9), q.uniform(20.6, 22.4); y = 3.0 + .07 * i
    x0, z0, x1, z1 = (u, 8 + v, u + l, 9 + v) if a == 0 else (u, 7 - v, u + l, 8 - v) if a == 1 else (8 + v, u, 9 + v, u + l) if a == 2 else (7 - v, u, 8 - v, u + l)
    base.append(box(x0, y, z0, x1, y + .5, z1, "plants", q.choice((None, 45)), i))
DISP = {"gui": {"rotation": [30, 225, 0], "translation": [0, 2, 0], "scale": [.3, .3, .3]}, "ground": {"translation": [0, 3, 0], "scale": [.16, .16, .16]}, "fixed": {"scale": [.3, .3, .3]},
        "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [.18, .18, .18]}, "firstperson_righthand": {"rotation": [0, 45, 0], "scale": [.2, .2, .2]}}


def model(name, el, **k): put(f"{A}/models/block/{name}.json", {"parent": "minecraft:block/block", "ambientocclusion": False, "textures": TX, "elements": el, **k})


def shell(side, d, ang, off):
    """one long egg, pointing outwards; d: 0 south, 1 west, 2 north, 3 east, each of them turned by ang"""
    out = []
    for w, h, a, b in ((3.5, 3.3, 14.2, 18.6), (2.7, 3.7, 14.0, 18.8), (3.0, 2.8, 13.1, 19.7), (2.2, 2.0, 12.3, 20.5), (1.2, 1.1, 11.9, 20.9)):
        c = side * 1.95; m = 2.9; p, s = (c - w / 2, c + w / 2), (a, b)
        x0, x1, z0, z1 = (8 + p[0], 8 + p[1], 8 + a, 8 + b) if d == 0 else (8 - b, 8 - a, 8 + p[0], 8 + p[1]) if d == 1 else (8 - p[1], 8 - p[0], 8 - b, 8 - a) if d == 2 else (8 + a, 8 + b, 8 - p[1], 8 - p[0])
        out.append(box(x0, m - h / 2, z0, x1, m + h / 2, z1, "egg", ang, off)); off += 3
    return out


model("ring_nest", base, display=DISP)
# she turns an eighth of a circle between the pairs
PAIRS = [(0, None), (0, 45), (3, None), (3, 45), (2, None), (2, 45), (1, None), (1, 45)]
for i in range(16):
    d, ang = PAIRS[i // 2]; model(f"ring_nest_egg{i + 1}", shell(-1 if i % 2 else 1, d, ang, i))
M = lambda n: {"model": "ingen_genes:block/" + n}                                                                                      # noqa: E731
put(A + "/blockstates/ring_nest.json", {"multipart": [{"apply": M("ring_nest")}] + [{"when": {"eggs": "|".join(str(k) for k in range(i, 17))}, "apply": M(f"ring_nest_egg{i}")} for i in range(1, 17)]})
put(A + "/models/item/ring_nest.json", {"parent": "ingen_genes:block/ring_nest"})
put(D + "/loot_table/blocks/ring_nest.json", {"type": "minecraft:block", "pools": [{"bonus_rolls": 0.0, "rolls": 1.0, "entries": [{"type": "minecraft:item", "name": "ingen_genes:ring_nest"}],
    "conditions": [{"condition": "minecraft:survives_explosion"}]}], "random_sequence": "ingen_genes:blocks/ring_nest"})
put(D + "/recipe/ring_nest.json", {"type": "minecraft:crafting_shaped", "category": "misc", "pattern": ["DDD", "DFD", "DDD"],
    "key": {"D": {"tag": "minecraft:dirt"}, "F": {"item": "minecraft:feather"}}, "result": {"id": "ingen_genes:ring_nest", "count": 1}})
p = R + "/data/minecraft/tags/block/mineable/shovel.json"; t = json.load(open(p))
if "ingen_genes:ring_nest" not in t["values"]: t["values"].append("ingen_genes:ring_nest"); put(p, t)
TXT = {"pt_br": {"block": "Ninho em Anel", "": "Ninho para ovos de Gigantoraptor, com 3 blocos de largura. Não usa plantas: os ovos só crescem com um adulto sentado no meio.",
                 ".step": "Agachado e de mão vazia: pega um ovo (e irrita os adultos)", "wrong_egg_ring": "Só ovos de quem choca sentado ficam aqui", "cold_ring": "Ovos: %s · frio, precisa de um adulto em cima · %s%%"},
       "en_us": {"block": "Ring Nest", "": "A nest for Gigantoraptor eggs, 3 blocks wide. Plants do not help: the eggs grow only with an adult sitting in the middle.",
                 ".step": "Sneak with an empty hand: take an egg (and anger the adults)", "wrong_egg_ring": "Only eggs of animals that sit on them go in here", "cold_ring": "Eggs: %s · cold, needs an adult on top · %s%%"}}
for lang, t in TXT.items():
    p = f"{A}/lang/{lang}.json"; raw = open(p, newline="").read(); add = {"block.ingen_genes.ring_nest": t["block"], "item.ingen_genes.ring_nest": t["block"], "tooltip.ingen_genes.ring_nest": t[""], "tooltip.ingen_genes.ring_nest.step": t[".step"]}
    add |= {f"message.ingen_genes.nest.{k}": t[k] for k in ("wrong_egg_ring", "cold_ring")}
    have = json.loads(raw); new = "".join(f",\n  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in add.items() if k not in have)
    i = raw.rstrip().rindex("}"); nl = "\r\n" if "\r\n" in raw else "\n"
    if new: open(p, "w", newline="").write(raw[:i].rstrip() + new.replace("\n", nl) + nl + raw[i:])
    json.load(open(p))
