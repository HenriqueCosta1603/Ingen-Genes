"""Maquinas de campo: Mesa de Limpeza, Mesa de Catalogacao e Cortador de Ambar (madeira, ferro, lona)."""
import math, sys
from kit import *

sin, cos, TAU = math.sin, math.cos, 2 * math.pi


def limpeza():
    m = Model("fossil_cleaning_table", 21, 4.0, (2, 1))
    B = m.box
    m.bone("root", (0, 0, 0))
    m.bone("fossil", (-5.5, 15, 0), "root")
    for k, p in enumerate(((-9.5, 17, -1.5), (-6, 18, 1.5), (-2.5, 17, -1), (-5.5, 18, -2.5), (-10, 16, 2.5), (-1.5, 16, 2.5))):
        m.bone(f"rock_{k}", p, "fossil")
    m.bone("brush", (-6, 20, 3), "root")
    m.bone("stream", (10.2, 20.6, 1), "root")
    m.bone("lens", (-15, 27, -6), "root")
    # bancada
    for x in (-15.5, 12.9):
        for z in (-7.5, 4.9):
            B("root", (x, 0, z), (x + 2.6, 12, z + 2.6), "wood")
    B("root", (-13, 3, -6.6), (13, 4.4, 6.6), "wood")
    B("root", (-13, 9, 5.6), (13, 11.8, 6.8), "wood")
    B("root", (-16, 12, -8), (16, 14, 8), "wood")
    B("root", (-16, 14, -8), (16, 16.2, -6.8), "wood")
    # embaixo: caixote com jaqueta de gesso, balde e rolo de lona
    B("root", (-11.5, 4.4, -4.5), (-3.5, 9.4, 4), "wood", art={"f": lambda t: [t.rect(0, 2, t.w, 1, "2a1a10")]})
    B("root", (-10.6, 9.4, -3.6), (-4.4, 10.6, 3), "bone")
    m.ring("root", 3.6, .5, 3.4, 4.4, 9.6, .8, "steel")
    m.cyl("root", 3.6, .5, 2.7, 4.4, 8.6, "liq:3f7fae")
    B("root", (8, 4.4, -5), (11.4, 7.6, 5), "m:a89a72"); B("root", (7.8, 4.3, -2.6), (11.6, 7.8, -1.6), "red"); B("root", (7.8, 4.3, 1.8), (11.6, 7.8, 2.8), "red")
    # bandeja de areia
    B("root", (-14.6, 14, -5.8), (3.6, 15, 6.2), "m:cfae74")
    for a, b in (((-15.2, 14, 5.4), (4.2, 16.4, 6.8)), ((-15.2, 14, -6.4), (4.2, 16.4, -5.2)), ((-15.2, 14, -5.2), (-14, 16.4, 5.4)), ((3, 14, -5.2), (4.2, 16.4, 5.4))):
        B("root", a, b, "wood")
    for p in ((-13, 14.8, 3.4, 2.2), (.4, 14.8, -4, 2), (-12.6, 14.8, -4.6, 1.6)):
        B("root", p[:3], (p[0] + p[3], p[1] + .8, p[2] + 1.6), "m:b9965c", rot=(0, 20, 0))
    # cranio de raptor saindo da laje
    B("fossil", (-12, 14.8, -3.6), (1, 16, 3.8), "stone", rot=(0, 4, 0))
    B("fossil", (-6, 15.8, -2.2), (-1, 19.4, 2.2), "bone")
    B("fossil", (-10.6, 15.8, -1.5), (-6, 18.2, 1.5), "bone")
    B("fossil", (-4.4, 17.2, 1.7), (-2.6, 18.8, 2.35), "rubber"); B("fossil", (-7.8, 16.8, 1.1), (-6.6, 17.7, 1.65), "rubber")
    B("fossil", (-6.2, 19.2, -1.8), (-3, 20, 1.8), "bone")
    for k in range(5):
        B("fossil", (-10.3 + k * 1.1, 15.2, 1.4), (-9.7 + k * 1.1, 16.2, 1.9), "m:f6efdc")
    B("fossil", (-1, 16, -1), (1.4, 17.4, 1), "bone")
    rk = [((-12, 15.6, -3), (-7, 19.2, 2.4)), ((-8.4, 16, .4), (-3.4, 20.8, 3.6)), ((-4, 15.6, -3.2), (1.6, 19.8, 1.6)),
          ((-8.6, 16.6, -3.8), (-2.6, 21, -.2)), ((-12.4, 15.4, 1), (-7.6, 17.6, 4.2)), ((-3.8, 15.4, 1), (1.4, 17.8, 4.2))]
    for k, (a, b) in enumerate(rk):
        B(f"rock_{k}", a, b, "stone", rot=((k * 13) % 9 - 4, (k * 37) % 40 - 20, (k * 23) % 14 - 7))
    # pincel
    B("brush", (-6.7, 16.6, 2.3), (-5.3, 18.8, 3.7), "m:d8b878", rot=(28, 0, 0), pivot=(-6, 20, 3))
    B("brush", (-6.8, 18.8, 2.2), (-5.2, 20, 3.8), "brass", rot=(28, 0, 0), pivot=(-6, 20, 3))
    B("brush", (-6.45, 20, 2.55), (-5.55, 27, 3.45), "red", rot=(28, 0, 0), pivot=(-6, 20, 3))
    # pia de pedra com torneira
    B("root", (5.4, 13.8, -5.6), (15, 14.4, 6.4), "stone")
    for a, b in (((5.2, 14, 5), (15.4, 17.4, 6.8)), ((5.2, 14, -5.8), (15.4, 17.4, -4.2)), ((5.2, 14, -4.2), (6.8, 17.4, 5)), ((13.8, 14, -4.2), (15.4, 17.4, 5))):
        B("root", a, b, "stone")
    B("root", (6.8, 14.4, -4.2), (13.8, 15.6, 5), "liq:4a90b8")
    m.pipe("root", [(10.2, 14, -7), (10.2, 23, -7), (10.2, 23, 1), (10.2, 21.4, 1)], 1.4, "brass")
    B("root", (9, 20.6, .0), (11.4, 21.8, 2.2), "brass")
    B("root", (9.7, 23.6, -4), (10.7, 25, -3), "brass"); B("root", (8.2, 25, -4), (12.2, 25.8, -3), "red")
    B("stream", (9.75, 15.4, .55), (10.65, 20.6, 1.45), "liq:7cc0e0")
    # lupa e luminaria de braco
    B("root", (-15.8, 14, -7.6), (-13.8, 17, -5.6), "iron")
    m.pipe("root", [(-14.8, 16, -6.6), (-14.8, 25, -6.6)], 1.1, "brass")
    m.bones[-1]["pivot"] = [-14.8, 25, -6.6]
    B("lens", (-15.7, 24.1, -7.5), (-13.9, 25.9, -5.7), "iron")
    m.pipe("lens", [(-14.8, 25, -6.6), (-10.4, 28, -1.5)], .9, "brass")
    m.ring("lens", -8.6, .5, 3.6, 26.6, 27.6, .9, "brass")
    B("lens", (-10.9, 27, -1.8), (-6.3, 27.1, 2.8), "glass")
    B("root", (13, 14, -7.8), (15, 16, -5.8), "iron")
    m.pipe("root", [(14, 15, -6.8), (14, 29, -6.8), (3, 31, -2)], .9, "iron")
    B("root", (-.4, 28.2, -4.6), (5.6, 29.6, 1.4), "c:3e6b4a"); B("root", (.8, 29.6, -3.4), (4.4, 31.2, .2), "c:3e6b4a")
    B("root", (.8, 27.6, -3.4), (4.4, 28.3, .2), "lit:ffe2a0")
    # ferramentas penduradas na borda
    for k, (c, h) in enumerate((("steel", 4), ("steel", 5), ("iron", 3.4))):
        B("root", (-3 + k * 2.4, 9.6 - h + 2, 6.9), (-2.2 + k * 2.4, 9.8, 7.5), c); B("root", (-3.2 + k * 2.4, 9.6, 6.8), (-2 + k * 2.4, 12, 7.7), "red" if k % 2 else "wood")
    # animacao
    m.work("brush", "pos", lambda t: (4.2 * sin(TAU * t / 2), abs(sin(TAU * t * 1.5)) * .9 + .8, -1.5 + 1.6 * sin(TAU * t / 4)))
    m.work("brush", "rot", lambda t: (0, 0, -20 * cos(TAU * t / 2)))
    m.work("lens", "rot", lambda t: (0, 3 * sin(TAU * t / 4), 0))
    m.work("stream", "scale", lambda t: (1 + .12 * sin(TAU * t * 3), 1, 1 + .12 * cos(TAU * t * 2.5)))
    for k in range(6):
        a = .08 + k * .14
        m.proc(f"rock_{k}", "scale", lambda p, a=a: (1 - ramp01(p, a, a + .16),) * 3)
    m.emit((-6, 17.5, 2), (2, 2.5, 2.5), ["9e998f", "736e67", "b6b1a6"], .6, 2.8, 8, 1.8, .06, .92)
    m.emit((10.2, 15.8, 1), (0, 1.4, 0), ["b8e2f2"], .5, 1.3, 6, 2.5)
    return m


