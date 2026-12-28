"""Tablet de campo e livro-guia (2.0.73): modelos 3D dos dois itens, tela animada do tablet e a arte da tela dele, com as
cores e o pintor das maquinas (kit.py). Sem verde no tablet, a pedido do Henrique; o livro mantem as cores do desenho antigo.

Uso: python3 tablet.py   (grava direto em common/src/main/resources/assets/ingen_genes)
"""
import json, os
import numpy as np
from PIL import Image
from kit import Tex, hexs, ramp

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../common/src/main/resources/assets/ingen_genes")
rng = np.random.default_rng(72)
GLASS, LINE = (25, 19, 14), (32, 24, 17)
GOLD, ORANGE, RED, BLUE = (255, 215, 94), (240, 138, 48), (224, 72, 56), (79, 157, 240)


def paint(w, h, name, base=3.2, noise=.9, cell=3.0, hi=1.2, lo=1.2):
    return Tex(w, h, name, rng, base, noise, cell).edges(hi, lo).bake().rgb.astype(np.uint8)


# ------------------------------------------------------------------ tela (GUI)
W, H, RIM = 316, 212, 14


def bevel(a, x0, y0, x1, y1, name, base=3.0, hi=1.6, lo=1.6, noise=.8, cell=5):
    a[y0:y1, x0:x1] = paint(x1 - x0, y1 - y0, name, base, noise, cell, hi, lo)


def gui():
    img = np.zeros((256, 512, 4), np.uint8)
    a = np.zeros((H, W, 3), np.uint8)
    al = np.full((H, W), 255, np.uint8)
    bevel(a, 0, 0, W, H, "ochre", 3.0, 1.8, 2.0, .2, 7)       # corpo pintado, liso, como o britador
    bevel(a, 5, 5, W - 5, H - 5, "ochre", 3.0, 0, 0, .2, 7)
    bevel(a, RIM - 4, RIM - 4, W - RIM + 4, H - RIM + 4, "iron", 2.0, .8, 1.4, .4)  # assento de ferro da tela
    a[RIM - 1:H - RIM + 1, RIM - 1:W - RIM + 1] = (10, 8, 7)
    a[RIM:H - RIM, RIM:W - RIM] = GLASS
    a[RIM:H - RIM:2, RIM:W - RIM] = LINE
    for y in range(6):                                       # cantos arredondados
        cut = (6, 4, 3, 2, 1, 1)[y]
        for yy in (y, H - 1 - y):
            al[yy, :cut] = al[yy, W - cut:] = 0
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
                img[y + j, x + i] = (*{"#": col, "o": dark, "+": lite, "x": (20, 14, 10)}[ch], 255)


ICONS = [
    (".##...##./#++#.####/#+######/#########/o#######o/.o#####o./..o###o../...o#o.../....o....", RED),          # vida
    ("......##./.....#+##/....#++##/...##+###/..o#####./.oo###o../.+oo...../++......./.+.......", (201, 132, 82)),  # comida
    ("....#..../....#..../...###.../..##+##../.##+####./.#+####o./.######o./..####o../...oo....", BLUE),        # agua
    ("...###.../.###+##../.##++###./####+####/#xxxxxxx#/#########/.o#####o./.oo###oo./...ooo...", (232, 120, 60)),  # diversao
    (".##...##./.##...##./....#..../.#.###.#./##.###.##/##.###.##/...###.../...o.o.../...o.o...", (214, 178, 128)),  # grupo
    ("#..#..#../##.##.##./.#+.#+.#+/.##.##.##/..#..#..#/..#..#..#/...o..o../........./.........", (222, 90, 74)),   # garras
    ("....#..../...###.../..#####../.###+###./#########/..#o#o#../..#ooo#../..#ooo#../..#ooo#..", (205, 140, 78)),  # ambiente
    ("..####.../.######../##x##x##./########./########./#xxxxxx#./########./.######../..o..o...", (220, 220, 205)),  # ameaca
    ("..###..../.#...##../#..+..#../#.+++.#../#..+..#../.#...#.../..###.#../......##./.......##", (226, 208, 172)),  # perto
    ("########./#xxxxxx#./#x+++xx#./#xxxxxx#./#x++++x#./#xxxxxx#./#x+++xx#./########./.oooooo..", (205, 190, 150)),  # ficha
    ("....##.../...##..../..##...../.###...../.###...../.####..#./..######./...####../.........", (170, 170, 230)),  # sono
    ("......../.......#./......##./#....##../##..##.../.####..../..##...../......../........", GOLD),            # certo
    ("......../.#....#./.##..##./..####../...##.../..####../.##..##./.#....#./........", RED),                     # falta
    ("....#..../..#.#.#../...###.../.#######./...###.../..#.#.#../....#..../........./.........", GOLD),           # sol
]
FACE = "...#######.../..#########../.###########./#############/###xx###xx###/###xx###xx###/#############/%s/.###########./..#########../...#######..."
FACES = [(FACE % m, c) for m, c in (
    ("#############/##x#######x##/###xxxxxxx###/####xxxxx####", GOLD), ("#############/##x#######x##/###xxxxxxx###", (236, 214, 150)),
    ("#############/###xxxxxxx###/#############", ORANGE), ("####xxxxx####/###x#####x###/##x#######x##", RED))]

