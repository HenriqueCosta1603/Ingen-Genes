"""vivo.py <module>   finished living animal (gene donor) -> mod: geo, animations, textures (only its real races), .bbmodel, spawn egg, loot, names, DinoRenderDefs, build_geo.
Run skin/zfight/anim/qa first (of.sh); its row in lab/GeneAnimal.java is written by hand; then s26/gait_table57.py. No version change.
The module brings INFO: guide, egg = two colours, drops, pt, en."""
import importlib, json, re, shutil, sys
from kit67 import *
M = importlib.import_module(sys.argv[1]); sp, I = M.SP, M.INFO; m, _ = M.fit(); ROOT = PIPE.parents[1]; RES = ROOT / "common/src/main/resources"; A = RES / "assets/ingen_genes"; DATA = RES / "data/ingen_genes"
dump = lambda p, d: (p.parent.mkdir(parents=True, exist_ok=True), p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"))
for p in (f"geo/entity/{sp}.geo.json", f"animations/entity/{sp}.animation.json"): shutil.copy(HERE / "assets" / p, A / p)
T = [HERE / f"assets/textures/entity/{sp}/{'male' if s else 'female'}_{v}.png" for v, s in M.Coat.RAMP]; (A / f"textures/entity/{sp}").mkdir(exist_ok=True)
for t in T:
    shutil.copy(t, A / f"textures/entity/{sp}/{t.name}")
    for md in getattr(M, "MOODS", ()): (A / f"textures/entity/{sp}/{md}").mkdir(exist_ok=True); shutil.copy(t.parent / md / t.name, A / f"textures/entity/{sp}/{md}/{t.name}")
(ROOT / f"models_src/{sp}.bbmodel").write_text(json.dumps(G.bbmodel(m, A / f"textures/entity/{sp}/male_{I['guide']}.png"), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
dump(A / f"models/item/{sp}_spawn_egg.json", {"parent": "minecraft:item/template_spawn_egg"})
n = lambda a, b: {"type": "minecraft:uniform", "min": float(a), "max": float(b)}
dump(DATA / f"loot_table/entities/{sp}.json", {"type": "minecraft:entity", "pools": [{"rolls": 1.0, "bonus_rolls": 0.0, "entries": [{"type": "minecraft:item", "name": it, "functions": [
    {"function": "minecraft:set_count", "count": n(a, b)}, {"function": "minecraft:enchanted_count_increase", "enchantment": "minecraft:looting", "count": n(0, 1)}]}]} for it, a, b in I["drops"]], "random_sequence": f"ingen_genes:entities/{sp}"})
for lang, egg in (("pt_br", "Ovo de Spawn: {}"), ("en_us", "{} Spawn Egg")):
    p = A / f"lang/{lang}.json"; raw = p.read_bytes().decode("utf-8"); L = json.loads(raw); name = I[lang[:2]]; nl = "\r\n" if "\r\n" in raw else "\n"
    for k, t in {f"entity.ingen_genes.{sp}": name, f"item.ingen_genes.{sp}_spawn_egg": egg.format(name)}.items():
        line = f"  {json.dumps(k)}: {json.dumps(t, ensure_ascii=False)}"
        raw = re.sub(rf"^  {re.escape(json.dumps(k))}: .*?(,?)\r?$", lambda q: line + q[1], raw, count=1, flags=re.M) if k in L else re.sub(r"\s*\}\s*$", lambda q: f",{nl}{line}{nl}}}{nl}", raw)
    json.loads(raw); p.write_bytes(raw.encode("utf-8"))
p = ROOT / "common/src/main/java/com/ingen/ingengenes/client/model/DinoRenderDefs.java"; s = p.read_bytes().decode()
for k, v in (("SCALE", M.SCALE), ("SHADOW", m.shadow), ("STRETCH", 1.0)):
    row = f'{k}.put("{sp}", {v}F)'
    s = re.sub(rf'{k}\.put\("{sp}", [\d.]+F\)', row, s) if f'{k}.put("{sp}"' in s else s.replace("    }\n\n    private DinoRenderDefs", f"        {row};\n    }}\n\n    private DinoRenderDefs")
    assert row in s
p.write_bytes(s.encode())
p = ROOT / "common/src/main/java/com/ingen/ingengenes/registry/ModRegistries.java"; s = p.read_bytes().decode(); C = sp.upper(); a, b = I["egg"]
row = f'    public static final RegistrySupplier<Item> {C}_EGG = egg("{sp}", GENE_ANIMALS.get(GeneAnimal.{C}), 0x{a:06X}, 0x{b:06X});\n'
if f"{C}_EGG =" in s: s = re.sub(rf"    public static final RegistrySupplier<Item> {C}_EGG = .*\n", lambda q: row, s)
else:
    k = list(re.finditer(r"    public static final RegistrySupplier<Item> \w+ = egg\(\"\w+\", GENE_ANIMALS.*\n", s))[-1].end(); s = s[:k] + row + s[k:]
    k = [q for q in re.finditer(r"        InGenCatalog\.add\(InGenCatalog\.Category\.GENETICS, \w+_EGG\);\n", s)][-1].end(); s = s[:k] + f"        InGenCatalog.add(InGenCatalog.Category.GENETICS, {C}_EGG);\n" + s[k:]
p.write_bytes(s.encode())
print(sp, "in the mod, textures", len(T))
