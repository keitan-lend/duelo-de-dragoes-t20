# Guia: criar campanhas de Tormenta20 no Foundry v14 a partir de revistas e livros

Resumo do processo usado no módulo **duelo-de-dragoes-t20** (20 aventuras, GitHub keitan-lend). Serve de base para adaptar ou ajustar outras campanhas. Para reutilizar em outro chat, anexe o zip do projeto (ou este guia) e peça "siga o guia de criação de campanhas".

## 1. Resultado e regras
- Módulo só para **Foundry v14** com o sistema **Tormenta20 1.6.7** (o sistema 1.6.x não roda no v13).
- Três compêndios: `aventuras` (Adventure), `extras-itens` (Item) e `extras-efeitos` (ActiveEffect), agrupados na pasta "Duelo de Dragões" da barra de compêndios.
- Dentro do mundo: pastas **Duelo de Dragões / NN - Título** nas abas Atores, Cenas e Diários. Tokens não são documentos: ficam em `assets/aventura-NN/tokens/*.webp`, junto de `handouts/` e `mapas/`.
- **Permissões (informadas pelo autor):** mapas, tokens, handouts e os textos de poderes, itens, parceiros e magias podem ser publicados; a **narrativa das aventuras não**. Nunca subir PDFs (a pasta `originais/` e `*.pdf` estão no `.gitignore`).
- Preferências: mapas **sem grade impressa** (o Foundry desenha a grade); criar a ficha mesmo sem token ou handout; manter parceiros nomeados quando importam para a aventura; Extras no mesmo módulo, em compêndios próprios.

## 2. Ferramentas
Python 3.10+ (`pillow`, `numpy`), Node 20+, poppler (`pdftotext`, `pdfinfo`), Git. Opcional: CLI oficial `@foundryvtt/foundryvtt-cli` (`npm run pack`).

## 3. Estrutura do projeto
```
module.json            manifesto (id, compatibilidade v14, packs, packFolders, URLs do GitHub)
packs-src/<pack>/*.json  fonte versionável dos compêndios (um arquivo por documento, com _key)
packs/                 compêndios compilados (LevelDB); gerado, fora do Git
assets/aventura-NN/{tokens,handouts,mapas}/*.webp
originais/             revistas (não vai para o Git)
scripts/convert-images.py, gridtools.py, build-packs.py, check-assets.py, leveldb-template/
scripts/dev/           statblocks.py, prep_adventure.py, make_adventure.py, update_old_adventure.py,
                       map_cfg_old.py, detect_grid.py, scene-v14-modelo.json, specs/, statblock-harness/
docs/                  ATORES.md, EXTRAS.md, EFEITOS.md, FORMATO-T20.md, REVISAR.md, CORRECOES.md
.github/workflows/release.yml   release por tag v*
```

## 4. Fluxo para uma aventura nova
1. **Imagens:** colocar as revistas descompactadas em `originais/` (inclusive zips/rars internos) e rodar `python scripts/convert-images.py originais --out assets [--only N] [--dry-run]`. Escolhe a versão sem grade; se ela tiver menos da metade dos pixels da versão de impressão, usa a de impressão e apaga a grade. Ignora versões Roll20 e wallpapers. Gera `assets/index.json`.
2. **Especificação** (`scripts/dev/specs/specNN.json`): número, título, PDF, páginas, lista de criaturas `[nome, slug-do-token]` na ordem dos blocos, `skip` (blocos que são desafios, não criaturas), `copy` (ficha reaproveitada, ex.: gêmeos), handouts e mapas. Token `null` = ícone padrão; token com `/` aponta para outra aventura.
3. **Blocos de estatística:** `python scripts/dev/prep_adventure.py specNN.json` recorta as colunas do PDF (`statblocks.py`), grava `blocksN.json` e mede a grade dos mapas (`cfgN.json`).
4. **Fichas:** `node build.mjs blocksN.json actorsN.json N` (em `scripts/dev/statblock-harness/`) roda o parser de fichas do próprio sistema (`module/apps/statblock-parser.mjs` do Tormenta20 1.6.7) com um Foundry simulado. Ajustar `SYS` em `env.mjs` para a pasta do sistema. O script acrescenta o que o parser não faz: habilidades, magias, imunidades/reduções de dano, ataques naturais, deslocamento por tipo.
4b. **Limpeza:** `python scripts/dev/polish_actors.py` (ataques naturais sem propriedades de arma herdadas, nomes truncados, itens espúrios) e, depois de montar todas as aventuras, `python scripts/dev/normalize_ids.py`.
5. **Aventura:** `python scripts/dev/make_adventure.py cfgN.json` cria o documento Adventure (atores, cenas v14, diários de handout, pastas). Para aventuras que já existiam, `update_old_adventure.py N`.
6. **Compilar:** `python scripts/build-packs.py` (Python puro) ou `npm run pack` (CLI oficial).
7. **Conferir:** `python scripts/check-assets.py` (toda imagem referenciada existe em `assets/`).
8. **Instalar:** copiar `module.json`, `packs/` e `assets/` para `Data/modules/<id>/`, reiniciar, ativar o módulo, importar a aventura no compêndio e testar fichas, tokens e cenas.
9. **Publicar:** `git tag vX.Y.Z && git push --tags`; o workflow compila e cria a release (`module.json` + `module.zip`); a URL do manifesto fica no README.

