"""Maquinas de laboratorio: Extrator, Centrifuga, Sequenciador, Purificador, Geladeira e Arquivo (esmalte verde, latao, vidro)."""
import math, sys
from kit import *

sin, cos, TAU = math.sin, math.cos, 2 * math.pi
G, GD = "c:2f6258", "c:1f423d"          # esmalte verde e o tom escuro
CU = "c:b8653a"                          # cobre
BASES = ("lit:5fd068", "lit:4f9df0", "lit:f0b840", "lit:e8574a")


def extrator():
    m = Model("dna_extractor", 31, 4.0, (1, 2))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("liquid", (-3.2, 13.2, 1), "root"); m.bone("flame", (-3.2, 8.2, 1), "root")
    m.bone("drop", (5, 8, 3.4), "root"); m.bone("vial", (5, 3.6, 3.4), "root"); m.bone("needle", (4.8, 27.4, -2), "root")
    B("root", (-8, 0, -8), (8, 2.4, 8), G, faces={"f": GD}, art={"f": rivets(4)}); B("root", (-7.4, 2.4, -7.4), (7.4, 3.2, 7.4), "brass", faces={"t": "steel"})
    # fogareiro
    m.cyl("root", -3.2, 1, 3, 3.2, 5.2, "iron"); m.cyl("root", -3.2, 1, 2.2, 5.2, 6.8, "brass"); B("root", (-3.7, 4, 3.6), (-2.7, 5, 6), "brass"); B("root", (-4.2, 3.5, 5.6), (-2.2, 5.5, 6.4), "red")
    for k in range(3):
        a = k * TAU / 3
        B("flame", (-3.2 + 1.1 * cos(a) - .6, 6.8, 1 + 1.1 * sin(a) - .6), (-3.2 + 1.1 * cos(a) + .6, 9.4, 1 + 1.1 * sin(a) + .6), "lit:4aa8ff")
    B("flame", (-3.8, 6.8, .4), (-2.6, 10.6, 1.6), "lit:ffcf5a")
    # tripe
    for k in range(4):
        a = TAU * (k + .5) / 4
        m.tube("root", (-3.2 + 5.6 * cos(a), 3.2, 1 + 5.6 * sin(a)), (-3.2 + 3.7 * cos(a), 11.6, 1 + 3.7 * sin(a)), .9, "iron")
    m.ring("root", -3.2, 1, 4.4, 11.2, 12, 1.1, "brass")
    # balao de vidro em 4 andares, liquido ambar dentro
    m.glass("root", -3.2, 1, 3.6, 11.8, 13.2); m.glass("root", -3.2, 1, 4.9, 13.2, 18.2); m.glass("root", -3.2, 1, 3.4, 18.2, 20); m.glass("root", -3.2, 1, 1.7, 20, 24.6)
    m.cyl("liquid", -3.2, 1, 3.2, 12, 13.2, "liq:d98a24"); m.cyl("liquid", -3.2, 1, 4.5, 13.2, 16.6, "liq:e89a2e")
    m.ring("root", -3.2, 1, 2.3, 24.2, 25.4, .8, "brass"); m.cyl("root", -3.2, 1, 1.6, 24.6, 26.4, "wood")
    # po de fossil no fundo do balao
    B("liquid", (-5, 12.6, -.6), (-1.4, 13.7, 2.6), "bone")
    # cano ate a serpentina
    m.pipe("root", [(-3.2, 25.4, 1), (-3.2, 29.2, 1), (4.8, 29.2, -.6), (4.8, 26.4, -.6)], 1.3, CU)
    B("root", (-4.1, 28.3, .1), (-2.3, 30.1, 1.9), "brass"); B("root", (3.9, 28.3, -1.5), (5.7, 30.1, .3), "brass")
    # condensador de vidro com a serpentina de cobre por dentro
    m.ring("root", 4.8, -.6, 3.2, 25.4, 26.6, 1, "brass"); m.ring("root", 4.8, -.6, 3.2, 12, 13.2, 1, "brass"); m.glass("root", 4.8, -.6, 3, 13.2, 25.4)
    n = 8
    pts = [(4.8 + 1.9 * cos(TAU * k / n), 25 - k * .27, -.6 + 1.9 * sin(TAU * k / n)) for k in range(41)]
    m.pipe("root", pts, .85, CU)
    m.pipe("root", [(4.8, 13, -.6), (4.8, 11.4, 1.6), (5, 11.4, 3.4), (5, 9.6, 3.4)], 1.2, CU)
    # estante de latao que segura tudo
    B("root", (7, 3.2, -7), (8, 30.6, -6), "brass"); B("root", (-8, 3.2, -7), (-7, 30.6, -6), "brass"); B("root", (-8, 30, -7.2), (8, 31.2, -5.8), "brass")
    for y in (12.2, 25.6):
        m.tube("root", (7.5, y, -6.5), (6, y, -3), .8, "brass")
    m.tube("root", (-7.5, 22.6, -6.5), (-4.4, 22.6, -.4), .8, "brass")
    B("root", (-6.6, 3.2, -7.8), (6.6, 11.4, -4.6), G, art={"f": rivets(3)}); B("root", (-6, 11.4, -7.4), (-1, 14.4, -5), "iron")
    # frasco que enche gota a gota
    B("root", (2.8, 3.2, 1.2), (7.2, 3.8, 5.6), "wood"); m.glass("root", 5, 3.4, 1.7, 3.8, 7.8, 8); m.ring("root", 5, 3.4, 1.9, 7.6, 8.4, .6, "brass"); m.cyl("vial", 5, 3.4, 1.35, 3.8, 7.2, "liq:7be0b4")
    B("drop", (4.65, 8.2, 3.05), (5.35, 9.2, 3.75), "liq:7be0b4")
    m.work("flame", "scale", lambda t: (1 + .1 * sin(TAU * t * 3), 1 + .22 * abs(sin(TAU * t * 2.25)), 1 + .1 * cos(TAU * t * 3)))
    m.work("liquid", "scale", lambda t: (1, 1 + .05 * sin(TAU * t * 1.5), 1))
    m.work("drop", "pos", lambda t: (0, -4.4 * ((t % 1) ** 2), 0))
    m.proc("vial", "scale", lambda p: (1, max(.03, p), 1))
    m.emit((-3.2, 14, 1), (0, 4, 0), ["ffd27a", "ffe8b0"], .75, 2.6, 9, 1.1, alpha=.9); m.emit((-3.2, 18.5, 1), (0, 6, 0), ["e8d8c0"], .7, .8, 5, .8, grow=.8, alpha=.45)
    return m


