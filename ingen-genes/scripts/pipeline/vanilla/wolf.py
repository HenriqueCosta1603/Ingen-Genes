"""Wolves of the nine kinds, each wild, tame and angry: a new body on the bones of the game's wolf, with the colours and the pattern each kind has in the game. Collar and armour are shapes of their own on the same bones."""
from skin import *
from geo import Geo, shade
# back, flank, mane, breast, legs, lower legs, feet, tail, crown, cheeks, muzzle, bridge of the nose, inside and back of the ears
KINDS = {
    'wolf': dict(back='8d8884 9f9a96 b3afae c1bebe cac7c8 d3cfcf', side='a9a5a3 b8b4b3 c1bebe cac7c8 d3cfcf dddadb', mane='9f9a96 b3afae c1bebe cac7c8 d3cfcf dddadb', bib='b0aaa7 c1bebe cac7c8 d3cfcf dddadb e8e6e6', leg='b0aaa7 c1bebe c6c3c3 cac7c8 d3cfcf dddadb', low='87807b 9a9591 9f9a96 b0aaa7 bab5b3', foot='b0aaa7 c1bebe cac7c8 d5d0d0', tail='b0aaa7 c1bebe cac7c8 d3cfcf dddadb e8e6e6', top='c1bebe cac7c8 d3cfcf dddadb', cheek='7a6448 958679 b0a294 cabfb4', muz='c0a28c ceaf96 d4b5a4 e4d8d9', mtop='a88f7f c4ab9c d4b5a4 dfc3b2', ear='c1bebe d3cfcf dddadb', earb='2d2d28 3b3a36 55534e', tip='494239'),
    'wolf_ashen': dict(back='564f62 625a6e 736e7d 7f7c8b 89848e 948b93', side='6f6b7b 7f7c8b 89848e 948b93 9c929f a4a3b2', mane='625a6e 6f6b7b 7f7c8b 89848e 948b93 a4a3b2', bib='a4a3b2 bbc0c8 d6dfe0 e6ede6 f2f7ed fafcf7', leg='948b93 a4a3b2 c4c8cd d6dfe0 e6ede6 f2f7ed', low='a4a3b2 bbc0c8 d6dfe0 dfe7e4 e6ede6', foot='a4a3b2 bbc0c8 c8ced4 d6dfe0', tail='625a6e 6f6b7b 7f7c8b 948b93 a4a3b2 bbc0c8', top='7f7c8b 89848e 948b93 9c929f', cheek='bbc0c8 d6dfe0 e6ede6 f2f7ed', muz='c8ced0 e6ede6 f2f7ed ffffff', mtop='bbc0c8 d6dfe0 e6ede6 f2f7ed', ear='c6cdd0 e6ede6 ffffff', earb='6f6b7b 7f7c8b 89848e', tip='f2f7ed'),
    'wolf_black': dict(back='1c1719 242126 2a2930 302f39 39363c 454044', side='242126 2a2930 302f39 35333b 39363c 454044', mane='1c1719 242126 2a2930 302f39 39363c 454044', bib='242126 2a2930 302f39 39363c 454044 504b50', leg='1c1719 242126 2a2930 302f39 39363c 454044', low='1c1719 242126 2a2930 302f39 35333b', foot='1a1619 242126 2a2930 35333b', tail='1c1719 242126 2a2930 302f39 39363c 454044', top='2a2930 302f39 39363c 454044', cheek='242126 302f39 39363c 454044', muz='2a2930 302f39 39363c 454044', mtop='242126 302f39 39363c 454044', ear='39363c 454044 565055', earb='242126 302f39 39363c', tip='1c1719'),
    'wolf_chestnut': dict(back='685551 75615c 806a64 88716a 9b8278 ab9186', side='88716a 9b8278 ac9182 c2a594 d0b09e e1c0ae', mane='75615c 806a64 88716a 9b8278 ac9182 c2a594', bib='ac9182 c2a594 d0b09e e1c0ae ecccb9 f6d5bf', leg='ac9182 c2a594 d0b09e d9b8a6 e1c0ae ecccb9', low='3a2e31 453639 504143 5c4a4c 685551', foot='2c2326 3a2e31 453639 504143', tail='75615c 88716a 9b8278 c2a594 d0b09e e1c0ae', top='9b8278 c2a594 d0b09e e1c0ae', cheek='75615c 9b8278 c2a594 e1c0ae', muz='453639 504143 5c4a4c 685551', mtop='3a2e31 504143 5c4a4c 685551', ear='b07f7c c49592 efb7b1', earb='453639 504143 685551', tip='3a2e31'),
    'wolf_rusty': dict(back='4f3328 5d3a2a 6b4234 7a4b3c 875237 965742', side='613a2b 6b4234 7a4b3c 875237 965742 a8624a', mane='4f3328 613a2b 6b4234 7a4b3c 875237 a8624a', bib='875237 a8624a b77040 c37842 d2874f dc9a66', leg='7a4b3c 875237 a8624a b06a3c b77040 c37842', low='a8624a b77040 c37842 c5916a c8a892', foot='b0927d c8a892 d4beaa dfd4c8', tail='4f3328 613a2b 6b4234 875237 a8624a b77040', top='6b4234 7a4b3c 875237 965742', cheek='875237 a8624a c8a892 dfd4c8', muz='d9cfc0 ebe3d7 f6f2ea ffffff', mtop='a8624a c37842 d2874f e29a5c', ear='c8b8a8 dfd4c8 fffffa', earb='875237 a8624a b77040', tip='f6f2ea'),
    'wolf_snowy': dict(back='828192 9f9ead b6bbc2 d0d9da e4ebe4 f5f5eb', side='b6bbc2 c4cace d0d9da e4ebe4 f5f5eb fffffa', mane='9f9ead b6bbc2 d0d9da e4ebe4 f5f5eb fffffa', bib='b6bbc2 d0d9da e4ebe4 f5f5eb fafaf4 fffffa', leg='b6bbc2 c4cace d0d9da e4ebe4 f5f5eb fffffa', low='9498a4 a6abb4 b6bbc2 d0d9da e4ebe4', foot='7f828f 9498a4 a6abb4 b6bbc2', tail='9f9ead b6bbc2 d0d9da e4ebe4 f5f5eb fffffa', top='b6bbc2 d0d9da e4ebe4 fffffa', cheek='b6bbc2 d0d9da e4ebe4 f5f5eb', muz='9498a4 a6abb4 b6bbc2 d0d9da', mtop='9498a4 a6abb4 b6bbc2 c4cace', ear='d0d9da f5f5eb fffffa', earb='9f9ead b6bbc2 d0d9da', tip='828192'),
    'wolf_spotted': dict(back='905e2e b0672b be7636 ca843f d6904a e28f3b', side='905e2e a5642c b0672b be7636 ca843f d6904a', mane='905e2e a5642c b0672b be7636 ca843f d6904a', bib='2a282f 302f37 393843 41404d 4d4b58 5a5866', leg='905e2e a5642c b0672b be7636 ca843f cb996c', low='be7636 cb996c d6af90 cec6c4 dbd3d3', foot='b5a8a9 cec6c4 dbd3d3 ebe2df', tail='2a282f 302f37 41404d b5a8a9 dbd3d3 ebe2df', top='b0672b be7636 ca843f e28f3b', cheek='302f37 393843 905e2e ca843f', muz='26252c 302f37 393843 41404d', mtop='302f37 393843 41404d 4d4b58', ear='b5a8a9 ebe2df f7eded', earb='b0672b ca843f e28f3b', tip='ebe2df'),
    'wolf_striped': dict(back='998662 ae986f bfa779 ccb282 dcc191 f0d4a4', side='998662 ae986f bfa779 ccb282 dcc191 f0d4a4', mane='998662 ae986f bfa779 ccb282 dcc191 f0d4a4', bib='998662 ae986f bfa779 ccb282 dcc191 f0d4a4', leg='998662 ae986f bfa779 ccb282 dcc191 e6cc9b', low='3c342a 514738 5c503f 685a43 75664c', foot='2e2820 3c342a 463d31 514738', tail='514738 75664c 998662 bfa779 ccb282 dcc191', top='998662 ccb282 dcc191 f0d4a4', cheek='877658 bfa779 ccb282 dcc191', muz='453c2f 514738 5c503f 685a43', mtop='3c342a 514738 5c503f 685a43', ear='b86f5a d8967e f7b398', earb='514738 685a43 877658', tip='3c342a'),
    'wolf_woods': dict(back='2c2419 352b1e 3e3122 493b2a 493d2a 58472f', side='493d2a 58472f 665232 76593b 8b6843 a97e56', mane='3e3122 493b2a 493d2a 58472f 665232 866444', bib='866444 a47b4f a97e56 ad8256 bc8b5f cb9c70', leg='a89b88 b0a28e b9ac97 c3b59e ccbda5 ddd0ba', low='9c8f7c a89b88 b9ac97 c3b59e ccbda5', foot='8e816e a89b88 b2a48f b9ac97', tail='2c2419 3e3122 493d2a 58472f 76593b a97e56', top='493b2a 58472f 665232 76593b', cheek='76593b a97e56 a89b88 b9ac97', muz='a89b88 ccbda5 ddd0ba efe4d0', mtop='8b6843 a97e56 bc8b5f cb9c70', ear='ccbda5 ddd0ba f4e6d2', earb='493b2a 58472f 665232', tip='2c2419'),
}
hx = lambda q: ('%02x' * 3) % tuple(int(v) for v in q)


