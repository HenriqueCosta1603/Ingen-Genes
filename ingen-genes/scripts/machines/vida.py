"""Maquinas da vida: Calcificador, Incubadoras P/M/G e Tanque de Clonagem (cobre, vidro, luz quente).
Ossos `item_*` sao so da previa: no jogo entra ali o ovo de verdade que o jogador colocou."""
import math, sys
from kit import *

sin, cos, TAU = math.sin, math.cos, 2 * math.pi
CU, CD = "c:b8653a", "c:7e4128"
WARM = "lit:ffb35a"


def egg(m, bone, x, y, z, s, c, spot):
    """ovo em degraus, s = altura."""
    for (r, a, b) in ((.27, 0, .12), (.35, .08, .2), (.38, .18, .56), (.32, .54, .72), (.24, .7, .85), (.14, .83, .92)):
        m.cyl(bone, x, z, r * s, y + a * s, y + b * s, "m:" + c)
    for k in range(4):
        q = k * 97; m.box(bone, (x - .07 * s, y + (.2 + .13 * (k % 3)) * s, z + .36 * s), (x + .08 * s, y + (.32 + .13 * (k % 3)) * s, z + .395 * s), "m:" + spot, rot=(0, q, 0), pivot=(x, y, z))


def calcificador():
    m = Model("embryo_calcifier", 51, 4.0, (1, 2))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("table", (0, 9, 0), "root")
    B("root", (-8, 0, -8), (8, 6, 7.4), CD, art={"f": rivets(4)}); B("root", (-8.4, 6, -8.4), (8.4, 7.4, 7.8), "brass", faces={"t": "steel"}); B("root", (-7.6, 0, -7.6), (7.6, 1.2, 7.9), "iron")
    m.disc("root", (-4, 3.6), 1.7, 7.2, 8.2, "brass"); B("root", (-5, 2.6, 8.1), (-3, 4.6, 8.4), "bone", art={"f": pattern(["gr", "k."], {"g": "2f7a4a", "r": "c94232", "k": "2b2a30"})}); B("root", (1, 2.4, 7.2), (6, 4.8, 8), "iron", art={"f": pattern(["o.o.o"], {"o": "ffb35a"}, 0, 1, "o")})
    # prato giratorio com o ovo: embriao brilhando por dentro e a casca subindo em 5 aneis
    m.cyl("root", 0, 0, 5.6, 7.4, 8.4, "iron"); m.cyl("table", 0, 0, 4.6, 8.4, 9.4, CU); m.ring("table", 0, 0, 3.2, 9.4, 10.6, .9, "brass")
    m.bone("yolk", (0, 15, 0), "table")
    for r, a, b in ((2.6, 10, 11.4), (3.7, 11.2, 17.6), (3.1, 17.4, 19), (2.1, 18.9, 20)):
        m.cyl("yolk", 0, 0, r, a, b, "liq:ff9a4a")
    B("yolk", (-1.4, 13, 3), (1.6, 16, 4), "liq:b84a2a"); B("yolk", (.4, 15.4, 3.1), (2.2, 17, 3.95), "liq:b84a2a")
    for k, (r, a, b) in enumerate(((3.1, 9.8, 11.6), (4.2, 11.3, 13.6), (4.25, 13.5, 15.8), (4.15, 15.7, 17.9), (3.55, 17.7, 19.3), (2.5, 19.2, 20.5))):
        n = f"shell_{k}"; m.bone(n, (0, a, 0), "table"); m.cyl(n, 0, 0, r, a, b, "m:e8dcc0"); s = .1 + k * .13
        for j in range(3):
            B(n, (-.5 + j * .3, a + .3, r - .2), (.6 + j * .3, a + 1.3, r + .12), "m:b08a5c", rot=(0, 40 + 120 * j + 50 * k, 0), pivot=(0, a, 0))
        m.proc(n, "scale", lambda p, s=s: (1, ramp01(p, s, s + .14), 1) if p > s else (0, 0, 0))
    # tres garras de cobre com bicos
    for k in range(3):
        a = math.radians(-90 + 120 * k + 0); cx, cz = cos(a), sin(a)
        q = lambda r, y: (r * cx, y, r * cz)
        m.pipe("root", [q(7, 7), q(7.4, 17), q(6.2, 24)], 1.4, CU); B("root", (7.4 * cx - 1.1, 16, 7.4 * cz - 1.1), (7.4 * cx + 1.1, 18.2, 7.4 * cz + 1.1), "brass")
        m.tube("root", q(7.2, 16.8), q(5.2, 15.6), 1.1, "steel"); m.tube("root", q(6.2, 23.6), q(3.4, 21.8), 1.1, "steel")
    # tanque de calcio no alto
    m.ring("root", 0, 0, 6.8, 23.6, 25, 1.6, "brass"); m.glass("root", 0, 0, 5.4, 25, 30); m.cyl("root", 0, 0, 5.6, 24.6, 25.2, CU); m.bone("calc", (0, 25.2, 0), "root"); m.cyl("calc", 0, 0, 4.9, 25.2, 29.6, "liq:f4ecd8"); m.cyl("root", 0, 0, 6, 30, 31.4, CU); m.cyl("root", 0, 0, 2, 31.4, 32.4, "red")
    m.work("table", "rot", lambda t: (0, 90 * t, 0)); m.proc("calc", "scale", lambda p: (1, 1 - .7 * p, 1)); m.proc("yolk", "scale", lambda p: (1, 1, 1))
    for k in range(3):
        a = math.radians(-90 + 120 * k); m.emit((5 * cos(a), 15.4, 5 * sin(a)), (-1.6 * cos(a), 1.2, -1.6 * sin(a)), ["fffaf0", "e8dcc0"], .55, .5, 5, 2.4, .1, .86)
    return m


