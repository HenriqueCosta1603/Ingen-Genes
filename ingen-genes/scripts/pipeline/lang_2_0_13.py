"""2.0.13: merges the new / changed lang keys into en_us.json and pt_br.json (keeps every other key as it is).

Run:  py -3 scripts/pipeline/lang_2_0_13.py
"""
import json
import os

LANG = os.path.join(os.path.dirname(__file__), "..", "..", "common", "src", "main", "resources",
                    "assets", "ingen_genes", "lang")

# key: (en_us, pt_br)
KEYS = {
    # Etapa 1: body parts
    "part.ingen_genes.skull": ("Skull", "Crânio"),
    "part.ingen_genes.jaw": ("Jaw", "Mandíbula"),
    "part.ingen_genes.tooth": ("Tooth", "Dente"),
    "part.ingen_genes.spine": ("Spine", "Coluna"),
    "part.ingen_genes.ribcage": ("Rib Cage", "Caixa Torácica"),
    "part.ingen_genes.pelvis": ("Pelvis", "Pelve"),
    "part.ingen_genes.tail": ("Tail", "Cauda"),
    "part.ingen_genes.forelimb": ("Arm / Front Leg", "Braço/Pata Dianteira"),
    "part.ingen_genes.hindlimb": ("Leg / Hind Leg", "Perna/Pata Traseira"),
    "part.ingen_genes.claw": ("Claw", "Garra"),
    "part.ingen_genes.skin_feather": ("Skin / Feather", "Pele/Pena"),
    "part.ingen_genes.egg": ("Egg", "Ovo"),
    "part.ingen_genes.blood": ("Blood (mosquito)", "Sangue (mosquito)"),
    "part.ingen_genes.unknown": ("unidentified", "não identificada"),
    "rarity.ingen_genes.common": ("common", "comum"),
    "rarity.ingen_genes.uncommon": ("uncommon", "incomum"),
    "rarity.ingen_genes.rare": ("rare", "rara"),
    # Etapa 2: fossils with identity
    "item.ingen_genes.fossil.identified_bone": ("%s Bone - %s", "Osso de %s - %s"),
    "item.ingen_genes.fossil.identified": ("%s Fossil - %s", "Fóssil de %s - %s"),
    "item.ingen_genes.fossil_bone.unidentified": ("Unidentified Bone", "Osso não identificado"),
    "item.ingen_genes.fossil_tooth.unidentified": ("Unidentified Tooth", "Dente não identificado"),
    "item.ingen_genes.fossil_footprint.unidentified": ("Unidentified Footprint", "Pegada não identificada"),
    "item.ingen_genes.fossil_egg.unidentified": ("Unidentified Fossil Egg", "Ovo fossilizado não identificado"),
    "item.ingen_genes.fossil_eggshell.unidentified": ("Unidentified Eggshell", "Casca de ovo não identificada"),
    "item.ingen_genes.coprolite.unidentified": ("Unidentified Coprolite", "Coprólito não identificado"),
    "item.ingen_genes.fossil_skin_feather.unidentified": ("Unidentified Skin/Feather", "Pele/pena não identificada"),
    "item.ingen_genes.fossil_skull": ("Fossil Skull", "Crânio Fóssil"),
    "item.ingen_genes.fossil_jaw": ("Fossil Jaw", "Mandíbula Fóssil"),
    "item.ingen_genes.fossil_spine": ("Fossil Vertebrae", "Coluna Fóssil"),
    "item.ingen_genes.fossil_ribcage": ("Fossil Rib Cage", "Caixa Torácica Fóssil"),
    "item.ingen_genes.fossil_pelvis": ("Fossil Pelvis", "Pelve Fóssil"),
    "item.ingen_genes.fossil_tail": ("Fossil Tail", "Cauda Fóssil"),
    "item.ingen_genes.fossil_forelimb": ("Fossil Front Limb", "Braço Fóssil"),
    "item.ingen_genes.fossil_hindlimb": ("Fossil Hind Limb", "Perna Fóssil"),
    "item.ingen_genes.fossil_claw": ("Fossil Claw", "Garra Fóssil"),
    "item.ingen_genes.fossil_skull.unidentified": ("Unidentified Skull", "Crânio não identificado(a)"),
    "tooltip.ingen_genes.fossil_skull": ("Catalogued bone. Grind it in the Fossil Grinder.", "Osso catalogado. Moa no Britador."),
    "item.ingen_genes.fossil_jaw.unidentified": ("Unidentified Jaw", "Mandíbula não identificado(a)"),
    "tooltip.ingen_genes.fossil_jaw": ("Catalogued bone. Grind it in the Fossil Grinder.", "Osso catalogado. Moa no Britador."),
    "item.ingen_genes.fossil_spine.unidentified": ("Unidentified Vertebrae", "Coluna não identificado(a)"),
    "tooltip.ingen_genes.fossil_spine": ("Catalogued bone. Grind it in the Fossil Grinder.", "Osso catalogado. Moa no Britador."),
    "item.ingen_genes.fossil_ribcage.unidentified": ("Unidentified Rib Cage", "Caixa torácica não identificado(a)"),
    "tooltip.ingen_genes.fossil_ribcage": ("Catalogued bone. Grind it in the Fossil Grinder.", "Osso catalogado. Moa no Britador."),
    "item.ingen_genes.fossil_pelvis.unidentified": ("Unidentified Pelvis", "Pelve não identificado(a)"),
    "tooltip.ingen_genes.fossil_pelvis": ("Catalogued bone. Grind it in the Fossil Grinder.", "Osso catalogado. Moa no Britador."),
    "item.ingen_genes.fossil_tail.unidentified": ("Unidentified Tail", "Cauda não identificado(a)"),
    "tooltip.ingen_genes.fossil_tail": ("Catalogued bone. Grind it in the Fossil Grinder.", "Osso catalogado. Moa no Britador."),
    "item.ingen_genes.fossil_forelimb.unidentified": ("Unidentified Front Limb", "Braço não identificado(a)"),
    "tooltip.ingen_genes.fossil_forelimb": ("Catalogued bone. Grind it in the Fossil Grinder.", "Osso catalogado. Moa no Britador."),
    "item.ingen_genes.fossil_hindlimb.unidentified": ("Unidentified Hind Limb", "Perna não identificado(a)"),
    "tooltip.ingen_genes.fossil_hindlimb": ("Catalogued bone. Grind it in the Fossil Grinder.", "Osso catalogado. Moa no Britador."),
    "item.ingen_genes.fossil_claw.unidentified": ("Unidentified Claw", "Garra não identificado(a)"),
    "tooltip.ingen_genes.fossil_claw": ("Catalogued bone. Grind it in the Fossil Grinder.", "Osso catalogado. Moa no Britador."),
    "tooltip.ingen_genes.fossil_bone": ("Not identified yet. Catalogue it on the Cataloguing Table.", "Ainda não identificado. Catalogue na Mesa de Catalogação."),
    "tooltip.ingen_genes.sample.part": ("Part:", "Parte:"),
    "tooltip.ingen_genes.sample.source": ("Material:", "Material:"),
    "tooltip.ingen_genes.sample.species_unknown": ("??? (catalogue it first)", "??? (catalogue primeiro)"),
    # Etapa 3: Cataloguing Table
    "block.ingen_genes.fossil_catalog_table": ("Fossil Cataloguing Table", "Mesa de Catalogação"),
    "tooltip.ingen_genes.fossil_catalog_table": ("Identifies cleaned fossils (species + body part) and records them in the Field Guide.", "Identifica fósseis limpos (espécie + parte) e registra no Livro-Guia."),
    "tooltip.ingen_genes.fossil_catalog_table.step": ("Step 1b: unidentified fossil + brush or spyglass + paper", "Passo 1b: fóssil não identificado + pincel ou luneta + papel"),
    "gui.ingen_genes.fossil_catalog_table.slot0": ("Unidentified fossil (from the Cleaning Table)", "Fóssil não identificado (da Mesa de Limpeza)"),
    "gui.ingen_genes.fossil_catalog_table.slot1": ("Brush or spyglass (magnifier)", "Pincel ou luneta (lupa)"),
    "gui.ingen_genes.fossil_catalog_table.slot2": ("Paper (notes)", "Papel (anotações)"),
    "gui.ingen_genes.fossil_catalog_table.slot3": ("InGen Field Guide: the find is recorded in it", "Livro-Guia InGen: o achado é registrado nele"),
    "gui.ingen_genes.fossil_catalog_table.hint": ("Identifies species + part. First find of a species unlocks its page in the guide.", "Identifica espécie + parte. O primeiro achado de uma espécie desbloqueia a página no livro."),
    "gui.ingen_genes.fossil_grinder.slot0": ("Catalogued fossil (skull, claw, tooth...)", "Fóssil catalogado (crânio, garra, dente...)"),
    "gui.ingen_genes.fossil_grinder.hint": ("Only catalogued fossils. Teeth and eggs keep more DNA; footprints almost none.", "Só fósseis catalogados. Dente e ovo guardam mais DNA; pegada quase nada."),
    "tooltip.ingen_genes.fossil_grinder.step": ("Step 2: catalogued fossil -> bone powder", "Passo 2: fóssil catalogado → pó ósseo"),
    "tooltip.ingen_genes.regional_fossil": ("Fossil still in rock. Clean it on the Cleaning Table.", "Fóssil ainda preso na rocha. Limpe na Mesa de Limpeza."),
    # Etapa 4: DNA with origin
    "tooltip.ingen_genes.sample.origin": ("Origin:", "Origem:"),
    "gui.ingen_genes.gene_splicer.slot1": ("Animal genes, or a DNA sample of the SAME species", "Genes animais ou amostra de DNA da MESMA espécie"),
    "gui.ingen_genes.gene_splicer.hint": ("Same species: faithful letters. Animals: birds fit theropods best, the turtle the big herbivores; poor matches leave foreign letters (mutations). Other species: refused.", "Mesma espécie: letras fiéis. Animais: aves combinam com terópodes, a tartaruga com os grandes herbívoros; pouca compatibilidade deixa letras estranhas (mutações). Outra espécie: recusada."),
    "gui.ingen_genes.embryo_calcifier.hint": ("Only genes of its own species (animals may fill gaps). Gaps still open are guessed at random: each guess is a mutation.", "Só genes da própria espécie (animais podem tapar lacunas). Lacunas ainda abertas são chutadas ao acaso: cada chute é uma mutação."),
    # Etapa 5: guide and interface
    "guide.ingen_genes.chapter.catalog": ("Fossil Catalogue", "Catálogo de Fósseis"),
    "guide.ingen_genes.catalog_intro.title": ("Cataloguing", "Catalogação"),
    "guide.ingen_genes.catalog_intro.body": ("Every fossil belongs to ONE species and ONE body part, decided where it was found. After the Cleaning Table it is an 'Unidentified Bone'.\n\nCataloguing Table: fossil + brush or spyglass + paper, with this guide in its slot. The fossil becomes e.g. 'Tyrannosaurus Bone - Skull' and is written here. Only catalogued fossils go to the Grinder.", "Todo fóssil pertence a UMA espécie e UMA parte do corpo, decididas onde foi achado. Depois da Mesa de Limpeza ele é um 'Osso não identificado'.\n\nMesa de Catalogação: fóssil + pincel ou luneta + papel, com este livro no espaço dele. O fóssil vira p. ex. 'Osso de Tiranossauro - Crânio' e é anotado aqui. Só fóssil catalogado vai para o Britador."),
    "guide.ingen_genes.catalog_origin.title": ("DNA with Origin", "DNA com Origem"),
    "guide.ingen_genes.catalog_origin.body": ("Powder, extracts, purified DNA and samples keep the species and part. Each gene shows where it came from: 'Size - Tyrannosaurus - Skull'.\n\nDifferent parts read different genes well. Two samples of the SAME species fill each other's gaps in the Gene Splicer. An egg only takes genes of its own species (animals may fill gaps); other species are for hybrids.", "Pó, extratos, DNA purificado e amostras guardam a espécie e a parte. Cada gene mostra de onde veio: 'Tamanho - Tiranossauro - Crânio'.\n\nPartes diferentes leem bem genes diferentes. Duas amostras da MESMA espécie tapam as lacunas uma da outra no Unidor de Genes. Um ovo só aceita genes da própria espécie (animais podem tapar lacunas); outras espécies são para híbridos."),
    "guide.ingen_genes.catalog_parts.title": ("Parts and Genes", "Partes e Genes"),
    "guide.ingen_genes.catalog_parts.note": ("Genes listed are read with far fewer gaps; the rest with a few more.", "Os genes listados saem com bem menos lacunas; os outros com um pouco mais."),
    "guide.ingen_genes.catalog.locked_title": ("Not catalogued", "Não catalogado"),
    "guide.ingen_genes.catalog.locked": ("Catalogue a fossil of this species with this guide on the Cataloguing Table to unlock the page.", "Catalogue um fóssil desta espécie com este livro na Mesa de Catalogação para desbloquear a página."),
    "guide.ingen_genes.catalog.summary": ("Parts %s/%s - fossils: %s", "Partes %s/%s - fósseis: %s"),
    "tooltip.ingen_genes.ingen_field_guide.catalog": ("Catalogue: %s species, %s parts", "Catálogo: %s espécies, %s partes"),
    "gene.ingen_genes.100.short": ("Size", "Tamanho"),
    "gene.ingen_genes.110.short": ("Aggression", "Agressividade"),
    "gene.ingen_genes.120.short": ("Skin", "Pele"),
    "gene.ingen_genes.130.short": ("Speed", "Velocidade"),
    "gene.ingen_genes.140.short": ("Night vision", "Visão"),
    "gene.ingen_genes.150.short": ("Regeneration", "Regeneração"),
}


def main():
    for i, code in enumerate(("en_us", "pt_br")):
        path = os.path.join(LANG, code + ".json")
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        for key, values in KEYS.items():
            data[key] = values[i]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
    print("merged", len(KEYS), "keys")


if __name__ == "__main__":
    main()
