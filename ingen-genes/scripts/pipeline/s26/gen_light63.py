#!/usr/bin/env python3
"""InGen Genes 2.0.63 - own animations for the last four dinosaurs, on the two-legged method of gen_theropods61.py.

  py -3 scripts/pipeline/s26/gen_light63.py [species ...]      then dead_pose58.py and gait_table57.py

  gallimimus          long easy strides of a runner; kicks forward like an ostrich
  oviraptor           quick; snaps with the beak, wings held out; calls with a bow, wings and tail fan spread (Persons 2014)
  microraptor         tiny, hops; pecks; keeps its gliding animation
  pachycephalosaurus  lowers the head and rams with the dome (Peterson 2013: healed wounds on the domes)
"""
import json
import sys

import gen_theropods61 as T
from gen_theropods61 import BA, S, K, MM, add, body, jaw, keyed, root

T.C.update({
    "gallimimus": dict(walk=(1.0, .80, .62, .16, .03, .022, 0, 2.5, 34), run=(.50, 1.10, .28, .34, .08, .045, 6, 1.5, 50),
                       stalk=(1.4, .80, .70, .18, .12, .006, 4, 2, 24), t=1.05, tail=(1, .6, .4, .3), wave=4, strike="kick"),
    "oviraptor": dict(walk=(.60, .82, .62, .20, .05, .030, 0, 3, 34), run=(.28, 1.12, .27, .38, .12, .050, 5, 1.5, 48),
                      stalk=(.9, .85, .70, .22, .22, .008, 5, 1.5, 24), t=.85, tail=(1, .8, .6), wave=5, strike="snap"),
    "microraptor": dict(walk=(.42, .80, .60, .20, .05, .035, 0, 3, 30), run=(.22, 1.05, .28, .34, .10, .055, 4, 1.5, 40),
                        stalk=(.65, .80, .68, .20, .20, .008, 5, 1.5, 22), t=.65, tail=(1, .6, .4, .3), wave=4, strike="peck"),
    "pachycephalosaurus": dict(walk=(1.0, .80, .64, .16, .04, .022, 0, 3, 32), run=(.46, 1.05, .36, .30, .08, .040, 5, 2, 44),
                               stalk=(1.4, .80, .72, .16, .14, .006, 5, 2, 24), t=1.15, tail=(1, .7, .5, .4), wave=4, strike="ram"),
})


