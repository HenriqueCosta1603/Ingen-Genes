# Arte do Guia de Campo com Higgsfield

O livro (`FieldGuideScreen`) desenha uma placa por espécie: `textures/gui/guide/<espécie>.png`, 112x64 px.
Hoje as placas são procedurais (`scripts/pipeline/guide_gui.py`). Para trocar por arte do Higgsfield:

1. Gere 11 imagens 16:9 (modelo `gpt_image_2_6`, qualidade média, 1k, ~1 crédito cada) com o prompt abaixo.
2. Salve como `<espécie>.png` numa pasta.
3. `python scripts/pipeline/import_guide_art.py <pasta>`  (corta em 7:4 e reduz para 112x64)
4. `dev.bat` para recompilar.

## Prompt base (troque {ESPÉCIE} e {DETALHE})

```
Field-guide plate illustration of a {ESPÉCIE}, full body, side view, facing right, standing on a simple ground line.
Hand-painted naturalist style on aged cream parchment, soft earthy palette, gentle blocky Minecraft-inspired
shapes (voxel feel, visible chunky pixels), realistic proportions and plumage/skin colors. {DETALHE}
Plain light parchment background, a few ferns at the base. No text, no border, no frame, no watermark.
```

## {DETALHE} por espécie

| espécie | detalhe |
|---|---|
| velociraptor | turkey-sized feathered raptor, dark brown back, cream belly, barred tail feathers, sickle claw |
| deinonychus | feathered raptor, rust-brown with black stripes, large sickle claw, stiff feathered tail |
| gallimimus | ostrich-like theropod, sandy tan body, long neck, toothless beak, running pose |
| dilophosaurus | two thin crests on the skull, olive green with dark spots, slender build |
| tyrannosaurus | massive head, tiny arms, mottled green-olive with cream underside, powerful legs |
| spinosaurus | tall back sail with orange-red tones, crocodile-like snout, teal-grey body |
| triceratops | three horns and a bony frill, grey-brown skin with rust frill, sturdy quadruped |
| brachiosaurus | very long neck, grey-blue skin, front legs longer than back legs, calm pose |
| stegosaurus | row of orange-tan back plates, four tail spikes, olive-brown skin |
| ankylosaurus | armored back with bony plates and a tail club, dusty brown-grey, low wide body |
| pteranodon | wings half open, long head crest, grey-brown with pale belly, no tail (pterosaur) |

Para manter o estilo consistente entre as 11, use o mesmo `seed`/modelo e gere em lote (`generate_image_batch`).
