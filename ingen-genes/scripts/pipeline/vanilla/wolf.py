"""Wolves of the nine kinds, each wild, tame and angry. Real wolf pattern: dark saddle over the back and down the tail, pale cheeks, chest, belly and legs, dark tips to the ears."""
from skin import *
HD = 'head/real_head'
# back (saddle), flank, pale parts; how strong the saddle is; eyes; extra pattern
KINDS = {
    'wolf': ('3c3a3a 4d4b4a 605d5b 74706c 8a857f 9f9992', '6b655e 7e776e 928a80 a69d92 b8b0a4 cac3b7', '9d958a b2aaa0 c6bfb4 d8d2c8 e7e3db f3f1ec', .5, 'd9a02e', ''),
    'wolf_ashen': ('2b3036 3a4048 4b525b 5d656f 717a84 87909a', '5a626b 6b747e 7e8791 929ba4 a6aeb6 bac1c8', '8d959d a4abb2 b9bfc5 cdd2d6 dfe3e6 eef0f2', .55, 'dcb84a', ''),
    'wolf_black': ('0f0f11 18181b 222226 2d2d32 3a3a40 4a4a51', '1a1a1d 242428 2f2f34 3b3b41 494950 5a5a62', '2b2a2d 38373b 46454a 55545a 66656b 7a797f', .5, 'd8a626', ''),
    'wolf_chestnut': ('3a241d 4c3027 5f3d31 724b3d 865b4a 9a6d59', '6d4a3c 805a49 936b57 a67d67 b89079 c9a48d', 'a08a7c b59f90 c9b5a6 dac9bc e8dcd1 f3ebe4', .5, 'd59a35', ''),
    'wolf_rusty': ('4a2412 602f17 773c1d 8d4a24 a2592d b56b3b', '8a4a22 9f592b b26a37 c27c46 d08f59 dca270', 'b09172 c6a98b d8bfa3 e6d2bb f1e3d1 f9f1e6', .45, 'dba63c', ''),
    'wolf_snowy': ('a9a49c bab6af cbc8c2 dad8d3 e6e5e2 f1f0ee', 'c2beb7 d0cdc7 dddbd7 e8e7e4 f1f1ef fafaf9', 'cbc8c3 dad8d4 e6e5e2 f0efed f8f8f7 ffffff', .35, 'c99b3a', ''),
    'wolf_spotted': ('2a201b 382b24 47372e 574539 685446 7a6555', 'a07f58 b08f66 c09f75 ceaf86 dabf99 e5ceac', 'b9a58c ccbaa2 dccdb7 e9ddcb f3ebdd faf5ec', .38, 'd8942c', 'spots'),
    'wolf_striped': ('241d19 312824 40352f 50443c 61544a 74665a', '94806a a5917a b5a28b c4b29c d1c1ad ddd0be', 'b3a797 c6bbac d7cec0 e5ded3 f0ebe3 f8f5f0', .40, 'd89d33', 'stripes'),
    'wolf_woods': ('32241a 433123 543f2d 664e38 795e45 8c7055', '6e573f 80674c 92785b a4896b b59b7c c5ad8f', '9f8b72 b4a088 c8b69f d9cab6 e7dccb f2ebde', .5, 'cf942c', ''),
}
c_ = lambda q: ('%02x' * 3) % tuple(int(v) for v in q)


