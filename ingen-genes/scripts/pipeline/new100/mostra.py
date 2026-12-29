"""mostra.py <module>   pictures for the approval of a finished animal, in $INGEN_WORK/out: <sp>_corpo.png (whole body + head), <sp>_variantes.png
(two sexes, three regions) and one <sp>_anim_<clip>.gif for each main clip in SHOW (three or four), played whole at real speed. Blender's Python module (bpy) and Cycles: no graphics card needed."""
import importlib, json, os, shutil, subprocess, sys
from multiprocessing import Pool
from PIL import ImageDraw, ImageFont
from kit67 import *
from view import *
font = lambda n: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", n)
NAMES = dict(walk="anda", run="corre", eat="come", display="ameaça", attack="ataca", call="chama", idle="parado", rest="descansa", sleep="dorme", play="brinca", drink="bebe", headbutt="disputa", stalk="espreita", alert="atento")
FPS, SEC, CW, CH, C = 20, 3, 720, 460, {}       # SEC: a short clip is repeated whole until it has lasted this long


def blender(jobs, samples, tag):
    p = OUT / f"_jobs_{tag}.json"; p.write_text(json.dumps(dict(samples=samples, jobs=jobs)))
    r = subprocess.run([sys.executable, str(PIPE / "s67/render67.py"), "--", str(p)], capture_output=True, text=True, env={**os.environ, "INGEN_CYCLES": "1"})
    if "ALL_DONE" not in r.stdout: raise SystemExit(r.stdout[-1500:] + r.stderr[-1500:])


def aim(rot, pitch, yaw):
    """the neck of the crane clip pointed at a plant, as DinoGeoModel#aimNeck does it in the game"""
    bent = 0
    for k, w in enumerate((.435, .326, .217, .163, .163)):
        r = rot[f"neck_{k + 1}"] = list(rot[f"neck_{k + 1}"]); b = math.radians(bent)
        r[1] += yaw * w * math.cos(b); r[2] -= yaw * w * math.sin(b); r[0] += pitch * (.5, .4, .22, 0, 0)[k]; bent += r[0]


def bare(m, M, n):
    """eggs on the leaf are only there while their father hangs beside them"""
    if getattr(M, "EGGS", None) and n != "hang": m.parts["joey"].cubes.clear()
    return m


def cell(a):
    mod, n, t, tex, k = a; M = importlib.import_module(mod)
    if not C: C.update(names={**NAMES, **getattr(M, "LABEL", {})}, m=bare(M.fit()[0], M, n), A=json.load(open(HERE / f"assets/animations/entity/{M.SP}.animation.json"))["animations"], im=Image.open(HERE / f"assets/textures/entity/{M.SP}/{tex}.png").convert("RGBA")); C["v"] = views(C["m"], room=getattr(M, "ROOM", 0))["q"]
    an = C["A"][f"animation.{M.SP}.{n}"]; L = an["animation_length"]; V = {**C["v"], "lens": getattr(M, "LENS", 50)}; V["target"] = [V["target"][0], V["target"][1], V["target"][2] * 1.05 * getattr(M, "LIFT", 1)]
    V.update(getattr(M, "CAMS", {}).get(n, {}))                       # a clip that needs a camera of its own
    rot, pos = BA.pose_from_anim(an, t % L if an.get("loop") else min(t % (L + .5), L - .001))
    if n == "crane": aim(rot, 12 * math.cos(2 * math.pi * t / L) - 22, 48 * math.sin(2 * math.pi * t / L))
    im = C["im"]
    if n == "blush": im = im.copy(); im.alpha_composite(Image.open(HERE / f"assets/textures/entity/{M.SP}/blush/{tex}.png"))      # the frill full of blood, as BlushLayer draws it
    if n in getattr(M, "PAINT", {}):                                    # the colours of a mood fade in and out over the calm ones, as MoodLayer does it: (mood, seconds to change)
        d, g = M.PAINT[n]; T = L * max(1, math.ceil(SEC / L)); w = max(0, min(1, t / g, (T - t) / g)); im = Image.blend(im, Image.open(HERE / f"assets/textures/entity/{M.SP}/{d}/{tex}.png").convert("RGBA"), w)
    i = shot(faces(C["m"], rot, pos), im, **V, res=(CW, CH)); ImageDraw.Draw(i).text((12, 8), C["names"].get(n, n), font=font(22), fill=(20, 20, 24)); return i


