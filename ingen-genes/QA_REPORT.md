# QA_REPORT — InGen Genes 2.0.20

## 2.0.20 — feito (verificado fora do jogo)
- [x] `:common:compileJava`, depois `:neoforge:build` e `:fabric:build` sem erro (logs em `build-neo-2.0.20.log` e `build-fabric-2.0.20.log`).
- [x] Jar NeoForge: `MANIFEST.MF` com `Implementation-Version: 2.0.20` e `neoforge.mods.toml` com `version="2.0.20"`; `fabric.mod.json` 2.0.20.
- [x] Teste das regras em Java puro (`GeneLab`, contra as classes compiladas): 24 de 25 passaram. A que "falhou" era a conta do teste (gene 5 dá -13% de tamanho, não -14%), não o código. Coberto: empacotar o rascunho da Mesa em 9 shorts e voltar igual; custo da edição; bloco da raça travado; tabela de compatibilidade (T. rex x Tricerátops 30% permitido, raptor x pteranodonte recusado, mesma espécie recusada); 200 misturas de híbrido mantêm o locus da raça e sempre levam pelo menos 1 gene da outra espécie; embaralhar nunca mexe no bloco da raça; chances da Câmara somam 100 (75/20/5 numa amostra nova); trocar raça lê 130001/2/3 certo; saurópode e pterossauro sem ártico; ABERRAÇÃO nunca sai no sorteio aleatório de cruzamento.
- [x] Todas as chaves de texto usadas nas telas novas existem em `en_us.json` e `pt_br.json` (152 chaves novas em cada).
- [x] JSON novos válidos: 8 blockstates, 8 modelos de bloco, 15 modelos de item, 8 loot tables, 10 receitas, 7 tags.

## 2.0.20 — NÃO testado no jogo (precisa testar)
- [ ] Abrir as 8 máquinas nos dois loaders; layout das telas (a Mesa e o Analisador têm 240 px de largura) e se nenhum texto passa por cima de slot.
- [ ] Mesa de Genética: clicar letras (esquerdo/direito), Aplicar, Desfazer, custo em frascos, chance de erro; rascunho sincronizando no multiplayer.
- [ ] Sintetizador com e sem combustível; chama do combustível; balde de lava devolve o balde.
- [ ] Tanque de Clonagem: para sem combustível e continua depois; Ovo Clonado nasce com o genoma certo (ver no Analisador / tela de info do dino).
- [ ] Compositor: híbrido sai com origem dos genes da outra espécie; aberração com tinte verde no dino.
- [ ] Câmara de Mutação: botões de gene e direção, barra de risco, resultado.
- [ ] Analisador: dados de cada tipo de item e registro no Guia de Campo.
- [ ] Gerador de Raças: botões, mensagem de base incompatível, raça nova ao nascer.
- [ ] Banco de Genes com funil nos dois loaders (NeoForge usa o fallback de Container do funil; não registrei capability).
- [ ] Sumário do guia com 12 capítulos (um a mais) cabendo na página.
- [ ] Texturas das máquinas e itens novos (16x16, pintadas por script, simples).
- [ ] Amostras de versões antigas continuam carregando (campo `mutation` é opcional no codec, deve ler como vazio).

## Limitações conhecidas
- Modelo das máquinas é bloco cheio com frente própria (blockstate + `orientable`), não GeckoLib animado.
- O Purificador apaga a mutação de laboratório (inclusive aberração) da amostra.
- O ovo clonado não guarda que é híbrido; a amostra guarda (origem dos genes). O dino nascido mostra só a mutação.

# QA_REPORT — InGen Genes 2.0.18

## 2.0.18 — feito
- [x] 3 malhas Tripo (.ingm) validadas: cabeçalho, contagens, índices dentro do limite, pés em y=0, cabeça em -Z, UV 0..1.
- [x] `:neoforge:build` e depois `:fabric:build`.

