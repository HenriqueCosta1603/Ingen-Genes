"""InGen Genes 2.0.19 (test, the mod is not touched) - T. rex spec measured on the NEW reference, the catalog
"Catalogo de Dinossauros em Estilo Voxel" (references/tyrannosaurus/catalog19).  The old sheet / old model are not used.

Blueprint (skill mc-visual-direction-3d):
  archetype stylized_mesh (continuous low-poly surface + pixel-art skin, Cobblemon-like), target: own GeckoLib mesh
  loader in the mod; ~3.9 blocks tall, ~7.2 blocks long, ~1.3 blocks wide at the chest.
  Read from the catalog: heavy upright body (back line rises from the tail to the shoulders), deep chest that hangs
  below the hips, short thick neck rising steeply, big boxy head held high with a blunt square snout and the mouth
  half open (red inside, white teeth), postorbital boss + brow over the eye, huge thighs, thick shins, long feet
  with pale claws, small arms hanging under the chest, tail thick at the root and drooping.
  Side profile = the hero view mask, Z = (x - 150) * 0.41 (x 0.41 * 1.15 behind the hip: the 3/4 view foreshortens
  the tail), Y = (218 - y) * 0.335; widths from the catalog's front view (chest +-10.6, hips with thighs +-14,
  head +-7.5, feet at +-6.5).  Profiles are smooth (monotone cubic) through the measured points.
Coordinates: design px, (x lateral + = animal's left, Y up, Z forward), ground Y = 0; 1 px = 1/16 block."""
import numpy as np


def smooth(points):
    """monotone cubic (PCHIP) through [(z, value)], flat outside"""
    z = np.array([p[0] for p in points], float)
    y = np.array([p[1] for p in points], float)
    h = np.diff(z)
    d = np.diff(y) / h
    m = np.zeros_like(y)
    for i in range(1, len(y) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0], m[-1] = d[0], d[-1]

    def f(q):
        q = np.asarray(q, float)
        qc = np.clip(q, z[0], z[-1])
        k = np.clip(np.searchsorted(z, qc) - 1, 0, len(z) - 2)
        t = (qc - z[k]) / h[k]
        h00, h10 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t
        h01, h11 = -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
        return h00 * y[k] + h10 * h[k] * m[k] + h01 * y[k + 1] + h11 * h[k] * m[k + 1]
    return f


Z_TIP, Z_HEAD, Z_SNOUT = -64.5, 24.0, 50.5
TOP = smooth([(-64.5, 28.4), (-62, 30.9), (-58, 33.5), (-54, 35.8), (-50, 37.8), (-46, 39.6), (-42, 41.3),
              (-38, 42.9), (-34, 44.3), (-30, 45.6), (-26, 46.8), (-22, 47.9), (-18, 49.0), (-14, 49.8),
              (-10, 50.4), (-6, 51.0), (-2, 51.4), (2, 51.7), (6, 52.0), (10, 52.3), (14, 52.6), (17, 53.4),
              (19.5, 55.0), (22, 57.2), (24, 58.8), (26, 60.4), (28, 61.5), (31, 62.0), (34, 62.0), (37, 61.6),
              (40, 61.2), (42, 60.4), (44, 58.8), (46, 57.6), (48, 56.6), (49.5, 55.5), (50.5, 54.0)])
BOT = smooth([(-64.5, 26.4), (-60, 28.0), (-55, 29.6), (-50, 31.0), (-45, 32.0), (-40, 32.4), (-35, 32.2),
              (-30, 31.4), (-26, 30.0), (-22, 29.2), (-17, 28.8), (-12, 29.0), (-8, 28.9), (-4, 27.9), (0, 27.0),
              (3, 26.5), (6, 27.2), (9, 29.0), (12, 30.9), (15, 32.8), (18, 35.0), (20.5, 37.4), (23, 39.2),
              (25.5, 40.6), (28, 42.2), (30, 43.3), (34, 43.7), (38, 43.6), (42, 43.1), (46, 42.6), (49, 42.9),
              (50.5, 44.2)])
