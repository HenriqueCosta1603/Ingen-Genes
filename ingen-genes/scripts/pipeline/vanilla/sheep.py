"""Sheep: the body under the wool (what shears leave), and the wool itself in greys only, since the game tints it with the dye and with every colour in turn under the name jeb_."""
from skin import *
FACE_ = ramp('6e4f3b 80604a 957259 a98469 bb977b ccab90')
SHORN = ramp('b59a80 c9b097 d9c4ad e6d5c1 f0e3d2 f8efe2')
WOOL = ramp('a9a9a9 bebebe d0d0d0 dfdfdf ececec f7f7f7 ffffff')
HOOF = ramp('1f1a17 2c2520 3a312a 4a3f36')
#  12 wide, 12 high
FACE = """
hhttttttttth
tttthhhhhttt
.ttthhhhttt.
..tthhhhtt..
.eetbbbbtee.
dkKtbbbbtKkd
daKtbbbbtKad
lddtbbbbtddl
l...bbbb...l
....pmmp....
...pKppKp...
....pddp....
"""


def body():
    s = Skin('sheep#main'); P, N = s.P, s.N; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    head, legs, trunk = s.on('head'), s.on('leg'), s.on('body')
    # bands left by the comb of the shears, with here and there a nick where the wool stands
    band = np.where((np.floor((y + .25 * noise(P, (4, 4, 4), 2)) / 1.) % 2) == 0, .10, -.06)
    top = np.abs(N[..., 1]) > .5; band = np.where(top, np.where(np.floor(np.abs(x) + .3 * noise(P, (3, 3, 3), 5)) % 2 == 0, .10, -.06), band)
    s.put(trunk, s.tone(SHORN, .54 + s.light(9, 19, .3) + band + s.fur(2, (1., 1., 2.), .22, .12)))
    tuft = trunk & (blocks(P, (1., 1., 1.5), 21) > .93); s.put(tuft, SHORN[5])
    leg = .5 + s.light(0, 14, .35) + s.fur(3, (1., 2., 1.), .28, .16)
    s.put(legs, s.tone(FACE_, leg)); s.put(legs & (y > 7.6 + 2 * blocks(P, (1., 9, 1.), 4)), s.tone(SHORN, leg + .1))
    s.put(legs & (y < 1.5), s.tone(HOOF, .3 + .3 * y + .4 * (blocks(P, (.5, 3, .5), 4) - .5))); s.put(legs & (np.abs(N[..., 2]) > .5) & (y < 1.5) & (np.abs(np.abs(x) - 3) < .5), HOOF[0]); s.put(legs & (N[..., 1] < -.5), HOOF[0])
    s.put(head, s.tone(FACE_, .56 + s.light(14, 22, .2) + s.fur(6, (1., 1.5, 1.5), .26, .14)))
    cap = head & (N[..., 2] > -.5) & (y > 20.4 - 1.5 * blocks(P, (1., 9, 1.), 7)) & (z > -11.4 - .8 * blocks(P, (.5, 9, 9), 9)) | head & (N[..., 2] > -.5) & (z > -9 + 1.2 * blocks(P, (2, 1, 2), 8)); s.put(cap, s.tone(SHORN, .72 + s.fur(8, (1, 1, 1), .4, .15)))
    c = lambda q: ('%02x' * 3) % tuple(int(v) for v in q)
    s.stamp(('head', 0, FRONT), FACE, dict(h=c(FACE_[5]), t=c(FACE_[4]), e=c(FACE_[1]), a='d29a3a', K='14100d', k='e9e2d4', l=c(FACE_[2]), b=c(mix(FACE_[4], FACE_[5], .5)), m='c99b86', p='b77a70', d=c(FACE_[0])))
    for f, fl, at in ((RIGHT, 0, (9, 3)), (LEFT, 1, (1, 3))): s.stamp(('head', 0, f), "oooooo\nohpppo\nohhppo\n.ooooo", dict(o=c(FACE_[1]), h=c(FACE_[4]), p='c58c80'), at, fl)
    return s


def fur():
    s = Skin('sheep#fur'); P, N = s.P, s.N; y = P[..., 1]
    # curls: round locks, bright on the crown and dark where they meet
    def curls(cell, seed):
        q = P / cell; i = np.floor(q); best = np.full(y.shape, 9.); sec = best.copy(); who = best * 0; up = who.copy()
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for c in (-1, 0, 1):
                    k = i + [a, b, c]; o = np.stack([_h2(k, seed + j) for j in range(3)], -1) * .7 + .15; d = np.sqrt((((k + o - q)) ** 2).sum(-1)); nearer = d < best
                    sec = np.where(nearer, best, np.minimum(sec, d)); who = np.where(nearer, _h2(k, seed + 5), who); best = np.where(nearer, d, best); up = np.where(nearer, (q - k - o)[..., 1], up)
        return best, sec - best, who, up
    d, edge, who, up = curls(3.1, 3)
    lv = .72 + s.light(5, 20, .20) - .30 * (edge < .17) + .55 * np.clip(up, -.3, .3) * (edge >= .17) + .14 * (who - .5) + .10 * (blocks(P, (.5, .5, .5), 5) - .5)
    lv = np.where(N[..., 1] < -.5, lv - .1, lv)
    s.put(s.all, s.tone(WOOL, lv))
    ragged = s.on('leg') & (N[..., 1] > -.5) & (y < 6.0 + 1.6 * blocks(P, (.5, 9, .5), 12)); s.rgba[ragged] = 0; s.rgba[s.on('leg') & (N[..., 1] < -.5)] = 0
    r = s.rect[('head', 0, FRONT)]; s.rgba[r[1]:r[3], r[0]:r[2], 3] = 0  # the face stays free, with a fringe of wool
    s2 = s.tone(WOOL, lv)
    for i, n in enumerate((8, 6, 4, 3, 2, 3, 2, 3, 3, 5, 6, 8)):
        n = max(1, n // 2); s.rgba[r[1]:r[1] + n, r[0] + i, 3] = 255
    s.rgba[r[1] + 1:r[3], (r[0], r[2] - 1), 3] = 255
    return s


def _h2(k, seed):
    from skin import _h
    return _h(k, seed)


def files(): return {'sheep/sheep': body().image(), 'sheep/sheep_fur': fur().image()}


if __name__ == '__main__':
    from view import sheet
    F = files(); W = lambda t=(255, 255, 255): [('sheep#main', F['sheep/sheep'], (255,) * 3, ()), ('sheep#fur', F['sheep/sheep_fur'], t, ())]; N = W()[:1]
    sheet([[(W((230, 230, 230)), 40, 18, None), (N, 40, 18, None), (W(), 0, 5, None)], [(W((176, 46, 38)), -40, 18, None), (W((60, 179, 218)), 140, 18, None), (N, -90, 0, None)]], '/tmp/sheep.png')
