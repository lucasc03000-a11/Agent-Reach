#!/bin/bash
# Coleta diária só das odds (sem análise): descobre os jogos, baixa as páginas e guarda.
# Uso: ./guardar_odds.sh
set -e
cd "$(dirname "$0")"
OUT=$(mktemp -d)
SLUGS=$(node descobrir_jogos.js)
echo "jogos no site: $SLUGS"
node odds_site.js "$OUT" $SLUGS
python3 guardar_odds.py "$OUT"