def incubadora_p():
    m = Model("incubator_small", 52, 4.0, (1, 1))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("lid", (0, 11, -6.6), "root"); m.bone("lamp", (0, 14, 0), "root")
    B("root", (-7.6, 0, -7), (7.6, 1.4, 7), "iron"); B("root", (-7, 1.4, -6.4), (7, 4, 6.4), "wood")
    for a, b in (((-7.6, 1.2, 5.6), (7.6, 9, 7.2)), ((-7.6, 1.2, -7.2), (7.6, 9, -5.6)), ((-7.6, 1.2, -5.6), (-6, 9, 5.6)), ((6, 1.2, -5.6), (7.6, 9, 5.6))):
        B("root", a, b, "wood")
    for x in (-8, 6.6):
        for z in (-7.6, 6.2):
            B("root", (x, 0, z), (x + 1.4, 9.8, z + 1.4), CU)
    B("root", (-8, 8.8, 6), (8, 9.8, 7.6), CU); B("root", (-8, 8.8, -7.6), (8, 9.8, -6), CU); B("root", (-8, 8.8, -6), (-6.6, 9.8, 6), CU); B("root", (6.6, 8.8, -6), (8, 9.8, 6), CU)
    # ninho de palha
    B("root", (-6, 4, -5.6), (6, 5.8, 5.6), "m:d8b04e")
    for k in range(16):
        a = k * 137.5; r = 2 + (k * 1.9) % 3.6; x, z = r * cos(math.radians(a)), r * sin(math.radians(a)) * .9; B("root", (x - 1.8, 5.7 + (k % 3) * .3, z - .25), (x + 1.8, 6.2 + (k % 3) * .3, z + .25), "m:e8c868" if k % 2 else "m:b88a34", rot=(0, a * 1.7, (k % 5) * 4 - 8))
    for i, (x, z, c, s) in enumerate(((-3.6, .8, "d8c8a0", "7a5a3a"), (0, -.6, "8fb08a", "3e5a3a"), (3.6, .8, "c89a78", "6a3a2a"))):
        b = f"item_{i}"; m.bone(b, (x, 6, z), "root"); egg(m, b, x, 6, z, 4.6, c, s)
        m.proc(b, "rot", lambda p, i=i: (0, 0, (0 if p < .6 else (p - .6) * 30 * sin(p * 140 + i * 2))))
    # tampa de vidro com armacao de cobre e lampada dentro
    for a, b in (((-7.6, 9.8, 5.8), (-6.6, 15, 6.8)), ((6.6, 9.8, 5.8), (7.6, 15, 6.8)), ((-7.6, 9.8, -6.8), (-6.6, 15, -5.8)), ((6.6, 9.8, -6.8), (7.6, 15, -5.8)), ((-7.8, 14.6, -7), (7.8, 15.8, 7))):
        B("lid", a, b, CU, faces={} if a[1] < 14 else {"t": CD})
    B("lid", (-6.6, 9.8, 6.2), (6.6, 14.6, 6.3), "glass", skip="btdlr"); B("lid", (-7.2, 9.8, -5.8), (-7.1, 14.6, 5.8), "glass", skip="rftdb"); B("lid", (7.1, 9.8, -5.8), (7.2, 14.6, 5.8), "glass", skip="lftdb"); B("lid", (-6.6, 9.8, -6.3), (6.6, 14.6, -6.2), CD)
    B("lamp", (-3.4, 13.6, -1.4), (3.4, 14.6, 1.4), "lit:ff8a3a"); B("lid", (-1.6, 15.8, -.6), (1.6, 17, .6), "red")
    B("root", (-2.4, 4.6, 7), (2.4, 7.6, 7.7), "brass", art={"f": pattern(["ooo", "..r"], {"o": "ffb35a", "r": "c94232"}, 1, 0, "o")})
    m.work("lamp", "scale", lambda t: (1, 1 + .25 * sin(TAU * t / 2), 1))
    m.emit((0, 11.4, 0), (0, 2.4, 0), ["ffd8a0"], .35, 4, 6, .5, alpha=.7)
    return m


