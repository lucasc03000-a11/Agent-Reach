#!/usr/bin/env python3
"""Modelo de apostas de jogadores (pontos, rebotes, assistências, bolas de 3, roubos).

Em vez de contar em quantos jogos da temporada o jogador passou da linha, projeta
o jogo de hoje:
  minutos previstos  = média dos últimos jogos no MESMO papel (titular ou reserva),
                       corrigida pelo risco de goleada (handicap grande tira minutos);
  produção por minuto = ritmo do jogador na temporada (com peso maior nos jogos recentes);
  colegas fora        = parte da produção dos titulares ausentes que o jogador herda
                       (coeficiente medido nas temporadas anteriores);
e converte a média prevista numa chance com a distribuição binomial negativa
(a dispersão de cada estatística também é medida nos dados).

Uso:  python3 modelo_jogadores.py teste      (compara com o método antigo, sem olhar o futuro)
"""
import csv
import unicodedata
import math
import pathlib
import statistics as st
from collections import defaultdict

AQUI = pathlib.Path(__file__).resolve().parent
STATS = ["pts", "reb", "ast", "tpm", "stl"]
NOMES = {"pts": "pontos", "reb": "rebotes", "ast": "assistências", "tpm": "bolas de 3", "stl": "roubos"}
TREINO = ("2024", "2025")      # temporadas usadas para medir os coeficientes


def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().replace(".", "").strip()


def carregar():
    jogos = {r["jogo_id"]: r for r in csv.DictReader((AQUI / "historico" / "jogos.csv").open())}
    por_jogo = defaultdict(lambda: defaultdict(list))
    for r in csv.DictReader((AQUI / "historico" / "boxscores.csv").open()):
        if not r["jogador_id"]:
            continue
        for k in ["titular", "jogou", "min", "casa"] + STATS + ["tpa", "fga"]:
            r[k] = int(r[k])
        por_jogo[r["jogo_id"]][r["time"]].append(r)
    ordem = sorted(por_jogo, key=lambda j: (jogos[j]["data"] if j in jogos else "9", j))
    return jogos, por_jogo, ordem


class Estado:
    """Histórico, dentro da temporada, de cada jogador e de cada time (só o passado)."""

    def __init__(self):
        self.jog = defaultdict(list)      # jogador_id -> [linhas dos jogos em que jogou]
        self.time = defaultdict(list)     # time -> [lista de linhas de jogadores por jogo]

    def regulares(self, time):
        """Jogadores com 20+ minutos de média e 3+ jogos nos últimos 10 jogos do time."""
        ult = self.time[time][-10:]
        mins, n, soma = defaultdict(int), defaultdict(int), defaultdict(lambda: defaultdict(int))
        for jogo in ult:
            for r in jogo:
                if r["jogou"]:
                    mins[r["jogador_id"]] += r["min"]; n[r["jogador_id"]] += 1
                    for s in STATS:
                        soma[r["jogador_id"]][s] += r[s]
        tot = {s: sum(r[s] for jogo in ult for r in jogo) / max(len(ult), 1) for s in STATS}
        regs = {p: {s: soma[p][s] / n[p] for s in STATS} | {"min": mins[p] / n[p]}
                for p in n if n[p] >= 3 and mins[p] / n[p] >= 20}
        return regs, tot


def projetar(est, r, linhas_time, spread_time, papel=None):
    """Média prevista de cada estatística para o jogador r neste jogo (ou None)."""
    h = est.jog[r["jogador_id"]]
    if len(h) < 8:
        return None
    papel = r["titular"] if papel is None else papel
    mesmo = [x for x in h[-15:] if x["titular"] == papel]
    base = mesmo[-8:] if len(mesmo) >= 3 else h[-8:]
    minutos = st.mean(x["min"] for x in base)
    if spread_time is not None and papel:
        minutos *= max(0.80, 1 - 0.006 * max(0, abs(spread_time) - 5))   # goleada tira minutos dos titulares
    # ritmo por minuto: temporada inteira com peso maior nos últimos 10
    rec, tudo = h[-10:], h
    regs, tot = est.regulares(r["time"])
    jogando = {x["jogador_id"] for x in linhas_time if x["jogou"]}
    ausentes = [p for p in regs if p not in jogando and p != r["jogador_id"]]
    out = {"min": minutos, "papel": papel, "ausentes": len(ausentes)}
    for s in STATS:
        taxa_r = sum(x[s] for x in rec) / max(1, sum(x["min"] for x in rec))
        taxa_t = sum(x[s] for x in tudo) / max(1, sum(x["min"] for x in tudo))
        taxa = 0.6 * taxa_r + 0.4 * taxa_t
        parte = sum(regs[p][s] for p in ausentes) / tot[s] if tot[s] else 0.0
        out[s] = (minutos * taxa, parte)
    return out


