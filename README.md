# Algorithmes de calcul — Recueil d'organigrammes HP (années 1970)

Document LaTeX A4 recto-verso regroupant des algorithmes publiés par
Hewlett-Packard dans les années 1970. Mise en page inspirée du
« HP-67 Owner's Handbook and Programming Guide » (Hewlett-Packard, 1978) :
corps serif proche du Times (TeX Gyre Termes), titres sans-serif gras
(TeX Gyre Heros), en-têtes courants avec nom de section et folio,
organigrammes en pas numérotés. Titres et sous-titres en cyan ; le corps
du texte, les formules et les diagrammes restent en noir.

## Compilation

Nécessite XeLaTeX ou LuaLaTeX. Paquets utilisés : `babel` (french),
`fontspec`, `etoolbox`, `amsmath`, `enumitem`, `booktabs`, `fancyhdr`,
`titlesec`, `geometry`, `tikz`, `hyperref` — tous inclus dans MacTeX
complet, et disponibles dans BasicTeX/`scheme-basic` d'après une
compilation réussie.

Polices (reproduction du manuel HP-67 de 1978 : corps Times, titres
Helvetica) : `hp70.sty` essaie dans l'ordre TeX Gyre Termes / Heros
/ Termes Math, puis les polices système Times New Roman et Helvetica,
puis Latin Modern en dernier recours. Sans installation supplémentaire,
le document utilise les polices système du Mac. Pour des fontes TeX
(rendu identique en local et en CI), installer :

    sudo tlmgr install tex-gyre tex-gyre-math unicode-math

Après un changement de polices, relancer deux passes (`latexmk main.tex`
le fait seul).

La configuration `latexmk` (.latexmkrc) fixe XeLaTeX, le mode non
interactif et l'arrêt sur erreur ; `latexmk` enchaîne seul les passes
nécessaires (table des matières, références croisées) :

    latexmk main.tex        # ou : make pdf
    make check              # compilation + validation du log
    make clean

## Compilation continue (GitHub)

Le projet se compile et se valide sans poste local :

- `.github/workflows/build.yml` (GitHub Actions) : génère les artefacts
  HP-41 (`scripts/hp41_artifacts.py` : `.raw` + codes-barres PNG +
  annexes), compile avec `xu-cheng/texlive-action` (TeX Live 2026, schéma
  complet), exécute `scripts/check.sh` et publie `main.pdf` en artefact ;
  à chaque push sur `main`, le PDF est publié (sous le nom
  `hp-algorithmes.pdf`) dans la release `latest` recréée à chaque build :
  https://github.com/dessyd/hp-algorithmes/releases/download/latest/hp-algorithmes.pdf
  ; sur un tag `v*`, le PDF est joint à une Release versionnée.
- `scripts/check.sh` fait échouer la CI en cas d'erreur de compilation,
  de référence croisée non résolue ou de label défini plusieurs fois ;
  glyphes manquants, boîtes overfull et avertissements `chktex` sont de
  simples alertes.

## Git : remote HTTPS (recommandé, évite le blocage Touch ID)

Le dépôt n'utilise que GitHub, en **HTTPS** :

    git remote set-url origin https://github.com/dessyd/hp-algorithmes.git
    gh auth setup-git        # configure git pour lire le token via gh

Avec `gh auth setup-git`, git récupère le token via
`gh auth git-credential` (stocké par gh dans le trousseau) : plus de
prompt Touch ID bloquant en headless (le problème venait du
ControlMaster SSH qui expire). Aucune configuration manuelle du
token dans git.

**Quel token ?** Un seul token suffit pour tous les dépôts du compte :
un *classic PAT* avec le scope `repo` (Settings > Developer settings >
Personal access tokens) couvre tous les repos privés/publics du compte.
Alternative plus cloisonnée : un *fine-grained PAT* par dépôt (ou par
groupe de dépôts), à préférier si un token fuite. Ne jamais commiter le
token ; en secours headless : `git push https://x-access-token:$(gh auth token)@github.com/dessyd/hp-algorithmes.git main`.
Révoquer tout token exposé (chat, logs) depuis les réglages GitHub.