def bones(g):
    g.part('head', (0, 10.5, -6.5)); g.part('real_head', (0, 10.5, -6.5), 'head'); g.part('jaw', (0, 9, -9.5), 'real_head'); g.pair('*_ear', (2, 13, -7.5), 'real_head')
    g.part('body', (0, 10, 2), rest=(90, 0, 0)); g.part('upper_body', (-1, 10, -3), rest=(90, 0, 0))
    for sd, x, k in (('left', .5, 1.5), ('right', -2.5, -1.5)):
        for f, z, y, dz in (('front', -4, 3.75, 0), ('hind', 7, 4, 1.5)): g.part(f'{sd}_{f}_leg', (x, 8, z)); g.part(f'{sd}_{f}_knee', (k, y, z + dz), f'{sd}_{f}_leg'); g.part(f'{sd}_{f}_paw', (k, 1, z + (0 if f == 'front' else 1.25)), f'{sd}_{f}_knee')
    g.part('tail', (-1, 12, 8), rot=(36, 0, 0)); g.part('real_tail', (-1, 12, 8), 'tail'); g.part('tail2', (0, 7.5, 8), 'real_tail', rot=(-10, 0, 0)); return g


def shape():
    g = bones(Geo('wolf')); B = g.box; X = g.both
    # hind half
    B('loin', 'body', (-2.25, 8, -.5), (4.5, 5, 6)); B('croup', 'body', (-2.5, 8.5, 4.5), (5, 4.5, 4)); B('tuck', 'body', (-1.75, 7.5, -.5), (3.5, 1, 4)); B('spine', 'body', (-1, 12.75, 0), (2, .75, 7.5))
    # mane, breast and neck
    B('mane', 'upper_body', (-3, 7.5, -5.5), (6, 6.5, 5.5)); B('scruff', 'upper_body', (-2, 13.5, -5.5), (4, 1, 4.5)); X('ruff_*', 'upper_body', (2.5, 9, -5), (1, 4, 4)); B('neck', 'upper_body', (-2.5, 9, -8), (5, 5, 3), (-8, 0, 0)); B('breast', 'upper_body', (-2, 6.5, -6.25), (4, 5, 2)); B('keel', 'upper_body', (-2, 6.75, -4.5), (4, 1, 5))
    # head
    B('skull', 'real_head', (-3, 9, -10), (6, 5, 4)); B('crown', 'real_head', (-1.5, 13.75, -9.5), (3, .5, 3)); X('cheek_*', 'real_head', (2.5, 8.75, -8.75), (1, 3, 2), (0, 0, 0)); B('chin', 'real_head', (-2, 8, -9.5), (4, 1.5, 3))
    B('muzzle', 'real_head', (-1.5, 9, -13), (3, 2, 3.5)); B('stop', 'real_head', (-1, 10.5, -12), (2, 1, 2.5), (14, 0, 0)); B('nose', 'real_head', (-.75, 10.25, -13.5), (1.5, 1, 1)); B('lower', 'jaw', (-1.25, 8, -12.5), (2.5, 1, 3.5)); X('fang_*', 'real_head', (.75, 8.25, -12.75), (.5, 1, .5))
    X('ear_*', '*_ear', (1, 13.5, -8.5), (2, 2, 1), (0, 0, 4), (2, 13, -7.5)); X('eartip_*', '*_ear', (1.5, 15.5, -8.25), (1, 1, .75), (0, 0, 4), (2, 13, -7.5))
    # legs
    X('blade_*', '*_front_leg', (1, 6, -5.5), (2, 5, 3.25)); X('arm_*', '*_front_leg', (.75, 3.25, -5), (2, 4, 2)); X('shin_*', '*_front_knee', (1, .75, -4.75), (1.5, 3.25, 1.5)); X('paw_*', '*_front_paw', (.75, 0, -5.75), (2, 1.25, 3))
    X('thigh_*', '*_hind_leg', (1, 5, 4.75), (2, 6, 3.75)); X('gaskin_*', '*_hind_leg', (1, 3.25, 6.5), (2, 3, 2.75)); X('hock_*', '*_hind_knee', (.9, .75, 7.75), (1.5, 4, 1.5)); X('foot_*', '*_hind_paw', (.75, 0, 6.5), (2, 1.25, 3))
    # tail
    B('tail_a', 'real_tail', (-1, 9.5, 7), (2, 2.75, 2)); B('tail_b', 'real_tail', (-1.5, 6.5, 6.5), (3, 4, 3)); B('tail_c', 'tail2', (-1.25, 4, 6.75), (2.5, 3.5, 2.5)); B('tail_d', 'tail2', (-.75, 2.75, 7.25), (1.5, 1.5, 1.5))
    return g.done()


