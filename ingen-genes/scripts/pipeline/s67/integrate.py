"""py -3 integrate.py <module>   approved animal -> mod files (no version change). The 2.0.66 files stay in ./antes"""
import importlib, re, shutil, sys
from kit67 import *
M = importlib.import_module(sys.argv[1]); sp = M.SP; sc = getattr(M, "SCALE", 1.0); m, _ = M.fit()
ROOT = PIPE.parents[1]; A = ROOT / "common/src/main/resources/assets/ingen_genes"
assert (HERE / f"antes/assets/geo/entity/{sp}.geo.json").exists()
for p in (f"geo/entity/{sp}.geo.json", f"animations/entity/{sp}.animation.json"): shutil.copy(HERE / "assets" / p, A / p)
T = sorted((HERE / f"assets/textures/entity/{sp}").glob("*.png"))
assert {t.name for t in T} == {t.name for t in (HERE / f"antes/assets/textures/entity/{sp}").glob("*.png")}
for t in T: shutil.copy(t, A / f"textures/entity/{sp}/{t.name}")
p = ROOT / "common/src/main/java/com/ingen/ingengenes/client/model/DinoRenderDefs.java"; s = p.read_bytes().decode()
for k, v in (("SCALE", sc), ("SHADOW", m.shadow), ("STRETCH", 1.0)):
    s, n = re.subn(rf'{k}\.put\("{sp}", [\d.]+F\)', f'{k}.put("{sp}", {v}F)', s); assert n == 1
p.write_bytes(s.encode())
p = PIPE / "build_geo.py"; s = p.read_bytes().decode(); s, n = re.subn(rf'"{sp}": \([^)]*\)', f'"{sp}": ({sc}, {m.shadow}, 1.0)', s, count=1); assert n == 1; p.write_bytes(s.encode())
D67 = PIPE / "s67"; D67.mkdir(exist_ok=True)
for f in HERE.glob("*.py"): shutil.copy(f, D67 / f.name)
print(sp, "in the mod:", sc, m.shadow, "textures", len(T))
