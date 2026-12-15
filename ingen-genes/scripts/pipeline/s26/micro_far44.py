#!/usr/bin/env python3
"""InGen Genes 2.0.44 - Microraptor in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Real animal: pigeon/crow-sized four-winged dromaeosaur; long flight feathers on the arms AND on the lower legs; black
plumage with a blue iridescent gloss; narrow tail fan ending in two long feathers, thought to be ornamental (Li et al.
2012, Science). How it held the legs in flight is debated; here they hang down and slightly out (wind-tunnel study).

Every wing feather group has its own bone: folded back along the flank at rest, opened by the new "fly" animation.
Dimorphism is a GUESS: males get longer tail streamers ("pm_*") and a stronger gloss. Races by region are invented.

  py -3 scripts/pipeline/s26/micro_far44.py [--one] [--norender] [--fixpose]
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from model_dsl import Model, C          # noqa: E402
import paint as P                        # noqa: E402
import raptor_far29 as RF                # noqa: E402
from raptor_far29 import RC, RaptorPainter   # noqa: E402
from trex_far26 import h, lit, mix       # noqa: E402
import blender_audit as BA               # noqa: E402
import far_kit as K                      # noqa: E402

SID = "microraptor"
A1, A2, A3 = 62, -128, 42                # folded arm: shoulder, elbow, wrist
Q1, Q2 = 80, 38                          # folded feathers: secondaries, primaries (world direction = straight back)


def build(hip_y=16.0):
    m = Model(SID, 0.45, shadow=0.3)
    m.add("body", None, (0, hip_y, 0), (-10, 0, 0), [
        *RC("hips", (6, 7, 6), (-3, -4, -4), "torso"),
        *RC("belly", (6, 8, 6), (-3, -5, 1.5), "torso"),
        *RC("chest", (7, 8, 5), (-3.5, -5.5, 6.5), "torso", 2),
    ])
    m.add("neck_1", "body", (0, 0.5, 10.5), (-42, 0, 0), [*RC("neck1", (5, 6, 6), (-2.5, -3.5, -1.5), "neck")])
    m.add("neck_2", "neck_1", (0, 0, 4), (-8, 0, 0), [C("neck2", (4, 5, 5), (-2, -3, -1), "neck")])
    m.add("head", "neck_2", (0, 0, 3.5), (60, 0, 0), [
        C("skull", (5, 6, 6), (-2.5, -2.5, -2), "skull"),
        C("masseter", (5, 1, 4), (-2.5, -3.5, -2), "jaw"),       # closed cheek, the mouth ends here
        C("crown", (3, 1, 5), (-1.5, 2.7, -2.5), "gloss"),
        C("snout", (3, 3, 4), (-1.5, -2.5, 4), "snout"),
        C("snout_tip", (2, 2, 2), (-1, -2.5, 8), "snout"),
        C("teeth_up", (3, 1, 4), (-1.5, -3, 4.5), "teeth"),
    ])
    m.add("jaw", "head", (0, -2.5, 2), (0, 0, 0), [C("jaw_main", (3, 1, 7), (-1.5, -1.2, 0), "jaw")])
    m.add("tail_1", "body", (0, 0.5, -3.5), (8, 0, 0), [*RC("tail1", (4, 4, 10), (-2, -2.5, -10), "tail")])
    m.add("tail_2", "tail_1", (0, 0, -9), (3, 0, 0), [C("tail2", (3, 3, 11), (-1.5, -2, -11), "tail")])
    m.add("tail_3", "tail_2", (0, 0, -10), (1, 0, 0), [
        C("tail3", (2, 2, 11), (-1, -1.5, -11), "tail"), C("vane3", (6, 1, 9), (-3, -1, -12), "fan")])
    m.add("tail_4", "tail_3", (0, 0, -10), (-2, 0, 0), [
        C("vane4", (8, 1, 11), (-4, -1, -11), "fan"),
        *[C("streamer", (2, 1, 5), (x, -1, -16), "fan") for x in (-1.9, -0.1)],
        *[C("pm_streamer", (2, 1, 9), (x, -1, -25), "fan") for x in (-1.9, -0.1)]])
    for s, sx in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (sx * 3.8, 0.5, 9.5), (A1, 0, 0), [C("arm_up", (2, 7, 3), (-1, -6, -1.5), "arm")])
        m.add(f"{s}_tertials", f"{s}_arm", (sx * 0.2, 0, -0.5), (-A1 + 8, 0, 0), [
            C("q_tert", (1, 6, 8), (-0.5, -5.5, -8), "quill")])
        m.add(f"{s}_forearm", f"{s}_arm", (0, -5.5, 0), (A2, 0, 0), [C("arm_low", (2, 7, 2), (-1, -7, -1), "arm")])
        m.add(f"{s}_secondaries", f"{s}_forearm", (sx * 0.5, 0, 0), (Q1, 0, 0), [
            C("q_sec", (1, 9, 15), (-0.5, -8, -15), "quill")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -6.5, 0), (A3, 0, 0), [
            C("palm", (2, 4, 2), (-1, -4, -1), "arm"),
            *[C("finger", (1, 2, 1), (x, -5.5, 0), "claw") for x in (-1, 0)]])
        m.add(f"{s}_primaries", f"{s}_hand", (sx * 1.1, -0.5, 0), (Q2, 0, 0), [
            C("q_prim", (1, 7, 19), (-0.5, -4.5, -19), "quill")])
        m.add(f"{s}_thigh", None, (sx * 3, hip_y, 0), (-24, 0, 0), [*RC("thigh", (4, 8, 6), (-2, -6.5, -3), "thigh")])
        m.add(f"{s}_shin", f"{s}_thigh", (0, -6, -0.3), (52, 0, 0), [C("shin", (2, 8, 3), (-1, -7.5, -1.5), "thigh")])
        m.add(f"{s}_shinwing", f"{s}_shin", (sx * 0.5, -1, -1), (-10, 0, 0), [
            C("q_shin", (1, 6, 7), (-0.5, -5.5, -7), "quill")])
        m.add(f"{s}_foot", f"{s}_shin", (0, -7, 0), (-40, 0, 0), [C("meta", (2, 7, 2), (-1, -6.5, -1), "foot")])
        m.add(f"{s}_hindwing", f"{s}_foot", (sx * 0.6, 0, -0.5), (14, 0, 0), [
            C("q_hind", (1, 5, 12), (-0.5, -4.5, -12), "quill")])
        inner = -sx * 1.5 - 0.5
        m.add(f"{s}_toe", f"{s}_foot", (0, -6, 0), (12, 0, 0), [
            C("toe_pad", (3, 1, 4), (-1.5, -1, -1), "foot"),
            *[C("claw", (1, 1, 1), (x, -1, 3), "claw") for x in (-1.5, 0.5)],
            C("sickle", (1, 2, 1), (inner, 0, 1), "claw")])
    return m


# ------------------------------------------------------------------ animations: the old ones are deltas on the same bone
# names and stay; "fly" is new and "display" now opens the wings.
def sn(t, amp, ph=0.0):
    return amp * math.sin(2 * math.pi * (t + ph))


def wings(length, spread, flap, n=12, extra=None, up=0):
    b = {}
    for s, sx in (("l", 1), ("r", -1)):
        b[f"{s}_arm"] = lambda t, sx=sx: (-A1 * spread - 2, 0, sx * (90 * spread + up + sn(t, flap)))
        b[f"{s}_tertials"] = lambda t: (A1 * spread - 6, 0, 0)
        b[f"{s}_forearm"] = lambda t, sx=sx: ((-A2 - 14) * spread, 0, sx * sn(t, flap * 0.3, -0.08))
        b[f"{s}_secondaries"] = lambda t: ((-Q1 - 8) * spread, 0, 0)
        b[f"{s}_hand"] = lambda t, sx=sx: ((-A3 + 18) * spread, 0, sx * sn(t, flap * 0.4, -0.16))
        b[f"{s}_primaries"] = lambda t: ((-Q2 - 44) * spread, 0, 0)
    b.update(extra or {})
    return {"loop": True, "animation_length": length, "bones": {
        k: {"rotation": {f"{round(length * i / n, 4):g}": [round(float(v), 3) for v in f(i / n)] for i in range(n + 1)}}
        for k, f in b.items()}}


def write_animations():
    path = K.ASSETS / "animations" / "entity" / f"{SID}.animation.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    legs = {}
    for s, sx in (("l", 1), ("r", -1)):
        legs[f"{s}_thigh"] = lambda t, sx=sx: (34, 0, sx * (28 + sn(t, 2, 0.2)))
        legs[f"{s}_shin"] = lambda t: (-6, 0, 0)
        legs[f"{s}_foot"] = lambda t: (26, 0, 0)
        legs[f"{s}_toe"] = lambda t: (30, 0, 0)
    d["animations"][f"animation.{SID}.fly"] = wings(1.2, 1.0, 7, extra={
        **legs, "body": lambda t: (10 + sn(t, 1.5), 0, 0), "neck_1": lambda t: (14, 0, 0), "head": lambda t: (-12, 0, 0),
        "tail_1": lambda t: (-4 + sn(t, 2, -0.2), 0, 0), "tail_2": lambda t: (sn(t, 2, -0.3), 0, 0)})
    d["animations"][f"animation.{SID}.display"] = wings(1.6, 1.0, 10, up=28, extra={
        "body": lambda t: (-14, 0, 0), "neck_1": lambda t: (-4, 0, 0), "head": lambda t: (12, 0, sn(t, 6)),
        "tail_1": lambda t: (12, 0, 0), "tail_2": lambda t: (9, sn(t, 8), 0), "tail_3": lambda t: (6, sn(t, 8, -0.1), 0)})
    path.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")


PALETTES = {
    "forest": dict(base=(38, 40, 52), dark=(22, 24, 34), stripe=(14, 14, 22), belly=(66, 68, 80),
                   accent=(48, 84, 140), low=0.30, pattern="saddle"),
    "desert": dict(base=(66, 48, 38), dark=(40, 28, 24), stripe=(24, 18, 16), belly=(128, 100, 74),
                   accent=(150, 92, 44), low=0.36, pattern="saddle"),
    "arctic": dict(base=(122, 128, 138), dark=(78, 84, 98), stripe=(46, 50, 64), belly=(220, 224, 228),
                   accent=(150, 170, 196), low=0.46, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(crest=(40, 96, 190), wing=(24, 26, 38), bar=(44, 108, 206), eye=(236, 170, 44), stripe_k=0.5),
    ("forest", False): dict(grey=(62, 56, 54), crest=(52, 64, 92), wing=(40, 38, 44), bar=(58, 72, 104), eye=(170, 126, 60), stripe_k=0.3),
    ("desert", True): dict(crest=(40, 128, 104), wing=(42, 30, 26), bar=(46, 146, 116), eye=(240, 186, 54), stripe_k=0.5),
    ("desert", False): dict(grey=(104, 82, 64), crest=(96, 86, 62), wing=(76, 58, 46), bar=(104, 98, 72), eye=(176, 134, 64), stripe_k=0.3),
    ("arctic", True): dict(crest=(76, 88, 176), wing=(62, 68, 86), bar=(96, 112, 206), eye=(236, 186, 76), stripe_k=0.5),
    ("arctic", False): dict(grey=(140, 140, 142), crest=(120, 126, 144), wing=(110, 114, 124), bar=(138, 146, 164), eye=(172, 148, 92), stripe_k=0.3),
}


class MicroPainter(RaptorPainter):
    def __init__(self, m, variant, male):
        RF.PALETTES, RF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)
        self.mask = mix(self.dark, (12, 12, 16), 0.6)

    def gloss(self, col, k, *seed):
        """Iridescent sheen: patches of the gloss colour over the dark feathers."""
        return mix(col, self.bar, min(0.9, k * (0.25 + 0.9 * h(*seed))))

    def texel(self, part, c, face, i, j, rw, rh):
        if c.key.startswith("pf_" if self.male else "pm_"):
            return None
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        pz, py, px = int(nz * c.d), int(ny * c.h), int(nx * c.w)
        side = face in ("east", "west")
        if c.role == "quill":                                    # feathers along z, one per pixel row, stepped tips
            cut = {0: 5, 1: 3, 2: 1}.get(py, 0) + (1 if py % 2 else 0)      # lower feathers are shorter
            cut = min(cut, c.d // 3)
            if face == "back" or pz < cut and face != "front":
                return None
            col = self.gloss(self.wing, 0.62 if c.d * 0.35 < pz < c.d * 0.75 else 0.2, py, pz // 3, c.d)
            f = (0.80 if py % 2 else 1.04) * (0.95 + 0.1 * h(i, j, c.d))
            if pz <= cut + 1:
                f *= 0.8                                         # dark tips
            return lit(col, f)
        if c.role == "fan":                                      # tail feathers seen from above
            mid = abs(nx * c.w - c.w / 2)
            if c.key == "vane4" and mid > 2 and pz < (mid - 1) * 1.5:
                return None                                      # the fan narrows to the two central feathers
            if c.key == "vane3" and mid > 1 and pz > c.d - 1 - mid * 1.5:
                return None
            k = 0.6 if "streamer" in c.key else 0.4
            col = self.gloss(self.wing, k, px, pz // 3, c.d)
            return lit(col, 0.82 if px % 2 else 1.04)
        if c.role == "gloss":
            return lit(mix(self.dark, self.crest, 0.6 if self.male else 0.3), 0.92 + 0.15 * h(i, j))
        if c.key == "teeth_up" and face not in ("top", "bottom"):
            return (236, 228, 206) if i % 2 == 0 else lit(self.mask, 1.2)
        if c.key == "snout_tip" and side and (pz, py) == (1, 1):
            return (12, 10, 12)                                  # nostril
        if c.role == "snout" and side:
            return lit(self.snout_skin, 0.92 + 0.14 * h(i, j, c.d))
        if c.key == "jaw_main" and side:
            return lit(mix(self.snout_skin, self.belly, 0.4), 0.95 + 0.1 * h(i, j))
        col = super().texel(part, c, face, i, j, rw, rh)
        if col is not None and c.role in ("torso", "neck", "tail", "arm", "thigh") and face != "bottom" and ny > 0.45:
            col = self.gloss(col, 0.26 if self.male else 0.14, px // 2, py // 2, pz // 2)
        return col


def flight(m, names):
    d = json.loads((K.ASSETS / "animations" / "entity" / f"{SID}.animation.json").read_text(encoding="utf-8"))
    rot, pos = BA.pose_from_anim(d["animations"][f"animation.{SID}.fly"], 0.1)
    pos["root"] = [0, 14, 0]
    work = K.ROOT / "docs" / "audit" / "s44"
    for v, s in names:
        BA.export_obj(m, f"{s}_{v}.png", work / f"fly_{s}_{v}.obj", rot, pos, m.scale, 1.0)
        K.blender(work / f"fly_{s}_{v}.obj", work / f"fly_{s}_{v}.png", "at", "0.1", "0.45", "0.8", "0.75")


if __name__ == "__main__":
    write_animations()
    mdl = K.run(SID, build, MicroPainter, PALETTES, "s44", 16.0, sys.argv, fit=True, head_zoom=1.7)
    if "--norender" not in sys.argv:
        flight(mdl, [("forest", "male")] if "--one" in sys.argv else [(v, s) for v in PALETTES for s in ("male", "female")])
