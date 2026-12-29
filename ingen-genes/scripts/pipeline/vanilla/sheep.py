"""Sheep: a new body under the wool, and the wool as a second shape on the same bones: it comes off with the shears and is painted in greys only, since the game tints it with the dye, or with every colour in turn under the name jeb_.
Coat after the original one: tan skin with flecks of white left by the shears, white knees and cap, tan face with a pink nose."""
from skin import *
from skin import _h
from geo import Geo, shade
TAN = ramp('5c4030 704f3c 835f49 946e55 a37c62 b18b70 c09b80')
FLECK = ramp('8f8f8f a6a6a6 bcbcbc cfcfcf dedede ececec')
WOOL = ramp('a9a9a9 bcbcbc cdcdcd dcdcdc e9e9e9 f4f4f4 ffffff')
PINK = ramp('a65a5a c0706f d68887 e5a19f')
HOOF = ramp('1d1714 2a211c 382d26 463930')
hx = lambda c: ('%02x' * 3) % tuple(int(v) for v in c)


def bones(g):
    g.part('body', (0, 15, 2)); g.part('neck', (0, 16.5, -6), 'body'); g.part('head', (0, 18, -8)); g.part('tail', (0, 17.5, 8), 'body', (14, 0, 0))
    for f, z in (('front', -5), ('hind', 6)): g.pair('*_%s_leg' % f, (2.75, 12.5, z)); g.pair('*_%s_knee' % f, (2.75, 5.5, z + (0 if f == 'front' else .5)), '*_%s_leg' % f)
    g.pair('*_ear', (3, 21, -9.5), 'head'); return g


def shape():
    g = bones(Geo('sheep')); B = g.box; X = g.both
    B('trunk', 'body', (-4, 12, -7), (8, 7, 15)); B('ribs', 'body', (-4.5, 12.5, -5), (9, 5.5, 9)); B('belly', 'body', (-3, 11, -4), (6, 1.5, 9)); B('spine', 'body', (-1.5, 18.5, -6), (3, 1, 13)); B('chest', 'body', (-2.5, 12, -8.5), (5, 5.5, 2))
    B('neck1', 'neck', (-2.5, 14, -10.5), (5, 5.5, 6), (-16, 0, 0), (0, 16.5, -6)); B('dock', 'tail', (-1, 12.5, 7.5), (2, 5.5, 1.5))
    B('skull', 'head', (-3, 17, -12.5), (6, 6, 6)); B('bridge', 'head', (-1.5, 17.5, -15), (3, 2.5, 3), (12, 0, 0), (0, 19, -12.5)); B('muzzle', 'head', (-2, 16.5, -15.5), (4, 3, 3.5)); B('jaw', 'head', (-1.5, 16, -14.5), (3, 1, 5))
    X('ear_*', '*_ear', (3, 20, -10), (3.5, 2, 1), (0, -18, 24), (3, 21, -9.5))
    X('arm_*', '*_front_leg', (1.25, 5, -6.5), (3, 8, 3)); X('thigh_*', '*_hind_leg', (1.25, 7.5, 3.5), (3, 6.5, 5)); X('gaskin_*', '*_hind_leg', (1.5, 5, 5), (2.5, 3, 3))
    X('shin_front_*', '*_front_knee', (1.75, 1.5, -6), (2, 4, 2)); X('knee_*', '*_front_knee', (1.5, 4, -6.25), (2.5, 2, 2.5)); X('shin_hind_*', '*_hind_knee', (1.75, 1.5, 5.5), (2, 4.5, 2))
    for f, z in (('front', -6.5), ('hind', 5)): X('hoof_%s_*a' % f, '*_%s_knee' % f, (1.5, 0, z), (1, 1.5, 2.5)); X('hoof_%s_*b' % f, '*_%s_knee' % f, (3, 0, z), (1, 1.5, 2.5)); X('heel_%s_*' % f, '*_%s_knee' % f, (2, .5, z + .5), (1.5, 1, 2))
    return g.done()


def fleece():
    g = bones(Geo('sheep_wool')); B = g.box; X = g.both
    B('main', 'body', (-5.5, 10, -8), (11, 10.5, 16.5)); X('side_*', 'body', (4, 11, -6.5), (2.75, 8, 6.5)); X('flank_*', 'body', (4, 10.5, .5), (2.75, 8.5, 7)); B('back1', 'body', (-4, 20, -6.5), (8, 1.5, 7.5)); B('back2', 'body', (-4.5, 19.5, 1), (9, 1.5, 6.5))
    B('rump', 'body', (-4.5, 11, 8), (9, 8.5, 1.5)); B('bib', 'body', (-4.5, 10.5, -9.5), (9, 8, 2)); B('under', 'body', (-4, 9.25, -5), (8, 1.5, 11)); B('tailpuff', 'tail', (-1.5, 12, 7.5), (3, 6.5, 2.5))
    B('ruff', 'neck', (-4, 13, -10.75), (8, 7.5, 4))
    B('cap', 'head', (-3.5, 21.5, -12.75), (7, 2.5, 7.25)); B('nape', 'head', (-3.75, 17, -8.5), (7.5, 6, 3)); B('lock', 'head', (-2, 21.5, -13.5), (4, 2, 2.5)); X('cheek_*', 'head', (2.5, 17, -10.5), (1, 2.5, 3))
    X('sleeve_*', '*_front_leg', (.75, 6.5, -7.25), (4, 6, 4.5)); X('breech_*', '*_hind_leg', (.75, 6.5, 3), (4, 7.5, 6))
    return g.done()


