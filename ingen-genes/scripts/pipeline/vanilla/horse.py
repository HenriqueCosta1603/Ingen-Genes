"""Horse, donkey and mule: new bodies on the bones of the game's horse, with saddle, bridle, reins and chests on the bones that the game shows and hides, and the horse armour as a second shape. Colours and marks after the originals."""
from skin import *
from skin import _h
from geo import Geo, shade


def bones(g, k='horse'):
    g.part('body', (0, 13, 5)); g.part('head_parts', (0, 20, -12), rot=(30, 0, 0)); g.part('head', (0, 27, -12), 'head_parts'); g.part('jaw', (0, 26.5, -13.5), 'head'); g.pair('*_ear', (1.5, 31, -10.5), 'head'); g.part('tail', (0, 20, 9), 'body', (22, 0, 0)); g.part('tail2', (0, 12, 9.5), 'tail', (-10, 0, 0))
    for f, z in (('front', -10), ('hind', 7)): g.pair('*_%s_leg' % f, (4, 10, z)); g.pair('*_%s_knee' % f, (3.5, 5.5, z + (0 if f == 'front' else 1.5)), '*_%s_leg' % f); g.pair('*_%s_foot' % f, (3.5, 2, z + (0 if f == 'front' else 1.75)), '*_%s_knee' % f); g.pair('*_%s_baby_leg' % f, (4, 10, z))
    g.part('saddle', (0, 13, 5), 'body')
    for n in ('left_saddle_mouth', 'right_saddle_mouth', 'left_saddle_line', 'right_saddle_line', 'head_saddle', 'mouth_saddle_wrap'): g.part(n, (0, 20, -12), 'head_parts')
    return g