## Arborescence

    main.tex                    fichier maître (page de titre, TdM, \input)
    hp70.sty                    mise en page + commandes réutilisables
    .latexmkrc                  configuration latexmk (XeLaTeX)
    Makefile                    make pdf / check / clean
    scripts/check.sh            validation du log (références, labels, lint)
    .github/workflows/build.yml CI GitHub Actions (TeX Live 2026)
    scripts/hp41_artifacts.py  génère .raw, codes-barres PNG et annexes HP-41
    hp41/                       programmes FOCAL des 41 chapitres (+ .raw)
    .gitignore                  sorties de compilation exclues du dépôt
    algorithmes/
      00-modele.tex             modèle vierge pour un nouvel algorithme
      01-pgcd.tex … 41-mastermind.tex   un fichier par chapitre (41 algorithmes)
    figures/
      arbre-binaire.tex         arbre de décision TikZ
      barcodes/                 codes-barres HP-41 générés (annexe 2)
    annexe1-listings.tex        annexe 1 générée (listings FOCAL des 41 programmes)
    annexe2-barcodes.tex        annexe 2 générée (codes-barres HP-41)

## Ajouter un nouvel algorithme

1. Copier `algorithmes/00-modele.tex` vers `algorithmes/42-mon-algorithme.tex`
   (le nom est libre ; seul l'ordre des `\input` fixe l'ordre du recueil).
2. Remplir le fichier.
3. Ajouter `\input{algorithmes/42-mon-algorithme}` dans `main.tex` à la
   bonne place.
4. Recompiler deux fois.

Aucun style à reproduire à la main : tout passe par les commandes de
`hp70.sty`.

## Référence des commandes (`hp70.sty`)

| Commande | Rôle |
| --- | --- |
| `\begin{algorithme}[clé]{Titre}` | Nouvel algorithme : section numérotée, TdM, en-tête. `[clé]` optionnelle, crée `algo:clé` (unique). |
| `\machine{modèle}` | Ligne « Calculatrice : … » sous le titre. |
| `\probleme` / `\resume` | Intertitres PROBLÈME / RÉSUMÉ. |
| `\hpRubrique{Texte}` | Intertitre libre en capitales sans-serif. |
| `\sousprogramme{nom}` | Intertitre entrant « Sous-programme nom. » |
| `\note{Texte}` | Note de l'éditeur, petits caractères italiques. |
| `\begin{organigramme} … \end{organigramme}` | Liste de pas numérotés (repart de 1). |
| `\pas{Texte}` | Pas numéroté simple. |
| `\pas[ancre]{Texte}` | Pas numéroté avec ancre `pas:ancre` (ancre unique dans le document). |
| `\pasref{ancre}` | « pas N » (renvoi croisé). |
| `\allezau{ancre}` | « allez au pas N ». |
| `\sto{n}` / `\rcl{n}` | Registres « STO n » / « RCL n », en texte ou en math. |
| `\FRAC` | Fonction machine FRAC. |
| `\ent{x}` | Partie entière `[x]` (notation d'époque). |
| `\hpShortTitle{…}` | Titre abrégé des en-têtes verso (dans `main.tex`). |

## Correspondance avec les sources

| Algorithme | Pages source |
| --- | --- |
| Calcul d'une intégrale définie | 27–28 |
| Mouvement rectiligne uniformément varié avec v₀ = 0 | 29–32 |
| Rangement de nombres | 33–34 |
| Nombre naturel quelconque (RANDOM) | 35 |
| Racine carrée et reste à 4K chiffres | 36 (extrait interrompu au pas 8) |

Le fragment de la page 26 (calcul du nombre $e$, résultat
$e = 2{,}71828182845904524$) est trop incomplet dans la source pour être
reproduit ; il pourra être ajouté comme nouvel algorithme le cas échéant.