def centrifuga():
    m = Model("centrifuge", 32, 4.0, (1, 1))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("lid", (0, 12.6, -6.6), "root"); m.bone("rotor", (0, 8, 0), "root"); m.bone("needle", (0, 0, 0), "root")
    for x in (-5, 5):
        for z in (-5, 5):
            m.cyl("root", x, z, 1.5, 0, 1.6, "rubber")
    m.cyl("root", 0, 0, 7.6, 1.4, 2.6, "iron"); m.ring("root", 0, 0, 7.4, 2.4, 11, 1.7, G); m.ring("root", 0, 0, 7.8, 3.6, 4.6, 1, "brass"); m.ring("root", 0, 0, 7.9, 10.8, 12.4, 2.3, "steel")
    m.cyl("root", 0, 0, 6.2, 2.6, 4.4, "iron")
    # rotor conico com 8 tubos inclinados
    m.cyl("rotor", 0, 0, 1.6, 4.4, 10.2, "steel"); m.cyl("rotor", 0, 0, 4.2, 5.4, 7.6, "steel"); m.cyl("rotor", 0, 0, 3, 7.6, 8.8, "steel"); m.cyl("rotor", 0, 0, 1, 10.2, 11, "red")
    for k in range(8):
        a, c = k * 45, ("e04a4a", "e8b84a")[k % 2]
        for (r0, y0, r1, y1, th, mt) in ((4.6, 6, 3.7, 8.2, 1.3, "liq:" + c), (3.7, 8.2, 3.0, 9.8, 1.3, "liq:f2dfb0"), (3.0, 9.8, 2.7, 10.6, 1.0, "c:3a6fb0")):
            q = math.radians(a); m.tube("rotor", (r0 * sin(q), y0, r0 * cos(q)), (r1 * sin(q), y1, r1 * cos(q)), th, mt)
    # tampa: aro de latao com vidro, dobradica atras
    m.ring("lid", 0, 0, 7.6, 12.4, 13.6, 1.6, "brass"); B("lid", (-5.9, 13, -5.9), (5.9, 13.1, 5.9), "glass"); B("lid", (-1.8, 12.6, 6.8), (1.8, 13.8, 8.4), "red"); B("lid", (-2.6, 12, -8.2), (2.6, 13.8, -6.4), "iron")
    # painel frontal inclinado
    def face(t):
        for x, c in ((1, "5fd068"), (3, "f0b840")):
            t.px(x, 1, c, True)
        for x in range(1, t.w - 1):
            t.px(x, 3, "131216")
        for i, x in enumerate((1, 2, 3, 4)):
            t.px(x, 3, "ff9a3a", True)
    B("root", (-4.4, 3, 6), (4.4, 9.8, 8), GD, rot=(-8, 0, 0)); B("root", (-3.8, 5.6, 7.8), (1.6, 9.4, 8.5), "iron", art={"f": face}, rot=(-8, 0, 0), pivot=(0, 6.4, 7))
    m.disc("root", (3, 7.6), 1.1, 7.6, 8.8, "brass", n=1); B("root", (-3.6, 3.6, 7.4), (3.6, 5, 8.3), "hazard")
    # ventilacao lateral
    for k in range(4):
        for s in (-1, 1):
            B("root", (s * 7.2, 5.4 + k * 1.3, -2.4), (s * 7.75, 6.1 + k * 1.3, 2.4), "rubber")
    m.work("rotor", "rot", lambda t: (0, 720 * t, 0))
    m.proc("lid", "rot", lambda p: (-62 * (1 - ramp01(p, .02, .14) + ramp01(p, .88, .98)), 0, 0))
    m.work("root", "pos", lambda t: (.07 * sin(TAU * t * 7.5), 0, .07 * cos(TAU * t * 7.5)))
    return m


