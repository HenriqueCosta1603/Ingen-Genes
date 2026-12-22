"""2.0.66 (from the mod files, read only) against the new model: same camera, same light.  py -3 compare.py <module> stills|gif"""
import sys, json, shutil
import kit67
from fast import *
from view import views
import shots, importlib, far_kit as K
from kit67 import D, PIPE
from multiprocessing import Pool
from PIL import ImageDraw, ImageFont
from pathlib import Path
# module: (generator of the 2.0.66 model, its hip, (scale, stretch), gif sequence)
CFG = {"trex": ("trex_far66", None, (1.0587, 1.07), [("walk", 3.8, "andando"), ("attack", 1.15, "mordendo"), ("attack", 1.15, "mordendo"), ("call", 3.4, "rugindo")]),
       "raptor": ("raptor_far65", None, (.3432, 1.0), [("walk", 2.2, "andando"), ("run", 1.6, "correndo"), ("leap", 1.3, "pulando"), ("attack", .9, "mordendo"), ("attack", .9, "mordendo"), ("call", 1.8, "chamando")])}
CFG["deino"] = ("deino_far57", None, (.5154, 1.0), [("walk", 2.4, "andando"), ("run", 1.32, "correndo"), ("leap", 1.6, "pulando"), ("attack", .96, "mordendo"), ("attack", .96, "mordendo"), ("call", 1.8, "chamando")])
CFG["allo"] = ("allo_far45", 28.0, (1.0031, 1.0), [("walk", 2.5, "andando"), ("run", 1.68, "correndo"), ("attack", 1.0, "mordendo"), ("attack", 1.0, "mordendo"), ("call", 2.1, "rugindo"), ("eat", 1.6, "comendo")])
CFG["carno"] = ("carno_far40", 28.0, (1.0118, 1.0), [("walk", 2.3, "andando"), ("run", 1.5, "correndo"), ("attack", 1.0, "mordendo"), ("attack", 1.0, "mordendo"), ("display", 1.9, "ameaçando"), ("eat", 1.6, "comendo")])
CFG["spino"] = ("spino_far33", 23.0, (1.2174, 1.1), [("walk", 3.2, "andando"), ("run", 1.8, "correndo"), ("attack", 1.2, "pescando"), ("attack", 1.2, "pescando"), ("display", 2.4, "mostrando a vela"), ("eat", 2.0, "comendo")])
CFG["bary"] = ("bary_far46", 25.0, (.991, 1.0), [("walk", 2.6, "andando"), ("run", 1.74, "correndo"), ("attack", .95, "atacando"), ("attack", .95, "atacando"), ("call", 2.1, "rugindo"), ("eat", 1.6, "comendo")])
CFG["dilo"] = ("dilo_far32", 24.0, (.7084, 1.15), [("walk", 2.0, "andando"), ("run", 1.44, "correndo"), ("attack", .85, "atacando"), ("attack", .85, "atacando"), ("display", 1.6, "mostrando as cristas"), ("eat", 1.6, "comendo")])
CFG["compy"] = ("compy_far43", 17.0, (.2648, 1.0), [("walk", 1.84, "andando"), ("run", 1.04, "correndo"), ("attack", .6, "bicando"), ("attack", .6, "bicando"), ("idle", 2.4, "parado"), ("eat", 1.4, "comendo")])
CFG["micro"] = ("micro_far44", 16.0, (.2334, 1.0), [("walk", 1.68, "andando"), ("run", .88, "correndo"), ("fly", 2.4, "planando"), ("attack", .5, "bicando"), ("attack", .5, "bicando"), ("display", 2.08, "abrindo as asas")])
CFG["galli"] = ("galli_far31", 30.0, (.6735, 1.1), [("walk", 2.0, "andando"), ("run", 1.5, "correndo"), ("attack", .85, "chutando"), ("attack", .85, "chutando"), ("alert", 2.1, "alerta"), ("eat", 2.0, "comendo")])
CFG["ovi"] = ("ovi_far47", 20.0, (.411, 1.0), [("walk", 1.8, "andando"), ("run", 1.12, "correndo"), ("attack", .7, "bicando"), ("attack", .7, "bicando"), ("call", 2.0, "se exibindo"), ("eat", 2.0, "comendo")])
CFG["trike"] = ("trike_far34", 26.0, (1.2674, 1.05), [("walk", 2.5, "andando"), ("run", 1.5, "trotando"), ("attack", .95, "chifrada"), ("attack", .95, "chifrada"), ("display", 2.34, "ameaçando"), ("eat", 1.8, "comendo")])
CFG["stego"] = ("stego_far36", 28.0, (1.1674, 1.0), [("walk", 2.7, "andando"), ("run", 1.24, "correndo"), ("attack", 1.15, "golpe de cauda"), ("attack", 1.15, "golpe de cauda"), ("display", 2.52, "ameaçando"), ("eat", 1.8, "comendo")])
CFG["anky"] = ("anky_far38", 18.0, (1.1318, 1.0), [("walk", 2.2, "andando"), ("run", 1.0, "correndo"), ("attack", 1.15, "golpe de clava"), ("attack", 1.15, "golpe de clava"), ("display", 2.52, "ameaçando"), ("eat", 1.8, "comendo")])
CFG["pachy"] = ("pachy_far42", 28.0, (.7265, 1.0), [("walk", 2.0, "andando"), ("run", 1.38, "correndo"), ("attack", .9, "investida"), ("headbutt", 1.0, "duelo de cabeçadas"), ("display", 1.9, "ameaçando"), ("eat", 1.8, "comendo")])
CFG["para"] = ("para_far41", 32.0, (1.193, 1.0), [("walk", 2.5, "andando"), ("run", 1.08, "correndo"), ("attack", 1.0, "patada"), ("attack", 1.0, "patada"), ("call", 2.88, "chamando"), ("eat", 1.8, "comendo")])
CFG["igua"] = ("igua_far48", 32.0, (1.2461, 1.0), [("walk", 2.7, "andando"), ("run", 1.32, "correndo"), ("attack", 1.0, "golpe de esporão"), ("attack", 1.0, "golpe de esporão"), ("display", 2.34, "ameaçando"), ("eat", 1.8, "comendo")])
CFG["brachio"] = ("brachio_far35", 46.0, (1.5084, 1.0), [("walk", 2.4, "andando"), ("run", 1.35, "correndo"), ("attack", 1.3, "pisada"), ("attack", 1.3, "pisada"), ("headbutt", 2.0, "golpe de pescoço"), ("eat", 2.6, "comendo")])
CFG["diplo"] = ("diplo_far49", 40.0, (1.1944, 1.0), [("walk", 1.8, "andando"), ("run", 1.9, "correndo"), ("attack", 1.4, "chicotada"), ("attack", 1.4, "chicotada"), ("display", 3.24, "ameaçando"), ("eat", 2.4, "comendo")])
CFG["ptero"] = ("ptero_far39", 22.6, (.5557, 1.0), [("walk", 2.8, "andando"), ("run", 1.6, "correndo"), ("fly", 4.2, "voando"), ("glide", 1.6, "planando"), ("attack", .7, "bicando"), ("attack", .7, "bicando"), ("eat", 2.0, "comendo")])
CFG["dimor"] = ("dimor_far50", 20.5, (.332, 1.0), [("walk", 2.2, "andando"), ("run", 1.24, "correndo"), ("fly", 3.2, "voando"), ("glide", 1.6, "planando"), ("attack", .7, "mordendo"), ("attack", .7, "mordendo"), ("eat", 2.0, "comendo")])
CFG["ostrich"] = ("ostrich_far51", 30.0, (.6498, 1.0), [("walk", 2.76, "andando"), ("run", 1.8, "correndo"), ("idle", 8.0, "parado e bicando"), ("attack", .7, "chutando"), ("attack", .7, "chutando"), ("sleep", 1.6, "dormindo")])
CFG["croc"] = ("croc_far52", 10.0, (.5123, 1.0), [("walk", 2.28, "andando"), ("run", 1.6, "correndo"), ("idle", 8.0, "parado, abrindo a boca"), ("attack", .7, "mordendo"), ("attack", .7, "mordendo"), ("sleep", 1.6, "dormindo")])
CFG["komodo"] = ("komodo_far53", 11.5, (.3325, 1.0), [("walk", 2.1, "andando"), ("run", 1.68, "correndo"), ("idle", 8.0, "parado, mostrando a língua"), ("attack", .7, "mordendo"), ("attack", .7, "mordendo"), ("sleep", 1.6, "dormindo")])
CFG["tortoise"] = ("tortoise_far54", 9.0, (.5692, 1.0), [("walk", 2.22, "andando"), ("run", 1.44, "correndo"), ("idle", 10.0, "parada e pastando"), ("attack", .7, "bicando"), ("attack", .7, "bicando"), ("sleep", 1.6, "dormindo")])
CFG["owl"] = ("owl_far55", 7.0, (.2854, 1.0), [("walk", 1.68, "andando"), ("run", 1.6, "correndo"), ("idle", 8.0, "parada, olhando para trás"), ("attack", .7, "atacando com as garras"), ("attack", .7, "atacando com as garras"), ("sleep", 1.6, "dormindo")])
CFG["gecko"] = ("gecko_far56", 4.5, (.1882, 1.0), [("walk", 1.8, "andando"), ("run", 1.4, "correndo"), ("idle", 8.0, "parada, lambendo o olho"), ("attack", .7, "mordendo"), ("attack", .7, "mordendo"), ("sleep", 1.6, "dormindo")])
MOD = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in CFG else "trex"; CF = CFG[MOD]; NEW = importlib.import_module(MOD); OLD = importlib.import_module(CF[0]); SP = NEW.SP if hasattr(NEW, "SP") else "tyrannosaurus"
RES = Path(__file__).resolve().parent / "antes/assets"
OUT = shots.OUT; FN = lambda s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s)
AN = {"old": RES / f"animations/entity/{SP}.animation.json", "new": OUT.parent / f"assets/animations/entity/{SP}.animation.json"}
TX = {"old": RES / f"textures/entity/{SP}/male_forest.png", "new": OUT.parent / f"assets/textures/entity/{SP}/male_forest.png"}
KK = {"old": CF[2], "new": (getattr(NEW, "SCALE", 1.0), 1.0)}
NAME = {"old": "2.0.66 (atual)", "new": "NOVO"}


