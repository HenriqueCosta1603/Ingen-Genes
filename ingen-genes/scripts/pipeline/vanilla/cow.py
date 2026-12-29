"""Cow and mooshrooms: a new body on the bones of the game's cow, and a coat after the original one (dark brown, broken grey-white patches, pink ears, pale muzzle with a dark nose)."""
from skin import *
from geo import Geo, shade


def shape():
    g = Geo('cow'); B = g.box; X = g.both
    g.part('body', (0, 19, 2)); g.part('neck', (0, 18, -6.5), 'body'); g.part('head', (0, 20, -10))
    # trunk
    B('trunk', 'body', (-5.5, 11.5, -7), (11, 9.5, 16)); B('ribs', 'body', (-6.5, 12, -3.5), (13, 7.5, 9)); B('belly', 'body', (-4.5, 10, -4), (9, 2, 10))
    B('spine', 'body', (-3.5, 20.5, -6), (7, 1, 15)); B('withers', 'body', (-2.5, 20, -7), (5, 2, 5)); X('hip_*', 'body', (2.5, 18.5, 4.5), (3.5, 2.5, 3))
    B('rump', 'body', (-5, 12.5, 8.5), (10, 7.5, 2)); X('shoulder_*', 'body', (4, 12.5, -7.5), (2.5, 7, 4.5)); B('brisket', 'body', (-3.5, 10.5, -8.5), (7, 6.5, 3))
    B('udder', 'body', (-2.5, 9, 4), (5, 2.5, 4.5))
    for i, (x, z) in enumerate(((.5, 4.5), (.5, 7))): X('teat_*%d' % i, 'body', (x, 8, z), (1, 1, 1))
    # neck
    B('neck1', 'neck', (-3.5, 13.5, -12), (7, 8, 8), (-10, 0, 0), (0, 17, -6)); B('dewlap', 'neck', (-1, 11.5, -10.5), (2, 4, 4)); B('dewlap2', 'neck', (-1, 13.5, -12), (2, 3, 3))
    # head
    B('skull', 'head', (-4, 16.5, -14), (8, 7, 6)); B('poll', 'head', (-3, 23, -12.5), (6, 1, 3.5)); B('bridge', 'head', (-2, 17.5, -16.5), (4, 3.5, 3), (12, 0, 0), (0, 19, -14))
    B('muzzle', 'head', (-3, 15.5, -17.5), (6, 4, 4)); B('jaw', 'head', (-2.5, 15, -16.5), (5, 1.5, 6.5))
    g.pair('*_ear', (3.5, 21.5, -10.5), 'head'); X('ear_*', '*_ear', (3.5, 20.5, -11), (4, 2.5, 1), (0, -14, 18), (3.5, 21.5, -10.5))
    X('horn_*', 'head', (2.5, 22.5, -12), (3, 1.5, 1.5)); X('horntip_*', 'head', (4.5, 23.5, -12), (1, 2, 1), (14, 0, 0), (5, 23.5, -11.5))
    # legs
    for f, z in (('front', -5), ('hind', 7)):
        g.pair('*_%s_leg' % f, (3.5, 13, z)); g.pair('*_%s_knee' % f, (3.5, 6 if f == 'front' else 6.5, z + (0 if f == 'front' else 1)), '*_%s_leg' % f)
        if f == 'front': X('arm_*', '*_front_leg', (1.5, 5.5, -7), (4, 8, 4)); X('shin_*', '*_front_knee', (2, 1.5, -6.5), (3, 4.5, 3)); X('knee_*', '*_front_knee', (1.75, 4.5, -6.75), (3.5, 2, 3.5))
        else: X('thigh_*', '*_hind_leg', (1.5, 8, 4), (4.5, 7, 6)); X('gaskin_*', '*_hind_leg', (2, 5.5, 5.5), (3.5, 4, 4)); X('hock_*', '*_hind_knee', (2, 1.5, 6.5), (3, 5.5, 3))
        z0 = -7 if f == 'front' else 6
        X('hoof_%s_*a' % f, '*_%s_knee' % f, (1.75, 0, z0), (1.5, 2, 3.5)); X('hoof_%s_*b' % f, '*_%s_knee' % f, (3.75, 0, z0), (1.5, 2, 3.5)); X('heel_%s_*' % f, '*_%s_knee' % f, (2.5, .5, z0 + .5), (2, 1.5, 3))
    # tail
    g.part('tail', (0, 20, 10), 'body', (8, 0, 0)); B('tail1', 'tail', (-.75, 14, 9.75), (1.5, 6.5, 1.5)); g.part('tail2', (0, 14.5, 10.5), 'tail', (-6, 0, 0)); B('tail2a', 'tail2', (-.5, 9.5, 10), (1, 5, 1)); B('tuft', 'tail2', (-1, 6.5, 9.5), (2, 3.5, 2))
    return g.done()