def collar():
    g = bones(Geo('wolf_collar', 64)); g.box('band', 'upper_body', (-3, 8.5, -6.5), (6, 6, 1), (-4, 0, 0), (0, 11.5, -6)); g.box('tag', 'upper_body', (-.75, 7.5, -8), (1.5, 1.5, .5)); return g.done()


def armour():
    g = bones(Geo('wolf_armor')); B = g.box; X = g.both
    B('plate1', 'upper_body', (-3.75, 9, -5.25), (7.5, 5.75, 2.5)); B('plate2', 'upper_body', (-3.5, 8.75, -2.75), (7, 5.75, 3)); B('gorget', 'upper_body', (-3, 6.25, -6.75), (6, 5, 1.5)); B('crest1', 'upper_body', (-1, 14.5, -5), (2, .75, 4.5))
    B('plate3', 'body', (-2.75, 8.5, 0), (5.5, 5.25, 2.75)); B('plate4', 'body', (-3, 8.75, 2.75), (6, 5, 2.75)); B('plate5', 'body', (-3, 9, 5.5), (6, 4.75, 3.25)); B('crest2', 'body', (-1, 13.5, .5), (2, .75, 7.5))
    B('helm', 'real_head', (-3.25, 11.75, -10.25), (6.5, 3, 4)); B('browplate', 'real_head', (-1.25, 11.25, -11.25), (2.5, 1, 2)); X('pad_*', '*_front_leg', (2.5, 6.25, -5.75), (1, 4, 3.75)); X('greave_*', '*_front_leg', (.5, 3, -5.25), (2.5, 2.5, 2.5)); X('cuisse_*', '*_hind_leg', (2.75, 6, 4.75), (1, 4.5, 3.75))
    return g.done()


