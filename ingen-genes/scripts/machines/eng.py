"""Engenharia genetica: grafite, latao e luz colorida das 4 bases."""
import math, sys
from kit import *

sin, cos, TAU = math.sin, math.cos, 2 * math.pi
K, KD = "c:4a4d58", "c:33353f"          # grafite
CU = "c:b8653a"
HX = ("5fd068", "4f9df0", "f0b840", "e8574a")   # A C G T
BASES = tuple("lit:" + h for h in HX)


def mesa():
    m = Model("genetic_workbench", 41, 4.0, (2, 2))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("helix", (0, 14, -1), "root"); m.bone("ring", (0, 22, -1), "root"); m.bone("arm", (8.6, 13, -4), "root")
    B("root", (-13, 0, -6), (13, 1.8, 5), "iron"); B("root", (-11, 1.8, -5), (11, 9, 3), KD, art={"f": rivets(5)})
    for x in (-14, 11.4):
        B("root", (x, 0, -7), (x + 2.6, 10, 6), K, art={"f": rivets(8)})
    B("root", (-16, 9, -8), (16, 11.4, 7), K, faces={"f": "brass"})
    # console inclinado com as 4 teclas de base e a fileira de 72 letras
    def keys(t):
        for x in range(1, t.w - 1):
            t.px(x, 1, HX[(x * 7 // 3) % 4], True)
        for i, h in enumerate(HX):
            t.rect(3 + i * 7, 3, 4, 2, h, True)
    B("root", (-15.4, 11.2, 1), (15.4, 12.8, 8), KD, rot=(16, 0, 0), art={"t": keys})
    # cilindro de vidro com a helice
    m.cyl("root", 0, -1, 7, 11.2, 13, "brass"); m.cyl("root", 0, -1, 5.6, 13, 13.8, "iron"); m.glass("root", 0, -1, 6.2, 13, 30); m.cyl("root", 0, -1, 6.8, 30, 31.6, "brass"); m.cyl("root", 0, -1, 4, 31.6, 32.8, K)
    m.helix("helix", 0, -1, 3.8, 14.6, 29.2, 1.0, 1.62)
    m.ring("ring", 0, -1, 7.2, 21.4, 22.4, .8, "red"); B("ring", (-1, 20.8, 5.4), (1, 23, 6.8), "iron"); B("ring", (-.5, 21.5, 5), (.5, 22.3, 5.6), "lit:ff5a4a")
    for x in (-7.4, 6.6):
        B("root", (x, 12.8, -1.4), (x + .8, 30.4, -.6), "steel")
    # monitores laterais
    def gr(rows, bg="0c1418"):
        return lambda t: (t.rect(0, 0, t.w, t.h, bg, True), pattern(rows, {"g": HX[0], "b": HX[1], "y": HX[2], "r": HX[3]}, 1, 1, "gbyr")(t))
    B("root", (-15.6, 13.6, -6), (-9, 22, -3.4), K, rot=(0, 24, 0)); B("root", (-15, 14.6, -3.5), (-9.6, 21.2, -3), "rubber", art={"f": gr(["r..", "rr.b", ".ggb", "yyg", "y..g"])}, rot=(0, 24, 0), pivot=(-12.3, 17.8, -4.7)); B("root", (-13, 11.4, -6), (-11.4, 13.8, -4), "iron")
    # braco editor
    B("root", (8.4, 11.4, -5.8), (12.2, 13, -2.2), "iron"); m.pipe("arm", [(10.3, 13, -4), (11.4, 20, -3.4), (7.4, 23.4, -1.6)], 1.3, "brass"); B("arm", (10.4, 19, -4.4), (12.4, 21, -2.4), "red"); m.tube("arm", (7.4, 23.4, -1.6), (5.4, 22.4, -1.2), .7, "steel"); m.bones[3]["pivot"] = [10.3, 13, -4]
    # frascos das bases
    for i, h in enumerate(HX):
        B("root", (-8.6 + i * 4.6, 3, 3), (-5.6 + i * 4.6, 7.4, 4.8), "liq:" + h); B("root", (-8.9 + i * 4.6, 7.4, 2.8), (-5.3 + i * 4.6, 8.4, 5), "brass"); B("root", (-8.9 + i * 4.6, 2.2, 2.8), (-5.3 + i * 4.6, 3, 5), "brass")
    m.work("helix", "rot", lambda t: (0, 90 * t, 0)); m.proc("ring", "pos", lambda p: (0, 6 * sin(TAU * p * 2), 0)); m.work("arm", "rot", lambda t: (3 * sin(TAU * t / 2), 6 * sin(TAU * t / 4), 0))
    m.emit((0, 14.4, -1), (0, 14, 0), list(HX), .45, 4.6, 10, .5)
    return m


def sintetizador():
    m = Model("nucleotide_synthesizer", 42, 4.0, (2, 2))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("fill", (0, 3.6, 4.6), "root"); m.bone("gear", (0, 20, 1), "root")
    B("root", (-16, 0, -7), (16, 2.6, 8), K, faces={"f": KD}, art={"f": rivets(6)}); B("root", (-15.4, 2.6, -6.4), (15.4, 3.2, 7.4), "steel")
    for x in (-15.6, 13.6):
        B("root", (x, 3, -6.4), (x + 2, 30, -4.4), "brass")
    B("root", (-16, 28.6, -6.8), (16, 30.8, -3), K, art={"f": rivets(6)}); B("root", (-13.6, 3.2, -6.2), (13.6, 28.6, -5.2), KD)
    for i, (x, h) in enumerate(zip((-11.4, -4.2, 4.2, 11.4), HX)):
        dz = -.6 if i in (0, 3) else -1.6
        m.ring("root", x, dz, 3.4, 11.4, 12.6, 1.4, "brass"); m.cyl("root", x, dz, 3.1, 11.2, 12, "iron"); m.glass("root", x, dz, 3, 12.6, 22.4); m.ring("root", x, dz, 3.4, 22.4, 23.6, 1.6, "brass")
        b = f"liq_{i}"; m.bone(b, (x, 12.2, dz), "root"); m.cyl(b, x, dz, 2.6, 12.2, 21, "liq:" + h)
        q = f"piston_{i}"; m.bone(q, (x, 21, dz), "root"); m.cyl(q, x, dz, 2.6, 21.1, 22.4, "steel"); B(q, (x - .6, 22.4, dz - .6), (x + .6, 31, dz + .6), "steel"); B(q, (x - 1.6, 30.6, dz - 1.6), (x + 1.6, 32, dz + 1.6), "c:" + h)
        ph = i / 4
        f = lambda t, ph=ph: max(0, sin(TAU * (t / 4 - ph))) ** 2
        m.work(q, "pos", lambda t, f=f: (0, -5 * f(t), 0)); m.work(b, "scale", lambda t, f=f: (1, 1 - 5 / 8.8 * f(t), 1))
        # letra luminosa na base de cada cilindro
        L = (["ggg", "g.g", "ggg", "g.g"], ["ggg", "g..", "g..", "ggg"], ["gg.", "g..", "g.g", "ggg"], ["ggg", ".g.", ".g.", ".g."])[i]
        B("root", (x - 2.5, 4.8, dz + 1.4), (x + 2.5, 11, dz + 3), K, art={"f": both(lambda t: t.rect(0, 0, 5, t.h, "17181d"), pattern(L, {"g": h}, 1, 1, "g"))}); B("root", (x - 2, 3.2, dz - 2), (x + 2, 11.2, dz + 1.4), "iron")
    # coletor: canos coloridos descendo ate o bico
        m.pipe("root", [(x, 10.4, dz), (x, 9, dz)], 1, "brass")
    m.pipe("root", [(-11.4, 12, 2.6), (-11.4, 12, 4.6), (0, 12, 4.6)], 1.1, "c:" + HX[0]); m.pipe("root", [(11.4, 12, 2.6), (11.4, 12, 4.6), (0, 12, 4.6)], 1.1, "c:" + HX[3])
    m.pipe("root", [(-4.2, 12, 1.6), (-4.2, 13.6, 4.6), (0, 13.6, 4.6)], 1.1, "c:" + HX[1]); m.pipe("root", [(4.2, 12, 1.6), (4.2, 13.6, 4.6), (0, 13.6, 4.6)], 1.1, "c:" + HX[2])
    B("root", (-2, 11, 2.8), (2, 15, 6.6), "brass", art={"f": rivets(2)}); B("root", (-1.2, 9.6, 3.6), (1.2, 11, 5.8), "iron"); B("root", (-.6, 8.8, 4.1), (.6, 9.6, 5.3), "steel")
    m.glass("root", 0, 4.7, 1.8, 3.6, 7.4); m.ring("root", 0, 4.7, 2.1, 7.2, 8, .6, "brass"); m.cyl("fill", 0, 4.7, 1.45, 3.6, 7, "liq:c8a0f0"); m.cyl("root", 0, 4.7, 2.4, 3.1, 3.6, "wood"); m.bones[1]["pivot"] = [0, 3.6, 4.7]
    m.proc("fill", "scale", lambda p: (1, max(.03, p), 1))
    m.emit((0, 8.8, 4.7), (0, -3.4, 0), list(HX), .5, .15, 4, 2)
    return m


def unidor():
    m = Model("gene_splicer", 43, 4.0, (2, 1))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("arm_l", (-10, 13.4, -4), "root"); m.bone("arm_r", (10, 13.4, -4), "root"); m.bone("piece", (0, 14.8, 1.5), "root"); m.bone("scope", (0, 18, -3), "root")
    for x in (-15, 11):
        B("root", (x, 0, -7), (x + 4, 9.6, 6), KD, art={"f": rivets(3)}); B("root", (x - .4, 0, -7.4), (x + 4.4, 1.4, 6.6), "iron")
    B("root", (-11, 3, -6), (11, 7, -4.6), K); B("root", (-16, 9.6, -8), (16, 12, 8), K, faces={"f": "brass"}); B("root", (-15.4, 12, -7.4), (15.4, 12.5, 7.4), "steel")
    # lamina iluminada com a fita de DNA deitada e uma falha no meio
    B("root", (-10, 12.4, -1.6), (10, 13.4, 5), "iron"); B("root", (-9.2, 13.4, -.9), (9.2, 13.7, 4.3), "lit:bfe6ff")
    seq = [0, 3, 1, 2, 2, 0, None, None, 3, 0, 1, 1, 2, 3]
    for k, s in enumerate(seq):
        x = -8.6 + k * 1.32
        w = 1.1 * sin(k * .9)
        bn = "root" if s is not None else "piece"
        if s is None:
            s = k % 4
        for sg in (-1, 1):
            B(bn, (x - .7, 14.3 + sg * w * .5, 1.7 + sg * 1.7 - .45), (x + .7, 15.2 + sg * w * .5, 1.7 + sg * 1.7 + .45), "bone" if bn == "root" else "c:e8c04a")
        B(bn, (x - .32, 14.4, .4), (x + .32, 15, 1.7), BASES[s]); B(bn, (x - .32, 14.4, 1.7), (x + .32, 15, 3), BASES[3 - s])
    m.bones[3]["pivot"] = [.3, 14.8, 1.7]
    # dois bracos articulados com agulha
    for s, b in ((-1, "arm_l"), (1, "arm_r")):
        x = s * 10.6
        m.cyl("root", x, -4, 2.4, 12.4, 14, "brass"); m.bones[[q["name"] for q in m.bones].index(b)]["pivot"] = [x, 14, -4]
        m.tube(b, (x, 14, -4), (x + s * 1.4, 21, -2.6), 1.6, "c:e0782e"); B(b, (x + s * 1.4 - 1.2, 20, -3.8), (x + s * 1.4 + 1.2, 22.2, -1.4), "iron")
        m.tube(b, (x + s * 1.4, 21, -2.6), (s * 4.6, 20.4, .6), 1.3, "c:e0782e"); B(b, (s * 4.6 - .9, 19.4, -.3), (s * 4.6 + .9, 21.2, 1.5), "iron"); m.tube(b, (s * 4.6, 20, .6), (s * 2.2, 16.2, 1.6), .7, "steel")
        m.pipe(b, [(x + s * .9, 14.6, -5), (x + s * 2.6, 21.8, -3.6), (s * 5, 22.2, -.4)], .5, "rubber")
    # microscopio atras
    B("root", (-2.6, 12.4, -7.6), (2.6, 22, -5.4), K, art={"f": rivets(3)}); B("root", (-2.2, 20.4, -5.4), (2.2, 23.4, -1.2), K); m.cyl("scope", 0, -.6, 1.7, 17.8, 25.6, "bone"); m.cyl("scope", 0, -.6, 1.1, 16.4, 17.8, "brass"); m.cyl("scope", 0, -.6, 2, 21, 22, "brass"); m.tube("scope", (0, 25.4, -.6), (0, 28.4, 1.8), 1.8, "rubber"); m.disc("root", (3, 21.6), 1.3, -4.4, -2.6, "brass", n=1)
    # bandeja com pecas coloridas
    B("root", (-15, 12.4, 1), (-11, 13.4, 6.6), "iron")
    for i in range(4):
        B("root", (-14.4 + (i % 2) * 1.6, 13.4, 1.8 + (i // 2) * 2.2), (-13.2 + (i % 2) * 1.6, 14.1, 3.2 + (i // 2) * 2.2), BASES[i])
    B("root", (11.4, 12.4, 2), (15, 14.4, 6.4), KD, art={"t": pattern(["g.r", "...", "g.r"], {"g": HX[0], "r": HX[3]}, 0, 0, "gr")})
    mv = lambda p: ramp01(p, .08, .6)
    m.proc("piece", "pos", lambda p: (0, 5 * (1 - mv(p)) + .25 * sin(p * 50) * (1 - mv(p)), 0)); m.proc("piece", "rot", lambda p: (0, 60 * (1 - mv(p)), 0))
    m.proc("arm_l", "rot", lambda p: (0, 0, 10 * (1 - mv(p)) + 12 * ramp01(p, .75, .9))); m.proc("arm_r", "rot", lambda p: (0, 0, -10 * (1 - mv(p)) - 12 * ramp01(p, .75, .9))); m.work("scope", "pos", lambda t: (0, .35 * sin(TAU * t / 2), 0))
    m.emit((.3, 15, 1.7), (0, 3, 0), ["fff2a0", "f0b840"], .5, 1.6, 8, 2.5, .58, .74)
    return m


def hibridos():
    m = Model("hybrid_composer", 44, 4.0, (3, 2))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("mix", (0, 8, 0), "root"); m.bone("flow", (0, 0, 0), "root"); m.bone("coil", (0, 27, 0), "root")
    CA, CB = "3fbf6a", "e8843a"
    B("root", (-24, 0, -7), (24, 2.4, 7), K, faces={"f": KD}, art={"f": rivets(6)})
    for i, (x, c) in enumerate(((-16, CA), (16, CB))):
        m.cyl("root", x, 0, 6.8, 2.4, 5, "brass"); m.cyl("root", x, 0, 5.8, 5, 5.8, "iron"); m.glass("root", x, 0, 5.8, 5.6, 22); m.ring("root", x, 0, 6.5, 21.8, 23.4, 2, "brass"); m.cyl("root", x, 0, 5, 22.4, 25, K); m.cyl("root", x, 0, 2.4, 25, 26.6, "red" if i else "c:35a05c")
        h, b = f"helix_{i}", f"liq_{i}"; m.bone(h, (x, 6, 0), "root"); m.bone(b, (x, 5.8, 0), "root")
        m.helix(h, x, 0, 3, 7, 21, .8, 1.75, back="lit:" + c, pairs=True); m.cyl(b, x, 0, 5.2, 5.8, 7.4, "liq:" + c)
        m.work(h, "rot", lambda t, i=i: (0, 90 * t * (1 if i else -1), 0))
        # placa com a silhueta: garra e chifre
        art = (["w.w.w", "w.w.w", ".www.", ".www."], ["w...w", "ww.ww", ".www.", "..w.."])[i]
        B("root", (x - 3.6, .8, 6.8), (x + 3.6, 5.8, 7.8), "brass", art={"f": pattern(art, {"w": "2b2a30"}, 1, 0)})
        # canos grossos ate o tanque do meio, com janelinhas de vidro
        s = -1 if x < 0 else 1
        m.pipe("root", [(x, 26, 0), (x, 29.4, 0), (s * 5, 29.4, 0), (s * 3.4, 27.6, 0)], 2, "brass"); m.pipe("root", [(s * 10.4, 9, 0), (s * 6, 9, 0)], 2.4, "brass")
        for k in range(4):
            f = f"slug_{i}{k}"; m.bone(f, (x, 29.4, 0), "root"); B(f, (x - 1, 28.2, -1.2), (x + 1, 30.6, 1.2), "lit:" + c)
            L = 11
            m.work(f, "pos", lambda t, k=k, s=s: (-s * (((t / 2 + k / 4) % 1) * L), 0, 0)); m.work(f, "scale", lambda t, k=k: (1, 1, 1) if .03 < (t / 2 + k / 4) % 1 < .97 else (0, 0, 0))
    # tanque central: as duas cores em espiral
    m.cyl("root", 0, 0, 8, 2.4, 6, KD); m.cyl("root", 0, 0, 7.6, 6, 7.6, "brass"); m.glass("root", 0, 0, 7, 7.4, 24.4); m.ring("root", 0, 0, 7.8, 24, 26, 2.6, "brass"); m.cyl("root", 0, 0, 5.6, 25, 27.6, K); m.cyl("root", 0, 0, 3.2, 27.6, 29.4, "brass")
    B("root", (-4.4, .8, 7), (4.4, 5.8, 9), K, art={"f": both(lambda t: t.rect(0, 0, t.w, t.h, "17181d"), pattern(["g.....y", ".g...y.", "..ppp..", "...p..."], {"g": CA, "y": CB, "p": "b070e8"}, 1, 0, "gyp"))})
    m.helix("mix", 0, 0, 4.6, 9, 23.4, 1, 1.6, back="lit:b070e8", th=1.5)
    for k in range(10):
        a = k * 36
        B("mix", (-.8, 8.4 + k * 1.5, 5), (.8, 10 + k * 1.5, 6.1), "lit:" + (CA if k % 2 else CB), rot=(0, a, 0), pivot=(0, 9, 0)); B("mix", (-.8, 8.4 + k * 1.5, 5), (.8, 10 + k * 1.5, 6.1), "lit:" + (CB if k % 2 else CA), rot=(0, a + 180, 0), pivot=(0, 9, 0))
    m.work("mix", "rot", lambda t: (0, 180 * t, 0)); m.proc("mix", "scale", lambda p: (max(.1, ramp01(p, .05, .5)),) * 2 + (max(.1, ramp01(p, .05, .5)),))
    m.emit((0, 8.6, 0), (0, 14, 0), [CA, CB, "b070e8"], .8, 5, 12, .7)
    return m


def mutacao():
    m = Model("mutation_chamber", 45, 4.0, (2, 2))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("door", (-10.6, 14, 6), "root"); m.bone("wheel", (0, 14, 9), "door"); m.bone("core", (0, 14, 0), "root"); m.bone("siren", (0, 30, 0), "root")
    LD, LL = "c:565a66", "c:6d717c"
    # cofre de chumbo oco (frente aberta redonda)
    B("root", (-15, 0, -7.6), (15, 3, 7), "iron"); B("root", (-16, 3, -8), (16, 26, -5.6), LD); B("root", (-16, 3, -5.6), (-9.6, 26, 5), LD, art={"f": rivets(4)}); B("root", (9.6, 3, -5.6), (16, 26, 5), LD, art={"f": rivets(4)}); B("root", (-9.6, 3, -5.6), (9.6, 5.2, 5), LD); B("root", (-9.6, 23.4, -5.6), (9.6, 26, 5), LD)
    B("root", (-16.4, 25.6, -8.2), (16.4, 28, 6), LL, art={"f": rivets(5)})
    for x, y, a in ((-8.2, 7, 45), (8.2, 7, -45), (-8.2, 21.6, -45), (8.2, 21.6, 45)):
        B("root", (x - 3.6, y - 1.6, -5), (x + 3.6, y + 1.6, 4.8), LD, rot=(0, 0, -a))
    B("root", (-9.4, 5.2, -5.7), (9.4, 23.4, -5.4), "lit:1f5a34")
    for x in (-15.6, 12.4):
        B("root", (x, 3.4, 4.8), (x + 3.2, 25.4, 5.8), "hazard")
    # nucleo radioativo pulsando em garras
    B("core", (-2, 12, -2), (2, 16, 2), "lit:8dff5a", rot=(0, 45, 35)); B("core", (-2, 12, -2), (2, 16, 2), "lit:c8ff8a", rot=(35, 0, 45))
    for k in range(4):
        q = math.radians(45 + 90 * k); m.tube("root", (8 * cos(q), 14 + 8 * sin(q), 0), (4 * cos(q), 14 + 4 * sin(q), 0), 1.4, "brass")
    # porta redonda grossa com vigia e volante
    s8 = 9.2 * math.tan(math.pi / 8)
    for k in range(8):
        B("door", (-s8, 14 + 5, 5.2), (s8, 14 + 9.2, 8 - .02 * (k % 2)), LL, rot=(0, 0, 45 * k), pivot=(0, 14, 6), art={"f": rivets(4)})
    B("door", (-5.1, 8.9, 6.4), (5.1, 19.1, 6.5), "glass", skip="tdlr")
    for k in range(8):
        B("wheel", (-1.4, 14 + 2.6, 8.4), (1.4, 14 + 3.6, 9.2), "red", rot=(0, 0, 45 * k), pivot=(0, 14, 9))
    for k in range(2):
        B("wheel", (-3, 13.6, 8.5 + .03 * k), (3, 14.4, 9.1 + .03 * k), "steel", rot=(0, 0, 90 * k), pivot=(0, 14, 9))
    B("wheel", (-1, 13, 6.6), (1, 15, 9.6), "brass"); m.tube("door", (-5, 14, 7), (5, 14, 7), 1, "steel")
    for y in (9, 17):
        B("door", (-12.4, y, 5), (-8.6, y + 2, 7.6), "iron")
    m.bones[1]["pivot"] = [-11.6, 14, 6]
    # sirene giratoria, tubos e medidor
    m.cyl("root", 0, 0, 3, 28, 29.4, "iron"); m.cyl("siren", 0, 0, 2.2, 29.4, 32.4, "lit:ff7a2a"); B("siren", (-2.5, 29.6, .6), (2.5, 32.2, 2.6), "iron"); m.cyl("root", 0, 0, 2.6, 32.4, 33.2, "iron")
    for x in (-12, 12):
        m.pipe("root", [(x, 28, -4), (x, 31, -4), (x * .55, 31, -4), (x * .55, 28, -4)], 1.8, "c:8a7a34")
    B("root", (10.6, 9.4, 5.6), (15.2, 14, 6.6), "iron"); B("root", (11, 9.8, 6.5), (14.8, 13.6, 6.9), "bone", art={"f": pattern(["yy.r", "y..r", "..r.", ".k.."], {"y": "d79f34", "r": "c94232", "k": "2b2a30"})})
    B("root", (-15.2, 9.6, 5.6), (-10.8, 14, 6.4), "ochre", art={"f": pattern(["k.k", ".k.", "k.k"], {"k": "131216"}, 1, 0)})
    op = lambda p: 1 - ramp01(p, .04, .16) + ramp01(p, .86, .98)
    m.proc("door", "rot", lambda p: (0, -95 * op(p), 0)); m.proc("wheel", "rot", lambda p: (0, 0, -270 * (ramp01(p, .15, .26) - ramp01(p, .76, .86))))
    m.work("core", "rot", lambda t: (0, 90 * t, 0)); m.work("core", "scale", lambda t: (1 + .28 * abs(sin(TAU * t / 2)),) * 3); m.work("siren", "rot", lambda t: (0, 360 * t, 0))
    m.emit((0, 14, 1), (0, 0, 5), ["8dff5a", "d8ffb0"], .5, 4, 10, 1.5, .1, .95)
    return m


def analisador():
    m = Model("genome_analyzer", 46, 4.0, (1, 2))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("tray", (0, 9, 1.6), "root"); m.bone("tube", (0, 16, 1.6), "root"); m.bone("trace", (0, 0, 0), "root")
    B("root", (-8, 0, -8), (8, 5, 8), K, faces={"f": KD}, art={"f": both(rivets(12), pattern(["g.y.r"], {"g": HX[0], "y": HX[2], "r": HX[3]}, 5, 2, "gyr"))}); B("root", (-8.4, 5, -8.4), (8.4, 6.2, 8.4), "brass", faces={"t": "steel"})
    # base iluminada, bandeja giratoria com 6 amostras
    m.cyl("root", 0, 1.6, 2.4, 6.2, 8, "iron"); m.cyl("tray", 0, 1.6, 5.4, 8, 9, "steel"); m.cyl("tray", 0, 1.6, 1.2, 9, 10, "red")
    for k in range(6):
        a = TAU * k / 6; x, z = 3.7 * cos(a), 1.6 + 3.7 * sin(a)
        B("tray", (x - .8, 9, z - .8), (x + .8, 10, z + .8), "lit:" + (HX + HX)[k])
    # corpo do microscopio
    B("root", (-2.6, 6.2, -7.4), (2.6, 21, -4), "bone", art={"f": rivets(3)}); B("root", (-2.2, 18.4, -4), (2.2, 21.8, 3), "bone");
    for s in (-1, 1):
        m.tube("root", (s * 2.4, 13, -5.6), (s * 4.2, 13, -5.6), 2.4, "brass")
    m.cyl("tube", 0, 1.6, 2.1, 15, 22.6, KD); m.cyl("tube", 0, 1.6, 2.5, 17, 18, "brass"); m.cyl("tube", 0, 1.6, 1.5, 12.4, 15, "brass"); m.cyl("tube", 0, 1.6, .9, 11.2, 12.4, "steel"); B("tube", (-.4, 10, 1.2), (.4, 11.4, 2), "lit:bfe6ff")
    m.tube("tube", (0, 22, 1.6), (0, 26, 5), 2.2, "rubber"); m.tube("tube", (0, 25.4, 4.5), (0, 26.6, 5.5), 2.8, "brass")
    # monitor num braco
    m.pipe("root", [(-5.6, 6, -6.4), (-5.6, 25, -6.4), (-3, 28.6, -5)], 1.2, "steel"); B("root", (-6.6, 24, -7.4), (-4.6, 26, -5.4), "red")
    B("root", (-7.6, 23.6, -6), (7.6, 33.6, -3.4), K); B("root", (-6.8, 24.4, -3.6), (6.8, 32.8, -3), "rubber", art={"f": lambda t: (t.rect(0, 0, t.w, t.h, "0c1418", True), [t.px(x, y, "1c3a34", True) for x in range(t.w) for y in range(0, t.h, 3)])})
    for k in range(11):
        h = [2, 5, 3, 7, 4, 6, 2, 5, 7, 3, 4][k]; b = f"bar_{k}"; x = -6 + k * 1.1
        m.bone(b, (x, 24.8, -3), "root"); B(b, (x, 24.8, -3.05), (x + .8, 24.8 + h, -2.8), BASES[(k * 7 // 3) % 4]); m.proc(b, "scale", lambda p, k=k: (1, max(.05, ramp01(p, .08 + k * .07, .2 + k * .07)), 1))
    m.work("tray", "rot", lambda t: (0, 60 * (int(t / 4 * 6) + ramp01((t / 4 * 6) % 1, .5, 1)) if t < 4 else 360, 0)); m.work("tube", "pos", lambda t: (0, -.7 * max(0, sin(TAU * (t * 1.5))) , 0))
    return m


def racas():
    m = Model("race_generator", 47, 4.0, (2, 1))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("dial", (0, 6, 7.4), "root")
    B("root", (-15.4, 0, -7), (15.4, 1.6, 7), "iron"); B("root", (-16, 1.6, -8), (16, 8, 7), K, faces={"f": KD}, art={"f": rivets(7)}); B("root", (-16, 8, -8), (16, 9.2, 7.6), "brass", faces={"t": "steel"})
    X = (-10.7, 0, 10.7); C = ("5fd068", "f0b840", "bfe6ff")
    for i, x in enumerate(X):
        g = f"glow_{i}"; m.bone(g, (x, 9.4, -.4), "root"); m.ring("root", x, -.4, 5.2, 9, 10.4, 1.2, "brass"); m.ring(g, x, -.4, 5.5, 9.3, 10.1, .5, "lit:" + C[i])
        m.glass("root", x, -.4, 4.7, 10.4, 17); m.ring("root", x, -.4, 4.7, 16.8, 17.3, .5, "glass", skip="lrb"); B("root", (x - 3.6, 18.6, -4), (x + 3.6, 18.7, 3.2), "glass")
        B("root", (x - .8, 18.6, -1.2), (x + .8, 19.8, .4), "brass")
        for k, a in enumerate((0, 90, 180, 270)):
            m.tube("root", (x + 4.4 * cos(math.radians(a + 45)), 17, -.4 + 4.4 * sin(math.radians(a + 45))), (x, 18.9, -.4), .4, "brass")
        m.proc(g, "scale", lambda p, i=i: (1.06, 1.3, 1.06) if int(min(2.99, p * 3)) == i else (.9, .5, .9))
    # floresta
    x = X[0]; m.cyl("root", x, -.4, 4, 10, 11, "m:6b4a2c"); m.cyl("root", x, -.4, 4, 11, 11.6, "m:4e9a3a")
    for tx, tz, h in ((-1.8, .8, 4), (1.4, -1.6, 5), (1.6, 1.6, 3)):
        B("root", (x + tx - .4, 11.6, tz - .8), (x + tx + .4, 11.6 + h * .6, tz), "wood"); B("root", (x + tx - 1.5, 11.6 + h * .5, tz - 1.9), (x + tx + 1.5, 11.6 + h * .5 + 1.4, tz + 1.1), "m:3a7a30"); B("root", (x + tx - .9, 12.9 + h * .5, tz - 1.3), (x + tx + .9, 13.9 + h * .5, tz + .5), "m:4e9a3a")
    # deserto
    x = X[1]; m.cyl("root", x, -.4, 4, 10, 11.2, "m:d8b468"); B("root", (x - 3, 11.1, -2.6), (x + .6, 12.2, .8), "m:e4c47c", rot=(0, 18, 0)); B("root", (x + .4, 11.2, -.4), (x + 1.4, 15.4, .6), "m:4a8a48"); B("root", (x + 1.4, 12.6, -.3), (x + 2.6, 13.4, .5), "m:4a8a48"); B("root", (x + 1.9, 13.4, -.3), (x + 2.6, 14.6, .5), "m:4a8a48"); B("root", (x - .8, 13.4, -.3), (x + .4, 14.1, .5), "m:4a8a48"); B("root", (x - 2, 12, .6), (x - .4, 13, 2), "m:b8653a")
    # tundra
    x = X[2]; m.cyl("root", x, -.4, 4, 10, 11.4, "m:e8f2f8"); B("root", (x - 2.8, 11.2, -3), (x + .6, 14.4, -.2), "m:8a96a4", rot=(0, 20, 0)); B("root", (x - 2.3, 14.2, -2.5), (x + .1, 15.4, -.7), "m:f4faff", rot=(0, 20, 0)); B("root", (x + 1.2, 11.4, .2), (x + 1.8, 12.4, .8), "wood")
    for k in range(3):
        B("root", (x + .1 + k * .45, 12.2 + k * 1.1, -.9 + k * .45), (x + 2.9 - k * .45, 13.3 + k * 1.1, 1.9 - k * .45), "m:dfeaf0" if k % 2 else "m:3c6a58")
    # seletor na frente
    m.disc("root", (0, 4.8), 2.9, 6.8, 7.8, "brass"); m.disc("dial", (0, 4.8), 2.1, 7.8, 8.8, "iron"); B("dial", (-.5, 4.8, 8.8), (.5, 7.2, 9.4), "red"); m.bones[1]["pivot"] = [0, 4.8, 8]
    for sx, c in ((-10.7, C[0]), (10.7, C[2])):
        B("root", (sx - 3.4, 3, 6.8), (sx + 3.4, 6.6, 7.6), "iron", art={"f": lambda t, c=c: [t.px(1 + k, 1 + (k * 5 % 2), HX[(k * 3) % 4], True) for k in range(5)]})
    m.proc("dial", "rot", lambda p: (0, 0, 60 - 60 * (ramp01(p, .27, .36) + ramp01(p, .6, .69))))
    m.emit((X[2], 16.4, -.4), (0, -5, 0), ["ffffff"], .35, 2.8, 9, .6)
    return m


def banco():
    m = Model("gene_bank", 48, 6.0, (2, 2))
    B = m.box
    m.bone("root", (0, 0, 0)); m.bone("drum", (0, 4, -.5), "root")
    m.cyl("root", 0, -.5, 7.4, 0, 2.4, "iron"); B("root", (-16, 0, -8), (-10.6, 30, -2.4), K, art={"f": rivets(4)}); B("root", (10.6, 0, -8), (16, 30, -2.4), K, art={"f": rivets(4)}); B("root", (-10.6, 0, -8), (10.6, 30, -7), KD)
    B("root", (-16.4, 29, -8.2), (16.4, 32, 1), K, faces={"f": "brass"}); B("root", (-16, 0, -2.4), (16, 2, 7), K, faces={"f": "brass"})
    m.cyl("root", 0, -.5, 7.6, 27.4, 29, "brass"); m.cyl("root", 0, -.5, 8, 2, 3.6, "brass")
    # tambor: 4 andares de 8 capsulas em volta de um eixo luminoso
    m.cyl("drum", 0, -.5, 2.6, 3.6, 27.4, "lit:3a6fd0")
    for j in range(4):
        y = 4.2 + j * 5.9
        m.cyl("drum", 0, -.5, 6.8, y, y + .8, "steel")
        for k in range(8):
            a = 45 * k + 22.5 * (j % 2); q = math.radians(a); x, z = 5.3 * sin(q), -.5 + 5.3 * cos(q); c = HX[(k * 3 + j) % 4]
            B("drum", (x - 1.1, y + .8, z - 1.1), (x + 1.1, y + 1.5, z + 1.1), "iron", rot=(0, a, 0)); B("drum", (x - .85, y + 1.5, z - .85), (x + .85, y + 4.1, z + .85), "liq:" + c, rot=(0, a, 0)); B("drum", (x - 1.1, y + 4.1, z - 1.1), (x + 1.1, y + 4.8, z + 1.1), "brass", rot=(0, a, 0))
    # montantes de latao e luzes nas colunas
    for x in (-9.8, 9):
        B("root", (x, 2, 3), (x + .8, 29.2, 3.8), "brass")
    for x in (-13.9, 12.5):
        for k in range(8):
            B("root", (x, 5 + k * 2.8, -2.6), (x + 1.4, 6.2 + k * 2.8, -2.1), BASES[(k * 3 + (x > 0)) % 4])
    B("root", (-5, 2, 5), (5, 5, 7.6), KD, rot=(-20, 0, 0), art={"f": pattern(["g.b.y.r", "wwwwwww"], {"g": HX[0], "b": HX[1], "y": HX[2], "r": HX[3], "w": "84838a"}, 1, 0, "gbyr")})
    m.work("drum", "rot", lambda t: (0, 60 * t, 0))
    return m


ALL = [mesa, sintetizador, unidor, hibridos, mutacao, analisador, racas, banco]
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) < 3 or f.__name__ in sys.argv[2:]:
            f().save(sys.argv[1])
