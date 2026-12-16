"""One animal, one animation after the other, labelled, at real speed:  py -3 gif65.py species out.gif name[:seconds[:yaw]] ..."""
import json, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
import models61 as MM, far_kit as K, preview57 as V
DT = .07
PT = dict(walk="andar", run="correr", stalk="espreitar", attack="morder", leap="saltar", pin="prender a presa", eat="comer", drink="beber", idle="parado",
          sniff="farejar", alert="alerta", display="ameaçar", call="chamar", rest="descansar", sleep="dormir", play="brincar", headbutt="disputa", rub="carinho")


def one(a):
    sp, n, t, yaw = a
    m, _, _ = MM.load(sp)
    tex = Image.open(K.ASSETS / f"textures/entity/{sp}/male_forest.png").convert("RGBA")
    an = json.loads((K.ASSETS / f"animations/entity/{sp}.animation.json").read_text(encoding="utf-8"))["animations"][f"animation.{sp}.{n}"]
    z = 2 * min(560 / (m.bounds()[1][2] - m.bounds()[0][2]), 300 / m.bounds()[1][1])
    im = V.frame(m, tex, an, min(t, an["animation_length"]), 720, 420, z, yaw, 0, 10)
    ImageDraw.Draw(im).text((14, 10), PT[n], fill=0, font=ImageFont.truetype("arialbd.ttf", 26))
    return im


if __name__ == "__main__":
    sp, out = sys.argv[1:3]
    jobs = []
    for s in sys.argv[3:]:
        n, sec, yaw = (s.split(":") + ["", ""])[:3]
        a = json.loads((K.ASSETS / f"animations/entity/{sp}.animation.json").read_text(encoding="utf-8"))["animations"][f"animation.{sp}.{n}"]
        T = a["animation_length"]
        t0, sec = (float(x) for x in sec.split("-")) if "-" in sec else (0.0, float(sec or T))
        jobs += [(sp, n, (t0 + i * DT) % T if a.get("loop") else t0 + i * DT, float(yaw or -72)) for i in range(round((sec - t0) / DT))]
    with Pool(8) as p:
        fr = [f.quantize(96) for f in p.map(one, jobs, 4)]
    fr[0].save(out, save_all=True, append_images=fr[1:], duration=int(DT * 1000), loop=0)
    print(len(fr), "frames")
