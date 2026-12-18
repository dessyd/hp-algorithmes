LATEXMK = latexmk
MAIN    = main

.PHONY: pdf check clean artifacts

# Artefacts HP-41 : .raw, codes-barres PNG, annexes (depuis hp41/*.focal)
artifacts:
	python3 scripts/hp41_artifacts.py

# Compilation (XeLaTeX, cf. .latexmkrc) — references et TdM resolues automatiquement
pdf: artifacts
	$(LATEXMK) $(MAIN).tex

# Compilation puis validation du log (echec si erreur ou reference brisee)
check: pdf
	sh scripts/check.sh

clean:
	$(LATEXMK) -C $(MAIN).tex
	rm -f $(MAIN).pdf
