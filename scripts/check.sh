#!/bin/sh
# Validation après compilation : erreurs, références croisées, labels.
# Échoue (code de sortie non nul) en cas de problème bloquant ;
# les alertes (glyphes, overfull, chktex) sont affichées sans échouer.
LOG="main.log"

[ -f "$LOG" ] || { echo "ERREUR : $LOG introuvable (lancez d'abord latexmk)."; exit 1; }

status=0

# 1. Erreurs de compilation (lignes commençant par « ! »)
if grep -q '^!' "$LOG"; then
  echo "== ERREURS LaTeX =="
  grep '^!' "$LOG"
  status=1
fi

# 2. Références croisées non résolues
if grep -qE 'LaTeX Warning: (Reference|Citation).*undefined' "$LOG"; then
  echo "== REFERENCES NON RESOLUES =="
  grep -E 'LaTeX Warning: (Reference|Citation).*undefined' "$LOG"
  status=1
fi

# 3. Labels definis plusieurs fois
if grep -q 'multiply defined' "$LOG"; then
  echo "== LABELS DEFINIS PLUSIEURS FOIS =="
  grep 'multiply defined' "$LOG"
  status=1
fi

# 4. Alertes non bloquantes
grep -q 'Missing character' "$LOG" && {
  echo "== ALERTES : glyphes manquants =="
  grep 'Missing character' "$LOG"
}
n_over=$(grep -c 'Overfull' "$LOG" || true)
[ "$n_over" != "0" ] && echo "INFO : $n_over boites Overfull"

# 5. Lint chktex (avertissements seulement)
if command -v chktex >/dev/null 2>&1; then
  chktex -q main.tex algorithmes/*.tex figures/*.tex || \
    echo "== ALERTES chktex (voir ci-dessus) =="
fi

if [ "$status" -eq 0 ]; then echo "OK : $LOG propre."; fi
exit "$status"
