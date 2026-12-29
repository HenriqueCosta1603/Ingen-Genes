"""Horses in the seven coats of the game with real points (mane, tail, legs, muzzle), the four markings that are laid over them, donkey and mule, and the saddle, bridle and chests that sit on the same picture."""
from skin import *
HD, HP = 'head_parts/head', 'head_parts'
# coat, mane and tail, points (lower legs, muzzle), hoof; socks: height up to which the legs take the colour of the points
COATS = {
    'white': ('b9b4ac cbc7c0 dbd8d2 e8e6e1 f2f1ed fbfaf8', 'c4bfb6 d6d2ca e6e3dd f4f2ee', 'a39d95 b5afa7 c8c3bc d6d2cc', '6f675c 857c6f 9b9283', 0),
    'creamy': ('a57b46 b88d55 ca9f66 d8b27b e4c493 eed5ad', 'd9cdb4 e6dcc7 f0e9d9 f9f5ea', 'c59a63 d6ae7b e3c297 eed4b0', '5b4c3b 716049 8a775d', 0),
    'chestnut': ('5e2a13 74361a 8a4322 a0512b b56238 c87748', '6a3015 82401f 9a522b b06639', '56280f 6b3518 804324 955331', '3a2c22 4e3c2f 634d3d', 0),
    'brown': ('4a2817 5c331e 6f3f26 824c30 955b3c a86d4b', '0f0c0b 1a1513 26201d 332b27', '120e0c 1e1815 2b231f 392f29', '1d1916 2a2420 383029', 7.2),
    'darkbrown': ('24150e 301d14 3d261b 4b3023 5a3b2c 6b4938', '0b0908 141110 1e1a18 292421', '0d0a09 171210 211b18 2d2521', '181513 241f1c 312a26', 7.5),
    'black': ('0d0d10 151519 1e1e23 28282e 34343b 44444c', '08080a 101013 19191d 25252b', '0a0a0c 121215 1b1b1f 26262b', '1a1817 262322 332f2d', 6),
    'gray': ('52565c 656a70 7a7f85 9196a0 a9aeb4 c1c5c9', '2f3238 41454c 5a5f67 7a8087', '2c2f35 3b3f46 4c5159 60666e', '2b2928 3a3736 4a4644', 6.5),
}
LEATHER = ramp('3a2013 4d2c1a 613a23 764a2e 8b5a3a a06d49'); TRIM = hexa('d9c7a0'); PAD = ramp('5b2620 73332a 8b4236 a05446'); METAL = ramp('55585e 7b7f86 a3a8ae cbcfd3 eceef0'); WOOD = ramp('6b4a24 815b2e 976d39 ab7f46 bf9255'); IRON = ramp('26262a 35353a 46464c')
c_ = lambda q: ('%02x' * 3) % tuple(int(v) for v in np.clip(q, 0, 255))
SADDLE = ('body/saddle', 'left_saddle_mouth', 'right_saddle_mouth', 'left_saddle_line', 'right_saddle_line', 'head_saddle', 'mouth_saddle_wrap')
CHEST = ('body/left_chest', 'body/right_chest')
BABY = tuple(a + '_' + b + '_baby_leg' for a in ('left', 'right') for b in ('front', 'hind'))


