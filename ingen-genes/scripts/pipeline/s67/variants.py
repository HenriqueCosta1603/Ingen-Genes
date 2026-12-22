"""py -3 variants.py <module>   six labelled variants, Blender light"""
import sys, importlib, shutil
from view import *
import shots
HERE = OUT.parent
from PIL import ImageDraw, ImageFont
if __name__ == "__main__":
    M = importlib.import_module(sys.argv[1]); m = M.fit()[0]; V = views(m)["q"]; V["cam"][2] *= .9; J = []; f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 26)
    A = [(s, v) for s in ("male", "female") for v in ("forest", "desert", "arctic") if (v, int(s == "male")) in M.Coat.RAMP]; nv = len(A) // 2
    for s, v in A:
        n = f"{M.SP}_{s}_{v}"; shutil.copy(HERE / f"assets/textures/entity/{M.SP}/{s}_{v}.png", OUT / f"{n}.png"); BA.export_obj(m, f"{n}.png", OUT / f"{n}.obj", {}, {}, 1.0, 1.0)
        J.append(dict(obj=str(OUT / f"{n}.obj"), out=str(OUT / f"{n}_r.png"), res=[740, 460], **{**V, "lens": 48}))
    shots.render(J, 12, "var"); S = Image.new("RGB", (740 * nv, 920)); L = {**dict(male="Macho", female="Fêmea", forest="floresta", desert="deserto", arctic="ártico"), **getattr(M, "LABEL", {})}
    for k, (s, v) in enumerate(A):
        i = Image.open(J[k]["out"]).convert("RGB"); ImageDraw.Draw(i).text((14, 10), f"{L[s]}, {L[v]}", font=f, fill=(20, 20, 24)); S.paste(i, (k % nv * 740, k // nv * 460))
    S.save(OUT / f"{M.SP}_variantes.png")