if __name__ == "__main__":
    mod = sys.argv[1]; M = importlib.import_module(mod); m = bare(M.fit()[0], M, ""); V = views(m); sp = M.SP; J, U = [], []; want = sys.argv[2:] or ["corpo", "variantes", "animacoes"]
    R = list(dict.fromkeys(v for v, _ in M.Coat.RAMP)); R0 = "forest" if len(R) == 3 else M.INFO["guide"]; R.sort(key=lambda v: v != R0); A = [(s, v) for s in ("male", "female") for v in R]      # a living animal has only its real races
    PH = ({}, {})
    if hasattr(M, "PHOTO"):                                             # a snake is not photographed lying straight: (clip, share of its length, camera)
        an = json.load(open(HERE / f"assets/animations/entity/{sp}.animation.json"))["animations"][f"animation.{sp}.{M.PHOTO[0]}"]; PH = BA.pose_from_anim(an, M.PHOTO[1] * an["animation_length"]); V["q"] = {**V["q"], **M.PHOTO[2]}
    for s, v in A:
        n = f"{sp}_{s}_{v}"; shutil.copy(HERE / f"assets/textures/entity/{sp}/{s}_{v}.png", OUT / f"{n}.png"); BA.export_obj(m, f"{n}.png", OUT / f"{n}.obj", *PH, 1.0, 1.0)
        J.append(dict(obj=str(OUT / f"{n}.obj"), out=str(OUT / f"{n}_r.png"), res=[740, 460], **{"lens": 48, **V["q"], **({} if hasattr(M, "PHOTO") else {"lens": 48})}))
    if "corpo" in want:
        o = J[0]["obj"]; f = [str(OUT / f"_{sp}_c{k}.png") for k in range(3)]
        blender([dict(obj=o, out=f[0], res=[1400, 900], **V["q"]), dict(obj=o, out=f[1], res=[700, 450], **{**V["head"], "lens": 38}), dict(obj=o, out=f[2], res=[700, 450], **V["qb"])], 24, "c")
        S = Image.new("RGB", (2100, 900)); [S.paste(Image.open(p).convert("RGB"), q) for p, q in zip(f, ((0, 0), (1400, 0), (1400, 450)))]; S.save(OUT / f"{sp}_corpo.png")
    if "variantes" in want:
        if getattr(M, "GLASS", 0):                                           # the quick painter shows what lies behind the clear skin
            for j, (s, v) in zip(J, A): shot(faces(m, *PH), Image.open(OUT / f"{sp}_{s}_{v}.png").convert("RGBA"), V["q"]["cam"], V["q"]["target"], res=(740, 460), lens=V["q"].get("lens", 48)).save(j["out"])
        else: blender(J, 16, "v")
        S = Image.new("RGB", (740 * len(R), 920)); W = {**dict(male="Macho", female="Fêmea", forest="floresta", desert="deserto", arctic="tundra"), **getattr(M, "LABEL", {})}
        for k, (s, v) in enumerate(A): i = Image.open(J[k]["out"]).convert("RGB"); ImageDraw.Draw(i).text((14, 10), f"{W[s]}, {W[v]}", font=font(24), fill=(20, 20, 24)); S.paste(i, (k % len(R) * 740, k // len(R) * 460))
        S.save(OUT / f"{sp}_variantes.png")
    if "animacoes" in want:
        AN = json.load(open(HERE / f"assets/animations/entity/{sp}.animation.json"))["animations"]
        for n in (os.environ.get("CLIPS") or " ".join(getattr(M, "SHOW", ("walk", "run", "attack"))[:4])).split():
            an = AN[f"animation.{sp}.{n}"]; L = an["animation_length"] + (0 if an.get("loop") else .5); T = L * max(1, math.ceil(SEC / L)); F = round(T * FPS)      # whole turns only, so that the GIF starts over without a jump
            with Pool(3) as p: I = p.map(cell, [(mod, n, k * T / F, f"male_{R0}", 0) for k in range(F)], 6)
            P0 = I[0].quantize(200, dither=0); Q = [g.quantize(palette=P0, dither=0) for g in I]; Q[0].save(OUT / f"{sp}_anim_{n}.gif", save_all=True, append_images=Q[1:], duration=round(1000 / FPS), loop=0, optimize=False)