def incubadora_m():
    m = Model("incubator_medium", 53, 4.0, (2, 1))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("heater", (0, 18, 0), "root"); m.bone("needle", (0, 0, 0), "root")
    for x in (-13, 10):
        B("root", (x, 0, -6.6), (x + 3, 5, 6.6), CD, art={"f": rivets(2)}); B("root", (x - .6, 0, -7.2), (x + 3.6, 1.2, 7.2), "iron")
    B("root", (-14.8, 4, -6.8), (14.8, 6, 6.8), CU)
    # berco: laterais inclinadas
    for s in (-1, 1):
        B("root", (-15, 5, s * 6.6 - .7), (15, 11, s * 6.6 + .7), CU, rot=(s * 14, 0, 0), pivot=(0, 5.4, s * 6.6), art={"f": rivets(5)} if s > 0 else None); B("root", (-15.6, 10.4, s * 8 - .9), (15.6, 12, s * 8 + .9), "brass"); B("root", (s * 15.3 - .8, 5, -7), (s * 15.3 + .8, 12, 7), CU, art={"r" if s > 0 else "l": rivets(4)})
    B("root", (-14.4, 6, -6), (14.4, 7.8, 6), "m:c8a048")
    for k in range(26):
        a = k * 137.5; x = -13 + k * 1.02; z = 4 * sin(k * 2.3); B("root", (x - 2, 7.6 + (k % 3) * .35, z - .3), (x + 2, 8.1 + (k % 3) * .35, z + .3), ("m:e8c868", "m:b88a34", "m:6a8a3a")[k % 3], rot=(0, a, (k % 5) * 4 - 8))
    for i, (x, c, s) in enumerate(((-9, "d8c8a0", "7a5a3a"), (0, "9ab0c0", "44586a"), (9, "c89a78", "6a3a2a"))):
        b = f"item_{i}"; m.bone(b, (x, 8, 0), "root"); egg(m, b, x, 8, 0, 7.4, c, s); m.proc(b, "rot", lambda p, i=i: (0, 0, (0 if p < .6 else (p - .6) * 26 * sin(p * 140 + i * 2))))
    # trilho com dois aquecedores que passeiam
    for s in (-1, 1):
        m.pipe("root", [(s * 15.2, 11, -5), (s * 15.2, 21, -5), (s * 15.2, 23, 0)], 1.3, "brass")
    m.tube("root", (-15.6, 23, 0), (15.6, 23, 0), 1.4, "steel")
    for x in (-6, 6):
        B("heater", (x - 1.4, 22, -1.4), (x + 1.4, 24.4, 1.4), "iron"); B("heater", (x - .4, 20.4, -.4), (x + .4, 22, .4), "steel"); B("heater", (x - 4, 19.4, -2.8), (x + 4, 20.8, 2.8), CD); B("heater", (x - 3.4, 18.8, -2.2), (x + 3.4, 19.45, 2.2), "lit:ff7a2a")
    # termometro na frente
    B("root", (-3, 6.4, 8), (3, 10.2, 9), "brass", rot=(14, 0, 0)); B("root", (-2.4, 7, 8.9), (2.4, 9.6, 9.3), "bone", rot=(14, 0, 0), pivot=(0, 8.3, 8.5), art={"f": pattern([".....", "rrrk.", "....."], {"r": "ff5a3a", "k": "8a4a3a"}, 0, 0, "r")})
    m.work("heater", "pos", lambda t: (4 * sin(TAU * t / 4), 0, 0))
    m.emit((0, 15, 0), (0, 3, 0), ["ffd8a0"], .4, 9, 8, .5, alpha=.6)
    return m