def shape(k='horse'):
    g = bones(Geo(k), k); B = g.box; X = g.both; ass = k != 'horse'
    B('barrel', 'body', (-4.5, 11.5, -9), (9, 9, 17)); X('rib_*', 'body', (4, 12.5, -6), (1, 7, 10)); B('belly', 'body', (-3.5, 10.5, -7), (7, 1.5, 12)); B('chest', 'body', (-4, 12, -12), (8, 8, 3.5)); B('pec', 'body', (-3, 13, -13), (6, 5, 1.5)); B('withers', 'body', (-2, 20, -8.5), (4, 1.25, 6)); B('back', 'body', (-1.5, 20.25, -3), (3, .5, 8))
    B('croup', 'body', (-4.5, 13, 5), (9, 8, 4.5)); B('croup2', 'body', (-3, 20.5, 4), (6, 1, 5)); B('rump', 'body', (-3.5, 13.5, 9), (7, 6.5, 1.25))
    B('neck1', 'head_parts', (-2.5, 13.5, -15.5), (5, 9, 9), (4, 0, 0), (0, 18, -11)); B('neck2', 'head_parts', (-2, 21, -15), (4, 9, 7), (-4, 0, 0), (0, 22, -11)); B('throat', 'head_parts', (-1.5, 24, -15.75), (3, 3, 2))
    B('skull', 'head', (-2.5, 26.5, -16), (5, 5, 6)); X('jowl_*', 'head', (1.75, 25.5, -15.25), (1, 4, 4.5)); B('face', 'head', (-1.75, 26.5, -19.5), (3.5, 4, 4)); B('noseline', 'head', (-1, 30, -20), (2, 1, 5), (5, 0, 0), (0, 31, -15)); B('muzzle', 'head', (-2, 26.25, -22), (4, 3.5, 3.5)); X('nostril_*', 'head', (1.25, 27.5, -22.25), (1, 1.5, 1.5)); B('jawbone', 'jaw', (-1.5, 25.25, -21.5), (3, 1.5, 7.5))
    if ass: L = 6 if k == 'donkey' else 5; X('ear_*', '*_ear', (.75, 30.5, -11), (2, L - 1.5, 1), (0, 0, 14), (1.5, 31, -10.5)); X('eartip_*', '*_ear', (1.25, 29 + L, -11), (1, 1.5, 1), (0, 0, 14), (1.5, 31, -10.5))
    else: X('ear_*', '*_ear', (.75, 31, -11.25), (1.5, 2, 1), (0, 0, 5), (1.5, 31, -10.5)); X('eartip_*', '*_ear', (1.25, 32.75, -11.25), (.75, 1, 1), (0, 0, 5), (1.5, 31, -10.5))
    if ass:
        for i, (y, z) in enumerate(((17.5, -8), (21, -8.5), (24.5, -8.5), (28, -8.75))): B('mane%d' % i, 'head_parts', (-.5, y, z), (1, 4, 1.75))
        B('forelock', 'head', (-.5, 31, -12.5), (1, 1, 3))
    else:
        for i, (y, z, d) in enumerate(((17, -8, 2.5), (20.5, -8.75, 2.75), (24, -9, 3), (27.5, -9.75, 2.75))): B('mane%d' % i, 'head_parts', (-.75, y, z), (1.5, 4, d)); B('lock%d' % i, 'head_parts', (1.5, y - .75, z - 1.75), (1.25, 4, 2.5), (0, 0, 5), (2, y + 3, z))
        B('forelock', 'head', (-1, 29.5, -16.75), (2, 2.75, 1.25)); B('crownlock', 'head', (-1, 31, -15.5), (2, .75, 6))
    # legs
    X('shoulder_*', '*_front_leg', (2, 9.5, -12), (2.75, 7.5, 5)); X('forearm_*', '*_front_leg', (2.25, 5, -11.5), (2.5, 5, 3)); X('carpus_*', '*_front_knee', (2.25, 4.5, -11.5), (2.5, 2, 2.75)); X('cannon_*', '*_front_knee', (2.5, 1.5, -11), (2, 3.5, 2))
    X('thigh_*', '*_hind_leg', (1.75, 9, 3.75), (3.25, 8.5, 6)); X('gaskin_*', '*_hind_leg', (2.25, 5, 6), (2.75, 5, 4)); X('tarsus_*', '*_hind_knee', (2.25, 4.5, 7.5), (2.5, 2.25, 3)); X('shank_*', '*_hind_knee', (2.5, 1.5, 7.75), (2, 3.5, 2.25))
    for f, z in (('front', -11.5), ('hind', 7.25)): X('pastern_%s_*' % f, '*_%s_foot' % f, (2.25, 1.5, z + .25), (2.5, 1.25, 2.5)); X('hoof_%s_*' % f, '*_%s_foot' % f, (2, 0, z - .25), (3, 1.75, 3.25))
    if ass: B('dock', 'tail', (-.75, 11.5, 8.25), (1.5, 9, 1.5)); B('tassel', 'tail2', (-1.25, 6, 8.25), (2.5, 6, 2.5)); B('tassel2', 'tail2', (-.75, 4.5, 8.75), (1.5, 1.5, 1.5))
    else: B('dock', 'tail', (-1, 16, 8), (2, 4.5, 2)); B('switch1', 'tail', (-1.5, 10.5, 8), (3, 6.5, 3)); B('switch2', 'tail2', (-1.25, 5.5, 8.25), (2.5, 6.5, 2.5)); B('switch3', 'tail2', (-.75, 3.5, 8.75), (1.5, 2, 1.5))
    # tack
    B('cloth', 'saddle', (-5.25, 13.5, -5.5), (10.5, 7.5, 9)); B('seat', 'saddle', (-3, 21, -4.5), (6, .75, 7)); B('pommel', 'saddle', (-1.5, 21.5, -5), (3, 1.5, 1.5)); B('cantle', 'saddle', (-3, 21.5, 2), (6, 1.5, 1.25)); X('flap_*', 'saddle', (5, 14.5, -3.5), (.75, 6.5, 5)); B('girth', 'saddle', (-5, 10, -2), (10, 4, 2)); X('strap_*', 'saddle', (5.75, 12, -1.5), (.25, 5, .75)); X('stirrup_*', 'saddle', (5.5, 10, -2.25), (.75, 2.25, 2.25))
    B('brow', 'head_saddle', (-2.75, 30.25, -16.25), (5.5, .75, 6.5)); B('cheekstrap', 'head_saddle', (-3, 25.25, -13.5), (6, 6.5, .75)); B('noseband', 'mouth_saddle_wrap', (-2, 25, -18.75), (4, 6, .75)); X('*_bit', '*_saddle_mouth', (1.75, 26.25, -19), (.75, 1.5, 1.5)); X('*_rein', '*_saddle_line', (2.75, 26, -18.5), (.25, .75, 16.5), (-32, 0, 0), (2.5, 26.5, -18.5))
    if ass:
        for s, m in (('left', 1), ('right', -1)): g.part(s + '_chest', (6 * m, 21, 5), 'body')
        X('*_box', '*_chest', (4.5, 13, 1), (3, 5.5, 8)); X('*_lid', '*_chest', (4.5, 18.5, 1), (3, 2.5, 8)); X('*_lock', '*_chest', (7.5, 17, 4), (.75, 2, 2)); X('*_belt', '*_chest', (4, 20.5, 2), (1.5, .75, 1)); X('*_belt2', '*_chest', (4, 20.5, 7), (1.5, .75, 1))
    return g.done()


