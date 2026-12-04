#!/usr/bin/env python3
"""Pontos "ausentes" de cada time em cada jogo: soma da média de pontos dos jogadores
regulares (20+ minutos, 3+ jogos nos últimos 10 do time) que não jogaram.
Usado pelo método de totais para corrigir a forma recente pelos desfalques."""
from collections import deque, defaultdict

import modelo_jogadores as MJ


def calcular(com_estado=False):
    """{(jogo_id, time): (pontos_ausentes_no_jogo, média de pontos ausentes nos 5 jogos anteriores)}"""
    jogos, por_jogo, ordem = MJ.carregar()
    est, temporada, out = MJ.Estado(), None, {}
    rec = defaultdict(lambda: deque(maxlen=5))
    for j in ordem:
        g = jogos.get(j)
        if not g:
            continue
        if g["temporada"] != temporada:
            temporada = g["temporada"]; est = MJ.Estado(); rec.clear()
        for time, linhas in por_jogo[j].items():
            regs, _ = est.regulares(time)
            jogando = {x["jogador_id"] for x in linhas if x["jogou"]}
            aus = sum(v["pts"] for p, v in regs.items() if p not in jogando)
            out[(j, time)] = (aus, sum(rec[time]) / len(rec[time]) if rec[time] else aus)
            rec[time].append(aus)
        for time, linhas in por_jogo[j].items():
            est.time[time].append(linhas)
            for r in linhas:
                if r["jogou"]:
                    est.jog[r["jogador_id"]].append(r)
    return (out, est, rec) if com_estado else out


def hoje(est, time, fora):
    """Pontos ausentes hoje dado o conjunto de nomes (normalizados) fora do jogo."""
    regs, _ = est.regulares(time)
    nomes = {r["jogador_id"]: r["jogador"] for jogo in est.time[time][-10:] for r in jogo}
    return sum(v["pts"] for p, v in regs.items() if MJ.norm(nomes.get(p, "")) in fora)
