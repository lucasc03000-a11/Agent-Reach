# Lições dos palpites (atualizado em 24/11/2026)

Registro completo em `registro_palpites.csv` (61 palpites de 13 a 23/11; 28 certos, 46%).

## Acerto por método

| Método | Acertos | Leitura |
|---|---|---|
| Médias de 1º quarto ("abaixo") | 5 de 6 | Bom, mas o padrão perdeu força depois de 16/11 (48% em 25 jogos) |
| Frequência do jogador na temporada | 3 de 6 | Apostas com 80%+ de acerto no histórico: 2 de 2. Com 70% a 77%: 1 de 3 |
| Tendência dos times em totais | 7 de 15 | Sem valor: teste em 134 jogos desta temporada mostrou que times que ficam "abaixo" em 65%+ das vezes ficaram abaixo em só 43% no jogo seguinte |
| Favorito pela linha | 11 de 24 | Abaixo do esperado (~65%); azar contribui, mas favorito não é aposta segura |
| Handicap com margem | 1 de 4 | Não usar sem cotação conferida |
| Ritmo ao vivo | 1 de 3 | Jogos apertados no fim aceleram com faltas; não confiar no ritmo do 4º quarto |

## Regras daqui para a frente

1. **Totais por tendência dos times: não indicar.** Tratar a linha da casa como 50/50 e só falar de total quando a 1win oferecer linha com 4+ pontos de margem a uma cotação acima da mínima.
2. **Jogadores: só indicar "acima" quando o jogador passou da linha em 80% ou mais dos jogos da temporada e também em 8 dos últimos 10**, com minutos estáveis (30+ por jogo). Descartar quem oscila de minutos (Hachimura) ou depende de arremesso de 3 contra defesa forte (Porter Jr.).
3. **Não apostar contra um jogador em boa fase só porque a média está perto da linha** (McDaniels fez 50 em pontos + rebotes + assistências).
4. **Favoritos: nunca chamar de "seguro".** Mesmo com 75% de chance, perdem 1 em cada 4; em dupla, perdem quase metade das vezes.
5. **Ao vivo:** em jogo apertado no fim, somar uns 8 a 10 pontos ao ritmo, por causa das faltas.
6. **Antes de indicar, conferir lesões perto do horário do jogo** (Wembanyama, Fox, Zion, Towns e Anunoby mudaram linhas em cima da hora).
7. **Registrar cada palpite e o resultado em `registro_palpites.csv`** para medir de novo a cada semana.

## Método de totais (`metodo_totais.py`), testado em 24/11/2026

Teste dia a dia, sem olhar o futuro, em 875 jogos com linha (695 da temporada passada e 180 desta):

| Temporada | Acertos | Erros | % acerto |
|---|---|---|---|
| 2025-26 | 370 | 325 | 53,2% |
| 2026-27 | 98 | 82 | 54,4% |
| Total | 468 | 407 | 53,5% |

- Para empatar a odd 1,85 é preciso 54,1%; o método fica praticamente no empate.
- Filtrar só os jogos de "mais confiança" não melhorou de forma consistente (ruído).
- O que o modelo aprendeu: jogos de times com totais altos nos últimos 5 tendem a voltar para baixo; times em noites seguidas (B2B) puxam para cima; a tendência da liga nos últimos 14 dias continua.
- A projeção simples pelas médias dos times, sozinha, acertou só 48,7%.

## Placar por tipo de aposta (24 a 27/11, R$ 100 cada, odds do VelvetSpin)

| Tipo | Apostas | Acertos | Resultado |
|---|---|---|---|
| Totais pelo método (linha principal) | 10 | 9 | +R$ 709 |
| Lado favorito indicado | 5 | 5 | +R$ 191 |
| Jogadores pela regra de 80% | 14 | 9 | ≈ R$ 0 |
| Jogadores fora da regra | 7 | 3 | −R$ 201 |
| 1º quarto / 1º tempo | 3 | 1 | −R$ 115 |

