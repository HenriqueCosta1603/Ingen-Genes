"""novo.py <module>   finished animal -> mod: geo, animations, textures, .bbmodel, guide picture, spawn egg, loot, fossil parts, texts and
its entry in NewDinos.java. Run view/skin/anim/qa first (of.sh). Then s26/gait_table57.py for the walking speed. No version change.
The module brings INFO: pt/en = (name, "period · diet", description), java = the calls of NewDinos.dino, parts, regions, drops."""
import importlib, json, re, shutil, subprocess, sys
from view import *
from kit67 import *
from skin import mix
M = importlib.import_module(sys.argv[1]); sp, I = M.SP, M.INFO; m, _ = M.fit(); ROOT = PIPE.parents[1]; RES = ROOT / "common/src/main/resources"; A = RES / "assets/ingen_genes"; DATA = RES / "data/ingen_genes"
dump = lambda p, d: (p.parent.mkdir(parents=True, exist_ok=True), p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"))
for p in (f"geo/entity/{sp}.geo.json", f"animations/entity/{sp}.animation.json"): shutil.copy(HERE / "assets" / p, A / p)
T = sorted((HERE / f"assets/textures/entity/{sp}").glob("*.png")); assert len(T) == 6; (A / f"textures/entity/{sp}").mkdir(exist_ok=True)
for t in T: shutil.copy(t, A / f"textures/entity/{sp}/{t.name}")
if (HERE / f"assets/textures/entity/{sp}/blush").is_dir(): shutil.copytree(HERE / f"assets/textures/entity/{sp}/blush", A / f"textures/entity/{sp}/blush", dirs_exist_ok=True)
if (HERE / f"assets/textures/entity/{sp}/scar").is_dir(): shutil.copytree(HERE / f"assets/textures/entity/{sp}/scar", A / f"textures/entity/{sp}/scar", dirs_exist_ok=True)
if (HERE / f"assets/textures/entity/{sp}/dust").is_dir(): shutil.copytree(HERE / f"assets/textures/entity/{sp}/dust", A / f"textures/entity/{sp}/dust", dirs_exist_ok=True)
(ROOT / f"models_src/{sp}.bbmodel").write_text(json.dumps(G.bbmodel(m, A / f"textures/entity/{sp}/male_forest.png"), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
# guide picture, 112 x 64, side view over the same ground as the other pages
v = views(m)["side"]; v["ortho"] = max(v["ortho"] * 1.12, m.bounds()[1][1] / 16 * 2.06); big = shot(faces(m), Image.open(A / f"textures/entity/{sp}/male_{I.get('guide', 'forest')}.png"), **v, res=(896, 512), bg=(255, 0, 255), ground=False)
big = np.asarray(big.convert("RGB")).astype(float); solid = ~((big[..., 0] > 250) & (big[..., 1] < 5) & (big[..., 2] > 250)); g = np.zeros((64, 112, 4))
blk = lambda a: a.reshape(64, 8, 112, 8, *a.shape[2:]).swapaxes(1, 2).reshape(64, 112, 64, *a.shape[2:])
bs, bc = blk(solid), blk(big); on = bs.mean(2) > .42; foot = max(np.nonzero(on.any(1))[0]); shift = 53 - foot; yy = np.arange(64); rng = np.random.default_rng(7)
sky = [mix((200, 216, 200), (232, 224, 180), y / 47) if y < 48 else mix((134, 118, 74), (104, 88, 58), (y - 48) / 15) for y in yy]; pic = np.array(sky)[:, None, :].repeat(112, 1) + rng.integers(-3, 4, (64, 112, 1))
xs = np.nonzero(on.any(0))[0]; cx, rw = np.average(np.nonzero(on[foot - 6:foot + 1])[1]), (xs[-1] - xs[0]) * .36; X, Y = np.meshgrid(np.arange(112), yy); pic[((X - cx) / rw) ** 2 + ((Y - 54.5) / 3) ** 2 < 1] = (58, 48, 30)
for y, x in zip(*np.nonzero(on)):
    if 0 <= y + shift < 64: pic[y + shift, x] = bc[y, x][bs[y, x]].mean(0)
Image.fromarray(np.clip(pic, 0, 255).astype("uint8")).convert("RGBA").save(A / f"textures/gui/guide/{sp}.png")
dump(A / f"models/item/{sp}_spawn_egg.json", {"parent": "minecraft:item/template_spawn_egg"})
n = lambda a, b: {"type": "minecraft:uniform", "min": float(a), "max": float(b)}
dump(DATA / f"loot_table/entities/{sp}.json", {"type": "minecraft:entity", "pools": [{"rolls": 1.0, "bonus_rolls": 0.0, "entries": [{"type": "minecraft:item", "name": it, "functions": [
    {"function": "minecraft:set_count", "count": n(a, b)}, {"function": "minecraft:enchanted_count_increase", "enchantment": "minecraft:looting", "count": n(0, 1)}]}]} for it, a, b in I["drops"]], "random_sequence": f"ingen_genes:entities/{sp}"})
dump(DATA / f"fossil_parts/{sp}.json", {"species": sp, "regions": I["regions"], "parts": {k: {"weight": w} for k, w in I["parts"].items()}})
for lang, egg in (("pt_br", "Ovo de Spawn: {}"), ("en_us", "{} Spawn Egg")):
    p = A / f"lang/{lang}.json"; raw = p.read_bytes().decode("utf-8"); L = json.loads(raw); name, info, desc = I[lang[:2]]; new = {f"entity.ingen_genes.{sp}": name, f"item.ingen_genes.{sp}_spawn_egg": egg.format(name), f"guide.ingen_genes.species.{sp}.info": info, f"guide.ingen_genes.species.{sp}.desc": desc}
    nl = "\r\n" if "\r\n" in raw else "\n"
    for k, t in new.items():                                    # touches only its own lines
        line = f"  {json.dumps(k)}: {json.dumps(t, ensure_ascii=False)}"
        raw = re.sub(rf"^  {re.escape(json.dumps(k))}: .*?(,?)\r?$", lambda q: line + q[1], raw, count=1, flags=re.M) if k in L else re.sub(r"\s*\}\s*$", lambda q: f",{nl}{line}{nl}}}{nl}", raw)
    assert json.loads(raw) == {**L, **new}; p.write_bytes(raw.encode("utf-8"))
p = ROOT / "common/src/main/java/com/ingen/ingengenes/entity/NewDinos.java"; s = p.read_bytes().decode("utf-8")
row = f'        dino("{sp}", Clade.{I["clade"]})\n' + "\n".join(f"                .{c}" for c in [*I["java"], f"render({M.SCALE}F, {m.shadow}F)"]) + ";\n"
s = re.sub(rf'        dino\("{sp}".*?;\n', lambda q: row, s, flags=re.S) if f'dino("{sp}"' in s else s.replace("        // </new dinos>", row + "        // </new dinos>"); p.write_bytes(s.encode("utf-8"))
print(sp, "in the mod;", len(re.findall(r"^        dino\(", s, re.M)), "new species")
