"""Britador de Fosseis: 2 blocos de largura x 2 de altura. Moega -> rolos dentados -> pote de po, com motor e volante."""
import math, sys
from kit import *

m = Model("fossil_grinder", 11, 4.0, (2, 2))
B = m.box
m.bone("root", (0, 0, 0))
m.bone("body", (-6, 4, 0), "root")            # treme
m.bone("roller_l", (-10.4, 15, 0), "body")
m.bone("roller_r", (-2.6, 15, 0), "body")
m.bone("hopper", (-6.5, 21, 0), "body")
m.bone("fossil", (-6.5, 27, 0), "hopper")
m.bone("flywheel", (9.5, 11, 0), "root")
m.bone("pulley", (9.5, 24, 0), "root")
m.bone("needle", (-15, 0, 0), "root")
m.bone("lever", (15.2, 15, 1), "root")
m.bone("cap", (13, 31, -5), "root")
m.bone("powder", (-6.5, 3.2, 3), "root")
m.bone("lamp", (3, 20, 0), "root")


# --- estrado de madeira e ferro -----------------------------------------------------------------
for z in (-7.5, 4.5):
    B("root", (-16, 0, z), (16, 2.4, z + 3), "wood")
for x in (-15, -1, 12.5):
    B("root", (x, 2.0, -7), (x + 2.5, 3.2, 7), "iron")
B("root", (-15.2, .5, 7.3), (-12.8, 2, 7.8), "steel"); B("root", (12.8, .5, 7.3), (15.2, 2, 7.8), "steel")

# --- corpo do britador: caixa de ferro fundido pintada, janela aberta na frente -----------------
B("body", (-15.5, 3, -7), (2.5, 21, -3.4), "ochre", faces={"f": "iron"})
B("body", (-15.5, 8.6, -3.4), (-13.2, 21, 5), "ochre")
B("body", (.2, 8.6, -3.4), (2.5, 21, 5), "ochre")
B("body", (-15.5, 3, -3.4), (-12.6, 8.6, 5), "ochre", art={"f": rivets(2)})
B("body", (-.4, 3, -3.4), (2.5, 8.6, 5), "ochre", art={"f": rivets(2)})
B("body", (-13.2, 10.6, -3.4), (.2, 19.4, -3.2), "rubber", skip="btdlr")
B("body", (-13.2, 19.4, -3.4), (.2, 21, 4.6), "ochre")


# moldura da janela: labio de cima, labio de baixo e colunas com parafusos grandes
B("body", (-16, 18.8, 4.6), (3, 21.4, 6.4), "ochre", art={"f": rivets(4)})
B("body", (-16, 8.8, 4.6), (3, 10.8, 6.4), "hazard")
B("body", (-16, 10.8, 4.8), (-14, 18.8, 6), "ochre")
B("body", (1, 10.8, 4.8), (3, 18.8, 6), "ochre")
for x in (-15, 2):
    for y in (12.2, 14.9, 17.6):
        B("body", (x - .55, y - .55, 5.8), (x + .55, y + .55, 6.5), "iron")
# reforcos laterais (nervuras de fundicao)
for z in (-5.5, -1.5, 2.5):
    B("body", (-16.3, 4, z), (-15.4, 18.6, z + 1.4), "ochre")

# rolos dentados que giram um contra o outro
for name, cx, ph in (("roller_l", -10.4, 0), ("roller_r", -2.6, 22.5)):
    m.disc(name, (cx, 15), 2.6, -3.2, 5.0, "steel", n=2)
    m.disc(name, (cx, 15), 1.0, 5.0, 5.7, "red", n=1)
    for k in range(6):
        a = math.radians(k * 60 + ph * 30 / 22.5)
        for j, (z0, z1) in enumerate(((-2.8, -.9), (-.2, 1.7), (2.9, 4.8))):
            aa = a + math.radians(20 * j)
            px, py = cx + 3.2 * math.cos(aa), 15 + 3.2 * math.sin(aa)
            B(name, (px - 1, py - .75, z0), (px + 1, py + .75, z1), "steel",
              rot=(0, 0, math.degrees(aa)), pivot=(px, py, 0))

# --- moega aberta: quatro chapas inclinadas com aro -----------------------------------------------
T = 21
B("hopper", (-12.6, 21, -5), (-.4, 22.4, 5), "iron", skip="d")
for sx, sgn in ((-12.2, 1), (-.8, -1)):
    B("hopper", (sx - .5, 21.6, -6.2), (sx + .5, 30.2, 6.2), "steel", rot=(0, 0, 22.5 * sgn), pivot=(sx, 21.8, 0))
B("hopper", (-14.2, 21.6, 4.2), (1.2, 29.4, 5.2), "steel", rot=(16, 0, 0), pivot=(-6.5, 21.8, 4.6),
  art={"f": rivets(4)})
B("hopper", (-14.2, 21.6, -5.2), (1.2, 29.4, -4.2), "steel", rot=(-16, 0, 0), pivot=(-6.5, 21.8, -4.6))
for z in (6.0, -7.8):
    B("hopper", (-16, 28.8, z), (3, 30.6, z + 1.8), "ochre")