G, C, A = shape(), collar(), armour()


def wolf(kind, mood):
    K = {k: ramp(v) for k, v in KINDS[kind].items()}; s = Skin('wolf'); P, N = s.P, s.N; x, y, z = P[..., 0], P[..., 1], P[..., 2]; dark = shade(s); b = np.vectorize(lambda a: a.replace('_left', '').replace('_right', ''), otypes=[object])(s.box); on = lambda *k: np.isin(b, k)
    j = blocks(P, (.5, .5, .5), 6) - .5; lv = .60 + s.light(3, 15, .30) + s.fur(3, (1, 1, 1.5), .26, .16) - .42 * dark; T = lambda k, d=0.: s.tone(K[k], lv + d)
    s.put(s.all, T('side')); mane = on('mane', 'scruff', 'ruff', 'neck', 'breast', 'keel'); hind = on('loin', 'croup', 'tuck', 'spine'); s.put(mane, T('mane'))
    s.put(on('mane', 'ruff') & (z > -1.5 + j) & (y < 13), T('mane', -.18))  # the ruff ends in a darker edge
    up = (y > 12.6 + .8 * j) | (N[..., 1] > .5) & (y > 11.5) | on('spine', 'scruff'); s.put((mane | hind) & up, T('back', .05)); streak = (blocks(P, (1, 9, 2), 5) > .62) & (N[..., 1] > .5); s.put((mane | hind) & up & streak, T('back', -.22))
    s.put(on('breast', 'keel', 'tuck', 'chin') | on('neck') & (y < 10.5 + j) | mane & (N[..., 2] < -.5) & (y < 11 + j), T('bib', .04))
    legs = on('blade', 'arm', 'shin', 'thigh', 'gaskin', 'hock'); s.put(legs, T('leg')); s.put(on('blade', 'thigh') & (y > 7.6 + 1.2 * blocks(P, (1, 9, 1), 4)), T('side')); s.put(legs & (y < 3.9 + .8 * j), T('low', .05)); s.put(on('paw', 'foot'), T('foot', .1))
    s.put(on('paw', 'foot') & (N[..., 2] < -.5) & (y < .6) & (np.abs(np.abs(x) - 1.75) < .26), K['foot'][0] * .72)
    s.put(on('tail_a', 'tail_b', 'tail_c', 'tail_d'), T('tail')); s.put(on('tail_d') | on('tail_c') & (N[..., 1] < -.8), s.tone(np.array([K['tip'][0] * .85, K['tip'][0]]), .5 + j))
    if kind == 'wolf_spotted':
        n = .8 * noise(P, (2.6, 2.6, 2.6), 31) + .2 * blocks(P, (1, 1, 1), 32); m = mane | hind | on('blade', 'thigh', 'tail_b'); s.put(m & (n > .53), T('bib', -.05)); s.put(m & (n < .33), s.tone(ramp('9c9092 b5a8a9 cec6c4 dbd3d3 ebe2df'), lv))
    if kind == 'wolf_striped':
        w = z + 1.2 * noise(P, (2, 3, 2), 35); m = (mane | hind | on('blade', 'thigh')) & (y > 7.6); s.put(m & (np.mod(w, 2.4) < 1.), s.tone(ramp('332c23 3c342a 514738 685a43 75664c'), lv - .05)); s.put(on('spine', 'scruff') & (np.abs(x) < 1), s.tone(ramp('332c23 3c342a 514738 685a43'), lv - .1))
    # head
    hd = on('skull', 'crown', 'cheek'); s.put(hd, T('top')); s.put(on('cheek') | on('skull') & (N[..., 2] > -.5) & (y < 10.5 + j), T('cheek')); s.put(on('cheek') & (y > 10.6 + j), T('top', -.1)); s.put(on('muzzle', 'lower'), T('muz', .05)); s.put(on('stop') | on('muzzle') & (N[..., 1] > .5), T('mtop', .05)); s.put(on('nose'), s.tone(ramp('08080a 131316 222228 33333b'), .45 + .45 * N[..., 1] + .3 * j)); s.put(on('fang'), hexa('f2ead8'), 255 if mood == '_angry' else 0)
    lip = hexa('1b1a1c') if kind != 'wolf_black' else hexa('0c0b0d'); s.put(on('lower') & (N[..., 1] < .5) & (y > 8.45), lip); s.put(on('lower') & (N[..., 1] > .5), hexa('9a4a4c')); s.put(on('muzzle') & (N[..., 1] < -.5), hexa('5c2a2e')); s.put(on('muzzle') & (N[..., 1] > -.5) & (y < 9.5) & (N[..., 1] < .5), lip)
    t, c = [hx(q) for q in K['top']], [hx(q) for q in K['cheek']]; pal = dict(K='0a0a0c', w='f0f0f0', t=t[2], u=t[1], c=c[1], C=c[0], n=hx(K['mtop'][1]), k=c[0], r='e0221a', R='8f0f0c')
    # twelve texels wide and ten high, seen from the front; the eyes sit where the original has them
    art = {'': '............\n............\n.....uu.....\n....unnu....\nwKKnnnnnnKKw\nwKKnnnnnnKKw\ncccnnnnnnccc\ncCCnnnnnnCCc\n.CCn....nCC.',
           '_tame': '............\n............\n.....uu.....\n...unnnnu...\nwKKtnnnntKKw\nwKKtnnnntKKw\ncccnnnnnnccc\ncCCnnnnnnCCc\n.CCn....nCC.',
           '_angry': '............\n............\nKKK......KKK\nKKKKunnuKKKK\nRrrKKnnKKrrR\nwrrKnnnnKrrw\ncccnnnnnnccc\ncCCnnnnnnCCc\n.CCn....nCC.'}[mood]
    if mood == '': art = art.replace('unnu', 'uttu', 1)
    s.stamp(('skull', 0, FRONT), art, pal)
    for f, fl in ((RIGHT, 0), (LEFT, 1)): s.stamp(('skull', 0, f), '.......u\n.......%s' % ('K' if mood != '_angry' else 'r'), {**pal, 'u': t[0]}, (0, 3), fl)
    # ears
    s.put(on('ear', 'eartip'), T('earb', -.1)); e = on('ear', 'eartip') & (N[..., 2] < -.5); s.put(e, T('ear', .1)); s.put(e & (np.abs(np.abs(x) - 2.05) > .72) & on('ear'), T('earb'))
    return s.image()