## 5. Como o Tormenta20 1.6.7 guarda cada coisa
- Tudo de jogador é **Item**: `race`, `classe`, `poder`, `magia`, `arma`, `equipamento`, `consumivel`, `tesouro`.
- **Raça** = item `race` (modificadores em `system.atributos`) + poderes raciais (`poder`, `tipo: racial`, `subtipo: <raça>`), ligados por `system.grants` com UUID `Compendium.<módulo>.<pack>.Item.<id>` (ids precisam ser fixos).
- **Distinção** = poderes `tipo: distincao` com `subtipo: <nome>` (marca "(Marca)" + poderes), uma subpasta por distinção.
- **Parceiro** = poder geral, subtipo Parceiros, nome "Nome (Parceiro)"; **montaria** = subtipo Montaria. No sistema oficial os parceiros genéricos têm efeitos por nível; os nomeados levam só os bônus fixos como efeito passivo.
- **Arma**: `proficiencia`, `empunhadura`, `proposito`, `criticoM/criticoX`, `propriedades` (`ada agi alo des dup ver hib`); **equipamento**: `tipo` = `acessorio`, `esoterico`, etc.
- **Efeitos (v14)**: documento embutido em `effects` com `type: "base"`, `transfer: true` (passivo) ou `onuse: true` + `abilityUse.custo` (efeito de uso, `disabled: true`). `system.changes = [{key, value, type: add|override, phase: "initial"}]`. Chaves comuns: `system.pericias.<sigla>.bonus`, `system.attributes.defesa.bonus`, `system.attributes.pv.bonus.total`, `pm.bonus.total`, `system.attributes.movement.fly.base`, `dano`, `ataque`. Perícias: acro ades atle atua cava conh cura dipl enga fort furt guer inic inti intu inve joga ladi luta mist nobr perc pilo pont refl reli sobr vont (+ ofícios).
- **Melhorias, encantos e materiais especiais** = efeitos soltos em compêndio **ActiveEffect** (`upgrade.type`: improvement, enchantment, material; `upgrade.itemType`: weapon, armor, shield, esoteric...). Um material pode precisar de um documento por categoria.
- Para saber o formato exato, abrir o código do sistema (`src/packs/*` traz os compêndios oficiais em JSON, `module/data/*` os modelos).

## 6. Cenas e mapas (v14)
- O fundo fica em `levels[0].background.src`, com `initialLevel: "defaultLevel0000"` (modelo em `scripts/dev/scene-v14-modelo.json`, copiado de uma cena exportada do v14). Fora disso: `width`/`height` da imagem, `padding: 0`, `grid.type: 1`, `grid.size` ≈ 300 px (1,5 m, `distance: 1.5`, `units: "m"`), `shiftX/shiftY` = deslocamento da grade, `grid.alpha: 0.2`.
- `gridtools.py` detecta a grade impressa (linhas claras ou escuras, ~4 px) e a **apaga por interpolação**; para mapas sem grade usa a dos irmãos da mesma revista. Versões Roll20 têm 70 px por quadrado.
- Em fichas de criaturas, o token usa o caminho `modules/<id>/assets/aventura-NN/tokens/<slug>.webp`, que vale em qualquer servidor que instale o módulo.

