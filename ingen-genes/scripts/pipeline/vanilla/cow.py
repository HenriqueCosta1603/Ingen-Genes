"""Cow and mooshrooms. A dairy cow of the farm: broken patches with ragged edge over a dark coat, white belly, socks and blaze, wet muzzle, dark eyes with lashes."""
from skin import *
H = 'head'
DARK = ramp('1d1512 271c17 32251d 3d2d23 4a382b 584334')
RED = ramp('5c100f 72150f 8a1d15 a0261b b43426 c4483a')
BROWN = ramp('4a3323 5b3f2b 6d4c34 7f5a3e 906a4b a27b5a')
WHITE = ramp('a59a8c bdb2a3 d2c8b9 e2dacb eee8dc f7f3ea')
CREAM = ramp('a08d7c b8a592 cdbca8 dfd0bd ece0cf f5ecdf')
SKIN = ramp('a86a62 c17f75 d49488 e2a79a edbaad')
HORN = ramp('5a5147 8b7e6c b3a58d d2c6ab e8dfc8')
HOOF = ramp('1c1815 28221d 352d26 443a31')
FACE = """
................
................
................
................
.wK..........Kw.
.kKe........eKk.
..kk........kk..
................
................
................
....mnnnnnnm....
...mnnnnnnnnm...
...nKknnnnkKn...
...nkknnnnkkn...
...mnnnddnnnm...
....mddddddm....
"""


def cow(coat, white, seed=5, amount=.52):
    s = Skin('cow#main'); P, N = s.P, s.N; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    lv = .52 + s.light(0, 22) + s.fur(seed)
    n = .84 * noise(P, (6., 5.5, 6.), seed) + .16 * blocks(P, (1., 1.5, 1.), seed + 1)
    body, legs, head = s.on('body'), s.on('leg'), s.on(H)
    w = np.zeros(lv.shape, bool)
    w |= body & (n > amount + .10 * (y - 14) / 6)
    w |= body & (y < 12.9 + 1.4 * blocks(P, (1.5, 9, 1.5), 3))
    w |= legs & (y < 5.4 + 2.5 * blocks(P, (1., 9, 1.), 8))
    w |= legs & (n > amount + .12)
    hb = np.abs(x) < 1.1 + .9 * blocks(P, (9, 1.5, 1.5), 2) + np.clip(18.6 - y, 0, 3) * .55
    w |= head & (N[..., 2] < -.5) & hb
    w |= head & (N[..., 1] > .5) & (np.abs(x) < 1 + blocks(P, (9, 1, 1.5), 2)) & (z < -10.5)
    w |= head & (N[..., 1] < -.5)
    s.put(s.all, s.tone(coat, lv)); s.put(w, s.tone(white, lv + .12))
    s.put(legs & (y < 2), s.tone(HOOF, .35 + .25 * y + .5 * (blocks(P, (.5, 3, .5), 4) - .5))); s.put(legs & (N[..., 1] < -.5), HOOF[0])
    # head
    side = head & (np.abs(N[..., 0]) > .5)
    s.put(side & (z < -13.9 + 1.1 * np.clip(18.4 - y, 0, 1.6) + .7 * blocks(P, (3, .5, 3), 5)) & (y < 18.4), s.tone(SKIN, .62 + s.fur(4) + .05 * (y - 17)))
    c = [('%02x' * 3) % tuple(int(v) for v in q) for q in SKIN]
    lid = ('%02x' * 3) % tuple(int(v) for v in coat[0])
    s.stamp((H, 0, FRONT), FACE, dict(K='0d0a09', k=lid, w='f2efe6', e=lid, m=c[2], n=c[3], d=c[1]))
    pal = dict(o=('%02x' * 3) % tuple(int(v) for v in coat[3]), p=c[2])
    for f, fl, at in ((RIGHT, 0, (2, 3)), (LEFT, 1, (4, 3))): s.stamp((H, 0, f), "oooooo\nohqppo\nohhqpo\n.oohho\n...oo.", {**pal, 'q': c[0], 'h': ('%02x' * 3) % tuple(int(v) for v in coat[4]), 'o': ('%02x' * 3) % tuple(int(v) for v in coat[1])}, at, fl)
    for i in (1, 2):
        m = s.on('head:%d' % i)
        s.put(m, s.tone(HORN, .95 - .28 * (y - 22) / 1 + .3 * (blocks(P, (.5, .5, .5), 6) - .5))); s.put(m & (y > 25), HORN[0])
    # udder
    u = s.on('body:1'); s.put(u, s.tone(SKIN, .75 + s.fur(9, a=.25) + .1 * N[..., 1])); r = s.rect[('body', 1, FRONT)]
    for k, (X0, Y0, X1, Y1) in s.rect.items():
        if k[0] == 'body' and k[1] == 1 and (X1 - X0, Y1 - Y0) == (8, 12):
            for a, b in ((1, 2), (5, 2), (1, 8), (5, 8)): s.rgba[Y0 + b:Y0 + b + 2, X0 + a:X0 + a + 2, :3] = SKIN[0]; s.rgba[Y0 + b, X0 + a, :3] = SKIN[1]
    return s.image()


def files(): return {'cow/cow': cow(DARK, WHITE), 'cow/red_mooshroom': cow(RED, CREAM, 9, .56), 'cow/brown_mooshroom': cow(BROWN, CREAM, 14, .56)}


if __name__ == '__main__':
    from view import sheet
    F = files(); L = lambda n: [('cow#main', F['cow/' + n], (255,) * 3, ())]
    sheet([[(L('cow'), 40, 18, None), (L('cow'), 140, 18, None), (L('cow'), 0, 5, None)], [(L('red_mooshroom'), -40, 18, None), (L('brown_mooshroom'), 40, 18, None), (L('cow'), -90, 0, None)]], '/tmp/cow.png'); F['cow/cow'].resize((1024, 512), 0).save('/tmp/cowt.png')