for x in (-16.2, 1.4):
    B("hopper", (x, 28.9, -6.2), (x + 1.8, 30.5, 6.2), "ochre")

# --- fossil dentro da moega (um femur e um dente numa lasca de rocha) -------------------------------
B("fossil", (-11, 24.6, -2.8), (-5, 28.4, 2.2), "stone", rot=(8, 20, 12))
P0 = (-5.6, 30, .6)
for frm, to in (((-6.6, 24, -.4), (-4.6, 35, 1.6)), ((-7.9, 34.2, -.9), (-5.4, 37, 1.7)), ((-5.8, 34.4, -.7), (-3.3, 36.6, 1.9)),
                ((-7.4, 23, -.8), (-3.8, 25, 1.9))):
    B("fossil", frm, to, "bone", rot=(-8, 25, -24), pivot=P0)
B("fossil", (-11.6, 28, -1), (-9.6, 31.6, 1), "bone", rot=(0, 10, 24))
B("fossil", (-11.9, 31.0, -.6), (-10.7, 32.8, .6), "bone", rot=(0, 10, 30))

# --- bica e pote de vidro que enche de po ----------------------------------------------------------
B("body", (-9.6, 8.7, -.8), (-3.4, 10.2, 4.6), "iron")
B("root", (-10.8, 3.0, -1), (-2.2, 3.8, 7.6), "brass")
B("root", (-10.4, 3.8, -.6), (-2.6, 8.0, 7.2), "glass", skip="td")
B("root", (-10.8, 7.9, -1), (-2.2, 8.7, 7.6), "brass", faces={"t": "iron"})
B("powder", (-10, 3.8, -.2), (-3, 7.4, 6.8), "powder", skip="d")

# --- motor: bloco com aletas, volante e correia ------------------------------------------------------
B("root", (4.2, 3.2, -7), (15.2, 14, -1.6), "iron")
for y in (4.4, 6.4, 8.4, 10.4, 12.4):
    B("root", (3.8, y, -7.4), (15.8, y + .9, -1.2), "steel")
B("root", (5, 14, -6.6), (14.4, 17, -2), "ochre", art={"f": rivets(3)})
B("root", (7.6, 17, -5.8), (11.4, 27, -3.4), "iron")                       # torre da polia
B("root", (6.8, 25.6, -6.2), (12.2, 27.6, -3), "ochre")
B("root", (8.7, 10.2, -1.6), (10.3, 11.8, 3), "steel")                      # eixo do volante
B("root", (8.8, 23.3, -3.4), (10.2, 24.7, 3), "steel")                      # eixo da polia
# volante: aro octogonal + raios
R0 = 6.4
s = R0 * math.tan(math.pi / 8)
for k in range(8):
    B("flywheel", (9.5 - s, 11 + R0 - 1.7, 1.2), (9.5 + s, 11 + R0, 4.4 - .02 * (k % 2)), "ochre" if k % 4 == 0 else "red",
      rot=(0, 0, k * 45), pivot=(9.5, 11, 0))
for k in range(3):
    B("flywheel", (9.5 - .7, 11 - 5, 2.1 + .03 * k), (9.5 + .7, 11 + 5, 3.4 + .03 * k), "iron", rot=(0, 0, k * 60), pivot=(9.5, 11, 0))
m.disc("flywheel", (9.5, 11), 1.8, 1.6, 4.9, "brass", n=1)
m.disc("pulley", (9.5, 24), 2.4, 1.4, 4.2, "red", n=2)
m.disc("pulley", (9.5, 24), 1.0, 4.2, 5.0, "brass", n=1)
B("pulley", (9.1, 24, 4.2), (9.9, 26, 4.5), "bone")
# correia tangente volante (r 6.4) -> polia (r 2.4)
D = 13.0
th = math.degrees(math.asin((6.4 - 2.4) / D))
Lb = D * math.cos(math.radians(th))
for sgn in (1, -1):
    b = f"belt_{'r' if sgn > 0 else 'l'}"
    a = math.radians(th)
    x0, y0 = 9.5 + sgn * 6.5 * math.cos(a), 11 + 6.5 * math.sin(a)
    m.bone(b, (x0, y0, 0), "root", (0, 0, sgn * th))
    B(b, (x0 - .35, y0 - .3, 1.8), (x0 + .35, y0 + Lb + .3, 3.8), "rubber")
    m.bone(b + "_lugs", (x0, y0, 0), b)
    for k in range(6):
        y = y0 + k * 2.1 + .1
        B(b + "_lugs", (x0 - .5, y, 1.7), (x0 + .5, y + .7, 3.9), "rubber")

# escapamento com tampa que bate
B("root", (12.2, 14, -6.6), (14.6, 27, -4.2), "rust")
for y in (16.5, 23.5):
    B("root", (11.9, y, -6.9), (14.9, y + 1, -3.9), "iron")