# ------------------------------------------------------------------ itens: cubos com 2 texels por pixel
def solid(w, h, c):
    return np.full((h, w, 3), c, np.uint8)


def show(r, t, s):
    return {"rotation": r, "translation": t, "scale": [s] * 3}


class Item:
    """Junta caixas e as faces delas num atlas so; a frente do item e a face sul."""

    def __init__(self, name, size=128):
        self.name, self.size = name, size
        self.atlas = np.zeros((size, size, 4), np.uint8)
        self.x = self.y = self.row = 0
        self.elements = []

    def place(self, rgb):
        h, w = rgb.shape[:2]
        if self.x + w > self.size:
            self.x, self.y, self.row = 0, self.y + self.row, 0
        x, y = self.x, self.y
        assert y + h <= self.size, "atlas cheio"
        self.atlas[y:y + h, x:x + w, :3], self.atlas[y:y + h, x:x + w, 3] = rgb, 255
        self.x += w
        self.row = max(self.row, h)
        return [round(v * 16 / self.size, 4) for v in (x, y, x + w, y + h)]

    def box(self, a, b, mat, base=3.2, faces=None, noise=.7):
        """faces: pintor proprio por face, (w, h) -> rgb, ou uma face ja pronta do json."""
        dx, dy, dz = (b[i] - a[i] for i in range(3))
        out = {}
        for f, (w, h) in {"south": (dx, dy), "north": (dx, dy), "east": (dz, dy), "west": (dz, dy), "up": (dx, dz), "down": (dx, dz)}.items():
            own = (faces or {}).get(f)
            if isinstance(own, dict):
                out[f] = own
                continue
            w, h = max(1, round(w * 2)), max(1, round(h * 2))
            rgb = own(w, h) if own else solid(w, h, mat) if isinstance(mat, tuple) else paint(w, h, mat, base + (.6 if f == "up" else 0), noise)
            out[f] = {"uv": self.place(rgb), "texture": "#body"}
        self.elements.append({"from": list(a), "to": list(b), "faces": out})

    def save(self, texture, display, **textures):
        Image.fromarray(self.atlas).save(f"{RES}/textures/item/{texture}.png")
        body = f"ingen_genes:item/{texture}"
        json.dump({"gui_light": "front", "textures": {"body": body, "particle": body, **textures}, "elements": self.elements, "display": display},
                  open(f"{RES}/models/item/{self.name}.json", "w"), indent=1)


def tablet():
    """Deitado, para segurar com as duas maos: corpo ocre de cantos redondos, punhos de borracha, tela funda e um botao."""
    t = Item("dino_tablet")
    t.box((1, 2, 6.7), (15, 14, 9.1), "ochre", 3.3)
    t.box((.2, 2.8, 6.8), (15.8, 13.2, 9), "ochre", 3.1)
    for x in (-.3, 14.7):                                     # punhos
        t.box((x, 4.4, 6.4), (x + 1.6, 11.6, 9.5), "rubber", 3.4)
    # aro de ferro em volta da tela, mais alto que ela
    t.box((1.9, 12.75, 9), (14.1, 13.4, 9.7), "iron", 3.4)
    t.box((1.9, 3.85, 9), (14.1, 4.5, 9.7), "iron", 3)
    t.box((1.9, 4.5, 9), (2.5, 12.75, 9.7), "iron", 3.2)
    t.box((13.5, 4.5, 9), (14.1, 12.75, 9.7), "iron", 3.2)
    t.box((2.5, 4.5, 9), (13.5, 12.75, 9.2), GLASS, faces={"south": {"uv": [0, 0, 16, 12], "texture": "#screen"}})
    t.box((11.2, 2.3, 9), (12.9, 3.6, 9.9), "red", 4)         # botao
    t.box((3.1, 2.6, 9), (6.3, 3.3, 9.3), "brass", 4)         # plaqueta
    t.box((3.2, 4, 6.1), (12.8, 12, 6.8), "iron", 3)          # tampa de tras
    t.box((6, 6, 5.8), (10, 10, 6.2), "brass", 3.6)
    t.save("dino_tablet", {
        "gui": show([14, -22, 0], [0, .1, 0], .93), "ground": show([0, 0, 0], [0, 2, 0], .5), "fixed": show([0, 180, 0], [0, 0, 0], .95),
        "thirdperson_righthand": show([70, 180, 0], [0, 3, -1.5], .55), "thirdperson_lefthand": show([70, 180, 0], [0, 3, -1.5], .55),
        "firstperson_righthand": show([-8, -10, 0], [-2.2, 4.2, 0], .55), "firstperson_lefthand": show([-8, 10, 0], [-2.2, 4.2, 0], .55)},
        screen="ingen_genes:item/dino_tablet_screen")


