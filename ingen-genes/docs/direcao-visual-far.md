# Direção visual 2.0.26 — essência "Fossils and Archeology Revival"

A partir de 2.0.26 a direção visual dos dinos do InGen Genes muda: sai a "essência Minecraft vanilla / Cobblemon"
e a malha Tripo, entra a **essência do mod Fossils and Archeology Revival** (o clássico, modelos do Tyranno66 na
build 8.x). Nada é copiado do F&A (nem modelo nem textura): só o *estilo* serve de guia.

## O que foi observado (wiki do F&A + vídeo "Everything about the Tyrannosaurus")

- Modelo 100% em **cubos retos**, poucos e grandes, cantos vivos; nenhuma malha arredondada.
- Silhueta longa e baixa: corpo horizontal, costas quase retas subindo um pouco até os ombros,
  **cauda muito comprida** feita de 4 caixas que afinam em degraus e ficam quase na horizontal.
- **Cabeça enorme e quadrada** (≈ 1/5 do comprimento), crânio mais alto atrás, focinho em caixa,
  mandíbula separada, fileira de dentes brancos, faixa vermelha/rosada de gengiva na linha da boca.
- Olho laranja/amarelo com pupila preta e mancha escura em volta; crista sobre o olho.
- Pescoço curto e grosso, inclinado para cima.
- Coxa grande em ângulo para a frente, canela para trás, pé longo, **garras brancas/osso**.
- Braços minúsculos em 2 segmentos.
- Textura pixel-art 1 texel por pixel do modelo, marrom-avermelhado/chocolate, dorso mais escuro, barriga
  mais clara (bege-marrom), **listras transversais escuras** no dorso e na cauda, ruído/pontilhado em todo o corpo.
- Tamanho adulto ≈ 4 blocos de altura, 12 de comprimento, 3 de largura. Macho e fêmea quase iguais.

## Auto-prompt (o que o gerador `scripts/pipeline/s26/trex_far26.py` segue)

> Modele um *Tyrannosaurus rex* para GeckoLib só com cubos retos, no estilo dos mods de dinossauro clássicos
> (Fossils and Archeology Revival): corpo horizontal de 3 caixas (quadril, peito fundo, ombro), pescoço de
> 2 caixas inclinado 35° para cima, cabeça grande de caixas (crânio, focinho, cristas, dentes) com mandíbula
> separada levemente aberta, cauda de 4 caixas afinando em degraus, pernas coxa/canela/metatarso/pé com 3 garras
> brancas, braços de 2 segmentos. Textura pixel-art 1:1 com marrom-avermelhado, dorso escuro com listras,
> barriga clara, olho laranja, gengiva vermelha, dentes brancos. Altura 4,2 blocos, comprimento ~12 blocos.
> Nomes de ossos iguais aos antigos (body, neck_1/2, head, jaw, tail_1..4, l_/r_thigh, shin, foot, toe, arm)
> para as animações continuarem funcionando. As 3 raças (floresta/deserto/ártico) e os 2 sexos mudam só a paleta.

## Regras para as próximas espécies

1. Cubos inteiros, sem malha Tripo e sem "esculpir" em fatias.
2. Proporções do F&A: cabeça grande, cauda longa, pernas fortes.
3. Textura 1:1 com dithering, dorso escuro + listras + barriga clara.
4. Render de conferência no Blender (`scripts/pipeline/s26/blender_far26.py`) antes de integrar.

## Método por espécie (Henrique, 2.0.28)

Cada dino, um por um, nesta ordem:

1. **Corpo** primeiro (cubos no estilo F&A, proporções, pernas, cauda), render e aprovação.
2. **Cabeça** depois, com atenção extra: crânio, focinho em degraus, mandíbula, dentes, olho, e as estruturas
   reais da espécie (chifres, cristas, saliências), sempre com formas a mais para não ficar quadradão.
3. **Variantes**: pesquisar o dimorfismo real (ou o melhor análogo vivo) e **onde** ele fica no corpo, e a
   coloração por região (contra-sombreamento e padrão por habitat). Macho e fêmea têm de ser claramente diferentes.

## Cores (regra geral)

- Dimorfismo: quando o fóssil não diz, usar arcossauros vivos. Aves põem a cor nas áreas de exibição; o macho
  fica mais colorido e contrastado ali, a fêmea é críptica (marrom, acinzentada, pouco contraste).
- Região: floresta = escuro, barriga clara começa baixo, manchas; deserto/aberto = claro, barriga clara sobe alto,
  faixas nítidas; ártico/tundra = cinza-amarronzado, sela escura no dorso, padrão fraco, barriga quase branca.

## Meio termo nos cubos (Henrique, 2.0.30)

Não deixar só caixas grandes (quadradão) nem um monte de cubinhos (pixelado na geometria). Peças grandes usam
`RC()` (cubo grande + cubo médio que corta as quinas, `scripts/pipeline/s26/raptor_far29.py`), misturadas com peças
médias e pequenas só onde existe estrutura (crista, garras, dentes, chifres). Só a textura é pixelada.