def sequenciador():
    m = Model("dna_sequencer", 33, 4.0, (2, 2))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("paper", (9, 13.6, 7), "root"); m.bone("reel_l", (4.6, 30, -3), "root"); m.bone("reel_r", (12.2, 30, -3), "root"); m.bone("scan", (-8, 17, 0), "root")
    # movel
    B("root", (-15, 0, -7), (15, 1.6, 6), "iron"); B("root", (-16, 1.6, -8), (16, 11, 7), G, faces={"f": GD}); B("root", (-16, 11, -8), (16, 12.6, 8), "brass", faces={"t": "steel"})
    B("root", (-14.6, 2.6, 6.8), (-2, 10, 7.6), G, art={"f": both(rivets(5), pattern(["bbbb"], {"b": "cfa642"}, 4, 1))}); B("root", (-9.4, 5.6, 7.6), (-7.2, 6.6, 8.3), "brass")
    for k in range(5):
        B("root", (0, 3 + k * 1.4, 6.8), (6.4, 3.8 + k * 1.4, 7.5), "rubber")
    # placa de gel em pe, iluminada por tras, com 4 raias
    B("root", (-15.4, 12.6, -6), (-.6, 14.6, 2), "iron"); B("root", (-15.4, 14.4, -5.4), (-13.4, 31, -1), G); B("root", (-2.6, 14.4, -5.4), (-.6, 31, -1), G); B("root", (-15.8, 30.4, -5.8), (-.2, 32, -.6), "brass", art={"f": rivets(5)})
    B("root", (-13.4, 14.6, -5), (-2.6, 30.4, -3.4), "lit:2a4fa8", skip="lrtd"); B("root", (-13.4, 14.4, -1.6), (-2.6, 30.6, -1.5), "glass")
    for i in range(4):
        x = -12.6 + i * 2.55
        B("root", (x - .25, 14.8, -3.45), (x - .05, 30.2, -3.2), "rubber"); B("root", (x + .3, 29.4, -3.4), (x + 1.7, 30.4, -1.8), "steel")
        for k in range(5):
            b = f"band_{i}{k}"
            m.bone(b, (x + 1, 29, -3), "root"); B(b, (x + .15, 28.4, -3.4), (x + 1.85, 28.9 + .5 * ((k + i) % 2), -2.5), BASES[i])
            q = .06 + k * .15 + ((i * 7 + k * 3) % 5) * .022
            m.proc(b, "pos", lambda p, q=q, k=k: (0, -min(13.2 - k * 2.4, clamp((p - q) / .5) * 15), 0)); m.proc(b, "scale", lambda p, q=q: (1, 1, 1) if p > q else (0, 0, 0))
    B("scan", (-14, 16, -1.4), (-2, 17, -.4), "red"); B("scan", (-14.6, 15.6, -1.6), (-13.2, 17.4, 0), "iron"); B("scan", (-2.8, 15.6, -1.6), (-1.4, 17.4, 0), "iron")
    m.proc("scan", "pos", lambda p: (0, 12 * (.5 - .5 * cos(TAU * 2 * p)), 0))
    # monitor de tubo
    scr = pattern([".g...b...y..", "ggg.bbb.yyy.", "...r........", ".rrrrr..rr..", "............", "g.gg.g.ggg.g", "gggggggggggg"], {"g": "5fd068", "b": "4f9df0", "y": "f0b840", "r": "e8574a"}, 0, 1, "gbyr")
    def screen(t):
        t.rect(0, 0, t.w, t.h, "0c1a16", True); scr(t)
    B("root", (1.6, 16.6, -5.6), (15.2, 27.6, 1.4), G); B("root", (3, 17.8, -7.6), (13.8, 26.4, -5.6), GD); B("root", (1.2, 16.2, 1.2), (15.6, 28, 3), "bone", art={"f": rivets(12)}); B("root", (2.6, 18, 2.6), (14.2, 26.8, 3.25), "rubber", art={"f": screen})
    # rolos de fita em cima
    B("root", (3, 27.6, -5), (13.8, 28.6, 0), "iron"); 
    for b, x in (("reel_l", 4.6), ("reel_r", 12.2)):
        m.disc(b, (x, 31), 2.6, -3.6, -2.4, "steel"); m.disc(b, (x, 31), .9, -2.4, -1.8, "red", n=1); m.disc(b, (x, 31), 1.7, -3.9, -3.6, "rubber"); m.bones[[q["name"] for q in m.bones].index(b)]["pivot"] = [x, 31, -3]
        B(b, (x - .4, 31.4, -2.45), (x + .4, 33, -2.2), "rubber")
        m.work(b, "rot", lambda t: (0, 0, -180 * t))
    B("root", (4.6, 33, -3.3), (12.2, 33.3, -2.7), "rubber")
    # impressora que cospe a fita com a sequencia, e teclado
    B("root", (3.6, 12.6, -2), (14.4, 16.2, 5.6), "iron", art={"f": lambda t: t.rect(1, 1, 9, 1, "0c0b0d")})
    letters = pattern(["gbyr" * 2, "", "ybgg" * 2, "", "rgby" * 2, "", "bbry" * 2, "", "grgb" * 2, ""], {"g": "3f9a48", "b": "3a78c0", "y": "c08a20", "r": "b8402c"}, 0, 1)
    m.bones[1]["pivot"] = [9, 14.4, 5.6]
    B("paper", (5, 14.3, 5.6), (13, 14.5, 7.9), "m:f4ecd8"); B("paper", (5, 4.6, 7.8), (13, 14.5, 8), "m:f4ecd8", art={"f": letters})
    m.proc("paper", "scale", lambda p: (1, max(.08, ramp01(p, .55, .95)), 1))
    B("root", (-13.6, 12.6, 3), (-3, 13.6, 7.4), "bone", rot=(6, 0, 0), art={"t": pattern(["k.k.k.k.k", "", "k.k.k.k.k", ".kkkkk"], {"k": "4a4642"}, 1, 0)})
    return m


