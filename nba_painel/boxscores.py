#!/usr/bin/env python3
"""Baixa as estatísticas jogo a jogo de todos os jogadores (boxscore da ESPN)
para os jogos de historico/jogos.csv. Grava historico/boxscores.csv; jogos já
baixados não são baixados de novo.

Uso:  python3 boxscores.py
"""
import csv
import json
import pathlib
import urllib.request
from concurrent.futures import ThreadPoolExecutor

SITE = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
AQUI = pathlib.Path(__file__).resolve().parent
JOGOS = AQUI / "historico" / "jogos.csv"
ARQ = AQUI / "historico" / "boxscores.csv"
CAMPOS = ["jogo_id", "data", "temporada", "time", "adversario", "casa", "jogador_id", "jogador", "titular", "jogou",
          "min", "pts", "reb", "oreb", "ast", "stl", "blk", "tov", "fgm", "fga", "tpm", "tpa", "ftm", "fta", "mais_menos"]


def baixar(url):
    req = urllib.request.Request(url, headers={"User-Agent": "nba-painel/1.0"})
    for t in range(3):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)
        except Exception:
            if t == 2:
                return None


def num(x):
    try:
        return int(str(x).lstrip("+"))
    except ValueError:
        return 0


def par(x):
    a, _, b = str(x).partition("-")
    return num(a), num(b)


def do_jogo(j):
    try:
        return _do_jogo(j)
    except Exception:
        return None


def _do_jogo(j):
    s = baixar(f"{SITE}/summary?event={j['jogo_id']}")
    if not s:
        return None
    out = []
    for b in (s.get("boxscore") or {}).get("players") or []:
        tm = b["team"]["abbreviation"]
        adv = j["visitante"] if tm == j["mandante"] else j["mandante"]
        st = b["statistics"][0]; k = st["keys"]
        for a in st["athletes"]:
            d = dict(zip(k, a.get("stats") or []))
            fg, tp, ft = par(d.get("fieldGoalsMade-fieldGoalsAttempted", "0-0")), par(d.get("threePointFieldGoalsMade-threePointFieldGoalsAttempted", "0-0")), par(d.get("freeThrowsMade-freeThrowsAttempted", "0-0"))
            out.append(dict(jogo_id=j["jogo_id"], data=j["data"], temporada=j["temporada"], time=tm, adversario=adv,
                            casa=int(tm == j["mandante"]), jogador_id=a["athlete"].get("id", ""), jogador=a["athlete"]["displayName"],
                            titular=int(bool(a.get("starter"))), jogou=int(bool(a.get("stats")) and num(d.get("minutes")) > 0),
                            min=num(d.get("minutes")), pts=num(d.get("points")), reb=num(d.get("rebounds")),
                            oreb=num(d.get("offensiveRebounds")), ast=num(d.get("assists")), stl=num(d.get("steals")),
                            blk=num(d.get("blocks")), tov=num(d.get("turnovers")), fgm=fg[0], fga=fg[1], tpm=tp[0], tpa=tp[1],
                            ftm=ft[0], fta=ft[1], mais_menos=num(d.get("plusMinus"))))
    return out


def main():
    jogos = list(csv.DictReader(JOGOS.open()))
    feitos, linhas = set(), []
    if ARQ.exists():
        linhas = list(csv.DictReader(ARQ.open()))
        feitos = {r["jogo_id"] for r in linhas}
    novos = [j for j in jogos if j["jogo_id"] not in feitos]
    with ThreadPoolExecutor(12) as ex:
        for res in ex.map(do_jogo, novos):
            if res:
                linhas += res
    linhas.sort(key=lambda r: (r["data"], r["jogo_id"], r["time"]))
    with ARQ.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS); w.writeheader(); w.writerows(linhas)
    print(f"{len({r['jogo_id'] for r in linhas})} jogos com boxscore ({len(novos)} tentados agora)")


if __name__ == "__main__":
    main()