## 2.0.18 — pendente, testar no jogo
- [ ] T. rex, Velociraptor e Deinonychus aparecem com a malha nova (não os cubos), virados para a frente e com o tamanho certo.
- [ ] Textura no lugar certo (UV), sem buracos; luz/sombra ok; flash de dano e tombo de morte.
- [ ] Filhotes menores; variantes deserto/ártico e fêmeas com tinte.
- [ ] Balanço ao andar/correr não exagerado.

# 2.0.17

## 2.0.17 — feito (verificado)
- [x] 96 texturas HD (16 espécies x macho/fêmea x floresta/deserto/ártico) pintadas sobre o modelo; `build_geo.py` (UV sem sobreposição) e `check_geo.py` OK nos 16.
- [x] Pteranodonte refeito pela ficha nova; todos os ossos antigos mantidos (novos: `l_leg_shin`, `r_leg_shin`).
- [x] Ponto mais baixo de idle/walk/run/attack/sleep entre -0,01 e +0,01 bloco nas 16 espécies (cálculo + render no Blender 5.2). O voo do Pteranodonte desce 0,27 abaixo da origem, mas está no ar.
- [x] Render no Blender 5.2 com a textura HD (4 ângulos + poses) e `.blend` de cada dino.
- [x] `:neoforge:build` e depois `:fabric:build` OK.

## 2.0.17 — pendente, testar no jogo
- [ ] NÃO testado no jogo: ver as texturas HD de perto e a 10/25 blocos, machos/fêmeas, variantes e filhotes.
- [ ] Recortes (dentes, garras, pontas de pena, borda serrilhada da asa) aparecendo certos.
- [ ] Pteranodonte: asas dobradas pra cima parado/andando, troca chão -> voo (as asas giram bastante entre as poses), deitado.
- [ ] Desempenho com muitos dinos (texturas 4x maiores; a maior é a do Dilofossauro, 256x4096).

# QA_REPORT — InGen Genes 2.0.16

## 2.0.16 — feito (verificado)
- [x] Os 16 dinos refeitos como modelo normal de Minecraft a partir da prancha (44 a 131 cubos); todos os ossos da 2.0.14 mantidos.
- [x] `build_geo.py` (UV, pés no chão) e `check_geo.py` OK nos 16.
- [x] IoU da silhueta lateral no Blender: 0,70 a 0,81 em 15 espécies (antes 0,33 a 0,60); Pteranodonte 0,19 (asas em perspectiva na prancha).
- [x] Render no Blender 5.2 de 4 ângulos + idle/walk/run/attack/sleep (+ voo do Pteranodonte); ponto mais baixo entre -0,09 e +0,10 bloco em todos.
- [x] `:neoforge:build` e depois `:fabric:build` OK.

## 2.0.16 — pendente, testar no jogo
- [ ] NÃO testado no jogo: ver cada dino de perto, machos/fêmeas, variantes e filhotes.
- [ ] Pteranodonte: conferir as asas no voo e dobradas no chão.

# QA_REPORT — InGen Genes 2.0.15

## 2.0.15 — feito (verificado)
- [x] Cada um dos 16 dinos: build_geo (UV sem sobreposição, pés no chão), check_geo, render no Blender 5.2 (4 ângulos + cada animação) e `:neoforge:build` e depois `:fabric:build` OK, duas rodadas (detalhes, depois degraus).
- [x] Ponto mais baixo em idle/walk/run/attack/sleep dentro de ±0,10 bloco (o voo do Pteranodonte desce a ponta da asa 0,84 abaixo da origem, mas está no ar).
- [x] Nomes de ossos da 2.0.14 mantidos (só ossos filhos novos).

## 2.0.15 — pendente, testar no jogo
- [ ] Ver cada dino de perto no jogo: penas em camadas, babado do Dilofossauro, babado do Tricerátops, degraus da cauda/pescoço.
- [ ] Desempenho com muitos dinos (agora 150-300 cubos cada, texturas até 256x1024).
- [ ] Filhotes (cabeça maior): conferir que penas/dentes acompanham.
- [ ] Machos/fêmeas e variantes floresta/deserto/ártico.

# QA_REPORT — InGen Genes 2.0.14

