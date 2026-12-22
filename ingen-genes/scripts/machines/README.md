# Máquinas novas (visual 2.0.68)

`kit.py` monta os cubos e pinta a textura; cada máquina é um arquivo (`grinder.py`).
Prévia: `npm i three` e uma pasta `out` ao lado de `view.html`, `python3 grinder.py out`, `node srv.js` (serve `/tmp/w`), depois
`node shot.js <id> saida.png '[[t,yaw,pitch,dist,tx,ty,tz]]' largura altura escala`.
Geradores: `grinder.py`, `campo.py`, `lab.py`, `eng.py`, `vida.py`. Animações: `work` repete enquanto a máquina trabalha, `proc` segue o progresso (0 a 1).
