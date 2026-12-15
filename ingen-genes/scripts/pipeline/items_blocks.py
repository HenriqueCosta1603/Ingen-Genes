"""16x16 item/block pixel art for InGen Genes (procedural, Minecraft-style: hard pixels, 3-4 tone shading,
dark outline, light from the top-left)."""
import math
from PIL import Image, ImageDraw
from paint import h2, mix, lit


def cv():
    return Image.new("RGBA", (16, 16), (0, 0, 0, 0))


def put(im, x, y, c, a=255):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), (*c[:3], a))


def solid(base, jitter=0.08, seed=1, size=16):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 255))
    for y in range(size):
        for x in range(size):
            n = h2(x, y, seed)
            put(im, x, y, lit(base, 1 - jitter + 2 * jitter * n))
    return im


# ------------------------------------------------------------------ items
def mosquito_amber():
    im = cv()
    O, A0, A1, A2, A3 = (88, 40, 8), (255, 232, 140), (247, 178, 44), (214, 120, 12), (150, 74, 8)
    for y in range(16):
        for x in range(16):
            d = math.hypot((x - 7.5) / 6.6, (y - 8.0) / 6.3)
            if d <= 1.0:
                shade = d * 0.9 + (x + y - 14) / 34.0
                c = A1 if shade < 0.45 else A2 if shade < 0.78 else A3
                if d > 0.88:
                    c = O
                put(im, x, y, c)
    for p in ((4, 4), (5, 3), (4, 5), (5, 4)):
        put(im, *p, A0)
    for p in ((11, 12), (10, 12)):
        put(im, *p, lit(A1, 1.1))
    D, M, W = (46, 30, 22), (96, 66, 44), (255, 244, 200)
    for p in ((6, 7), (7, 8), (8, 9), (9, 10)):
        put(im, *p, D)           # body
    for p in ((5, 6), (4, 5)):
        put(im, *p, M)           # proboscis
    put(im, 6, 8, M); put(im, 7, 9, M); put(im, 9, 11, M); put(im, 10, 11, M)  # legs
    for p in ((8, 7), (9, 6), (10, 6), (9, 7), (10, 8)):
        put(im, *p, W)           # wings
    return im


def regional_fossil():
    im = cv()
    d = ImageDraw.Draw(im)
    poly = [(2, 7), (4, 3), (9, 2), (13, 4), (14, 9), (11, 13), (6, 14), (2, 11)]
    d.polygon(poly, fill=(128, 120, 108, 255))
    for y in range(16):
        for x in range(16):
            if im.getpixel((x, y))[3]:
                s = 0.88 + 0.22 * h2(x, y, 3) + (0.1 if (x + y) < 12 else -0.12 if (x + y) > 19 else 0)
                put(im, x, y, lit((128, 120, 108), s))
    outline = (58, 52, 46)
    d.line(poly + [poly[0]], fill=outline + (255,), width=1)
    B, Bs = (236, 226, 198), (186, 172, 142)
    for a, b in (((5, 5), (11, 10)),):
        d.line([a, b], fill=B + (255,))
    for a, b in (((6, 7), (5, 10)), ((8, 8), (7, 11)), ((10, 9), (9, 12)), ((7, 6), (8, 4)), ((9, 7), (11, 5))):
        d.line([a, b], fill=B + (255,))
    for p in ((5, 5), (6, 6), (7, 7), (8, 8), (9, 9), (10, 10)):
        put(im, p[0], p[1] + 1, Bs)
    return im


def dna_vial():
    im = cv()
    G, Go = (178, 208, 222), (96, 120, 134)
    for y in range(3, 15):
        for x in range(5, 11):
            edge = x in (5, 10) or y == 14
            put(im, x, y, Go if edge else G)
    for p in ((5, 14), (10, 14)):
        put(im, *p, (0, 0, 0), 0)
    for y in range(7, 14):
        for x in range(6, 10):
            t = (y - 7) / 6.0
            put(im, x, y, mix((70, 232, 190), (22, 150, 160), t))
    for p in ((7, 8), (8, 10), (7, 12), (8, 12), (7, 9), (8, 11)):   # helix hint
        put(im, *p, (214, 255, 244))
    for x in range(5, 11):
        put(im, x, 3, Go)
    for x in range(4, 12):
        put(im, x, 2, Go)
    for y in range(0, 2):
        for x in range(6, 10):
            put(im, x, y, (150, 102, 60) if y == 1 else (176, 124, 76))
    put(im, 6, 5, (240, 250, 255)); put(im, 6, 6, (240, 250, 255)); put(im, 6, 4, (240, 250, 255))
    put(im, 11, 6, (120, 255, 220), 120)
    return im


