# Como os atores das aventuras novas são gerados

Os atores da aventura 11 (e das próximas) saem dos blocos de estatística dos PDFs, usando o **parser de fichas do próprio sistema Tormenta20 1.6.7** (`module/apps/statblock-parser.mjs`), executado fora do Foundry. Assim os números (Defesa, perícias, ataques) seguem a lógica do sistema.

## Fluxo
1. `scripts/dev/statblocks.py` recorta as colunas do PDF (poppler/pdftotext) e extrai cada bloco "NOME ND n".
2. `scripts/dev/statblock-harness/` (Node 20+) simula o mínimo do Foundry e roda o parser do sistema. Ele precisa da pasta do sistema 1.6.7 (ajustar `SYS` em `env.mjs`).
3. `build.mjs` junta o resultado do parser com a interpretação própria de: habilidades (textos em maiúsculas), magias, imunidades e reduções de dano, ataques naturais e deslocamento.
4. `scripts/dev/make_adventure11.py` monta o documento Adventure (atores, cenas, diários, pastas) em `packs-src/`.
5. `scripts/dev/detect_grid.py` mede a grade impressa de cada mapa (tamanho e deslocamento).

## O que vem pronto
Atributos, PV, PM, Defesa, resistências (FORT/REF/VON), perícias, deslocamento, tipo e tamanho, ataques (arma do compêndio quando existe), equipamento, tesouro, habilidades com a descrição da revista e magias do compêndio do sistema.

## Limites conhecidos (conferir no Foundry)
- Habilidades da revista entram só com descrição e execução/custo em PM; rolagens de dano e CDs dentro do texto não viram rolagem automática.
- Ataques naturais (mordida, ferrão, garras) usam uma arma genérica com o dano da revista.
- "Resistência a magia", "evasão" e outros benefícios entram só como texto.
- O Stridnix não tem linha de tipo no PDF; o tipo ficou no padrão do modelo.
- O primeiro teste serve para ajustar o fluxo antes de repetir nas outras aventuras.

## Cenas
Os mapas da revista 11 têm a grade impressa (quadrados de ~300 px). Cada cena usa o tamanho 300, com o deslocamento medido por `detect_grid.py`, e a grade do Foundry fica invisível (transparência 0) mas ativa para encaixe. As cenas foram gravadas no formato clássico de fundo (`background.src`). O Foundry v14 trouxe "Scene Levels", então confira se o fundo aparece.