G = shape()
DARK = ramp('17110c 211812 2a2018 33271d 3d2f22 483828 57442f')
RED = ramp('4d0b0b 640d0d 7d0f10 930f11 a31517 b3201f c4322d')
BROWN = ramp('4b3423 5c402b 6c4c34 7b583d 8a6446 987152 a98263')
WHITE = ramp('5c5c5c 757575 8b8b8b a0a0a0 b2b2b2 c4c4c4 d8d8d8')
CREAM = ramp('77706a 8f8880 a69e95 bab2a8 cac3b9 d9d3ca e8e3db')
PINK = ramp('8a4f4d a86361 c17876 d98f8c eba8a4')
HORN = ramp('2c2c2e 414144 5a5a5c 76767a 97979b')
HOOF = ramp('0b0b0d 141417 1e1e22 2a2a2f')
hx = lambda c: ('%02x' * 3) % tuple(int(v) for v in c)
BLOBS = ((0, 19.5, 9.5, 7, 5, 4.5), (0, 24, -2, 3.4, 4, 4), (7, 17.5, -1.5, 3, 6, 1.7), (7, 11.5, -2, 4, 2.8, 5), (-7, 18, .5, 3, 5, 2), (-7, 11.5, 2.5, 4, 3, 5), (-4, 13, -9, 4.5, 4, 3), (4.5, 19, -8.5, 2.5, 3, 2.6))