def armour():
    g = bones(Geo('horse_armor')); B = g.box; X = g.both
    B('croupier', 'body', (-5, 13, 3.5), (10, 8.75, 6.5)); B('crest', 'body', (-1, 21.5, 4), (2, .75, 5.5)); B('blanket', 'body', (-5.75, 12.5, -6), (11.5, 8.5, 9.5)); B('peytral', 'body', (-4.5, 11, -12.75), (9, 7.5, 5.5)); B('boss', 'body', (-1.25, 13, -13.75), (2.5, 2.5, 1))
    B('crinet1', 'head_parts', (-3, 17.5, -14), (6, 4, 6), (4, 0, 0), (0, 18, -11)); B('crinet2', 'head_parts', (-2.5, 21.5, -13.5), (5, 3.5, 5), (-4, 0, 0), (0, 22, -11)); B('crinet3', 'head_parts', (-2.5, 25, -13), (5, 2.5, 4.25), (-4, 0, 0), (0, 22, -11))
    B('chanfron', 'head', (-2.75, 28.5, -17), (5.5, 4, 5.5)); B('visor', 'head', (-2, 29, -20.25), (4, 2.25, 4)); B('spike', 'head', (-.5, 32, -16.5), (1, 2.5, 1), (-20, 0, 0)); X('earguard_*', 'head', (2.25, 30, -12), (.75, 2, 2))
    X('pauldron_*', '*_front_leg', (4.5, 10, -12.25), (.75, 6.5, 5.5)); X('vambrace_*', '*_front_leg', (2, 5.5, -11.75), (3.25, 4, 3.5)); X('cuisse_*', '*_hind_leg', (4.75, 9, 3.5), (.75, 7.5, 6.5)); X('greave_*', '*_hind_leg', (2, 5.5, 5.75), (3.25, 4, 4.5))
    return g.done()