def incubadora_g():
    m = Model("incubator_large", 54, 4.0, (2, 2))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("arm", (0, 28, 0), "root"); m.bone("claw", (0, 20, 0), "arm")
    B("root", (-16, 0, -8), (16, 2, 8), "iron"); B("root", (-15, 2, -7.6), (15, 8, 7.6), CD, faces={"f": CU}, art={"f": rivets(6)}); B("root", (-16, 8, -8), (16, 9.6, 8), "brass")
    B("root", (-13, 9.4, -6), (13, 10.6, 6), "m:c8a048")
    # ninho de galhos
    for k in range(30):
        q = TAU * k / 30; x, z = 11.4 * cos(q), 5 * sin(q); B("root", (x - 3, 10 + (k % 3) * .9, z - .5), (x + 3, 11 + (k % 3) * .9, z + .5), ("wood", "m:c8a048", "m:7a5a34", "m:6a8a3a")[k % 4], rot=(0, -math.degrees(math.atan2(5 * cos(q), -11.4 * sin(q))) + (k * 31) % 24 - 12, (k * 17) % 20 - 10))
    for i, (x, z, c, s) in enumerate(((-7.4, 0, "d8c8a0", "7a5a3a"), (.2, -.8, "8a9a78", "3e4a34"), (7.6, .2, "b88a70", "5a3026"))):
        b = f"item_{i}"; m.bone(b, (x, 10.6, z), "root"); egg(m, b, x, 10.6, z, 9.6, c, s); m.proc(b, "rot", lambda p, i=i: (0, (90 * ramp01(p, .12 + i * .2, .24 + i * .2)), (0 if p < .75 else (p - .75) * 36 * sin(p * 140 + i * 2))))
    # cupula: colunas de cobre, vidro na frente e nos lados, teto em degraus
    for x in (-15.6, 13.8):
        for z in (-7.6, 5.8):
            B("root", (x, 9.6, z), (x + 1.8, 26, z + 1.8), CU)
    B("root", (-13.8, 9.6, 6.6), (13.8, 25, 6.7), "glass", skip="btdlr"); B("root", (-14.9, 9.6, -5.8), (-14.8, 25, 5.8), "glass", skip="rftdb"); B("root", (14.8, 9.6, -5.8), (14.9, 25, 5.8), "glass", skip="lftdb"); B("root", (-13.8, 9.6, -7.4), (13.8, 25, -6.8), CD)
    B("root", (-16, 25, -8), (16, 26.8, 8), "brass", art={"f": rivets(6)}); B("root", (-14, 26.8, -7), (14, 29, 7), CU); B("root", (-10, 29, -5.4), (10, 30.6, 5.4), CU); B("root", (-4, 30.6, -3), (4, 32, 3), "brass")
    for x in (-9.6, 4.4):
        B("root", (x, 24.2, -3), (x + 5.2, 25.05, 3), WARM)
    # braco mecanico no trilho
    B("root", (-13.6, 23.4, -5), (13.6, 24.4, -4), "steel"); B("arm", (-1.6, 22.6, -5.8), (1.6, 25, -3), "red"); m.pipe("arm", [(0, 23, -4), (0, 21.8, 0)], 1.1, "steel"); B("claw", (-1.2, 20.8, -1.2), (1.2, 22.4, 1.2), "iron")
    for k in range(3):
        a = math.radians(30 + 120 * k); m.pipe("claw", [(cos(a), 21.2, sin(a)), (2.8 * cos(a), 20, 2.8 * sin(a)), (2.9 * cos(a), 17.8, 2.9 * sin(a))], .6, "brass")
    # painel
    B("root", (-6, 3, 7.4), (6, 7, 8.4), "iron", art={"f": both(lambda t: t.rect(0, 0, t.w, t.h, "17181d"), pattern(["o...o..oo", "ooo.oo.o.", "......r..", "gg.gg..gg"], {"o": "ffb35a", "g": "5fd068", "r": "e8574a"}, 1, 0, "ogr"))}); m.disc("root", (10.6, 5), 1.8, 7.4, 8.6, "brass"); m.disc("root", (-10.6, 5), 1.8, 7.4, 8.6, "brass"); B("root", (-11, 4.6, 8.6), (-10.2, 6.2, 9), "red"); B("root", (10.2, 4.6, 8.6), (11, 6.2, 9), "red")
    X = lambda p: -7.4 + 7.6 * ramp01(p, .26, .34) + 7.4 * ramp01(p, .46, .54) - 15 * ramp01(p, .8, .97) + 7.4 * 0
    m.proc("arm", "pos", lambda p: (X(p), 0, 0)); m.proc("claw", "rot", lambda p: (0, 90 * sum(ramp01(p, .12 + i * .2, .24 + i * .2) for i in range(3)), 0))
    return m