def cow(coat, white, seed=5):
    s = Skin('cow'); P, N = s.P, s.N; x, y, z = P[..., 0], P[..., 1], P[..., 2]; dark = shade(s); s.dark = dark
    head = s.on('skull', 'poll', 'bridge', 'muzzle', 'jaw', 'ear_left', 'ear_right'); legs = np.isin(s.box, [b for b in set(s.box.ravel()) if b.split('_')[0] in ('arm', 'shin', 'knee', 'thigh', 'gaskin', 'hock')])
    lv = .50 + s.light(2, 23, .34) + s.fur(seed, (1, 2., 1), .24, .12) - .42 * dark
    w = np.zeros(lv.shape, bool); e = .45 * (blocks(P, (1, 1, 1), seed) - .5) + .7 * (noise(P, (3, 3, 3), seed) - .5)
    for a, b, c, r, q, t in BLOBS: w |= ((x - a) / r) ** 2 + ((y - b) / q) ** 2 + ((z - c) / t) ** 2 + e < 1
    w &= ~head
    # a stripe down the inner front of each leg and a broken ring above the hind hooves, as on the original
    w |= legs & (N[..., 2] < -.5) & (np.abs(x) < 2.6 + .4 * blocks(P, (9, 1.5, 9), 2)) & (y > 4 + 2 * blocks(P, (.5, 9, 9), 4)) & (y < 11)
    w |= legs & (z > 4) & (N[..., 2] > .5) & (y > 2.5) & (y < 5) & (blocks(P, (1, 1, 1), 8) > .45)
    # blaze
    top = s.on('skull', 'poll', 'bridge') & ((N[..., 2] < -.4) | (N[..., 1] > .4)); bl = 1.4 + 1.1 * (blocks(P, (9, 1, 1), 2) - .5) + .35 * np.clip(y - 20, 0, 4); w |= top & (np.abs(x - .5) < bl)
    s.put(s.all, s.tone(coat, lv)); s.put(w, s.tone(white, lv + .10 + .12 * (N[..., 1] > .5)))
    # head
    mz = s.on('muzzle'); s.put(mz, s.tone(white, .72 + s.fur(4, a=.12) + .2 * N[..., 1] - .3 * dark)); s.put(s.on('jaw') & (z < -12.5), s.tone(white, .5 + s.fur(4, a=.12)))
    s.stamp(('muzzle', 0, FRONT), '............\n.gGGGGGGGGg.\ngGGGGGGGGGGg\ngKKGGGGGGKKg\ngKKGggggGKKg\n.gGgddddgGg.\n..gdddddddg.\n............', dict(G='4a4a4a', g='3a3a3a', K='0b0b0b', d='2a2a2a'))
    c = [hx(q) for q in coat]
    s.stamp(('skull', 0, FRONT), '................\n................\ncccc........cccc\nKKww........wwKK\nKKww........wwKK\nkccc........ccck', dict(K='0a0a0a', k=c[0], w='ececec', c=c[1]), (0, 1))
    for f, fl in ((RIGHT, 0), (LEFT, 1)): s.stamp(('skull', 0, f), '.........ccc\n.........cKK\n.........cKK\n.........kcc', dict(K='0a0a0a', k=c[0], c=c[1]), (0, 3), fl)
    for n in ('left', 'right'):
        m = s.on('ear_' + n); s.put(m, s.tone(coat, .5 + .2 * N[..., 1] + s.fur(3))); r = s.rect[('ear_' + n, 0, FRONT)]; s.stamp(('ear_' + n, 0, FRONT), '........\n.pppppq.\n.qpppq..\n..qqq...\n........', dict(p=hx(PINK[1]), q=hx(PINK[0])), flip=n == 'right')
    h = s.on('horn_left', 'horn_right'); s.put(h, s.tone(HORN, .35 + .2 * N[..., 1] + s.fur(6, (.5, .5, .5)))); h = s.on('horntip_left', 'horntip_right'); s.put(h, s.tone(HORN, .45 + .22 * (y - 24) + .15 * N[..., 1]))
    s.put(s.on('udder') | np.isin(s.box, [b for b in set(s.box.ravel()) if b.startswith('teat')]), s.tone(PINK, .62 + .2 * N[..., 1] + s.fur(9, a=.2) - .35 * dark - .35 * (y < 9)))
    hf = np.isin(s.box, [b for b in set(s.box.ravel()) if b.split('_')[0] in ('hoof', 'heel')]); s.put(hf, s.tone(HOOF, .3 + .3 * y / 2 + .3 * N[..., 1] + s.fur(7, a=.2) - .4 * dark))
    s.put(s.on('tuft'), s.tone(coat, .25 + s.fur(12, (.5, 3, .5), .5)))
    return s.image()


def files(): return {'cow/cow': cow(DARK, WHITE), 'cow/red_mooshroom': cow(RED, CREAM, 9), 'cow/brown_mooshroom': cow(BROWN, CREAM, 14)}


if __name__ == '__main__':
    from view import sheet
    F = files(); L = lambda n: [('cow', F['cow/' + n], (255,) * 3, ())]; c = L('cow'); print(G.width, G.height, len(G.cubes))
    sheet([[(c, 35, 18, None), (c, 90, 0, None), (c, 0, 5, None)], [(c, 145, 20, None), (L('red_mooshroom'), -40, 18, None), (L('brown_mooshroom'), 60, 10, None)]], '/tmp/cow.png', px=16, mid=(0, 12, -2))