G, D, M, A = shape(), shape('donkey'), shape('mule'), armour()
# coat, mane and tail, muzzle, hoof; how far the dark of the lower legs climbs, and what else marks it
COATS = {
    'horse_white': ('858585 969696 a5a5a5 b4b4b4 bcbcbc cecece dbdbdb', '969696 a5a5a5 bcbcbc cecece dbdbdb e8e8e8', '5c5c5c 6e6e6e 7e7e7e a5a5a5', '48342b 5c4438 73584b 7e6154', 0, 'dapple'),
    'horse_creamy': ('472a08 58340b 623b0e 6f4515 7a4c1c 835623 946734', '080000 100200 190600 1c0800 260d01 33140a', '1a0c04 2b1606 3a2208 472a08', '48342b 674d40 7e6154 896b5d', 0, 'socks blaze'),
    'horse_chestnut': ('32130b 461a0f 511e11 5c2517 672718 763410 8b471b', 'a37946 b68b56 c69962 cfa26b ddb88b e4c298', '32130b 45200c 511e11 5c2517', '48342b 5c4438 73584b 7e6154', 5, ''),
    'horse_brown': ('220e03 2e1304 3a1805 3f1b08 491f09 4e220b 5a2b13', '080000 100200 190600 1c0800 260d01 33140a', '1b0d05 231107 2e1304 3a1805', '2b2a2d 363437 515151 636363', 5, ''),
    'horse_black': ('0d0f12 131519 181a1e 1c1e24 1f2128 24262e 2d3039', '050507 0d0f12 131519 181a1e 1f2128 2a2d36', '050507 0d0f12 131519 181a1e', '2b2a2d 363437 515151 636363', 4, ''),
    'horse_gray': ('2e2e2e 393939 424242 4a4a4a 505050 606060 6c6c6c', '1c1c1c 262626 2e2e2e 393939 424242 505050', '222222 2e2e2e 393939 424242', '2b2a2d 363437 515151 636363', 5, 'dapple'),
    'horse_darkbrown': ('0e0602 140a04 1a0d06 211108 28150c 301a10 3a2115', '0a0401 0e0602 140a04 1a0d06 211108 301a10', '0a0401 0e0602 140a04 1a0d06', '2b2a2d 363437 515151 636363', 4, ''),
    'donkey': ('52463a 5a4e43 655749 6f6053 776658 806e5e 8b7867', '0f0f0f 161616 1e1e1e 242424 2f2d2b 3a3734', 'b2ab9f c1bcac cbc7bb dedbd2', '2b2a2d 373737 515151 636363', 0, 'ass'),
    'mule': ('231311 2e1714 381f17 3e2418 442719 502c1a 5d3622', '0f0f0f 161616 1e1e1e 242424 2f2d2b 3a3734', '735949 8e7c6d 9d8c74 b09f86', '2b2a2d 373737 515151 636363', 4.5, 'ass'),
}
TACK = ('cloth', 'seat', 'pommel', 'cantle', 'flap_left', 'flap_right', 'girth', 'strap_left', 'strap_right', 'stirrup_left', 'stirrup_right', 'brow', 'cheekstrap', 'noseband', 'left_bit', 'right_bit', 'left_rein', 'right_rein') + tuple(a + b for a in ('left_', 'right_') for b in ('box', 'lid', 'lock', 'belt', 'belt2'))
hx = lambda q: ('%02x' * 3) % tuple(int(v) for v in q)
bare = np.vectorize(lambda a: a.replace('_left', '').replace('_right', '').replace('left_', '').replace('right_', '').replace('_front', '').replace('_hind', ''), otypes=[object])
CREAM = ramp('b9a9a0 cfc0b8 e0d3cc f4e7e0 fff5ee')


