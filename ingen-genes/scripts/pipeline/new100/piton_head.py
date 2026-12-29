"""InGen Genes, head of the giant pythons, sculpted at twice the size. 1 half pixel = 1.6 cm (drawn about 1.5 times too large, or it would be four pixels long).
Fact (Wikipedia, Reticulated python, Central African rock python; Animal Diversity Web): long head with a square snout, little set off from the neck, a row of heat pits along the lips, slit pupils, no fangs;
reticulated: plain golden head, a thin black line along the middle and one from the eye to the corner of the mouth, orange eye; rock python: a dark arrowhead on the crown edged with cream, a dark wedge under the eye."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-2, 3.2, -1.0, 4.0), (3, 4.2, -1.0, 5.3), (7, 4.3, -1.0, 5.0), (12, 3.5, -.9, 3.9), (16.4, 2.6, -.8, 3.1)]
LO = [(-.5, -.8, -3.4, 4.2), (6, -.8, -3.8, 4.7), (12, -.8, -2.9, 3.4), (15.8, -.8, -2.3, 2.7)]


def add(m, parent, at):
    m.add("head", parent, at, (0, 0, 0), fine([*tube("hs", UP, "hskin", wt=.62, hs=.7), box("nose", (5, 3, 1), (0, .9, 16.7), (0, 0, 0), "hskin"), *pair("eye", (1, 2, 2), (4.35, 2.1, 9.6), (0, -14, 0), "heye")], K))
    m.add("jaw", "head", (0, -.4, -.2), (0, 0, 0), fine([*tube("hj", LO, "hjaw", (-.4, -.8), wt=.9, hs=.8, diag=0)], K))
    m.add("tongue", "head", (0, -.5, 3.2), (0, 0, 0), fine([box("tng", (1, 1, 7), (0, 0, 0), (0, 0, 0), "tongue", -.25), *pair("tip", (1, 1, 3), (.6, 0, 4.4), (0, -24, 0), "tongue", -.28)], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role
    if r == "tongue": return (30, 22, 30) if c.key[:3] == "tip" else (66, 38, 62)
    (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); x, y, z = abs(q[0]) * K, -q[1] * K, -q[2] * K; t = lambda v, f=.6: co.tone(v, c, face, i, j, x, y, z, f); net = co.v == "forest"; black = (26, 22, 18)
    if r == "heye": return co.eye if (i + j) % 2 == 0 else (16, 12, 10) if j else mul(co.eye, .85)
    if bone == "jaw": return (222, 176, 168) if face == "top" else (232, 214, 168) if face == "bottom" or y < -2.4 else mix(t(5.4), (222, 190, 124), .5) if net else (214, 196, 154)
    if face == "bottom" and z > 0: return (224, 180, 172)
    side = nr[1] < .55 and face != "top"
    if side and y < .5: return black if 11 < z < 16 and int(z) % 2 == 0 and y > -.6 else (mix(t(5.4), (226, 204, 150), .5) if net else (222, 206, 166))                      # pits in the scales of the lip
    if z > 15.6 and y > 1.4 and x > 1.4: return black                                                                                                                  # nostrils
    if net:
        if x < .75 and nr[1] > .3: return black
        if side and z < 9.4 and abs(y - (2.0 - (9.4 - z) * .16)) < .8: return black
        return mix(t(4.8, .7), (206, 164, 72), .55)
    if side:
        if 6.6 < z < 11.4 and y < 2.2 - abs(z - 9.2) * .4: return (52, 34, 24)                                                                                           # the wedge under the eye
        if z < 9 and abs(y - 2.4) < .9: return (70, 46, 32)
        return (214, 190, 140)
    edge = interp([(-3, 3.6), (4, 3.9), (11, 2.2), (15, .6)], z)                                                                                                         # the arrowhead
    return (226, 204, 150) if edge < x < edge + 1.2 else (72, 48, 34) if x <= edge and not (x < .7 and 1 < z < 4) else t(4)
