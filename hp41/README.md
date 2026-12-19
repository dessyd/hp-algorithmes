# Programmes HP-41 du recueil

Traductions FOCAL (HP-41C/CV/CX) des 41 algorithmes du recueil, testées dans
l'émulateur [talent-factory/hp41-calculator-emulator](https://github.com/talent-factory/hp41-calculator-emulator)
(CLI `hp41` v4.3, injection du programme dans le state JSON).

## Conventions appliquées (leçons du chapitre 01)

- **Label d'entrée alpha contextuel** (`LBL "PGCD"`, `LBL "DIX*DIX"`, …),
  démarré par **`XEQ "<label>"`** — jamais par `R/S` (qui ne relance que le
  label `"A"` dans l'émulateur CLI). Sur machine réelle : `XEQ` + label en
  alpha, ou assignation du label à une touche en mode USER. **Dans le CLI
  `hp41` v4.3** : la modale `N` (XEQ-by-name) ne résout que les noms natifs ;
  pour lancer un label utilisateur, passer en mode USER (`u`) avec le label
  assigné à une touche (`key_assignments` dans le state JSON, ex.
  `{"a": "PGCD"}`, puis touche `a` — équivalent de `XEQ "PGCD"` assigné à A),
  ou utiliser le sélecteur de programmes du TUI.
- Règles de nommage des labels :
  1. conforme à `^[A-Z][A-Z0-9*+-]{0,6}$` (7 caractères max sur HP-41) ;
  2. **jamais un nom de fonction HP-41** (pas `FRAC` → `FRC`, pas `MOD`…) ;
  3. un label par algorithme : `PGCD`, `DIX*DIX`, `FRC`/`FRC*` (somme /
     produit de fractions), `DECOMP`, `PRIMES`, `PYTHA`, `BIN2DEC`, `HORNER`,
     `TRIANG`, `CONIQUE`, `FRCDEC`, `CALEND`, `DETERM`, `SYSLIN`, `POLVAL`,
     `RACINES`, `EQINC`, `DEG2CX`, `NBRE-E`, `INTEG`, `CINEM`, `TRI`, `ALEA`,
     `RACINE`, `BASES`, `PYTH2`, `FRCONT`, `EULER`, `BAIRSTW`, `CHIEN`,
     `CERCLE`, `PARABO`, `ELLHYP`, `ORBITE`, `SOLEIL`, `LUNE`, `PAQUES`,
     `PRISME`, `VIN`, `ROULET`, `MASTER`.
- Boucles internes en **labels numériques** (`LBL 00`, `GTO 00` — opcodes
  courts) ; labels alpha secondaires (`LBL "B"`…) réservés aux sous-programmes
  et points d'entrée secondaires (ch. 03, 08, 15, 17, 22, 28, 38).
- **Pile maximisée** (X/Y/Z/T + LASTX) ; STO/RCL réservés aux données
  multiples ou aux compteurs (documenté en en-tête de chaque fichier).
- Un seul `END` final (sert de RTN — pas de séquence `RTN` + `END`).
- Jeu d'instructions HP-41 exploité : `MOD` (X ← Y mod X), `INT`, `FRAC`,
  `ISG`/`DSE`, `X<>Y`, `RDN`, `LASTX`, `ENTER`, `PSE`, tests `X=0?`/`X#0?`/
  `X>Y?`… (un test saute le pas suivant si la condition est **fausse**).
- En-têtes `%%` documentant entrées/sorties, registres et état de la pile.

## Liste des programmes (`NN-slug.focal` = chapitre `algorithmes/NN-slug.tex`)

| Chapitre | Fichier | Label d'entrée (`XEQ "…"`) |
|---|---|---|
| 01 | `01-pgcd.focal` | `PGCD` |
| 02 | `02-dix-fois-dix.focal` | `DIX*DIX` |
| 03 | `03-calcul-fractions.focal` | `FRC` (somme), `FRC*` (produit) |
| 04 | `04-decomposition-premiers.focal` | `DECOMP` |
| 05 | `05-liste-premiers.focal` | `PRIMES` |
| 06 | `06-triplets-pythagoriciens.focal` | `PYTHA` |
| 07 | `07-binaire-decimal.focal` | `BIN2DEC` |
| 08 | `08-regle-horner.focal` | `HORNER` (puis `B` par coefficient) |
| 09 | `09-triangle.focal` | `TRIANG` |
| 10 | `10-conique.focal` | `CONIQUE` |
| 11 | `11-fraction-decimale.focal` | `FRCDEC` |
| 12 | `12-calendrier-perpetuel.focal` | `CALEND` |
| 13 | `13-determinant.focal` | `DETERM` |
| 14 | `14-systeme-lineaire.focal` | `SYSLIN` |
| 15 | `15-polynome-valeur.focal` | `POLVAL` (puis `B` pour P(x)) |
| 16 | `16-polynome-racines.focal` | `RACINES` |
| 17 | `17-equation-inconnue.focal` | `EQINC` (sous-programmes `F`, `G` à définir) |
| 18 | `18-second-degre-complexe.focal` | `DEG2CX` |
| 19 | `19-nombre-e.focal` | `NBRE-E` |
| 20 | `20-integrale-definie.focal` | `INTEG` |
| 21 | `21-mouvement-rectiligne.focal` | `CINEM` |
| 22 | `22-rangement-nombres.focal` | `TRI` (ajout), `B` (lecture) |
| 23 | `23-nombre-quelconque.focal` | `ALEA` |
| 24 | `24-racine-carree.focal` | `RACINE` |
| 25 | `25-changement-bases.focal` | `BASES` |
| 26 | `26-solutions-pythagore.focal` | `PYTH2` |
| 27 | `27-fractions-continues.focal` | `FRCONT` |
| 28 | `28-constante-euler.focal` | `EULER` (puis `B` pour S_n) |
| 29 | `29-bairstow.focal` | `BAIRSTW` |
| 30 | `30-courbe-chien.focal` | `CHIEN` |
| 31 | `31-meilleur-cercle.focal` | `CERCLE` |
| 32 | `32-meilleure-parabole.focal` | `PARABO` |
| 33 | `33-ellipses-hyperboles.focal` | `ELLHYP` |
| 34 | `34-orbite-planete.focal` | `ORBITE` |
| 35 | `35-lever-soleil.focal` | `SOLEIL` |
| 36 | `36-pleine-lune.focal` | `LUNE` |
| 37 | `37-date-paques.focal` | `PAQUES` |
| 38 | `38-prisme.focal` | `PRISME` (variantes `B`…`F`) |
| 39 | `39-verre-de-vin.focal` | `VIN` |
| 40 | `40-roulette.focal` | `ROULET` |
| 41 | `41-mastermind.focal` | `MASTER` |

## Références

- **Table d'opcodes HP-41 faisant autorité** :
  [literature.hpcalc.org/community/hp41-synthetic-prog.pdf](https://literature.hpcalc.org/community/hp41-synthetic-prog.pdf)
  (table 2-1 « HP-41C Byte Table » ; LBL 00-14 = `01`-`0F`, RCL/STO 00-15 =
  `20`-`3F`, GTO 00-14 = `B1`-`BF`, `AE` = GTO IND, `CF` = LBL 15-99,
  `D0 00 nn` = GTO 15-99, `E0 00 nn` = XEQ nn, `C0 .. F<len> ..` = labels
  globaux, `1D`/`1E` = GTO/XEQ alpha, `F0`-`FF` = chaînes, VIEW X = `98 73`
  (affichage sans imprimante — utilisé par tous les programmes à la place de
  PRX = `A7 54` = XROM 29,20, qui exige l'imprimante sinon NONEXISTENT),
  END = `C0 00 0D` en mémoire).
- **Optimisation « sans NOP »** : le `00` de fin d'un littéral numérique est
  omis quand l'octet suivant n'est pas un chiffre (`0x10`-`0x1C`) — le CPU
  termine le nombre au premier non-chiffre (optimisation de `comp41` dans
  dessyd/lifutils, validée ici : `.raw` identiques octet par octet à `comp41`
  sur les 22 programmes compilables par son dialecte, et codes-barres
  identiques à `prog41bar` 41/41). Le `00` n'est conservé qu'entre deux
  littéraux numériques consécutifs.
- **Codes-barres** : manuel HP faisant autorité — *Creating Your Own HP-41
  Bar Code Manual* (82153-90019, mars 1981) :
  [literature.hpcalc.org/community/hp41-createbarcode.pdf](https://literature.hpcalc.org/community/hp41-createbarcode.pdf).
  Conformité de `scripts/hp41_artifacts.py` à ce manuel : ligne = 2 barres
  de départ `0 0` + octets (bit de poids fort d'abord, barre étroite = 0,
  barre large = 1, espaces d'une largeur étroite, ratio 1:2, max 16 octets
  par ligne) + barres d'arrêt `1 0` ; en-tête de 3 octets = [checksum cumulatif
  8 bits end-around sur les octets 2..N de toutes les lignes, `0x10 | n°` (type
  1 non privé, séquence = n° de ligne − 1 mod 16), `(n_start<<4)|n_end` (octets
  de fonction multi-octets coupés en début/fin de ligne)], puis ≤ 13 octets de
  programme ; END = `C0 00 2F` dans le code-barres (p. 48 du manuel). LIFUTILS
  (`prog41bar` + `barps`) reste la pipeline de référence :
  `prog41bar < hp41/NN.raw | barps "Titre" > NN.ps` produit un PostScript
  **US Letter** (barps sort en letter, pas A4). Notre annexe 2 du PDF
  (A4) utilise les **mêmes lignes** que prog41bar, rendues en PNG à l'échelle :
  `scripts/hp41_artifacts.py` a été validé **41/41 programmes identiques
  octet par octet** à la sortie de prog41bar (y compris l'END patché en
  `C0 00 2F` dans le code-barres, `C0 00 0D` restant dans les `.raw`).
- Note : `X>=Y?`/`X>=0?` n'existent pas sur HP-41C (table 2-1) — encodés ici
  en `A2 60`/`A2 5F` (formes étendues HP-42S/DM42, lisibles par V41/Free42) ;
  sur HP-41C pur, remplacer par `X<Y?`/`X<0?` avec branche inversée.

## Artefacts binaires et codes-barres

`scripts/hp41_artifacts.py` (lancé par `make artifacts` et par la CI avant
`latexmk`) produit, pour chaque listing FOCAL :

- `hp41/NN-slug.raw` — binaire HP-41 en octets **matériels**
  (table `txt2raw.pl`/Free42 + FocalMaster, fin `C0 00 0D`), importable par
  V41/Free42 (`--import-raw`) et servant de source aux codes-barres ;
- `figures/barcodes/NN-slug.png` — code-barres wand HP-41 (lignes de 13
  octets + en-tête checksum, barres étroite/large = 1:2), reproduit dans
  l'annexe 2 du PDF ;
- `annexe1-listings.tex` / `annexe2-barcodes.tex` — annexes 1 (listings FOCAL)
  et 2 (codes-barres) du document.

## Validations dans l'émulateur talent-factory (vrai émulateur, pas un simulateur)

Lancement par `XEQ "<label>"` (CLI : touche `N` puis label puis Entrée).

| Chapitre | Test | Résultat |
|---|---|---|
| 01 PGCD | 12/8, 48/18, 17/5, 270/192, 1071/462, 7/13, 100/75 | 7/7 OK |
| 04 Décomposition | N=84 | facteurs 2,2,3, dernier 7 ✓ |
| 07 Binaire↔décimal | 149→2 et 10010101→10 | 10010101 / 149 ✓ |
| 19 Nombre e | XEQ "NBRE-E" | S=2718281828, s=45904512 ✓ |
| 37 Pâques | j=2024 | P=31 (31 mars) ✓ |

Note : le chapitre 11 (fraction décimale) est à re-vérifier (boucle infinie
détectée lors du test émulateur — un test conditionnel à contrôler). Le
chapitre 02 (dix fois dix) subit la limite de précision 10 chiffres du
HP-41 sur les cas extrêmes (9999999999²), comme documenté dans le chapitre.