def wolf(kind, mood):
    back, flank, pale, sad, iris, pat = KINDS[kind]; B, F, W = ramp(back), ramp(flank), ramp(pale)
    s = Skin('wolf#main'); P, N = s.P, s.N; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    head = s.on(HD); mane, body, legs, tail = s.on('upper_body'), s.on('body'), s.on('leg'), s.on('real_tail'); trunk = mane | (body & ~mane)
    lv = .52 + s.light(6, 15, .22) + s.fur(3, (1.2, 1.2, 2.2), .34, .18)
    s.put(s.all, s.tone(F, lv))
    # trunk: height within the box decides
    lo, hi = np.where(mane, 7., 7.), np.where(mane, 14., 13.); t = (y - lo) / (hi - lo) + .22 * (blocks(P, (1., .8, 1.), 5) - .5) + .10 * (blocks(P, (.5, 9, .5), 6) - .5)
    s.put(trunk & (t > 1 - sad), s.tone(B, .28 + .75 * (1.08 - t) / max(sad, .01) * .75 + s.fur(4, (.6, 1.5, 1.6), .34, .18)))
    s.put(trunk & (t < .20), s.tone(W, lv - .02)); s.put(mane & (N[..., 2] < -.5) & (np.abs(x) < 2.2 + blocks(P, (9, 1, 1), 2)) & (t < .75), s.tone(W, lv + .08))
    if pat == 'spots':  # painted dog: broken dark and cream blotches over all
        n = .75 * noise(P, (2.6, 2.4, 2.8), 31) + .25 * blocks(P, (.6, .8, .6), 32); m2 = s.on('body', 'leg') | mane
        s.put(m2 & (n > .60) & (t < 1.2), s.tone(B, .45 + s.fur(33, (.6, 1, .8), .4, .2))); s.put(m2 & (n < .33), s.tone(W, lv - .1 - .2 * (N[..., 1] > .5)))
    if pat == 'stripes':
        wv = z + 1.6 * noise(P, (3, 3, 3), 35) + .5 * blocks(P, (9, 1, 9), 36); s.put(trunk & (t > .14) & (t < 1.3) & (np.mod(wv, 2.6) < .95), s.tone(B, .35 + s.fur(37, (.6, 1.4, .6), .4, .16)))
    # ruff: dark tips along the hind edge of the mane
    s.put(mane & (N[..., 2] > -.5) & (z > -1.2 - blocks(P, (.5, 9, 9), 7)) & (t < 1 - sad) & (t > .2), s.tone(F, lv - .3))
    # legs: a pale inside and foot, a dark line down the front
    s.put(legs, s.tone(W, .50 + s.light(0, 9, .15) + s.fur(8, (.6, 1.6, .6), .3, .16))); s.put(legs & (y > 4.2 + 2.5 * blocks(P, (.6, 9, .6), 9)) , s.tone(F, lv + .02)); s.put(legs & (N[..., 2] < -.5) & (x < 1.6) & (np.abs(np.abs(x) - 1.5) < .5) & (y > 2.4), s.tone(F, lv - .15))
    if pat == 'stripes': s.put(legs & (np.mod(y + .5 * blocks(P, (.5, 9, .5), 38), 2.) < .6) & (y > 1.5), s.tone(B, .5))
    if pat == 'spots': n = noise(P, (1.6, 2., 1.6), 41); s.put(legs & (n > .62), s.tone(B, .5 + s.fur(33, (.6, 1, .8), .4, .2)))
    toes = legs & (y < .5) & (N[..., 2] < -.5); s.put(toes, s.tone(W, .25)); s.put(toes & ((np.floor(np.abs(x) * 2) % 2) == 0), hexa('17130f')); s.put(legs & (N[..., 1] < -.5), hexa('2a2320'))
    # tail: dark above, with a black tip
    L = 1 - s.T[..., 1] / np.maximum(1, s.S[..., 1]); s.put(tail, s.tone(F, .5 + s.fur(11, (.6, 1.5, 1.), .36, .16))); s.put(tail & ((N[..., 2] > .3) | (N[..., 1] > .5)), s.tone(B, .55 + s.fur(12, (.6, 1.5, 1.), .4, .16))); s.put(tail & (y < 5.6 + blocks(P, (.5, 9, .5), 3) * 1.4), B[1] * .6); s.put(tail & (N[..., 1] < -.5), B[0] * .6)
    # head
    skull = s.on(HD + ':0'); s.put(skull, s.tone(F, lv + .02)); s.put(skull & (N[..., 1] > .5), s.tone(B, .62 + s.fur(14, (.8, 1, 1.4), .4, .16)))
    sideh = skull & (np.abs(N[..., 0]) > .5); s.put(sideh & (y > 11.6 + blocks(P, (1, 9, .8), 4)), s.tone(B, .55 + s.fur(15, (1, .8, 1.2), .4, .16))); s.put(sideh & (y < 9.6 + 1.2 * blocks(P, (1, 9, .8), 5)), s.tone(W, lv)); s.put(skull & (N[..., 1] < -.5), s.tone(W, lv))
    m = dict(b=c_(B[2]), B=c_(B[1]), f=c_(F[3]), F=c_(F[4]), w=c_(W[4]), W=c_(W[5]), v=c_(W[2]), K='100c0a', i=iris, s='fbf8f0', n='17120f', g=c_(F[1]), r='c22a1c', R='ff6a3a', t='f6f1e2')
    art = {'': """
bbbffFFffbbb
bbffFFFFffbb
bfffFffFfffb
ffFFfggfFFff
fKKiFggFiKKf
wfKKFggFKKfw
WwwfffffFwwW
WWwwffffwwWW
WWwwwwwwwwWW
.WWwwwwwwWW.
..WWwwwwWW..
...WWWWWW...
""", '_tame': """
bbbffFFffbbb
bbffFFFFffbb
bffWWffWWffb
ffWwFggFwWff
fKsiFggFsiKf
fKKKFggFKKKf
WwKfffffFKwW
WWwwffffwwWW
WWwwwwwwwwWW
.WWwwwwwwWW.
..WWwwwwWW..
...WWWWWW...
""", '_angry': """
bbbfFFFFfbbb
bbbbFFFFbbbb
bBBbbFFbbBBb
fKBBBggBBBKf
fKrRKggKRrKf
wfKKKggKKKfw
WwwfgffgfwwW
WWwwffffwwWW
WWwwwwwwwwWW
.WWwwwwwwWW.
..WWwwwwWW..
...WWWWWW...
"""}[mood]
    s.stamp((HD, 0, FRONT), art, m)
    # muzzle
    mz = s.on(HD + ':3'); s.put(mz, s.tone(W, .62 + s.fur(16, (1, .6, 1), .24, .12))); s.put(mz & (N[..., 1] > .5), s.tone(F, .45 + s.fur(17, (.6, 1, 1.2), .3, .14))); s.put(mz & (N[..., 1] < -.5), W[1])
    s.stamp((HD, 3, FRONT), "fnnnnf\nwnnnnw\nWwKKwW\nWwggwW\nWWggWW\nvKKKKv" if mood != '_angry' else "gnnnng\nwnnnnw\nwKnnKw\nKKKKKK\nKtKKtK\nKtvvtK", m)
    lip = "........\n........\n........\n........\n...KKKKK\nKKKvvvvv" if mood != '_angry' else "........\n......g.\n...g.g.g\n..KKKKKK\n.KKtKtKt\nvvKKKKKK"
    s.stamp((HD, 3, RIGHT), lip, m); s.stamp((HD, 3, LEFT), lip, m, flip=True); s.stamp((HD, 3, TOP), "nnnnnn" , m, (0, s.rect[(HD, 3, TOP)][3] - s.rect[(HD, 3, TOP)][1] - 1))
    # ears
    for i in (1, 2):
        e = s.on(HD + ':%d' % i); s.put(e, s.tone(F, .45 + s.fur(18, (.6, .6, .6), .3, .1))); s.put(e & (y > 14.6), B[1])
        if (HD, i, FRONT) in s.rect: s.stamp((HD, i, FRONT), "BBBB\nBppB\nfppf\nfwpf", {**m, 'p': 'a98577'})
    return s.image()


def files(): return {'wolf/' + k + m: wolf(k, m) for k in KINDS for m in ('', '_tame', '_angry')}


if __name__ == '__main__':
    from view import sheet
    from PIL import Image
    F = files(); col = Image.open('/tmp/wolf_collar.png').convert('RGBA'); L = lambda n, t=0: [('wolf#main', F['wolf/' + n], (255,) * 3, ())] + ([('wolf#main', col, (176, 46, 38), ())] if t else [])
    z = dict(px=24, mid=(0, 8, 0)); f = dict(px=48, mid=(0, 10, -6))
    sheet([[(L('wolf'), 40, 18, z), (L('wolf_tame', 1), 140, 18, z), (L('wolf'), -90, 3, z), (L('wolf_ashen'), 40, 18, z)], [(L('wolf'), 15, 5, f), (L('wolf_tame'), 15, 5, f), (L('wolf_angry'), 15, 5, f), (L('wolf_angry'), 80, 5, f)], [(L('wolf_' + k), 40, 18, z) for k in ('black', 'chestnut', 'rusty', 'snowy')], [(L('wolf_' + k), 40, 18, z) for k in ('spotted', 'striped', 'woods')]], '/tmp/wolf.png')