def clonagem():
    m = Model("cloning_tank", 55, 6.0, (2, 3))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("embryo", (0, 22, 0), "root"); m.bone("tail", (2, 19, 0), "embryo"); m.bone("fan", (0, 45.6, 0), "root")
    B("root", (-16, 0, -8), (16, 2, 8), "iron"); m.cyl("root", 0, 0, 8.6, 2, 5, CD); m.cyl("root", 0, 0, 8.2, 5, 8, CU); m.ring("root", 0, 0, 8.7, 7.6, 9.4, 1.6, "brass"); m.cyl("root", 0, 0, 6.6, 8, 9.2, WARM)
    m.glass("root", 0, 0, 7.8, 9.4, 38); m.ring("root", 0, 0, 8.7, 37.6, 39.6, 1.8, "brass"); m.cyl("root", 0, 0, 8.2, 39.2, 42, CU); m.cyl("root", 0, 0, 5.6, 42, 44, CD); m.cyl("root", 0, 0, 3, 44, 46, "brass"); m.cyl("root", 0, 0, 5.8, 38, 39.2, WARM)
    for y in (18.6, 28.4):
        m.ring("root", 0, 0, 8.3, y, y + 1, .6, "brass", only=(2, 3, 4, 5, 6))
    # fundo ambar do liquido (metade de tras) para a silhueta aparecer
    m.ring("root", 0, 0, 7.4, 9.4, 36, .3, "liq:e08a2e", only=(3, 4, 5))
    # embriao encolhido: cabeca grande, dorso curvo, cauda, perninhas, cordao
    S = "m:c87a5a"; S2 = "m:e0a07c"
    B("embryo", (-3, 24.6, -2), (2.4, 28.6, 2), S); B("embryo", (-5.6, 24, -1.4), (-2.4, 27, 1.4), S2); B("embryo", (-3.2, 26, 1.8), (-1.6, 27.6, 2.3), "rubber")
    for (x, y, w, h, r) in ((2.6, 24, 4, 4.4, -30), (4, 21, 4.4, 5, -5), (3.4, 17.6, 4.4, 4.6, 25)):
        B("embryo", (x - w / 2, y - h / 2, -1.8), (x + w / 2, y + h / 2, 1.8), S, rot=(0, 0, r)); B("embryo", (x - w / 2 - .8, y - h / 2 + .5, -1.3), (x, y + h / 2 - .5, 1.3), S2, rot=(0, 0, r), pivot=(x, y, 0))
    for k in range(5):
        B("embryo", (5.2 - abs(k - 2) * .5, 17.6 + k * 1.9, -.5), (6.6 - abs(k - 2) * .5, 18.6 + k * 1.9, .5), "m:8a4a3a")
    for z in (-1.9, 1.1):
        B("embryo", (-1.6, 16.8, z), (2.6, 19, z + .9), S); B("embryo", (-2.6, 16.2, z), (-.8, 17.8, z + .9), S2); B("embryo", (-.4, 21.2, z), (2, 22.2, z + .8), S)
    m.bones[2]["pivot"] = [2.4, 15.6, 0]
    B("tail", (-.6, 14.2, -1), (3, 16.4, 1), S); B("tail", (-3.6, 13.6, -.7), (-.2, 15.2, .7), S); B("tail", (-5.8, 13.8, -.4), (-3.2, 14.8, .4), S2)
    m.pipe("root", [(0, 9.2, 0), (1.4, 12, 1), (-.6, 15, .6), (.6, 19.6, 0)], .7, "m:e8b090")
    # bombas dos lados com frascos A C G T e mangueiras
    for s in (-1, 1):
        x = s * 12.6
        B("root", (x - 3, 2, -6), (x + 3, 15, 3), CD, art={"f": rivets(4)}); B("root", (x - 3.4, 15, -6.4), (x + 3.4, 16.4, 3.4), "brass"); m.pipe("root", [(x, 16, -2), (x, 34, -2), (x - s * 2, 36, -1.6), (s * 7, 36, -1)], 1.5, "rubber"); m.pipe("root", [(x, 5, 2), (x - s * 1, 5, 5.4), (s * 7, 5, 4)], 1.5, CU)
        for k in range(2):
            c = ("5fd068", "4f9df0", "f0b840", "e8574a")[(s > 0) * 2 + k]; z = -4 + k * 4.6; b = f"flask_{(s > 0) * 2 + k}"; m.bone(b, (x, 16.8, z), "root")
            m.glass("root", x, z, 1.9, 16.6, 22.6); m.cyl(b, x, z, 1.5, 16.8, 22, "liq:" + c); m.ring("root", x, z, 2.2, 22.4, 23.4, .8, "brass"); m.proc(b, "scale", lambda p: (1, 1 - .85 * p, 1))
        m.disc("root", (x, 9.4), 2.2, 3, 4.2, "brass"); B("root", (x - 1.4, 8, 4), (x + 1.4, 10.8, 4.5), "bone", art={"f": pattern(["g.r", "..k", ".k."], {"g": "2f7a4a", "r": "c94232", "k": "2b2a30"})})
    # painel com o batimento
    B("root", (-4.6, 1.4, 7.6), (4.6, 7, 9.4), "iron", art={"f": both(lambda t: t.rect(0, 0, t.w, t.h, "0c1418", True), pattern(["...g......", "...gg...g.", "gggg.gggg.", ".....g...."], {"g": "5fd068"}, 0, 1, "g"))})
    for x in (-13, 11.4):
        B("root", (x, 1.8, -7.4), (x + 1.6, 40, -6), CU)
    B("root", (-13.4, 39, -7.8), (13.4, 41, -5.4), CU, art={"f": rivets(5)})
    m.work("embryo", "pos", lambda t: (.4 * sin(TAU * t / 6), .8 * sin(TAU * t / 3), 0)); m.work("embryo", "rot", lambda t: (0, 14 * sin(TAU * t / 6), 3 * sin(TAU * t / 3))); m.work("tail", "rot", lambda t: (0, 0, 8 * sin(TAU * t / 1.5)))
    m.proc("embryo", "scale", lambda p: (.22 + .78 * p,) * 3)
    m.emit((0, 10, 0), (0, 26, 0), ["ffe0b0", "ffd090"], .8, 5.4, 14, .5)
    return m


ALL = [calcificador, incubadora_p, incubadora_m, incubadora_g, clonagem]
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) < 3 or f.__name__ in sys.argv[2:]:
            f().save(sys.argv[1])