## 2.0.14 — feito (verificado)
- [x] Cada um dos 16 dinos: `build_geo.py` (QA de UV sem sobreposição e pés no chão), `check_geo.py` (geo.json = geometria do pipeline), render no Blender 5.2 de 4 ângulos + 1 por animação (`docs/audit/`), e depois `:neoforge:build` e `:fabric:build` OK.
- [x] Ponto mais baixo em idle/walk/run/attack/sleep dentro de ±0,08 bloco em todas as espécies (antes o sleep ia até -1,6 bloco e o Pteranodonte -1,5 em todas).
- [x] Versão 2.0.14 nos metadados e no MANIFEST.MF dos jars.

## 2.0.14 — pendente, testar no jogo
- [ ] Ver cada dino de perto (texturas novas de escama/pena, machos/fêmeas, floresta/deserto/ártico).
- [ ] Dormir: deitado sem atravessar o chão (principalmente T. rex, Espinossauro, Braquiossauro).
- [ ] Pteranodonte no chão: asas dobradas para trás, sem entrar no chão; voo igual antes.
- [ ] Tricerátops e Braquiossauro têm um osso de cauda novo: conferir que a cauda anima sem buraco.
- [ ] Mundos salvos da 2.0.13 abrem com os mesmos dinos (IDs não mudaram).

# QA_REPORT — InGen Genes 2.0.13

Estado: **compilado (NeoForge e Fabric) ao fim de cada etapa 1-6, ainda NÃO testado dentro do Minecraft.**

## 2.0.13 — feito (verificado)
- [x] `gradlew :neoforge:build` e depois `gradlew :fabric:build` passam (Java 21) depois das etapas 1, 2, 3, 4, 5 e 6. Obs.: o OneDrive trava a pasta `build/` (arquivos "na nuvem" não podem ser apagados); compilei com a saída fora do OneDrive (init script com `layout.buildDirectory` em `C:\Users\henri\.ingen-build`). Os jars foram copiados para `dist-curseforge/`.
- [x] Os jars 2.0.13 contêm `fossil_parts/*.json`, a Mesa de Catalogação, `FossilOriginFunction` e as texturas novas; versão 2.0.13 em `neoforge.mods.toml` e `fabric.mod.json` dentro do jar.
- [x] Versão 2.0.13 em gradle.properties, InGenGenes.java, fabric.mod.json, neoforge.mods.toml, dev.bat, build-mod.sh, CURSEFORGE_README.md, build.yml e CHANGELOG.md.
- [x] Nenhum `getPersistentData` no código; espécie, parte, origem por gene e catálogo do livro vão por Data Components (sincronizados).

## 2.0.13 — pendente, testar no jogo
- [ ] Minerar Minério de Fóssil: o mesmo bloco sempre dá o mesmo fóssil; tooltip mostra "???"/"Parte: não identificada".
- [ ] Mesa de Limpeza dá "Osso não identificado" (ou dente/pele/ovo); perna às vezes vira pegada, ovo às vezes casca.
- [ ] Mesa de Catalogação: pincel gasta, luneta não; papel é consumido; com o Livro-Guia no espaço, som de level-up na primeira vez e a página da espécie desbloqueia no capítulo "Catálogo de Fósseis".
- [ ] Britador recusa osso não catalogado (shift-click e funil também).
- [ ] Tooltip de amostra de DNA mostra "Origem" e as 6 linhas "Gene código - Espécie - Parte"; GUIs mostram a origem do item do primeiro espaço.
- [ ] Unidor de Genes: duas amostras da mesma espécie se completam; espécies diferentes ficam paradas; animal continua funcionando.
- [ ] Calcificador recusa amostra com gene de outra espécie.
- [ ] Mundo da 2.0.12: ossos/DNA antigos carregam sem crash, aparecem "não identificado" e ganham espécie/parte estáveis ao passar numa máquina.
- [ ] Datapack: um `fossil_parts/<espécie>.json` novo muda as partes depois de `/reload`.

