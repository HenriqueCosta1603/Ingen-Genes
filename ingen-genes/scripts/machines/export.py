"""Leva os modelos do kit para o mod: python3 export.py <pasta com os .json/.png do kit>

Grava, para cada maquina:
  assets/ingen_genes/machines/<id>.json             modelo + animacoes (lido por client/machine/MachineModel)
  assets/ingen_genes/textures/entity/machine/*.png   textura e mascara de brilho
  assets/.../blockstates, models/block, models/item
e o MachineBodyData.java com tamanho, colisao e area de saida (servidor e cliente usam os mesmos numeros).
"""
import glob, json, math, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "../../common/src/main/resources/assets/ingen_genes")
JAVA = os.path.join(HERE, "../../common/src/main/java/com/ingen/ingengenes/block/machine/MachineBodyData.java")

# area clicavel da saida (px do modelo) e, quando o modelo nao mostra o resultado, onde o item aparece
OUT = dict(
    fossil_grinder=((-12, 2, -1, -1, 11, 9), None), fossil_cleaning_table=((-13, 13, -5, 2, 22, 5), None),
    fossil_catalog_table=((5, 13, -3, 15, 20, 6), None), amber_cutter=((-6, 13, -3, 6, 21, 5), None),
    dna_extractor=((2, 2, 1, 8, 10, 8), None), centrifuge=((-6, 5, -6, 6, 15, 7), (0, 11.5, 0)),
    dna_sequencer=((4, 4, 4, 14, 16, 9), None), dna_purifier=((1, 2, 0, 8, 8, 6), None),
    nucleotide_synthesizer=((-4, 2, 2, 4, 10, 8), None), gene_splicer=((-5, 13, -3, 5, 18, 6), None),
    hybrid_composer=((-7, 5, -6, 7, 26, 8), None), mutation_chamber=((-9, 5, -4, 9, 24, 9), (0, 12, 4)),
    genome_analyzer=((-5, 8, -3, 5, 22, 7), None), genetic_workbench=((-6, 13, -7, 6, 31, 7), None),
    race_generator=((-5, 8, -6, 5, 21, 8), (0, 23, 0)), embryo_calcifier=((-6, 8, -6, 6, 21, 6), None),
    cloning_tank=((-10, 9, -8, 10, 37, 9), None))
# ossos que so aparecem com conteudo: 1 = amostra ou resultado, 2 = entrada 1, 3 = entrada 2
COND = dict(
    fossil_grinder=dict(fossil=1), fossil_cleaning_table=dict(fossil=1), fossil_catalog_table=dict(fossil=1),
    amber_cutter=dict(half_l=1, half_r=1, mosquito=1), embryo_calcifier=dict(yolk=1), cloning_tank=dict(embryo=1),
    gene_splicer=dict(piece=1), genome_analyzer=dict(tube=1), genetic_workbench=dict(helix=1),
    hybrid_composer=dict(helix_0=2, helix_1=3, mix=1), mutation_chamber=dict(core=3))


def rot(r):
    a, b, c = [math.radians(v) for v in r]
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


def aabb(c):
    p = np.array(c["pivot"], float)
    R = rot(c["rot"])
    q = np.array([R @ (np.array([x, y, z]) - p) + p for x in (c["frm"][0], c["to"][0]) for y in (c["frm"][1], c["to"][1]) for z in (c["frm"][2], c["to"][2])])
    return q.min(0), q.max(0)


def shapes(d, cond):
    """por celula: caixas em fatias de 4 px de altura, juntando fatias iguais."""
    w, h = d["blocks"]
    hidden = {b["name"] for b in d["bones"] if b["name"] in cond or b["name"].startswith("item_")}
    boxes = [aabb(c) for c in d["cubes"] if c["bone"] not in hidden]
    out = []
    for dy in range(h):
        for dx in range(w):
            x0, y0 = -8 * w + 16 * dx, 16 * dy
            prev = None
            for s in range(4):
                a, b = y0 + 4 * s, y0 + 4 * s + 4
                hit = [(lo, hi) for lo, hi in boxes if hi[1] > a + .3 and lo[1] < b - .3 and hi[0] > x0 + .3 and lo[0] < x0 + 15.7]
                if not hit:
                    prev = None
                    continue
                lo = np.min([q[0] for q in hit], 0)
                hi = np.max([q[1] for q in hit], 0)
                r = [max(0, math.floor(lo[0] - x0 + .3)), 0, max(0, math.floor(lo[2] + 8 + .3)), min(16, math.ceil(hi[0] - x0 - .3)), 0, min(16, math.ceil(hi[2] + 8 - .3))]
                r[1], r[4] = 4 * s, max(4 * s + 1, min(4 * s + 4, math.ceil(hi[1] - y0 - .3)))
                if prev and prev[4] == r[1] and all(abs(prev[i] - r[i]) <= 1 for i in (0, 2, 3, 5)):
                    for i in (0, 2):
                        prev[i] = min(prev[i], r[i])
                    for i in (3, 5):
                        prev[i] = max(prev[i], r[i])
                    prev[4] = r[4]
                else:
                    prev = r
                    out.append((dx, dy, r))
    return out


def num(v):
    v = round(float(v), 3)
    return int(v) if v == int(v) else v


