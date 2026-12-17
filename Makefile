LATEXMK = latexmk
MAIN    = main

.PHONY: pdf check clean

# Compilation (XeLaTeX, cf. .latexmkrc) — references et TdM resolues automatiquement
pdf:
	$(LATEXMK) $(MAIN).tex

# Compilation puis validation du log (echec si erreur ou reference brisee)
check: pdf
	sh scripts/check.sh

clean:
	$(LATEXMK) -C $(MAIN).tex
	rm -f $(MAIN).pdf