def horse(name):
    coat, mane, muz, hoof, dark_to, marks = COATS[name]; C, H, Z, F = ramp(coat), ramp(mane), ramp(muz), ramp(hoof); key = name if name in ('donkey', 'mule') else 'horse'; s = Skin(key); P, N = s.P, s.N; x, y, z = P[..., 0], P[..., 1], P[..., 2]; b = bare(s.box); on = lambda *k: np.isin(b, k); dk = shade(s); j = blocks(P, (.5, .5, .5), 6) - .5
    lv = .55 + s.light(2, 24, .34) + s.fur(3, (1, 1, 1.5), .16, .13) - .38 * dk; s.put(s.all, s.tone(C, lv)); legs = on('shoulder', 'forearm', 'carpus', 'cannon', 'thigh', 'gaskin', 'tarsus', 'shank', 'pastern'); low = on('forearm', 'carpus', 'cannon', 'gaskin', 'tarsus', 'shank', 'pastern')
    trunk = on('barrel', 'rib', 'belly', 'chest', 'pec', 'withers', 'back', 'croup', 'croup2', 'rump', 'shoulder', 'thigh', 'neck1')
    if 'dapple' in marks: n = noise(P, (1.8, 1.8, 1.8), 11); s.put(trunk & (n > .60), s.tone(C, lv + .17)); s.put(trunk & (n < .36), s.tone(C, lv - .13))
    if dark_to: s.put(low & (y < dark_to + 2 * j), s.tone(C, lv - .30))
    if 'socks' in marks: s.put(low & (y < 5.2 + .8 * j) & (y > 3.4), hexa('8a6a5c')); s.put(low & (y < 4.6), s.tone(CREAM, lv + .1)); s.put(low & (y < 3), hexa('bb9784')); s.put(low & (y < 2.4), s.tone(ramp('1c0f0a 2b1a13 3a261d'), lv))
    if 'ass' in marks:
        pale = ramp('8c8175 a59d90 b2ab9f c1bcac cbc7bb') if name == 'donkey' else ramp('5f4a3b 735949 8e7c6d 9d8c74 ab9a82')
        s.put(on('belly') | on('barrel', 'rib') & (y < 12.8 + .8 * j) | on('forearm', 'gaskin', 'shoulder', 'thigh') & (N[..., 0] * np.sign(x) < -.5) & (y > 6), s.tone(pale, lv + .15)); s.put(on('pec') & (np.abs(x) < 1.5), s.tone(pale, lv)); s.put(on('back', 'withers', 'croup2') & (np.abs(x) < .6), s.tone(C, lv - .35))
        s.put(on('shoulder', 'withers') & (np.abs(z + 8.5) < .8) & (y > 14), s.tone(C, lv - .28))
        if name == 'mule': s.put(low & (blocks(P, (1, .5, 1), 9) > .72) & (y < 7), s.tone(C, lv - .3))
    s.put(on('hoof'), s.tone(F, .30 + .2 * y + .2 * N[..., 1] + s.fur(7, (.5, 3, .5), .3, .1))); s.put(on('hoof') & (y < .5), s.tone(F, .1))
    hair = np.array([[c.startswith(('mane', 'lock', 'forelock', 'crownlock', 'switch', 'tassel')) for c in r] for r in b]); s.put(hair, s.tone(H, .52 + s.light(6, 32, .15) + .55 * (blocks(P, (.5, 3.5, .5), 12) - .5) + .1 * N[..., 1] - .25 * dk)); s.put(on('dock'), s.tone(H if key == 'horse' else C, .5 + s.fur(12, (.5, 3, .5), .5)))
    # head
    hd = on('skull', 'jowl', 'face', 'noseline'); s.put(hd, s.tone(C, lv - .06 * on('jowl') + .06 * on('noseline'))); mz = on('muzzle', 'nostril', 'jawbone'); fade = z > -20.3 + j
    s.put(mz, s.tone(Z, .55 + .25 * N[..., 1] + s.fur(5, (.5, .5, .5), .2) - .3 * dk)); s.put(on('muzzle') & fade & (key == 'horse'), s.tone(C, lv - .12)); s.put(on('jawbone') & (z > -17) & (key == 'horse'), s.tone(C, lv - .1))
    if 'ass' in marks: s.put(on('face', 'noseline') & (z < -18 + j), s.tone(Z, .5 + j * .4))
    s.put(on('nostril') & (N[..., 2] < -.3), Z[0] * .55); s.put(on('nostril') & (np.abs(N[..., 0]) > .5) & (z < -21.5), Z[0] * .4)
    if 'blaze' in marks: s.put((on('noseline', 'crownlock') | on('skull', 'face') & (N[..., 1] > .5)) & (np.abs(x) < 1.1) & ~on('crownlock'), s.tone(CREAM, .7 + j * .4)); s.put(on('muzzle') & (N[..., 2] < -.5) & (np.abs(x) < 1), s.tone(ramp('b07e6c c89582 daa994'), .5 + j))
    if 'socks' in marks: pass
    ck = hx(C[0]); rim = hx(mix(C[1], C[0], .5)); pal = dict(K='0a0a0c', w='d9d9dc', o=ck, r=rim)
    if 'ass' in marks: pal['r'] = hx(ramp(muz)[1]); pal['o'] = hx(C[1])
    for f, fl in ((RIGHT, 0), (LEFT, 1)): s.stamp(('skull', 0, f), '.......ooo..\n......owKKo.\n......owKKo.\n.......rrr..', pal, (0, 2), fl)
    e = on('ear', 'eartip'); s.put(e, s.tone(C, lv + .02)); inner = e & (N[..., 2] < -.5) & (s.T[..., 0] > 0) & (s.T[..., 0] < s.S[..., 0] - 1); s.put(inner, s.tone(ramp('7b6b60 9b8a7d b7a799') if key != 'horse' else np.array([C[0] * .8, C[0]]), .5 + j)); s.put(on('eartip') & (y > 0) & (N[..., 1] > .5), C[0])
    tack(s, dk, j, key); return s.image()


