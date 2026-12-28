"""Tablet de campo (2.0.72): modelo do item, tela animada do item e a arte da tela, com as cores e o pintor das maquinas (kit.py).

Uso: python3 tablet.py   (grava direto em common/src/main/resources/assets/ingen_genes)
"""
import json, os
import numpy as np
from PIL import Image
from kit import Tex, hexs, ramp

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../common/src/main/resources/assets/ingen_genes")
rng = np.random.default_rng(72)
GLASS, LINE = (13, 27, 24), (18, 38, 33)
MINT, AMBER, RED, BLUE = (95, 208, 104), (240, 184, 64), (232, 87, 74), (79, 157, 240)


def paint(w, h, name, base=3.2, noise=.9, cell=3.0, hi=1.2, lo=1.2):
    return Tex(w, h, name, rng, base, noise, cell).edges(hi, lo).bake().rgb.astype(np.uint8)


# ------------------------------------------------------------------ tela (GUI)
W, H, RIM = 316, 212, 14


def rivet(a, x, y):
    b = ramp("brass")
    a[y:y + 3, x:x + 3] = b[1]
    a[y:y + 2, x:x + 2] = b[5]
    a[y, x] = b[6]


def bevel(a, x0, y0, x1, y1, name, base=3.0, hi=1.6, lo=1.6, noise=.8, cell=5):
    a[y0:y1, x0:x1] = paint(x1 - x0, y1 - y0, name, base, noise, cell, hi, lo)


