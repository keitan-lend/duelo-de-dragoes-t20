> **Situação:** as aventuras 1 a 10 foram refeitas a partir das revistas (veja `REVISAR.md`). As fichas com bloco de estatística foram regeneradas com o parser do sistema, o que já inclui as faltas e os nomes oficiais listados abaixo (Cultistas na 02, Nita e Trobo na 03, Sir Aegoron na 06, Uriel e Serpes na 07, Dame Lia nas 08 a 10, Acácia, Alvólis, Ária e Capitão Tabalinn na 09, Mari Labareda completa na 10, nomes oficiais na 05 e grafias da 10). Os tokens agora são locais (`assets/`), com cenas e handouts por aventura. Itens que continuam pendentes estão em `REVISAR.md`.

# Correções do compêndio existente (aventuras 01–10)

Levantadas a partir do módulo original (Foundry 13.350 / Tormenta20 1.5.015) e conferidas com os PDFs das revistas 1 a 10 e com as pastas de tokens e handouts.

## Geral
- [ ] Trocar as 151 imagens do imgur por arquivos em `assets/` (usar `assets/index.json`).
- [ ] Importar no Foundry V14 com Tormenta20 1.67, conferir fichas (ataques, perícias, magias) e reexportar (`npm run unpack`).
- [ ] Padronizar nomes: pastas "NN - Título", atores com iniciais maiúsculas (ex.: "Kallyagrai do fogo inferior").
- [ ] Dame Lia está nas listas de NPCs das revistas 5 a 10 (ND 6 na 5 e na 10; a ficha evolui), mas o compêndio só a tem em 05, 06 e 07, e as três cópias usam a mesma imagem. O token muda a cada revista ("Dame Lia", "Dame Lia 2" na 07, "Dame Lia 3" na 08...). Criar uma ficha por aventura (05 a 10) com o token certo.
- [ ] Orendir, Safira, Nicanor e Zaldrin (parceiros) aparecem nas revistas 1 a 4, mas existem só na aventura 01.
- [ ] Personagens que se repetem (Carcaju 02/03, Kallyagrai do Frio Inferior 01/03, Hanalendariana e Cavaleiro Iniciante 06/07): como é campanha do nível 1 ao 20, repetir é esperado; conferir se cada cópia reflete o nível da aventura.

## Por aventura

**01** — sem pendências além das gerais.

**02**
- [ ] Falta "Cultistas de Kallyadranoch" (na lista de NPCs da revista; token e handout existem).
- [ ] "Capanga" usa a mesma imagem de "Bárbaro Púrpura" (08); conferir.

**03**
- [ ] Faltam Nita (druida hynne; token e handout existem) e Trobo (criatura do Livro Básico, p. 262; só token e handout).

**04**
- [ ] Handout "Aperelho de mana": typo no nome do arquivo original (o token é "Aparelho de Mana").

**05**
- [ ] "Soldado Purista" está na lista da revista 5, mas o compêndio só o tem na 06.
- [ ] Nomes oficiais: "Sargento-mor Purista" e "Bando de Mineiros Bêbados" (arquivos dos tokens: "Sargento Purista" / "Mineiro Bêbado").

**06**
- [ ] Falta Sir Aegoron (ficha na p. 18 da revista; token e handout existem). O compêndio só o tem na 07.
- [ ] Existe token "Sir Jann Marlinor TRAIDOR" (variante); considerar um segundo ator ou imagem alternativa.
- [ ] A pasta de tokens tem "Recruta Purista"; a revista traz "Soldado Purista" (ND 1) em Tropas Puristas. Conferir qual ficha a 06 usa.

**07**
- [ ] Faltam Uriel (ficha na p. 25; token e handout existem) e Serpes do Culto (p. 25).
- [ ] Faltam Cavaleiro Iniciante e Hanalendariana na lista da 07 (p. 20 e 22); tokens existem na pasta da 07. Também há token "Serpe".
- [ ] "Kobold Patrulheiro" (ND 1/2) e "Patrulha Kobold" (ND 4) estão corretos (seção Kobolds Seguidores de Kallyadranoch).
- [ ] Mapa: a pasta tem "Masmorra Mestre" (versão do mestre) e "Masmorra Tabletop" (com e sem grid) além de um PDF de impressão. Montar uma cena para cada.

**08**
- [ ] Falta Dame Lia (p. 25, token "Dame Lia 3").
- [ ] Veskaranda não tem token nem handout na pasta; a arte veio do autor original (`tokenizer/npc-images/...`, que só existe no mundo dele). Precisa de arte substituta ou de um token genérico.
- [ ] Tokens "Ária1" e "Ária2" para os atores Ária e Aranzirius; conferir qual é qual.

**09**
- [ ] Faltam Acácia, Alvólis, Ária/Aranzirius, Capitão Tabalinn e Dame Lia, que estão na lista de NPCs da 09 (reaproveitados da 08).
- [ ] Os atores Amarthanaradan, Gatuno Mestre, Jagunço e Sacerdote de Hyninn (ND 2) existem na revista, mas a pasta de tokens só tem Moggo Navalha, Trina, Zakkrad e "Zakkrad (aliado)". Origem das imagens atuais desconhecida.

**10**
- [ ] Pasta "Castelo **Escalarte**" -> "Castelo Escarlate".
- [ ] "Kallyagrai do **fogo** inferior/superior" -> "Kallyagrai do Fogo Inferior/Superior".
- [ ] Falta Dame Lia (p. 20, ND 6).
- [ ] "Clérigo de Kally" -> "Clériga de Kallyadranoch" (nome na revista; token "Clérigos de Kallyadranoch"); "Duplo" -> "Duplo Cultista".
- [ ] Mari Labareda tem ficha na revista (p. 24) e está sem nenhum item no compêndio: completar. (Zarllach Fariell não tem ficha: o duplo se passa por ele; pode ficar como NPC simples.)
- [ ] Handouts: o arquivo "Barão Fariel" tem grafia diferente da revista ("Fariell"); o arquivo "Marissa labareda" não bate com "Mari Labareda".
- [ ] "Jornada para Tyros" é um desafio real da revista (ND 9); só tem ícone padrão do Foundry.