def tack(s, dk, j, key):
    P, N = s.P, s.N; b = bare(s.box); on = lambda *k: np.isin(b, k); y, z = P[..., 1], P[..., 2]; T, S = s.T, s.S; edge = (T[..., 0] < 1) | (T[..., 1] < 1) | (T[..., 0] >= S[..., 0] - 1) | (T[..., 1] >= S[..., 1] - 1)
    L = ramp('4a230c 5c2c10 703817 84441d 985225 ab6231'); lv = .55 + .22 * N[..., 1] + .35 * (blocks(P, (.5, .5, 1), 14) - .5) - .3 * dk; I = ramp('57575a 78787c 9b9ba0 bcbcc1 dcdce0')
    s.put(on('cloth'), s.tone(ramp('6b3a1a 7f4722 93562b a56638 b57646'), lv)); s.put(on('cloth') & (edge | (y < 14)), s.tone(L, lv - .25)); s.put(on('cloth') & (N[..., 1] < -.5), [0, 0, 0], 0)
    s.put(on('seat', 'pommel', 'cantle', 'flap'), s.tone(L, lv + .05)); s.put(on('flap', 'cantle', 'pommel') & edge, s.tone(L, lv - .28)); s.put(on('girth', 'strap', 'brow', 'cheekstrap', 'noseband', 'rein'), s.tone(L, lv - .1)); s.put(on('stirrup', 'bit'), s.tone(I, lv + .1)); s.put(on('stirrup') & (np.abs(N[..., 0]) > .5) & ~edge, [0, 0, 0], 0)
    s.put(on('girth') & (N[..., 1] > .5) | on('cheekstrap', 'noseband') & (np.abs(N[..., 2]) > .5), s.tone(L, lv - .15))
    s.put(on('brow') & (N[..., 1] > .5), [0, 0, 0], 0); s.put(on('brow') & (N[..., 1] < -.5), [0, 0, 0], 0)
    if key == 'horse': return
    O = ramp('6f4a14 8a5f1b a76e1f bd8128 d1963a'); W = ramp('1f1b15 2a251d 372f25 453c2f'); m = on('box', 'lid'); plank = np.mod(y, 2) < .5
    s.put(m, s.tone(O, lv - .25 * plank)); s.put(m & edge, s.tone(W, lv)); s.put(on('lock'), s.tone(I, lv + .1)); s.put(on('belt', 'belt2'), s.tone(L, lv))