class Light(T.Maker):
    def __init__(self, sp):
        super().__init__(sp)
        ns = [n for n in self.m.order if n.startswith("neck")]
        w = (.6, .4) if len(ns) == 2 else (.3, .3, .2, .2)
        T.neck = self.neck = lambda a=0, h=0, y=0, hy=0, roll=0: {**{n: [a * k, y / len(ns), 0] for n, k in zip(ns, w)}, "head": [h, hy, roll]}

    def put(self, name, length, pose, n=16, loop=True):
        have = set(self.m.order) | {"root"}
        super().put(name, length, lambda t: {b: v for b, v in pose(t).items() if b in have}, n, loop)
        for b in [b for b in self.A[name]["bones"] if b not in have]:
            del self.A[name]["bones"][b]

    def kick(self, z, up, meta, toe, y=0.0):
        """left foot in the air at (z, up) in parts of the hip height, the right one carries"""
        r, H = y * self.H, self.H
        return add(root(r), self.L.solve(self.L.z0 + z * H, self.L.y0 + up * H, meta, toe, r), self.R.solve(self.R.z0, self.R.y0, -10, 0, r))

    def low(self, a, k, names):
        rot, pos = BA.pose_from_anim(a, float(k))
        return min(-p[1] for n in names if n in self.m.parts for c in self.m.parts[n].cubes for p in BA.corners(self.m, n, c, rot, pos).values())

    def feathers(self):
        """The leg feathers of the Microraptor stay level while the foot swings; wings are lifted off the ground when lying."""
        for name, a in self.A.items():
            B = a["bones"]
            if "l_hindwing" in self.m.parts:
                for d in "lr":
                    rot = {}
                    for k in B[d + "_foot"]["rotation"]:
                        turn = sum(B[f"{d}_{n}"]["rotation"][k][0] for n in ("thigh", "shin", "foot"))
                        rot[k] = [round(-.85 * turn, 2), 0, 0]
                    B[d + "_hindwing"] = {"rotation": rot}
                    B[d + "_shinwing"] = {"rotation": {k: [round(-.7 * (B[d + "_thigh"]["rotation"][k][0] + v[0]), 2), 0, 0] for k, v in B[d + "_shin"]["rotation"].items()}}
            if name in ("rest", "sleep"):
                keys = list(B["root"]["position"])
                for d, g in (("l", -1), ("r", 1)):
                    arm = [n for n in self.m.order if n.startswith(d + "_") and any(w in n for w in ("arm", "hand", "aries", "tials"))]
                    for _ in range(40):
                        if min(self.low(a, k, arm) for k in keys[::4]) >= 0:
                            break
                        for v in B[d + "_arm"]["rotation"].values():
                            v[2] = round(v[2] + 2 * g, 2)

    def attack(self):
        st, s, n, arms = self.c["strike"], self.stand, self.neck, self.arms
        if st not in ("kick", "ram"):
            return super().attack()
        if st == "kick":
            T_, hit, k = .85, .30, [(0, s(0)), (.18, add(self.kick(.10, .42, 30, 70), body(-6), n(-8, 8), arms(10, 14))), (.35, add(self.kick(.74, .42, -70, -55, -.02), body(-16), n(6, 10), arms(24, 22), self.tail(12))),
                                     (.50, add(self.kick(.46, .12, -50, -30, -.03), body(-8), n(4, 4), arms(12, 10), self.tail(6))), (.66, add(s(-.06, (.10, -.04)), body(3))), (1, s(0))]
        else:
            T_, hit, k = .90, .30, [(0, s(0)), (.18, add(s(-.05, (-.08, .06)), body(-6), n(-6, 22))), (.335, add(s(-.10, (.16, -.12)), body(16), n(44, -2), arms(-16), self.tail(-8))),
                                     (.45, add(s(-.10, (.16, -.12)), body(13), n(38, 2), arms(-12), self.tail(-6))), (.66, add(s(-.04, (.04, -.04)), body(-3), n(-8, 6, 0, 8, 8))), (1, s(0))]
        f = keyed(k)
        self.put("attack", T_, lambda t: add(f(t), self.tail(0, 4, t)), 26, False)
        self.hit = hit

    def calm(self):
        super().calm()
        self.feathers()
        s, n, arms, t0, w = self.stand, self.neck, self.arms, self.c["t"], self.c["wave"]
        if self.sp != "microraptor":            # plants, seeds, eggs: crops or pecks, lifts the head and chews
            base = s(-.16, (.16, -.10))
            down, shut = self.reach(base, 46, jaws=14), self.reach(base, 46)
            up = add(body(4), n(6, -6))
            c = keyed([(0, down), (.06, shut), (.12, add(shut, n(-4, -4, 0, 5))), (.18, down), (.24, shut), (.30, add(shut, n(-5, -4, 0, -6))), (.42, up), (.86, up), (1, down)])
            self.put("eat", 2.8 * t0, lambda t: add(base, c(t), jaw(6 * max(0, S(12 * t)) if .42 < t < .86 else 0), self.tail(-.45 * c(t)["body"][0] + 2, w * .6, 2 * t), arms(-4)), 48)
        if self.sp == "oviraptor":              # courtship call: bows, spreads wings and tail, shakes them
            c = keyed([(0, s(0)), (.2, add(s(-.10), body(14), n(6, 4), arms(26, 58, 50, 20), self.tail(26))), (.8, add(s(-.10), body(14), n(-6, -2), jaw(16), arms(26, 64, 56, 24), self.tail(28))), (1, s(0))])
            self.put("call", 2.0, lambda t: add(c(t), self.tail(0, 9 if .2 < t < .8 else 0, 5 * t), n(5 * S(4 * t) if .2 < t < .8 else 0)), 40, False)
        if self.sp == "pachycephalosaurus":     # threat: nods with the dome, paws; contest: the two domes meet
            self.put("display", 1.9, lambda t: add(s(-.06, (.05 * S(t), -.05 * S(t))), body(8 + 3 * S(2 * t)), jaw(5), n(14 + 10 * S(2 * t), 18 + 8 * S(2 * t), 0, 8 * S(t)), self.tail(6, 10, t), arms(10)), 24)
            k = keyed([(0, s(0)), (.22, add(s(-.04, (-.10, .08)), body(-8), n(-10, 26))), (.36, add(s(-.12, (.20, -.14)), body(18), n(46, -4), arms(-18), self.tail(-10))),
                       (.44, add(s(-.10, (.16, -.12)), body(12), n(36, 2, 0, 0, 4), arms(-10))), (.62, add(s(-.08, (.12, -.10)), body(10), n(34, 4, 0, 0, -8), arms(-10))), (1, s(0))])
            self.put("headbutt", 1.0, k, 26, False)


if __name__ == "__main__":
    for sp in sys.argv[1:] or ("gallimimus", "oviraptor", "microraptor", "pachycephalosaurus"):
        mk = Light(sp)
        lows = mk.make()
        path = K.ASSETS / "animations" / "entity" / f"{sp}.animation.json"
        old = json.loads(path.read_text(encoding="utf-8"))["animations"]
        new = {f"animation.{sp}.{n}": a for n, a in mk.A.items()}
        new.update({n: a for n, a in old.items() if n.endswith(".fly")})
        path.write_text(json.dumps({"format_version": "1.8.0", "animations": new}, indent=1) + "\n", encoding="utf-8")
        print(f"{sp:19} m/s", {k: round(v, 2) for k, v in mk.speed.items()}, "hit", round(mk.hit * 20, 1), "ticks | below floor (px)", {n: v for n, v in lows.items() if v < -.3})
