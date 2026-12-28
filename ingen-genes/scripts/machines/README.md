# Máquinas novas (visual 2.0.68)

`kit.py` monta os cubos e pinta a textura; cada máquina é um arquivo (`grinder.py`).
Prévia: `npm i three` e uma pasta `out` ao lado de `view.html`, `python3 grinder.py out`, `node srv.js` (serve `/tmp/w`), depois
`node shot.js <id> saida.png '[[t,yaw,pitch,dist,tx,ty,tz]]' largura altura escala`.
Geradores: `grinder.py`, `campo.py`, `lab.py`, `eng.py`, `vida.py`. Animações: `work` repete enquanto a máquina trabalha, `proc` segue o progresso (0 a 1).

## Levar para o jogo

`python3 export.py /tmp/out` grava os modelos em `assets/ingen_genes/machines`, as texturas em `textures/entity/machine`,
os blockstates/modelos de item e o `MachineBodyData.java` (tamanho, colisão e área da saída de cada máquina).
No jogo quem desenha é `client/machine/MachineRenderer`; os blocos são `block/machine/MachineBlock` (base) e
`MachinePartBlock` (resto do corpo). A área de saída e os ossos que só aparecem com conteúdo ficam em `OUT` e `COND`, no `export.py`.

## Tablet e livro-guia

`python3 tablet.py` grava o modelo e as texturas do tablet, a arte da tela dele e o modelo 3D do livro-guia, direto em `assets/ingen_genes`.
