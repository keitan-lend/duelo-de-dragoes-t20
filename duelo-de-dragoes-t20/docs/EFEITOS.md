# Efeitos (Active Effects) no Tormenta20 1.6.7

Levantado lendo o código-fonte e os compêndios do sistema (zip `Tormenta20-v1.6.7`). **O sistema 1.6.x só roda no Foundry v14** (`system.json`: mínimo, verificado e máximo = 14).

## Formato do efeito (v14)
Um efeito é um documento embutido no item (`effects`), com `type: "base"`, `transfer: true` e estes campos em `system`:
- `changes`: lista de `{ key, value, type, phase: "initial", priority: null }`, com `type` = `add` ou `override`.
- `onuse` (true = efeito de uso, ativado pelo jogador) e `abilityUse` (`custo` em PM, `types`: `self`, `attack`, `skill`, `spell`...). Efeitos de uso começam `disabled: true`.
- `aura`, `upgrade` (para melhorias e encantos de armas: `type` = improvement, enchantment, curse, material, innovation; `itemType` = weapon, armor, shield...), `targets`, `status`.

Chaves de `changes` mais usadas:
- `system.attributes.defesa.bonus`, `system.pericias.<sigla>.bonus` (ex.: `refl`, `perc`, `mist`), `system.attributes.movement.fly.base`
- `dano` e `ataque` (aceitam número ou dado, ex.: `"1d8"`), `system.tracos.resistencias.<tipo>.bonus`

## Padrões copiados do sistema
- Bônus passivo: Sentidos Élficos do Elfo (`system.pericias.mist.bonus` e `perc.bonus`, efeito sempre ativo).
- Voo pago com PM: Asas de Borboleta da Sílfide (efeito de uso, `custo` 1, `types: ["self"]`, `movement.fly.base` override).
- Dano extra ao atacar: Investida Destruidora (efeito de uso, `custo` 2, `types: ["attack"]`, `dano` = `"2d8"`).

## O que já tem efeito neste módulo
| Item | Efeito |
|---|---|
| Sentidos Élficos (Naidora) | +2 em Misticismo e Percepção (passivo). A visão na penumbra não tem campo. |
| Asas Emplumadas (Naidora) | Efeito de uso, 1 PM: voo 12 m, +2 Defesa e +2 Reflexos. |
| Investida Cerúlea | Efeito de uso, 1 PM, ataque: +1d8 de dano. O aumento por outros poderes de cavaleiro cerúleo não é automático. |
| Parceiros nomeados | Efeitos passivos (sempre ativos) para os bônus numéricos da descrição: Orendir (+2 Diplomacia, +2 Intuição), Nicanor (+2 Adestramento, +2 Percepção), Safira (+2 Atuação, +2 Ofício artesão), Violeta (+4 Iniciativa, Percepção e Sobrevivência), Vitrúvio (+4 Diplomacia), Hanalendariana (+4 Defesa e Iniciativa) e Koivus (+4 Defesa e Intimidação). O que é condicional (ataque corpo a corpo, resistências, magias, ofício vidreiro) fica só na descrição. |
| Pentalépide e Hexalépide | +2 e +6 na Defesa (passivo, ao empunhar). A resistência a dragões e a CD de magias arcanas ficam só na descrição. |
| Coração de Dragão | +2 PV e +2 PM, sempre ativo (`system.attributes.pv.bonus.total` e `pm.bonus.total`). O limite de parceiros não tem campo. |

## O que não tem automação (e por quê)
- Alma das Nuvens: bônus só contra encantamento, o sistema não tem campo para isso.
- Voar é Viver (marca): as asas são da montaria, não de quem monta.
- Coroa das Serpes, Katar, Método Zaratt, Lança do Guerreiro Dragão e Cetro do Poder Usurpado: bônus condicionais ou concessão de poderes; sem efeito por enquanto.
- Acrobacia Aérea, Criar o Firmamento, Nuvem de Aço e Proteger Sempre: dependem de condições (montaria voadora, adjacência, testes) que o sistema não calcula sozinho.

## Melhorias e materiais
O sistema guarda melhorias, encantos e materiais especiais como efeitos soltos (compêndio do tipo ActiveEffect), com `upgrade.type` = `improvement`, `enchantment` ou `material` e `itemType` = tipos de item aceitos. Este módulo tem um compêndio assim ("Extras: Melhorias e Materiais"):
- **Guarda** (#11): +1 Defesa automático. **Tesoura** (#11): só descrição.
- **Quitina Razza** (#19): três documentos (arma, armadura e escudo, esotérico), só descrição, porque os bônus variam com a quantidade de peças.

## Parceiros
Os parceiros nomeados deste módulo têm só descrição, sem efeitos. No sistema oficial, parceiros são itens genéricos por tipo (Ajudante, Combatente, Fortão... e "Montaria: Cavalo"), com efeitos separados para iniciante, veterano e mestre. Parceiros nomeados só valem a pena quando a revista dá um benefício próprio (Dame Lia, Mari Labareda, Mojo'sarindi, Hanalendariana...).