def nb_acima(mu, r_disp, linha):
    """P(X > linha) para binomial negativa de média mu e dispersão r."""
    if mu <= 0:
        return 0.0
    k_max = int(math.floor(linha))
    p = r_disp / (r_disp + mu)
    cdf = 0.0
    for k in range(k_max + 1):
        cdf += math.exp(math.lgamma(k + r_disp) - math.lgamma(r_disp) - math.lgamma(k + 1)
                        + r_disp * math.log(p) + k * math.log(1 - p))
    return max(0.0, min(1.0, 1 - cdf))


def percorrer(jogos, por_jogo, ordem, papel_anterior=False):
    """Gera, para cada jogador em cada jogo, a projeção feita só com o passado."""
    est, temporada = Estado(), None
    for j in ordem:
        g = jogos.get(j)
        if not g:
            continue
        if g["temporada"] != temporada:
            temporada = g["temporada"]; est = Estado()
        spread_m = float(g["linha_mandante"]) if g["linha_mandante"] not in ("", None) else None
        for time, linhas in por_jogo[j].items():
            casa = time == g["mandante"]
            sp = None if spread_m is None else (spread_m if casa else -spread_m)
            for r in linhas:
                if not r["jogou"]:
                    continue
                hist = est.jog[r["jogador_id"]]
                papel = (hist[-1]["titular"] if hist else r["titular"]) if papel_anterior else None
                pr = projetar(est, r, linhas, sp, papel)
                if pr:
                    yield g, r, pr, list(hist)
        for time, linhas in por_jogo[j].items():
            est.time[time].append(linhas)
            for r in linhas:
                if r["jogou"]:
                    est.jog[r["jogador_id"]].append(r)


def ajustar(registros):
    """Mede, nas temporadas de treino, quanto cada estatística sobe com colegas fora
    (beta) e a dispersão (r) da binomial negativa."""
    coef = {}
    for s in STATS:
        xs, ys = [], []
        for g, r, pr, _ in registros:
            mu, parte = pr[s]
            if mu > 0.3:
                xs.append(parte); ys.append(r[s] / mu - 1)
        # beta por mínimos quadrados sem intercepto
        beta = sum(x * y for x, y in zip(xs, ys)) / max(1e-9, sum(x * x for x in xs))
        # dispersão: var = mu + mu^2 / r
        num = den = 0.0
        for g, r, pr, _ in registros:
            mu = pr[s][0] * (1 + beta * pr[s][1])
            if mu > 0.3:
                num += mu * mu; den += (r[s] - mu) ** 2 - mu
        rd = num / den if den > 0 else 50.0
        viés = sum(r[s] for _, r, _, _ in registros) / max(1e-9, sum(pr[s][0] * (1 + beta * pr[s][1]) for _, _, pr, _ in registros))
        coef[s] = {"beta": beta, "r": max(1.0, min(rd, 200.0)), "escala": viés}
    return coef


def logit(p):
    p = min(max(p, 1e-4), 1 - 1e-4)
    return math.log(p / (1 - p))


def chance(pr, s, coef, linha, lado="acima"):
    mu = pr[s][0] * (1 + coef[s]["beta"] * pr[s][1]) * coef[s]["escala"]
    pa = nb_acima(mu, coef[s]["r"], linha)
    a, b = coef[s].get("cal", (1.0, 0.0))
    pa = 1 / (1 + math.exp(-(a * logit(pa) + b)))       # calibração medida nas temporadas de treino
    return (pa if lado == "acima" else 1 - pa), mu


def linha_teste(h, s):
    """Linha parecida com a da casa: perto da média dos últimos 10 jogos."""
    return math.floor(st.mean(x[s] for x in h[-10:])) + 0.5


def calibrar(registros, coef):
    """Ajusta a chance prevista (escala logística) para bater com o que aconteceu no treino."""
    import numpy as np
    for s in STATS:
        X, Y = [], []
        for g, r, pr, h in registros:
            linha = linha_teste(h, s)
            p, _ = chance(pr, s, {s: {k: v for k, v in coef[s].items() if k != "cal"}}, linha)
            X.append(logit(p)); Y.append(1.0 if r[s] > linha else 0.0)
        X, Y = np.array(X), np.array(Y)
        a, b = 1.0, 0.0
        for _ in range(500):
            q = 1 / (1 + np.exp(-(a * X + b)))
            a -= 0.5 * float(np.mean((q - Y) * X)); b -= 0.5 * float(np.mean(q - Y))
        coef[s]["cal"] = (a, b)
    return coef