def load(w):
    if w == "new": return NEW.fit()[0]
    keep = D.Model.pack; D.Model.pack = kit67.PACK0
    try: return K.fit_ground(OLD.build, CF[1] or getattr(OLD, "HIP", K.HIP if hasattr(K, "HIP") else 36))[0]
    finally: D.Model.pack = keep


def label(im, t, s=26):
    d = ImageDraw.Draw(im); f = FN(s); b = d.textbbox((0, 0), t, font=f)
    d.rectangle((0, 0, b[2] + 24, s + 18), fill=(24, 24, 28)); d.text((12, 6), t, font=f, fill=(255, 255, 255)); return im


def frame(a):
    w, n, t, f = a; m = M.setdefault(w, None) or M.__setitem__(w, load(w)) or M[w]
    an = A.setdefault(w, None) or A.__setitem__(w, json.load(open(AN[w]))["animations"]) or A[w]
    k, z = KK[w]; a = an[f"animation.{SP}." + n]
    return shot(faces(m, *BA.pose_from_anim(a, t % a["animation_length"]), k / 16, z), Image.open(TX[w]), **small(dict(cam=[-10.5, -11.5, 4.0], target=[0, -.1, 2.25 if MOD == "trex" else 1.2 if MOD == "gecko" else 3.5 if MOD in ("galli", "ostrich", "ovi", "pachy", "brachio", "ptero", "dimor", "ostrich", "owl") else 2.9]), f * (.85 if MOD == "gecko" else 4.1 if MOD == "owl" else 1.5 if MOD == "tortoise" else 1.95 if MOD == "ostrich" else 1.8 if MOD == "ptero" else 1.45 if MOD == "dimor" else 1.22 if MOD in ("galli", "ostrich", "ovi", "pachy", "brachio", "ptero", "dimor", "ostrich") else 1)), lens=44 if MOD == "trex" else 40, res=(560, 380))
