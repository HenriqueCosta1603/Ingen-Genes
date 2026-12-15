#!/usr/bin/env python3
"""InGen Genes 2.0.19 - data and placeholder art for the 2.0.19 content. Safe to re-run.
  * 6 new dinosaurs + 6 gene-donor animals: lang (pt_br + en_us), spawn-egg item models, entity loot tables,
    fossil_parts (dinosaurs), Field Guide plates (dinosaurs)
  * Gene Fragment item, DNA Purifier machine (textures, models, blockstate, loot, recipe)
  * biome tags used by the natural spawns (swamps, deserts)
Run after build_geo.py (the guide plates are cut from docs/previews/<species>_side.png).
    py -3 scripts/pipeline/assets_2_0_19.py
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lab_assets as L  # noqa: E402

ROOT = HERE.parent.parent
RES = ROOT / "common" / "src" / "main" / "resources"
ASSETS = RES / "assets" / "ingen_genes"
DATA = RES / "data" / "ingen_genes"
MOD = "ingen_genes"

DINOS = {
    "allosaurus": dict(
        pt="Alossauro", en="Allosaurus",
        info_pt="Jurássico Superior · Carnívoro", info_en="Late Jurassic · Carnivore",
        desc_pt="O grande predador da Formação Morrison: mais leve que o T. rex, crânio longo com um pequeno chifre "
                "na frente de cada olho e braços fortes com três garras.\n\nDNA: Floresta e Badlands.",
        desc_en="The top predator of the Morrison Formation: lighter than T. rex, with a long skull, a small horn in "
                "front of each eye and strong three-clawed arms.\n\nDNA: Forest and Badlands.",
        parts={"skull": 3, "jaw": 2, "tooth": 7, "spine": 5, "ribcage": 2, "pelvis": 2, "tail": 4, "forelimb": 2,
               "hindlimb": 4, "claw": 4, "skin_feather": 1, "egg": 1}),
    "baryonyx": dict(
        pt="Barionix", en="Baryonyx",
        info_pt="Cretáceo Inferior · Piscívoro", info_en="Early Cretaceous · Fish-eater",
        desc_pt="Espinossaurídeo inglês com focinho de crocodilo e uma garra enorme no polegar, usada para pescar. "
                "Escamas de peixe foram achadas no estômago do fóssil.\n\nDNA: Pântano (Formação Wessex). O osso é "
                "3x mais provável de ser dele.",
        desc_en="English spinosaurid with a crocodile-like snout and a huge thumb claw used for fishing. Fish scales "
                "were found in its stomach.\n\nDNA: Swamp (Wessex Fm.). Bone fossils are 3x more likely to be his.",
        parts={"skull": 2, "jaw": 2, "tooth": 6, "spine": 4, "ribcage": 3, "pelvis": 2, "tail": 3, "forelimb": 3,
               "hindlimb": 3, "claw": 6, "skin_feather": 1, "egg": 1}),
    "oviraptor": dict(
        pt="Oviraptor", en="Oviraptor",
        info_pt="Cretáceo Superior · Onívoro", info_en="Late Cretaceous · Omnivore",
        desc_pt="Bico sem dentes, crista alta e penas no corpo todo. Achado sobre os próprios ovos: chocava como as "
                "aves (o nome \"ladrão de ovos\" foi um engano).\n\nDNA: Deserto (Formação Djadokhta). O ovo fóssil "
                "é 3x mais provável de ser dele.",
        desc_en="Toothless beak, tall crest and feathers all over. Found sitting on its own eggs: it brooded like a "
                "bird (the name \"egg thief\" was a mistake).\n\nDNA: Desert (Djadokhta Fm.). Fossil eggs are 3x "
                "more likely to be his.",
        parts={"skull": 2, "jaw": 2, "spine": 4, "ribcage": 3, "pelvis": 2, "tail": 3, "forelimb": 3,
               "hindlimb": 3, "claw": 3, "skin_feather": 2, "egg": 6}),
    "iguanodon": dict(
        pt="Iguanodonte", en="Iguanodon",
        info_pt="Cretáceo Inferior · Herbívoro", info_en="Early Cretaceous · Herbivore",
        desc_pt="Um dos primeiros dinossauros descobertos. Anda em quatro patas, tem bico córneo e um espinho cônico "
                "no polegar para se defender.\n\nDNA: Floresta e Pântano (Bernissart, Wealden).",
        desc_en="One of the first dinosaurs ever described. Walks on four legs, has a horny beak and a conical thumb "
                "spike for defence.\n\nDNA: Forest and Swamp (Bernissart, Wealden).",
        parts={"skull": 2, "jaw": 2, "tooth": 5, "spine": 5, "ribcage": 3, "pelvis": 2, "tail": 4, "forelimb": 4,
               "hindlimb": 4, "claw": 2, "skin_feather": 1, "egg": 1}),
    "diplodocus": dict(
        pt="Diplódoco", en="Diplodocus",
        info_pt="Jurássico Superior · Herbívoro", info_en="Late Jurassic · Herbivore",
        desc_pt="Saurópode de 26 m com pescoço quase horizontal e cauda em chicote. Cabeça pequena com dentes em "
                "forma de pino para arrancar folhas.\n\nDNA: Floresta e Badlands (Formação Morrison).",
        desc_en="26 m sauropod with an almost horizontal neck and a whip tail. Small head with peg teeth for "
                "stripping leaves.\n\nDNA: Forest and Badlands (Morrison Fm.).",
        parts={"skull": 1, "jaw": 1, "tooth": 3, "spine": 8, "ribcage": 3, "pelvis": 2, "tail": 7, "forelimb": 3,
               "hindlimb": 4, "skin_feather": 1, "egg": 1}),
    "dimorphodon": dict(
        pt="Dimorfodonte", en="Dimorphodon",
        info_pt="Jurássico Inferior · Pterossauro", info_en="Early Jurassic · Pterosaur",
        desc_pt="Pterossauro pequeno de Lyme Regis, com cabeça grande e dois tipos de dentes. Asas curtas: aqui ele "
                "plana e pula entre as árvores.\n\nDNA: Pântano. O osso é 3x mais provável de ser dele.",
        desc_en="Small pterosaur from Lyme Regis with a big head and two kinds of teeth. Short wings: here it glides "
                "and hops between trees.\n\nDNA: Swamp. Bone fossils are 3x more likely to be his.",
        parts={"skull": 3, "jaw": 2, "tooth": 3, "spine": 4, "ribcage": 2, "pelvis": 1, "tail": 2, "forelimb": 5,
               "hindlimb": 1, "claw": 2, "skin_feather": 1, "egg": 1}),
}

ANIMALS = {
    "ostrich": dict(pt="Avestruz", en="Ostrich"),
    "crocodile": dict(pt="Crocodilo", en="Crocodile"),
    "komodo_dragon": dict(pt="Dragão-de-komodo", en="Komodo Dragon"),
    "giant_tortoise": dict(pt="Tartaruga-gigante", en="Giant Tortoise"),
    "owl": dict(pt="Coruja", en="Owl"),
    "gecko": dict(pt="Lagartixa", en="Gecko"),
}

LANG = {
    "pt_br": {
        "item.ingen_genes.gene_fragment": "Fragmento de Gene",
        "tooltip.ingen_genes.gene_fragment.empty": "Use a Seringa num animal de genes (avestruz, crocodilo, dragão-de-komodo, tartaruga-gigante, coruja, lagartixa).",
        "tooltip.ingen_genes.gene_fragment.animal": "De: %s",
        "tooltip.ingen_genes.gene_fragment.gene": "Gene: %s (%s)",
        "tooltip.ingen_genes.gene_fragment.purity": "Pureza: %s%%",
        "tooltip.ingen_genes.gene_fragment.step": "Unidor de Genes: completa este gene numa amostra com lacunas",
        "message.ingen_genes.syringe.fragment": "Fragmento de gene %s coletado de: %s",
        "tooltip.ingen_genes.donor_syringe.step": "Galinha, papagaio, tartaruga, sapo, axolote, vaca, porco, ovelha, cabra, cavalo, coelho, lobo, raposa, gato, jaguatirica. Animais de genes (avestruz, crocodilo, dragão-de-komodo, tartaruga-gigante, coruja, lagartixa) dão um Fragmento de Gene direto.",
        "gui.ingen_genes.gene_splicer.slot1": "Genes animais, Fragmento de Gene ou amostra da MESMA espécie",
        "gui.ingen_genes.gene_splicer.hint": "Fragmento de Gene: completa só o gene dele (precisa ter lacuna nesse gene); a raça é mantida. Mesma espécie: letras fiéis. Animais: aves combinam com terópodes, a tartaruga com os grandes herbívoros; pouca compatibilidade deixa letras estranhas (mutações).",
        "block.ingen_genes.dna_purifier": "Purificador de DNA",
        "tooltip.ingen_genes.dna_purifier": "Junta os genes de um DNA completo e tira as mutações acumuladas.",
        "tooltip.ingen_genes.dna_purifier.step": "Passo 5c: Amostra completa (sem lacunas) → amostra purificada",
        "gui.ingen_genes.dna_purifier.slot0": "Amostra de DNA completa (sem lacunas -)",
        "gui.ingen_genes.dna_purifier.slot1": "Amostra purificada",
        "gui.ingen_genes.dna_purifier.hint": "Mantém o valor de cada gene, a raça (130001/2/3) e a região. As letras de enchimento voltam às da espécie: letras estranhas zeradas, leitura 100%. O sexo não está no DNA (a temperatura da incubadora decide), então não muda.",
        "guide.ingen_genes.chapter.gene_animals": "Animais de Genes",
        "guide.ingen_genes.gene_animals.title": "Animais de Genes",
        "guide.ingen_genes.gene_animals.body": "Seis animais reais são fontes limpas de UM gene. A Seringa tira deles um Fragmento de Gene (12 letras).\n\nAvestruz: velocidade 130. Crocodilo: pele 120. Dragão-de-komodo: agressividade 110. Tartaruga-gigante: tamanho 100. Coruja: visão noturna 140. Lagartixa: regeneração 150.",
        "guide.ingen_genes.gene_animals_where.title": "Onde Encontrar",
        "guide.ingen_genes.gene_animals_where.body": "Avestruz: savana. Crocodilo: pântano e rios. Dragão-de-komodo: selva e savana. Tartaruga-gigante: praia e savana. Coruja: taiga e floresta. Lagartixa: selva e deserto.\n\nTêm macho e fêmea e a cor da região (floresta, deserto, ártico). Procriam com a comida certa.",
        "guide.ingen_genes.gene_complete.title": "Completar Genes",
        "guide.ingen_genes.gene_complete.body": "No Unidor: amostra com lacunas + Fragmento de Gene. Se o gene do fragmento tiver lacunas, todas são preenchidas.\n\nO códon do gene vem fiel; o resto segue a compatibilidade do animal com o grupo do dino. A raça (130001/2/3) é refeita pela região do fóssil.",
        "guide.ingen_genes.gene_purify.title": "Purificar Genes",
        "guide.ingen_genes.gene_purify.body": "Purificador de DNA: só aceita DNA completo (sem lacunas).\n\nCada gene mantém o valor, a raça e a região ficam; as letras de enchimento voltam às da espécie. Letras estranhas vão a zero: o ovo nasce sem mutações acumuladas. O sexo continua decidido pela incubadora.",
        "biome_hint.ingen_genes.none": "",
    },
    "en_us": {
        "item.ingen_genes.gene_fragment": "Gene Fragment",
        "tooltip.ingen_genes.gene_fragment.empty": "Use the Donor Syringe on a gene animal (ostrich, crocodile, komodo dragon, giant tortoise, owl, gecko).",
        "tooltip.ingen_genes.gene_fragment.animal": "From: %s",
        "tooltip.ingen_genes.gene_fragment.gene": "Gene: %s (%s)",
        "tooltip.ingen_genes.gene_fragment.purity": "Purity: %s%%",
        "tooltip.ingen_genes.gene_fragment.step": "Gene Splicer: completes this gene in a sample with gaps",
        "message.ingen_genes.syringe.fragment": "Took a %s gene fragment from: %s",
        "tooltip.ingen_genes.donor_syringe.step": "Chicken, parrot, turtle, frog, axolotl, cow, pig, sheep, goat, horse, rabbit, wolf, fox, cat, ocelot. Gene animals (ostrich, crocodile, komodo dragon, giant tortoise, owl, gecko) give a Gene Fragment right away.",
        "gui.ingen_genes.gene_splicer.slot1": "Animal genes, a Gene Fragment or a DNA sample of the SAME species",
        "gui.ingen_genes.gene_splicer.hint": "Gene Fragment: completes only its own gene (that gene must have gaps); the race is kept. Same species: faithful letters. Animals: birds fit theropods best, the turtle the big herbivores; poor matches leave foreign letters (mutations).",
        "block.ingen_genes.dna_purifier": "DNA Purifier",
        "tooltip.ingen_genes.dna_purifier": "Joins the genes of a complete strand and removes accumulated mutations.",
        "tooltip.ingen_genes.dna_purifier.step": "Step 5c: complete sample (no gaps) → purified sample",
        "gui.ingen_genes.dna_purifier.slot0": "Complete DNA sample (no gaps -)",
        "gui.ingen_genes.dna_purifier.slot1": "Purified sample",
        "gui.ingen_genes.dna_purifier.hint": "Keeps every gene value, the race (130001/2/3) and the region. Filler letters go back to the species: foreign letters reset to zero, 100% readable. Sex is not in the DNA (the incubator temperature decides it), so it does not change.",
        "guide.ingen_genes.chapter.gene_animals": "Gene Animals",
        "guide.ingen_genes.gene_animals.title": "Gene Animals",
        "guide.ingen_genes.gene_animals.body": "Six real animals are clean sources of ONE gene. The Syringe takes a Gene Fragment (12 letters) from them.\n\nOstrich: speed 130. Crocodile: skin 120. Komodo dragon: aggression 110. Giant tortoise: size 100. Owl: night vision 140. Gecko: regeneration 150.",
        "guide.ingen_genes.gene_animals_where.title": "Where to Find Them",
        "guide.ingen_genes.gene_animals_where.body": "Ostrich: savanna. Crocodile: swamps and rivers. Komodo dragon: jungle and savanna. Giant tortoise: beach and savanna. Owl: taiga and forest. Gecko: jungle and desert.\n\nThey come as male and female, coloured by region (forest, desert, arctic), and breed with the right food.",
        "guide.ingen_genes.gene_complete.title": "Completing Genes",
        "guide.ingen_genes.gene_complete.body": "In the Gene Splicer: sample with gaps + Gene Fragment. If the fragment's gene has gaps, all of them are filled.\n\nThe gene codon is copied faithfully; the rest follows the animal's match with the dinosaur's group. The race (130001/2/3) is rebuilt from the fossil's region.",
        "guide.ingen_genes.gene_purify.title": "Purifying Genes",
        "guide.ingen_genes.gene_purify.body": "DNA Purifier: only takes complete DNA (no gaps).\n\nEvery gene keeps its value, the race and region stay; filler letters go back to the species. Foreign letters reset to zero: the egg hatches without accumulated mutations. Sex is still decided by the incubator.",
        "biome_hint.ingen_genes.none": "",
    },
}


def wjson(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def lang():
    for code in ("pt_br", "en_us"):
        p = ASSETS / "lang" / f"{code}.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        k = "pt" if code == "pt_br" else "en"
        for sid, d in {**DINOS, **ANIMALS}.items():
            data[f"entity.{MOD}.{sid}"] = d[k]
            data[f"item.{MOD}.{sid}_spawn_egg"] = (f"Ovo de Spawn: {d['pt']}" if k == "pt" else f"{d['en']} Spawn Egg")
        for sid, d in DINOS.items():
            data[f"guide.{MOD}.species.{sid}.info"] = d[f"info_{k}"]
            data[f"guide.{MOD}.species.{sid}.desc"] = d[f"desc_{k}"]
        data.update({key: v for key, v in LANG[code].items() if not key.startswith("biome_hint")})
        wjson(p, data)


def loot(sid, hide, extra_bone=True):
    pools = [{"rolls": 1.0, "bonus_rolls": 0.0, "entries": [{"type": "minecraft:item", "name": hide,
              "functions": [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 0.0, "max": 2.0}},
                            {"function": "minecraft:enchanted_count_increase", "enchantment": "minecraft:looting",
                             "count": {"type": "minecraft:uniform", "min": 0.0, "max": 1.0}}]}]}]
    if extra_bone:
        pools.insert(0, {"rolls": 1.0, "bonus_rolls": 0.0, "entries": [{"type": "minecraft:item", "name": "minecraft:bone",
                         "functions": [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": 0.0, "max": 2.0}}]}]})
    wjson(DATA / "loot_table" / "entities" / f"{sid}.json",
          {"type": "minecraft:entity", "pools": pools, "random_sequence": f"{MOD}:entities/{sid}"})


def species_data():
    feathered = {"oviraptor", "ostrich", "owl"}
    for sid in list(DINOS) + list(ANIMALS):
        wjson(ASSETS / "models" / "item" / f"{sid}_spawn_egg.json", {"parent": "minecraft:item/template_spawn_egg"})
        hide = "minecraft:feather" if sid in feathered else "minecraft:leather"
        loot(sid, hide, extra_bone=sid in DINOS)
    for sid, d in DINOS.items():
        wjson(DATA / "fossil_parts" / f"{sid}.json",
              {"species": sid, "parts": {p: {"weight": w} for p, w in d["parts"].items()}})
    wjson(DATA / "tags" / "worldgen" / "biome" / "swamps.json",
          {"replace": False, "values": ["minecraft:swamp", "minecraft:mangrove_swamp"]})
    wjson(DATA / "tags" / "worldgen" / "biome" / "deserts.json",
          {"replace": False, "values": ["minecraft:desert"]})


# ------------------------------------------------------------------ placeholder art (lab_assets style)
def gene_fragment():
    im = L.cv()
    # a short double helix segment on a glass slide
    slide = (196, 226, 234)
    for y in range(4, 12):
        for x in range(2, 14):
            edge = x in (2, 13) or y in (4, 11)
            L.put(im, x, y, L.lit(slide, 0.55) if edge else slide, 255 if edge else 120)
    cols = [(90, 220, 140), (90, 140, 240), (240, 190, 60), (230, 80, 70)]
    import math
    for x in range(3, 13):
        a = 7.5 + 2.2 * math.sin((x - 3) * 0.7)
        b = 7.5 - 2.2 * math.sin((x - 3) * 0.7)
        L.put(im, x, int(round(a)), (40, 160, 90))
        L.put(im, x, int(round(b)), (40, 90, 170))
        if x % 2 == 0:
            for y in range(min(int(a), int(b)) + 1, max(int(a), int(b))):
                L.put(im, x, y, cols[x % 4])
    return im


def purifier_front():
    im = L.lab_machine_side()
    L.screen(im, 3, 2, 12, 9)
    # filter column with clean green drops
    for y in range(3, 9):
        for x in range(6, 10):
            L.put(im, x, y, (120, 220, 200) if (x + y) % 3 else (230, 255, 250))
    for x in range(4, 12, 2):
        L.put(im, x, 12, (60, 220, 160))
    for y in range(10, 14):
        L.put(im, 7, y, (90, 220, 140))
        L.put(im, 8, y, (90, 220, 140))
    return im


def machine_files():
    tex = ASSETS / "textures"
    (tex / "item").mkdir(parents=True, exist_ok=True)
    (tex / "block").mkdir(parents=True, exist_ok=True)
    gene_fragment().save(tex / "item" / "gene_fragment.png")
    purifier_front().save(tex / "block" / "dna_purifier_front.png")
    wjson(ASSETS / "models" / "item" / "gene_fragment.json",
          {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:item/gene_fragment"}})
    wjson(ASSETS / "models" / "block" / "dna_purifier.json",
          {"parent": "minecraft:block/orientable", "textures": {"front": f"{MOD}:block/dna_purifier_front",
                                                                 "side": f"{MOD}:block/lab_machine_side",
                                                                 "top": f"{MOD}:block/lab_machine_top"}})
    wjson(ASSETS / "models" / "item" / "dna_purifier.json", {"parent": f"{MOD}:block/dna_purifier"})
    wjson(ASSETS / "blockstates" / "dna_purifier.json", {"variants": {
        "facing=north": {"model": f"{MOD}:block/dna_purifier"},
        "facing=east": {"model": f"{MOD}:block/dna_purifier", "y": 90},
        "facing=south": {"model": f"{MOD}:block/dna_purifier", "y": 180},
        "facing=west": {"model": f"{MOD}:block/dna_purifier", "y": 270}}})
    wjson(DATA / "loot_table" / "blocks" / "dna_purifier.json", {
        "type": "minecraft:block",
        "pools": [{"bonus_rolls": 0.0, "rolls": 1.0, "entries": [{"type": "minecraft:item", "name": f"{MOD}:dna_purifier"}],
                   "conditions": [{"condition": "minecraft:survives_explosion"}]}],
        "random_sequence": f"{MOD}:blocks/dna_purifier"})
    wjson(DATA / "recipe" / "dna_purifier.json", {
        "type": "minecraft:crafting_shaped", "category": "misc",
        "pattern": ["IGI", "QBQ", "IRI"],
        "key": {"I": {"item": "minecraft:iron_ingot"}, "G": {"item": "minecraft:glass_pane"},
                "Q": {"item": "minecraft:quartz"}, "B": {"item": "minecraft:cauldron"}, "R": {"item": "minecraft:redstone"}},
        "result": {"id": f"{MOD}:dna_purifier", "count": 1}})


def plates():
    import guide_gui as GG
    out = ASSETS / "textures" / "gui" / "guide"
    for sid in DINOS:
        GG.plate(sid).save(out / f"{sid}.png")


if __name__ == "__main__":
    lang()
    species_data()
    machine_files()
    plates()
    print("2.0.19 data written:", ", ".join(list(DINOS) + list(ANIMALS)))
