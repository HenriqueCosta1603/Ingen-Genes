"""lista.json -> readable list. usage: lista_md.py <out.md>"""
import json, sys, pathlib
L = json.loads((pathlib.Path(__file__).parent / "lista.json").read_text(encoding="utf8"))
D = {"C": "carnívoro", "H": "herbívoro", "O": "onívoro", "P": "peixe e carne", "I": "insetos"}
E = {"fila": "", "fazendo": "🔨 fazendo", "aprovar": "👀 esperando aprovação", "aprovado": "✅ aprovado", "no jogo": "🎮 no jogo"}
done = sum(d["estado"] in ("aprovado", "no jogo") for d in L)
o = ["# 100 dinossauros novos", "", f"{done} de 100 prontos. São todos gêneros reais, com fóssil, e nenhum deles já está no mod.",
     "A ordem mistura famosos e formatos diferentes. O tamanho é aproximado e é conferido de novo quando chega a vez de cada um.", "",
     "| Nº | Dinossauro | Grupo | Tamanho | Come | Onde viveu | O que o identifica | Situação |", "|---|---|---|---|---|---|---|---|"]
for d in L:
    o.append(f"| {d['n']} | **{d['nome']}** | {d['grupo']} | {str(d['m']).removesuffix('.0').replace('.', ',')} m | {D[d['dieta']]} | {d['onde']} | {d['marca']} | {E[d['estado']]} |")
pathlib.Path(sys.argv[1]).write_text("\n".join(o) + "\n", encoding="utf8")