B("root", (12.0, 26.6, -6.8), (14.8, 28.4, -4.0), "iron", faces={"t": "rubber"})
m.bones[[b["name"] for b in m.bones].index("cap")]["pivot"] = [12.0, 28.4, -5.4]
B("cap", (11.8, 28.4, -7.0), (15.0, 29.2, -3.8), "rust")
B("cap", (11.2, 28.0, -5.9), (12.2, 29.4, -4.9), "iron")


# manometro na lateral do corpo
def dial(t):
    t.rgb[:] = hexs("ecdfc4")[0]
    for x, y, c in ((0, 2, "2f7a4a"), (0, 1, "2f7a4a"), (1, 0, "d79f34"), (2, 0, "d79f34"), (3, 0, "c94232"), (4, 1, "c94232"), (4, 2, "c94232")):
        t.px(x, y, c)


GX, GY = 5.4, 20.4
B("root", (2.4, GY - .5, 5), (GX, GY + .5, 5.9), "brass")
m.disc("root", (GX, GY), 2.9, 4.9, 6.4, "brass", n=2)
B("root", (GX - 2.1, GY - 2.1, 6.3), (GX + 2.1, GY + 2.1, 6.65), "bone", art={"f": dial})
m.bones[[b["name"] for b in m.bones].index("needle")]["pivot"] = [GX, GY - .6, 6.8]
B("needle", (GX - .25, GY - .8, 6.65), (GX + .25, GY + 1.6, 6.9), "red")
B("needle", (GX - .5, GY - 1.1, 6.7), (GX + .5, GY - .1, 7), "iron")


# lampada de aviso em cima da torre
def lit(t):
    t.L[:] = 4
    t.bake()
    for y in range(t.h):
        for x in range(t.w):
            c = "ffb03a" if (x + y) % 3 else "ffe09a"
            t.px(x, y, c, True)


B("root", (8, 27.6, -5.6), (11, 28.3, -2.9), "iron")
B("root", (8.4, 28.3, -5.3), (10.6, 30.6, -3.1), "ochre", art={f: lit for f in FACES})
B("root", (8.2, 30.6, -5.5), (10.8, 31.2, -2.9), "iron")

# alavanca vermelha de ligar, na lateral direita
B("root", (14.6, 5, 3.6), (15.9, 12, 6.8), "ochre", art={"r": rivets(2)}, faces={"f": "hazard"})
m.bones[[b["name"] for b in m.bones].index("lever")]["pivot"] = [15.9, 8, 5.2]
B("lever", (15.5, 7.3, 4.5), (16.5, 8.7, 5.9), "steel")
B("lever", (15.8, 8, 4.8), (16.5, 13.5, 5.6), "steel")
B("lever", (15.4, 13, 4.3), (16.9, 15.4, 6.1), "red")

# --- animacoes ----------------------------------------------------------------------------------------
sin = math.sin
TAU = 2 * math.pi
f = lambda n, t: sin(TAU * n * t / 4)      # n voltas exatas no ciclo de 4 s
m.work("roller_l", "rot", lambda t: (0, 0, -180 * t))
m.work("roller_r", "rot", lambda t: (0, 0, 180 * t))
m.work("flywheel", "rot", lambda t: (0, 0, -180 * t))
m.work("pulley", "rot", lambda t: (0, 0, -450 * t))
for b, sg in (("belt_l_lugs", 1), ("belt_r_lugs", -1)):
    m.work(b, "pos", lambda t, sg=sg: (0, sg * ((t * 10.5) % 2.1), 0))
m.work("body", "pos", lambda t: (f(30, t) * .12, abs(f(12.5, t)) * .1, 0))
m.work("hopper", "rot", lambda t: (0, 0, f(26, t) * .6))
m.work("needle", "rot", lambda t: (0, 0, -45 + f(14, t) * 6))
m.work("cap", "rot", lambda t: (0, 0, abs(f(9, t)) * 38))
m.work("lever", "rot", lambda t: (40, 0, 0))
m.proc("fossil", "pos", lambda p: (0, (1 - p / .07) * 7 if p < .07 else -ramp01(p, .07, .8) * 11, 0))
m.proc("fossil", "rot", lambda p: (sin(p * 60) * 5, 0, sin(p * 76) * 7))
m.proc("fossil", "scale", lambda p: (1 - .45 * p,) * 3 if p < .8 else (0, 0, 0))
m.proc("powder", "scale", lambda p: (1, max(.04, ramp01(p, .2, .9)), 1))
m.emit((-6.5, 8.6, 3), (0, -4, 0), ["ece0c4", "c6b391"], .55, 1.4, 9, 2.2, .15, .92)
m.emit((-6.5, 19, 1), (0, -8, 0), ["88837a", "dccbaa", "5e5a54"], .7, 2.4, 7, 1.6, .1, .85)
m.emit((13.4, 29.5, -5.4), (0, 9, 0), ["4b4a50"], 1.2, 1.2, 5, .8, 0, 1, 1.8, .5)
if __name__ == "__main__":
    m.save(sys.argv[1])