def files():
    F = {'wolf/' + k + m: wolf(k, m) for k in KINDS for m in ('', '_tame', '_angry')}
    s = Skin('wolf_collar'); y = s.P[..., 1]; s.put(s.all, s.tone(ramp('9a9a9a b8b8b8 d6d6d6 f0f0f0 ffffff'), .62 + .25 * s.N[..., 1] + s.fur(3, (.5, .5, .5), .2))); s.put(s.on('band') & (s.L[..., 2] > .3) & (s.N[..., 2] < .5) & (s.N[..., 2] > -.5), hexa('b0b0b0')); s.put(s.on('tag'), s.tone(ramp('cfcfcf e6e6e6 ffffff'), .5 + s.fur(4, (.5, .5, .5), .6))); F['wolf/wolf_collar'] = s.image()
    # armour of armadillo scutes: rosy brown bands with a darker hem. The overlay is what the dye tints, the cracks come on top
    s = Skin('wolf_armor'); P, N = s.P, s.N; x, y, z = P[..., 0], P[..., 1], P[..., 2]; dk = shade(s); SC = ramp('4a2226 63303a 7d3f45 9a5054 b0666a c27b7d d49492'); lo, hi = {}, {}
    for (n, _, f), (a, b, c, d) in s.rect.items(): m = s.box == n; lo[n], hi[n] = y[m].min(), y[m].max()
    q = np.vectorize(lambda n: lo.get(n, 0.), otypes=[float])(s.box); h = y - q; joint = np.mod(z + 20.25, 2.75) < .5
    lv = .58 + .22 * N[..., 1] + .03 * h + .2 * (blocks(P, (1, 1, 1), 3) - .5) + .1 * (blocks(P, (.5, .5, .5), 4) - .5) - .4 * dk - .28 * (h < .5) + .12 * ((h > .5) & (h < 1.05)) - .22 * (np.mod(np.abs(x) + .25, 2) < .5) * (N[..., 1] > .5)
    s.put(s.all, s.tone(SC, lv)); F['wolf/wolf_armor'] = s.image()
    g = s.tone(ramp('6e6e6e 8c8c8c a8a8a8 c4c4c4 dcdcdc f2f2f2'), lv + .1); o = Skin('wolf_armor'); m = s.all & ((h > 1.05) | (N[..., 1] > .5)) & ~s.on('crest1', 'crest2', 'browplate'); o.put(m, g); F['wolf/wolf_armor_overlay'] = o.image()
    v = np.abs(noise(P, (1.7, 1.7, 1.7), 51) - .5) + .05 * (blocks(P, (.5, .5, .5), 52) - .5)
    for n, w, gate in (('low', .028, .62), ('medium', .045, .45), ('high', .052, .25)):
        o = Skin('wolf_armor'); m = s.all & (v < w) & (noise(P, (3, 3, 3), 53) > gate); o.put(m, hexa('241013'), 215); F['wolf/wolf_armor_crackiness_' + n] = o.image()
    return F


