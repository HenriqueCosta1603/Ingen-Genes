"""How far the top of each thigh / upper arm sticks out above the back, per animation: py -3 over62.py species ..."""
import json, sys
import models61 as MM, far_kit as K, blender_audit as BA


def over(m, rot, pos, leg):
    """model pixels of the leg part above the highest point of the trunk over the same stretch"""
    q = [(-p[2], -p[1]) for c in m.parts[leg].cubes for p in BA.corners(m, leg, c, rot, pos).values()]
    z, y = max(q, key=lambda v: v[1])
    top = -99
    for b in ("body", "tail_1"):
        for c in m.parts[b].cubes:
            if min(c.w, c.d) < 2.5:                    # plates and spines do not hide a leg
                continue
            e = [(-p[2], -p[1]) for p in BA.corners(m, b, c, rot, pos).values()]
            if min(v[0] for v in e) <= z <= max(v[0] for v in e):
                top = max(top, max(v[1] for v in e))
    return float(y - top)


def hide(m, a, legs):
    """Two-legged animals: slides a thigh that would stick out of the back down into the body; the foot stays where it was."""
    ys = [v[1] for v in a["bones"]["root"]["position"].values()]
    moving = max(ys) - min(ys) > .01               # sitting still the leg may fold any way it likes
    for leg in legs:
        B, names = a["bones"], leg.names
        slide = {}
        for k in B["root"]["position"]:
            rot, pos = BA.pose_from_anim(a, float(k))
            R, t = BA.world(m, names[3], rot, pos)
            z, y, root = -t[2], -t[1], pos["root"][1]
            ab = [r + rot[n][0] for r, n in zip(leg.rest, names)]
            d, first = 0.0, rot[names[0]][0]
            while d < 6 and over(m, rot, pos, names[0]) > -.2:
                new = leg.solve(z, y, sum(ab[:3]), sum(ab), root - d - .5)
                if moving and abs(new[names[0]][0] - first) > 40:
                    break                          # 2.0.65: no room left to fold the leg, it would whirl round the hip
                d, s = d + .5, new
                rot.update(s)
                pos[names[0]] = [0, -d, 0]
            slide[k] = [0, round(-d, 2), 0]
            if d:
                for n in names:
                    B[n]["rotation"][k] = [round(float(v), 2) for v in s[n]]
        if any(v[1] for v in slide.values()):
            B[names[0]]["position"] = slide


if __name__ == "__main__":
    for sp in sys.argv[1:]:
        m, _, _ = MM.load(sp)
        an = json.loads((K.ASSETS / f"animations/entity/{sp}.animation.json").read_text(encoding="utf-8"))["animations"]
        legs = [n for n in ("l_thigh", "r_thigh", "bl_upper", "br_upper", "fl_upper", "fr_upper") if n in m.parts]
        out = {}
        for n, a in an.items():
            o = max(over(m, *BA.pose_from_anim(a, float(k)), l) for k in a["bones"].get("root", {}).get("position", {"0": 0}) for l in legs)
            if o > -.3:
                out[n.split(".")[-1]] = round(o, 1)
        print(sp, "rest pose", round(max(over(m, {}, {}, l) for l in legs), 1), out)
