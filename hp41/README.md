# Programmes HP-41 du recueil

Traductions FOCAL (HP-41C/CV/CX) des algorithmes du recueil, testées dans
l'émulateur [talent-factory/hp41-calculator-emulator](https://github.com/talent-factory/hp41-calculator-emulator).

| Fichier | Programme | Source |
|---|---|---|
| `pgcd.focal` / `pgcd.raw` | PGCD (Euclide) | chapitre 01 |

## `pgcd` — PGCD

- **Entrée** : `a ENTER↑ b R/S` (pile X=b, Y=a, aucun registre utilisé) ou
  `XEQ "A"`.
- **Sortie** : `D = PGCD(a,b)` dans X, imprimé par `PRX`.
- **Fichiers** : `pgcd.focal` (listing lisible), `pgcd.raw` (binaire bare
  V41/Free42, 16 octets — importable par `hp41 --import-raw pgcd.raw`, Free42,
  V41 ou carte magnétique).
- **Optimisations** (11 lignes / 16 octets, contre 21/37 initialement) :
  `MOD` (X ← Y mod X) au lieu de `÷ INT × X<>Y −` ; version **stack-only**
  (pas de STO/RCL : `ENTER LASTX X<>Y` reconstruit le couple sur la pile) ;
  `LBL 00` / `GTO 00` (opcodes 0xD5 / 0xD0 0x00) ; `END` final = `RTN`.

### Tests effectués dans l'émulateur (talent-factory v4.3, CLI `hp41`)

| a | b | résultat | attendu |
|---|---|---|---|
| 12 | 8 | 4 | 4 |
| 48 | 18 | 6 | 6 |
| 17 | 5 | 1 | 1 |
| 270 | 192 | 6 | 6 |
| 1071 | 462 | 21 | 21 |
| 7 | 13 | 1 | 1 |
| 100 | 75 | 25 | 25 |

7/7 conformes (version stack-only : MOD, ENTER, LASTX, X<>Y, X#0?, GTO 00).
Le programme a été injecté dans le state JSON de l'émulateur (champ
`state.program`) avec la pile de départ X=b, Y=a, puis lancé par R/S (F5).
Sémantique vérifiée : `MOD` calcule Y mod X (12 ENTER 8 MOD → 4).