def markings(kind):
    s = Skin('horse'); P, N = s.P, s.N; x, y, z = P[..., 0], P[..., 1], P[..., 2]; b = bare(s.box); on = lambda *k: np.isin(b, k); dk = shade(s); j = blocks(P, (.5, .5, .5), 6) - .5; hair = np.array([[c.startswith(('mane', 'lock', 'forelock', 'crownlock', 'switch', 'dock')) for c in r] for r in b])
    skin_ = ~np.isin(s.box, TACK) & s.all & ~on('hoof', 'jawbone', 'nostril') & ~hair; W = ramp('b9b1ab cbc4be dcd6d1 eae5e1 f6f2ef ffffff'); lv = .62 + s.light(2, 24, .3) + s.fur(3, (1, 1, 1.5), .16, .13) - .38 * dk; low = on('forearm', 'carpus', 'cannon', 'gaskin', 'tarsus', 'shank', 'pastern'); front = (on('noseline') | on('skull', 'face') & (N[..., 1] > .5) | on('skull') & (N[..., 2] < -.5)); eye = on('skull') & (np.abs(N[..., 0]) > .5)
    e = .5 * (blocks(P, (1, 1, 1), 5) - .5) + .7 * (noise(P, (3, 3, 3), 5) - .5)
    if kind == 'white': m = low & (y < 6 + 1.5 * j) & (y > 1.4) | front & (np.abs(x) < .9 + .5 * j)
    elif kind == 'whitefield':
        m = np.zeros(s.all.shape, bool)
        for a, c, d, r, q, t in ((0, 23, 5, 6, 4, 4), (5.5, 18, -8.5, 3, 4.5, 4), (-5.5, 19, -6, 3, 4, 5), (5.5, 12.5, 6, 3, 5, 5.5), (-5.5, 13, 3, 3, 4, 6), (0, 14, -13, 3, 4, 3)): m |= ((x - a) / r) ** 2 + ((y - c) / q) ** 2 + ((z - d) / t) ** 2 + e < 1
        m &= skin_ & ~on('skull', 'face', 'noseline', 'muzzle', 'jowl'); m |= front & (np.abs(x) < 1.6 + j) | on('face') & (y > 30 + j)
    else:
        q = P / 2.6; i = np.floor(q); best = np.full(y.shape, 9.); 
        for a in (-1, 0, 1):
            for c in (-1, 0, 1):
                for d in (-1, 0, 1): k = i + [a, c, d]; o = np.stack([_h(k, 60 + t) for t in range(3)], -1) * .7 + .15; r = .62 + .5 * _h(k, 64); D_ = np.sqrt(((k + o - q) ** 2).sum(-1)) / r; best = np.minimum(best, np.where(_h(k, 65) < (.8 if kind == 'whitedots' else .9), D_, 9))
        m = best < (.40 if kind == 'whitedots' else .50 + .16 * np.clip((y - 12) / 9, 0, 1)); m &= ~low | (y > 5)
    if kind == 'blackdots': s.put(m & skin_ & ~eye, s.tone(ramp('050303 0b0706 140d0a'), lv - .2), 225)
    else: s.put(m & skin_ & ~eye, s.tone(W, lv))
    return s.image()


METAL = {'iron': ('6e6e72 8e8e92 acacb0 c6c6ca dedee1 f5f5f7', '16161a 232329 303038 40404a', '5a0f12 7a1519'), 'gold': ('8a5a10 b87a14 dca01e f0c338 fbe25c fff6a8', '2a0406 3c070a 520b0f 6a1116', '7d7d82 a5a5aa'), 'diamond': ('0f6f6c 17938c 24b8ae 3cd6cc 74ebe2 c4fbf6', '5c5a0a 7c790d 9c9912 b5b11c', '7d7d82 a5a5aa'), 'leather': ('8f8f8f a8a8a8 c0c0c0 d6d6d6 e9e9e9 fbfbfb', '4c4c4c 5e5e5e 707070 828282', '363636 484848')}