def purificador():
    m = Model("dna_purifier", 34, 4.0, (1, 2))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("out", (0, 2.8, 2), "root"); m.bone("wheel", (6.6, 13, 4), "root")
    B("root", (-8, 0, -7), (8, 1.8, 7), G); B("root", (-7.4, 1.8, -6.4), (7.4, 2.6, 6.4), "brass", faces={"t": "steel"})
    for x in (-7.6, 6.2):
        B("root", (x, 2, -6.8), (x + 1.4, 31, -5.4), "brass")
    B("root", (-8, 30, -7.2), (8, 31.4, -5), "brass"); B("root", (-6.2, 2.6, -6.6), (6.2, 30, -5.8), GD, art={"f": rivets(5)})
    # funil de entrada com o DNA turvo
    m.ring("root", -2.6, 0, 4, 30, 31.6, 1, "brass")
    cols = [(-2.6, 22.2, "8a6a34", "bone"), (2.6, 13.4, "a8b04a", "m:3a3a3e"), (-2.6, 4.8 + 1.2, "7fd8e8", "m:e8eef0")]
    for i, (x, y, c, bed) in enumerate(cols):
        m.ring("root", x, 0, 4.4, y - .8, y + .4, 1.4, "brass"); m.ring("root", x, 0, 4.4, y + 6.6, y + 7.8, 1.4, "brass"); m.glass("root", x, 0, 4, y + .4, y + 6.6)
        m.cyl("root", x, 0, 4.1, y - .7, y + .3, "iron"); m.cyl("root", x, 0, 3.6, y + .4, y + 2.6, bed)                     # leito do filtro
        b = f"liq_{i}"; m.bone(b, (x, y + 2.6, 0), "root"); m.cyl(b, x, 0, 3.6, y + 2.6, y + 6.2, "liq:" + c)
        m.proc(b, "scale", lambda p, i=i: (1, max(.06, ramp01(p, .02 + .26 * i, .2 + .26 * i) - .92 * ramp01(p, .3 + .26 * i, .55 + .24 * i)), 1))
        m.tube("root", (x, y + 3.5, -4), (x, y + 3.5, -6), 1.4, "iron")
        # torneira que leva a proxima coluna
        nx = cols[i + 1][0] if i < 2 else 3
        yy = y - 1.2 if i < 2 else y - 1.5
        if i < 2:
            m.pipe("root", [(x, y, 0), (x, yy, 0), (nx, yy, 0), (nx, y - 2, 0)], 1.2, CU)
            B("root", (-.8, yy - .8, -.8), (.8, yy + .8, .8), "brass"); B("root", (-.3, yy - .3, .8), (.3, yy + .3, 2.4), "steel"); B("root", (-1.5, yy - .4, 2.2), (1.5, yy + .4, 2.9), "red")
        else:
            m.pipe("root", [(x + 3.8, y + 1, 1), (4, y + 1, 1), (4, y + 4.4 - 4.6, 2)], 1.1, CU)
    # frasco final cristalino
    B("root", (1.6, 2.6, 0), (6.4, 3, 4.8), "wood"); m.glass("root", 4, 2.4, 1.7, 3, 5.4); m.cyl("out", 4, 2.4, 1.35, 3, 5.2, "liq:a8f0f8"); m.bones[1]["pivot"] = [4, 3, 2.4]
    m.proc("out", "scale", lambda p: (1, max(.03, ramp01(p, .74, .98)), 1))
    # bomba lateral e manometro
    m.disc("wheel", (6.2, 25.4), 2, 1, 2.2, "red", n=2); m.disc("wheel", (6.2, 25.4), .8, 2.2, 2.9, "brass", n=1); m.bones[2]["pivot"] = [6.2, 25.4, 1.6]; m.tube("root", (6.2, 25.4, 1), (6.2, 25.4, -6), 1.2, "steel")
    B("root", (3.6, 23.2, -6), (7.6, 27.6, -3), "iron")
    m.disc("root", (-5.2, 17.6), 2.2, -4.6, -3.2, "brass"); B("root", (-6.7, 16.1, -3.3), (-3.7, 19.1, -2.9), "bone", art={"f": pattern([".rr", "g..", "g.k"], {"r": "c94232", "g": "2f7a4a", "k": "2b2a30"})}); m.tube("root", (-5.2, 17.6, -4.6), (-5.2, 17.6, -6), 1, "brass")
    m.work("wheel", "rot", lambda t: (0, 0, -90 * t))
    m.emit((2.6, 21.4, 0), (0, -2.4, 0), ["b0903a"], .6, .3, 4, 2, .25, .55); m.emit((-2.6, 12.8, 0), (0, -1.6, 0), ["b8d070"], .6, .3, 4, 2, .5, .78); m.emit((4, 6.4, 2.4), (0, -2.2, 0), ["c8f8ff"], .5, .1, 3, 2, .74, .98)
    m.emit((-2.6, 25.5, 0), (0, 3, 0), ["c0a060"], .5, 2.6, 5, 1, .05, .5); m.emit((-2.6, 9, 0), (0, 3, 0), ["dffcff"], .5, 2.6, 5, 1, .55, .98)
    return m


