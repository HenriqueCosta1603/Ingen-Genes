"""InGen Genes, heads of the living birds, each sculpted on its own (K texels per model pixel) and joined to the neck afterwards. A bird module makes one Head with its measures.
skull, bill, jaw = lists of (z, top, bottom, half width) in head units; eye = (size, centre, turn); extra(head) = more cubes; paint(co, head, c, face, i, j, x, y, z, w, nr, rw, rh) = colours."""
from kit67 import *
from skin import *
from niger_head import tube


class Head:
    def __init__(self, K, skull, bill, jaw, eye, paint, hinge=(0, -1.0, .4), extra=lambda: [], jawextra=lambda: [], bones=lambda m: None, lid=.5, bk=None):
        self.K, self.skull, self.bill, self.jaw, self.eye, self.paint, self.hinge, self.extra, self.jawextra, self.bones, self.lid, self.bk = K, skull, bill, jaw, eye, paint, hinge, extra, jawextra, bones, lid, bk or {}

    def add(self, m, parent, at, pitch):
        K = self.K; size, cen, turn = self.eye
        m.add("head", parent, at, (pitch, 0, 0), fine([*tube("hs", self.skull, "hskin", diag=3, wt=.62, wb=.66), *tube("hb", self.bill, "bill", **{**dict(wt=.6, wb=.9, hs=.8, diag=1, o=(.4, .2)), **self.bk}), *pair("eye", size, cen, turn, "heye"), *self.extra()], K))
        for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", ((cen[0] - self.lid) / K * k, cen[1] / K, cen[2] / K), (0, 0, 0), fine([box(f"{s}_lid", (size[0], size[1], size[2]), (0, 0, 0), (turn[0], turn[1] * k, turn[2] * k), "hlid", .05)], K))
        h = self.hinge; j = (h[2] * K, h[1] * K)
        m.add("jaw", "head", h, (0, 0, 0), fine([*tube("hj", self.jaw, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0, o=(.4, .2)), *self.jawextra()], K)); self.bones(m)

    def texel(self, co, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); p = self.hinge if bone == "jaw" else (0, 0, 0); K = self.K
        x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K
        if c.role in ("bill", "hskin", "hjaw") and (bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and z > self.bill[0][0] - 1.5): return (150, 62, 60)
        if c.role == "heye":
            if face not in ("east", "west"): return mul(co.eye, .3)
            s = c.h; mid = (s - 1) / 2; a = i if (w[0] > 0) == (face == "west") else i
            if s >= 3: return (250, 248, 240) if (i, j) == (1 if rw > 2 else 0, 0) and s > 3 else (12, 10, 10) if abs(i - (rw - 1) / 2) < s / 4 + .1 and abs(j - mid) < s / 4 + .1 else co.eye
            return (12, 10, 10) if (i, j) != (0, 0) else (210, 210, 205)
        return self.paint(co, self, c, face, i, j, x, y, z, w, nr, rw, rh)