if __name__ == '__main__':
    from view import sheet
    F = files(); w = (255,) * 3; L = lambda n, *x: [('wolf', F['wolf/' + n], w, ())] + [(k, F['wolf/' + t], c, ()) for k, t, c in x]; z = dict(px=25, mid=(0, 7.5, -1)); f = dict(px=48, mid=(0, 10, -8)); col = ('wolf_collar', 'wolf_collar', (200, 40, 36)); ar = ('wolf_armor', 'wolf_armor', w); print(G.width, G.height, len(G.cubes), C.height, A.height)
    sheet([[(L('wolf'), 35, 18, z), (L('wolf'), 90, 0, z), (L('wolf_tame', col), 145, 20, z), (L('wolf_tame', col, ar), 35, 18, z)], [(L('wolf'), 12, 5, f), (L('wolf_tame', col), 12, 5, f), (L('wolf_angry'), 12, 5, f), (L('wolf_tame', col, ar, ('wolf_armor', 'wolf_armor_overlay', (60, 120, 200)), ('wolf_armor', 'wolf_armor_crackiness_high', w)), 60, 18, z)], [(L('wolf_' + k), 35, 18, z) for k in ('ashen', 'black', 'chestnut', 'rusty')], [(L('wolf_' + k), 35, 18, z) for k in ('snowy', 'spotted', 'striped', 'woods')]], '/tmp/wolf.png', size=440)
