#!/usr/bin/env python3
"""Guarda as odds coletadas do site (jogo e jogadores) no arquivo permanente.

Uso:  python3 guardar_odds.py PASTA_DAS_ODDS [AAAA-MM-DD HH:MM]

Acrescenta em odds_salvas/jogadores.csv uma linha por jogador e mercado (linha, odd
acima, odd abaixo) e em odds_salvas/jogos.csv o vencedor e a linha principal de total.
O texto bruto das páginas vai compactado para odds_salvas/brutos/. Coletas repetidas
do mesmo dia e horário não são gravadas de novo. Serve para, depois de algumas
semanas, testar e treinar o modelo de jogadores contra as linhas reais da casa.
"""
import csv
import datetime as dt
import glob
import os
import pathlib
import sys
import tarfile

import analise_dia as AD

AQUI = pathlib.Path(__file__).resolve().parent
DEST = AQUI / "odds_salvas"
CJ = ["coleta", "jogo", "jogador", "mercado", "linha", "odd_acima", "odd_abaixo"]
CG = ["coleta", "jogo", "odd_mandante", "odd_visitante", "total_linha", "total_acima", "total_abaixo"]


def anexar(arq, campos, linhas):
    novo = not arq.exists()
    with arq.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        if novo:
            w.writeheader()
        w.writerows(linhas)


def main(pasta, quando=None):
    quando = quando or dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).strftime("%Y-%m-%d %H:%M")
    DEST.mkdir(exist_ok=True); (DEST / "brutos").mkdir(exist_ok=True)
    feitas = set()
    if (DEST / "jogos.csv").exists():
        feitas = {r["coleta"] for r in csv.DictReader((DEST / "jogos.csv").open())}
    if quando in feitas:
        print("coleta já guardada:", quando); return
    jg, jp = [], []
    for arq in sorted(glob.glob(os.path.join(pasta, "main_*.txt"))):
        slug = os.path.basename(arq)[5:-4]
        L = AD.linhas_txt(arq)
        if "Vencedor (incl. prolongamento)" not in L:
            continue
        ml = AD.vencedor(L); esc = AD.escada_total(L)
        lin = min(esc, key=lambda t: abs(t[1] - t[2])) if esc else ("", "", "")
        jg.append(dict(coleta=quando, jogo=slug, odd_mandante=ml[0], odd_visitante=ml[1],
                       total_linha=lin[0], total_acima=lin[1], total_abaixo=lin[2]))
        pp = os.path.join(pasta, f"players_{slug}.txt")
        if os.path.exists(pp):
            for nome, m, linha, oa, ob in AD.props(AD.linhas_txt(pp)):
                jp.append(dict(coleta=quando, jogo=slug, jogador=nome, mercado=m, linha=linha, odd_acima=oa, odd_abaixo=ob))
    anexar(DEST / "jogos.csv", CG, jg)
    anexar(DEST / "jogadores.csv", CJ, jp)
    with tarfile.open(DEST / "brutos" / f"{quando.replace(':', '').replace(' ', '_')}.tar.gz", "w:gz") as t:
        for f in glob.glob(os.path.join(pasta, "*.txt")):
            t.add(f, arcname=os.path.basename(f))
    print(f"{quando}: {len(jg)} jogos e {len(jp)} linhas de jogadores guardadas")


if __name__ == "__main__":
    main(sys.argv[1], " ".join(sys.argv[2:4]) if len(sys.argv) > 2 else None)