def catalogacao():
    m = Model("fossil_catalog_table", 22, 4.0, (2, 2))
    B = m.box
    m.bone("root", (0, 0, 0))
    m.bone("drawer", (-3, 24, -4), "root")
    m.bone("stamp", (3.4, 18, 2.6), "root")
    m.bone("page", (-7.6, 14.4, 1), "root")
    m.bone("fossil", (10.6, 14.5, 2), "root")
    m.bone("quill", (-1, 14, -1), "root")
    knob = lambda t: [t.rect(1, 1, t.w - 2, 1, "ecdfc4"), t.rect(1, 2, t.w - 2, 1, "c6b391")]
    # escrivaninha: gaveteiro a esquerda, pes torneados a direita
    B("root", (-15.4, 0, -7.4), (-5, 1.4, 6.6), "wood"); B("root", (-15, 1.4, -7), (-5.4, 11.4, 6), "wood")
    for k in range(3):
        B("root", (-14.2, 2 + k * 3.1, 5.8), (-6.2, 4.7 + k * 3.1, 6.8), "c:7a4a26", art={"f": knob}); B("root", (-10.8, 2.7 + k * 3.1, 6.8), (-9.6, 3.6 + k * 3.1, 7.5), "brass")
    for z in (-6.8, 4):
        B("root", (12.6, 0, z), (14.8, 11.4, z + 2.2), "wood"); B("root", (12.2, 7, z - .4), (15.2, 8.4, z + 2.6), "wood"); B("root", (12.2, 0, z - .4), (15.2, 1.2, z + 2.6), "brass")
    B("root", (-5.4, 8.8, -6.6), (13, 11.4, -5.4), "wood"); B("root", (-5.4, 9.6, 5), (13, 11.4, 6), "wood")
    B("root", (-16, 11.4, -8), (16, 13.4, 8), "wood"); B("root", (-13.6, 13.3, -2.6), (13.4, 13.65, 7), "c:35563f")
    # caixa e rolos de mapa no chao
    B("root", (1, 0, -3), (9.6, 5.4, 3.4), "wood", art={"f": lambda t: [t.rect(0, 2, t.w, 1, "2a1a10")]})
    for k, x in enumerate((2.4, 4.8, 7.2)):
        B("root", (x, 3, -1.6 + k), (x + 1.7, 9.4 - k, .1 + k), "m:d9c79a", rot=(0, 0, 8 - 7 * k)); B("root", (x - .1, 6, -1.7 + k), (x + 1.8, 6.8, .2 + k), "red", rot=(0, 0, 8 - 7 * k), pivot=(x + .85, 6.2, 0))
    # armario de gavetinhas em cima
    B("root", (-15.6, 13.4, -8), (15.6, 30, -4.6), "wood"); B("root", (-16, 30, -8), (16, 31.6, -3.4), "wood")
    for x in (-16, 14.6):
        B("root", (x, 13.4, -8), (x + 1.4, 30, -3.8), "wood")
    for i in range(5):
        for j in range(4):
            x, y = -13.9 + i * 5.7, 14.4 + j * 3.9
            bn = "drawer" if (i, j) == (2, 2) else "root"
            if bn == "drawer":
                m.bones[1]["pivot"] = [x + 2.5, y + 1.6, -4.4]
                B(bn, (x + .2, y + .2, -7.6), (x + 4.8, y + 2.2, -4.4), "wood", faces={"t": "m:d9c79a"})
                B("root", (x - .1, y - .1, -4.9), (x + 5.1, y + 3.4, -4.5), "rubber")
            B(bn, (x, y, -4.9 if bn == "root" else -4.5), (x + 5, y + 3.3, -3.9 + .1 * ((i + j) % 2)), "c:8a5a30" if (i + j) % 3 else "c:75471f", art={"f": knob})
            B(bn, (x + 2, y + .3, -3.9), (x + 3, y + 1.1, -3.2), "brass")
    # em cima do armario: amonite e rolo de mapa
    m.disc("root", (10, 34.4), 3, -7, -5, "bone"); m.disc("root", (10, 34.4), 1.7, -5, -4.4, "m:b39a6c"); m.disc("root", (10, 34.4), .7, -4.4, -4, "bone", n=1)
    B("root", (8, 31.6, -7.4), (12, 32.2, -4.6), "wood")
    B("root", (-14, 31.6, -6.6), (-2, 33.4, -4.8), "m:d9c79a", rot=(0, 5, 0)); B("root", (-12, 31.5, -6.7), (-11, 33.5, -4.7), "red", rot=(0, 5, 0), pivot=(-8, 32, -5.7))
    # livro aberto com esboco
    ink = pattern(["......kk", ".kk.kkkk", "..kkkkk.", "...k..k.", "........", "rrrr.rr."], {"k": "4a3a2c", "r": "a0835a"}, 1, 1)
    lines = pattern(["kkkkkk", "", "kkkkkkk", "", "kkkk", "", "kkkkkk"], {"k": "9a8461"}, 1, 1)
    B("root", (-13, 13.6, -.8), (-2.2, 14, 6.4), "c:5a2c20")
    B("root", (-12.6, 14, -.4), (-7.7, 14.7, 6), "m:efe3c4", art={"t": ink}, rot=(0, 0, 3), pivot=(-7.6, 14, 3)); B("root", (-7.5, 14, -.4), (-2.6, 14.7, 6), "m:efe3c4", art={"t": lines}, rot=(0, 0, -3), pivot=(-7.6, 14, 3))
    m.bones[3]["pivot"] = [-7.6, 14.9, 3]
    B("page", (-7.6, 14.9, -.3), (-2.8, 15.05, 5.9), "m:f6ecd0", art={"t": lines})
    # carimbo e ficha
    B("root", (.8, 13.6, .4), (6.2, 13.95, 5), "m:f2e8cc", art={"t": pattern(["kkkk", "", "..rr", "..rr"], {"k": "8a7450", "r": "b8402c"}, 1, 0)})
    B("stamp", (2, 14, 1.4), (4.8, 15, 4), "iron"); B("stamp", (2.4, 15, 1.8), (4.4, 16, 3.6), "brass"); B("stamp", (2.9, 16, 2.2), (3.9, 18.4, 3.2), "wood"); B("stamp", (2.5, 18.4, 1.8), (4.3, 20, 3.6), "red")
    # fossil numa almofada
    B("root", (7.4, 13.6, -1), (13.4, 14.9, 5), "c:7a2436"); B("fossil", (8.4, 14.8, .4), (12.6, 16.2, 3.6), "stone", rot=(0, 12, 0))
    m.cyl("fossil", 10.5, 2, 1.6, 16.1, 16.9, "bone"); B("fossil", (9.9, 16.8, 1.4), (11.1, 17.3, 2.6), "m:b39a6c")
    # tinteiro com pena
    B("root", (-1.8, 13.6, -2.2), (.2, 15.2, -.2), "c:22304a"); B("quill", (-1, 15, -1.4), (-.6, 21, -1), "bone", rot=(0, 0, -16), pivot=(-.8, 15, -1.2)); B("quill", (-1.7, 17.2, -1.35), (.1, 21.8, -1.05), "m:e8e4da", rot=(0, 0, -16), pivot=(-.8, 15, -1.2))
    # abajur de banqueiro
    B("root", (-15, 13.4, -2.8), (-12.2, 14.4, .4), "brass"); m.pipe("root", [(-13.6, 14, -1.2), (-13.6, 20.6, -1.2)], .9, "brass")
    B("root", (-15.8, 20, -3), (-9.4, 22.4, 1), "c:1f7a4c", rot=(0, 0, 0)); B("root", (-15.2, 19.5, -2.4), (-10, 20.05, .4), "lit:ffe2a0")
    m.work("stamp", "pos", lambda t: (0, [0, 5, 5, .2][0] + 4.5 * (.5 - .5 * cos(TAU * t)) ** .7, 0))
    m.work("page", "rot", lambda t: (0, 0, 172 * ramp01(t / 4, .55, .8)))
    m.work("quill", "rot", lambda t: (0, 0, 6 * sin(TAU * t / 2)))
    m.proc("fossil", "pos", lambda p: (0, max(0, 1 - p / .06) * 6, 0))
    m.proc("drawer", "pos", lambda p: (0, 0, 5.4 * (ramp01(p, .6, .72) - ramp01(p, .88, .98))))
    return m