WID = smooth([(-64.5, 0.7), (-60, 1.6), (-55, 2.6), (-50, 3.6), (-45, 4.6), (-40, 5.6), (-35, 6.6), (-30, 7.6),
              (-24, 8.6), (-17, 9.5), (-10, 10.1), (-4, 10.5), (2, 10.6), (7, 10.2), (11, 9.3), (14, 8.4),
              (17, 7.7), (20, 7.3), (23, 7.2), (25, 7.4), (28, 7.6), (32, 7.4), (36, 6.9), (40, 6.2), (44, 5.5),
              (48, 4.9), (50.5, 4.5)])
JAW_IN = 0.8                                            # the lower jaw is this much narrower on each side
MOUTH_Z0, MOUTH_Y0 = 30.5, 50.1                        # mouth corner (behind it head and jaw meet at MOUTH_Y0)
PAL = smooth([(30.5, 50.2), (36, 50.0), (42, 49.8), (46, 49.7), (50.5, 49.7)])
JAW = smooth([(30.5, 50.0), (36, 48.9), (42, 47.8), (46, 47.2), (50.5, 46.8)])
EYE = (33.8, 57.2)                                      # (Z, Y) of the eye centre
NOSTRIL = (45.4, 54.2)
HEAD_ZONE = (Z_HEAD, Z_SNOUT, 3.2, 3.4, 0.14)          # z0, z1, n_up, n_dn, taper of the boxy skull section
ZONES = [(Z_TIP - 0.5, -24.0, 2.3, 2.3, 0.0), (-24.0, 12.0, 2.3, 2.6, 0.10), (12.0, Z_HEAD, 2.4, 2.6, 0.06)]


def MOUTH(z):
    z = np.asarray(z, float)
    return np.where(z < MOUTH_Z0, MOUTH_Y0, (PAL(z) + JAW(z)) / 2.0)


Z_SPLIT = [(-1e9, -54, "tail_4"), (-54, -45, "tail_3"), (-45, -35, "tail_2"), (-35, -24, "tail_1"),
           (-24, 12, "body"), (12, 18, "neck_1"), (18, Z_HEAD, "neck_2")]


def _cy(z):
    return float(TOP(z) + BOT(z)) / 2


BONES = [("body", None, (0, -16, 42)), ("tail_1", "body", (0, -24, _cy(-24))),
         ("tail_2", "tail_1", (0, -35, _cy(-35))), ("tail_3", "tail_2", (0, -45, _cy(-45))),
         ("tail_4", "tail_3", (0, -54, _cy(-54))),
         ("neck_1", "body", (0, 12, _cy(12))), ("neck_2", "neck_1", (0, 18, _cy(18))),
         ("head", "neck_2", (0, Z_HEAD, _cy(Z_HEAD))), ("jaw", "head", (0, 27.5, 49.4)),
         ("l_thigh", None, (10.0, -16.0, 41.0)), ("l_shin", "l_thigh", (9.4, -11.5, 21.5)),
         ("l_foot", "l_shin", (7.2, -17.2, 8.0)), ("l_toe", "l_foot", (7.2, -15.6, 2.0)),
         ("l_claw", "l_toe", (7.2, -6.4, 1.2)),
         ("l_arm", "body", (9.6, 5.0, 34.0)), ("l_forearm", "l_arm", (10.6, 3.8, 26.4)),
         ("l_hand", "l_forearm", (10.3, 6.8, 22.6))]


def all_bones():
    """BONES plus the right side (x negated, parents renamed)"""
    out = list(BONES)
    for name, parent, (x, Z, Y) in BONES:
        if name.startswith("l_"):
            rp = "r_" + parent[2:] if parent and parent.startswith("l_") else parent
            out.append(("r_" + name[2:], rp, (-x, Z, Y)))
    return out


def trunk_bone(z, y):
    for z0, z1, b in Z_SPLIT:
        if z0 <= z < z1:
            return b
    return "head" if y >= MOUTH(z) else "jaw"
