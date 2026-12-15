#!/usr/bin/env python3
"""InGen Genes 2.0.11 - data for the 5 new species: lang (pt_br + en_us), spawn-egg item models,
entity loot tables and Field Guide plates. Safe to re-run (only adds/overwrites these keys and files).
Run after build_geo.py (the plates are cut from docs/previews/<species>_side.png)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent.parent
RES = ROOT / "common" / "src" / "main" / "resources"
ASSETS = RES / "assets" / "ingen_genes"
DATA = RES / "data" / "ingen_genes"
MOD = "ingen_genes"

FEATHERED = {"compsognathus", "microraptor"}

SPECIES = {
    "carnotaurus": dict(
        pt="Carnotauro", en="Carnotaurus",
        info_pt="Cretáceo Superior · Carnívoro", info_en="Late Cretaceous · Carnivore",
        desc_pt="Abelissaurídeo da Patagônia, com dois chifres grossos sobre os olhos e braços quase inúteis. "
                "Pernas longas: um dos grandes terópodes mais rápidos.\n\nDNA: Pele Fossilizada do Deserto "
                "(Formação La Colonia). A pele é 3x mais provável de ser dele.",
        desc_en="Abelisaurid from Patagonia with two thick horns above the eyes and almost useless arms. "
                "Long legs: one of the fastest large theropods.\n\nDNA: Fossil Skin from the Desert "
                "(La Colonia Fm.). Skin fossils are 3x more likely to be his."),
    "parasaurolophus": dict(
        pt="Parassaurolofo", en="Parasaurolophus",
        info_pt="Cretáceo Superior · Herbívoro", info_en="Late Cretaceous · Herbivore",
        desc_pt="Hadrossauro com bico de pato e uma crista oca de até 1,8 m, usada como trombeta para chamar o "
                "bando. Anda em quatro patas e corre em duas.\n\nDNA: Pele Fossilizada das Badlands.",
        desc_en="Duck-billed hadrosaur with a hollow crest up to 1.8 m long, used as a trumpet to call the herd. "
                "Walks on four legs and runs on two.\n\nDNA: Fossil Skin from the Badlands."),
    "pachycephalosaurus": dict(
        pt="Paquicefalossauro", en="Pachycephalosaurus",
        info_pt="Cretáceo Superior · Herbívoro", info_en="Late Cretaceous · Herbivore",
        desc_pt="Crânio em domo com até 25 cm de osso maciço, rodeado de pequenos cravos. Provavelmente usado em "
                "disputas de empurrão.\n\nDNA: Osso Fossilizado das Badlands (o domo é o fóssil mais comum dele).",
        desc_en="Dome-shaped skull with up to 25 cm of solid bone, ringed by small knobs. Probably used in "
                "shoving contests.\n\nDNA: Fossil Bone from the Badlands (the dome is its most common fossil)."),
    "compsognathus": dict(
        pt="Compsognato", en="Compsognathus",
        info_pt="Jurássico Superior · Carnívoro", info_en="Late Jurassic · Carnivore",
        desc_pt="Do tamanho de uma galinha, caçava lagartos nas ilhas de Solnhofen. Tinha penugem de filamentos "
                "como o primo Sinosauropteryx.\n\nDNA: Âmbar com Inseto da Floresta.",
        desc_en="Chicken-sized hunter of lizards on the Solnhofen islands, with a fuzz of filament feathers like "
                "its cousin Sinosauropteryx.\n\nDNA: Insect Amber from the Forest."),
    "microraptor": dict(
        pt="Microraptor", en="Microraptor",
        info_pt="Cretáceo Inferior · Carnívoro", info_en="Early Cretaceous · Carnivore",
        desc_pt="Dromeossaurídeo de quatro asas: penas de voo nos braços e nas pernas. A plumagem era preta "
                "iridescente. Plana em vez de cair.\n\nDNA: Pena Fossilizada do Pântano (Biota de Jehol).",
        desc_en="Four-winged dromaeosaur: flight feathers on arms and legs. Its plumage was iridescent black. "
                "It glides instead of falling.\n\nDNA: Fossil Feather from the Swamp (Jehol Biota)."),
}

GUIDE_PAGES = {
    "growth": dict(
        title_pt="Filhotes e Crescimento", title_en="Hatchlings and Growth",
        body_pt="Use um ovo de spawn num dinossauro adulto para criar um filhote da mesma raça.\n\n"
                "O filhote nasce com 30% do tamanho, cabeça maior e cresce sozinho: cerca de 1 dia "
                "no jogo para um raptor e 2 a 3 dias para os gigantes.",
        body_en="Use a spawn egg on an adult dinosaur to make a hatchling of the same race.\n\n"
                "Hatchlings start at 30% size with a bigger head and grow on their own: about 1 in-game "
                "day for a raptor and 2 to 3 days for the giants."),
    "behaviour": dict(
        title_pt="Comportamento", title_en="Behaviour",
        body_pt="À noite, se nada acontece, os dinossauros deitam e dormem. Acordam de manhã ou quando "
                "levam dano.\n\nPredadores e herbívoros armados revidam quando atacados. Gallimimus, "
                "Braquiossauro, Parassaurolofo e Compsognato fogem.",
        body_en="At night, when nothing is going on, dinosaurs lie down and sleep. They wake up at dawn or "
                "when hurt.\n\nPredators and armed herbivores fight back. Gallimimus, Brachiosaurus, "
                "Parasaurolophus and Compsognathus run away."),
}


def wjson(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def lang():
    for code in ("pt_br", "en_us"):
        p = ASSETS / "lang" / f"{code}.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        k = "pt" if code == "pt_br" else "en"
        for sid, d in SPECIES.items():
            data[f"entity.{MOD}.{sid}"] = d[k]
            data[f"item.{MOD}.{sid}_spawn_egg"] = (f"Ovo de Spawn: {d['pt']}" if k == "pt" else f"{d['en']} Spawn Egg")
            data[f"guide.{MOD}.species.{sid}.info"] = d[f"info_{k}"]
            data[f"guide.{MOD}.species.{sid}.desc"] = d[f"desc_{k}"]
        for pid, d in GUIDE_PAGES.items():
            data[f"guide.{MOD}.{pid}.title"] = d[f"title_{k}"]
            data[f"guide.{MOD}.{pid}.body"] = d[f"body_{k}"]
        wjson(p, data)


def items_and_loot():
    for sid in SPECIES:
        wjson(ASSETS / "models" / "item" / f"{sid}_spawn_egg.json", {"parent": "minecraft:item/template_spawn_egg"})
        hide = "minecraft:feather" if sid in FEATHERED else "minecraft:leather"
        wjson(DATA / "loot_table" / "entities" / f"{sid}.json", {
            "type": "minecraft:entity",
            "pools": [
                {"rolls": 1.0, "bonus_rolls": 0.0, "entries": [{"type": "minecraft:item", "name": "minecraft:bone",
                    "functions": [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 0.0, "max": 2.0}},
                                  {"function": "minecraft:enchanted_count_increase", "enchantment": "minecraft:looting",
                                   "count": {"type": "minecraft:uniform", "min": 0.0, "max": 1.0}}]}]},
                {"rolls": 1.0, "bonus_rolls": 0.0, "entries": [{"type": "minecraft:item", "name": hide,
                    "functions": [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 0.0, "max": 2.0}},
                                  {"function": "minecraft:enchanted_count_increase", "enchantment": "minecraft:looting",
                                   "count": {"type": "minecraft:uniform", "min": 0.0, "max": 1.0}}]}]},
                {"rolls": 1.0, "bonus_rolls": 0.0,
                 "conditions": [{"condition": "minecraft:killed_by_player"},
                                {"condition": "minecraft:random_chance_with_enchanted_bonus", "enchantment": "minecraft:looting",
                                 "unenchanted_chance": 0.05, "enchanted_chance": {"type": "minecraft:linear", "base": 0.07, "per_level_above_first": 0.02}}],
                 "entries": [{"type": "minecraft:item", "name": f"{MOD}:fossil_bone"}]},
            ],
            "random_sequence": f"{MOD}:entities/{sid}"})


def plates():
    import guide_gui as GG
    out = ASSETS / "textures" / "gui" / "guide"
    for sid in SPECIES:
        GG.plate(sid).save(out / f"{sid}.png")


if __name__ == "__main__":
    lang()
    items_and_loot()
    plates()
    print("2.0.11 species data written:", ", ".join(SPECIES))
