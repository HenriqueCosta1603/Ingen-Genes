---
name: ingen-dino-natural-modeler
description: Remodela dinossauros do InGen Genes como modelo NORMAL de Minecraft (caixas inteiras de tamanho natural, estilo Blockbench/Cobblemon) com a forma tirada da imagem de referência, e só depois pinta uma textura adaptada às faces desse modelo. Use quando o usuário pedir dinos "normais de Minecraft", "sem multiblocos", "textura que se adapta ao modelo", ou para refazer/ajustar modelos e texturas das 16 espécies.
---

# InGen Dino Natural Modeler

Objetivo: o dino deve parecer um mob bem feito de Minecraft (como os do Blockbench / Cobblemon): poucas caixas
de tamanho natural, cada uma uma parte do corpo, com a forma e a postura da referência. A textura é pintada
DEPOIS, por cima desse modelo, e se adapta às faces dele.

## O que NÃO fazer (pedido do usuário)
- Não montar a forma com dezenas de fatias/cubinhos empilhados ("multiblocos", escultura de voxels).
- Não copiar o mosaico de blocos da imagem para a textura (cada pixel da referência virando um texel).
- Não partir do modelo antigo: o modelo antigo só dá nomes de ossos, hierarquia, tamanho no mundo e hitbox.

## Método
### 1. Ler a malha da imagem
- Recorte o painel da espécie e gere a máscara lateral (`scripts/pipeline/s16/refs.py` → `references/<sp>/target.png`,
  `target_mask.png`, `mask.npy`). Meça as proporções (`proportions.py`).
- Marque na referência (em pixels do painel, em `species16.py`) a linha da coluna (cauda → corpo → pescoço → cabeça),
  a linha da boca, as juntas das pernas e dos braços e os ornamentos. Isso é "ver a malha da imagem".

### 2. Modelar com caixas naturais (modo natural: `species16.NATURAL = True`)
- Cada osso recebe 1 caixa (no máximo 2 quando a parte afina muito, ex.: base e ponta da cauda). A altura da caixa
  vem da mediana da silhueta medida ao longo do osso; a largura de uma vista superior estimada (terópode 0,6–0,8 da
  altura; herbívoro quadrúpede 1,0–1,3).
- Tronco: 1–2 caixas (peito e quadril). Pescoço: 1 caixa por osso. Cauda: 1 caixa por osso, afinando de osso para
  osso. Cabeça: crânio + focinho, mandíbula como osso próprio. Pernas: coxa larga, canela, pé, dedos (caixas
  separadas); braços: braço, antebraço, mão com garras.
- Ornamentos com poucas peças grandes: penas como placas largas (2–3 camadas na asa), babado, vela, placas,
  escudo, chifres afinando em 2–3 caixas, dentes de 1 px nos carnívoros, bico nos herbívoros.
- Cabeça sempre em 3 degraus (crânio → meio → focinho, `taper=True`), crista baixa em cima do crânio, nada
  sobrando para trás como aba de chapéu; mandíbula com pelo menos 2 px de altura.
- Pteranodonte: asas abertas para os lados (pouco ângulo para frente), corpo largo, pernas finas separadas; a
  prancha mostra as asas em perspectiva, então o IoU lateral dele fica baixo — julgar pelo render 3/4.
- Orçamento: 40 a 140 cubos (nada de 300 cubinhos).

### 3. Esqueleto do jogo
- Manter os NOMES e a hierarquia dos ossos da 2.0.14 (lista `REQUIRED` em species16.py). Pode adicionar ossos
  filhos. Nunca renomear nem remover. Manter tamanho no mundo (topo = altura da espécie) e a hitbox.

### 4. Textura adaptada ao modelo (`scripts/pipeline/s16/paint_nat.py`)
- Paleta da referência (k-means, `palette16.py`), mas usada por REGIÃO: dorso, flanco, barriga, padrão escuro,
  acento, claro (pontas de pena), queratina. A cor de cada região vem da média da referência naquela parte do
  corpo, não pixel a pixel.
- O padrão é desenhado no espaço do modelo (coordenadas do osso), contínuo entre as caixas: contra-sombreamento
  (dorso escuro → barriga clara), listras/manchas da espécie com a posição e a frequência vistas na referência,
  penas em fileiras com borda clara, escamas em células 2×2 com sombra de 1 px. Sem ruído aleatório, sem blur.
- Detalhes: olho (íris, pupila, brilho, sobrancelha), narina, linha da boca, dentes, garras com ponta clara.
- Machos, fêmeas e variantes floresta/deserto/ártico derivam da mesma pintura (`<sexo>_<variante>.png`).

### 5. Validar
- `scripts/pipeline/s16/measure.py <sp>`: IoU da vista lateral (Blender) contra a máscara, normalizado pelo
  comprimento. Meta >= 0,70 com caixas naturais (é menor que no voxel, é esperado) e sempre acima do 2.0.15.
- `blender_audit.py <sp> v2016`: 4 ângulos + idle/walk/run/attack/sleep; nenhum pé abaixo de -0,10 bloco
  (o andar em `geckolib_export.py` gira pés e dedos ao contrário da perna para a sola ficar reta).
- `final16.sh` refaz os 16 (assets, IoU, renders, .blend, pranchas) e compila no fim.
- `board.py <sp>`: prancha antes/depois/referência; mostrar ao usuário antes de seguir para as outras espécies.
- Compilar NeoForge e depois Fabric (`dev.bat`), subir a versão em todos os metadados e no CHANGELOG.

## Relatório
Por dino: cubos, IoU antes/depois, o que mudou, prancha. Dizer o que compilou e o que não foi testado no jogo.