Regras novas (aplicadas em `analise_dia.py`, rodado por `rodar_dia.sh AAAAMMDD PASTA`):
- Totais: só na linha principal e só quando o método passa de 54% para um lado.
- Lado favorito: vencedor ou handicap que aumenta a chance do favorito, com odd 1,30+, o de melhor valor.
- Jogadores: 80%+ na temporada, 8+ nos últimos 10, 28+ minutos nos últimos 5 jogos e odd 1,60+ (corta os "abaixo de 1,5 roubos" a 1,40, que um único lance derruba).
- Preferir apostas simples a múltiplas grandes.

## 28/11 (R$ 100 cada, odds do VelvetSpin)

- Totais pelo método: 0 de 3 (Nets x Hornets 234, Thunder x Bucks 230, 76ers x Rockets 224) → −R$ 300. Placar dos totais desde 24/11: 9 de 13.
- Lado favorito: 3 de 5 (Magic +2,5, Pacers +6,5, Rockets ✅; Hornets +1,5 e Thunder ❌) → −R$ 111.
- Jogador pela regra: Sengun bola de 3 ❌ (0 de 2; tentou poucas, como alertado). Fora da regra: Amen 14,5 ✅ (20).
- Lição: a regra dos 80% em linhas de 0,5 depende do volume de tentativas; Sengun tenta ~2 bolas de 3 por jogo, chance real ~75%, não 88%.
- Lição: desfalques do lado mais fraco (Bucks sem Herro, Kuzma e Jaquez) não garantem o favorito; o Thunder também estava sem Jalen Williams.

## Melhorias de 29/11 (testadas antes de usar)

Dados novos: 4 temporadas de jogos (3.980) e estatísticas de cada jogador em cada jogo
(`boxscores.py`, ~104 mil linhas). As temporadas 2023-24 e 2024-25 vieram sem linhas das
casas na ESPN, então servem para treinar o modelo de jogadores, não para testar totais.

**Totais com desfalques** (`desfalques.py` + `metodo_totais.py`): dois sinais novos, os
pontos dos titulares fora hoje e a diferença para os 5 jogos anteriores (a forma recente
foi feita com outro elenco). Teste dia a dia em 903 jogos com linha:

| Regra | Apostas | Acerto | Lucro por aposta (odd 1,87) |
|---|---|---|---|
| Antigo, 54%+ | 499 | 54,9% | +2,7% |
| Novo, 54%+ | 597 | 56,8% | +6,2% |
| Os dois passam de 54% e concordam | 338 | 57,7% | +7,9% |

Ressalva: na temporada atual (208 jogos) o novo ficou pior que o antigo; na passada
(695 jogos), melhor. A amostra maior favorece o novo. No histórico, "titular fora" é
quem não jogou, o que inclui alguns cortes de última hora que não se sabia antes.

**Handicap com desfalques**: 49,7% contra o handicap da ESPN em 903 jogos. Sem valor;
o lado favorito fica só como complemento, não como aposta.

**Jogadores** (`modelo_jogadores.py`): minutos pelo papel (titular ou reserva), colegas
fora, risco de goleada e chance calibrada. Contra linhas "de mentira" (média recente),
erra menos que a regra dos 80% em todas as estatísticas e a chance prevista bate com o
real (70-75% previsto → 73,8% real). Mas contra as **odds reais do VelvetSpin** de 25,
27 e 28/11 (~1.200 linhas), as chances da casa previram melhor que o modelo (log-loss
0,677 contra 0,699) e as apostas indicadas perderam (−4,6% por aposta). A regra dos 80%
acertou 2 de 7 no mesmo período. Conclusão: por enquanto, apostas de jogadores não têm
vantagem comprovada; o modelo fica só como informação (minutos e média prevista).

## Linhas seguras de jogadores (`linhas_seguras.py`), testado em 29/11

Regra: a linha mais alta em que o modelo calibrado dá 88%+, o jogador passou em 85%+ dos
jogos da temporada e em 9 dos últimos 10, com 26+ minutos previstos. Teste sem olhar o
futuro nas temporadas 2025-26 e 2026-27 (só jogos em que o jogador entrou):
11.980 linhas, **96,0% de acerto** (pontos 96,2%, rebotes 96,1%, assistências 95,1%,
bolas de 3 96,1%). Múltiplas de jogadores diferentes no mesmo dia: 2 pernas 92%,
3 pernas 88%, 4 pernas 85%, 5 pernas 81%.
A odd justa de cada perna fica perto de 1,04; só vale se a casa pagar mais que isso
(em múltipla de n pernas, odd total acima de 1/0,96^n).