## 7. Leitura dos PDFs (particularidades)
- Revistas 1 a 11: títulos de habilidade em **caixa alta** ("ESCUDO DE ESCAMAS (REAÇÃO)"); da 12 em diante, **Title Case**. `build.mjs` detecta o formato.
- Blocos começam em "NOME ND n"; o nome às vezes vem truncado (precisa da especificação). ND `S` e `S+` (dragões-reis) são gravados à mão.
- Ruído de coluna (letras soltas, ornamento "e" no fim de parágrafo, hifenização) é limpo em `clean()`; milhares como "1.000" são normalizados.
- Texto narrativo que escapa depois de "Tesouro" é descartado; tesouros espúrios (mais de 3) são removidos.
- Ficha sem bloco (só referência a outra revista, desafios de cenário) fica de fora ou vira ator simples.

## 8. Compilador próprio (LevelDB em Python)
`build-packs.py` grava `000003.log` + `CURRENT`, `LOCK`, `LOG` e `MANIFEST-000002` (modelo em `scripts/leveldb-template/`), com CRC32C mascarado validado contra um compêndio que funciona. Itens com efeitos são gravados como `!items.effects!<item>.<efeito>`. A sequência usa o tempo (`time.time()*1000`), para que uma versão nova vença a antiga em um banco já compactado.

## 9. Lições e armadilhas
- Aventura duplicada no compêndio = versão antiga com outro `_id` no servidor. Soluções: **ids fixos** (função `stable()` em `make_adventure.py`) e, se preciso, **renomear o pack** (foi `duelo-de-dragoes` → `aventuras`).
- **Ids de nível superior únicos:** atores, cenas e diários com o mesmo `_id` em aventuras diferentes entram em conflito na importação. Rode `python scripts/dev/normalize_ids.py` depois de montar as aventuras: ids únicos por aventura e pastas-raiz (Atores, Cenas, Diários) compartilhadas por todas, para existir uma só pasta "Duelo de Dragões" no mundo. O gerador de fichas em Node começa sempre da mesma semente, então fichas de aventuras diferentes repetiam ids.
- **Capa da aventura:** página 1 do PDF renderizada em `assets/aventura-NN/capa.webp` (`python scripts/make-covers.py originais`, requer poppler); o campo `img` do documento Adventure aponta para ela.
- **Resumo da aventura:** campos `caption` ("Revista T20, Edição NN, Duelo de Dragões - Título") e `description` do documento Adventure; nas revistas 2 a 16 é a frase de nível sugerido e do quadro "Equilíbrio".
- Cenas importadas sem mapa = formato antigo (`background`); no v14 usar `levels`.
- Fichas: conferir com a revista os números de 2 ou 3 criaturas; habilidades entram só com descrição e custo; ataques naturais usam arma genérica.
- Zips/RARs dentro das revistas precisam ser descompactados antes do conversor. Pastas `webp_converted` só entram se faltar o original.
- Em sandbox sem rede, validar lendo o compêndio de volta (leitor LevelDB) e conferir contagens.
- Comandos longos (>300 s) devem rodar em segundo plano.

## 10. Checklist para uma nova campanha
1. Confirmar o que pode ser publicado e o sistema/versão do Foundry.
2. Reunir revistas/livros (descompactados) e o código do sistema.
3. Listar por aventura: criaturas, tokens, handouts, mapas, Extras (raças, distinções, poderes, itens, magias, parceiros, melhorias).
4. Criar especificações e gerar fichas, cenas, diários.
5. Criar os Extras com descrição e efeitos passivos onde houver bônus fixo.
6. Compilar, rodar `check-assets.py`, testar uma aventura no Foundry, ajustar o molde e repetir nas outras.
7. Registrar o que ficou para revisão em `docs/REVISAR.md`.
8. Publicar a release.
