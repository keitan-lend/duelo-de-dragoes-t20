# O que conferir nas aventuras 11 a 20

Gerado a partir dos PDFs com o parser de fichas do sistema (veja `ATORES.md`). A 11 e a 12 já foram testadas no Foundry v14 (cenas, mapas, atores). As demais seguem o mesmo fluxo, mas ainda não foram abertas no Foundry.

## Fichas com leitura incompleta
- **14, Stridnix:** não foi possível ler a linha de atributos (bloco extenso). Conferir atributos e perícias.
- **16, Sckhar (Dragão-Rei do Fogo), 18, Benthos e 19, Zadbblein:** ND "S" ou "S+" gravado à mão; conferir atributos e perícias de cada dragão-rei.
- **20, Beluhga (a Voz de Kallyadranoch):** atributos e tesouro não foram lidos.
- **20, Dragoa-Rainha e Edauros:** magias "Dardo Gélido" e "Talho Invisível" não existem no compêndio do sistema e entraram como itens genéricos.
- **Nomes deduzidos** (o PDF trunca o título em alguns blocos): 20, "Beluhga, Dragoa-Rainha do Gelo e da Luz" e "Edauros, Dragão de Kallyadranoch"; 19, "Zadbblein (Rainha das Florestas)"; 16, "Sckhar (Dragão-Rei do Fogo)".

## Fichas deixadas de fora
- 12: "Apagar o incêndio" (desafio de cenário, não criatura).
- 18: Sir Aegoron, Dame Lia, Dennis Stramm e Hanalendariana são só referências a revistas anteriores (sem ficha nova).
- 14: Ayriniss, Família Forjardente e Família Quiessen (sem bloco de estatística); 19: Mzzileyn, Tarso (idem).
- 17: Clériga de Kally (token sem bloco correspondente).

## Tokens
- **Sem imagem (ícone padrão):** Lorde Seyrus, Lorde Zayrren, Serpe de Fogo e Amazona de Pedra (14); Akennaris e Alastor Vert (15); Horda de Kallyagrai da Eletricidade (18); Horda de Kallyagrai das Trevas (19).
- **Imagem reaproveitada de outra aventura:** Mari Labareda e Stridnix (13), Edauros (17) e Sckhar (16) nas aventuras 14 e 20.
- **20:** não há tokens; as duas Beluhga usam a arte dos handouts.
- Gêmeos Hassaram e Kazirim (14) compartilham a mesma ficha.

## Mapas e grades
- **Estrada (13)** e **Encostas Uivantes 2 e Saguão (20)** não têm grade impressa; a grade da cena herda o tamanho (300 px) e o deslocamento dos mapas irmãos. Conferir o alinhamento.
- **Encostas Uivantes 1 (20)** só existe na versão reduzida do Roll20 (560×700, 70 px por quadrado); ela ficará pequena e sem nitidez.
- Em todos os mapas com grade impressa o conversor apaga as linhas; use `--keep-grid` para mantê-las.

## Aventuras 1 a 10 (refeitas a partir das revistas)
- **As fichas do módulo original foram substituídas** pelas geradas a partir dos PDFs, para ficarem completas e no formato do sistema 1.6.7. Foram mantidos do original: Doce, Nicanor, Orendir, Safira e Zaldrin (01, fichas simples), a "Jornada para Tyros" e o Zarllach Fariell (10). Nita e Trobo (03) entram como atores simples, sem ficha, porque a revista não traz bloco para eles.
- **Duplicatas de personagem:** Sir Jann Marlinor (Traidor, 06) e Zakkrad (Aliado, 09) reaproveitam a ficha do personagem normal, com o token da variante.
- **Tokens sem imagem (ícone padrão):** Veskaranda (08); Amarthanaradan, Jagunço, Gatuno Mestre e Sacerdote de Hyninn (09). Na 09, Acácia, Alvólis, Ária, Capitão Tabalinn e Dame Lia usam os tokens da 08.
- **Saqueadores (01):** não deu para saber qual token é o do escudo e qual é o das machadinhas; ficaram "saqueador" para as machadinhas e "saqueadora" para o escudo. Trocar se estiver invertido.
- **Mapas:** nas revistas 2, 3, 4 e 10 a versão "sem grid" tem só 608 px de largura, então o conversor usa a versão de impressão (2534 px) e apaga a grade. Na 01 nenhum mapa tem grade impressa detectável (usei 300 px e o deslocamento padrão). Na 07 a "Masmorra (Mestre)" assume a mesma grade fina (≈38 px) da versão de jogadores.
- **Hanalendariana (06 e 07):** aparece nas duas, como no texto das revistas.

## Capas
Todas as 20 aventuras usam a capa da própria revista (página 1 do PDF, renderizada em `assets/aventura-NN/capa.webp`). Elas já vêm no módulo; para refazê-las use `python scripts/make-covers.py originais`.