def gui():
    img = np.zeros((256, 512, 4), np.uint8)
    a = np.zeros((H, W, 3), np.uint8)
    al = np.full((H, W), 255, np.uint8)
    bevel(a, 0, 0, W, H, "brass", 2.6)                       # aro de latao
    bevel(a, 3, 3, W - 3, H - 3, "enamel", 1.9, noise=.7)    # corpo de esmalte verde
    for x in range(26, W - 26, 24):
        rivet(a, x, 5), rivet(a, x, H - 8)
    for y in range(34, H - 30, 24):
        rivet(a, 5, y), rivet(a, W - 8, y)
    # cantoneiras de ferro
    for cx in (0, W - 22):
        for cy in (0, H - 22):
            bevel(a, cx, cy, cx + 22, cy + 22, "iron", 2.6, noise=.6)
            for dx, dy in ((3, 3), (16, 3), (3, 16), (16, 16)):
                rivet(a, cx + dx, cy + dy)
    # moldura de latao e vidro escuro, com linhas de varredura
    bevel(a, RIM - 3, RIM - 3, W - RIM + 3, H - RIM + 3, "brass", 3.2)
    a[RIM - 1:H - RIM + 1, RIM - 1:W - RIM + 1] = (6, 12, 11)
    a[RIM:H - RIM, RIM:W - RIM] = GLASS
    a[RIM:H - RIM:2, RIM:W - RIM] = LINE
    # faixa de perigo e luzes embaixo
    for x in range(118, 198):
        for y in range(H - 9, H - 4):
            a[y, x] = ramp("ochre")[4 if (x + y) // 5 % 2 else 0] if (x + y) // 5 % 2 else (28, 27, 32)
    for i, c in enumerate((MINT, AMBER, RED)):
        a[H - 9:H - 4, 40 + i * 10:46 + i * 10] = (10, 12, 12)
        a[H - 8:H - 5, 41 + i * 10:45 + i * 10] = c
    for y, x in ((0, 0), (0, 1), (1, 0)):                    # cantos arredondados
        for yy in (y, H - 1 - y):
            for xx in (x, W - 1 - x):
                al[yy, xx] = 0
    img[:H, :W, :3], img[:H, :W, 3] = a, al
    # icones 9x9, em fila a partir de (320, 0)
    for i, (rows, col) in enumerate(ICONS):
        stamp(img, 320 + (i % 16) * 10, (i // 16) * 10, rows, col)
    for i, (rows, col) in enumerate(FACES):
        stamp(img, 320 + i * 16, 32, rows, col)
    Image.fromarray(img).save(f"{RES}/textures/gui/tablet.png")


def stamp(img, x, y, rows, col):
    dark = tuple(int(c * .55) for c in col)
    lite = tuple(int(c + (255 - c) * .55) for c in col)
    for j, r in enumerate(rows.split("/")):
        for i, ch in enumerate(r):
            if ch in "#o+x":
                img[y + j, x + i] = (*{"#": col, "o": dark, "+": lite, "x": (12, 22, 20)}[ch], 255)


ICONS = [
    (".##...##./#++#.####/#+######/#########/o#######o/.o#####o./..o###o../...o#o.../....o....", RED),          # vida
    ("......##./.....#+##/....#++##/...##+###/..o#####./.oo###o../.+oo...../++......./.+.......", (201, 132, 82)),  # comida
    ("....#..../....#..../...###.../..##+##../.##+####./.#+####o./.######o./..####o../...oo....", BLUE),        # agua
    ("...###.../.###+##../.##++###./####+####/#xxxxxxx#/#########/.o#####o./.oo###oo./...ooo...", (232, 120, 60)),  # diversao
    (".##...##./.##...##./....#..../.#.###.#./##.###.##/##.###.##/...###.../...o.o.../...o.o...", (95, 208, 150)),  # grupo
    ("#..#..#../##.##.##./.#+.#+.#+/.##.##.##/..#..#..#/..#..#..#/...o..o../........./.........", (222, 90, 74)),   # garras
    ("....#..../...###.../..#####../.###+###./#########/..#o#o#../..#ooo#../..#ooo#../..#ooo#..", (150, 190, 120)),  # ambiente
    ("..####.../.######../##x##x##./########./########./#xxxxxx#./########./.######../..o..o...", (220, 220, 205)),  # ameaca
    ("..###..../.#...##../#..+..#../#.+++.#../#..+..#../.#...#.../..###.#../......##./.......##", (160, 220, 200)),  # perto
    ("########./#xxxxxx#./#x+++xx#./#xxxxxx#./#x++++x#./#xxxxxx#./#x+++xx#./########./.oooooo..", (205, 190, 150)),  # ficha
    ("....##.../...##..../..##...../.###...../.###...../.####..#./..######./...####../.........", (170, 170, 230)),  # sono
    ("......../.......#./......##./#....##../##..##.../.####..../..##...../......../........", MINT),            # certo
    ("......../.#....#./.##..##./..####../...##.../..####../.##..##./.#....#./........", RED),                     # falta
    ("....#..../..#.#.#../...###.../.#######./...###.../..#.#.#../....#..../........./.........", AMBER),          # sol
]
FACE = "...#######.../..#########../.###########./#############/###xx###xx###/###xx###xx###/#############/%s/.###########./..#########../...#######..."
FACES = [(FACE % m, c) for m, c in (
    ("#############/##x#######x##/###xxxxxxx###/####xxxxx####", MINT), ("#############/##x#######x##/###xxxxxxx###", (170, 215, 90)),
    ("#############/###xxxxxxx###/#############", AMBER), ("####xxxxx####/###x#####x###/##x#######x##", RED))]

# ------------------------------------------------------------------ item: cubos com 2 texels por pixel
T = 128
atlas = np.zeros((T, T, 4), np.uint8)
pen = [0, 0, 0]
elements = []


def place(rgb):
    h, w = rgb.shape[:2]
    if pen[0] + w > T:
        pen[0], pen[1], pen[2] = 0, pen[1] + pen[2], 0
    x, y = pen[0], pen[1]
    atlas[y:y + h, x:x + w, :3], atlas[y:y + h, x:x + w, 3] = rgb, 255
    pen[0] += w
    pen[2] = max(pen[2], h)
    return [round(v * 16 / T, 4) for v in (x, y, x + w, y + h)]


def box(a, b, mat, base=3.2, art=None, screen=False, lit=0):
    dx, dy, dz = (b[i] - a[i] for i in range(3))
    faces = {}
    for f, (w, h) in {"south": (dx, dy), "north": (dx, dy), "east": (dz, dy), "west": (dz, dy), "up": (dx, dz), "down": (dx, dz)}.items():
        if screen and f == "south":
            faces[f] = {"uv": [0, 0, 16, 16], "texture": "#screen"}
            continue
        w, h = max(1, round(w * 2)), max(1, round(h * 2))
        rgb = np.full((h, w, 3), mat, np.uint8) if isinstance(mat, tuple) else paint(w, h, mat, base + (.6 if f == "up" else 0))
        if art and f in ("south", "north"):
            art(rgb)
        faces[f] = {"uv": place(rgb), "texture": "#body"}
    elements.append({"from": list(a), "to": list(b), "faces": faces})


def rivets(rgb):
    h, w = rgb.shape[:2]
    for x in (1, w - 2):
        rgb[h // 2, x] = ramp("brass")[6]


def vents(rgb):
    h, w = rgb.shape[:2]
    for y in range(3, h - 3, 3):
        rgb[y, 3:w - 3] = ramp("enamel")[0]


def item():
    box((2.6, .6, 7), (13.4, 15.4, 8.6), "enamel", 2.6, vents)
    box((2, 14, 6.6), (14, 16, 9.4), "brass", 3.2, rivets)
    box((2, 0, 6.6), (14, 1.4, 9.4), "brass", 3.2, rivets)
    box((2, 1.4, 6.8), (3.5, 14, 9.2), "brass", 3)
    box((12.5, 1.4, 6.8), (14, 14, 9.2), "brass", 3)
    for x in (1.5, 12):                                       # cantoneiras de ferro
        for y in (-.5, 14):
            box((x, y, 6.4), (x + 2.5, y + 2.5, 9.6), "iron", 3)
    box((3.5, 5, 8.6), (12.5, 14, 8.8), (10, 20, 18), screen=True)
    box((3.5, 1.4, 8.6), (12.5, 5, 9.1), "iron", 2.6)         # painel
    for i, c in enumerate((MINT, AMBER, BLUE)):
        box((4.2 + 1.6 * i, 2.6, 9.1), (5.2 + 1.6 * i, 3.6, 9.5), c)
    box((9.4, 2, 9.1), (11.6, 4.2, 10), "red", 3.4)           # botao giratorio
    box((10.2, 2.8, 10), (10.8, 4.2, 10.3), "bone", 5)
    box((11.6, 16, 7.4), (12.4, 19.4, 8.2), "steel", 3)       # antena
    box((11.3, 19.4, 7.1), (12.7, 20.8, 8.5), "red", 4)
    box((5, 3, 6), (11, 9.6, 7), "brass", 2.6)                # bateria de ambar atras
    box((5.8, 3.8, 5.6), (10.2, 8.8, 6), "d98a24", 4)
    Image.fromarray(atlas).save(f"{RES}/textures/item/dino_tablet.png")
    show = lambda r, t, s: {"rotation": r, "translation": t, "scale": [s] * 3}
    model = {"gui_light": "front", "textures": {"body": "ingen_genes:item/dino_tablet", "screen": "ingen_genes:item/dino_tablet_screen", "particle": "ingen_genes:item/dino_tablet"},
             "elements": elements,
             "display": {"gui": show([12, -24, 0], [0, -1.4, 0], .8), "ground": show([0, 0, 0], [0, 2, 0], .5), "fixed": show([0, 180, 0], [0, -1, 0], .8),
                         "thirdperson_righthand": show([70, 180, 0], [0, 3, -1.5], .55), "thirdperson_lefthand": show([70, 180, 0], [0, 3, -1.5], .55),
                         "firstperson_righthand": show([-12, -14, 0], [-2.5, 4.6, 0], .5), "firstperson_lefthand": show([-12, 14, 0], [-2.5, 4.6, 0], .5)}}
    json.dump(model, open(f"{RES}/models/item/dino_tablet.json", "w"), indent=1)


def screen():
    """Raptor de perfil em cima, batimento correndo embaixo."""
    raptor = ["..........####..", ".........##x####", ".........#######", "#.......####....", "##....#####.....", ".##########.....", "..#######.#.....", "....##.##.......", "....#...##......", "....##...#......"]
    beat = [0, 0, 0, -1, 0, 0, 1, -3, 3, 0, 0, -1, -1, 0, 0, 0]
    n = 16
    out = np.zeros((16 * n, 16, 4), np.uint8)
    out[..., 3] = 255
    for k in range(n):
        f = out[16 * k:16 * k + 16]
        f[..., :3] = GLASS
        f[::2, :, :3] = LINE
        for j, r in enumerate(raptor):
            for i, ch in enumerate(r):
                if ch == "#":
                    f[j, i, :3] = (74, 178, 120)
        for x in range(16):
            age = (k - x) % n
            f[12 + beat[x] if beat[x] < 3 else 14, x, :3] = [int(c * max(.25, 1 - age / 14)) for c in (240, 200, 90)]
    Image.fromarray(out).save(f"{RES}/textures/item/dino_tablet_screen.png")
    json.dump({"animation": {"frametime": 2}}, open(f"{RES}/textures/item/dino_tablet_screen.png.mcmeta", "w"))


gui()
item()
screen()