def geladeira():
    m = Model("dna_fridge", 35, 4.0, (1, 2))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("lid", (0, 23.4, 0), "root"); m.bone("basket", (0, 20, 0), "root"); m.bone("needle", (0, 14, 7.6), "root")
    for k in range(4):
        a = math.radians(45 + 90 * k); x, z = 6 * cos(a), 6 * sin(a)
        B("root", (x - .8, 0, z - .8), (x + .8, 1.8, z + .8), "rubber")
    m.cyl("root", 0, 0, 7.4, 1.4, 2.8, "iron"); W = "c:7e929c"
    m.cyl("root", 0, 0, 7, 2.8, 17.6, W); m.ring("root", 0, 0, 7.3, 5, 6.2, .8, "brass"); m.ring("root", 0, 0, 7.3, 14.8, 16, .8, "brass"); m.cyl("root", 0, 0, 5.8, 17.6, 19.2, W)
    m.ring("root", 0, 0, 4.4, 19, 22.6, .9, "steel"); m.ring("root", 0, 0, 4.9, 21.8, 23, 1.2, "brass"); m.cyl("root", 0, 0, 3.5, 19, 21.2, "lit:9fe4ff")
    # tampa com rolha isolante e alca
    m.cyl("lid", 0, 0, 5.2, 23, 24.8, G); m.cyl("lid", 0, 0, 3.4, 20.6, 23, "bone"); m.cyl("lid", 0, 0, 2.6, 24.8, 25.8, GD); B("lid", (-2.4, 25.8, -.5), (-1.6, 27.6, .5), "brass"); B("lid", (1.6, 25.8, -.5), (2.4, 27.6, .5), "brass"); B("lid", (-2.4, 27.4, -.6), (2.4, 28.4, .6), "red")
    # cesto com frascos congelados
    m.cyl("basket", 0, 0, 2.9, 14, 14.6, "steel")
    for k in range(6):
        a = TAU * k / 6; x, z = 2 * cos(a), 2 * sin(a)
        B("basket", (x - .65, 14.6, z - .65), (x + .65, 18.4, z + .65), "liq:" + ("7fe0c0", "8ab8f0", "f0c070")[k % 3]); B("basket", (x - .75, 18.4, z - .75), (x + .75, 19.3, z + .75), "c:3a6fb0" if k % 2 else "red")
    B("basket", (-.3, 14.4, -.3), (.3, 21, .3), "steel")
    # placa frontal: floco de neve, termometro
    B("root", (-4, 7, 6.6), (4, 14, 7.7), G, art={"f": both(rivets(6), pattern(["..w..", "w.w.w", ".www.", "w.w.w", "..w.."], {"w": "dff6ff"}, 1, 1, "w"))}); B("root", (2.2, 8, 7.6), (3, 13.2, 8), "bone"); B("root", (2.35, 8.2, 7.9), (2.85, 10, 8.15), "lit:4f9df0")
    # valvula e mangueira gelada ate o cilindrinho
    m.pipe("root", [(5, 18.6, -3), (7.2, 18.6, -5), (7.2, 9, -6.4)], 1.1, "rubber"); m.cyl("root", 6, -6, 1.9, 1.6, 9.6, "c:3a6fb0"); m.cyl("root", 6, -6, 1.1, 9.6, 11, "brass")
    m.tube("root", (-4.4, 18.6, -2), (-6.8, 20.8, -3), 1, "brass"); B("root", (-8, 20.4, -3.6), (-5.8, 21.4, -2.4), "red")
    # gelo na borda
    for k in range(5):
        a = math.radians(20 + 63 * k); B("root", (4.9 * cos(a) - .5, 20 - k % 3, 4.9 * sin(a) - .5), (4.9 * cos(a) + .5, 22, 4.9 * sin(a) + .5), "m:dff2fa")
    up = lambda p: ramp01(p, .1, .3) - ramp01(p, .75, .95)
    m.proc("lid", "pos", lambda p: (-3.6 * up(p) ** 2, 7 * up(p), -3 * up(p) ** 2)); m.proc("lid", "rot", lambda p: (0, 0, 24 * up(p))); m.proc("basket", "pos", lambda p: (0, 7.4 * (ramp01(p, .28, .46) - ramp01(p, .6, .76)), 0))
    m.emit((0, 23, 0), (0, 2.6, 0), ["e4f6fc", "c8e8f4"], 1.5, 3.4, 10, .8, .16, .9, 1.2, .5); m.emit((0, 22.6, 3.8), (0, -9, 3), ["e4f6fc"], 1.3, 3, 8, .6, .16, .9, 1.4, .45)
    return m


