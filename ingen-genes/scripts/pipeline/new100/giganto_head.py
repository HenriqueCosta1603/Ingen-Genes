"""InGen Genes, head of the Gigantoraptor, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Measured on the lower jaw of the holotype LH V0011 (Ma et al. 2017, fig. 4), only to take measurements: 46 cm long, 14 cm deep behind the front, 18 cm wide, the front rounded like a U.
Fact: no teeth, the deepest beak of its family, horn that climbs far back along the side of the jaw, a joint that lets the jaw slide to and fro to shear.
Inferred from its relative Anzu (Lamanna et al. 2014): the short tall skull. Hypothesis: a low casque; the skull itself was never found."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # halves of a pixel: x, y up, z towards the tip of the beak; 0 = the jaw joint, the lower edge of the upper jaw is y 0
#      z, top, bottom, half width
UP = [(-3.0, 7.6, .2, 3.3), (.4, 10.4, .1, 4.3), (4.4, 11.6, 0, 4.5), (8.4, 10.9, 0, 4.1), (12.4, 9.7, 0, 3.5), (16.2, 7.8, -.1, 3.0), (19.2, 5.2, -.5, 2.4), (21.0, 2.2, -1.2, 1.7)]
LO = [(-1.8, .1, -2.6, 3.4), (3.4, 0, -4.4, 3.6), (8.2, 0, -5.9, 3.2), (13.0, -.1, -6.2, 2.8), (17.0, -.4, -4.7, 2.2), (19.4, -1.0, -2.7, 1.5)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, .1, .2)
EYE = (".iid.", "iggpi", "igppi", "ipppi", ".sss.")


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *pair("cheek", (2, 4, 7), (3.3, 1.8, 2.8), (3, 6, 0), "hcheek"), *pair("brow", (1, 1, 7), (4.0, 9.0, 5.4), (4, 7, -14), "hbrow"), *pair("eye", (2, 5, 5), (3.8, 6.3, 5.6), (0, 7, 0), "heye"),
        box("culmen", (2, 1, 8), (0, 9.5, 13.4), (22, 0, 0), "hhorn", .04), box("nail", (3, 3, 1), (0, .4, 21.1), (10, 0, 0), "hhorn", .02),
        # casque: a low rounded blade of horn, high on the male
        box("pf_cas", (2, 2, 9), (0, 11.9, 5.6), (4, 0, 0), "hcasque"), box("pm_cas0", (2, 5, 8), (0, 12.4, 4.6), (-3, 0, 0), "hcasque", .06), box("pm_cas1", (2, 4, 6), (0, 12.1, 9.4), (20, 0, 0), "hcasque", .02), box("pm_cas3", (2, 3, 6), (0, 10.6, 13.0), (34, 0, 0), "hcasque", -.03), box("pm_cas2", (2, 5, 4), (0, 11.0, -.2), (-34, 0, 0), "hcasque", -.02),
        box("down1", (6, 2, 7), (0, 9.2, -1.6), (-30, 0, 0), "hdown"), box("down2", (6, 3, 6), (0, 6.2, -4.2), (-52, 0, 0), "hdown", -.03),
        *pair("sidedown", (2, 6, 5), (2.9, 3.6, -2.2), (-10, -8, 0), "hside", -.04)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.52 * k, 3.15, 2.8), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 7 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("throat", (4, 3, 6), (0, -3.0 - j[1], .6 - j[0]), (12, 0, 0), "hbeard", -.05), box("tongue", (3, 1, 12), (0, -.05 - j[1], 9 - j[0]), (0, 0, 0), "tongue", -.05),
        *[c for i, (y, z, a, L) in enumerate(((-2.6, 7.6, 12, 17), (-3.8, 7.0, 22, 18), (-5.0, 6.0, 32, 16))) for c in pair(f"pm_whisk{i}", (1, 2, L), (4.6 + .22 * L * math.sin(math.radians(12 + 5 * i)) * 2, y - L / 2 * math.sin(math.radians(a)) - j[1], z - L / 2 * math.cos(math.radians(a)) - j[0]), (-a, -12 - 5 * i, 0), "whisker")]], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; V = co.v; m = co.male
    ring, face_, crown, horn, tip = co.FACE[(V, int(m))]; f = .95 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.03; blk = co.ramp[0]
    H = lambda: mul(mix(horn, tip, max(0, min(1, (z - 16.0) / 4))), 1.06 if j % 3 == 0 else .97)                                                     # noqa: E731
    if r == "tongue": return TONGUE
    if r == "whisker": return None if V != "desert" else mul((244, 240, 228), .9 if i % 2 else 1)                          # the white moustache of the great bustard
    if r == "heye":
        if not sf: return mul(ring, .95)
        return {"i": co.eye, "p": (15, 12, 11), "g": (15, 12, 11), "d": mul(co.eye, .9), "s": mul(co.eye, .74), ".": mul(ring, 1.04)}[EYE[j][a]] if (a, j) != (1, 1) else (250, 244, 228)
    if r == "hlid": return mul(mix(ring, face_, .3), 1.02)
    if r == "hbrow": return mul(ring, f * (1.10 if face == "top" else 1))
    if r == "hcasque":
        if V == "forest": return mul((206, 84, 40), f) if m and z > 11 and y > 11.4 else mul(horn, (1.05 if (i // 2) % 2 else .96) * f)
        return mul(mix(horn, crown, .35 if V == "desert" else .2), (1.05 if (i // 2) % 2 else .95) * f)
    bars = V == "arctic" and (abs(z + 1.0 - .28 * (y - 6)) < 1.0 or m and abs(z + 4.4 - .2 * (y - 6)) < .9) and y > 3.4            # two black bars on the back of the head (one on the female)
    if r == "hdown": return mul(blk, f) if bars else mul(crown, .88 if (i if face == "top" else j) % 2 else 1.05)
    if r == "hside": return mul(blk, f) if bars else mul(mix(crown, face_, .55), .92 if j % 2 else 1.04)
    if r == "hbeard": return mul(face_, .92 if i % 2 else 1.02)
    if r == "hhorn": return mul(H(), 1.06)
    if face == "bottom" and bone == "head" and z > 3: return MOUTH
    if bone == "jaw":
        if face == "top" and z > 2: return MOUTH
        return H() if z > 7.6 - .5 * y else mul(face_, f * (.88 if j == 0 and sf else .96))             # the horn climbs back along the jaw
    if sf and 14.0 < z < 16.4 and 4.6 < y < 5.8: return mul(horn, .38)                                  # nostril, high and far back
    if z > 10.2 + .42 * (y - 1): return H()
    if r == "hcheek": return mul(face_, f * 1.04)
    top = interp([(s[0], s[1]) for s in UP], z)
    if bars and r == "hskin": return mul(blk, f)
    if (z - 5.6) ** 2 + (y - 6.3) ** 2 < 13: return mul(ring, f)                                          # quiet bare ring round the eye
    if (z + .2) ** 2 + (y - 4.2) ** 2 < .9 and sf: return mul(face_, .5)                                 # ear
    if y > top - 1.8: return mul(crown, f)
    return mul(face_, f)
