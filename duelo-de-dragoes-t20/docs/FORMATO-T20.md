# Como o Tormenta20 guarda cada coisa no Foundry

Levantado lendo os compêndios do Suplementos de Arton e depois o código-fonte e os compêndios do sistema Tormenta20 1.6.7 (que só roda no Foundry v14). Os efeitos estão em `EFEITOS.md`.

Tudo o que é de jogador é **Item**. Os tipos de item vistos: `race`, `classe`, `poder`, `magia`, `arma`, `equipamento`, `consumivel`, `tesouro`.

| O quê | Tipo do item | Como se distingue |
|---|---|---|
| Raça | `race` | modificadores em `system.atributos` (for, des, con, int, sab, car) e `system.grants` |
| Poder racial | `poder` | `system.tipo = "racial"`, `system.subtipo = <nome da raça>` |
| Distinção (cada poder dela) | `poder` | `system.tipo = "distincao"`, `system.subtipo = <nome da distinção>` |
| Poder geral / de classe | `poder` | `system.tipo = "geral"` ou `"classe"` |
| Poder concedido por deus | `poder` | `system.tipo = "concedido"` |
| Origem regional (Atlas) | `poder` | `system.tipo = "origem"` |
| Complicação | `poder` | `system.tipo = "complicacao"` |
| Parceiro, montaria, familiar | `poder` | geral (parceiro e montaria) ou de classe (familiar); o nome leva o tipo: "Carcaju (Parceiro)", "Montaria: Leão", "Pakk (Familiar)" |
| Magia, arma, equipamento, consumível, artefato | `magia`, `arma`, `equipamento`, `consumivel`, `tesouro` | |

## Ligações
- A raça aponta para os poderes raciais em `system.grants`, por UUID do compêndio: `Compendium.<id-do-módulo>.<pack>.Item.<id-do-item>`. Para isso funcionar os `_id` precisam ser fixos. Neste projeto o id do módulo é `duelo-de-dragoes-t20` e o pack é `extras-itens`.
- Muitos itens têm Active Effects embutidos (automação). Eles ficam em `items.effects` dentro do pack.

## Pastas dentro do compêndio
O Suplementos usa pastas aninhadas e um prefixo do livro: "AdA - Parceiros", "AdA - Raças (Itens)" e "AdA - Raças (Poderes) / Pteros", "Distinções - DdA / Cavaleiro da Luz". Para as distinções, há uma pasta por distinção com os seus poderes.

## Para este projeto
- Raça Naidora: 1 item `race` + poderes raciais (`poder`, `racial`, subtipo "Naidora").
- Distinção Cavaleiros Cerúleos: poderes `poder`, `distincao`, subtipo "Cavaleiros Cerúleos" (a marca e os cinco poderes), numa subpasta de Distinções.
- Parceiros: itens `poder` geral, subtipo "Parceiros", nome "Nome (Parceiro)".

## Melhorias e materiais
São efeitos soltos em um compêndio do tipo `ActiveEffect` (chave `!effects!<id>`), não itens. Veja `EFEITOS.md`.

## Armas e equipamentos (campos úteis)
- Arma: `system.proficiencia` (simples, marcial, exotica, fogo...), `empunhadura` (leve, uma, duas), `proposito` (corpo-a-corpo, disparo, arremesso...), `criticoM`/`criticoX`, `preco`, `espacos`, e `propriedades` com as chaves `ada` (adaptável), `agi` (ágil), `alo` (alongada), `des` (desajeitada/desbalanceada), `dup` (dupla), `ver` (versátil), `hib` (híbrida).
- Equipamento: `system.tipo` = `acessorio`, `esoterico`, `leve`, `pesada`, `traje`, `ferramenta` ou `escudo`.
