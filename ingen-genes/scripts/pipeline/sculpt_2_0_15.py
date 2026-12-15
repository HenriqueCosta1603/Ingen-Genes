"""InGen Genes 2.0.15 - stepped "voxel sculpt" of the main body boxes, after the reference sheet.

The reference animals are not smooth: they are cube stacks whose neck, tail and body narrow in STEPS. This
module replaces the single main box of the torso / neck / tail / limb / head bones by a few boxes:
  * along the bone the box is cut into slices whose cross-section steps down (tail and neck narrow toward
    the next segment, the belly is fuller in the middle, thighs narrow to the knee);
  * every slice is a core box plus a narrower band above and below (one-pixel bevel steps on the edges),
    so the section reads as a stepped oval in Minecraft cubes, never a sphere.
All boxes stay axis-aligned in the bone's own frame (GeckoLib cubes), on the same bone, with the same role,
so bone names, pivots and animations are untouched. Run AFTER the detail pass (feathers are placed on the
original box)."""
from model_dsl import Cube


def _split(L, n):
    base = [L // n] * n
    for k in range(L - sum(base)):
        base[k] += 1
    return [b for b in base if b > 0]


def _bands(key, role, mirror, cx, cy, cz, ax, length, a, b, z0, r):
    """Boxes of one slice. ax='z': cross (a=w along x, b=h along y), slice spans z0..z0+length.
    ax='y': cross (a=w along x, b=d along z), slice spans y0=z0..z0+length. Centre (cx, cy, cz)."""
    out = []
    a, b = max(1, a), max(1, b)
    if r <= 0 or a - 2 * r < 1 or b - 2 * r < 1:
        parts = [(a, b, 0.0, "c")]
    else:
        parts = [(a, b - 2 * r, 0.0, "c"), (a - 2 * r, r, (b - r) / 2.0, "t"), (a - 2 * r, r, -(b - r) / 2.0, "b")]
    for (pa, pb, off, tag) in parts:
        if ax == "z":
            x, y, z = cx - pa / 2.0, cy + off - pb / 2.0, z0
            w, h, d = pa, pb, length
        else:
            x, y, z = cx - pa / 2.0, z0, cz + off - pb / 2.0
            w, h, d = pa, length, pb
        out.append(Cube(f"{key}~{int(w)}{int(h)}{int(d)}{tag}", x, y, z, int(w), int(h), int(d), role, mirror))
    return out


def sculpt_box(part, profile, ax="z", n=None, bevel=0.2, min_bevel_side=5):
    """Replace part.cubes[0] by stepped slices. profile(t) -> (fa, fb) scale of the cross section at the
    slice centre t in [0, 1] (t=0 at the FRONT for ax='z' (z max), at the TOP for ax='y' (y max))."""
    c = part.cubes[0]
    if ax == "z":
        L, A, B = c.d, c.w, c.h
        cx, cy, cz = c.x + c.w / 2.0, c.y + c.h / 2.0, 0
        start = c.z + c.d
    else:
        L, A, B = c.h, c.w, c.d
        cx, cy, cz = c.x + c.w / 2.0, 0, c.z + c.d / 2.0
        start = c.y + c.h
    if n is None:
        n = max(1, min(4, L // 5))
    lens = _split(int(L), n)
    cubes = []
    pos = start
    acc = 0
    for k, ln in enumerate(lens):
        t = (acc + ln / 2.0) / L
        fa, fb = profile(t)
        a = int(round(A * fa))
        b = int(round(B * fb))
        # keep the pixel parity of the original so slices stay centred on whole pixels
        if (A - a) % 2:
            a += 1
        if (B - b) % 2:
            b += 1
        a, b = min(a, A), min(b, B)
        r = max(1, int(round(min(a, b) * bevel))) if min(a, b) >= min_bevel_side else 0
        pos -= ln
        cubes += _bands(c.key, c.role, c.mirror, cx, cy, cz, ax, ln, a, b, pos, r)
        acc += ln
    for q in cubes:     # where the slice sits inside the original box (the painter shades it as one body)
        q.nmap = ((q.x - c.x) / c.w, q.w / c.w, (q.y - c.y) / c.h, q.h / c.h, (q.z - c.z) / c.d, q.d / c.d)
    part.cubes = cubes + part.cubes[1:]
    return len(cubes)


def lerp(a, b, t):
    return a + (b - a) * t


def sculpt_model(m, tip=0.55, belly=(0.86, 1.0, 1.0, 0.9)):
    names = m.order
    # tails: each segment narrows to the next one's section; the last one to `tip`
    tails = sorted([n for n in names if n.startswith("tail_") and n[5:].isdigit()], key=lambda n: int(n[5:]))
    for i, tn in enumerate(tails):
        c = m.parts[tn].cubes[0]
        if i + 1 < len(tails):
            nc = m.parts[tails[i + 1]].cubes[0]
            ew, eh = nc.w / c.w, nc.h / c.h
        else:
            ew, eh = tip, tip
        sculpt_box(m.parts[tn], lambda t, ew=ew, eh=eh: (lerp(1.0, max(ew, 0.45), t), lerp(1.0, max(eh, 0.45), t)), "z")
    necks = sorted([n for n in names if n.startswith("neck_") and n[5:].isdigit()], key=lambda n: int(n[5:]))
    if "neck" in names and not necks:
        necks = ["neck"]
    for nk in necks:
        sculpt_box(m.parts[nk], lambda t: (lerp(0.86, 1.0, t), lerp(0.9, 1.0, t)), "z")   # narrower at the head end
    # torso: full belly in the middle, narrower shoulders and hips (t=0 is the chest)
    if "body" in names:
        L = m.parts["body"].cubes[0].d
        nsl = max(3, min(5, L // 6))

        def body_prof(t):
            if t < 0.3:
                return lerp(0.84, 1.0, t / 0.3), lerp(0.86, 1.0, t / 0.3)
            if t > 0.75:
                return lerp(1.0, 0.86, (t - 0.75) / 0.25), lerp(1.0, 0.88, (t - 0.75) / 0.25)
            return 1.0, 1.0
        sculpt_box(m.parts["body"], body_prof, "z", n=nsl)
    # limbs: muscular top narrowing to the joint
    for n in names:
        if n.endswith(("_thigh", "_upper")):
            sculpt_box(m.parts[n], lambda t: (lerp(1.0, 0.72, t), lerp(1.0, 0.78, t)), "y", n=2)
        elif n.endswith(("_shin", "_lower")):
            sculpt_box(m.parts[n], lambda t: (lerp(1.0, 0.8, t), lerp(1.0, 0.85, t)), "y", n=2, bevel=0.18)
    # head: bevelled skull (no taper), snout narrowing toward the tip
    if "head" in names:
        hp = m.parts["head"]
        # the skull stays one box (eyes and brow are painted on it; the reference heads are boxy too)
        sn_i = next((i for i, c in enumerate(hp.cubes) if c.role == "snout"), None)
        if sn_i is not None:
            tmp = type(hp)(hp.name, hp.parent, hp.pivot, hp.rot, [hp.cubes[sn_i]])
            sculpt_box(tmp, lambda t: (lerp(0.8, 1.0, t), lerp(0.85, 1.0, t)), "z", n=2, bevel=0.15)   # tip (t=0) narrower
            hp.cubes = hp.cubes[:sn_i] + tmp.cubes + hp.cubes[sn_i + 1:]
    return m