M, A = {}, {}


def ratio():
    """camera distances were set for the 12 block rex: shrink them to this animal"""
    b = NEW.fit()[0].bounds(); return (b[1][2] - b[0][2]) * KK["new"][0] / 16 / 12.3


def small(V, f): return {k: ([x * f for x in v] if k in ("cam", "target") else v * f if k == "ortho" else v) for k, v in V.items()}

REF = {}


def cams(m, k, w):
    """same cameras for both (framed on the new one), only the head shot follows each head"""
    if not REF: REF.update(views(NEW.fit()[0], KK["new"][0] / 16))
    own = views(m, k / 16)["head"]; h = REF["head"]; d = np.array(h["cam"]) - h["target"]
    return {"corpo_34": REF["q"], "corpo_lado": REF["side"], "cabeca": dict(cam=[float(x) for x in np.array(own["target"]) + d], target=[float(x) for x in own["target"]], lens=h["lens"]), "frente": REF["front"], "cima": REF["top"], "tras": REF["qb"]}


if __name__ == "__main__":
    f = ratio(); print("size ratio to the rex", round(f, 3))
    if sys.argv[2] == "stills":
        J = []
        for w in ("old", "new"):
            m = load(w)
            if MOD in ("tortoise", "gecko"):                                                 # cubes of the other shell are transparent: leave them out of the still
                for n in m.order: m.parts[n].cubes = [q for q in m.parts[n].cubes if not q.key.startswith(("vs_", "pf_", "vl_"))]
            print(w, sum(len(m.parts[n].cubes) for n in m.order), m.tex_w, m.tex_h)
            shutil.copy(TX[w], OUT / f"cmp_{MOD}_{w}.png")
            k, z = KK[w]; BA.export_obj(m, f"cmp_{MOD}_{w}.png", OUT / f"cmp_{MOD}_{w}.obj", {}, {}, k, z)
            J += [dict(obj=str(OUT / f"cmp_{MOD}_{w}.obj"), out=str(OUT / f"cmp_{MOD}_{w}_{v}.png"), res=[1000, 640], **{**V, **({} if V.get("ortho") else {"lens": V["lens"] * .93})}) for v, V in cams(m, k, w).items()]
        shots.render(J, 16, "cmp")
        for name, vs in (("comparacao_corpo", ("corpo_34", "corpo_lado")), ("comparacao_cabeca", ("cabeca",)), ("comparacao_frente", ("frente",)), ("comparacao_cima_tras", ("cima", "tras"))):
            S = Image.new("RGB", (2010, 650 * len(vs) - 10), (24, 24, 28))
            for r, v in enumerate(vs):
                for c, w in enumerate(("old", "new")): S.paste(label(Image.open(OUT / f"cmp_{MOD}_{w}_{v}.png").convert("RGB"), NAME[w]), (c * 1010, r * 650))
            S.save(OUT / f"{MOD}_{name}.png")
    else:
        fps = 12.5; SEQ = CF[3]
        F = [(n, i / fps, l) for n, T, l in SEQ for i in range(round(T * fps))]
        J = [(w, n, t, f) for w in ("old", "new") for n, t, _ in F]
        with Pool(5) as p: I = p.map(frame, J, 6)
        G = []
        for i, (n, t, l) in enumerate(F):
            S = Image.new("RGB", (1126, 380), (24, 24, 28)); S.paste(label(I[i], f"2.0.66: {l}", 20), (0, 0)); S.paste(label(I[i + len(F)], f"NOVO: {l}", 20), (566, 0)); G.append(S)
        pal = Image.new("RGB", (1126, 380 * 3)); [pal.paste(G[i], (0, 380 * k)) for k, i in enumerate((0, len(G) // 2, len(G) - 9))]; pal = pal.quantize(255)
        Q = [g.quantize(palette=pal, dither=Image.Dither.NONE) for g in G]
        Q[0].save(OUT / f"{MOD}_antes_depois.gif", save_all=True, append_images=Q[1:], duration=80, loop=0, optimize=False)
        C = Image.new("RGB", (1126 * 2, 380 * 3)); [C.paste(G[i], (k % 2 * 1126, k // 2 * 380)) for k, i in enumerate([len(G) * q // 13 for q in (1, 4, 6, 8, 10, 12)])]; C.save(OUT / f"{MOD}_gifcheck.png"); print(len(G))
