# O que conferir nas aventuras 11 a 20

Gerado a partir dos PDFs com o parser de fichas do sistema (veja `ATORES.md`). A 11 e a 12 já foram testadas no Foundry v14 (cenas, mapas, atores). As demais seguem o mesmo fluxo, mas ainda não foram abertas no Foundry.

## Fichas conferidas na 1.0.2
- **14 e 16, Stridnix; 16 e 20, Sckhar; 18, Benthos; 19, Zadbblein; 20, Beluhga (três versões) e Edauros:** refeitas a partir do bloco do PDF com `scripts/dev/fix_fichas.py` (atributos, perícias, Defesa, PV/PM, sentidos, imunidades, RD, ataques, tesouro, habilidades e magias com custo e execução da revista). Conferir apenas os números de rolagem no Foundry.
- **20, Beluhga, a Dragoa-Rainha do Gelo (ND S, 2.400 PV):** ficha nova, que faltava. A Voz de Kallyadranoch usa as mesmas magias dela, como diz o bloco.
- **Magias da revista sem equivalente no sistema** (Dardo Gélido, Talho Invisível de Edauros, Crânio Voador de Vladislav e Transformação em Dragão) agora são itens `magia` completos, com custo, execução, dano e resistência lidos da revista. **Círculo, escola e alcance foram estimados** (Dardo Gélido e Crânio Voador 2º, Talho Invisível 3º, Transformação em Dragão 5º); ajuste se tiver o valor oficial.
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

## Pendências da 1.0.3 (precisam da revista)
- Recarga sem a condição: Cultista de Kallyadranoch (02 e 07), Kallyagrai do Ácido Superior (12), Kallyagrai da Eletricidade (15).
- Sir Jann Marlinor e a versão Traidor (06): descrição de Raio Arcano.
- Golem de Kallyagrai (15): o texto de Coração de Dragão termina cortado.
- Ogra Escravizada (05): o nome da habilidade "Vontade" está truncado.
- Stridnix (14, 16): Médio com token 2×2; conferir se é intencional.
