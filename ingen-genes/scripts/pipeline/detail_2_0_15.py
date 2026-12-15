"""InGen Genes 2.0.15 - detail pass over the species of species.py, after the reference sheet
"Dinossauros de Minecraft em Blocos" (references/_panel/): many small cubes instead of one box per bone.

Every species keeps ALL its 2.0.14 bones (names, parents, pivots) so animations, saves and eggs keep
working; this module only ADDS cubes to existing bones and NEW child bones (feather rows, teeth, scutes,
frills...). The animation generator keys bones by name, the new child bones simply follow their parent.

Authoring frame (see model_dsl.py): x lateral, y up, z forward, cube = min corner + integer size."""
from model_dsl import C


# ----------------------------------------------------------------------------- helpers
def refine(m, k=2):
    """Doubles the geometry resolution: every pivot, cube origin and size x k, render scale / k, so the animal
    keeps its size in the world but gets k x k x k finer cubes and texels (closer to the voxel density of the
    reference sheet). Rotations, bone names and hierarchy are untouched."""
    for n in m.order:
        p = m.parts[n]
        p.pivot = tuple(v * k for v in p.pivot)
        for c in p.cubes:
            c.x, c.y, c.z = c.x * k, c.y * k, c.z * k
            c.w, c.h, c.d = c.w * k, c.h * k, c.d * k
            c.inflate *= k
    if hasattr(m, "height_ref"):
        m.height_ref *= k
    m.px_k = getattr(m, "px_k", 1) * k
    return m


def main_cube(m, part):
    return m.parts[part].cubes[0]


def _rt(role):
    """short role tag for UV keys (cubes of the same size but another role need their own texture region)"""
    return "".join(w[0] for w in role.split("_"))


def _uniq(m, name):
    if name not in m.parts:
        return name
    k = 2
    while f"{name}_{k}" in m.parts:
        k += 1
    return f"{name}_{k}"