def ambar():
    m = Model("amber_cutter", 23, 4.0, (1, 2))
    B = m.box
    m.bone("root", (0, 0, 0))
    m.bone("arm", (0, 24, -6), "root")
    m.bone("blade", (0, 24, 1), "arm")
    m.bone("half_l", (-.2, 14.6, 1), "root"); m.bone("half_r", (.2, 14.6, 1), "root")
    m.bone("mosquito", (0, 17, 1), "root")
    # gabinete de joalheiro
    for x in (-7.6, 5.6):
        for z in (-7.4, 5):
            B("root", (x, 0, z), (x + 2, 12, z + 2), "iron")
    B("root", (-6.8, 2, -6.8), (6.8, 12, 6.2), "wood")
    for k in range(3):
        B("root", (-5.4, 2.7 + k * 3.1, 6), (5.4, 5.3 + k * 3.1, 7), "c:7a4a26", art={"f": lambda t: t.rect(3, 1, 5, 1, "ecdfc4")}); B("root", (-.7, 3 + k * 3.1, 7), (.7, 3.7 + k * 3.1, 7.7), "brass")
    B("root", (-8, 12, -8), (8, 14, 8), "steel", faces={"f": "brass", "l": "brass", "r": "brass"})
    B("root", (-.5, 13.8, -3), (.5, 14.1, 7), "rubber")
    # caixa de luz atras do ambar
    B("root", (-5.6, 14, -4.6), (5.6, 21, -2.6), "iron"); B("root", (-4.6, 14.8, -2.7), (4.6, 20.2, -2.3), "lit:ffd98a")
    # garras da morsa
    for s in (-1, 1):
        B("root", (s * 5.4, 14, -.6), (s * 7, 17.6, 2.6), "iron"); B("root", (s * 4.7, 14.6, 0), (s * 5.5, 17, 2), "brass"); m.tube("root", (s * 6.6, 15.8, 1), (s * 8.4, 15.8, 1), .9, "steel"); B("root", (s * 8.2, 14.4, .5), (s * 8.8, 17.2, 1.5), "red")
    # ambar em duas metades, com o mosquito preso
    for s, b in ((-1, "half_l"), (1, "half_r")):
        B(b, (s * .05, 14.2, -1.6), (s * 3.4, 19.4, 3.6), "liq:e08a1e", faces={("r" if s < 0 else "l"): "liq:ffc04a"})
        B(b, (s * 3.3, 15, -.9), (s * 4.6, 18.4, 2.8), "liq:c8701a"); B(b, (s * .05, 19.3, -.9), (s * 2.4, 20.4, 2.6), "liq:f0a030")
        B(b, (s * .8, 15.4, 3.5), (s * 2.6, 17.4, 4.2), "liq:ffc04a")
    K = "rubber"
    B("mosquito", (-.5, 16.4, .4), (.5, 17.4, 2.4), K); B("mosquito", (-.4, 17, 2.2), (.4, 17.9, 3), K); B("mosquito", (-.15, 16.4, 2.9), (.15, 17.3, 3.2), K)
    for s in (-1, 1):
        B("mosquito", (s * .4, 17.4, .2), (s * 2.6, 17.55, 1.5), "m:d8e4e8", rot=(0, 0, s * 24), pivot=(0, 17.4, 1))
        for z in (.6, 1.3, 2):
            B("mosquito", (s * .4, 15.4, z), (s * .6, 16.8, z + .2), K, rot=(0, 0, s * 28), pivot=(s * .4, 16.8, z))
    # braco da serra
    B("root", (-3, 14, -7.8), (3, 23, -5), "c:2f5f58", art={"f": rivets(3)}); B("root", (-3.6, 22.6, -7.8), (-2, 26, -4.4), "iron"); B("root", (2, 22.6, -7.8), (3.6, 26, -4.4), "iron")
    B("arm", (-2, 22.8, -7.4), (2, 25.4, -2), "c:2f5f58"); B("arm", (-1.9, 23.2, -2), (-.7, 25, 2.2), "c:2f5f58")
    B("arm", (-5.6, 25.4, -7.2), (2.2, 29, -3), "iron")
    for k in range(4):
        B("arm", (-5.4 + k * 1.7, 25.2, -7.5), (-4.6 + k * 1.7, 29.3, -2.8), "steel")
    B("arm", (2.2, 23, -5.4), (3.2, 28.4, -3.8), "red")
    s5 = 5.4 * math.tan(math.pi / 8)
    for k in range(4):
        B("blade", (-.22, 24 - 5.4, 1 - s5), (.22, 24 + 5.4, 1 + s5), "steel", rot=(k * 45, 0, 0), pivot=(0, 24, 1))
    for k in range(12):
        B("blade", (-.4, 24 + 4.9, .5), (.4, 24 + 6, 1.5), "brass", rot=(k * 30 + 9, 0, 0), pivot=(0, 24, 1))
    B("blade", (-1, 22.8, -.2), (1, 25.2, 2.2), "brass"); B("blade", (-1.3, 23.4, .4), (1.3, 24.6, 1.6), "iron")
    B("arm", (-.9, 25.6, -4.6), (.9, 30.4, 3), "red"); B("arm", (-.9, 29.4, 3), (.9, 30.4, 5.6), "red")   # capa da serra
    m.pipe("arm", [(1.1, 25, 2.4), (1.1, 25, 9.6)], 1, "steel"); B("arm", (.4, 24.3, 7), (1.8, 25.7, 10.6), "wood")
    m.pipe("root", [(-6.8, 14, -6), (-6.8, 22, -6), (-3.6, 22, 1.4), (-2.2, 20.8, 1.4)], .8, "brass")   # agua
    down = lambda p: ramp01(p, .1, .3) - ramp01(p, .66, .76)
    m.work("blade", "rot", lambda t: (540 * t, 0, 0))
    m.proc("arm", "rot", lambda p: (-14 + 30 * down(p) + 10 * down(p) * ramp01(p, .3, .66), 0, 0))
    m.proc("half_l", "pos", lambda p: (-1.4 * ramp01(p, .76, .86), 0, 0)); m.proc("half_r", "pos", lambda p: (1.4 * ramp01(p, .76, .86), 0, 0))
    m.proc("half_l", "rot", lambda p: (0, 0, 22 * ramp01(p, .76, .88))); m.proc("half_r", "rot", lambda p: (0, 0, -22 * ramp01(p, .76, .88)))
    m.emit((0, 19.6, 2), (0, -3, 7), ["ffc04a", "e08a1e", "ffe09a"], .5, .7, 10, 3, .26, .68)
    m.emit((-2.2, 20.6, 1.4), (1.6, -3, .4), ["9ad4ec"], .45, .2, 6, 2.5, .2, .7)
    return m


ALL = [limpeza, catalogacao, ambar]
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) < 3 or f.__name__ in sys.argv[2:]:
            f().save(sys.argv[1])