## Conhecido, fora desta rodada
- Texturas das 9 partes novas e da Mesa de Catalogação são placeholders procedurais (16x16, Pillow).
- O bloco de Minério de Fóssil colocado por um jogador não guarda o fóssil do item (a identidade é recalculada pela posição nova).
- Híbridos entre espécies continuam só no sistema de híbridos existente (`HybridFusionManager`), que ainda não tem máquina própria.

---

# Histórico — 2.0.12

Estado: **compilado (NeoForge e Fabric) ao fim de cada etapa, ainda NÃO testado dentro do Minecraft.**

## Feito (verificado)
- [x] `gradlew :neoforge:build` e depois `gradlew :fabric:build` passam (Java 21) depois das etapas 1, 2, 3, 4 e 5.
- [x] Versão 2.0.12 em gradle.properties, InGenGenes.java, fabric.mod.json, neoforge.mods.toml, dev.bat (CRLF), build-mod.sh, CURSEFORGE_README.md, build.yml e CHANGELOG.md. (Não existe mods.toml nem MANIFEST.MF no código-fonte: o MANIFEST é gerado pelo Gradle a partir de gradle.properties.)
- [x] Causa dos ovos de spawn achada no código: `registerGoals()` rodava antes do id da espécie existir e `Set.of(...).contains(null)` lançava NullPointerException, engolida pelo servidor. Corrigido em `BaseDinoEntity.speciesId()`.
- [x] `build_geo.py` regenerado com as alturas reais: geo.json e as 96 texturas idênticas byte a byte às da 2.0.11 (só mudaram DinoRenderDefs.java, species_spec.json e o ritmo das animações de 4 espécies que passaram de 3 m).
- [x] Checagem estática dos assets: todo blockstate aponta para modelo existente, todo modelo para textura existente, todo bloco novo tem blockstate e loot table, todo item novo tem modelo, receitas só usam itens registrados, chaves de texto usadas no código existem em pt_br e en_us.

## Pendente — testar no jogo (rodar `dev.bat` e abrir o Minecraft com o GeckoLib na pasta mods)
- [ ] Ovos de spawn criam os 16 dinos nos dois loaders (e `/summon ingen_genes:velociraptor`).
- [ ] Tamanhos: raptor no joelho do Steve, T. rex com 4 blocos de altura, braquiossauro com 12; hitbox bate com o modelo; filhote minúsculo cresce até o adulto.
- [ ] Alcance de mordida do T. rex (cerca de 3 blocos) e passo (sobe 1 bloco sem pular).
- [ ] Incubadora: coloca os 2 blocos, quebrar a cúpula ou o armário remove os dois e dropa 1 item; ovo grande não entra na P; GUI, botões de temperatura, ovo visível dentro, balança antes de chocar, filhote nasce na frente.
- [ ] Vidro da cúpula transparente nos dois loaders (NeoForge via `render_type` no modelo, Fabric via BlockRenderLayerMap).
- [ ] Calcificador: amostra com 50%+ legível + ovo de galinha = ovo de dino.
- [ ] Cortejo: macho e fêmea alimentados se encontram (inclusive os gigantes) e a fêmea põe um ovo; ficha no livro mostra os pais e as barras de genes.
- [ ] Mutação visível aparece com a cor certa (renderizador GeckoLib).
- [ ] Seringa em vaca/galinha/tartaruga etc., extração, sequenciamento e Unidor de Genes preenchendo lacunas.
- [ ] Mundo salvo na 2.0.11: dinos carregam com o tamanho novo e sem pais; itens de DNA antigos continuam válidos.

## Conhecido, fora desta rodada
- Texturas das máquinas, incubadoras, ovos e amostras são placeholders procedurais.
- Os modelos dos dinos mantêm as proporções da 2.0.11: alguns ficam mais curtos que o comprimento real (galimimo 3,7 m de 6, braquiossauro 13 m de 22) porque o esticamento foi limitado a 1,3x para não deformar as poses.
- Animais próprios do mod (no lugar do Alex's Mobs) ficam para a próxima versão.