def tack(s, chests):
    """saddle, bridle and bit on their own parts of the picture"""
    P, N = s.P, s.N; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    m = s.on('body/saddle'); top, side = m & (N[..., 1] > .5), m & (np.abs(N[..., 0]) > .5); fr = m & (np.abs(N[..., 2]) > .5)
    s.put(top, s.tone(LEATHER, .50 + .30 * np.cos(np.clip((z - .5) / 5, -1, 1) * 3.14) * -.6 + s.fur(51, (2, 1, 1.5), .16, .10)))
    s.put(top & ((z > 5) | (z < -4)), TRIM); s.put(top & ((np.abs(x) > 4.4) | (z > 4.4) & (z < 5) | (z < -3.4) & (z > -4)), LEATHER[1]); s.put(top & (z > 3.3) & (z < 4.4) & (np.abs(x) < 4.4), LEATHER[4]); s.put(top & (np.abs(x) < .5) & (z < 3.3) & (z > -3.4), LEATHER[1])
    s.put(top & (np.abs(x) < 1.1) & (z < -2.4), LEATHER[5]); s.put(top & (np.abs(np.abs(x) - 3.4) < .3) & (np.floor(z * 2) % 2 == 0) & (z < 3.2) & (z > -3.3), LEATHER[5])
    X = {k: r for k, r in s.rect.items() if k[0] == 'body/saddle'}
    for k, (X0, Y0, X1, Y1) in X.items():
        w, h = X1 - X0, Y1 - Y0
        if k[2] in (RIGHT, LEFT):
            for j in range(h):
                for i in range(w):
                    d = abs(i + .5 - w / 2); c = None
                    if j < 11: c = PAD[2] if (i // 2 + j // 2) % 2 else PAD[1]
                    if j < 11 and d >= w / 2 - 1 or j == 10: c = TRIM
                    if j < 2: c = LEATHER[2 if j else 3]
                    elif j < 8 and d < 6.4 - .5 * (j - 2): c = LEATHER[3] if d < 5.4 - .5 * (j - 2) else LEATHER[0]
                    if j == 7 and d < 3.9: c = LEATHER[0]
                    if 2 <= j < 13 and d < 1.: c = LEATHER[4 if j % 3 else 2]
                    if 12 <= j < 14 and d < 2.: c = METAL[3]
                    if 14 <= j < 16 and 1. <= d < 3.: c = METAL[2 if d > 2 else 3]
                    if 16 <= j < 18 and d < 3.: c = METAL[1 if j == 17 else 4]
                    if j >= 18 and d < 1.: c = LEATHER[1]
                    s.rgba[Y0 + j, X0 + i] = [*c, 255] if c is not None else 0
        elif k[2] in (FRONT, BACK):
            s.rgba[Y0:Y1, X0:X1] = 0; s.rgba[Y0:Y0 + 1, X0:X1] = [*LEATHER[1], 255]; s.rgba[Y0 + 1, X0:X1] = [*TRIM, 255]; s.rgba[Y0, X0 + w // 2 - 3:X0 + w // 2 + 3, :3] = LEATHER[4]
        elif k[2] == BOTTOM:
            s.rgba[Y0:Y1, X0:X1] = 0; mid = (Y0 + Y1) // 2; s.rgba[mid - 1:mid + 1, X0:X1] = [*LEATHER[1], 255]; s.rgba[mid - 1, X0:X1:3, :3] = LEATHER[3]
    # bridle
    b = s.on(HP + '/head_saddle'); s.rgba[b] = 0
    for f in (RIGHT, LEFT):
        X0, Y0, X1, Y1 = s.rect[(HP + '/head_saddle', 0, f)]; w, h = X1 - X0, Y1 - Y0; back = (lambda i: X0 + i) if f == RIGHT else (lambda i: X1 - 1 - i)
        for j in range(h):
            for i in (4, 5): s.rgba[Y0 + j, back(i)] = [*LEATHER[3 if i == 5 else 1], 255]
        for i in range(4, w): s.rgba[Y0 + 1, back(i)] = [*LEATHER[4], 255]; s.rgba[Y0 + 2, back(i)] = [*LEATHER[1], 255]
        for a in (4, 5):
            for d in (1, 2): s.rgba[Y0 + d, back(a)] = [*METAL[3 if d == 1 else 2], 255]
            s.rgba[Y1 - 2, back(a)] = [*METAL[3], 255]
    X0, Y0, X1, Y1 = s.rect[(HP + '/head_saddle', 0, FRONT)]; s.rgba[Y0 + 1, X0:X1] = [*LEATHER[4], 255]; s.rgba[Y0 + 2, X0:X1] = [*LEATHER[1], 255]
    X0, Y0, X1, Y1 = s.rect[(HP + '/head_saddle', 0, TOP)]; mid = [r for r in range(Y0, Y1)][3:5]; s.rgba[mid[0]:mid[1] + 1, X0:X1] = [*LEATHER[2], 255]
    X0, Y0, X1, Y1 = s.rect[(HP + '/head_saddle', 0, BOTTOM)]; s.rgba[Y0 + 5:Y0 + 7, X0:X1] = [*LEATHER[1], 255]
    w = s.on(HP + '/mouth_saddle_wrap'); s.rgba[w] = 0
    for f in (RIGHT, LEFT, FRONT, BACK):
        X0, Y0, X1, Y1 = s.rect[(HP + '/mouth_saddle_wrap', 0, f)]
        if f in (RIGHT, LEFT): xs = (X0 + 1, X0 + 2) if f == LEFT else (X1 - 2, X1 - 3); s.rgba[Y0:Y1, xs[0]] = [*LEATHER[2], 255]; s.rgba[Y0:Y1, xs[1]] = [*LEATHER[4], 255]
    for f in (TOP, BOTTOM):
        X0, Y0, X1, Y1 = s.rect[(HP + '/mouth_saddle_wrap', 0, f)]; s.rgba[Y1 - 3, X0:X1] = [*LEATHER[4], 255]; s.rgba[Y1 - 2, X0:X1] = [*LEATHER[2], 255]
    for sd in ('left', 'right'):
        k = HP + '/%s_saddle_mouth' % sd; q = s.on(k); s.rgba[q] = 0
        for f in (RIGHT, LEFT):
            X0, Y0, X1, Y1 = s.rect[(k, 0, f)]; s.stamp((k, 0, f), ".mM.\nm..M\nm..M\n.MM.", dict(m=c_(METAL[4]), M=c_(METAL[2])))
        k = HP + '/%s_saddle_line' % sd; q = s.on(k); s.rgba[q] = 0
        for f in (RIGHT, LEFT):
            if (k, 0, f) not in s.rect: continue
            X0, Y0, X1, Y1 = s.rect[(k, 0, f)]; w = X1 - X0
            if w < 4: continue
            sag = lambda i: 1 + 2.6 * np.sin(np.pi * i / w)
            for i in range(w):
                j = int(sag(i)); s.rgba[Y0 + j, X0 + i] = [*LEATHER[4], 255]; s.rgba[Y0 + j + 1, X0 + i] = [*LEATHER[1], 255]
    if chests:
        k = 'body/left_chest'
        for (p, c, f), (X0, Y0, X1, Y1) in s.rect.items():
            if p != k: continue
            w, h = X1 - X0, Y1 - Y0
            for j in range(h):
                for i in range(w):
                    pl = j // 4; v = WOOD[int(_hh(i // 3 + 5 * pl, pl, 61) * 4.99)]
                    if j % 4 == 3: v = WOOD[0]
                    if i in (0, w - 1) or j in (0, h - 1): v = IRON[1]
                    if i in (1, w - 2) and j in (1, h - 2): v = METAL[1]
                    if h > 10 and w > 10 and j in (5,): v = IRON[0]
                    if h > 10 and w > 10 and w // 2 - 2 <= i < w // 2 + 2 and 4 <= j < 9: v = METAL[3] if j < 6 else METAL[2]
                    if h > 10 and w > 10 and w // 2 - 1 <= i < w // 2 + 1 and 6 <= j < 8: v = IRON[0]
                    s.rgba[Y0 + j, X0 + i] = [*v, 255]


def _hh(a, b, c):
    from skin import _h
    return float(_h(np.array([a, b, 0]), c))


def horse(coat, mane, points, hoof, socks, chests=False, key='horse#main', kind=''):
    C, M, T, O = ramp(coat), ramp(mane), ramp(points), ramp(hoof); s = Skin(key, skip=BABY + (SADDLE if False else ())); P, N = s.P, s.N; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    trunk = s.on('body:0') & ~s.on('tail', 'saddle', 'left_chest', 'right_chest'); neck, skull, muz = s.on(HP + ':0'), s.on(HD + ':0'), s.on(HP + '/upper_mouth')
    legs = s.on('right_front_leg', 'right_hind_leg', 'left_front_leg', 'left_hind_leg'); hair = s.on(HP + '/mane'); tail = s.on('body/tail'); ears = s.on(HD + '/right_ear', HD + '/left_ear'); side = np.abs(N[..., 0]) > .5
    lv = .52 + s.light(2, 24, .20) + s.fur(33, (1.9, 2.4, 2.3), .20, .08)
    g = lambda cz, cy, r: np.exp(-(((z - cz) ** 2 + (y - cy) ** 2) / r ** 2))
    lv = lv + trunk * side * (.22 * g(-8, 17, 3.) + .24 * g(7, 17.5, 3.2) - .20 * g(-4.4, 14, 1.8) - .18 * g(3.2, 12.5, 2.2) - .10 * g(9.6, 14, 1.6)) + neck * side * .10 * np.sin(y * .9 + z * .5)
    s.put(trunk | neck | skull | muz | legs | ears, s.tone(C, lv))
    if kind == 'dapple':
        from skin import _h
        q = P * (1 - np.abs(np.round(N))) / 2.1; b = np.floor(q); near = np.full(y.shape, 9.)
        for a in (-1, 0, 1):
            for c in (-1, 0, 1):
                for e in (-1, 0, 1): k = b + [a, c, e]; o = np.stack([_h(k, 71 + h) for h in range(3)], -1); near = np.minimum(near, np.sqrt((((k + o - q) * (1 - np.abs(np.round(N)))) ** 2).sum(-1)))
        on = (trunk | (neck & (y < 26))) & (y < 21.5); s.put(on & (near < .34), s.tone(C, lv + .20)); s.put(on & (near > .60), s.tone(C, lv - .12))
    if kind == 'donkey':
        s.put(trunk & (N[..., 1] > .5) & (np.abs(x) < .9), M[1]); s.put(trunk & (z > -8.4) & (z < -6.9) & (y > 15.4), M[1])
        s.put((trunk & (y < 13 + blocks(P, (1, 9, 1), 5))) | legs & (y > 8) & (y < 0), s.tone(T, .8 + s.fur(5)))
    if kind == 'mule': s.put(trunk & (y < 12.6 + blocks(P, (1, 9, 1), 5)), s.tone(C, lv + .2))
    # points
    if socks: s.put(legs & (y < socks + 1.6 * blocks(P, (.6, 9, .6), 8) - 1), s.tone(T, .55 + s.fur(9, (1, 1.6, 1), .4, .2)))
    else: s.put(legs & (y < 6), s.tone(C, lv - .08))
    lg = legs & (N[..., 2] < -.5) & (np.abs(y - 6.4) < .9) & (np.abs(np.abs(x) - 3) < 1.1); s.rgba[lg, :3] = s.rgba[lg, :3] * .86 + 255 * .14 * .7
    s.put(legs & (y < 1.7), s.tone(O, .35 + .3 * y / 1.7 + .5 * (blocks(P, (.5, 3, .5), 4) - .5))); s.put(legs & (y >= 1.5) & (y < 2), O[2]); s.put(legs & (N[..., 1] < -.5), O[0] * .8)
    # mane and tail: long strands
    st = lambda sd: .5 + .55 * (blocks(P, (.5, 5, .5), sd) - .5) + .25 * (blocks(P, (.5, 1.5, .5), sd + 1) - .5)
    s.put(hair, s.tone(M, st(12))); s.put(tail, s.tone(M, st(14) + .1)); s.put(tail & (y > 18.4) & (z < 9), s.tone(C, lv - .1))
    for (p, c, f), (X0, Y0, X1, Y1) in s.rect.items():
        if p == 'body/tail' and Y1 - Y0 > 20 and s.on('body/tail')[Y0, X0]:
            for i in range(X0, X1): s.rgba[Y1 - int(1 + 4 * _hh(i, 3, 15)):Y1, i] = 0
        if p == 'body/tail' and f == BOTTOM: s.rgba[Y0:Y1, X0:X1] = 0
    # muzzle and head
    mz = muz & ((z < -20.6 + 1.2 * blocks(P, (1, .8, 9), 6)) | (N[..., 1] < -.5)); s.put(mz, s.tone(T, .55 + s.fur(7, (1, 1, 1), .3, .16))); s.put(s.on(HD + '/x'), C[0])
    m = dict(K='0b0807', n=c_(T[0] * .45), k=c_(C[0]), e=c_(C[1]), h=c_(C[4]), H=c_(C[5]), i='4a2a16', s='f1ece2', t=c_(T[1]), T=c_(T[3]), l=c_(T[0] * .7))
    if kind in ('donkey', 'mule'):
        ring = c_(T[3]); m['e'] = m['k'] = ring; m['t'] = c_(T[2]); m['l'] = c_(T[0])
    F = s.rect[(HP + '/upper_mouth', 0, FRONT)]; W = F[2] - F[0]
    s.stamp((HP + '/upper_mouth', 0, FRONT), "........\n........\n.T....T.\nTnT..TnT\nTnn..nnT\n.T....T.\n........\n.llllll.\n........\n........", m)
    for f, fl in ((RIGHT, False), (LEFT, True)):
        r = s.rect[(HP + '/upper_mouth', 0, f)]; w = r[2] - r[0]; s.stamp((HP + '/upper_mouth', 0, f), "\n".join(["." * w] * 7 + ["." * (w - 6) + "llllll"]), m, flip=fl)
        r = s.rect[(HD, 0, f)]; w = r[2] - r[0]
        eye = "..eeee.\n.ekkkke\n.ksKiKk\n.kKKKKk\n..ekkke\n...ee.."
        s.stamp((HD, 0, f), eye, m, (w - 9, 2) if not fl else (2, 2), fl)
        X0, Y0, X1, Y1 = r; cheek = [(i, j) for i in range(X0, X1) for j in range(Y0 + 8, Y1) if ((i - (X0 + 4 if not fl else X1 - 5)) ** 2 + (j - Y1 + 1) ** 2) ** .5 < 3]
        for i, j in cheek: s.rgba[j, i, :3] = C[4] if kind != 'dark' else C[3]
    # ears: dark rim, pale inside
    s.put(ears, s.tone(C, .55 + s.fur(16, (.5, .8, .5), .3, .1)))
    for e in ('left_ear', 'right_ear'):
        X0, Y0, X1, Y1 = s.rect[(HD + '/' + e, 0, FRONT)]; w, h = X1 - X0, Y1 - Y0; s.rgba[Y0 + 2:Y1, X0 + 1:X1 - 1, :3] = C[1] if kind == 'dark' else mix(C[4], hexa('c99a86'), .5); s.rgba[Y0:Y0 + (4 if h > 10 else 1), X0:X1, :3] = M[0]
        for (p, c, f), r in s.rect.items():
            if p == HD + '/' + e and f in (RIGHT, LEFT, BACK): s.rgba[r[1]:r[1] + (4 if h > 10 else 1), r[0]:r[2], :3] = M[0]
    tack(s, True)
    return s


def markings():
    """laid over any coat: see-through where the coat shows"""
    o = {}
    for name in ('white', 'whitefield', 'whitedots', 'blackdots'):
        s = Skin('horse#main', skip=BABY + SADDLE); P, N = s.P, s.N; x, y, z = P[..., 0], P[..., 1], P[..., 2]
        trunk = s.on('body:0') & ~s.on('tail'); neck, skull, muz = s.on(HP + ':0'), s.on(HD + ':0'), s.on(HP + '/upper_mouth'); legs = s.on('right_front_leg', 'right_hind_leg', 'left_front_leg', 'left_hind_leg'); front = N[..., 2] < -.2
        W = ramp('cfcac2 dedad4 ebe8e3 f5f3f0 fdfcfb'); K = ramp('17120f 211a16 2d2420 3a302a'); lv = .6 + s.light(0, 24, .2) + s.fur(21, (1.2, 1.8, 1.2), .34, .16)
        m = np.zeros(lv.shape, bool); hd = (skull | muz) & (N[..., 1] > .3) & (np.abs(N[..., 0]) < .3) | (skull | muz) & front & (np.abs(N[..., 0]) < .3); wob = .8 * blocks(P, (9, .9, .9), 22)
        eyes = np.zeros(lv.shape, bool)
        for f in (RIGHT, LEFT): r = s.rect[(HD, 0, f)]; w = r[2] - r[0]; a = w - 9 if f == RIGHT else 2; eyes[r[1] + 2:r[1] + 8, r[0] + a:r[0] + a + 7] = True
        r = s.rect[(HP + '/upper_mouth', 0, FRONT)]; eyes[r[1] + 2:r[1] + 8, r[0]:r[2]] = True
        if name == 'white': m |= hd & (np.abs(x) < .8 + wob); m |= legs & (y < 4.4 + 1.8 * blocks(P, (.6, 9, .6), 23)) & (y >= 2)
        if name == 'whitefield':
            n = .85 * noise(P, (5.5, 5.5, 6.5), 27) + .15 * blocks(P, (1, 1.5, 1), 28); m |= (trunk | neck) & (n > .53); m |= hd & (np.abs(x) < 1.6 + wob); m |= legs & (y < 7.5 + 2 * blocks(P, (.6, 9, .6), 23)) & (y >= 2); m |= s.on(HP + '/mane') & (n > .5)
        if name == 'whitedots':  # a blanket over the rump with spots of the coat left in it, and snow over the back
            e = z + 2.5 * noise(P, (3, 3, 3), 29) + (y - 16) * .8; m |= trunk & (e > 4.0 + blocks(P, (1, 1, 1), 30)); d = noise(P, (1.5, 1.5, 1.5), 33); m &= ~(trunk & (d > .66)); m |= (trunk | neck) & (blocks(P, (.9, .9, .9), 34) > .90); m |= hd & (np.abs(x) < .6 + wob * .6) & skull
        if name == 'blackdots': m |= (trunk | neck | legs & (y > 5)) & (noise(P, (1.6, 1.6, 1.6), 37) > .70); m |= (skull) & (noise(P, (1.2, 1.2, 1.2), 38) > .76)
        m &= ~eyes; s.put(m, s.tone(K if name == 'blackdots' else W, lv)); o['horse/horse_markings_' + name] = s.image()
    return o


def files():
    o = {}
    for n, c in COATS.items(): o['horse/horse_' + n] = horse(*c, kind={'gray': 'dapple', 'black': 'dark', 'darkbrown': 'dark'}.get(n, '')).image()
    o['horse/donkey'] = horse('5a5048 6b6057 7c7067 8d8177 9f938a b2a79e', '2c2622 3a322d 4a403a 5b5049', 'b7aca0 c8beb3 d8cfc6 e7e0d8', '26211d 35302a 45403a', 0, True, 'donkey#main', 'donkey').image()
    o['horse/mule'] = horse('2f1f16 3d291e 4c3427 5b4031 6c4e3c 7f5f4a', '100d0b 1a1512 25201c 312a25', '9c8468 b0987b c3ac90 d5c1a7', '1c1815 29241f 373029', 0, True, 'mule#main', 'mule').image()
    o.update(markings()); return o


if __name__ == '__main__':
    from view import sheet
    F = files(); A = BABY + SADDLE + CHEST; B = BABY
    L = lambda n, mk=None, hide=A, key='horse#main': [(key, F['horse/' + n], (255,) * 3, hide)] + ([(key, F['horse/horse_markings_' + mk], (255,) * 3, A)] if mk else [])
    z = dict(px=13, mid=(0, 16, -2)); f = dict(px=26, mid=(0, 25, -14))
    sheet([[(L('horse_' + n), 40, 15, z) for n in ('white', 'creamy', 'chestnut', 'brown')], [(L('horse_' + n), 40, 15, z) for n in ('darkbrown', 'black', 'gray')] + [(L('horse_brown', None, B), 40, 15, z)],
           [(L('horse_' + a, b), 40, 15, z) for a, b in (('chestnut', 'white'), ('black', 'whitefield'), ('brown', 'whitedots'), ('white', 'blackdots'))], [(L('donkey', key='donkey#main'), 40, 15, z), (L('mule', None, B, 'mule#main'), 40, 15, z), (L('horse_brown', None, B), 90, 5, z), (L('horse_brown', None, B), 60, 10, f)]], '/tmp/horse.png')