def arquivo():
    m = Model("sample_archive", 36, 4.0, (1, 2))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("drawer", (0, 17, 5), "root")
    B("root", (-8, 0, -7.6), (8, 1.8, 6.6), "wood"); B("root", (-8, 28.6, -8), (8, 30.4, 7.4), "wood"); B("root", (-7.2, 1.8, -7), (7.2, 28.6, -5.6), "wood")
    for x in (-7.8, 6.4):
        B("root", (x, 1.8, -7), (x + 1.4, 28.6, 6), "wood")
    B("root", (-.6, 1.8, -5.6), (.6, 28.6, 5.6), "wood")
    items = ["liq:e89a2e", "bone", "stone", "liq:7be0b4", "m:7a5a3a", "liq:e04a4a", "bone", "liq:8ab8f0", "stone", "liq:e89a2e"]
    for j in range(5):
        y = 2.2 + j * 5.3
        B("root", (-6.4, y - .5, -5.6), (6.4, y + .1, 5.4), "wood")
        for i, x in enumerate((-6.3, .7)):
            b = "drawer" if (i, j) == (1, 3) else "root"
            B(b, (x + .1, y + .15, -4.6), (x + 5.5, y + .7, 5.6), "c:8a5a30", faces={"t": "m:c9b48a"}); B(b, (x, y + .1, 5.4), (x + 5.6, y + 1.3, 6.6), "c:7a4a26"); B(b, (x, y + 3.7, 5.4), (x + 5.6, y + 4.7, 6.6), "c:7a4a26")
            for xx in (x, x + 4.8):
                B(b, (xx, y + 1.3, 5.4), (xx + .8, y + 3.7, 6.6), "c:7a4a26")
            B(b, (x + .7, y + 1.2, 6), (x + 4.9, y + 3.8, 6.1), "glass"); B(b, (x + 2.2, y + .2, 6.6), (x + 3.4, y + 1, 7.4), "brass"); B(b, (x + 1.6, y + 3.8, 6.6), (x + 4, y + 4.6, 6.85), "bone")
            for q in range(2 if b == "root" else 4):
                k = (i * 5 + j * 3 + q) % 10; xx = x + 1 + (q % 2) * 2.1; z = 3.4 - 3 * (q // 2)
                if "liq" in items[k]:
                    B(b, (xx, y + .7, z - .8), (xx + 1.4, y + 2.6, z + .8), items[k]); B(b, (xx + .1, y + 2.6, z - .7), (xx + 1.3, y + 3.2, z + .7), "c:5a3a22")
                else:
                    B(b, (xx - .1, y + .7, z - .9), (xx + 1.5, y + 2.2, z + .8), items[k], rot=(0, 24, 6))
    # cornija, cranio de compsognato e escadinha de livros
    B("root", (-7, 30.4, -7), (7, 31.2, 6.4), "wood")
    B("root", (-5.6, 31.2, -1.4), (-2.4, 33.8, 1.6), "bone"); B("root", (-5, 31.2, 1.6), (-3, 32.8, 4.6), "bone"); B("root", (-2.6, 32.2, .2), (-2.2, 33.2, 1.2), "rubber"); B("root", (-5.8, 32.2, .2), (-5.4, 33.2, 1.2), "rubber")
    for k, (c, h) in enumerate((("c:7a2436", 4.4), ("c:35563f", 5), ("c:2c4a78", 4), ("c:a8782e", 4.8))):
        B("root", (.4 + k * 1.4, 31.2, -3), (1.7 + k * 1.4, 31.2 + h, 1), c, art={"f": lambda t: t.rect(0, 1, t.w, 1, "cfa642")}, rot=(0, 0, 9 if k == 3 else 0))
    m.proc("drawer", "pos", lambda p: (0, 0, 7.5 * (ramp01(p, .12, .34) - ramp01(p, .7, .92))))
    return m


ALL = [extrator, centrifuga, sequenciador, purificador, geladeira, arquivo]
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) < 3 or f.__name__ in sys.argv[2:]:
            f().save(sys.argv[1])
