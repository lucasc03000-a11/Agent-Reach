#!/usr/bin/env python3
"""Linhas "seguras" de jogadores: para cada jogador dos jogos do dia, a linha mais alta
que ele passa com chance muito alta (modelo calibrado + histórico da temporada).

Uso:  python3 linhas_seguras.py AAAAMMDD [chance_minima=0.88]

Exemplo: o jogador costuma fazer 8 rebotes; a linha da casa é 8,5, mas a linha segura
pode ser "acima de 4,5". A odd dessas linhas é baixa (1,10 a 1,25) e elas servem
para compor apostas combinadas; "segura" não quer dizer garantida.
"""
import statistics as st
import sys

import analise_dia as AD
import modelo_jogadores as MJ

NOMES = MJ.NOMES


def main(dia, pmin=0.88):
    jj, pj, oj = MJ.carregar()
    _, coef = MJ.modelo_treinado(jj, pj, oj)
    est = MJ.estado_atual(jj, pj, oj)
    saida = []
    for e in AD.baixar(f"{AD.SITE}/scoreboard?dates={dia}")["events"]:
        c = e["competitions"][0]; t = {x["homeAway"]: x["team"]["abbreviation"] for x in c["competitors"]}
        s = AD.baixar(f"{AD.SITE}/summary?event={e['id']}"); pc = (s.get("pickcenter") or [{}])[0]
        fora, duvida = set(), set()
        for b in s.get("injuries") or []:
            for i in b.get("injuries", []):
                (fora if str(i.get("status")).startswith("Out") else duvida).add(MJ.norm(i["athlete"]["displayName"]))
        h, v = t["home"], t["away"]
        vistos = set()
        for time in (h, v):
            for jogo in est.time[time][-10:]:
                for r in jogo:
                    n = MJ.norm(r["jogador"])
                    if n in vistos or n in fora:
                        continue
                    vistos.add(n)
                    pr = MJ.prever_hoje(est, n, (h, v), fora, pc.get("spread"), h)
                    if not pr or pr["min"] < 26:
                        continue
                    hist = next(hh for hh in est.jog.values() if hh and MJ.norm(hh[-1]["jogador"]) == n)
                    for sk in ("pts", "reb", "ast", "tpm"):
                        melhor = None
                        for k in range(0, 45):
                            lin = k + 0.5
                            p, mu = MJ.chance(pr, sk, coef, lin, "acima")
                            vals = [x[sk] for x in hist]
                            freq = sum(x > lin for x in vals) / len(vals)
                            r10 = sum(x > lin for x in vals[-10:])
                            if p >= pmin and freq >= 0.85 and r10 >= 9:
                                melhor = (lin, p, freq, r10, len(vals), mu, st.mean(vals))
                        if melhor and melhor[0] >= (4.5 if sk == "pts" else 1.5 if sk in ("reb", "ast") else 0.5):
                            saida.append((e["date"], f"{v} @ {h}", r["jogador"], hist[-1]["time"], sk, melhor, pr,
                                          n in duvida))
    for data, jogo, nome, time, sk, (lin, p, freq, r10, n, mu, med), pr, duv in sorted(saida, key=lambda x: (x[0], x[1], -x[5][1])):
        print(f"{data[11:16]}Z {jogo:<11} {nome:<24} {time:<4} acima de {lin:>4} {NOMES[sk]:<13} chance {p:.0%} | "
              f"temporada {freq:.0%} ({n} jogos), últimos 10: {r10}/10 | média {med:.1f}, previsto {mu:.1f} | "
              f"{pr['min']:.0f} min {'titular' if pr['papel'] else 'reserva'}{' | DÚVIDA' if duv else ''} | odd justa {1 / p:.2f}")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.88)