def donor_syringe():
    im = cv()
    O, Gl, Gs = (70, 82, 96), (206, 226, 236), (150, 176, 190)
    # barrel along the diagonal
    for t in range(0, 8):
        cx, cy = 5 + t, 10 - t
        for k in (-1, 0, 1):
            put(im, cx + k, cy + k * 0 + (1 if k == 1 else 0) * 0, Gl if k == 0 else Gs)
    pts = [(5 + t, 10 - t) for t in range(8)]
    for (x, y) in pts:
        for dx, dy in ((-1, 0), (0, 1), (1, 1), (-1, -1), (0, -1)):
            pass
    # outline & fill using a rotated rect
    for y in range(16):
        for x in range(16):
            u = (x - 8.5) + (y - 7.0)          # across the diagonal
            v = (x - 8.5) - (y - 7.0)          # along
            if abs(u) <= 2.1 and -4.2 <= v <= 4.8:
                edge = abs(u) > 1.5 or v < -3.6 or v > 4.2
                put(im, x, y, O if edge else (Gl if u < 0.2 else Gs))
            if abs(u) <= 1.4 and -3.0 <= v <= 1.4:
                put(im, x, y, mix((200, 40, 70), (255, 90, 110), 0.5 if u < 0 else 0))
    for (x, y) in ((3, 12), (2, 13), (4, 11)):
        put(im, x, y, (190, 200, 210))     # needle
    put(im, 1, 14, (150, 160, 172))
    for (x, y) in ((11, 5), (12, 4), (13, 3)):
        put(im, x, y, (110, 120, 134))     # plunger rod
    for (x, y) in ((12, 2), (13, 2), (14, 3), (14, 4), (13, 5), (12, 5), (13, 4), (13, 3)):
        pass
    for p in ((12, 2), (13, 2), (14, 2), (14, 3), (15, 3), (15, 4), (14, 4)):
        put(im, *p, (74, 82, 96))
    return im


def ingen_field_guide():
    im = cv()
    for y in range(1, 15):
        for x in range(3, 14):
            c = (30, 84, 62)
            if x == 3 or y in (1, 14):
                c = (14, 44, 34)
            elif x == 4:
                c = (20, 62, 46)
            put(im, x, y, lit(c, 0.94 + 0.12 * h2(x, y, 9)))
    for y in range(2, 14):
        put(im, 13, y, (236, 230, 208))
    put(im, 12, 14, (236, 230, 208)); put(im, 11, 14, (236, 230, 208))
    G = (232, 190, 62)
    for p in ((6, 4), (8, 3), (10, 4)):          # toes
        put(im, *p, G); put(im, p[0], p[1] + 1, G)
    for y in range(7, 11):                       # pad
        for x in range(7, 10 + (1 if y == 8 else 0)):
            put(im, x, y, G if x != 7 or y in (8, 9) else lit(G, 0.8))
    for x in range(6, 11):
        put(im, x, 12, lit(G, 0.75))
    return im


# ------------------------------------------------------------------ blocks
def noise_stone(base, seed, spread=0.1):
    im = solid(base, spread, seed)
    for k in range(10):
        x, y = int(h2(k, 1, seed) * 16), int(h2(k, 2, seed) * 16)
        put(im, x, y, lit(base, 0.78))
        put(im, (x + 1) % 16, y, lit(base, 0.9))
    for k in range(6):
        x, y = int(h2(k, 5, seed) * 16), int(h2(k, 6, seed) * 16)
        put(im, x, y, lit(base, 1.16))
    return im


def blob(im, cx, cy, r, c1, c2, c3, o):
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - cx, y - cy)
            if d <= r:
                s = d / r + ((x - cx) + (y - cy)) * 0.06
                col = c1 if s < 0.35 else c2 if s < 0.8 else c3
                if d > r - 0.7:
                    col = o
                put(im, x, y, col)


def amber_ore():
    im = noise_stone((62, 64, 70), 11, 0.09)
    for y in range(16):
        if y % 5 == 2:
            for x in range(16):
                put(im, x, y, lit((62, 64, 70), 0.86))
    A = [(255, 224, 120), (246, 170, 40), (200, 108, 10), (96, 48, 10)]
    blob(im, 4, 4, 3.0, *A[:3], A[3]); blob(im, 11, 6, 3.4, *A[:3], A[3])
    blob(im, 6, 11, 3.2, *A[:3], A[3]); blob(im, 13, 13, 2.0, *A[:3], A[3])
    put(im, 3, 3, (255, 244, 190)); put(im, 10, 5, (255, 244, 190)); put(im, 5, 10, (255, 244, 190))
    return im