def armor(kind):
    M_, B_, T_ = map(ramp, METAL[kind]); s = Skin('horse_armor'); P, N = s.P, s.N; x, y, z = P[..., 0], P[..., 1], P[..., 2]; b = bare(s.box); on = lambda *k: np.isin(b, k); dk = shade(s); T, S = s.T, s.S; lowedge = (T[..., 1] >= S[..., 1] - 1) & (np.abs(N[..., 1]) < .8); hem = (T[..., 1] >= S[..., 1] - 2) & (np.abs(N[..., 1]) < .8); top = (T[..., 1] < 1) & (np.abs(N[..., 1]) < .8); side = (T[..., 0] < 1) | (T[..., 0] >= S[..., 0] - 1)
    lv = .56 + .24 * N[..., 1] + .3 * (blocks(P, (1, 1.5, 1), 3) - .5) + .1 * (blocks(P, (.5, .5, .5), 4) - .5) - .35 * dk + s.light(6, 24, .15); s.put(s.all, s.tone(M_, lv)); s.put(top, s.tone(M_, lv + .22)); s.put(lowedge, s.tone(M_, lv - .4))
    band = on('croupier', 'peytral') & (np.abs(N[..., 1]) < .8) & (np.mod(y + .25, 2.5) < .5); s.put(band, s.tone(M_, lv - .28)); riv = on('croupier', 'peytral', 'pauldron', 'cuisse') & (np.mod(y - .5, 2.5) < .5) & (np.mod(T[..., 0], 4) == 1); s.put(riv, M_[-1])
    c = on('blanket'); s.put(c, s.tone(B_, lv)); fr = c & (side | hem) & (np.abs(N[..., 1]) < .8) | c & (N[..., 1] > .5) & ((T[..., 1] < 1) | (T[..., 1] >= S[..., 1] - 1)); s.put(fr, s.tone(T_, lv)); s.put(c & (T[..., 1] >= S[..., 1] - 1) & (np.abs(N[..., 1]) < .8) & (T[..., 0] % 2 == 1), [0, 0, 0], 0); s.put(c & (N[..., 1] < -.5), [0, 0, 0], 0)
    if kind == 'iron': mail = on('crinet1') & ((T[..., 0] + T[..., 1]) % 2 == 0); s.put(mail, s.tone(M_, lv - .3))
    return s.image()


def files():
    F = {'horse/' + n: horse(n) for n in COATS}; F.update({'horse/horse_markings_' + n: markings(n) for n in ('white', 'whitefield', 'whitedots', 'blackdots')}); F.update({'horse/armor/horse_armor_' + n: armor(n) for n in METAL}); return F


if __name__ == '__main__':
    from view import sheet
    F = files(); w = (255,) * 3; no = TACK; I = lambda n, h=no, *x: [('donkey' if n == 'donkey' else 'mule' if n == 'mule' else 'horse', F['horse/' + n], w, h)] + [((k, F['horse/' + t], c, no)) for k, t, c in x]; e = dict(px=13, mid=(0, 15.5, -4)); mk = lambda t: ('horse', 'horse_markings_' + t, w); ar = lambda t, c=w: ('horse_armor', 'armor/horse_armor_' + t, c); chest = tuple(t for t in TACK if t.split('_')[-1] in ('box', 'lid', 'lock', 'belt', 'belt2')); print(G.height, len(G.cubes), D.height, A.height)
    sheet([[(I('horse_brown'), 35, 18, e), (I('horse_brown'), 90, 0, e), (I('horse_brown'), 0, 5, e), (I('horse_brown', ()), 35, 18, e), (I('horse_brown', ()), 90, 0, e)], [(I('horse_' + k), 35, 18, e) for k in ('white', 'creamy', 'chestnut', 'black', 'gray')], [(I('horse_darkbrown'), 35, 18, e), (I('donkey', ()), 35, 18, e), (I('donkey'), 90, 0, e), (I('mule'), 35, 18, e), (I('horse_brown'), 145, 20, e)], [(I('horse_brown', no, mk(t)), 35, 18, e) for t in ('white', 'whitefield', 'whitedots', 'blackdots')] + [(I('horse_brown', no, ar('iron')), 35, 18, e)], [(I('horse_brown', no, ar(t)), 35, 18, e) for t in ('gold', 'diamond')] + [(I('horse_brown', no, ar('leather', (160, 101, 64))), 35, 18, e), (I('horse_white', no, ar('iron')), 90, 0, e), (I('horse_white', no, ar('diamond')), 145, 20, e)]], '/tmp/horse.png', size=380)
