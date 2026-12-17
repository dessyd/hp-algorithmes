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

## Compilation continue (GitHub / Codeberg)

Le projet se compile et se valide sans poste local :

- GitHub : `.github/workflows/build.yml` compile avec
  `xu-cheng/texlive-action` (TeX Live 2026, schéma complet), exécute
  `scripts/check.sh` et publie `main.pdf` en artefact ; sur un tag `v*`,
  le PDF est joint à une Release.
- Codeberg : `.woodpecker.yaml` fait la même chose via Woodpecker CI avec
  l'image Docker `texlive/texlive` ; le PDF est joint à la Release
  Codeberg quand le pipeline est déclenché par un tag.
- `scripts/check.sh` fait échouer la CI en cas d'erreur de compilation,
  de référence croisée non résolue ou de label défini plusieurs fois ;
  glyphes manquants, boîtes overfull et avertissements `chktex` sont de
  simples alertes.

Côté Codeberg, activer CI dans les réglages du dépôt (Activité > CI).
L'image TeX Live complète est volumineuse ; le premier pipeline est lent,
les suivants bénéficient du cache du runner.

## Arborescence

    main.tex                    fichier maître (page de titre, TdM, \input)
    hp70.sty                    mise en page + commandes réutilisables
    .latexmkrc                  configuration latexmk (XeLaTeX)
    Makefile                    make pdf / check / clean
    scripts/check.sh            validation du log (références, labels, lint)
    .github/workflows/build.yml CI GitHub Actions (TeX Live 2026)
    .woodpecker.yaml            CI Woodpecker (Codeberg)
    .gitignore                  sorties de compilation exclues du dépôt
    algorithmes/
      00-modele.tex             modèle vierge pour un nouvel algorithme
      01-integrale-definie.tex  Calcul d'une intégrale définie
      02-mouvement-rectiligne.tex  Mouvement rectiligne uniformément varié
      03-rangement-nombres.tex  Rangement de nombres
      04-nombre-aleatoire.tex   Nombre naturel quelconque (RANDOM)
      05-racine-carree.tex      Racine carrée et reste à 4K chiffres
    figures/
      arbre-binaire.tex         arbre de décision TikZ (algorithme 02)

## Ajouter un nouvel algorithme

1. Copier `algorithmes/00-modele.tex` vers `algorithmes/06-mon-algorithme.tex`
   (le nom est libre ; seul l'ordre des `\input` fixe l'ordre du recueil).
2. Remplir le fichier.
3. Ajouter `\input{algorithmes/06-mon-algorithme}` dans `main.tex` à la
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