def main(src):
    os.makedirs(f"{RES}/machines", exist_ok=True)
    os.makedirs(f"{RES}/textures/entity/machine", exist_ok=True)
    rows = []
    for f in sorted(glob.glob(f"{src}/*.json")):
        d = json.load(open(f))
        i = d["id"]
        A = np.array(Image.open(f"{src}/{i}.png"))
        G = np.array(Image.open(f"{src}/{i}_glow.png"))
        cond = COND.get(i, {})
        cubes, seen = [], {}
        for c in d["cubes"]:
            k = seen[c["bone"]] = seen.get(c["bone"], -1) + 1
            tint = 0
            if c["bone"].startswith("item_"):  # ovo: cinza neutro, o jogo pinta com a cor da especie
                tint = 1 if k < 24 else 2
                for x, y, w, h in c["uv"].values():
                    p = A[y:y + h, x:x + w, :3].astype(float).mean(2)
                    A[y:y + h, x:x + w, :3] = np.clip(p / max(1, p.mean()) * 238, 0, 255)[..., None]
            glow = "".join(q for q, (x, y, w, h) in c["uv"].items() if G[y:y + h, x:x + w, 3].any())
            e = dict(b=c["bone"], f=[num(v) for v in c["frm"]], t=[num(v) for v in c["to"]], uv=c["uv"])
            if any(c["rot"]):
                e["r"], e["p"] = [num(v) for v in c["rot"]], [num(v) for v in c["pivot"]]
            if c["glass"]:
                e["glass"] = 1
            if glow:
                e["glow"] = glow
            if tint:
                e["tint"] = tint
            cubes.append(e)
        bones = []
        for b in d["bones"]:
            e = dict(n=b["name"], p=[num(v) for v in b["pivot"]])
            if b["parent"]:
                e["up"] = b["parent"]
            if any(b["rot"]):
                e["r"] = [num(v) for v in b["rot"]]
            if b["name"] in cond:
                e["if"] = cond[b["name"]]
            bones.append(e)
        an = {k: [dict(b=c["bone"], ch=c["ch"], v=[[num(x) for x in v] for v in c["v"]]) for c in cs] for k, cs in d["anims"].items()}
        top = max(aabb(c)[1][1] for c in d["cubes"])
        m = dict(size=d["size"], L=d["L"], w=d["blocks"][0], h=d["blocks"][1], top=num(top), bones=bones, cubes=cubes, emits=d["emits"], **an)
        o = OUT.get(i)
        if o and o[1]:
            m["item"] = o[1]
        json.dump(m, open(f"{RES}/machines/{i}.json", "w"), separators=(",", ":"))
        Image.fromarray(A).save(f"{RES}/textures/entity/machine/{i}.png")
        Image.fromarray(G).save(f"{RES}/textures/entity/machine/{i}_glow.png")
        json.dump({"variants": {"": {"model": f"ingen_genes:block/{i}"}}}, open(f"{RES}/blockstates/{i}.json", "w"), indent=2)
        wood = i in ("fossil_cleaning_table", "fossil_catalog_table", "sample_archive")
        json.dump({"textures": {"particle": "minecraft:block/spruce_planks" if wood else "minecraft:block/iron_block"}},
                  open(f"{RES}/models/block/{i}.json", "w"), indent=2)
        g = lambda r, t, s: {"rotation": r, "translation": t, "scale": [s] * 3}
        json.dump({"parent": "minecraft:builtin/entity", "gui_light": "side", "textures": {"particle": "minecraft:block/iron_block"}, "display": {
            "gui": g([20, 205, 0], [0, 0, 0], .92), "ground": g([0, 0, 0], [0, 3, 0], .4), "fixed": g([0, 180, 0], [0, 0, 0], .8),
            "thirdperson_righthand": g([70, 45, 0], [0, 2.5, 0], .45), "firstperson_righthand": g([0, 215, 0], [0, 1, 0], .5),
            "firstperson_lefthand": g([0, 215, 0], [0, 1, 0], .5)}}, open(f"{RES}/models/item/{i}.json", "w"), indent=2)
        cells = ";".join(f"{dx},{dy}," + ",".join(map(str, r)) for dx, dy, r in shapes(d, cond))
        rows.append(f'            "{i}|{d["blocks"][0]}|{d["blocks"][1]}|{",".join(map(str, o[0])) if o else ""}|{cells}"')
    json.dump({"variants": {"": {"model": "ingen_genes:block/machine_part"}}}, open(f"{RES}/blockstates/machine_part.json", "w"), indent=2)
    json.dump({"textures": {"particle": "minecraft:block/iron_block"}}, open(f"{RES}/models/block/machine_part.json", "w"), indent=2)
    os.makedirs(os.path.dirname(JAVA), exist_ok=True)
    open(JAVA, "w").write(
        "package com.ingen.ingengenes.block.machine;\n\n"
        "/** Generated by scripts/machines/export.py: id | width | height | output area (model px) | cell x, cell y, box (px)... */\n"
        "final class MachineBodyData {\n    private MachineBodyData() {}\n\n    static final String[] ROWS = {\n" + ",\n".join(rows) + "\n    };\n}\n")
    print(len(rows), "maquinas")


main(sys.argv[1])