def modelo_treinado(jogos, por_jogo, ordem, papel_anterior=True):
    regs = list(percorrer(jogos, por_jogo, ordem, papel_anterior))
    treino = [x for x in regs if x[0]["temporada"] in TREINO]
    return regs, calibrar(treino, ajustar(treino))


def estado_atual(jogos, por_jogo, ordem):
    """Histórico da temporada atual até o último jogo baixado (para prever hoje)."""
    est, temporada = Estado(), None
    for j in ordem:
        g = jogos.get(j)
        if not g:
            continue
        if g["temporada"] != temporada:
            temporada = g["temporada"]; est = Estado()
        for time, linhas in por_jogo[j].items():
            est.time[time].append(linhas)
            for r in linhas:
                if r["jogou"]:
                    est.jog[r["jogador_id"]].append(r)
    return est


def prever_hoje(est, nome, times, fora, spread_casa, casa):
    """Projeção de hoje para o jogador `nome` (normalizado), se ele jogou por um dos `times`.
    fora: nomes normalizados fora do jogo; spread_casa: handicap do mandante (ESPN)."""
    for pid, h in est.jog.items():
        if h and norm(h[-1]["jogador"]) == nome and h[-1]["time"] in times:
            time = h[-1]["time"]
            elenco = {r["jogador_id"]: r["jogador"] for jogo in est.time[time][-10:] for r in jogo}
            linhas = [{"jogador_id": p, "jogou": int(norm(n) not in fora)} for p, n in elenco.items()]
            sp = None if spread_casa is None else (spread_casa if time == casa else -spread_casa)
            r = {"jogador_id": pid, "time": time, "titular": h[-1]["titular"]}
            return projetar(est, r, linhas, sp, h[-1]["titular"])
    return None


def teste():
    jogos, por_jogo, ordem = carregar()
    for modo, papel_ant in (("papel conhecido (escalação divulgada)", False), ("papel do jogo anterior", True)):
        regs, coef = modelo_treinado(jogos, por_jogo, ordem, papel_ant)
        print(f"\n######## {modo}")
        print("coeficientes:", {s: {k: (round(v, 3) if isinstance(v, float) else tuple(round(x, 3) for x in v)) for k, v in c.items()} for s, c in coef.items()})
        for temp in ("2026", "2027"):
            amostra = [x for x in regs if x[0]["temporada"] == temp]
            print(f"\n=== temporada {temp} ({len(amostra)} jogador-jogos)")
            print("estat | método | apostas | acerto | chance média prevista | Brier (menor = melhor)")
            for s in STATS:
                velho, novo, bv, bn, nv, nn = [], [], 0, 0, 0, 0
                for g, r, pr, h in amostra:
                    ult10 = [x[s] for x in h[-10:]]
                    linha = linha_teste(h, s)
                    y = r[s] > linha
                    temp_vals = [x[s] for x in h]
                    for lado in ("acima", "abaixo"):
                        ok = [(v > linha) if lado == "acima" else (v < linha) for v in temp_vals]
                        ps, r10 = sum(ok) / len(ok), sum(ok[-10:])
                        pn, _ = chance(pr, s, coef, linha, lado)
                        yy = y if lado == "acima" else not y
                        if lado == "acima":
                            bv += (ps - y) ** 2; bn += (pn - y) ** 2; nv += 1
                        if ps >= 0.8 and r10 >= 8 and pr["min"] >= 28:
                            velho.append((ps, yy))
                        if pn >= 0.70 and pr["min"] >= 24:
                            novo.append((pn, yy))
                for nome, sel in (("antigo (80% + 8/10)", velho), ("novo (modelo >= 70%)", novo)):
                    if sel:
                        print(f"{NOMES[s]:>13} | {nome:<22} | {len(sel):>6} | {sum(y for _, y in sel) / len(sel):6.1%} | {st.mean(p for p, _ in sel):6.1%}")
                print(f"{'':>13} | Brier: antigo {bv / nv:.4f} · novo {bn / nv:.4f}")
            if temp == "2026":
                print("calibração do novo (todas as estatísticas, lado escolhido): faixa prevista -> acerto real")
                fx = defaultdict(list)
                for g, r, pr, h in amostra:
                    for s in STATS:
                        linha = linha_teste(h, s); p, _ = chance(pr, s, coef, linha)
                        lado_p = max(p, 1 - p); y = (r[s] > linha) == (p >= 0.5)
                        fx[min(int(lado_p * 20) / 20, 0.9)].append(y)
                for k in sorted(fx):
                    print(f"   {k:.0%}-{k + 0.05:.0%}: {len(fx[k]):>6} casos, acerto {sum(fx[k]) / len(fx[k]):.1%}")


if __name__ == "__main__":
    teste()
