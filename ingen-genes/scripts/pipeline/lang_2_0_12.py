"""InGen Genes 2.0.12 - adds / updates the lang keys of the 2.0.12 content in en_us.json and pt_br.json.

    py -3 scripts/pipeline/lang_2_0_12.py

Existing keys keep their position (values are updated in place); new keys are appended at the end.
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LANG = os.path.join(ROOT, "common", "src", "main", "resources", "assets", "ingen_genes", "lang")

# key: (en_us, pt_br)
KEYS = {
    # ---------------------------------------------------------------- stage 3: incubation
    "block.ingen_genes.incubator_small": ("Incubator (S)", "Incubadora (P)"),
    "block.ingen_genes.incubator_medium": ("Incubator (M)", "Incubadora (M)"),
    "block.ingen_genes.incubator_large": ("Incubator (L)", "Incubadora (G)"),
    "block.ingen_genes.embryo_calcifier": ("Embryo Calcifier", "Calcificador de Embriões"),
    "tooltip.ingen_genes.incubator_small": ("Two blocks tall. Hatches small eggs.", "Ocupa 2 blocos. Choca ovos pequenos."),
    "tooltip.ingen_genes.incubator_small.step": ("Eggs: small (raptors, compsognathus, microraptor, pteranodon)",
                                                 "Ovos: pequenos (raptores, compsognato, microraptor, pteranodonte)"),
    "tooltip.ingen_genes.incubator_medium": ("Two blocks tall. Hatches small and medium eggs.", "Ocupa 2 blocos. Choca ovos pequenos e médios."),
    "tooltip.ingen_genes.incubator_medium.step": ("Eggs: up to medium (gallimimus, dilophosaurus, carnotaurus...)",
                                                  "Ovos: até médios (galimimo, dilofossauro, carnotauro...)"),
    "tooltip.ingen_genes.incubator_large": ("Two blocks tall. Hatches any egg.", "Ocupa 2 blocos. Choca qualquer ovo."),
    "tooltip.ingen_genes.incubator_large.step": ("Eggs: any size (T. rex, triceratops, brachiosaurus...)",
                                                 "Ovos: qualquer tamanho (T. rex, tricerátops, braquiossauro...)"),
    "tooltip.ingen_genes.embryo_calcifier": ("Puts dinosaur DNA into an egg and grows a shell.", "Coloca o DNA de dinossauro num ovo e forma a casca."),
    "tooltip.ingen_genes.embryo_calcifier.step": ("Step 6: DNA sample (50%+ readable) + egg → dinosaur egg",
                                                  "Passo 6: Amostra de DNA (50%+ legível) + ovo → ovo de dinossauro"),
    "gui.ingen_genes.embryo_calcifier.slot0": ("Sequenced DNA sample, 50% readable or more", "Amostra de DNA sequenciada, 50% legível ou mais"),
    "gui.ingen_genes.embryo_calcifier.slot1": ("Chicken egg", "Ovo de galinha"),
    "gui.ingen_genes.embryo_calcifier.hint": ("Gaps still open are guessed at random: each guess is a mutation. Fill them in the Gene Splicer first.",
                                              "Lacunas ainda abertas são chutadas ao acaso: cada chute é uma mutação. Preencha antes no Unidor de Genes."),
    "item.ingen_genes.dino_egg_small": ("Small Dinosaur Egg", "Ovo de Dinossauro Pequeno"),
    "item.ingen_genes.dino_egg_medium": ("Medium Dinosaur Egg", "Ovo de Dinossauro Médio"),
    "item.ingen_genes.dino_egg_large": ("Large Dinosaur Egg", "Ovo de Dinossauro Grande"),
    "item.ingen_genes.dino_egg.of": ("%s Egg", "Ovo de %s"),
    "tooltip.ingen_genes.dino_egg.size.p": ("Small egg: incubator P, M or G", "Ovo pequeno: incubadora P, M ou G"),
    "tooltip.ingen_genes.dino_egg.size.m": ("Medium egg: incubator M or G", "Ovo médio: incubadora M ou G"),
    "tooltip.ingen_genes.dino_egg.size.g": ("Large egg: incubator G only", "Ovo grande: só incubadora G"),
    "tooltip.ingen_genes.dino_egg.empty": ("No embryo. Made in the Embryo Calcifier or laid by a female.",
                                           "Sem embrião. Feito no Calcificador de Embriões ou posto por uma fêmea."),
    "tooltip.ingen_genes.dino_egg.temperature": ("Ideal temperature: %s °C", "Temperatura ideal: %s °C"),
    "tooltip.ingen_genes.dino_egg.time": ("Hatches in about %s min", "Choca em cerca de %s min"),
    "tooltip.ingen_genes.dino_egg.mutation": ("Visible mutation: %s", "Mutação visível: %s"),
    "tooltip.ingen_genes.dino_egg.changed": ("%s letter(s) changed by mutation", "%s letra(s) mudada(s) por mutação"),
    "tooltip.ingen_genes.dino_egg.repaired": ("Damaged genome: a default one will be used", "Genoma danificado: um padrão será usado"),
    "tooltip.ingen_genes.dino_egg.lab": ("Made in the lab (no parents)", "Feito no laboratório (sem pais)"),
    "tooltip.ingen_genes.dino_egg.mother": ("Mother: %s", "Mãe: %s"),
    "tooltip.ingen_genes.dino_egg.father": ("Father: %s", "Pai: %s"),
    "tooltip.ingen_genes.dino_egg.generation": ("Generation %s", "Geração %s"),
    "gui.ingen_genes.incubator.slot.p": ("Small dinosaur egg", "Ovo de dinossauro pequeno"),
    "gui.ingen_genes.incubator.slot.m": ("Small or medium dinosaur egg", "Ovo de dinossauro pequeno ou médio"),
    "gui.ingen_genes.incubator.slot.g": ("Any dinosaur egg", "Qualquer ovo de dinossauro"),
    "gui.ingen_genes.incubator.temperature": ("Now: %s", "Agora: %s"),
    "gui.ingen_genes.incubator.target": ("Target: %s", "Alvo: %s"),
    "gui.ingen_genes.incubator.sex_hint": ("Warmer than ideal: more males. Cooler: more females.",
                                           "Mais quente que o ideal: mais machos. Mais frio: mais fêmeas."),
    # ---------------------------------------------------------------- stage 4: breeding / mutations
    "mutation.ingen_genes.none": ("None", "Nenhuma"),
    "mutation.ingen_genes.melanistic": ("Melanistic (dark)", "Melânico (escuro)"),
    "mutation.ingen_genes.erythristic": ("Erythristic (reddish)", "Eritrístico (avermelhado)"),
    "mutation.ingen_genes.xanthic": ("Xanthic (yellowish)", "Xântico (amarelado)"),
    "mutation.ingen_genes.hypomelanistic": ("Hypomelanistic (pale)", "Hipomelânico (pálido)"),
    "mutation.ingen_genes.gigantism": ("Gigantism", "Gigantismo"),
    "mutation.ingen_genes.dwarfism": ("Dwarfism", "Nanismo"),
    "gui.ingen_genes.dino_info.title": ("Field record", "Ficha de campo"),
    "gui.ingen_genes.dino_info.sex": ("Sex: %s", "Sexo: %s"),
    "gui.ingen_genes.dino_info.male": ("male ♂", "macho ♂"),
    "gui.ingen_genes.dino_info.female": ("female ♀", "fêmea ♀"),
    "gui.ingen_genes.dino_info.race": ("Race: %s", "Raça: %s"),
    "gui.ingen_genes.dino_info.age": ("Growth: %s%%", "Crescimento: %s%%"),
    "gui.ingen_genes.dino_info.mutation": ("Mutation: %s", "Mutação: %s"),
    "gui.ingen_genes.dino_info.genes": ("Genes", "Genes"),
    "gui.ingen_genes.dino_info.parents": ("Parents", "Pais"),
    "gui.ingen_genes.dino_info.wild": ("Wild or made in the lab: no known parents.", "Selvagem ou feito no laboratório: sem pais conhecidos."),
    "gui.ingen_genes.dino_info.mother": ("Mother %s", "Mãe %s"),
    "gui.ingen_genes.dino_info.father": ("Father %s", "Pai %s"),
    "gui.ingen_genes.dino_info.generation": ("Generation %s", "Geração %s"),
    "gui.ingen_genes.dino_info.legend": ("Bars: value 5-100. Child / mother / father.", "Barras: valor 5-100. Filhote / mãe / pai."),
    "race.ingen_genes.forest": ("Forest (130001)", "Floresta (130001)"),
    "race.ingen_genes.desert": ("Desert (130002)", "Deserto (130002)"),
    "race.ingen_genes.arctic": ("Arctic (130003)", "Ártico (130003)"),
    "gene.ingen_genes.100": ("Size", "Tamanho"),
    "gene.ingen_genes.110": ("Aggression", "Agressividade"),
    "gene.ingen_genes.120": ("Skin/feathers", "Pele/penas"),
    "gene.ingen_genes.130": ("Speed/race", "Velocidade/raça"),
    "gene.ingen_genes.140": ("Night vision", "Visão noturna"),
    "gene.ingen_genes.150": ("Regeneration", "Regeneração"),
    "tooltip.ingen_genes.ingen_field_guide.dino": ("Right-click a dinosaur to open its record (genes and parents).",
                                                   "Clique com o direito num dinossauro para ver a ficha (genes e pais)."),
    # ---------------------------------------------------------------- guide chapters
    "guide.ingen_genes.chapter.incubation": ("Incubation", "Incubação"),
    "guide.ingen_genes.chapter.breeding": ("Breeding and Heredity", "Reprodução e Herança"),
    "guide.ingen_genes.scale.title": ("Real Scale", "Escala Real"),
    "guide.ingen_genes.scale.body": (
        "1 block = 1 metre, Steve = 1.8 m. Adult height / length:\n"
        "Velociraptor 0.6 / 2\nDeinonychus 1.1 / 3.4\nGallimimus 2.2 / 6\nDilophosaurus 2.2 / 7\nT. rex 4 / 12.3\n"
        "Spinosaurus 4.5 / 15\nTriceratops 3 / 9\nBrachiosaurus 12 / 22",
        "1 bloco = 1 metro, Steve = 1,8 m. Altura / comprimento adulto:\n"
        "Velociraptor 0,6 / 2\nDeinonico 1,1 / 3,4\nGalimimo 2,2 / 6\nDilofossauro 2,2 / 7\nT. rex 4 / 12,3\n"
        "Espinossauro 4,5 / 15\nTricerátops 3 / 9\nBraquiossauro 12 / 22"),
    "guide.ingen_genes.scale2.title": ("Real Scale (2)", "Escala Real (2)"),
    "guide.ingen_genes.scale2.body": (
        "Stegosaurus 4 / 9\nAnkylosaurus 1.7 / 7\nPteranodon 1.8, 6 m wings\nCarnotaurus 3 / 8\nParasaurolophus 3.6 / 9.5\n"
        "Pachycephalosaurus 1.8 / 4.5\nCompsognathus 0.3 / 1\nMicroraptor 0.3 / 0.8\n\nHatchlings start at their real hatching size.",
        "Estegossauro 4 / 9\nAnquilossauro 1,7 / 7\nPteranodonte 1,8, asas de 6 m\nCarnotauro 3 / 8\nParassaurolofo 3,6 / 9,5\n"
        "Paquicefalossauro 1,8 / 4,5\nCompsognato 0,3 / 1\nMicroraptor 0,3 / 0,8\n\nFilhotes nascem do tamanho real de quando saem do ovo."),
    "guide.ingen_genes.calcifier.title": ("Embryo Calcifier", "Calcificador de Embriões"),
    "guide.ingen_genes.calcifier.body": (
        "Last lab step. A DNA sample at least 50% readable + a chicken egg = a fertile dinosaur egg.\n\n"
        "Gaps still open are guessed at random, and every guess is a mutation. Fill them first in the Gene Splicer with animal DNA.",
        "Último passo do laboratório. Amostra de DNA com 50% ou mais legível + ovo de galinha = ovo de dinossauro fértil.\n\n"
        "Lacunas ainda abertas são chutadas ao acaso, e cada chute é uma mutação. Preencha antes no Unidor de Genes com DNA animal."),
    "guide.ingen_genes.incubators.title": ("Incubators P, M, G", "Incubadoras P, M, G"),
    "guide.ingen_genes.incubators.body": (
        "Two blocks tall: cabinet and glass hood. Three eggs each.\n\n"
        "P: small eggs (raptors, compy, microraptor, pteranodon).\nM: up to medium.\nG: any egg (T. rex, sauropods...).\n\n"
        "A large egg does not fit a P.",
        "Ocupam 2 blocos: armário e cúpula de vidro. Três ovos cada.\n\n"
        "P: ovos pequenos (raptores, compsognato, microraptor, pteranodonte).\nM: até médios.\nG: qualquer ovo (T. rex, saurópodes...).\n\n"
        "Ovo grande não cabe na P."),
    "guide.ingen_genes.temperature.title": ("Temperature and Sex", "Temperatura e Sexo"),
    "guide.ingen_genes.temperature.body": (
        "Set the target with the buttons. Ideal: theropods 36.5 °C, pterosaurs 34, ornithischians 33, sauropods 31.\n\n"
        "Within 1 °C: full speed. Within 3 °C: half. Further: stops.\n\n"
        "Like crocodiles, warmer eggs give more males, cooler eggs more females.",
        "Ajuste o alvo nos botões. Ideal: terópodes 36,5 °C, pterossauros 34, ornitísquios 33, saurópodes 31.\n\n"
        "Até 1 °C de diferença: velocidade total. Até 3 °C: metade. Mais que isso: para.\n\n"
        "Como nos crocodilos, ovo mais quente dá mais machos, mais frio dá mais fêmeas."),
    "guide.ingen_genes.breeding.title": ("Courtship and Eggs", "Cortejo e Ovos"),
    "guide.ingen_genes.breeding.body": (
        "Feed an adult male and an adult female of the same species: meat for predators, fish for the spinosaurus, plants for herbivores.\n\n"
        "They find each other and court for a few seconds. The female lays an egg with both parents' DNA. Then they rest 5 minutes.\n\n"
        "Feeding a hatchling makes it grow 10%.",
        "Alimente um macho e uma fêmea adultos da mesma espécie: carne para predadores, peixe para o espinossauro, plantas para herbívoros.\n\n"
        "Eles se encontram e fazem o cortejo por alguns segundos. A fêmea põe um ovo com o DNA dos dois. Depois descansam 5 minutos.\n\n"
        "Alimentar um filhote faz ele crescer 10%."),
    "guide.ingen_genes.heredity.title": ("Heredity", "Herança"),
    "guide.ingen_genes.heredity.body": (
        "Each gene comes whole from the mother or the father.\n\n"
        "Dominance: the stronger gene wins 65% of the time; for race, forest beats desert, which beats arctic.\n\n"
        "15% of genes recombine: part from each parent.\n\n"
        "Size and speed genes change the body.",
        "Cada gene vem inteiro da mãe ou do pai.\n\n"
        "Dominância: o gene mais forte vence 65% das vezes; na raça, floresta vence deserto, que vence ártico.\n\n"
        "15% dos genes recombinam: um pedaço de cada pai.\n\n"
        "Os genes de tamanho e velocidade mudam o corpo."),
    "guide.ingen_genes.mutations.title": ("Mutations", "Mutações"),
    "guide.ingen_genes.mutations.body": (
        "10% of hatchlings get one changed letter (the race never breaks).\n\n"
        "2% get a visible mutation: melanistic, erythristic, xanthic, pale, gigantism or dwarfism. "
        "A parent passes it on 25% of the time, both parents 75%.\n\n"
        "Aggression 80+ makes a predator hunt players.",
        "10% dos filhotes têm uma letra trocada (a raça nunca quebra).\n\n"
        "2% ganham uma mutação visível: melânico, eritrístico, xântico, pálido, gigantismo ou nanismo. "
        "Um pai passa ela 25% das vezes, os dois pais 75%.\n\n"
        "Agressividade 80+ faz o predador caçar jogadores."),
    "guide.ingen_genes.lineage.title": ("Family Records", "Ficha e Família"),
    "guide.ingen_genes.lineage.body": (
        "Right-click a dinosaur with this guide to open its record: sex, race, growth, mutation, the six genes and its parents.\n\n"
        "Each bar shows the child's gene next to the mother's and the father's.\n\nEgg tooltips also show the parents.",
        "Clique com o direito num dinossauro com este guia para abrir a ficha: sexo, raça, crescimento, mutação, os seis genes e os pais.\n\n"
        "Cada barra mostra o gene do filhote ao lado do da mãe e do pai.\n\nO tooltip do ovo também mostra os pais."),
    # ---------------------------------------------------------------- stage 5: animal genes
    "block.ingen_genes.gene_splicer": ("Gene Splicer", "Unidor de Genes"),
    "tooltip.ingen_genes.gene_splicer": ("Fills gaps in dinosaur DNA with animal genes.", "Preenche lacunas do DNA de dinossauro com genes de animais."),
    "tooltip.ingen_genes.gene_splicer.step": ("Step 5b: DNA sample with gaps + animal genes → completed sample",
                                              "Passo 5b: Amostra com lacunas + genes de animal → amostra completada"),
    "gui.ingen_genes.gene_splicer.slot0": ("Dinosaur DNA sample with gaps (-)", "Amostra de DNA de dinossauro com lacunas (-)"),
    "gui.ingen_genes.gene_splicer.slot1": ("Sequenced animal genes", "Genes de animal sequenciados"),
    "gui.ingen_genes.gene_splicer.hint": ("Birds fit theropods best, the turtle fits the big herbivores. Poor matches leave foreign letters (mutations).",
                                          "Aves combinam mais com terópodes, a tartaruga com os grandes herbívoros. Pouca compatibilidade deixa letras estranhas (mutações)."),
    "tooltip.ingen_genes.donor_syringe": ("Right-click a living animal to take a sample.", "Clique com o direito num animal vivo para coletar uma amostra."),
    "tooltip.ingen_genes.donor_syringe.step": ("Chicken, parrot, turtle, frog, axolotl, cow, pig, sheep, goat, horse, rabbit, wolf, fox, cat, ocelot",
                                               "Galinha, papagaio, tartaruga, sapo, axolote, vaca, porco, ovelha, cabra, cavalo, coelho, lobo, raposa, gato, jaguatirica"),
    "message.ingen_genes.syringe.no_donor": ("The lab has no use for this DNA.", "O DNA deste animal não serve para o laboratório."),
    "message.ingen_genes.syringe.taken": ("Collected %s from: %s", "Coletou %s de: %s"),
    "item.ingen_genes.animal_sample": ("Animal Sample", "Amostra Animal"),
    "item.ingen_genes.animal_dna": ("Animal DNA", "DNA Animal"),
    "item.ingen_genes.animal_genes": ("Animal Genes", "Genes de Animal"),
    "item.ingen_genes.animal_sample.of": ("Animal Sample (%s)", "Amostra Animal (%s)"),
    "item.ingen_genes.animal_dna.of": ("Animal DNA (%s)", "DNA Animal (%s)"),
    "item.ingen_genes.animal_genes.of": ("Animal Genes (%s)", "Genes de Animal (%s)"),
    "tooltip.ingen_genes.animal_sample": ("Extract it in the DNA Extractor with an empty vial.", "Extraia no Extrator de DNA com um frasco vazio."),
    "tooltip.ingen_genes.animal_dna": ("Read it in the DNA Sequencer.", "Leia no Sequenciador de DNA."),
    "tooltip.ingen_genes.animal_genes": ("Use it in the Gene Splicer to fill dinosaur DNA gaps.", "Use no Unidor de Genes para preencher lacunas do DNA de dinossauro."),
    "tooltip.ingen_genes.animal.no_data": ("No animal recorded.", "Nenhum animal registrado."),
    "tooltip.ingen_genes.animal.kind": ("%s · %s", "%s · %s"),
    "tooltip.ingen_genes.animal.purity": ("Purity: %s%%", "Pureza: %s%%"),
    "tooltip.ingen_genes.animal.gene": ("Signature gene: %s %s", "Gene marcante: %s %s"),
    "tooltip.ingen_genes.animal.fill": ("Fills about %s%% of the gaps per use", "Preenche cerca de %s%% das lacunas por uso"),
    "tooltip.ingen_genes.animal.compat": ("%s: %s%% compatible", "%s: %s%% compatível"),
    "tooltip.ingen_genes.sample.donors": ("Filled with:", "Preenchido com:"),
    "tooltip.ingen_genes.sample.foreign": ("Foreign letters:", "Letras estranhas:"),
    "clade.ingen_genes.theropod": ("Theropods", "Terópodes"),
    "clade.ingen_genes.ornithischian": ("Ornithischians", "Ornitísquios"),
    "clade.ingen_genes.sauropod": ("Sauropods", "Saurópodes"),
    "clade.ingen_genes.pterosaur": ("Pterosaurs", "Pterossauros"),
    "animal_class.ingen_genes.bird": ("Bird", "Ave"),
    "animal_class.ingen_genes.reptile": ("Reptile", "Réptil"),
    "animal_class.ingen_genes.amphibian": ("Amphibian", "Anfíbio"),
    "animal_class.ingen_genes.mammal": ("Mammal", "Mamífero"),
    "sample_kind.ingen_genes.feather": ("feather", "pena"),
    "sample_kind.ingen_genes.blood": ("blood", "sangue"),
    "sample_kind.ingen_genes.skin": ("skin", "pele"),
    "sample_kind.ingen_genes.wool": ("wool", "lã"),
    "sample_kind.ingen_genes.hair": ("hair", "pelo"),
    "sample_kind.ingen_genes.fur": ("fur", "pelo"),
    "guide.ingen_genes.chapter.animals": ("Animal Genes", "Genes de Animais"),
    "guide.ingen_genes.animals_collect.title": ("Collecting Samples", "Coletando Amostras"),
    "guide.ingen_genes.animals_collect.body": (
        "Old DNA has gaps (-). Like in the film, we fill them with DNA from living animals.\n\n"
        "Right-click an animal with a Donor Syringe: blood, feather, hair or skin. Extract it with an empty vial, then read it in the Sequencer.",
        "DNA antigo tem lacunas (-). Como no filme, completamos com DNA de animais vivos.\n\n"
        "Clique com o direito num animal com a Seringa Doadora: sangue, pena, pelo ou pele. Extraia com um frasco vazio e leia no Sequenciador."),
    "guide.ingen_genes.animals_splice.title": ("Gene Splicer", "Unidor de Genes"),
    "guide.ingen_genes.animals_splice.body": (
        "Dinosaur DNA sample + animal genes = sample with gaps filled.\n\n"
        "Each animal fills part of the gaps (fill rate x purity). The more compatible, the fewer foreign letters; "
        "foreign letters become mutations in the egg. Splice again to close the rest.",
        "Amostra de DNA de dinossauro + genes de animal = amostra com lacunas preenchidas.\n\n"
        "Cada animal preenche parte das lacunas (taxa x pureza). Quanto mais compatível, menos letras estranhas; "
        "elas viram mutações no ovo. Una de novo para fechar o resto."),
    "guide.ingen_genes.animals_table.title": ("Which Animal?", "Qual Animal?"),
    "guide.ingen_genes.animals_table.body": (
        "Theropods: chicken 90%, parrot 85%.\nHerbivores: turtle 80-85%.\nPterosaurs: parrot 65%.\n"
        "Frog, axolotl 40-55%. Mammals 30-45%.\n\nSignature genes: wolf, goat aggression; horse, rabbit, frog speed; "
        "fox, cat, ocelot night vision; turtle, axolotl regeneration; cow, pig size; chicken, parrot, sheep skin.",
        "Terópodes: galinha 90%, papagaio 85%.\nHerbívoros: tartaruga 80-85%.\nPterossauros: papagaio 65%.\n"
        "Sapo, axolote 40-55%. Mamíferos 30-45%.\n\nGenes marcantes: lobo, cabra agressividade; cavalo, coelho, sapo velocidade; "
        "raposa, gato, jaguatirica visão noturna; tartaruga, axolote regeneração; vaca, porco tamanho; galinha, papagaio, ovelha pele."),
}

# 2.0.11 text that changes with 2.0.12 (key: (en, pt))
UPDATES = {
    "guide.ingen_genes.growth.body": (
        "A spawn egg used on an adult makes a hatchling of the same race.\n\nHatchlings start at their real hatching size, with a "
        "bigger head, and grow on their own: about 1 in-game day for a raptor, up to 6 for a brachiosaurus. Feeding speeds it up.",
        "Use um ovo de spawn num dinossauro adulto para criar um filhote da mesma raça.\n\nO filhote nasce do tamanho real de quando "
        "sai do ovo, com a cabeça maior, e cresce sozinho: cerca de 1 dia no jogo para um raptor, até 6 para um braquiossauro. "
        "Alimentar acelera."),
}


def merge(path, idx):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    for key, values in KEYS.items():
        data[key] = values[idx]
    for key, values in UPDATES.items():
        data[key] = values[idx]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


if __name__ == "__main__":
    merge(os.path.join(LANG, "en_us.json"), 0)
    merge(os.path.join(LANG, "pt_br.json"), 1)
    print(f"{len(KEYS) + len(UPDATES)} keys merged")
