# Duelo de Dragões (Revista Tormenta20) para Foundry VTT

![Foundry v14](https://img.shields.io/badge/foundry-v14-green)

Módulo para o sistema [Tormenta20](https://gitlab.com/vizael/Tormenta20/) no [Foundry Virtual Tabletop](https://foundryvtt.com/) com o material de apoio da campanha **Duelo de Dragões**, publicada na Revista Tormenta20: atores (NPCs e criaturas), tokens, cenas (mapas) e handouts, organizados por aventura.

> [!IMPORTANT]
> **Projeto de fã, sem fins lucrativos e sem vínculo com a editora.**
> Tormenta 20 é propriedade da [Jambô Editora](https://jamboeditora.com.br/).
> Este módulo não substitui as revistas — seja um apoiador em https://site.jamboeditora.com.br/dragao-brasil/.
>
> **Caso solicitado pela editora esse módulo será tirado do ar imediatamente!**

## Versão
Versão atual: **1.0.0** (veja o `CHANGELOG.md`).

## Instalação

1. Na tela inicial do Foundry, abra **Add-on Modules** e clique em **Install Module**.
2. Cole a URL do manifesto no campo **Manifest URL**:

   ```
   https://github.com/keitan-lend/duelo-de-dragoes-t20/releases/latest/download/module.json
   ```

3. Clique em **Install**, abra o seu mundo de Tormenta20 e ative o módulo em **Manage Modules**.

Instalação manual: baixe o `module.zip` da [última release](https://github.com/keitan-lend/duelo-de-dragoes-t20/releases/latest) e descompacte em `Data/modules/duelo-de-dragoes-t20/`.

## Compatibilidade

- Foundry VTT: v14.
- Sistema: Tormenta20 1.6.7 (que também só roda no Foundry v14).

## O que tem aqui

O módulo traz três compêndios, agrupados na pasta **Duelo de Dragões** da barra de compêndios:

| Compêndio | Tipo | Conteúdo |
|---|---|---|
| Duelo de Dragões - Aventuras | Adventure | uma entrada por aventura, com atores, cenas e handouts |
| Extras: Raças, Distinções, Poderes, Itens, Magias e Parceiros | Item | o que as revistas trazem para os jogadores usarem |
| Extras: Melhorias e Materiais | Efeito | melhorias de arma e materiais especiais das revistas |

### Como fica depois de importar uma aventura

As pastas do Foundry são separadas por tipo de documento, então a mesma árvore aparece em cada aba:

- **Atores:** Duelo de Dragões / 01 - Inverno Inesperado / *(fichas)*
- **Cenas:** Duelo de Dragões / 01 - Inverno Inesperado / *(mapas)*
- **Diários:** Duelo de Dragões / 01 - Inverno Inesperado / *(handouts)*

Os tokens ficam nos arquivos do módulo (`assets/aventura-NN/tokens/`) e são usados pelas fichas.

### Extras para quem mestra outras aventuras

Os Extras são compêndios independentes das aventuras. Para usar só eles, abra o compêndio, arraste o que quiser para a ficha ou use **Importar tudo**, e não importe nenhuma aventura. Subpastas: Raças, Distinções, Poderes, Itens, Magias e Parceiros.

### Aventuras

| # | Aventura | Situação |
|---|---|---|
| 01 | Inverno Inesperado | 9 atores, 3 cenas, 0 handouts |
| 02 | Uma Chama na Escarcha | 6 atores, 3 cenas, 5 handouts |
| 03 | Maldição Álgida | 9 atores, 3 cenas, 6 handouts |
| 04 | Resposta Fria | 7 atores, 3 cenas, 6 handouts |
| 05 | Víbora Enjaulada | 9 atores, 3 cenas, 7 handouts |
| 06 | Promessas Sopradas na Brisa | 9 atores, 3 cenas, 6 handouts |
| 07 | Sombra do Deus Dragão | 14 atores, 2 cenas, 6 handouts |
| 08 | Águas Turvas | 9 atores, 3 cenas, 7 handouts |
| 09 | O Último Sorriso | 13 atores, 3 cenas, 3 handouts |
| 10 | Castelo Escarlate | 11 atores, 3 cenas, 5 handouts |
| 11 | Bruma Ardente | 13 atores, 3 cenas, 4 handouts |
| 12 | A Casa Oculta | 9 atores, 3 cenas, 5 handouts |
| 13 | Ninho Cálido | 9 atores, 3 cenas, 4 handouts |
| 14 | Contos de Durtras | 13 atores, 3 cenas, 5 handouts |
| 15 | Fortaleza Sanguinária | 12 atores, 3 cenas, 6 handouts |
| 16 | Coroa de Fogo | 7 atores, 3 cenas, 4 handouts |
| 17 | O Rei, a Rainha e o Intruso | 12 atores, 3 cenas, 4 handouts |
| 18 | Das Nuvens para o Mar | 9 atores, 3 cenas, 3 handouts |
| 19 | As Trevas Jazem Além da Floresta | 8 atores, 3 cenas, 4 handouts |
| 20 | Duelo de Dragões | 4 atores, 3 cenas, 3 handouts |

## O que NÃO tem aqui

O texto das aventuras. Este módulo é só o apoio de VTT: **é necessário ter as revistas** para mestrar a campanha. Considere apoiar a [Jambô Editora](https://jamboeditora.com.br/), e é preciso ter o Livro Básico de Tormenta20.

<!-- Ajuste este parágrafo conforme a comunicação da Jambô sobre o uso de mapas, tokens e handouts. -->
Mapas, tokens e handouts são usados conforme autorização da Jambô Editora. Este é um projeto independente de fãs, não afiliado à Jambô nem à equipe do sistema Tormenta20 para Foundry.

## Créditos

Continuação do módulo [Revista-T20-Duelo-de-Dragoes](https://github.com/mobguilherme/Revista-T20-Duelo-de-Dragoes), de mobguilherme, que cobriu as aventuras 01 a 10.

## Desenvolvimento

```bash
python scripts/build-packs.py   # packs-src/  ->  packs/   (compila os compêndios; sem Node)
# alternativa com a CLI oficial:  npm install && npm run pack
python scripts/check-assets.py   # confere se todas as imagens usadas pelas aventuras existem em assets/
npm run unpack    # packs/      ->  packs-src/   (extrai depois de editar no Foundry)
python scripts/convert-images.py originais --out assets [--only 11] [--dry-run] [--keep-grid]   # requer: pip install pillow numpy
```

- `packs-src/` guarda o compêndio em JSON, para o Git mostrar o que mudou.
- `assets/` guarda tokens, handouts e mapas em WebP.
- `originais/` é para o material das revistas (PDFs etc.) e está no `.gitignore`: **não deve ir para o Git**.
- Para publicar: `git tag v0.1.0 && git push --tags`. O GitHub Actions compila o compêndio e cria a release com `module.json` e `module.zip`.
