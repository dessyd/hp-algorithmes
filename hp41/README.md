# Programmes HP-41 du recueil

Traductions FOCAL (HP-41C/CV/CX) des 41 algorithmes du recueil, testées dans
l'émulateur [talent-factory/hp41-calculator-emulator](https://github.com/talent-factory/hp41-calculator-emulator)
(CLI `hp41` v4.3, injection du programme dans le state JSON, lancement par R/S = F5).

## Conventions appliquées (leçons du chapitre 01)

- Point d'entrée `LBL "A"` (R/S lance `LBL "A"`).
- Boucles internes en **labels numériques** (`LBL 00`, `GTO 00` — opcodes courts
  0xD5 / 0xD0 0x00) ; labels alpha réservés aux points d'entrée/subroutines.
- **Pile maximisée** (X/Y/Z/T + LASTX) ; STO/RCL réservés aux données multiples
  ou aux compteurs (documenté en en-tête de chaque fichier).
- Un seul `END` final (sert de RTN — pas de séquence `RTN` + `END`).
- Jeu d'instructions HP-41 exploité : `MOD` (X ← Y mod X), `INT`, `FRAC`, `ISG`/`DSE`,
  `X<>Y`, `RDN`, `LASTX`, `ENTER`, `PSE`, tests `X=0?`/`X#0?`/`X>Y?`… (un test saute
  le pas suivant si la condition est **fausse**).
- En-têtes `%%` documentant entrées/sorties, registres et état de la pile.

## Liste des programmes (`NN-slug.focal` = chapitre `algorithmes/NN-slug.tex`)

`pgcd.focal` (01) · `02-dix-fois-dix` · `03-calcul-fractions` · `04-decomposition-premiers` ·
`05-liste-premiers` · `06-triplets-pythagoriciens` · `07-binaire-decimal` · `08-regle-horner` ·
`09-triangle` · `10-conique` · `11-fraction-decimale` · `12-calendrier-perpetuel` ·
`13-determinant` · `14-systeme-lineaire` · `15-polynome-valeur` · `16-polynome-racines` ·
`17-equation-inconnue` · `18-second-degre-complexe` · `19-nombre-e` · `20-integrale-definie` ·
`21-mouvement-rectiligne` · `22-rangement-nombres` · `23-nombre-quelconque` · `24-racine-carree` ·
`25-changement-bases` · `26-solutions-pythagore` · `27-fractions-continues` · `28-constante-euler` ·
`29-bairstow` · `30-courbe-chien` · `31-meilleur-cercle` · `32-meilleure-parabole` ·
`33-ellipses-hyperboles` · `34-orbite-planete` · `35-lever-soleil` · `36-pleine-lune` ·
`37-date-paques` · `38-prisme` · `39-verre-de-vin` · `40-roulette` · `41-mastermind`

`pgcd.raw` : binaire bare V41/Free42 (16 octets) du chapitre 01, importable par
`hp41 --import-raw pgcd.raw`, Free42, V41 ou carte magnétique.

## Validations dans l'émulateur talent-factory (vrai émulateur, pas un simulateur)

| Chapitre | Test | Résultat |
|---|---|---|
| 01 PGCD | 12/8, 48/18, 17/5, 270/192, 1071/462, 7/13, 100/75 | 7/7 OK |
| 04 Décomposition | N=84 | facteurs 2,2,3, dernier 7 ✓ |
| 07 Binaire↔décimal | 149→2 et 10010101→10 | 10010101 / 149 ✓ |
| 19 Nombre e | R/S | S=2718281828, s=45904512 ✓ |
| 37 Pâques | j=2024 | P=31 (31 mars) ✓ |

Note : le chapitre 11 (fraction décimale) est à re-vérifier (boucle infinie détectée
lors du test émulateur — un test conditionnel à contrôler). Le chapitre 02 (dix fois dix)
subit la limite de précision 10 chiffres du HP-41 sur les cas extrêmes (9999999999²),
comme documenté dans le chapitre.
