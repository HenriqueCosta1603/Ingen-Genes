"""py -3 guide_plate.py <module>...   the species picture of the field guide (112 x 64), drawn from the current model and its texture.
Run it again whenever a model or a texture changes: the guide shows these pictures, not the live model."""
import importlib, sys
from view import *
from kit67 import *
from skin import mix
A = PIPE.parents[1] / "common/src/main/resources/assets/ingen_genes"


def plate(m, sp, variant="forest"):
    v = views(m)["side"]; v["ortho"] = max(v["ortho"] * 1.12, m.bounds()[1][1] / 16 * 2.06)
    big = shot(faces(m), Image.open(A / f"textures/entity/{sp}/male_{variant}.png"), **v, res=(896, 512), bg=(255, 0, 255), ground=False)
    big = np.asarray(big.convert("RGB")).astype(float); solid = ~((big[..., 0] > 250) & (big[..., 1] < 5) & (big[..., 2] > 250))
    blk = lambda a: a.reshape(64, 8, 112, 8, *a.shape[2:]).swapaxes(1, 2).reshape(64, 112, 64, *a.shape[2:])
    bs, bc = blk(solid), blk(big); on = bs.mean(2) > .42; foot = max(np.nonzero(on.any(1))[0]); shift = 53 - foot; yy = np.arange(64); rng = np.random.default_rng(7)
    sky = [mix((200, 216, 200), (232, 224, 180), y / 47) if y < 48 else mix((134, 118, 74), (104, 88, 58), (y - 48) / 15) for y in yy]
    pic = np.array(sky)[:, None, :].repeat(112, 1) + rng.integers(-3, 4, (64, 112, 1))
    xs = np.nonzero(on.any(0))[0]; cx, rw = np.average(np.nonzero(on[foot - 6:foot + 1])[1]), (xs[-1] - xs[0]) * .36
    X, Y = np.meshgrid(np.arange(112), yy); pic[((X - cx) / rw) ** 2 + ((Y - 54.5) / 3) ** 2 < 1] = (58, 48, 30)
    for y, x in zip(*np.nonzero(on)):
        if 0 <= y + shift < 64: pic[y + shift, x] = bc[y, x][bs[y, x]].mean(0)
    Image.fromarray(np.clip(pic, 0, 255).astype("uint8")).convert("RGBA").save(A / f"textures/gui/guide/{sp}.png")


if __name__ == "__main__":
    for name in sys.argv[1:]:
        M = importlib.import_module(name); plate(M.fit()[0], M.SP, getattr(M, "INFO", {}).get("guide", "forest")); print(M.SP)