RAPTOR = """
......................#######...
.....................###.#####..
.....................##########.
.....................#########..
.....................####.......
....................####........
#..................#####........
##..............########........
.###.........###########........
..####....###############.......
....#####################.......
......################.##.......
........#############...#.......
..........####..####............
..........###....###............
...........##.....##............
...........#.....##.............
...........##....###............
""".split()


def screen():
    """Raptor de perfil em ambar, batimento correndo embaixo. Quadro de 32x32 (o modelo usa as 24 linhas de cima)."""
    beat = [0] * 6 + [-1, 0, 0, 1, -3, 2, 0, 0, -1, -1] + [0] * 16
    n = 16
    out = np.zeros((32 * n, 32, 4), np.uint8)
    out[..., 3] = 255
    for k in range(n):
        f = out[32 * k:32 * k + 32]
        f[..., :3] = GLASS
        f[::2, :, :3] = LINE
        for j, r in enumerate(RAPTOR):
            for i, ch in enumerate(r):
                if ch == "#":
                    f[j + 1, i, :3] = (244, 178, 72) if j % 2 else (226, 156, 56)
        for x in range(32):
            age = (2 * k - x) % 32
            f[21 + beat[x], x, :3] = [int(c * max(.3, 1 - age / 28)) for c in (240, 110, 70)]
    Image.fromarray(out).save(f"{RES}/textures/item/dino_tablet_screen.png")
    json.dump({"animation": {"frametime": 2}}, open(f"{RES}/textures/item/dino_tablet_screen.png.mcmeta", "w"))


def book():
    """O livro-guia: o mesmo desenho do icone antigo (textures/item/ingen_field_guide.png), agora com volume."""
    old = np.array(Image.open(f"{RES}/textures/item/ingen_field_guide.png").convert("RGBA"))
    cover = old[1:15, 3:14, :3].copy()
    gold = lambda c: int(c[0]) > 150
    for y in range(14):                                       # tira o relevo e as folhas pintadas: agora sao caixas
        for x in range(11):
            if gold(cover[y, x]):
                cover[y, x] = cover[y if y not in (0, 13) else 6, 9] if not gold(cover[y, 9]) else cover[6, 9]
    cover[1:13, 10] = cover[1:13, 9]
    cover[13] = cover[0]
    front = lambda w, h: np.asarray(Image.fromarray(cover).resize((w, h), 0))
    dark = tuple(int(v) for v in cover[0, 0])
    side = lambda w, h: solid(w, h, dark)
    leaf = tuple(int(v) for v in old[5, 13, :3])

    def leaves(w, h):
        a = solid(w, h, leaf)
        (a[1::2] if w > h else a[:, 1::2])[...] = [int(c * .88) for c in leaf]
        return a

    b = Item("ingen_field_guide")
    edge = {f: side for f in ("east", "west", "up", "down")}
    back = lambda w, h: front(w, h)[:, ::-1]
    b.box((3, 1, 6.3), (14, 15, 6.9), dark, faces={**edge, "north": back, "south": side})
    b.box((3, 1, 9.1), (14, 15, 9.7), dark, faces={**edge, "south": front, "north": side})
    b.box((2.5, 1, 6.5), (3.1, 15, 9.5), dark)                # lombada
    b.box((3.1, 1.5, 6.9), (13.5, 14.5, 9.1), leaf, faces={f: leaves for f in ("east", "up", "down")})
    lit, dim = tuple(int(v) for v in old[8, 8, :3]), tuple(int(v) for v in old[12, 8, :3])
    for x, y, w, h, c in ((8, 3, 1, 2, lit), (6, 4, 1, 2, lit), (10, 4, 1, 2, lit), (7, 7, 3, 4, lit), (10, 8, 1, 1, lit), (6, 12, 5, 1, dim)):
        b.box((x, 16 - y - h, 9.7), (x + w, 16 - y, 10), c)
    b.save("ingen_field_guide_3d", {
        "gui": show([14, -28, 0], [-.3, 0, 0], 1), "ground": show([0, 0, 0], [0, 2, 0], .5), "fixed": show([0, 180, 0], [0, 0, 0], 1),
        "thirdperson_righthand": show([70, 180, 0], [0, 3, -1.5], .55), "thirdperson_lefthand": show([70, 180, 0], [0, 3, -1.5], .55),
        "firstperson_righthand": show([-8, -14, 0], [-1.5, 4.2, 0], .48), "firstperson_lefthand": show([-8, 14, 0], [-1.5, 4.2, 0], .48)})


gui()
tablet()
screen()
book()