def shingles(m, part, rows=3, seg=3, step=2, roles=("plume", "plume", "plume_pale"), top_over=0.5,
             back_over=1, name=None, sides=(1, -1), z_trim=0, hang=0, out_step=0.45, jag=1):
    """Overlapping feather rows on both flanks of a part's main cube: each row is a strip of 1-px plates with
    a zig-zag lower edge (`jag`), every row a bit further out than the one below (upper feathers overlap the
    lower ones). Rows start at the top edge of the cube and go down `step` px per row; the last row hangs
    `hang` px below its normal place (shaggy belly / thigh fringe that breaks the silhouette)."""
    c = main_cube(m, part)
    z_front, z_back = c.z + c.d - 1 - z_trim, c.z - back_over
    ytop = c.y + c.h + top_over
    cubes = []
    for sx in sides:
        for r in range(rows):
            out = (rows - r) * out_step
            x = (c.x + c.w - 0.55 + out) if sx > 0 else (c.x - 0.45 - out)
            zf = z_front - (seg // 2 if r % 2 else 0)
            k = 0
            while zf > z_back + 0.5:
                d = int(min(seg, max(1, zf - z_back)))
                hh = step + 1 + ((k + r) % 2) * jag + (hang if r == rows - 1 else 0)
                role = roles[(k + r) % len(roles)]
                cubes.append(C(f"sh{hh}x{d}{_rt(role)}", (1, hh, d), (x, ytop - r * step - hh, zf - d), role, sx < 0))
                zf -= d
                k += 1
    m.add(_uniq(m, name or f"{part}_plumage"), part, (0, 0, 0), (0, 0, 0), cubes)
    return len(cubes)


def back_ridge(m, part, size=(2, 1, 2), gap=1, role="scute", name=None, y_off=0.0, inset=0, grow=0):
    """A row of small raised cubes along the top midline of a part (dorsal scales, scutes, feather tufts)."""
    c = main_cube(m, part)
    w, h, d = size
    cubes = []
    z = c.z + c.d - 1 - inset
    k = 0
    while z - d >= c.z - 0.5:
        hh = h + (grow if k % 2 == 0 else 0)
        cubes.append(C(f"ridge{w}{hh}{d}", (w, hh, d), (-w / 2, c.y + c.h - 0.5 + y_off, z - d), role))
        z -= d + gap
        k += 1
    m.add(_uniq(m, name or f"{part}_ridge"), part, (0, 0, 0), (0, 0, 0), cubes)
    return len(cubes)


def flank_scales(m, part, rows=2, size=(1, 1, 2), gap=2, role="scute", name=None):
    """Sparse raised scales / osteoderms on the flanks (two staggered rows per side)."""
    c = main_cube(m, part)
    w, h, d = size
    cubes = []
    for sx in (1, -1):
        for r in range(rows):
            y = c.y + c.h * (0.72 - 0.22 * r)
            z = c.z + c.d - 2 - (r % 2) * (d + gap) / 2
            while z - d >= c.z:
                x = (c.x + c.w - 0.5) if sx > 0 else (c.x - w + 0.5)
                cubes.append(C(f"fs{w}{h}{d}", (w, h, d), (x, y, z - d), role, sx < 0))
                z -= d + gap
    m.add(_uniq(m, name or f"{part}_scales"), part, (0, 0, 0), (0, 0, 0), cubes)
    return len(cubes)


def teeth(m, n=4, size=(1, 1, 1), jaw_too=True):
    """Rows of teeth along both sides of the upper jaw (snout cube of the head) and of the lower jaw."""
    head = m.parts["head"]
    sn = next(c for c in head.cubes if c.role == "snout")
    cubes = []
    span = sn.d - 1
    for sx in (1, -1):
        for k in range(n):
            z = sn.z + sn.d - 1.2 - k * span / n
            x = (sn.x + sn.w - size[0] + 0.2) if sx > 0 else (sn.x - 0.2)
            cubes.append(C("tooth_u", size, (x, sn.y - size[1] + 0.3, z - size[2]), "tooth", sx < 0))
    m.add("teeth_upper", "head", (0, 0, 0), (0, 0, 0), cubes)
    if jaw_too:
        j = main_cube(m, "jaw")
        cubes = []
        for sx in (1, -1):
            for k in range(max(2, n - 1)):
                z = j.z + j.d - 1.6 - k * (j.d - 2) / n
                x = (j.x + j.w - size[0] + 0.2) if sx > 0 else (j.x - 0.2)
                cubes.append(C("tooth_l", size, (x, j.y + j.h - 0.3, z - size[2]), "tooth", sx < 0))
        m.add("teeth_lower", "jaw", (0, 0, 0), (0, 0, 0), cubes)


def brow(m, size=(1, 1, 3), y_off=0.0, z_frac=0.55, role="head", out=0.3):
    """Brow ridges over the eyes (theropods: lacrimal/postorbital bosses)."""
    sk = main_cube(m, "head")
    w, h, d = size
    cubes = []
    for sx in (1, -1):
        x = (sk.x + sk.w - w + out) if sx > 0 else (sk.x - out)
        cubes.append(C(f"brow{w}{h}{d}", size, (x, sk.y + sk.h - h + 0.4 + y_off, sk.z + sk.d * z_frac - d / 2), role, sx < 0))
    m.add("brow_ridge", "head", (0, 0, 0), (0, 0, 0), cubes)


def side_toes(m, role="toe"):
    """Splits the single toe block into three toes: adds the inner and outer toe (shorter) beside it."""
    for side in ("l", "r"):
        t = f"{side}_toe"
        if t not in m.parts:
            continue
        c = main_cube(m, t)
        ln = max(2, c.d - 2)
        cubes = [C("sidetoe", (1, max(1, c.h - 1), ln), (c.x - 0.6, c.y, c.z), role, side == "r"),
                 C("sidetoe", (1, max(1, c.h - 1), ln), (c.x + c.w - 0.4, c.y, c.z), role, side == "r")]
        m.add(f"{side}_sidetoes", t, (0, 0, 0), (0, 0, 0), cubes)


def tail_plumes(m, tails, base_ext=1, grow=1.0, seg=2, roles=("feather", "feather_pale"), name="tailplume"):
    """Pinnate tail of a dromaeosaur: on every tail segment, feathers stick out sideways on both sides,
    longer toward the tip, alternating dark and pale (the white-barred tail of the reference sheet)."""
    n = len(tails)
    total = 0
    for i in range(1, n + 1):
        part = f"tail_{i}"
        c = main_cube(m, part)
        cubes = []
        ln = c.d - 1
        for sx in (1, -1):
            z = c.z + c.d - 1
            k = 0
            while z - seg >= c.z - 0.5:
                ext = int(round(base_ext + grow * (i - 1 + k * seg / max(1, ln)) + (k % 2)))
                ext = max(1, ext)
                role = roles[(k + i) % len(roles)]
                x = (c.x + c.w - 0.5) if sx > 0 else (c.x - ext + 0.5)
                cubes.append(C(f"tp{ext}x{seg}{_rt(role)}", (ext, 1, seg), (x, c.y + c.h - 1.5, z - seg), role, sx < 0))
                z -= seg
                k += 1
        m.add(f"{name}_{i}", part, (0, 0, 0), (0, 0, 0), cubes)
        total += len(cubes)
    return total


def remiges(m, lengths=(4, 5, 6, 7), roles=("feather_dark", "feather_pale"), thick=1, gap=1.0, name="remiges",
            parent_fmt="{side}_forearm", z0=0.5):
    """Folded wing: long flight feathers hanging from the forearm, stepped longer toward the hand, so the arm
    reads as a feathered wing in side view (the reference sheet's folded raptor wings)."""
    for side, sx in (("l", 1), ("r", -1)):
        par = parent_fmt.format(side=side)
        if par not in m.parts:
            continue
        fo = main_cube(m, par)
        cubes = []
        x = (fo.x + fo.w - 0.4) if sx > 0 else (fo.x - thick + 0.4)
        for k, L in enumerate(lengths):
            role = roles[k % len(roles)]
            cubes.append(C(f"rem{L}", (thick, 2, L), (x + sx * 0.15 * k, fo.y + fo.h * (0.85 - 0.18 * k) - 1, z0 - L - k * gap * 0.3),
                           role, sx < 0))
        m.add(f"{side}_{name}", par, (0, 0, 0), (0, 0, 0), cubes)


def crown(m, plates=((3, 1, 3, 0.0), (3, 1, 3, -2.0), (2, 2, 2, -4.0)), role="feather_dark", name="crown"):
    """Feather crown / nape on the back of the skull: stacked plates, the last one pointing up-back."""
    sk = main_cube(m, "head")
    cubes = []
    for k, (w, h, d, dz) in enumerate(plates):
        cubes.append(C(f"cr{w}{h}{d}", (w, h, d), (-w / 2, sk.y + sk.h - 0.5 + 0.5 * k, sk.z + dz + 1), role))
    m.add(name, "head", (0, 0, 0), (0, 0, 0), cubes)


def tips(m, part, roles=None, add_h=2, shrink=2, role=None, name=None, every=1):
    """Narrower cube on top of every cube of a part (ragged spine tips on a sail, tapering plates, knobs on
    osteoderms). Keeps the parent's mirror flag."""
    cubes = []
    for k, c in enumerate(list(m.parts[part].cubes)):
        if roles and c.role not in roles:
            continue
        if k % every:
            continue
        w, d = max(1, c.w - shrink), max(1, c.d - shrink)
        h = add_h + (k % 2)
        cubes.append(C(f"tip{w}{h}{d}{_rt(role or c.role)}", (w, h, d),
                       (c.x + (c.w - w) / 2, c.y + c.h - 0.3, c.z + (c.d - d) / 2), role or c.role, c.mirror))
    if cubes:
        m.add(_uniq(m, name or f"{part}_tips"), part, (0, 0, 0), (0, 0, 0), cubes)
    return len(cubes)


def quad_claws(m, size=(1, 2, 2), n=3, role="claw"):
    """Hoof-like nails on the front edge of every quadruped foot."""
    for leg in ("fl", "fr", "bl", "br"):
        f = f"{leg}_foot"
        if f not in m.parts:
            continue
        c = main_cube(m, f)
        cubes = []
        for k in range(n):
            x = c.x + (k + 0.5) * c.w / n - size[0] / 2
            cubes.append(C("nail", size, (x, c.y, c.z + c.d - 0.6), role, leg[1] == "r"))
        m.add(f"{leg}_nails", f, (0, 0, 0), (0, 0, 0), cubes)


def fan(m, parent, at, radius=10, step=2, thick=1, roles=("frill", "plate"), name="frill", ry=25,
        spikes=True, y_bias=0.2):
    """Semicircular skin fan (neck frill) on both sides of a bone: rows of thin plates, widest in the middle,
    with small rim spikes. Seen from the front it opens like the reference Dilophosaurus frill."""
    for side, sx in (("l", 1), ("r", -1)):
        cubes = []
        y = -radius
        k = 0
        while y < radius:
            yc = y + step / 2 - radius * y_bias
            wid = int(round((max(0.0, radius * radius - (y + step / 2) ** 2)) ** 0.5))
            if wid >= 1:
                role = roles[k % len(roles)]
                x = 0 if sx > 0 else -wid
                cubes.append(C(f"fan{wid}x{step}{_rt(role)}", (wid, step, thick), (x, yc - step / 2, -thick / 2), role, sx < 0))
                if spikes and wid >= 3:
                    sxp = wid - 0.3 if sx > 0 else -wid - 1.7
                    cubes.append(C("fanspike", (2, 1, thick), (sxp, yc - 0.5, -thick / 2), "spike", sx < 0))
            y += step
            k += 1
        m.add(f"{name}_{side}", parent, (at[0] * sx, at[1], at[2]), (0, sx * ry, 0), cubes)


# ----------------------------------------------------------------------------- species passes
def velociraptor(m):
    """Reference panel: brown raptor with cream/white chevron feather rows, dark crown and nape, white throat,
    folded wings with long barred primaries, shaggy thigh 'trousers', long tail with white-tipped lateral
    feathers. Units are 2.0.15 pixels (refine x2): body 12x14x24, neck 6x6, skull 10x10x12."""
    shingles(m, "body", rows=4, seg=6, step=3, hang=3, jag=2, roles=("plume", "plume_dark", "plume", "plume_pale", "plume"))
    for nk in ("neck_1", "neck_2"):
        shingles(m, nk, rows=1, seg=4, step=3, roles=("plume", "plume_dark"), back_over=0, hang=1)
    for side in ("l", "r"):
        shingles(m, f"{side}_thigh", rows=3, seg=3, step=4, roles=("plume", "plume_pale"), top_over=0,
                 back_over=1, hang=3, jag=2, name=f"{side}_thighplumage")
    tail_plumes(m, [1, 2, 3, 4], base_ext=3, grow=2.0, seg=4)
    for i in (1, 2, 3, 4):
        shingles(m, f"tail_{i}", rows=1, seg=5, step=2, roles=("plume", "plume_pale", "plume_dark"), back_over=0,
                 hang=1 + i // 2, jag=1, top_over=0)
    remiges(m, lengths=(9, 11, 13, 14), name="remiges")
    crown(m, plates=((6, 2, 7, 0.0), (5, 2, 5, -4.0), (4, 2, 4, -7.0)))
    back_ridge(m, "body", size=(2, 2, 3), gap=1, role="feather_dark", name="body_crest", grow=1)
    for nk in ("neck_1", "neck_2"):
        back_ridge(m, nk, size=(2, 2, 2), gap=1, role="feather_dark", name=f"{nk}_crest", grow=1)
    teeth(m, n=6, size=(1, 2, 1))
    brow(m, size=(2, 2, 5), role="feather_dark")
    side_toes(m)


def deinonychus(m):
    """Reference panel: rufous body, cream-tipped layered feathers, big folded wings with banded primaries,
    long fan tail of white/dark feathers, dark crown. Same rig as the raptor, bigger feathers."""
    shingles(m, "body", rows=4, seg=6, step=4, hang=4, jag=2)
    for nk in ("neck_1", "neck_2"):
        shingles(m, nk, rows=1, seg=4, step=4, roles=("plume", "plume_dark"), back_over=0, hang=1)
    for side in ("l", "r"):
        shingles(m, f"{side}_thigh", rows=2, seg=4, step=6, roles=("plume", "plume_pale"), top_over=0,
                 back_over=1, hang=3, jag=2, name=f"{side}_thighplumage")
    tail_plumes(m, [1, 2, 3, 4], base_ext=4, grow=2.4, seg=3)
    remiges(m, lengths=(11, 13, 15, 16, 14), name="remiges")
    crown(m, plates=((8, 2, 8, 0.0), (6, 2, 6, -4.0), (5, 3, 4, -8.0), (3, 4, 3, -11.0)))
    back_ridge(m, "body", size=(2, 2, 3), gap=1, role="feather_dark", name="body_crest", grow=1)
    for nk in ("neck_1", "neck_2"):
        back_ridge(m, nk, size=(2, 2, 2), gap=1, role="feather_dark", name=f"{nk}_crest", grow=1)
    teeth(m, n=6, size=(1, 2, 1))
    brow(m, size=(2, 2, 6), role="feather_dark")
    side_toes(m)


def microraptor(m):
    """Reference panel: black iridescent four-winged dromaeosaur, white-banded primaries on arms AND legs,
    big tail fan, dark crest."""
    shingles(m, "body", rows=3, seg=3, step=3, hang=2, jag=1, roles=("plume", "plume_dark", "plume"))
    for nk in ("neck_1", "neck_2"):
        shingles(m, nk, rows=2, seg=2, step=2, roles=("plume", "plume_dark"), back_over=0, hang=1)
    tail_plumes(m, [1, 2, 3, 4], base_ext=3, grow=2.0, seg=2, roles=("feather_dark", "feather", "feather_pale"))
    remiges(m, lengths=(8, 10, 12, 13, 12), name="remiges", roles=("feather_dark", "feather_pale", "feather"))
    remiges(m, lengths=(6, 8, 9), name="legremiges", parent_fmt="{side}_shin", roles=("feather_dark", "feather_pale"))
    crown(m, plates=((4, 2, 5, 0.0), (3, 2, 4, -3.0), (2, 3, 3, -6.0)))
    back_ridge(m, "body", size=(2, 1, 2), gap=1, role="feather_dark", name="body_crest", grow=1)
    teeth(m, n=4, size=(1, 1, 1))
    side_toes(m)


def compsognathus(m):
    """Reference panel: slim tan hunter with dark stripes, short fuzzy feather coat, bare legs."""
    shingles(m, "body", rows=3, seg=2, step=3, hang=1, jag=1, roles=("plume", "plume", "plume_dark"))
    for nk in ("neck_1", "neck_2"):
        shingles(m, nk, rows=1, seg=2, step=3, roles=("plume",), back_over=0)
    for side in ("l", "r"):
        shingles(m, f"{side}_thigh", rows=2, seg=2, step=3, roles=("plume", "plume_dark"), top_over=0,
                 back_over=0, hang=1, name=f"{side}_thighplumage")
    tail_plumes(m, [1, 2, 3], base_ext=1, grow=0.6, seg=2, roles=("feather", "feather_dark"))
    back_ridge(m, "body", size=(2, 1, 2), gap=1, role="feather_dark", name="body_crest")
    teeth(m, n=4, size=(1, 1, 1))
    brow(m, size=(1, 1, 3))
    side_toes(m)


def gallimimus(m):
    """Reference panel: sandy ostrich-dinosaur, striped feathered body and arms, long bare neck, small beaked
    head, bare long shins."""
    shingles(m, "body", rows=3, seg=4, step=4, hang=3, jag=2, roles=("plume", "plume_dark", "plume", "plume_pale"))
    for side in ("l", "r"):
        shingles(m, f"{side}_thigh", rows=2, seg=3, step=5, roles=("plume", "plume_dark"), top_over=0,
                 back_over=1, hang=2, name=f"{side}_thighplumage")
    for i in (1, 2, 3):
        shingles(m, f"tail_{i}", rows=1, seg=4, step=3, roles=("plume", "plume_dark"), back_over=0, hang=2, top_over=0)
    remiges(m, lengths=(6, 8, 9), name="remiges", roles=("plume_dark", "plume_pale"))
    for nk in ("neck_1", "neck_2", "neck_3", "neck_4"):
        back_ridge(m, nk, size=(2, 1, 2), gap=2, role="plume_dark", name=f"{nk}_mane")
    back_ridge(m, "body", size=(2, 2, 3), gap=1, role="plume_dark", name="body_crest")
    brow(m, size=(1, 1, 4))
    side_toes(m)


def dilophosaurus(m):
    """Reference panel: green-blue mottled theropod, twin red crests, big red/orange neck frill with spiky rim,
    dorsal scute row, teeth."""
    sk = main_cube(m, "head")
    fan(m, "head", (sk.w / 2 - 1, 0, sk.z + 2), radius=13, step=2, roles=("frill", "plate", "frill", "sail"), ry=35)
    for part, size in (("body", (2, 2, 3)), ("neck_1", (2, 2, 2)), ("neck_2", (2, 2, 2)), ("tail_1", (2, 2, 3)),
                       ("tail_2", (2, 1, 3)), ("tail_3", (2, 1, 2))):
        back_ridge(m, part, size=size, gap=1, role="scute", name=f"{part}_ridge")
    flank_scales(m, "body", rows=2, size=(1, 2, 2), gap=3)
    tips(m, "head", roles=("crest",), add_h=2, shrink=0, name="crest_tips")
    teeth(m, n=6, size=(1, 2, 1))
    brow(m, size=(2, 2, 5))
    side_toes(m)


def tyrannosaurus(m):
    """Reference panel: massive brown-olive mottled tyrant, huge teeth, brow bosses, rough scute rows along
    the back, scaly flanks, heavy cheeks."""
    teeth(m, n=7, size=(2, 3, 2))
    brow(m, size=(3, 3, 8), z_frac=0.5)
    for part, size in (("body", (4, 3, 4)), ("neck_1", (4, 2, 3)), ("neck_2", (4, 2, 3)), ("tail_1", (4, 3, 4)),
                       ("tail_2", (3, 2, 4)), ("tail_3", (2, 2, 3))):
        back_ridge(m, part, size=size, gap=2, role="scute", name=f"{part}_ridge", grow=1)
    flank_scales(m, "body", rows=3, size=(2, 2, 4), gap=4)
    flank_scales(m, "tail_1", rows=2, size=(2, 2, 4), gap=4)
    for side in ("l", "r"):
        flank_scales(m, f"{side}_thigh", rows=1, size=(2, 2, 3), gap=3, name=f"{side}_thighscales")
    sk = main_cube(m, "head")
    m.add("cheeks", "head", (0, 0, 0), (0, 0, 0),
          [C("cheek", (3, 8, 10), (sk.x + sk.w - 1.5, sk.y + 2, sk.z + 1), "head", False),
           C("cheek", (3, 8, 10), (sk.x - 1.5, sk.y + 2, sk.z + 1), "head", True)])
    side_toes(m)


def spinosaurus(m):
    """Reference panel: blue-teal river hunter, tall red sail with ragged spine tips, crocodile snout full of
    conical teeth, paddle tail with dorsal fin."""
    tips(m, "sail", add_h=3, shrink=3, name="sail_tips")
    tips(m, "sail_tail", add_h=2, shrink=3, name="sailtail_tips")
    teeth(m, n=8, size=(1, 2, 1))
    brow(m, size=(2, 2, 6))
    for part in ("neck_1", "neck_2"):
        back_ridge(m, part, size=(2, 2, 3), gap=1, role="scute", name=f"{part}_ridge")
    flank_scales(m, "body", rows=2, size=(2, 2, 3), gap=4)
    sn = next(c for c in m.parts["head"].cubes if c.role == "snout")
    m.add("rosette", "head", (0, 0, 0), (0, 0, 0),
          [C("rosette", (sn.w + 2, sn.h + 1, 6), (sn.x - 1, sn.y - 0.5, sn.z + sn.d - 6), "snout")])
    side_toes(m)


def triceratops(m):
    """Reference panel: big grey-brown ceratopsian, wide frill ringed with pale epoccipital spikes, long pale
    brow horns, scaly armoured flanks."""
    fr = m.parts["frill"]
    f0 = next(c for c in fr.cubes if c.key == "frill")
    # the reference frill is a wide rounded shield: two stepped plates behind the 2.0.14 frill
    sw, sh = f0.w + 10, f0.h + 8
    m.add("frill_shield", "frill", (0, 0, 0), (0, 0, 0),
          [C("fshield", (sw, sh, 2), (-sw / 2, f0.y + 2, f0.z - 1.5), "frill"),
           C("fshield2", (sw - 10, 5, 2), (-(sw - 10) / 2, f0.y + 2 + sh - 0.5, f0.z - 1.5), "frill")])
    big = C("tmp", (sw, sh + 5, 2), (-sw / 2, f0.y + 2, f0.z - 1.5))
    cubes = []
    n = 11
    for k in range(n):
        x = big.x - 2 + k * (big.w + 4 - 4) / (n - 1)
        edge = abs(k - (n - 1) / 2) / ((n - 1) / 2)
        y = big.y + big.h - 1 - edge * edge * 12
        cubes.append(C("epo", (4, 5, 2), (x, y, big.z), "horn"))
    m.add("frill_spikes", "frill", (0, 0, 0), (0, 0, 0), cubes)
    m.add("frill_boss", "frill", (0, 0, 0), (0, 0, 0),
          [C("fboss", (4, 4, 2), (big.x + big.w * 0.22, big.y + big.h * 0.45, big.z + big.d - 0.5), "plate"),
           C("fboss", (4, 4, 2), (big.x + big.w * 0.78 - 4, big.y + big.h * 0.45, big.z + big.d - 0.5), "plate", True)])
    for side in ("l", "r"):
        tips(m, f"brow_{side}", roles=("horn",), add_h=1, shrink=1, name=f"brow_{side}_tips", every=2)
    for part, size in (("body", (4, 2, 4)), ("tail_1", (3, 2, 4)), ("tail_2", (2, 2, 3))):
        back_ridge(m, part, size=size, gap=2, role="scute", name=f"{part}_ridge")
    flank_scales(m, "body", rows=3, size=(2, 3, 4), gap=3)
    quad_claws(m, size=(2, 2, 2))


def brachiosaurus(m):
    """Reference panel: grey-green giant, mottled back, low dorsal scute row up the whole neck, nasal arch."""
    for i in range(1, 6):
        back_ridge(m, f"neck_{i}", size=(3, 2, 4), gap=2, role="scute", name=f"neck_{i}_ridge")
    for part, size in (("body", (4, 2, 5)), ("tail_1", (3, 2, 4)), ("tail_2", (3, 2, 4)), ("tail_3", (2, 1, 3))):
        back_ridge(m, part, size=size, gap=2, role="scute", name=f"{part}_ridge")
    flank_scales(m, "body", rows=3, size=(2, 3, 5), gap=4)
    quad_claws(m, size=(2, 3, 3))
    brow(m, size=(2, 2, 5))


def stegosaurus(m):
    """Reference panel: olive-brown body, two staggered rows of big orange plates with tapering tips, neck
    plates, pale tail spikes."""
    for side in ("l", "r"):
        tips(m, f"plates_{side}", add_h=3, shrink=3, name=f"plates_{side}_tips")
        tips(m, f"spike_{side}", roles=("spike",), add_h=1, shrink=1, name=f"spike_{side}_tips", every=2)
    for i in (1, 2):
        nk = main_cube(m, f"neck_{i}")
        m.add(f"neck_{i}_plates", f"neck_{i}", (0, 0, 0), (0, 0, 0),
              [C("nplate", (2, 5, 5), (-1, nk.y + nk.h - 0.5, nk.z + 2), "plate"),
               C("nplatet", (2, 3, 3), (-1, nk.y + nk.h + 4, nk.z + 3), "plate")])
    for i in (1, 2):
        back_ridge(m, f"tail_{i}", size=(2, 3, 4), gap=2, role="plate", name=f"tail_{i}_plates", grow=2)
    flank_scales(m, "body", rows=2, size=(2, 2, 3), gap=4)
    quad_claws(m, size=(2, 2, 2))


def ankylosaurus(m):
    """Reference panel: dark armoured tank, dense rows of knobbed osteoderms, side spikes, horns, club."""
    tips(m, "armor", add_h=2, shrink=6, role="scute", name="armor_knobs")
    for i in (1, 2, 3):
        c = main_cube(m, f"tail_{i}")
        cubes = []
        for sx in (1, -1):
            x = (c.x + c.w - 1) if sx > 0 else (c.x - 3)
            cubes.append(C("tspike", (4, 3, 4), (x, c.y + c.h * 0.4, c.z + c.d * 0.4), "spike", sx < 0))
        m.add(f"tail_{i}_spikes", f"tail_{i}", (0, 0, 0), (0, 0, 0), cubes)
        back_ridge(m, f"tail_{i}", size=(4, 2, 4), gap=2, role="scute", name=f"tail_{i}_ridge")
    back_ridge(m, "neck_1", size=(6, 3, 4), gap=1, role="armor", name="neck_ring")
    tips(m, "club", roles=("club",), add_h=2, shrink=4, role="scute", name="club_knobs")
    flank_scales(m, "body", rows=2, size=(2, 3, 4), gap=3, role="armor")
    quad_claws(m, size=(2, 2, 2))
    brow(m, size=(2, 2, 6), role="armor")


def pteranodon(m):
    """Reference panel: red-brown membranes with stepped trailing edges, tall swept crest, long beak, fuzzy
    pycnofibre body."""
    for side, sx in (("l", 1), ("r", -1)):
        w2 = m.parts[f"wing_{side}_2"]
        b = next(c for c in w2.cubes if c.key == "w2_mem")
        cubes = []
        for k in range(4):
            wl = int(b.w * (0.85 - 0.18 * k))
            x = b.x if sx > 0 else b.x + b.w - wl
            cubes.append(C(f"mem{wl}", (wl, 1, 3), (x, b.y, b.z - 3 * (k + 1) + 2), "wing_membrane", sx < 0))
        m.add(f"wing_{side}_trail", f"wing_{side}_2", (0, 0, 0), (0, 0, 0), cubes)
        w1 = m.parts[f"wing_{side}_1"]
        b = next(c for c in w1.cubes if c.key == "w1_mem")
        m.add(f"wing_{side}_trail1", f"wing_{side}_1", (0, 0, 0), (0, 0, 0),
              [C("mem1t", (b.w, 1, 4), (b.x, b.y, b.z - 3), "wing_membrane", sx < 0)])
    tips(m, "head", roles=("crest",), add_h=2, shrink=1, name="crest_tips")
    shingles(m, "body", rows=2, seg=3, step=3, hang=1, roles=("plume", "plume_dark"))
    shingles(m, "neck", rows=1, seg=3, step=3, roles=("plume",), back_over=0)


def carnotaurus(m):
    """Reference panel: brick-red abelisaur, thick brow horns, rows of conical osteoderms along the flanks,
    teeth, scute ridge."""
    tips(m, "osteoderms", add_h=1, shrink=1, role="scute", name="osteo_tips")
    flank_scales(m, "body", rows=3, size=(2, 2, 3), gap=3)
    flank_scales(m, "tail_1", rows=2, size=(2, 2, 3), gap=3)
    for part, size in (("body", (3, 2, 3)), ("neck_1", (3, 2, 3)), ("neck_2", (3, 2, 3)), ("tail_1", (3, 2, 3)),
                       ("tail_2", (2, 2, 3))):
        back_ridge(m, part, size=size, gap=2, role="scute", name=f"{part}_ridge", grow=1)
    for side in ("l", "r"):
        tips(m, f"horn_{side}", roles=("horn",), add_h=1, shrink=1, name=f"horn_{side}_tips", every=2)
    teeth(m, n=6, size=(1, 2, 1))
    brow(m, size=(2, 2, 6))
    side_toes(m)


def parasaurolophus(m):
    """Reference panel: green camouflage hadrosaur, red-orange swept-back crest, low skin frill along the back
    and tail, duck bill."""
    for part, size in (("body", (2, 3, 4)), ("neck_1", (2, 2, 3)), ("neck_2", (2, 2, 3)), ("tail_1", (2, 3, 4)),
                       ("tail_2", (2, 2, 4)), ("tail_3", (2, 2, 3))):
        back_ridge(m, part, size=size, gap=0, role="frill", name=f"{part}_frill", grow=1)
    flank_scales(m, "body", rows=2, size=(2, 2, 4), gap=4)
    tips(m, "crest", roles=("crest",), add_h=1, shrink=0, name="crest_ridge")
    quad_claws(m, size=(2, 2, 2))
    brow(m, size=(1, 2, 5))


def pachycephalosaurus(m):
    """Reference panel: brown striped dome-head, pale thick dome ringed with knobs, knobby snout, quills on
    the back."""
    sk = main_cube(m, "head")
    knobs = []
    for k in range(8):
        x = sk.x - 1 + (k % 4) * sk.w / 3
        z = sk.z + (0 if k < 4 else sk.d - 2)
        knobs.append(C("dknob", (2, 2, 2), (x, sk.y + sk.h - 3, z), "horn"))
    sn = next(c for c in m.parts["head"].cubes if c.role == "snout")
    for x in (sn.x - 0.5, sn.x + sn.w - 1.5):
        knobs.append(C("sknob", (2, 2, 2), (x, sn.y + sn.h - 1, sn.z + sn.d - 3), "horn"))
    m.add("dome_knobs", "head", (0, 0, 0), (0, 0, 0), knobs)
    for part, size in (("body", (2, 3, 2)), ("tail_1", (2, 2, 2)), ("tail_2", (2, 2, 2))):
        back_ridge(m, part, size=size, gap=1, role="plume_dark", name=f"{part}_quills", grow=1)
    flank_scales(m, "body", rows=2, size=(1, 2, 3), gap=3)
    brow(m, size=(2, 2, 5), role="horn")
    side_toes(m)


PASSES = {f.__name__: f for f in (velociraptor, deinonychus, gallimimus, dilophosaurus, tyrannosaurus, spinosaurus,
                                   triceratops, brachiosaurus, stegosaurus, ankylosaurus, pteranodon, carnotaurus,
                                   parasaurolophus, pachycephalosaurus, compsognathus, microraptor)}
# species whose main boxes are cut into stepped slices (sculpt_2_0_15.py)
SCULPT = {"velociraptor", "deinonychus", "gallimimus", "dilophosaurus", "tyrannosaurus", "spinosaurus", "triceratops", "brachiosaurus", "stegosaurus", "ankylosaurus", "pteranodon", "carnotaurus", "parasaurolophus", "pachycephalosaurus", "compsognathus", "microraptor"}
# species switched to the 2.0.15 detail pass (enabled one at a time, compiled after each)
ACTIVE = {"velociraptor", "deinonychus", "gallimimus", "dilophosaurus", "tyrannosaurus", "spinosaurus", "triceratops", "brachiosaurus", "stegosaurus", "ankylosaurus", "pteranodon", "carnotaurus", "parasaurolophus", "pachycephalosaurus", "compsognathus", "microraptor"}


def enhance(m):
    fn = PASSES.get(m.id) if m.id in ACTIVE else None
    if fn:
        refine(m, 2)
        fn(m)
        if m.id in SCULPT:
            import sculpt_2_0_15
            sculpt_2_0_15.sculpt_model(m)
    return m
