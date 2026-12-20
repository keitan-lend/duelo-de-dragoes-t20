# Como os atores das aventuras novas são gerados

Os atores da aventura 11 (e das próximas) saem dos blocos de estatística dos PDFs, usando o **parser de fichas do próprio sistema Tormenta20 1.6.7** (`module/apps/statblock-parser.mjs`), executado fora do Foundry. Assim os números (Defesa, perícias, ataques) seguem a lógica do sistema.

## Fluxo
1. `scripts/dev/statblocks.py` recorta as colunas do PDF (poppler/pdftotext) e extrai cada bloco "NOME ND n".
2. `scripts/dev/statblock-harness/` (Node 20+) simula o mínimo do Foundry e roda o parser do sistema. Ele precisa da pasta do sistema 1.6.7 (ajustar `SYS` em `env.mjs`).
3. `build.mjs` junta o resultado do parser com a interpretação própria de: habilidades (textos em maiúsculas), magias, imunidades e reduções de dano, ataques naturais e deslocamento.
4. `scripts/dev/make_adventure.py` (com um arquivo de configuração por aventura; `make_adventure11.py` foi o primeiro) monta o documento Adventure (atores, cenas, diários, pastas) em `packs-src/`.
5. `scripts/dev/detect_grid.py` mede a grade impressa de cada mapa (tamanho e deslocamento).

## Dois formatos de ficha
As revistas 1 a 11 usam títulos de habilidade em **caixa alta** (ex.: "ESCUDO DE ESCAMAS (REAÇÃO)"). A partir da 12, os títulos vêm em **Title Case** seguidos do texto ("Ataque Furtivo Uma vez por rodada..."). `build.mjs` detecta o formato e usa a segmentação correspondente; no segundo caso o título é separado do texto pela primeira palavra que começa uma frase ou pelo nome da própria criatura.

Para as aventuras 1 a 10, `scripts/dev/update_old_adventure.py` aplica o mesmo fluxo sobre o documento original: regenera as fichas, mantém os atores sem bloco, liga os tokens locais, cria cenas e diários e corrige a grafia da pasta da aventura 10. `scripts/dev/map_cfg_old.py` mede a grade dos mapas dessas aventuras.

Depois de gerar as aventuras, `scripts/dev/polish_actors.py` faz a limpeza final (idempotente): ataques naturais sem as propriedades da Adaga, nomes com hifenização ou texto truncado, e itens espúrios de tesouro. `normalize_ids.py` garante ids únicos entre as aventuras.

## O que vem pronto
Atributos, PV, PM, Defesa, resistências (FORT/REF/VON), perícias, deslocamento, tipo e tamanho, ataques (arma do compêndio quando existe), equipamento, tesouro, habilidades com a descrição da revista e magias do compêndio do sistema.

## Limites conhecidos (conferir no Foundry)
- Habilidades da revista entram só com descrição e execução/custo em PM; rolagens de dano e CDs dentro do texto não viram rolagem automática.
- Ataques naturais (mordida, ferrão, garras) usam uma arma genérica com o dano da revista.
- "Resistência a magia", "evasão" e outros benefícios entram só como texto.
- O Stridnix não tem linha de tipo no PDF; o tipo ficou no padrão do modelo.
- O primeiro teste serve para ajustar o fluxo antes de repetir nas outras aventuras.

## Cenas e mapas
- As cenas usam o formato do **Foundry v14** (o fundo fica em `levels[0].background.src`), copiado de uma cena exportada do v14 (`scripts/dev/scene-v14-modelo.json`).
- O ideal é usar o mapa **sem grade** e deixar o Foundry desenhar a grade. As revistas 2 a 5 e 8 a 10 trazem a versão "sem grid" (o conversor a usa). Nas demais (1, 6, 11 a 20) só existe a versão com a grade impressa: o conversor (`scripts/convert-images.py`, com `scripts/gridtools.py`) **detecta e apaga as linhas** por interpolação (as linhas têm cerca de 4 px) e grava o tamanho e o deslocamento da grade no `assets/index.json`. Use `--keep-grid` para manter a grade impressa.
- Cada cena usa grade quadrada de ~300 px (1,5 m por quadrado), com o deslocamento medido em cada mapa; a grade do Foundry aparece com transparência 0,2.
- Requer `pip install pillow numpy`.