G, W = shape(), fleece()


def body():
    s = Skin('sheep'); P, N = s.P, s.N; x, y, z = P[..., 0], P[..., 1], P[..., 2]; dark = shade(s); kind = np.vectorize(lambda a: a.split('_')[0], otypes=[object])(s.box); on = lambda *k: np.isin(kind, k)
    lv = .56 + s.light(1, 20, .30) + s.fur(3, (1, 1.5, 1), .24, .14) - .40 * dark; s.put(s.all, s.tone(TAN, lv))
    trunk = on('trunk', 'ribs', 'belly', 'spine', 'chest', 'neck1', 'dock'); f = blocks(P, (1, 1, 1), 21); up = N[..., 1] > .5
    s.put(trunk & (f > np.where(up, .62, .72)), s.tone(FLECK, lv + .2 + .15 * up))
    k = on('arm', 'thigh', 'gaskin') & (y > 7.2 + 1.2 * blocks(P, (1, 9, 1), 4)); s.put(k, s.tone(FLECK, lv + .12 + s.fur(5, (1, 1, 1), .3)))
    s.put(on('hoof', 'heel'), s.tone(HOOF, .35 + .2 * y + .3 * N[..., 1] + s.fur(7, a=.2) - .35 * dark))
    hd = on('skull', 'bridge', 'muzzle', 'jaw'); s.put(hd, s.tone(TAN, .62 + s.light(15, 24, .2) + s.fur(6, (1, 1, 1), .2, .1) - .35 * dark))
    cap = on('skull') & ((y > 21.5 - .8 * blocks(P, (1, 9, 1), 7)) | (z > -9.4 + .8 * blocks(P, (9, 1, 9), 8))); s.put(cap, s.tone(FLECK, .62 + s.fur(8, (1, 1, 1), .4) + .3 * N[..., 1] - .3 * dark))
    c = [hx(q) for q in TAN]; p = [hx(q) for q in PINK]
    s.stamp(('skull', 0, FRONT), '............\n............\n............\nkkkc....ckkk\nKKww....wwKK\nKKww....wwKK\nckkc....ckkc', dict(K='0c0a09', w='eeeeee', k=c[1], c=c[3]))
    for f, fl in ((RIGHT, 0), (LEFT, 1)): s.stamp(('skull', 0, f), '.......kkkkk\n........kkKK\n........kkKK\n.........kkk', dict(K='0c0a09', k=c[2]), (0, 3), fl)
    s.stamp(('muzzle', 0, FRONT), '.rppppr.\n.pKppKp.\n..rqqr..\n...qq...\n.mmddmm.\n........', dict(p=p[2], r=p[1], q=p[1], K=p[0], d=c[1], m=c[5])); s.stamp(('bridge', 0, FRONT), '......\n......\n.pppp.\npppppp\npppppp', dict(p=p[3]))
    for n in ('left', 'right'):
        r = 'ear_' + n; s.put(s.on(r), s.tone(FLECK, .55 + .25 * N[..., 1] + s.fur(3, (1, 1, 1)))); s.stamp((r, 0, FRONT), '.......\n.ppppq.\n.qppq..\n.......', dict(p=p[1], q=p[0]), flip=n == 'right')
    return s.image()


def fur():
    s = Skin('sheep_wool'); P, N = s.P, s.N; y = P[..., 1]; dark = shade(s)
    # curls: round locks, bright on the crown and dark where they meet
    q = P / 2.9; i = np.floor(q); best = np.full(y.shape, 9.); sec = best.copy(); who = best * 0; up = who.copy()
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                k = i + [a, b, c]; o = np.stack([_h(k, 3 + j) for j in range(3)], -1) * .7 + .15; d = np.sqrt((((k + o - q)) ** 2).sum(-1)); n = d < best
                sec = np.where(n, best, np.minimum(sec, d)); who = np.where(n, _h(k, 8), who); best = np.where(n, d, best); up = np.where(n, (q - k - o)[..., 1], up)
    edge = sec - best; lv = .74 + s.light(6, 22, .22) - .26 * (edge < .15) + .45 * np.clip(up, -.3, .3) * (edge >= .15) + .14 * (who - .5) + .12 * (blocks(P, (.5, .5, .5), 5) - .5) - .45 * dark
    s.put(s.all, s.tone(WOOL, lv)); X0, Y0, X1, Y1 = s.rect[('lock', 0, FRONT)]; s.rgba[Y1 - 1, X0:X1:3, 3] = 0
    return s.image()


def files(): return {'sheep/sheep': body(), 'sheep/sheep_fur': fur()}


if __name__ == '__main__':
    from view import sheet
    F = files(); N = [('sheep', F['sheep/sheep'], (255,) * 3, ())]; W_ = lambda t=(240,) * 3: N + [('sheep_wool', F['sheep/sheep_fur'], t, ())]; print(G.height, len(G.cubes), W.height, len(W.cubes))
    sheet([[(W_(), 35, 18, None), (W_(), 90, 0, None), (W_(), 0, 5, None)], [(N, 35, 18, None), (N, 90, 0, None), (N, 0, 5, None)], [(W_((176, 46, 38)), -40, 18, None), (W_((60, 179, 218)), 145, 18, None), (N, 145, 18, None)]], '/tmp/sheep.png', px=16, mid=(0, 12, -2))