## Regra (30/11): só linha da casa nos palpites de jogador
Palpites em linha alternativa (uma acima/abaixo da principal) saem do painel e
do registro: não são apostados e inflavam a taxa de acerto. Jogador só entra
na linha principal ofertada pela casa, com a odd real. `linhas_alternativas.py`
fica no repositório apenas como ferramenta de consulta.

## Resultado final 29/11 (sem linhas alternativas): 13 acertos, 8 erros (62%)
- Totais 4-2: acertaram PHX@UTAH u221.5 (217), DEN@TOR u223.5 (223), LAC@GS u215.5 (208),
  MIN@SAC u220.5 (214); erraram LAL@MEM o229.5 (198) e ORL@DET u205.5 (209).
  Os 3 unders do modelo novo (desfalques) foram 3-0; o "acima" do LAL@MEM errou por 31.
- Vencedores (opinião) 6-4: MIA, LAL, SA, POR, GS, MIN certos; PHX, DET, NY, DEN errados.
- Jogadores linha da casa 3-1: Barnes, Poeltl, Graves certos; Dosunmu u5.5 ast errou (6,
  duas assistências no lixo do 4º quarto). Handicap CLE +1.5 errou.

## Resultado final 30/11: 12 acertos, 4 erros (75%)
- Totais 3-2 (todos abaixo): DEN@DET 211, OKC@BKN 210, LAL@HOU 215 certos; WSH@CHA 218 (linha 213.5)
  e BOS@DAL 226 (linha 219.5) errados. WSH@CHA estava 189 a 5min do fim e estourou no garbage time.
- Jogadores linha da casa 3-1: Amen Thompson u1.5 roubos, D. White u14.5, Coby White u3.5 reb certos;
  Isaiah Joe u2.5 reb errou (8 rebotes: com 5 titulares do DEN fora, os reservas jogam mais minutos —
  desfalque do ADVERSÁRIO muda o jogo de rebote, rever filtro).
- Vencedores 6-1: só SA errou (Wembanyama e Harper fora, anunciados depois da análise).
- Lição: reconferir lesões até 1h antes; desfalques grandes anunciados tarde mudam lado e props.

## Resultado final 01/12: 5 acertos, 10 erros (33%) — pior dia
- Totais 2-2: LAC@PHX u222.5 (198) e IND@CLE u238.5 (231) certos; TOR@HOU u214.5 (233) e
  MIN@POR u216.5 (217, por meio ponto) errados. Os dois "alta" erraram.
- Jogadores 0-3: Durant u5.5 reb (6), Jalen Johnson u1.5 3pts (2), Flemings u3.5 reb (4). Todos
  perderam por 1 unidade. Placar dos jogadores na linha da casa desde 29/11: 6-5 (55%) com odd média
  ~1.65 → prejuízo. Jogador segue só como teste, com aposta pequena.
- Vencedores 3-5: azarões venceram (CHI, LAC, UTAH, IND, MIN).
- Acumulado 29/11-01/12: totais 9-6 (60%), vencedores 15-10 (60%), jogadores 6-5.

## Resultado 07/12: 4 acertos, 5 erros
- Totais 0-2: CHA@TOR u206.5 (228) e MIA@IND u234.5 (248, Pacers 138 pontos).
- Jogadores 1-2: Shead o4.5 ast certo (8); Oubre u4.5 reb (5) e Fears u1.5 3pts (2) erraram por 1.
- Vencedores 3-1: TOR, IND, GS certos; CHI perdeu de 27 para o Nets.

## Balanço 29/11 a 07/12 (lucro em unidades, 1 un por aposta)
- Totais 9-8, +0.1 un (empate). Por confiança: "média" 6-2 (+3.4 un), "alta" 2-4 (-2.2 un).
  Amostra pequena, mas a regra "alta = os dois modelos concordam" não está entregando o prometido.
- Jogadores 7-7, -2.1 un (-15%): 5 dos 7 erros foram por exatamente 1 unidade. Suspender.
- Vencedores 18-11 (62%), -1.4 un (-5%): acerta favoritos mas as odds baixas não pagam.