def fossil_ore():
    im = noise_stone((126, 126, 128), 23, 0.08)
    B, Bs, Bo = (238, 228, 200), (190, 176, 146), (90, 80, 66)
    # vertebra chain
    for i, (x, y) in enumerate(((2, 4), (5, 5), (8, 6), (11, 7))):
        for dx in range(3):
            for dy in range(2):
                put(im, x + dx, y + dy, B if dy == 0 else Bs)
        put(im, x - 1 + 0, y, Bo) if i == 0 else None
    # rib arcs
    for pts in (((3, 10), (4, 12), (7, 13), (10, 12)), ((9, 10), (11, 11), (13, 13))):
        for (x, y) in pts:
            put(im, x, y, B); put(im, x, y + 1, Bs)
    # skull-ish blob
    blob(im, 12, 3, 2.2, B, Bs, (160, 146, 118), Bo)
    put(im, 12, 3, (40, 36, 30))
    return im


def metal_plate(base, seed):
    im = solid(base, 0.05, seed)
    for i in range(16):
        for k in (0, 15):
            put(im, i, k, lit(base, 0.62)); put(im, k, i, lit(base, 0.62))
        put(im, i, 1, lit(base, 1.15)); put(im, 1, i, lit(base, 1.1))
    for p in ((2, 2), (13, 2), (2, 13), (13, 13)):
        put(im, *p, lit(base, 1.5))
    return im


def extractor_base():
    im = metal_plate((92, 100, 112), 31)
    for x in range(3, 13):
        put(im, x, 7, (52, 58, 68)); put(im, x, 8, (122, 130, 142))
    for i, c in enumerate(((70, 235, 120), (240, 190, 50), (230, 70, 70))):
        put(im, 4 + i * 3, 11, c); put(im, 5 + i * 3, 11, c)
        put(im, 4 + i * 3, 12, lit(c, 0.6)); put(im, 5 + i * 3, 12, lit(c, 0.6))
    return im


def extractor_glass():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    for y in range(16):
        for x in range(16):
            t = y / 15.0
            c = mix((72, 176, 188), (28, 96, 118), t)
            if x in (0, 15):
                c = lit(c, 0.6)
            put(im, x, y, c)
    for y in range(16):
        put(im, 2, y, (170, 236, 240)); put(im, 3, y, (120, 208, 218))
    for y in range(16):       # helix
        x1 = int(round(8 + 3.2 * math.sin(y * 0.55)))
        x2 = int(round(8 - 3.2 * math.sin(y * 0.55)))
        put(im, x1, y, (232, 255, 250)); put(im, x2, y, (150, 255, 200))
        if y % 3 == 0:
            for x in range(min(x1, x2) + 1, max(x1, x2)):
                put(im, x, y, (190, 240, 235))
    return im


def extractor_top():
    im = metal_plate((52, 58, 68), 37)
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            if 3.2 <= d < 4.4:
                put(im, x, y, (74, 220, 205))
            elif d < 3.2:
                put(im, x, y, lit((26, 30, 38), 1 + 0.2 * (1 if d < 1.5 else 0)))
    for x in range(3, 13):
        for y in (3, 12):
            if x % 2 == 0:
                put(im, x, y + (1 if y == 3 else -1), (30, 34, 42))
    return im


ITEMS = {"mosquito_amber": mosquito_amber, "regional_fossil": regional_fossil, "dna_vial": dna_vial,
         "donor_syringe": donor_syringe, "ingen_field_guide": ingen_field_guide}
BLOCKS = {"amber_ore": amber_ore, "fossil_ore": fossil_ore, "dna_extractor_base": extractor_base,
          "dna_extractor_glass": extractor_glass, "dna_extractor_top": extractor_top}


def make_icon(item_img):
    S = 400
    ic = Image.new("RGBA", (S, S), (14, 22, 34, 255))
    px = ic.load()
    for y in range(S):
        for x in range(S):
            d = math.hypot(x - 200, y - 190) / 280.0
            c = mix((30, 70, 84), (10, 16, 26), min(1, d))
            px[x, y] = (*c, 255)
    big = item_img.resize((16 * 17, 16 * 17), Image.NEAREST)
    ic.alpha_composite(big, (200 - big.width // 2, 188 - big.height // 2))
    dr = ImageDraw.Draw(ic)
    for k in range(0, 400, 8):                       # helix borders
        for side, off in ((0, 0.0), (1, math.pi)):
            x = 26 + 12 * math.sin(k * 0.05 + off) if side == 0 else 374 + 12 * math.sin(k * 0.05 + off)
            dr.rectangle([x, k, x + 5, k + 5], fill=(80, 230, 190, 255) if off == 0 else (240, 200, 70, 255))
    dr.rectangle([0, 0, 399, 399], outline=(80, 230, 190, 255), width=6)
    return ic
