# Histórico de versões

## 1.0.3
- Removidos das fichas trechos da narrativa, quadros do mestre, legendas e cabeçalhos de página.
- Habilidades fundidas separadas; itens "Recarga" soltos juntados à habilidade certa.
- CD das habilidades e magias conforme o texto da ficha, com o teste de resistência preenchido.
- Criaturas mortas-vivas com o tipo correto; Colossais com token 6×6.
- Limpeza: cópia antiga do projeto e pack de fontes obsoleto removidos.
- Script `scripts/dev/fix_correcoes.py` (idempotente) para repetir depois de reconstruir as aventuras.

## 1.0.2
- **Fichas dos dragões e de Stridnix refeitas** a partir dos blocos das revistas: Stridnix (14, 16), Sckhar (16, 20), Benthos (18), Zadbblein (19), as três Beluhga e Edauros (20). Atributos, perícias, sentidos, imunidades, redução de dano, tesouro, habilidades (incluindo Aura Aterradora e as que faltavam) e magias com custo de PM e execução corretos.
- **Nova ficha:** Beluhga, a Dragoa-Rainha do Gelo (20).
- **Magias customizadas completas:** Dardo Gélido, Talho Invisível de Edauros, Crânio Voador de Vladislav e Transformação em Dragão deixam de ser itens genéricos.
- Script `scripts/dev/fix_fichas.py` (idempotente) para repetir a correção depois de reconstruir as aventuras.

## 1.0.0
Primeira versão completa da campanha **Duelo de Dragões** (Revista Tormenta20, edições 1 a 20) para Foundry VTT v14 com o sistema Tormenta20 1.6.7.

- **Compêndio "Duelo de Dragões - Aventuras":** as 20 aventuras, cada uma com atores, cenas, handouts, resumo e capa.
  - Aventuras 1 a 10 refeitas a partir das revistas (fichas completas, tokens locais, cenas e handouts) sobre a base do módulo de mobguilherme.
  - Aventuras 11 a 20 novas.
- **Cenas no formato v14**, com mapas sem grade impressa (a grade do Foundry fica por cima, ~300 px por quadrado de 1,5 m).
- **Compêndio "Extras: Raças, Distinções, Poderes, Itens, Magias e Parceiros":** Naidora, Cavaleiros Cerúleos, armas e artefatos das revistas, parceiros e montarias nomeados, com descrições e efeitos passivos onde há bônus fixo.
- **Compêndio "Extras: Melhorias e Materiais":** melhorias de arma (Guarda e Tesoura) e o material Quitina Razza.
- Instalação por manifesto (URL no README) e release automática por tag.

Pendências conhecidas: veja `docs/REVISAR.md`.
